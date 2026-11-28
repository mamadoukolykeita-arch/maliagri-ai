"""Tests de fumée de l'API MaliAgri AI.

Lancer depuis le dossier backend :
    venv/bin/python -m unittest discover -s tests -v
"""
import unittest

from fastapi.testclient import TestClient

from app.main import app


class TestMaliAgriAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_01_root_et_health(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        h = self.client.get("/health")
        self.assertEqual(h.status_code, 200)
        self.assertEqual(h.json()["status"], "healthy")

    def test_02_regions_et_sols(self):
        regions = self.client.get("/api/prediction/regions").json()
        self.assertEqual(len(regions), 10)
        self.assertIn("Sikasso", regions)
        soils = self.client.get("/api/prediction/soils").json()
        self.assertEqual(len(soils), 5)

    def test_03_prediction(self):
        payload = {
            "region": "Sikasso",
            "soil": "Argilo-limoneux",
            "area_ha": 2.0,
            "budget_fcfa": 500000,
            "season": "Hivernage (Saison des pluies)",
        }
        r = self.client.post("/api/prediction/predict", json=payload)
        self.assertEqual(r.status_code, 200, r.text)
        data = r.json()
        self.assertIn("primary_recommendation", data)
        self.assertIn("all_recommendations", data)
        self.assertGreaterEqual(len(data["all_recommendations"]), 1)
        first = data["primary_recommendation"]
        self.assertIn("crop", first)
        self.assertIn("estimated_net_profit_fcfa", first)
        self.assertGreater(first["compatibility_score"], 0)

    def test_04_maladie(self):
        r = self.client.post("/api/disease/analyze", data={"sample_id": "chenille_legionnaire"})
        self.assertEqual(r.status_code, 200, r.text)
        data = r.json()
        self.assertEqual(data["status"], "success")
        diag = data["diagnosis"]
        self.assertIn("Chenille", diag["disease_name"])
        self.assertTrue(diag["organic_treatment"])
        self.assertTrue(diag["chemical_treatment"])

    def test_05_routes_presentes(self):
        paths = set(app.openapi()["paths"])
        for p in ["/api/prediction/predict", "/api/disease/analyze",
                  "/api/weather/{region}", "/api/ngrok/tunnel", "/api/ngrok/start"]:
            self.assertIn(p, paths)

    def test_06_modele_entraine(self):
        from app.models.crop_predictor import CropPredictor
        from app.services.ml_engine import engine

        self.assertIsNotNone(engine.predictor)
        predictor = CropPredictor()
        for name in ("crop_yield_model.pkl", "crop_type_model.pkl", "scaler.pkl"):
            path = predictor.model_path / name
            self.assertGreater(path.stat().st_size, 0, f"{name} est vide")

        r = self.client.post("/api/prediction/predict", json={
            "region": "Sikasso", "soil": "Argilo-limoneux", "area_ha": 2.0,
            "budget_fcfa": 500000, "season": "Hivernage (Saison des pluies)",
        })
        data = r.json()
        self.assertTrue(data["model"]["used"])
        self.assertGreater(data["model"]["confidence_percent"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
