import os
import pickle
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models_trained", "mali_agri_model.pkl")

# Valeurs approximatives utilisees pour construire les features du modele entraine.
REGION_CLIMATE = {
    "Bamako": (28, 800), "Kayes": (32, 600), "Ségou": (30, 700), "Mopti": (33, 500),
    "Tombouctou": (35, 200), "Gao": (34, 300), "Sikasso": (27, 900),
    "Koulikoro": (29, 750), "Kidal": (35, 150), "Ménaka": (34, 250),
}
REGION_CODE = {
    "Bamako": 0, "Kayes": 1, "Ségou": 2, "Mopti": 3,
    "Tombouctou": 4, "Gao": 5, "Sikasso": 6,
    "Koulikoro": 2, "Kidal": 5, "Ménaka": 3,
}
SOIL_PH = {
    "Sablonneux": 6.0, "Argileux": 6.5, "Limoneux": 6.8,
    "Argilo-limoneux": 7.0, "Ferrugineux": 5.8,
}
SOIL_CODE = {
    "Sablonneux": 0, "Argileux": 1, "Limoneux": 2,
    "Argilo-limoneux": 2, "Ferrugineux": 1,
}

# Crop database specs for fallback & enriched metadata
CROP_DATA = {
    "Coton": {
        "price_per_kg_fcfa": 300,
        "base_yield_ha": 2.0,
        "cost_per_ha_fcfa": 220000,
        "diseases": ["Rouille du coton", "Flétrissement bactérien", "Chenille de la capsule"],
        "risks": {"sécheresse": "Moyen", "inondation": "Élevé", "ravageurs": "Élevé"},
        "desc": "Culture de rente majeure au Mali, particulièrement adaptée aux sols argilo-limoneux de Sikasso et Koulikoro."
    },
    "Maïs": {
        "price_per_kg_fcfa": 220,
        "base_yield_ha": 3.8,
        "cost_per_ha_fcfa": 180000,
        "diseases": ["Chenille légionnaire d'automne", "Mildiou du maïs", "Helminthosporiose"],
        "risks": {"sécheresse": "Moyen", "inondation": "Moyen", "ravageurs": "Élevé"},
        "desc": "Céréale clé pour la sécurité alimentaire. Très fort rendement sous pluies régulières à Sikasso et Ségou."
    },
    "Riz": {
        "price_per_kg_fcfa": 350,
        "base_yield_ha": 4.5,
        "cost_per_ha_fcfa": 300000,
        "diseases": ["Virose de la panachure jaune", "Pyriculariose du riz", "Flétrissement bactérien"],
        "risks": {"sécheresse": "Très Élevé", "inondation": "Faible", "ravageurs": "Moyen"},
        "desc": "Excellente culture irriguée dans l'Office du Niger (Ségou, Mopti). Très forte valeur commerciale."
    },
    "Sorgho": {
        "price_per_kg_fcfa": 200,
        "base_yield_ha": 2.2,
        "cost_per_ha_fcfa": 90000,
        "diseases": ["Anthracnose du sorgho", "Charbon de la panachure", "Mouche des pousses"],
        "risks": {"sécheresse": "Faible", "inondation": "Moyen", "ravageurs": "Moyen"},
        "desc": "Très résistant à la sécheresse. Adapté aux régions du centre et du nord (Ségou, Mopti, Kayes)."
    },
    "Milet": {
        "price_per_kg_fcfa": 210,
        "base_yield_ha": 1.6,
        "cost_per_ha_fcfa": 75000,
        "diseases": ["Mildiou du mil", "Charbon du mil", "Chenille des épis"],
        "risks": {"sécheresse": "Très Faible", "inondation": "Moyen", "ravageurs": "Moyen"},
        "desc": "Rusticité exceptionnelle. Culture idéale pour les zones arides (Mopti, Tombouctou, Gao, Kidal)."
    },
    "Niébé": {
        "price_per_kg_fcfa": 450,
        "base_yield_ha": 1.3,
        "cost_per_ha_fcfa": 85000,
        "diseases": ["Anthracnose du niébé", "Virose de la mosaïque", "Thrips des fleurs"],
        "risks": {"sécheresse": "Faible", "inondation": "Élevé", "ravageurs": "Élevé"},
        "desc": "Légumineuse enrichissant le sol en azote. Très rentable en association avec le sorgho ou le mil."
    },
    "Arachide": {
        "price_per_kg_fcfa": 400,
        "base_yield_ha": 1.8,
        "cost_per_ha_fcfa": 140000,
        "diseases": ["Rosette de l'arachide", "Cercosporiose", "Aflatoxine"],
        "risks": {"sécheresse": "Moyen", "inondation": "Élevé", "ravageurs": "Moyen"},
        "desc": "Culture oléagineuse phare de Kayes, Koulikoro et Bamako. Forte demande locale et industrielle."
    },
    "Anacarde": {
        "price_per_kg_fcfa": 650,
        "base_yield_ha": 2.2,
        "cost_per_ha_fcfa": 160000,
        "diseases": ["Anthracnose de l'anacardier", "Oïdium", "Forage des tiges"],
        "risks": {"sécheresse": "Faible", "inondation": "Faible", "ravageurs": "Moyen"},
        "desc": "Culture pérenne à très forte valeur ajoutée à l'exportation (Sikasso, Bougouni, Koutiala)."
    },
    "Oignon": {
        "price_per_kg_fcfa": 300,
        "base_yield_ha": 16.0,
        "cost_per_ha_fcfa": 450000,
        "diseases": ["Alternariose", "Mildiou de l'oignon", "Fusariose"],
        "risks": {"sécheresse": "Élevé", "inondation": "Élevé", "ravageurs": "Moyen"},
        "desc": "Maraîchage à très fort rendement à Ségou et Mopti en saison sèche fraîche."
    },
    "Mangue": {
        "price_per_kg_fcfa": 350,
        "base_yield_ha": 14.0,
        "cost_per_ha_fcfa": 350000,
        "diseases": ["Mouche des fruits", "Anthracnose du manguier", "Bacteriose"],
        "risks": {"sécheresse": "Faible", "inondation": "Faible", "ravageurs": "Élevé"},
        "desc": "Fruit phare du Mali (Sikasso, Bamako, Koulikoro). Marché local et exportation vers la sous-région et l'Europe."
    }
}

