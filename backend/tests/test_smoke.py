"""Tests de fumée de l'API SENEKELA IA (v5)."""
import unittest

from fastapi.testclient import TestClient

from app.main import app


class TestSENEKELAAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_01_health(self):
        h = self.client.get("/health")
        self.assertEqual(h.status_code, 200)
        data = h.json()
        self.assertEqual(data["status"], "healthy")
        self.assertIn("SENEKELA", data.get("service","SENEKELA"))

    def test_02_reference_regions_soils(self):
        ref = self.client.get("/api/reference")
        self.assertEqual(ref.status_code, 200)
        data = ref.json()
        self.assertGreaterEqual(len(data["regions"]), 10)
        self.assertEqual(len(data["soils"]), 5)
        self.assertGreaterEqual(len(data["crops"]), 12)
        self.assertTrue(any(r["name"] == "Sikasso" for r in data["regions"]))

        regions = self.client.get("/api/prediction/regions").json()
        self.assertGreaterEqual(len(regions), 10)
        self.assertIn("Sikasso", regions)
        soils = self.client.get("/api/prediction/soils").json()
        self.assertEqual(len(soils), 5)

    def test_03_prediction_deterministe(self):
        payload = {
            "region": "Sikasso",
            "soil": "Argilo-limoneux",
            "area_ha": 2.0,
            "budget_fcfa": 500000,
            "season": "Hivernage (Saison des pluies)",
        }
        r1 = self.client.post("/api/prediction/predict", json=payload)
        r2 = self.client.post("/api/prediction/predict", json=payload)
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(r2.status_code, 200, r2.text)
        d1 = r1.json()["primary_recommendation"]
        d2 = r2.json()["primary_recommendation"]
        self.assertEqual(d1["crop"], d2["crop"])
        self.assertEqual(d1["compatibility_score"], d2["compatibility_score"])
        self.assertGreater(d1["compatibility_score"], 0)
        self.assertIn("estimated_net_profit_fcfa", d1)
        self.assertIn("warnings", d1)

    def test_04_weather(self):
        r = self.client.get("/api/weather/Sikasso")
        self.assertEqual(r.status_code, 200, r.text)
        data = r.json()
        self.assertEqual(data["region"], "Sikasso")
        self.assertIn("current", data)
        self.assertIn("forecast_7days", data)
        self.assertEqual(len(data["forecast_7days"]), 7)
        self.assertIn("source", data)

    def test_05_disease_diagnose(self):
        r = self.client.post("/api/disease/diagnose", json={"crop": "Maïs", "symptoms": ["trous_cornet"]})
        self.assertEqual(r.status_code, 200, r.text)
        data = r.json()
        self.assertEqual(data["status"], "success")
        diag = data["diagnosis"]
        self.assertIn("Chenille", diag["disease_name"])
        self.assertTrue(diag["organic_treatment"])
        self.assertTrue(diag["prevention"])
        self.assertGreater(diag["confidence_score"], 0)

    def test_06_analyses_crud(self):
        payload = {
            "region": "Sikasso",
            "soil": "Argilo-limoneux",
            "area_ha": 2.0,
            "budget_fcfa": 500000,
            "season": "Hivernage (Saison des pluies)",
            "recommended_crop": "Maïs",
            "compatibility_score": 90,
            "estimated_net_profit_fcfa": 100000,
        }
        s = self.client.post("/api/analyses", json=payload)
        self.assertEqual(s.status_code, 201, s.text)
        aid = s.json()["id"]

        lst = self.client.get("/api/analyses?limit=10")
        self.assertEqual(lst.status_code, 200)
        self.assertTrue(any(a["id"] == aid for a in lst.json()))

        ex = self.client.get("/api/analyses/export.csv")
        self.assertEqual(ex.status_code, 200)
        self.assertIn("text/csv", ex.headers.get("content-type", ""))
        self.assertIn("recommended_crop", ex.text)

        d = self.client.delete(f"/api/analyses/{aid}")
        self.assertEqual(d.status_code, 200)
        self.assertEqual(d.json()["status"], "deleted")

    def test_07_routes_presentes(self):
        paths = set(app.openapi()["paths"])
        for p in ["/api/reference", "/api/prediction/predict", "/api/disease/analyze",
                  "/api/disease/diagnose", "/api/weather/{region}", "/api/analyses",
                  "/api/markets", "/api/alerts", "/api/assistant/ask", "/api/assistant/documents",
                  "/api/sms/status", "/api/sms/subscribe", "/api/sms/send"]:
            self.assertIn(p, paths)

    def test_08_source_et_confiance(self):
        p = self.client.post("/api/prediction/predict", json={
            "region": "Sikasso", "soil": "Argilo-limoneux", "area_ha": 2,
            "budget_fcfa": 500000, "season": "Hivernage (Saison des pluies)"}).json()
        top = p["primary_recommendation"]
        self.assertIn("source", top)
        self.assertIn("reference", top["source"])
        self.assertIn("confidence", top)
        self.assertIn("level", top["confidence"])
        self.assertIn("agent_referral_message", p["method"])

        d = self.client.post("/api/disease/diagnose", json={"crop": "Maïs", "symptoms": ["trous_cornet"]}).json()["diagnosis"]
        self.assertIn("source", d)
        self.assertIn("confidence", d)
        self.assertTrue(d["agent_referral"]["pesticide_warning"])

        w = self.client.get("/api/weather/Sikasso").json()
        self.assertIn("source_detail", w)
        self.assertIn("confidence", w)

    def test_09_marches_dates(self):
        r = self.client.get("/api/markets?region=Sikasso")
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertGreaterEqual(d["count"], 4)
        for p in d["prices"]:
            self.assertIn("survey_date", p)
            self.assertIn("market", p)
            self.assertIn("source", p)
            self.assertGreater(p["price_fcfa_kg"], 0)

    def test_10_alertes_par_zone(self):
        r = self.client.get("/api/alerts?region=Sikasso")
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertEqual(d["region"], "Sikasso")
        self.assertGreater(d["count"], 0)
        for a in d["alerts"]:
            self.assertIn("source", a)
            self.assertIn("confidence", a)
            self.assertIn("agent_referral", a)
        self.assertEqual(self.client.get("/api/alerts?region=Inconnue").status_code, 404)

    def test_11_assistant_rag(self):
        docs = self.client.get("/api/assistant/documents")
        self.assertEqual(docs.status_code, 200)
        self.assertGreaterEqual(len(docs.json()), 5)
        r = self.client.post("/api/assistant/ask", json={
            "question": "Quand semer le maïs à Sikasso et quels pesticides utiliser ?"})
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertEqual(d["status"], "success")
        self.assertIn("Calendrier cultural de Sikasso", d["answer"])
        self.assertGreaterEqual(len(d["sources"]), 2)
        self.assertIn("confidence", d)
        self.assertTrue(d["agent_referral"]["required"])
        self.assertTrue(d["agent_referral"]["pesticide_warning"])
        self.assertIn("agent agricole", d["agent_referral"]["message"])

    def test_12_sms_consentement_et_honnêteté(self):
        no_consent = self.client.post("/api/sms/subscribe", json={
            "phone": "76123456", "region": "Sikasso", "consent": False})
        self.assertEqual(no_consent.status_code, 400)
        ok = self.client.post("/api/sms/subscribe", json={
            "phone": "76123456", "region": "Sikasso", "consent": True})
        self.assertEqual(ok.status_code, 201)
        phone = ok.json()["phone"]
        self.assertEqual(phone, "+22376123456")
        send = self.client.post("/api/sms/send", json={"phone": phone, "region": "Sikasso"})
        self.assertEqual(send.status_code, 200)
        d = send.json()
        self.assertIn("preview", d)
        if not d["configured"]:
            self.assertFalse(d["sent"])
            self.assertIn("non configuré", d["reason"])
        self.client.request("DELETE", "/api/sms/subscribe", json={"phone": phone, "region": "Sikasso", "consent": True})

    def test_13_modeles_entraines(self):
        r = self.client.get("/api/models")
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertIn(d["version"], ("6.0.0","6.1.0","6.2.0","6.3.0"))
        self.assertIn("synthétiques", d["honesty_note"])
        self.assertIn("validation croisée", (d.get("methodology") or "").lower())
        for key in ("leaf_disease", "crop_type", "crop_yield"):
            self.assertGreater(d[key]["n_samples"], 0, key)
        self.assertTrue(d["leaf_disease"]["available"])
        self.assertGreater(d["leaf_disease"]["accuracy_test"], 0.75)
        self.assertGreater(d["leaf_disease"]["cv_macro_f1_mean"], 0.75)
        self.assertGreater(d["crop_yield"]["r2"], 0.95)
        self.assertGreater(d["crop_yield"]["cv_r2_mean"], 0.95)
        self.assertIn("indicatifs", d["honesty_note"])

    def test_14_sources_officielles_mali_meteo(self):
        r = self.client.get("/api/official-alerts")
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertIn("malimeteo.ml", d["url"])
        self.assertIn("Mali-Météo", d["authority"])
        self.assertIn("checked_at", d)
        self.assertIn("active_alerts", d)
        self.assertIn("official_links", d)
        refs = self.client.get("/api/referrals")
        self.assertEqual(refs.status_code, 200)
        self.assertIn("phytosanitaire_opv", refs.json())

    def test_15_circuit_terrain_honnête(self):
        st = self.client.get("/api/field/status")
        self.assertEqual(st.status_code, 200)
        d = st.json()
        self.assertIn(d["model_validation"]["leaf_scan"], ("validé_terrain", "non_validé_terrain"))
        self.assertIn(d["model_validation"]["crop_yield"], ("validé_terrain", "non_validé_terrain"))
        self.assertIn("photos", d)
        self.assertIn("yields", d)
        ev = self.client.get("/api/field/evaluation")
        self.assertEqual(ev.status_code, 200)
        self.assertFalse(ev.json()["evaluable"])
        # Sans consentement explicite, aucun dépôt n'est accepté (et aucune donnée factice n'est créée)
        bad = self.client.post("/api/field/yields", json={
            "region": "Sikasso", "crop": "Maïs", "season": "Hivernage", "year": 2026,
            "area_ha": 1, "measured_yield_kg_ha": 2500, "measurement_method": "Pesée",
            "observed_date": "2026-10-01", "observer": "Test", "consent": False})
        self.assertEqual(bad.status_code, 400)
        # La revue agronome exige le jeton serveur
        rev = self.client.post("/api/field/photos/1/review", json={
            "reviewer": "Agronome", "token": "faux", "decision": "validated"})
        self.assertEqual(rev.status_code, 403)


if __name__ == "__main__":
    unittest.main(verbosity=2)
