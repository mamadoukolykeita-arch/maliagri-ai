# backend/app/models/crop_predictor.py
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib
import os
from pathlib import Path

class CropPredictor:
    def __init__(self):
        self.regressor = None
        self.classifier = None
        self.scaler = None
        self.crop_data = None
        self.model_path = Path(__file__).resolve().parents[2] / "models_trained"
        self.model_path.mkdir(parents=True, exist_ok=True)
        
        # Charger ou entraîner les modèles
        self._load_or_train()
        
    def _load_or_train(self):
        """Charge les modèles existants ou les entraîne"""
        regressor_path = self.model_path / "crop_yield_model.pkl"
        classifier_path = self.model_path / "crop_type_model.pkl"
        scaler_path = self.model_path / "scaler.pkl"
        
        if all(p.is_file() and p.stat().st_size > 0 for p in [regressor_path, classifier_path, scaler_path]):
            try:
                self.regressor = joblib.load(regressor_path)
                self.classifier = joblib.load(classifier_path)
                self.scaler = joblib.load(scaler_path)
                return
            except Exception as e:
                print(f"Modeles invalides ({e}), reentrainement...")
        self._train_models()
            
    def _generate_training_data(self):
        """Génère des données d'entraînement réalistes pour le Mali"""
        np.random.seed(42)
        n_samples = 1000
        
        # Caractéristiques réalistes pour différentes régions du Mali
        regions = {
            'Bamako': {'temp': 28, 'rain': 800, 'soil': 0},
            'Kayes': {'temp': 32, 'rain': 600, 'soil': 1},
            'Ségou': {'temp': 30, 'rain': 700, 'soil': 2},
            'Mopti': {'temp': 33, 'rain': 500, 'soil': 1},
            'Tombouctou': {'temp': 35, 'rain': 200, 'soil': 0},
            'Gao': {'temp': 34, 'rain': 300, 'soil': 0},
            'Sikasso': {'temp': 27, 'rain': 900, 'soil': 2},
        }
        
        data = []
        for _ in range(n_samples):
            region = np.random.choice(list(regions.keys()))
            base = regions[region]
            
            # Ajouter de la variation
            temp = base['temp'] + np.random.normal(0, 2)
            rainfall = max(0, base['rain'] + np.random.normal(0, 100))
            soil_ph = np.random.uniform(5.5, 7.5)
            soil_type = base['soil'] + np.random.choice([0, 1], p=[0.8, 0.2])
            soil_type = min(soil_type, 2)
            
            # Déterminer la culture en fonction des conditions
            if rainfall > 700 and temp < 30:
                crop = 'Riz' if np.random.random() > 0.3 else 'Maïs'
            elif rainfall > 600 and temp < 32:
                crop = 'Sorgho' if np.random.random() > 0.4 else 'Mil'
            elif rainfall < 500:
                crop = 'Arachide' if np.random.random() > 0.5 else 'Manioc'
            else:
                crop = np.random.choice(['Coton', 'Mil', 'Sorgho'])
            
            # Rendement dépend des conditions
            if crop == 'Riz':
                yield_ton = 2.5 + (rainfall - 700) / 200 + (temp - 28) * 0.1
            elif crop == 'Maïs':
                yield_ton = 2.0 + (rainfall - 600) / 300 + (7 - soil_ph) * 0.2
            elif crop == 'Sorgho':
                yield_ton = 1.8 + (rainfall - 500) / 400 + (32 - temp) * 0.1
            else:
                yield_ton = 1.0 + np.random.uniform(0, 2)
            
            yield_ton = max(0.5, min(4.5, yield_ton))
            
            # Profit en FCFA
            profit = yield_ton * np.random.uniform(150000, 250000)
            
            data.append({
                'temperature': temp,
                'rainfall': rainfall,
                'soil_ph': soil_ph,
                'soil_type': soil_type,
                'region': list(regions.keys()).index(region),
                'crop': crop,
                'yield_ton_ha': yield_ton,
                'profit_cfa_ha': profit
            })
        
        return pd.DataFrame(data)
    
    def _train_models(self):
        """Entraîne les modèles"""
        print("🔄 Entraînement des modèles...")
        
        self.crop_data = self._generate_training_data()
        
        X = self.crop_data[['temperature', 'rainfall', 'soil_ph', 'soil_type', 'region']]
        y_yield = self.crop_data['yield_ton_ha']
        y_crop = self.crop_data['crop']
        
        # Scaling
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        # Régresseur pour le rendement
        self.regressor = RandomForestRegressor(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            random_state=42
        )
        self.regressor.fit(X_scaled, y_yield)
        
        # Classifieur pour le type de culture
        self.classifier = GradientBoostingClassifier(
            n_estimators=150,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )
        self.classifier.fit(X_scaled, y_crop)
        
        # Sauvegarde
        joblib.dump(self.regressor, self.model_path / "crop_yield_model.pkl")
        joblib.dump(self.classifier, self.model_path / "crop_type_model.pkl")
        joblib.dump(self.scaler, self.model_path / "scaler.pkl")
        
        print("✅ Modèles entraînés et sauvegardés!")
        
    def predict(self, features):
        """
        Prédit la culture et le rendement
        features: dict avec temperature, rainfall, soil_ph, soil_type, region
        """
        # Préparer les features
        X = pd.DataFrame([[
            features['temperature'],
            features['rainfall'],
            features['soil_ph'],
            features['soil_type'],
            features['region']
        ]], columns=['temperature', 'rainfall', 'soil_ph', 'soil_type', 'region'])

        X_scaled = self.scaler.transform(X)
        
        # Prédiction
        crop_type = self.classifier.predict(X_scaled)[0]
        yield_pred = self.regressor.predict(X_scaled)[0]
        probabilities = self.classifier.predict_proba(X_scaled)[0]
        
        # Calcul des métriques
        confidence = max(probabilities) * 100
        
        # Risques associés
        risks = self._calculate_risks(features, crop_type)
        
        return {
            'crop_type': crop_type,
            'yield_ton_ha': round(float(yield_pred), 2),
            'confidence': round(float(confidence), 2),
            'all_crops': {
                crop: round(float(prob), 3) 
                for crop, prob in zip(self.classifier.classes_, probabilities)
            },
            'risks': risks,
            'profit_cfa_ha': self._calculate_profit(crop_type, yield_pred)
        }
    
    def _calculate_risks(self, features, crop_type):
        """Calcule les risques pour une culture donnée"""
        risks = []
        
        # Risque de sécheresse
        if features['rainfall'] < 500:
            risks.append({
                'type': 'Sécheresse',
                'severity': 'Élevé' if features['rainfall'] < 300 else 'Moyen',
                'description': 'Pluviométrie insuffisante'
            })
        
        # Risque de maladie
        if features['temperature'] > 32:
            risks.append({
                'type': 'Maladies fongiques',
                'severity': 'Élevé',
                'description': 'Températures élevées favorisant les maladies'
            })
        
        # Risque de sol
        if features['soil_ph'] < 6.0 or features['soil_ph'] > 7.5:
            risks.append({
                'type': 'Acidité/Alcalinité du sol',
                'severity': 'Moyen',
                'description': 'pH du sol non optimal'
            })
        
        # Risques spécifiques aux cultures
        crop_risks = {
            'Riz': ['Pyriculariose', 'Cicadelles'],
            'Maïs': ['Rouille', 'Foreurs de tige'],
            'Sorgho': ['Mildiou', 'Striga'],
            'Mil': ['Mildiou', 'Chenilles'],
            'Arachide': ['Taches foliaires', 'Rouille'],
            'Coton': ['Bactériose', 'Altises'],
            'Manioc': ['Virale', 'Acariens']
        }
        
        if crop_type in crop_risks:
            for disease in crop_risks[crop_type]:
                risks.append({
                    'type': disease,
                    'severity': 'Possible',
                    'description': f'Risque de {disease} pour le {crop_type}'
                })
        
        return risks
    
    def _calculate_profit(self, crop_type, yield_ton):
        """Calcule le profit estimé en FCFA"""
        base_profits = {
            'Riz': 180000,
            'Maïs': 160000,
            'Sorgho': 150000,
            'Mil': 140000,
            'Arachide': 200000,
            'Coton': 170000,
            'Manioc': 190000
        }
        
        base = base_profits.get(crop_type, 150000)
        profit = base * yield_ton / 2.5  # Normalisation
        return round(float(profit), 0)

# Initialiser le modèle globalement
