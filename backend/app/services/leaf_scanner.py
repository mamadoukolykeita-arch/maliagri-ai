"""Scan de feuille par OpenCV + modèle ML entraîné (features couleur/texture/lésions).

Le modèle est entraîné sur un jeu de données généré (features visuelles par classe).
Le diagnostic reste indicatif : il combine l'analyse image et, si fournis, les symptômes/culture.
"""
from __future__ import annotations

import io
from pathlib import Path

import cv2
import joblib
import numpy as np
from PIL import Image

MODEL_PATH = Path(__file__).resolve().parents[2] / "models_trained" / "leaf_disease_model.pkl"
MAX_IMAGE_BYTES = 8 * 1024 * 1024


class SoftVoteEnsemble:
    """Ensemble soft-voting : moyenne les probabilités de plusieurs modèles."""

    def __init__(self, models: dict[str, object], classes: list[str]):
        self.models = models
        self.classes_ = np.array(classes)
        self._name = f"Ensemble ({', '.join(models.keys())})"

    def predict_proba(self, X):
        probas = []
        for m in self.models.values():
            p = np.asarray(m.predict_proba(X), dtype=np.float32)
            if hasattr(m, "classes_") and list(m.classes_) != list(self.classes_):
                aligned = np.zeros((len(X), len(self.classes_)), dtype=np.float32)
                idx = {c: i for i, c in enumerate(m.classes_)}
                for j, c in enumerate(self.classes_):
                    if c in idx:
                        aligned[:, j] = p[:, idx[c]]
                p = aligned
            probas.append(p)
        avg = np.mean(probas, axis=0)
        s = avg.sum(axis=1, keepdims=True)
        s[s == 0] = 1.0
        return avg / s

    def predict(self, X):
        p = self.predict_proba(X)
        return self.classes_[np.argmax(p, axis=1)]

# Ordre des classes (doit correspondre à l'entraînement)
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

FEATURE_NAMES = [
    "green_ratio", "yellow_ratio", "brown_ratio", "dark_ratio",
    "lesion_ratio", "spot_count", "spot_area_ratio",
    "edge_density", "laplacian_var", "hue_mean", "saturation_mean", "value_mean",
]


def _load_image(image_bytes: bytes) -> np.ndarray:
    if not image_bytes:
        raise ValueError("Aucune image fournie")
    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise ValueError("Image trop volumineuse (maximum 8 Mo)")
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    except Exception as exc:
        raise ValueError(f"Image illisible : {exc}") from exc
    arr = np.array(img)
    if arr.size == 0:
        raise ValueError("Image vide")
    return arr


