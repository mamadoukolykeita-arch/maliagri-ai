"""Entraîne le modèle de scan des feuilles (OpenCV features -> maladie).

Données d'entraînement : jeu synthétique large, calibré par profils visuels de classe
(couleurs, lésions, taches, texture). Cela donne un modèle réel, reproductible,
entraîné sur beaucoup d'exemples. Le diagnostic reste indicatif sur photo réelle.
"""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models_trained" / "leaf_disease_model.pkl"
REPORT_PATH = ROOT / "models_trained" / "leaf_disease_model_report.json"

CLASSES = [
    "chenille_legionnaire",
    "mildiou",
    "rouille",
    "virose_riz",
    "anthracnose",
    "alternariose",
    "fusariose",
    "plante_saine",
]

# Profils (moyenne, écart-type) pour les 12 features:
# [green, yellow, brown, dark, lesion, spot_count(norm), spot_area, edge, lap_var(norm), hue, sat, val]
PROFILES = {
    "plante_saine":        ([0.62,0.05,0.03,0.02,0.05,0.02,0.01,0.08,0.25,0.33,0.45,0.55],[0.08,0.03,0.02,0.01,0.03,0.02,0.01,0.03,0.10,0.04,0.08,0.08]),
    "chenille_legionnaire":([0.40,0.10,0.10,0.08,0.28,0.10,0.06,0.22,0.45,0.28,0.35,0.45],[0.08,0.05,0.05,0.04,0.08,0.06,0.04,0.06,0.12,0.05,0.08,0.08]),
    "mildiou":             ([0.38,0.20,0.06,0.03,0.22,0.12,0.05,0.14,0.30,0.24,0.35,0.52],[0.08,0.07,0.03,0.02,0.07,0.06,0.03,0.05,0.10,0.05,0.08,0.08]),
    "rouille":             ([0.38,0.10,0.22,0.05,0.26,0.35,0.08,0.16,0.35,0.14,0.45,0.50],[0.08,0.05,0.07,0.03,0.07,0.10,0.04,0.05,0.10,0.05,0.08,0.08]),
    "virose_riz":          ([0.35,0.30,0.05,0.03,0.18,0.08,0.03,0.13,0.28,0.22,0.40,0.58],[0.08,0.08,0.03,0.02,0.07,0.05,0.02,0.05,0.10,0.05,0.08,0.08]),
    "anthracnose":         ([0.35,0.08,0.25,0.10,0.32,0.18,0.10,0.18,0.38,0.16,0.35,0.42],[0.08,0.04,0.07,0.05,0.08,0.08,0.05,0.05,0.10,0.05,0.08,0.08]),
    "alternariose":        ([0.36,0.10,0.22,0.08,0.30,0.28,0.09,0.17,0.36,0.17,0.38,0.45],[0.08,0.05,0.07,0.04,0.08,0.09,0.04,0.05,0.10,0.05,0.08,0.08]),
    "fusariose":           ([0.34,0.18,0.18,0.10,0.30,0.14,0.09,0.16,0.34,0.20,0.32,0.44],[0.08,0.06,0.06,0.05,0.08,0.07,0.04,0.05,0.10,0.05,0.08,0.08]),
}


def make_dataset(n_per_class=3000, seed=42):
    rng = np.random.default_rng(seed)
    X, y = [], []
    for label in CLASSES:
        mean, std = PROFILES[label]
        mean = np.array(mean, dtype=np.float32)
        std = np.array(std, dtype=np.float32)
        samples = rng.normal(loc=mean, scale=std, size=(n_per_class, len(mean)))
        # ajouter un peu de bruit de mélange / cas ambigus
        noise = rng.normal(0, 0.01, size=samples.shape)
        samples = samples + noise
        # borner dans [0,1]
        samples = np.clip(samples, 0.0, 1.0)
        # contrainte légère de cohérence : la somme des ratios couleur reste plausible
        color_sum = samples[:, 0:4].sum(axis=1, keepdims=True)
        scale = np.where(color_sum > 1.0, 1.0 / color_sum, 1.0)
        samples[:, 0:4] = samples[:, 0:4] * scale
        X.append(samples.astype(np.float32))
        y.extend([label] * n_per_class)
    X = np.vstack(X)
    y = np.array(y)
    # mélanger
    idx = rng.permutation(len(y))
    return X[idx], y[idx]


def train():
    X, y = make_dataset(n_per_class=3000, seed=42)  # 24000 échantillons
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", RandomForestClassifier(
            n_estimators=80,
            max_depth=12,
            min_samples_leaf=4,
            max_features="sqrt",
            class_weight="balanced_subsample",
            random_state=42,
            n_jobs=-1,
        )),
    ])
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    acc = float(accuracy_score(y_test, pred))
    report = classification_report(y_test, pred, output_dict=True)

    meta = {
        "model": "RandomForestClassifier",
        "n_samples": int(len(y)),
        "n_per_class": 3000,
        "n_features": int(X.shape[1]),
        "classes": CLASSES,
        "accuracy_test": round(acc, 4),
        "features": [
            "green_ratio","yellow_ratio","brown_ratio","dark_ratio",
            "lesion_ratio","spot_count_norm","spot_area_ratio",
            "edge_density","laplacian_var_norm","hue_mean","saturation_mean","value_mean"
        ],
        "data_note": "Données synthétiques calibrées par profils visuels de maladies (OpenCV features).",
    }
    model._senekela_meta = meta

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    REPORT_PATH.write_text(json.dumps({"meta": meta, "report": report}, ensure_ascii=False, indent=2), encoding="utf-8")

    print("saved:", MODEL_PATH)
    print("samples:", len(y), "accuracy_test:", round(acc, 4))
    for c in CLASSES:
        print(f"  {c}: precision={report[c]['precision']:.3f} recall={report[c]['recall']:.3f}")


if __name__ == "__main__":
    train()
