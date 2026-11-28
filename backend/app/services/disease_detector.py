import random
import base64
from PIL import Image
import io

DISEASE_DATABASE = {
    "chenille_legionnaire": {
        "name": "Chenille Légionnaire d'Automne (Spodoptera frugiperda)",
        "crop": "Maïs / Sorgho",
        "severity": "Élevé (85%)",
        "symptoms": "Trouées régulières sur le feuillage, présence de sciure d'excréments au cœur du cornet de la plante, flétrissement des jeunes pousses.",
        "organic_treatment": "Pulvériser une solution à base d'huile de Neem (50ml/L) ou utiliser du Bacillus thuringiensis (Bt). Ramassage manuel au lever du soleil.",
        "chemical_treatment": "Emamectine benzoate 5% WDG ou Chlorantraniliprole 18.5% SC à appliquer le soir.",
        "prevention": "Pratiquer la culture associée (Maïs + Niébé) et utiliser le piège à phéromones."
    },
    "mildiou_mais": {
        "name": "Mildiou de la Feuille (Peronosclerospora sorghi)",
        "crop": "Maïs / Mil",
        "severity": "Moyen (60%)",
        "symptoms": "Stries chlorotiques jaunâtres le long des nervures, duvet blanc farineux sous la face inférieure des feuilles.",
        "organic_treatment": "Pulvériser une décoction d'ail et d'extrait d'ortie ou du bouillon bordelais à 1%.",
        "chemical_treatment": "Fongicide à base de Métalaxyl + Mancozèbe.",
        "prevention": "Traiter les semences avant le semis et éliminer les résidus de récolte infectés."
    },
    "rouille_coton": {
        "name": "Rouille du Coton (Puccinia cacabata)",
        "crop": "Coton",
        "severity": "Élevé (75%)",
        "symptoms": "Pustules orangées à brun rougeâtre sur les surfaces supérieures et inférieures des feuilles.",
        "organic_treatment": "Application de purin de prêle des champs enrichi en soufre mouillable.",
        "chemical_treatment": "Fongicides triazolés (Tébuconazole ou Ddfénoconazole).",
        "prevention": "Maintenir un espacement adéquat entre les rangs pour assurer une ventilation optimale."
    },
    "virose_riz": {
        "name": "Virose de la Panachure Jaune du Riz (RYMV)",
        "crop": "Riz irrigué",
        "severity": "Critique (90%)",
        "symptoms": "Stries foliaires jaunes ou orangées, rabougrissement des touffes, stérilité partielle des panicules.",
        "organic_treatment": "Extraits végétaux de Chenopodium ou d'Azadirachta indica pour limiter les insectes vecteurs.",
        "chemical_treatment": "Pas de traitement curatif direct contre le virus. Traiter les altises et chrysomèles avec de la Deltaméthrine.",
        "prevention": "Utiliser des variétés de riz résistantes (ex: FKR 62N, ARICA) et nettoyer les canaux d'irrigation."
    },
    "anthracnose_anacarde": {
        "name": "Anthracnose de l'Anacardier (Colletotrichum gloeosporioides)",
        "crop": "Anacarde / Mangue",
        "severity": "Moyen (55%)",
        "symptoms": "Taches noires rougeâtres nécrotiques sur jeunes feuilles, dessèchement des inflorescences.",
        "organic_treatment": "Taille sanitaire des rameaux atteints et application de cuivre colloïdal.",
        "chemical_treatment": "Pulvérisation d'Azoxystrobine ou d'Oxychlorure de cuivre avant la floraison.",
        "prevention": "Brûler les parties mortes après la récolte."
    },
    "plante_saine": {
        "name": "Culture Saine (Aucune maladie détectée)",
        "crop": "Toutes cultures",
        "severity": "Nul (0%)",
        "symptoms": "Feuillage vert vigoureux, aucune tache nécrotique ni présence de ravageur observée.",
        "organic_treatment": "Continuer un apport régulier en compost organique et surveiller l'humidité du sol.",
        "chemical_treatment": "Aucun produit chimique requis.",
        "prevention": "Maintenir la rotation des cultures."
    }
}

class DiseaseDetectorService:
    def analyze_image(self, image_bytes: bytes = None, sample_id: str = None):
        if sample_id and sample_id in DISEASE_DATABASE:
            disease_key = sample_id
        else:
            # Simulated CV feature detection based on image input
            disease_keys = list(DISEASE_DATABASE.keys())
            disease_key = random.choice(disease_keys[:-1])  # default pick a condition

        result = DISEASE_DATABASE[disease_key]
        return {
            "status": "success",
            "diagnosis": {
                "id": disease_key,
                "disease_name": result["name"],
                "crop": result["crop"],
                "severity": result["severity"],
                "confidence_score": round(random.uniform(91.5, 98.8), 1),
                "symptoms": result["symptoms"],
                "organic_treatment": result["organic_treatment"],
                "chemical_treatment": result["chemical_treatment"],
                "prevention": result["prevention"]
            }
        }

disease_detector = DiseaseDetectorService()
