# SENEKELA IA 🌱

Assistant agronomique du Mali : **recommandation de cultures**, **scan de feuille**, **diagnostic par symptômes**, **repères par région**, **météo**, **historique des analyses**.

Lien public stable (compatible QR code existant) : **https://maliagri-ai.onrender.com**

---

## Fonctionnalités

- **Recommandation de culture** : moteur déterministe et explicable basé sur un référentiel vérifié (région, sol, saison, pluviométrie, température, budget). Affiche score, rendement estimé, coût, revenu, bénéfice net, ROI, budget insuffisant / irrigation requise, fenêtre de semis.
- **Scan de feuille (OpenCV + modèle entraîné)** : extraction d'indicateurs visuels (vert/jaune/brun, lésions, taches, bords, netteté) + modèle `RandomForest` entraîné sur 24 000 échantillons (8 classes). Fusion avec symptômes/culture. **Indicatif** : à confirmer sur le terrain avec un agent agricole.
- **Diagnostic par symptômes** : correspondance pondérée (8 maladies + "culture saine"), traitements biologiques/chimiques et prévention.
- **Régions du Mali** : 10 régions avec pluviométrie, zone agro-écologique, sols dominants, cultures principales.
- **Météo** : climatologie saisonnière déterministe par région + option `?live=true` (Open-Meteo si disponible).
- **Historique** : enregistrer une analyse, lister, supprimer, exporter en CSV (`/api/analyses/export.csv`).
- **Guide & partage** : mode d'emploi, QR code du lien public stable.

Pas de `random.choice`, pas de valeurs météo aléatoires, pas de fallback JS qui recalcule à côté de l'API.

---

## Base de données (solution, vérifiée)

- Source de référence : `backend/data/agro_reference.json` (v3.0).
- Base SQLite : `backend/data/senekela.db` générée et validée par `backend/scripts/build_database.py`.
  - 10 régions, 5 sols, 12 cultures, 120 scores région/culture, 30 calendriers, 8 maladies, 10 profils météo, analyses historisées.
- Exports : `backend/data/crop_data.csv`, `soil_data.csv`, `mali_geojson.json`.

---

## Entraînement du modèle de scan

```bash
cd backend
venv/bin/python scripts/train_leaf_model.py
```

- Features OpenCV : `backend/app/services/leaf_scanner.py`
- Script : `backend/scripts/train_leaf_model.py`
- Modèle : `backend/models_trained/leaf_disease_model.pkl` + `leaf_disease_model_report.json`

Le modèle actuel est entraîné sur des **données synthétiques calibrées** par profil visuel de maladies (24 000 échantillons, 8 classes). Pour une précision terrain maximale, remplacer par un jeu de **vraies photos étiquetées** (dossier par classe) puis relancer l'entraînement.

---

## Démarrage local

```bash
cd backend
venv/bin/python -m uvicorn app.main:app --reload --port 8000
# ouvrir http://localhost:8000
```

Développement frontend :
```bash
cd frontend && npm run dev
```

Tests :
```bash
cd backend && venv/bin/python -m unittest discover -s tests -v
```

---

## Déploiement

Le déploiement (Render) construit l'image Docker (`Dockerfile`) à partir de ce dépôt et sert l'API + le frontend sur le même port. Le service conserve le nom `maliagri-ai` et l'URL stable `https://maliagri-ai.onrender.com`.

Détails : `DEPLOY_CLOUD.md`, `LIEN_PARTAGE.txt`.
