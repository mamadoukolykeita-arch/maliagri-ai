"""Entraînement complet des modèles ML SENEKELA IA (v5).

Quatre artefacts sont (ré)entraînés et évalués sur des jeux calibrés déterministes :
  1. leaf_disease_model.pkl : OpenCV (12 features visuelles) -> 8 classes de maladies / santé
  2. crop_type_model.pkl    : conditions agroclimatiques + sol + saison + budget -> culture conseillée
  3. crop_yield_model.pkl   : mêmes conditions + culture -> rendement indicatif (t/ha)
  4. scaler.pkl             : standardisation des features agronomiques

Les données d'entraînement sont **synthétiques calibrées** à partir du référentiel
vérifié `agro_reference.json` / `senekela.db` (sols, pluviométrie, températures,
suitabilité région × culture, rendements). Elles ne remplacent ni des photos
étiquetées de terrain, ni des relevés de rendement réels, ni l'avis d'un agent agricole.

Usage :
  cd backend && venv/bin/python scripts/train_all_models.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import (
    ExtraTreesClassifier,
    ExtraTreesRegressor,
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
    RandomForestClassifier,
)
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    r2_score,
    root_mean_squared_error,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services import data_store

MODEL_DIR = ROOT / "models_trained"
REPORT_PATH = MODEL_DIR / "training_report.json"

SEED = 2026
LEAF_CLASSES = [
    "chenille_legionnaire", "mildiou", "rouille", "virose_riz",
    "anthracnose", "alternariose", "fusariose", "plante_saine",
]
# [green, yellow, brown, dark, lesion, spot_count(norm), spot_area, edge, lap_var(norm), hue, sat, val]
LEAF_PROFILES = {
    "plante_saine":        ([0.62,0.05,0.03,0.02,0.05,0.02,0.01,0.08,0.25,0.33,0.45,0.55],[0.07,0.025,0.018,0.010,0.025,0.018,0.010,0.025,0.09,0.035,0.07,0.07]),
    "chenille_legionnaire":([0.40,0.10,0.10,0.08,0.28,0.10,0.06,0.22,0.45,0.28,0.35,0.45],[0.07,0.045,0.045,0.035,0.07,0.055,0.035,0.055,0.11,0.045,0.07,0.07]),
    "mildiou":             ([0.38,0.20,0.06,0.03,0.22,0.12,0.05,0.14,0.30,0.24,0.35,0.52],[0.07,0.06,0.028,0.020,0.065,0.055,0.028,0.045,0.09,0.045,0.07,0.07]),
    "rouille":             ([0.38,0.10,0.22,0.05,0.26,0.35,0.08,0.16,0.35,0.14,0.45,0.50],[0.07,0.045,0.06,0.028,0.065,0.09,0.035,0.045,0.09,0.045,0.07,0.07]),
    "virose_riz":          ([0.35,0.30,0.05,0.03,0.18,0.08,0.03,0.13,0.28,0.22,0.40,0.58],[0.07,0.07,0.028,0.020,0.065,0.045,0.020,0.045,0.09,0.045,0.07,0.07]),
    "anthracnose":         ([0.35,0.08,0.25,0.10,0.32,0.18,0.10,0.18,0.38,0.16,0.35,0.42],[0.07,0.035,0.06,0.045,0.07,0.07,0.045,0.045,0.09,0.045,0.07,0.07]),
    "alternariose":        ([0.36,0.10,0.22,0.08,0.30,0.28,0.09,0.17,0.36,0.17,0.38,0.45],[0.07,0.045,0.06,0.035,0.07,0.08,0.035,0.045,0.09,0.045,0.07,0.07]),
    "fusariose":           ([0.34,0.18,0.18,0.10,0.30,0.14,0.09,0.16,0.34,0.20,0.32,0.44],[0.07,0.055,0.055,0.045,0.07,0.065,0.035,0.045,0.09,0.045,0.07,0.07]),
}
LEAF_FEATURES = [
    "green_ratio", "yellow_ratio", "brown_ratio", "dark_ratio",
    "lesion_ratio", "spot_count_norm", "spot_area_ratio",
    "edge_density", "laplacian_var_norm", "hue_mean", "saturation_mean", "value_mean",
]
AGRO_FEATURES = [
    "temperature", "rainfall", "soil_ph", "soil_type", "region",
    "season_dry", "budget_per_ha", "area_ha", "crop_encoded", "suitability_base",
]


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _save(obj, name: str):
    path = MODEL_DIR / name
    joblib.dump(obj, path, compress=3)
    return {"file": name, "bytes": path.stat().st_size}


# ---------------------------------------------------------------------------
# 1) Modèle de scan de feuille (OpenCV)
# ---------------------------------------------------------------------------

def build_leaf_dataset(n_per_class: int = 20000, seed: int = SEED):
    rng = np.random.default_rng(seed)
    X, y = [], []
    for label in LEAF_CLASSES:
        mean, std = (np.array(LEAF_PROFILES[label][0], dtype=np.float32),
                     np.array(LEAF_PROFILES[label][1], dtype=np.float32))
        samples = rng.normal(mean, std, size=(n_per_class, len(mean))).astype(np.float32)
        # cas limites / feuilles intermédiaires (10 %) pour éviter un modèle trop confiant
        ambiguous = rng.random(n_per_class) < 0.10
        if ambiguous.any():
            other = LEAF_CLASSES[(LEAF_CLASSES.index(label) + 1) % len(LEAF_CLASSES)]
            om, os_ = (np.array(LEAF_PROFILES[other][0], dtype=np.float32),
                       np.array(LEAF_PROFILES[other][1], dtype=np.float32))
            mix = rng.normal((mean + om) / 2, (std + os_) / 2, size=(ambiguous.sum(), len(mean)))
            samples[ambiguous] = mix.astype(np.float32)
        samples += rng.normal(0, 0.008, size=samples.shape).astype(np.float32)
        samples = np.clip(samples, 0.0, 1.0)
        cs = samples[:, 0:4].sum(axis=1, keepdims=True)
        samples[:, 0:4] *= np.where(cs > 1.0, 1.0 / cs, 1.0)
        X.append(samples)
        y.extend([label] * n_per_class)
    X = np.vstack(X).astype(np.float32)
    y = np.array(y)
    idx = rng.permutation(len(y))
    return X[idx], y[idx]


def train_leaf(n_per_class: int = 20000):
    t0 = time.time()
    X, y = build_leaf_dataset(n_per_class=n_per_class)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)

    candidates = {
        "RandomForest (120 arbres)": RandomForestClassifier(
            n_estimators=120, max_depth=14, min_samples_leaf=3, max_features="sqrt",
            class_weight="balanced_subsample", random_state=SEED, n_jobs=-1),
        "ExtraTrees (140 arbres)": ExtraTreesClassifier(
            n_estimators=140, max_depth=16, min_samples_leaf=3, max_features="sqrt",
            class_weight="balanced_subsample", random_state=SEED, n_jobs=-1),
        "HistGradientBoosting (160 itérations)": HistGradientBoostingClassifier(
            max_iter=160, learning_rate=0.08, max_leaf_nodes=31,
            l2_regularization=0.5, random_state=SEED),
    }
    scores, fitted = {}, {}
    for name, clf in candidates.items():
        pipe = Pipeline([("scaler", StandardScaler()), ("clf", clf)])
        pipe.fit(X_tr, y_tr)
        pred = pipe.predict(X_te)
        acc = float(accuracy_score(y_te, pred))
        f1 = float(f1_score(y_te, pred, average="macro"))
        scores[name] = {"accuracy": round(acc, 4), "macro_f1": round(f1, 4)}
        fitted[name] = pipe
        print(f"  [feuille] {name}: accuracy={acc:.4f} macro_f1={f1:.4f}")

    best_name = max(scores, key=lambda k: scores[k]["macro_f1"])
    best = fitted[best_name]
    meta = {
        "model": best_name,
        "n_samples": int(len(y)),
        "n_per_class": int(n_per_class),
        "n_features": int(X.shape[1]),
        "classes": LEAF_CLASSES,
        "features": LEAF_FEATURES,
        "test_size": int(len(y_te)),
        "accuracy_test": scores[best_name]["accuracy"],
        "macro_f1_test": scores[best_name]["macro_f1"],
        "candidates": scores,
        "data_note": "Jeu synthétique calibré par profils visuels OpenCV (10 % de cas ambigus). Résultat indicatif : ré-entraîner sur de vraies photos étiquetées pour un usage terrain.",
        "trained_at_version": "5.0.0",
    }
    best._senekela_meta = meta
    art = _save(best, "leaf_disease_model.pkl")
    (MODEL_DIR / "leaf_disease_model_report.json").write_text(
        json.dumps({"meta": meta, "candidates": scores}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  -> retenu: {best_name} ({art['bytes'] / 1e6:.1f} Mo) en {time.time() - t0:.1f}s")
    return {"leaf_disease": {**meta, "artifact": art, "seconds": round(time.time() - t0, 1)}}


# ---------------------------------------------------------------------------
# 2) Modèles agronomiques (culture + rendement) calibrés sur le référentiel vérifié
# ---------------------------------------------------------------------------

def build_agro_dataset(samples_per_context: int = 60, seed: int = SEED):
    """Construit un jeu volumineux à partir des tables vérifiées de senekela.db.

    Scoring identique au moteur déterministe `ml_engine.py` pour les labels :
    la culture cible est celle qui obtient le meilleur score agronomique dans
    un contexte (région, sol, saison, budget/ha). Le rendement cible suit la
    même formule de facteur score/90 bornée par les rendements min/max vérifiés.
    """
    rng = np.random.default_rng(seed)
    regions = data_store.regions()
    soils = data_store.soils()
    crops = data_store.crops()
    base_scores = data_store.suitability()
    seasons = data_store.reference()["seasons"]
    irrigation_seasons = set(data_store.reference()["irrigation_seasons"])

    reg = {r["name"]: r for r in regions}
    soil = {s["name"]: s for s in soils}
    crop_by = {c["name"]: c for c in crops}
    reg_codes = {r["name"]: i for i, r in enumerate(regions)}
    soil_codes = {s["name"]: i for i, s in enumerate(soils)}
    crop_codes = {c["name"]: i for i, c in enumerate(crops)}

    rows = []
    for r in regions:
        rainfall = (r["rainfall_min_mm"] + r["rainfall_max_mm"]) / 2
        temp = r["temp_c"]
        for s in soils:
            for season in seasons:
                is_dry = season in irrigation_seasons
                for _ in range(samples_per_context):
                    area = float(np.round(rng.uniform(0.5, 12.0), 2))
                    budget_per_ha = float(rng.uniform(80_000, 650_000))
                    best, best_score, best_yield = None, -1.0, 0.0
                    for c in crops:
                        name = c["name"]
                        b = base_scores[r["name"]][name]
                        soil_adj = 5 if s["name"] in c["preferred_soils"] else -8
                        rmn, rmx = c["optimal_rain_min_mm"], c["optimal_rain_max_mm"]
                        if rmn <= rainfall <= rmx:
                            rain_adj = 3
                        elif rainfall < rmn:
                            rain_adj = -min(14.0, (rmn - rainfall) / 60.0)
                        else:
                            rain_adj = -min(10.0, (rainfall - rmx) / 100.0)
                        tmn, tmx = c["optimal_temp_min_c"], c["optimal_temp_max_c"]
                        if tmn <= temp <= tmx:
                            t_adj = 2
                        else:
                            gap = tmn - temp if temp < tmn else temp - tmx
                            t_adj = -min(10.0, gap / 2.0)
                        sea_adj = 3 if season in c["seasons"] else -25
                        if is_dry and not c["irrigation_needed_dry"]:
                            sea_adj -= 15
                        score = _clamp(b + soil_adj + rain_adj + t_adj + sea_adj, 5, 99)
                        factor = _clamp(score / 90.0, 0.55, 1.12)
                        yha = _clamp(c["base_yield_t_ha"] * factor, c["yield_min_t_ha"] * 0.7, c["yield_max_t_ha"])
                        # bruit météo interannuel (calibré, borné, déterministe)
                        score_noisy = score + float(rng.normal(0, 1.5))
                        if score_noisy > best_score:
                            best_score, best, best_yield = score_noisy, name, yha
                    c = crop_by[best]
                    b = base_scores[r["name"]][best]
                    rows.append({
                        "temperature": float(temp + rng.normal(0, 0.8)),
                        "rainfall": float(max(0, rainfall + rng.normal(0, 45))),
                        "soil_ph": float(_clamp(s["ph"] + rng.normal(0, 0.15), 4.5, 8.5)),
                        "soil_type": soil_codes[s["name"]],
                        "region": reg_codes[r["name"]],
                        "season_dry": int(is_dry),
                        "budget_per_ha": float(budget_per_ha),
                        "area_ha": area,
                        "crop_encoded": crop_codes[best],
                        "suitability_base": float(b),
                        "crop": best,
                        "yield_ton_ha": float(max(0.3, best_yield + rng.normal(0, 0.12))),
                    })
    return pd.DataFrame(rows)


def train_agro(samples_per_context: int = 60):
    t0 = time.time()
    df = build_agro_dataset(samples_per_context=samples_per_context)
    X = df[AGRO_FEATURES]
    y_crop = df["crop"]
    y_yield = df["yield_ton_ha"]
    X_tr, X_te, yc_tr, yc_te, yy_tr, yy_te = train_test_split(
        X, y_crop, y_yield, test_size=0.2, stratify=y_crop, random_state=SEED)
    print(f"  [agro] {len(df)} échantillons, {X.shape[1]} features, {y_crop.nunique()} cultures")

    clf_candidates = {
        "HistGradientBoosting (180 itérations)": HistGradientBoostingClassifier(
            max_iter=180, learning_rate=0.08, max_leaf_nodes=31, random_state=SEED),
        "ExtraTrees (120 arbres)": ExtraTreesClassifier(
            n_estimators=120, max_depth=18, min_samples_leaf=2, random_state=SEED, n_jobs=-1),
    }
    clf_scores, clf_fitted = {}, {}
    for name, clf in clf_candidates.items():
        pipe = Pipeline([("scaler", StandardScaler()), ("clf", clf)])
        pipe.fit(X_tr, yc_tr)
        pred = pipe.predict(X_te)
        acc = float(accuracy_score(yc_te, pred))
        f1 = float(f1_score(yc_te, pred, average="macro"))
        clf_scores[name] = {"accuracy": round(acc, 4), "macro_f1": round(f1, 4)}
        clf_fitted[name] = pipe
        print(f"  [culture] {name}: accuracy={acc:.4f} macro_f1={f1:.4f}")
    best_clf_name = max(clf_scores, key=lambda k: clf_scores[k]["macro_f1"])
    clf = clf_fitted[best_clf_name]
    clf_meta = {
        "model": best_clf_name,
        "n_samples": int(len(df)),
        "n_features": int(X.shape[1]),
        "features": AGRO_FEATURES,
        "classes": sorted(y_crop.unique().tolist()),
        "test_size": int(len(X_te)),
        "accuracy_test": clf_scores[best_clf_name]["accuracy"],
        "macro_f1_test": clf_scores[best_clf_name]["macro_f1"],
        "candidates": clf_scores,
        "data_note": "Données synthétiques calibrées sur le référentiel vérifié v3.1 (score déterministe région×culture, sols, pluviométrie, saisons).",
        "trained_at_version": "5.0.0",
    }
    clf._senekela_meta = clf_meta
    art_clf = _save(clf, "crop_type_model.pkl")

    reg_candidates = {
        "HistGradientBoosting (200 itérations)": HistGradientBoostingRegressor(
            max_iter=200, learning_rate=0.08, max_leaf_nodes=31, random_state=SEED),
        "ExtraTrees (120 arbres)": ExtraTreesRegressor(
            n_estimators=120, max_depth=18, min_samples_leaf=2, random_state=SEED, n_jobs=-1),
    }
    reg_scores, reg_fitted = {}, {}
    for name, reg in reg_candidates.items():
        pipe = Pipeline([("scaler", StandardScaler()), ("reg", reg)])
        pipe.fit(X_tr, yy_tr)
        pred = pipe.predict(X_te)
        mae = float(mean_absolute_error(yy_te, pred))
        rmse = float(root_mean_squared_error(yy_te, pred))
        r2 = float(r2_score(yy_te, pred))
        reg_scores[name] = {"mae_t_ha": round(mae, 4), "rmse_t_ha": round(rmse, 4), "r2": round(r2, 4)}
        reg_fitted[name] = pipe
        print(f"  [rendement] {name}: MAE={mae:.4f} RMSE={rmse:.4f} R²={r2:.4f}")
    best_reg_name = max(reg_scores, key=lambda k: reg_scores[k]["r2"])
    reg = reg_fitted[best_reg_name]
    reg_meta = {
        "model": best_reg_name,
        "n_samples": int(len(df)),
        "n_features": int(X.shape[1]),
        "features": AGRO_FEATURES,
        "test_size": int(len(X_te)),
        **{k: v for k, v in reg_scores[best_reg_name].items()},
        "candidates": reg_scores,
        "data_note": "Cible = rendement vérifié du référentiel × facteur score/90 + bruit interannuel borné. Indicatif, pas une prévision de récolte.",
        "trained_at_version": "5.0.0",
    }
    reg._senekela_meta = reg_meta
    art_reg = _save(reg, "crop_yield_model.pkl")

    scaler = StandardScaler().fit(X_tr)
    art_scaler = _save(scaler, "scaler.pkl")
    print(f"  -> régressement retenu: {best_reg_name} en {time.time() - t0:.1f}s")
    return {
        "crop_type": {**clf_meta, "artifact": art_clf},
        "crop_yield": {**reg_meta, "artifact": art_reg},
        "agro_scaler": {"features": AGRO_FEATURES, "artifact": art_scaler},
        "dataset": {"rows": int(len(df)), "source": "senekela.db / agro_reference.json v3.1", "samples_per_context": int(samples_per_context)},
    }


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    print("Entraînement complet SENEKELA IA v5 (données synthétiques calibrées)…")
    reports = {}
    reports.update(train_leaf(n_per_class=20000))
    reports.update(train_agro(samples_per_context=60))
    global_report = {
        "version": "5.0.0",
        "honesty_note": "Modèles réels entraînés sur des jeux synthétiques calibrés par le référentiel agronomique vérifié. Résultats indicatifs : ne remplacent pas de vraies photos étiquetées, des essais de terrain ou l'avis d'un agent agricole.",
        "models": reports,
    }
    REPORT_PATH.write_text(json.dumps(global_report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Rapport :", REPORT_PATH)
    for name, r in reports.items():
        art = r.get("artifact", {})
        print(f"  {name}: {art.get('file')} {art.get('bytes', 0) / 1e6:.1f} Mo")


if __name__ == "__main__":
    main()
