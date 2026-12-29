"""Wrapper des modèles agronomiques entraînés SENEKELA IA v5.

Charge les artefacts réels produits par `scripts/train_all_models.py` :
  - crop_type_model.pkl  : classifieur Pipeline(StandardScaler + Estimateur) -> culture
  - crop_yield_model.pkl : régresseur Pipeline(StandardScaler + Estimateur) -> rendement t/ha
  - scaler.pkl           : standardiseur de référence (features agronomiques)

Les jeux d'entraînement sont synthétiques calibrés sur `agro_reference.json` /
`senekela.db`. Les prédictions sont indicatives ; la recommandation officielle
de l'API reste le moteur déterministe explicable `app/services/ml_engine.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

MODEL_DIR = Path(__file__).resolve().parents[2] / "models_trained"
AGRO_FEATURES = [
    "temperature", "rainfall", "soil_ph", "soil_type", "region",
    "season_dry", "budget_per_ha", "area_ha", "crop_encoded", "suitability_base",
]


class CropPredictor:
    def __init__(self, model_dir: Path | None = None):
        self.model_path = Path(model_dir) if model_dir else MODEL_DIR
        self.regressor = None
        self.classifier = None
        self.scaler = None
        self._load_error = None
        self._load()

    def _load(self):
        if self.regressor is not None and self.classifier is not None:
            return
        if self._load_error is not None:
            return
        try:
            self.regressor = joblib.load(self.model_path / "crop_yield_model.pkl")
            self.classifier = joblib.load(self.model_path / "crop_type_model.pkl")
            scaler_path = self.model_path / "scaler.pkl"
            if scaler_path.is_file():
                self.scaler = joblib.load(scaler_path)
        except Exception as exc:
            self._load_error = str(exc)

    @property
    def available(self) -> bool:
        self._load()
        return self.regressor is not None and self.classifier is not None

    def model_info(self) -> dict:
        self._load()
        report_path = self.model_path / "training_report.json"
        report = {}
        if report_path.is_file():
            try:
                report = json.loads(report_path.read_text(encoding="utf-8"))
            except Exception:
                report = {}
        return {
            "available": self.available,
            "features": AGRO_FEATURES,
            "crop_type": report.get("models", {}).get("crop_type", {}),
            "crop_yield": report.get("models", {}).get("crop_yield", {}),
            "error": self._load_error,
        }

    def predict(self, features: dict) -> dict:
        if not self.available:
            raise RuntimeError(f"Modèles agronomiques indisponibles : {self._load_error}")
        row = {key: float(features.get(key, 0.0)) for key in AGRO_FEATURES}
        X = pd.DataFrame([row], columns=AGRO_FEATURES)

        probabilities = self.classifier.predict_proba(X)[0]
        classes = list(self.classifier.classes_)
        ranked = sorted(zip(classes, probabilities), key=lambda kv: kv[1], reverse=True)
        crop_type = ranked[0][0]
        yield_pred = max(0.0, float(self.regressor.predict(X)[0]))

        return {
            "crop_type": crop_type,
            "yield_ton_ha": round(yield_pred, 2),
            "confidence": round(float(ranked[0][1]) * 100, 2),
            "all_crops": {str(c): round(float(p), 3) for c, p in ranked},
            "risks": self._calculate_risks(features, crop_type),
            "profit_cfa_ha": self._calculate_profit(crop_type, yield_pred),
            "note": "Prédiction indicative issue des modèles entraînés sur données synthétiques calibrées ; le conseil officiel utilise le moteur déterministe sourcé.",
        }

    def _calculate_risks(self, features: dict, crop_type: str):
        risks = []
        if features.get("rainfall", 999) < 500:
            risks.append({
                "type": "Sécheresse",
                "severity": "Élevé" if features.get("rainfall", 999) < 300 else "Moyen",
                "description": "Pluviométrie insuffisante",
            })
        if features.get("temperature", 0) > 32:
            risks.append({
                "type": "Maladies fongiques",
                "severity": "Élevé",
                "description": "Températures élevées favorisant les maladies",
            })
        ph = features.get("soil_ph", 6.8)
        if ph < 6.0 or ph > 7.5:
            risks.append({
                "type": "Acidité/Alcalinité du sol",
                "severity": "Moyen",
                "description": "pH du sol non optimal",
            })
        crop_risks = {
            "Riz": ["Pyriculariose", "Cicadelles"],
            "Maïs": ["Rouille", "Foreurs de tige"],
            "Sorgho": ["Mildiou", "Striga"],
            "Mil": ["Mildiou", "Chenilles"],
            "Arachide": ["Taches foliaires", "Rouille"],
            "Coton": ["Bactériose", "Altises"],
            "Manioc": ["Virale", "Acariens"],
        }
        for disease in crop_risks.get(crop_type, []):
            risks.append({
                "type": disease,
                "severity": "Possible",
                "description": f"Risque de {disease} pour le {crop_type}",
            })
        return risks

    def _calculate_profit(self, crop_type, yield_ton):
        base_profits = {
            "Riz": 180000, "Maïs": 160000, "Sorgho": 150000, "Mil": 140000,
            "Arachide": 200000, "Coton": 170000, "Manioc": 190000,
        }
        base = base_profits.get(crop_type, 150000)
        return round(float(base * yield_ton / 2.5), 0)


crop_predictor = CropPredictor()