class MaliAgriMLEngine:
    def __init__(self):
        self.artifacts = None
        if os.path.exists(MODEL_PATH) and os.path.getsize(MODEL_PATH) > 0:
            try:
                with open(MODEL_PATH, "rb") as f:
                    self.artifacts = pickle.load(f)
            except Exception as e:
                print(f"Warning: Could not load trained model: {e}")

        # Modele de culture reelemment entraine (RandomForest + GradientBoosting).
        self.predictor = None
        try:
            from app.models.crop_predictor import CropPredictor
            self.predictor = CropPredictor()
        except Exception as e:
            print(f"Warning: modele de culture indisponible: {e}")

    def predict(self, region: str, soil: str, area_ha: float, budget_fcfa: float, season: str):
        # Determine recommended primary crop and secondary crops
        primary_crop = "Maïs"
        
        # Region-based rules & Scikit-learn fallback logic
        if region in ["Sikasso", "Koulikoro"]:
            primary_crop = "Coton" if season.startswith("Hivernage") and budget_fcfa >= area_ha * 150000 else "Maïs"
        elif region in ["Ségou", "Mopti"]:
            primary_crop = "Riz" if soil in ["Argileux", "Argilo-limoneux"] else "Sorgho"
        elif region in ["Tombouctou", "Gao", "Kidal", "Ménaka"]:
            primary_crop = "Milet" if soil == "Sablonneux" else "Niébé"
        elif region == "Kayes":
            primary_crop = "Arachide" if budget_fcfa >= area_ha * 100000 else "Sorgho"
        elif region == "Bamako":
            primary_crop = "Oignon" if season.startswith("Saison sèche") else "Maïs"

        # Prediction du modele entraine (remplace la seule regle si disponible).
        model_info = {"used": False}
        if self.predictor is not None:
            try:
                temp, rain = REGION_CLIMATE.get(region, (28, 700))
                raw = self.predictor.predict({
                    "temperature": temp,
                    "rainfall": rain,
                    "soil_ph": SOIL_PH.get(soil, 6.8),
                    "soil_type": SOIL_CODE.get(soil, 1),
                    "region": REGION_CODE.get(region, 0),
                })
                if raw["crop_type"] in CROP_DATA:
                    primary_crop = raw["crop_type"]
                model_info = {
                    "used": True,
                    "confidence_percent": raw["confidence"],
                    "predicted_yield_ton_ha": raw["yield_ton_ha"],
                    "probabilities": raw["all_crops"],
                    "source": "modele entraine (donnees agronomiques simulees)",
                }
            except Exception as e:
                model_info = {"used": False, "error": str(e)}

        # Alternative crops
        all_crops = list(CROP_DATA.keys())
        secondary_crops = [c for c in all_crops if c != primary_crop][:3]

        recommendations = []
        for rank, crop_name in enumerate([primary_crop] + secondary_crops):
            info = CROP_DATA[crop_name]
            
            # Soil modifier
            soil_factor = 1.25 if soil in ["Argilo-limoneux", "Limoneux"] else (1.0 if soil == "Argileux" else 0.85)
            
            # Budget check modifier
            needed_budget = info["cost_per_ha_fcfa"] * area_ha
            budget_ratio = min(1.3, max(0.7, budget_fcfa / max(1, needed_budget)))

            estimated_yield_ha = round(info["base_yield_ha"] * soil_factor * (0.9 if rank > 0 else 1.05), 2)
            if rank == 0 and model_info["used"]:
                estimated_yield_ha = round(max(0.5, model_info["predicted_yield_ton_ha"]), 2)
            total_yield_tons = round(estimated_yield_ha * area_ha, 2)
            
            total_revenue = int(total_yield_tons * 1000 * info["price_per_kg_fcfa"])
            total_cost = int(info["cost_per_ha_fcfa"] * area_ha)
            net_profit = total_revenue - total_cost
            roi_pct = round((net_profit / max(1, total_cost)) * 100, 1)

            compatibility_score = int(min(98, max(60, 95 - (rank * 8) + (10 if soil_factor > 1 else -5))))

            recommendations.append({
                "rank": rank + 1,
                "crop": crop_name,
                "compatibility_score": compatibility_score,
                "yield_per_ha_tons": estimated_yield_ha,
                "total_yield_tons": total_yield_tons,
                "estimated_revenue_fcfa": total_revenue,
                "estimated_cost_fcfa": total_cost,
                "estimated_net_profit_fcfa": net_profit,
                "roi_percentage": roi_pct,
                "market_price_per_kg_fcfa": info["price_per_kg_fcfa"],
                "description": info["desc"],
                "risks": info["risks"],
                "possible_diseases": info["diseases"]
            })

        return {
            "query": {
                "region": region,
                "soil": soil,
                "area_ha": area_ha,
                "budget_fcfa": budget_fcfa,
                "season": season
            },
            "primary_recommendation": recommendations[0],
            "all_recommendations": recommendations,
            "model": model_info,
            "regional_insight": f"La région de {region} présente un micro-climat favorable pour les cultures recommandées en saison '{season}' avec un sol {soil}."
        }

engine = MaliAgriMLEngine()
