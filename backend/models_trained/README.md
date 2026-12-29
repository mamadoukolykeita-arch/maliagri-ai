# Modèles entraînés SENEKELA IA — v5.0.0

Script unique de (ré)entraînement : `backend/scripts/train_all_models.py`
(`cd backend && venv/bin/python scripts/train_all_models.py`).
Rapport complet et métriques réelles : `training_report.json` (exposé par `GET /api/models`).

Tous les modèles sont réellement entraînés, comparés entre plusieurs algorithmes et
sauvegardés compressés avec `joblib`. Les jeux de données sont **synthétiques calibrés**
à partir du référentiel agronomique vérifié (`agro_reference.json` / `senekela.db`) :
les résultats sont indicatifs et ne remplacent ni photos de terrain étiquetées, ni
essais agronomiques, ni l'avis d'un agent agricole (surtout avant tout pesticide).

## 1. `leaf_disease_model.pkl` — diagnostic de feuille (OpenCV)

- **160 000 échantillons** (20 000 par classe, 8 classes, 10 % de cas ambigus), 12 features visuelles.
- Comparaison : RandomForest 120 arbres (`0,7888`), ExtraTrees 140 arbres (`0,7905`),
  **HistGradientBoosting 160 itérations retenu (`accuracy_test 0,7978`, `macro-F1 0,7975`)**.
- Features : ratios vert/jaune/brun/sombre, lésions, taches, bords, netteté, HSV
  (`app/services/leaf_scanner.py`).
- Utilisation : `POST /api/disease/analyze` (photo + symptômes/culture optionnels).

## 2. `crop_type_model.pkl` — recommandation de culture

- **9 000 échantillons** calibrés sur les 10 régions, 5 sols, 12 cultures, 120 scores et
  saisons du référentiel vérifié ; 10 features agroclimatiques.
- **HistGradientBoosting 180 itérations retenu (`accuracy_test 0,9994`, `macro-F1 0,9986`)**,
  à comparer avec ExtraTrees 120 arbres (également `0,9994`).
- La précision élevée reflète la cohérence du jeu calibré sur le référentiel, pas une
  performance terrain garantie. Le conseil officiel reste `app/services/ml_engine.py`
  (scoring déterministe et explicable, avec source et confiance).

## 3. `crop_yield_model.pkl` + `scaler.pkl` — rendement indicatif (t/ha)

- **9 000 échantillons**, 10 features ; cible = rendement vérifié × facteur score/90
  avec bruit interannuel borné.
- **ExtraTrees 120 arbres retenu (`MAE 0,1097 t/ha`, `RMSE 0,2210`, `R² 0,9978`)**,
  à comparer avec HistGradientBoosting 200 itérations (`R² 0,9964`).
- Wrapper Python : `app/models/crop_predictor.py` (`CropPredictor`).

## Améliorer la précision terrain

Pour passer du calibrage synthétique à des données réelles :
- feuilles : `backend/dataset/feuilles/<classe>/*.jpg` étiquetées par un agronome,
  puis extraire les 12 features OpenCV et ré-entraîner ;
- cultures/rendements : relevés réels de rendements par région, sol et saison
  (Direction Nationale de l'Agriculture / enquêtes terrain).
