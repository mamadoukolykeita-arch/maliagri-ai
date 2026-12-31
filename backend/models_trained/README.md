# Modèles ML SENEKELA IA (v6)

Ces modèles sont réels (entraînés avec scikit-learn), comparés entre plusieurs algorithmes, puis sélectionnés par **validation croisée 3 plis** et évalués sur un **jeu de test séparé (20 %)**. Ils sont **calibrés sur le référentiel agronomique vérifié** (`senekela.db` / `agro_reference.json`) pour produire des résultats cohérents avec les régions, sols, saisons et rendements du Mali.

> **Honnêteté** : les jeux d'entraînement sont **synthétiques calibrés** (pas de fausses photos de terrain, pas de relevés de rendement réels). Les métriques sont donc des métriques de référence sur ce référentiel, pas une validation agronomique terrain.

## Artefacts

| Artefact | Rôle | Taille | Entraînement |
| --- | --- | --- | --- |
| `leaf_disease_model.pkl` | Diagnostic foliaire (12 features OpenCV) | ~0,1 Mo | 320 000 échantillons (40 000/classe, 8 classes), MLP 128-64 sélectionné vs ensemble soft-voting des 3 meilleurs, test acc 0,8153 / macro-F1 0,8155 / CV F1 0,8029 |
| `crop_type_model.pkl` | Choix de culture (10 features agro) | ~0,9 Mo | 45 000 échantillons calibrés, HistGradientBoosting 240 it., test acc/F1 1,0000 / CV F1 0,9992 |
| `crop_yield_model.pkl` | Rendement indicatif (t/ha) | ~31 Mo | 45 000 échantillons calibrés (base FAOSTAT 2024), ExtraTrees 120 arbres, test R² 0,9991 / MAE 0,1086 / CV R² 0,9960 |
| `scaler.pkl` | Standardisation features agronomiques | < 1 Ko | Fit sur le jeu agro |
| `training_report.json` | Rapport complet + métriques par candidat | — | Généré par le script |

## Ré-entraînement

```bash
cd backend
venv/bin/python scripts/train_all_models.py
```

Le script compare plusieurs candidats (RandomForest, ExtraTrees, HistGradientBoosting, MLP), affiche les scores CV et retient le meilleur par validation croisée. Il régénère les `.pkl`, `training_report.json` et `leaf_disease_model_report.json`.

## Remonter encore en qualité (données réelles)

1. **Scan feuille** : constituer un dossier de vraies photos étiquetées par classe (`plante_saine`, `mildiou`, etc.), extraire les features avec `app.services.leaf_scanner.extract_features`, puis ré-entraîner le classifieur.
2. **Rendement** : remplacer la cible synthétique par des historiques de rendement observés (campagnes, régions, variétés) puis ré-entraîner le régresseur.
3. **Calibration confiance** : ajouter une calibration de probabilité (Platt / isotonic) sur un jeu de validation réel.

Jusque-là, l'UI affiche clairement : *résultat indicatif, données synthétiques calibrées, validation d'un agent agricole recommandée avant tout pesticide*.
