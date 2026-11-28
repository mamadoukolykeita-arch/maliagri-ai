# backend/app/models/disease_detector.py
import torch
import torch.nn as nn
import torchvision.transforms as transforms
from torchvision.models import efficientnet_b0, EfficientNet_B0_Weights
from PIL import Image
import numpy as np
import cv2
import io
from pathlib import Path

class DiseaseDetector:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.transform = None
        self.disease_classes = [
            'Rouille du maïs', 'Mildiou du mil', 'Tache brune du riz',
            'Cercosporiose', 'Virale du manioc', 'Sain',
            'Anthracnose', 'Fusariose', 'Alternariose', 'Bactériose'
        ]
        self.model_path = Path("models_trained/disease_model.pth")
        
        self._load_or_create_model()
        
    def _load_or_create_model(self):
        """Charge ou crée le modèle"""
        # Créer le modèle
        weights = EfficientNet_B0_Weights.IMAGENET1K_V1
        self.model = efficientnet_b0(weights=weights)
        
        # Modifier la dernière couche
        num_features = self.model.classifier[1].in_features
        self.model.classifier[1] = nn.Linear(num_features, len(self.disease_classes))
        self.model = self.model.to(self.device)
        
        # Transformer
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
        
        # Si le modèle entraîné existe, le charger
        if self.model_path.exists():
            try:
                self.model.load_state_dict(torch.load(self.model_path, map_location=self.device))
                print("✅ Modèle de détection de maladies chargé!")
            except:
                print("⚠️ Création d'un nouveau modèle de détection")
                self._create_pretrained_weights()
        else:
            self._create_pretrained_weights()
            
        self.model.eval()
    
    def _create_pretrained_weights(self):
        """Crée des poids pré-entraînés simulés"""
        # Dans un cas réel, on entraînerait sur un dataset
        # Ici on simule avec des poids aléatoires pour la démo
        print("🔧 Création des poids simulés...")
        torch.save(self.model.state_dict(), self.model_path)
    
    def predict(self, image_bytes):
        """
        Prédit la maladie à partir d'une image
        """
        try:
            # Charger l'image
            image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
            
            # Transformation
            image_tensor = self.transform(image).unsqueeze(0).to(self.device)
            
            # Prédiction
            with torch.no_grad():
                outputs = self.model(image_tensor)
                probabilities = torch.nn.functional.softmax(outputs, dim=1)
                confidence, predicted = torch.max(probabilities, 1)
            
            disease = self.disease_classes[predicted.item()]
            confidence_percent = confidence.item() * 100
            
            # Détection de la sévérité
            severity = self._calculate_severity(image)
            
            # Traitement recommandé
            treatment = self._get_treatment(disease)
            
            # Zones affectées (heatmap)
            heatmap = self._generate_heatmap(image)
            
            return {
                'disease': disease,
                'confidence': round(confidence_percent, 2),
                'severity': severity,
                'treatment': treatment,
                'prevention': self._get_prevention(disease),
                'heatmap': heatmap.tolist() if heatmap is not None else None
            }
            
        except Exception as e:
            raise Exception(f"Erreur lors de l'analyse: {str(e)}")
    
    def _calculate_severity(self, image):
        """Calcule la sévérité de la maladie"""
        # Simulation basée sur la luminosité/variation
        img_array = np.array(image)
        hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
        
        # Zones anormales (simulé)
        variance = np.var(hsv[:, :, 1])
        
        if variance > 8000:
            return "Élevée"
        elif variance > 5000:
            return "Moyenne"
        else:
            return "Faible"
    
    def _generate_heatmap(self, image):
        """Génère une heatmap des zones affectées"""
        img_array = np.array(image)
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Détection de zones anormales (simulé)
        blur = cv2.GaussianBlur(gray, (21, 21), 0)
        diff = cv2.absdiff(gray, blur)
        
        # Normaliser
        heatmap = cv2.applyColorMap(diff, cv2.COLORMAP_JET)
        heatmap = cv2.resize(heatmap, (224, 224))
        
        return heatmap
    
    def _get_treatment(self, disease):
        """Retourne le traitement recommandé"""
        treatments = {
            'Rouille du maïs': 'Appliquer un fongicide à base de soufre ou de triazole. Rotation des cultures.',
            'Mildiou du mil': 'Utiliser des variétés résistantes. Traitement à base de cuivre.',
            'Tache brune du riz': 'Fongicide à base de mancozèbe. Améliorer le drainage.',
            'Cercosporiose': 'Traiter avec du chlorothalonil. Éliminer les résidus infectés.',
            'Virale du manioc': 'Utiliser des boutures saines. Éliminer les plants infectés.',
            'Sain': 'Pas de traitement nécessaire. Continuer les bonnes pratiques agricoles.',
            'Anthracnose': 'Fongicide à base de bentonite. Améliorer l\'aération.',
            'Fusariose': 'Fongicide systémique. Rotation des cultures sur 3 ans.',
            'Alternariose': 'Traiter avec du mancozèbe. Bonne gestion de l\'irrigation.',
            'Bactériose': 'Produits à base de cuivre. Éviter l\'arrosage par aspersion.'
        }
        return treatments.get(disease, 'Consulter un agronome local.')
    
    def _get_prevention(self, disease):
        """Retourne les mesures de prévention"""
        prevention = {
            'Rouille du maïs': 'Utiliser des variétés résistantes. Rotation des cultures.',
            'Mildiou du mil': 'Semis précoce. Bonne fertilisation.',
            'Tache brune du riz': 'Gestion de l\'eau. Éviter la surpopulation.',
            'Cercosporiose': 'Rotation des cultures. Destruction des résidus.',
            'Virale du manioc': 'Utiliser des boutures certifiées saines.',
            'Sain': 'Maintenir de bonnes pratiques agricoles.',
            'Anthracnose': 'Taille des parties malades. Bonne aération.',
            'Fusariose': 'Rotation des cultures. Solarisation du sol.',
            'Alternariose': 'Éviter le stress hydrique. Fertilisation équilibrée.',
            'Bactériose': 'Désinfection des outils. Rotation des cultures.'
        }
        return prevention.get(disease, 'Bonnes pratiques agricoles recommandées.')