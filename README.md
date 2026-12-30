# SENEKELA IA 🌱

Assistant agronomique du Mali : **recommandation de cultures**, **scan de feuille (OpenCV)**, **assistant vocal documentaire (RAG)**, **calendrier cultural & alertes par zone**, **prix des marchés datés**, **météo**, **mode hors ligne** et **alertes SMS**.

Lien public officiel : **https://senekela-ia.onrender.com**

---

## Fonctionnalités

- **Recommandation de culture** : moteur déterministe et explicable (région, sol, saison, pluviométrie, température, budget) → score, rendement, coût, revenu, bénéfice net, ROI, fenêtre de semis, alertes budget/irrigation, **source + niveau de confiance + orientation agent**, historique SQLite et export CSV.
- **Diagnostic des maladies par photo (OpenCV + modèle entraîné)** : extraction d'indicateurs visuels (vert/jaune/brun, lésions, taches, bords, netteté, HSV) + `HistGradientBoosting` retenu parmi 3 algorithmes sur **320 000 échantillons** (8 classes, précision test ≈ 81,5 %, validation croisée + comparaison ensemble), fusion avec symptômes/culture, contrôle de qualité de la photo, traitements biologique/chimique, prévention, **sources + confiance + orientation vers un agent avant tout pesticide**. Résultat indicatif.
- **Assistant vocal RAG** : entrée à la voix (Web Speech API `fr-FR`) ou au clavier, réponse vocale optionnelle ; les réponses sont construites **exclusivement à partir des documents vérifiés et données structurées** du référentiel, avec citations (titre, origine, date, pertinence), niveau de confiance et orientation agent (surtout pesticides). Aucune réponse inventée.
- **Calendrier cultural & alertes par zone** : fenêtres de semis par région et saison, alertes agroclimatiques/phytosanitaires datées (chaleur, pluie, sécheresse, vent, risque foliaire, prudence pesticide, date des prix), chacune avec source et confiance.
- **Prix des marchés par région** : prix producteurs indicatifs FCFA/kg, marché de référence, **date de relevé**, source et mise en garde (vérifier le cours du jour).
- **Météo** : climatologie saisonnière déterministe par région + option `?live=true` (Open-Meteo si disponible), avec source et confiance ; avis officiels = DNM du Mali.
- **Mode hors ligne (PWA)** : service worker + cache local du référentiel, des calendriers, des prix et des derniers résultats ; mention explicite des fonctions nécessitant une connexion (scan photo, RAG, SMS).
- **Alertes SMS** : inscription avec **consentement explicite** et désinscription, enregistrée en SQLite. Envoi réel uniquement si un fournisseur est configuré (`TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM`) ; sinon l'API et l'UI affichent clairement **« SMS non configuré »** + aperçu du message, sans prétendre l'avoir envoyé.

Pas de `random.choice`, pas de valeurs météo aléatoires, pas de fallback JS qui recalcule à côté de l'API.

---

## Base de données

- Source de référence : `backend/data/agro_reference.json` (v3.1).
- Base SQLite : `backend/data/senekela.db`, générée et validée par `backend/scripts/build_database.py` :
  - 20 régions du Mali, 5 sols, 20 cultures, 120 scores région/culture, 30 calendriers, 8 maladies, 8 tags de symptômes, 10 profils météo, **47 prix de marché datés**, **9 documents sources RAG**, historique des analyses et abonnés SMS.
- Exports CSV/GeoJSON : `crop_data.csv`, `soil_data.csv`, `market_prices.csv`, `mali_geojson.json`.

---

## Entraînement de tous les modèles (v6.1)

```bash
cd backend
venv/bin/python scripts/train_all_models.py
```

Trois modèles réels sont entraînés, comparés (RandomForest, ExtraTrees, HistGradientBoosting, MLP) puis validés par **validation croisée 3 plis** + **jeu de test séparé (20 %)** :

| Artefact | Rôle | Jeu | Résultat test | CV |
| --- | --- | --- | --- | --- |
| `leaf_disease_model.pkl` | Scan de feuille (12 features OpenCV, 8 classes) | 320 000 | accuracy 0,8153 · macro-F1 0,8155 | macro-F1 0,8029 |
| `crop_type_model.pkl` | Choix de culture (10 features agro) | 22 500 | accuracy 1,0000 · macro-F1 1,0000 | macro-F1 1,0000 |
| `crop_yield_model.pkl` | Rendement indicatif (t/ha) | 22 500 | MAE 0,1058 · RMSE 0,1410 · R² 0,9991 | R² 0,9988 |

- Script complet : `backend/scripts/train_all_models.py` ; détails : `backend/models_trained/README.md`.
- Rapport machine-readable : `backend/models_trained/training_report.json`, consultable via `GET /api/models`.
- Features OpenCV : `backend/app/services/leaf_scanner.py` ; wrapper agro : `backend/app/models/crop_predictor.py`.
- Jeux synthétiques calibrés sur le référentiel vérifié : résultats **indicatifs**. Pour une précision terrain maximale, remplacer par de **vraies photos étiquetées** et des relevés de rendement réels puis ré-entraîner.

---

## Démarrage local

```bash
cd backend
venv/bin/python -m uvicorn app.main:app --reload --port 8000
# ouvrir http://localhost:8000
```

Développement frontend : `cd frontend && npm run dev`
Tests : `cd backend && venv/bin/python -m unittest discover -s tests -v`

---

## Déploiement

Render construit l'image Docker (`Dockerfile`) depuis ce dépôt et sert l'API + le frontend sur le même port. Le service s'appelle `senekela-ia` et l'URL officielle est `https://senekela-ia.onrender.com`. Détails : `DEPLOY_CLOUD.md`, `LIEN_PARTAGE.txt`.
