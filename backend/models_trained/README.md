# Modèles SENEKELA IA

## Modèle utilisé : scan de feuille

- `leaf_disease_model.pkl` : RandomForest entraîné sur **24 000 échantillons** (8 classes : chenille légionnaire, mildiou, rouille, virose du riz, anthracnose, alternariose, fusariose, plante saine).
- Features extraites par OpenCV dans `app/services/leaf_scanner.py` : ratios vert/jaune/brun/sombre, lésions, nombre/aire des taches, bords, netteté, HSV.
- Entraînement : `backend/scripts/train_leaf_model.py` (`venv/bin/python scripts/train_leaf_model.py`).
- Rapport : `leaf_disease_model_report.json` (précision test ≈ 79 % sur le jeu synthétique calibré).
- Utilisation : `POST /api/disease/analyze` avec photo + symptômes/culture optionnels. Fusion indicative.

Important : jeu de données synthétique calibré par profils visuels, **pas encore de vraies photos de terrain étiquetées**. Pour une précision terrain, ajouter un dossier `dataset/feuilles/<classe>/*.jpg` et ré-entraîner sur les features OpenCV extraites de ces photos.

## Fichiers hérités (non utilisés)

- `disease_model.pth` (0 octet) : réseau vide du projet initial, non chargé par l'API.
- `crop_yield_model.pkl`, `crop_type_model.pkl`, `scaler.pkl` : anciens modèles générés sur données simulées. Le moteur actuel de `/api/prediction/predict` est `app/services/ml_engine.py` (scoring déterministe sur la base SQLite `agro_reference.json` / `senekela.db`).