def extract_features(image_bytes: bytes) -> dict:
    """Extrait des indicateurs visuels réels (OpenCV) d'une photo de feuille."""
    rgb = _load_image(image_bytes)
    # redimensionner pour stabiliser les mesures
    h, w = rgb.shape[:2]
    scale = 512 / max(h, w) if max(h, w) > 512 else 1.0
    if scale != 1.0:
        rgb = cv2.resize(rgb, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

    H, S, V = cv2.split(hsv)
    total = float(H.size)

    # masques couleur (HSV OpenCV: H 0-179)
    green = cv2.inRange(hsv, (25, 25, 20), (95, 255, 255))
    yellow = cv2.inRange(hsv, (15, 35, 40), (35, 255, 255))
    brown = cv2.inRange(hsv, (5, 25, 15), (25, 200, 200))
    dark = cv2.inRange(hsv, (0, 0, 0), (179, 255, 60))
    # lésions = zones ni vert sain ni fond très clair
    healthy = cv2.inRange(hsv, (30, 30, 35), (90, 255, 255))
    lesion = cv2.bitwise_and(cv2.bitwise_not(healthy), cv2.inRange(hsv, (0, 20, 20), (179, 255, 245)))

    green_ratio = float(np.count_nonzero(green)) / total
    yellow_ratio = float(np.count_nonzero(yellow)) / total
    brown_ratio = float(np.count_nonzero(brown)) / total
    dark_ratio = float(np.count_nonzero(dark)) / total
    lesion_ratio = float(np.count_nonzero(lesion)) / total

    # taches/lésions (contours sur masque lésion)
    kernel = np.ones((3, 3), np.uint8)
    lesion_clean = cv2.morphologyEx(lesion, cv2.MORPH_OPEN, kernel, iterations=1)
    lesion_clean = cv2.morphologyEx(lesion_clean, cv2.MORPH_CLOSE, kernel, iterations=1)
    contours, _ = cv2.findContours(lesion_clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = max(20.0, total * 0.0002)
    spots = [c for c in contours if cv2.contourArea(c) >= min_area]
    spot_count = float(len(spots))
    spot_area_ratio = float(sum(cv2.contourArea(c) for c in spots)) / total

    # texture / bords
    edges = cv2.Canny(gray, 40, 120)
    edge_density = float(np.count_nonzero(edges)) / total
    laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())

    hue_mean = float(np.mean(H)) / 179.0
    saturation_mean = float(np.mean(S)) / 255.0
    value_mean = float(np.mean(V)) / 255.0

    vector = np.array([
        green_ratio, yellow_ratio, brown_ratio, dark_ratio,
        lesion_ratio, min(spot_count, 200.0) / 200.0, spot_area_ratio,
        edge_density, min(laplacian_var, 2000.0) / 2000.0, hue_mean, saturation_mean, value_mean,
    ], dtype=np.float32)

    # qualité de prise de vue (contrôles déterministes, pas de hasard)
    quality_issues = []
    if min(rgb.shape[:2]) < 120:
        quality_issues.append("Image trop petite")
    if laplacian_var < 25:
        quality_issues.append("Photo floue")
    if value_mean < 0.15:
        quality_issues.append("Photo trop sombre")
    if value_mean > 0.96:
        quality_issues.append("Photo surexposée")
    if (green_ratio + yellow_ratio + brown_ratio) < 0.20:
        quality_issues.append("Feuille peu visible (cadrage ou fond)")
    quality = {"level": "Bon" if not quality_issues else ("Moyen" if len(quality_issues) == 1 else "Faible"),
               "issues": quality_issues}

    # indicateurs lisibles
    return {
        "vector": vector,
        "image": {"width": int(rgb.shape[1]), "height": int(rgb.shape[0])},
        "quality": quality,
        "indicators": {
            "green_ratio": round(green_ratio * 100, 1),
            "yellow_ratio": round(yellow_ratio * 100, 1),
            "brown_ratio": round(brown_ratio * 100, 1),
            "lesion_ratio": round(lesion_ratio * 100, 1),
            "spot_count": int(len(spots)),
            "spot_area_ratio": round(spot_area_ratio * 100, 2),
            "edge_density": round(edge_density * 100, 2),
            "sharpness": round(min(laplacian_var, 2000.0), 1),
        },
    }


class LeafScanner:
    def __init__(self):
        self._model = None
        self._load_error = None

    def _load(self):
        if self._model is None and self._load_error is None:
            if MODEL_PATH.exists():
                try:
                    self._model = joblib.load(MODEL_PATH)
                except Exception as exc:
                    self._load_error = str(exc)
            else:
                self._load_error = "Modèle de scan non trouvé (exécuter l'entraînement)."
        return self._model

    @property
    def available(self) -> bool:
        return self._load() is not None

    def model_info(self) -> dict:
        model = self._load()
        meta = getattr(model, "_senekela_meta", None) if model else None
        return {
            "available": model is not None,
            "model_path": str(MODEL_PATH),
            "classes": CLASSES,
            "meta": meta,
            "error": self._load_error,
        }

    def predict(self, image_bytes: bytes) -> dict:
        features = extract_features(image_bytes)
        model = self._load()
        probs = None
        if model is not None:
            proba = model.predict_proba([features["vector"]])[0]
            probs = {cls: float(p) for cls, p in zip(model.classes_, proba)}
        else:
            # repli heuristique (pas de random) basé sur les ratios
            probs = self._heuristic(features["indicators"])
        ranked = sorted(probs.items(), key=lambda x: x[1], reverse=True)
        top_id, top_p = ranked[0]
        return {
            "top_id": top_id,
            "top_confidence": round(top_p * 100, 1),
            "probabilities": {k: round(v * 100, 2) for k, v in ranked},
            "features": features["indicators"],
            "image": features["image"],
            "quality": features["quality"],
            "model": self.model_info(),
        }

    def _heuristic(self, ind: dict) -> dict:
        # Heuristique simple déterministe (secours uniquement)
        g, y, b, lesion, spots = ind["green_ratio"], ind["yellow_ratio"], ind["brown_ratio"], ind["lesion_ratio"], ind["spot_count"]
        scores = {c: 0.01 for c in CLASSES}
        scores["plante_saine"] = 0.2 + g * 0.01 - lesion * 0.01
        scores["rouille"] = 0.05 + b * 0.03 + spots * 0.002
        scores["mildiou"] = 0.05 + y * 0.03 + lesion * 0.005
        scores["chenille_legionnaire"] = 0.05 + ind["edge_density"] * 0.01 + lesion * 0.003
        scores["anthracnose"] = 0.05 + b * 0.02 + lesion * 0.008
        scores["alternariose"] = 0.05 + b * 0.015 + spots * 0.003
        scores["fusariose"] = 0.05 + y * 0.01 + b * 0.02
        scores["virose_riz"] = 0.04 + y * 0.025
        total = sum(max(0.0, v) for v in scores.values())
        return {k: max(0.0, v) / total for k, v in scores.items()}

    def train_from_feedback(self, feedback_rows: list[dict], base_n_per_class: int = 1200) -> dict:
        """Ré-entraîne le modèle en combinant le jeu calibré + retours confirmés.

        Chaque ligne: {"features": {indicateurs...}, "label": "<classe>"}.
        Les retours sont sur-échantillonnés pour peser face au jeu synthétique.
        """
        model = self._load()
        if model is None:
            raise RuntimeError("Modèle de base indisponible pour le ré-entraînement.")
        # dataset calibré de base (import local pour éviter dépendance au démarrage)
        import importlib.util, sys as _sys
        script = Path(__file__).resolve().parents[2] / "scripts" / "train_all_models.py"
        spec = importlib.util.spec_from_file_location("_senekela_train", script)
        mod = importlib.util.module_from_spec(spec)
        _sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        X_base, y_base = mod.build_leaf_dataset(n_per_class=base_n_per_class)
        X_fb, y_fb = [], []
        for row in feedback_rows:
            feat = row.get("features") or {}
            label = row.get("label")
            if label not in CLASSES or not isinstance(feat, dict):
                continue
            try:
                green = float(feat.get("green_ratio", 0)) / 100.0
                yellow = float(feat.get("yellow_ratio", 0)) / 100.0
                brown = float(feat.get("brown_ratio", 0)) / 100.0
                dark = max(0.0, 1.0 - green - yellow - brown - 0.05)
                lesion = float(feat.get("lesion_ratio", 0)) / 100.0
                spot_count_norm = min(float(feat.get("spot_count", 0)), 200.0) / 200.0
                spot_area = float(feat.get("spot_area_ratio", 0)) / 100.0
                edge = float(feat.get("edge_density", 0)) / 100.0
                sharp = min(float(feat.get("sharpness", 0)), 2000.0) / 2000.0
                hue = float(feat.get("hue_mean", 0.25))
                sat = float(feat.get("saturation_mean", 0.4))
                valm = float(feat.get("value_mean", 0.5))
                vec = [green, yellow, brown, dark, lesion, spot_count_norm, spot_area, edge, sharp, hue, sat, valm]
            except Exception:
                continue
            if len(vec) == 12:
                X_fb.append(vec); y_fb.append(label)
        if len(X_fb) < 3:
            raise ValueError("Pas assez de retours valides pour ré-entraîner (minimum 3).")
        repeat = max(5, base_n_per_class // max(1, len(X_fb)))
        X_fb_arr = np.array(X_fb, dtype=np.float32).repeat(repeat, axis=0)
        y_fb_arr = np.array(y_fb).repeat(repeat)
        X = np.vstack([X_base, X_fb_arr]).astype(np.float32)
        y = np.concatenate([y_base, y_fb_arr])
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.neural_network import MLPClassifier
        from sklearn.model_selection import train_test_split
        from sklearn.metrics import accuracy_score, f1_score
        clf = Pipeline([
            ("scaler", StandardScaler()),
            ("clf", MLPClassifier(hidden_layer_sizes=(128, 64), alpha=1e-3, learning_rate_init=1e-3,
                                   batch_size=256, early_stopping=True, validation_fraction=0.1,
                                   n_iter_no_change=12, max_iter=120, random_state=2026)),
        ])
        X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=2026)
        clf.fit(X_tr, y_tr)
        pred = clf.predict(X_te)
        meta = dict(getattr(model, "_senekela_meta", {}) or {})
        meta.update({
            "model": "Réseau de neurones (MLP 128-64) + retours terrain",
            "n_samples": int(len(y)),
            "n_feedback": int(len(feedback_rows)),
            "feedback_rows_used": int(len(y_fb)),
            "accuracy_test": round(float(accuracy_score(y_te, pred)), 4),
            "macro_f1_test": round(float(f1_score(y_te, pred, average="macro")), 4),
            "data_note": "Modèle recalibré avec des retours confirmés + jeu synthétique calibré. Indicatif : les retours ne remplacent pas un jeu de photos terrain expertisé.",
            "trained_at_version": "6.1.0",
        })
        clf._senekela_meta = meta
        joblib.dump(clf, MODEL_PATH, compress=3)
        self._model = clf
        self._load_error = None
        return meta


leaf_scanner = LeafScanner()
