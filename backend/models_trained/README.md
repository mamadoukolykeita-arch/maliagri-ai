# Modèles MaliAgri AI

## Modèles réellement entraînés et utilisés

- `crop_yield_model.pkl` : RandomForest, prédit le rendement (t/ha).
- `crop_type_model.pkl` : GradientBoosting, prédit la culture la plus adaptée.
- `scaler.pkl` : normalisation des features.

Ils sont chargés par `app/services/ml_engine.py` et utilisés par l'API `/api/prediction/predict`.
La réponse contient un champ `model` indiquant la confiance et les probabilités.

Ils ont été entraînés par `app/models/crop_predictor.py` sur **1000 exemples générés à partir de
règles agronomiques simulées** (pluie, température, pH, type de sol par région). Ce sont donc de
vrais modèles mathématiques, mais **pas des modèles calibrés sur des relevés agricoles réels**.

Pour les améliorer : remplacer `_generate_training_data()` par un vrai jeu de données (relevés de
rendements par région, saison et sol), puis relancer :

```bash
cd backend
venv/bin/python -c "from app.models.crop_predictor import CropPredictor; CropPredictor()"
```

## `disease_model.pth`

Fichier vide (0 octet) hérité du projet initial. Aucun réseau de neurones n'est entraîné :
la détection de maladies repose sur la base de connaissances de
`app/services/disease_detector.py` (diagnostic par identifiant de symptôme).
Pour une vraie détection par image, il faut un jeu d'images étiquetées et entraîner un modèle.
