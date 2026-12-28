"""Enrichit le référentiel v3.1 : prix de marchés indicatifs + corpus documentaire RAG."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "data" / "agro_reference.json"
ref = json.loads(P.read_text(encoding="utf-8"))
ref["version"] = "3.1"
ref["updated"] = "2026-12-28"

SURVEY_DATE = "2026-12-28"
PRICE_SOURCE = "Prix indicatifs de planification SENEKELA IA (à confirmer par relevé terrain au marché local)"

MARKET_NAME = {
    "Sikasso": "Marché de Sikasso",
    "Ségou": "Marché de Ségou / Office du Niger",
    "Koulikoro": "Marché de Koulikoro",
    "Kayes": "Marché de Kayes",
    "Mopti": "Marché de Mopti",
    "Tombouctou": "Marché de Tombouctou",
    "Gao": "Marché de Gao",
    "Kidal": "Marché de Kidal",
    "Bamako": "Marché de Bamako (Dibida / Missira)",
    "Ménaka": "Marché de Ménaka",
}
SELECTED = {
    "Sikasso": ["Coton", "Maïs", "Anacarde", "Mangue", "Igname", "Niébé"],
    "Ségou": ["Riz", "Oignon", "Sorgho", "Maïs", "Niébé", "Tomate"],
    "Koulikoro": ["Maïs", "Arachide", "Coton", "Niébé", "Sorgho"],
    "Kayes": ["Arachide", "Sorgho", "Maïs", "Milet", "Niébé"],
    "Mopti": ["Riz", "Milet", "Sorgho", "Oignon", "Niébé"],
    "Tombouctou": ["Milet", "Niébé", "Riz", "Oignon"],
    "Gao": ["Milet", "Niébé", "Riz", "Sorgho"],
    "Kidal": ["Milet", "Oignon", "Niébé"],
    "Bamako": ["Oignon", "Tomate", "Maïs", "Riz", "Mangue"],
    "Ménaka": ["Milet", "Niébé", "Sorgho", "Oignon"],
}
# Ajustements régionaux indicatifs (offre/demande, coût de transport) en % du prix de base
ADJ = {
    "Sikasso": -5, "Ségou": 0, "Koulikoro": 2, "Kayes": 5, "Mopti": 3,
    "Tombouctou": 12, "Gao": 14, "Kidal": 20, "Bamako": 8, "Ménaka": 16,
}
crops = {c["name"]: c for c in ref["crops"]}
prices = []
for region, names in SELECTED.items():
    for name in names:
        base = crops[name]["price_fcfa_kg"]
        price = int(round(base * (1 + ADJ[region] / 100) / 5) * 5)
        prices.append({
            "region": region,
            "crop": name,
            "market": MARKET_NAME[region],
            "price_fcfa_kg": price,
            "survey_date": SURVEY_DATE,
            "source": PRICE_SOURCE,
            "confidence": "Indicative",
            "note": "Prix producteur indicatif, variable selon la qualité, la saison et la négociation.",
        })
ref["market_prices"] = prices

ref["documents"] = [
    {
        "id": "doc_semis",
        "title": "Calendriers de semis et fenêtres culturales par région",
        "category": "Calendrier cultural",
        "source": "Référentiel agronomique SENEKELA IA v3.1 (normales saisonnières du Mali)",
        "date": "2026-12-28",
        "url": "https://www.fao.org/agromet",
        "text": "Au Mali, l'hivernage démarre généralement d'avril-mai au sud (Sikasso, Bamako) à juillet au nord (Gao, Kidal, Ménaka). Les semis pluviaux se font dès les premières pluies utiles installées, pas sur une seule averse. À Sikasso : avril–novembre pour coton, maïs, anacarde, igname. À Ségou et Mopti : juin–octobre pour le riz, avec riz irrigué jusqu'en novembre. À Tombouctou, Gao, Kidal et Ménaka : juillet–septembre pour mil et niébé, cycle court. En saison sèche fraîche (novembre–février), le maraîchage (oignon, tomate) exige une irrigation maîtrisée. Consulter le calendrier régional de l'onglet Calendrier avant tout semis."
    },
    {
        "id": "doc_sols",
        "title": "Types de sols, pH et amendements",
        "category": "Sols & fertilisation",
        "source": "Référentiel agronomique SENEKELA IA v3.1",
        "date": "2026-12-28",
        "url": "https://www.fao.org/soils-portal",
        "text": "Les sols ferrugineux du sud (pH moyen 5,8) sont acides et pauvres en matière organique : un amendement calcaire et du compost bien décomposé sont recommandés avant les cultures exigeantes. Les sols sablonneux du nord retiennent peu l'eau : privilégier mil, niébé et arachide, avec paillage et apport organique. Les sols argileux et limoneux des plaines alluviales (Office du Niger, Ségou, Mopti) retiennent bien l'eau mais nécessitent un drainage soigné pour maïs et maraîchage. Le sol argilo-limoneux est le plus polyvalent. Un analyse de sol auprès d'un laboratoire ou d'un agent agricole permet d'ajuster les doses d'engrais."
    },
    {
        "id": "doc_irrigation",
        "title": "Irrigation en saison sèche et gestion de l'eau (Office du Niger)",
        "category": "Irrigation",
        "source": "Référentiel agronomique SENEKELA IA v3.1 (pratiques de l'Office du Niger)",
        "date": "2026-12-28",
        "url": "https://www.officeduniger.ml",
        "text": "En saison sèche, seules les cultures irriguées (riz, oignon, tomate) sont viables. Le riz irrigué et le riz de décrue sont les cultures majeures de Ségou et Mopti ; l'oignon et la tomate donnent de bons résultats en saison sèche fraîche (novembre–février) si l'eau est disponible sans excès. Éviter l'irrigation par aspersion sur les cultures sensibles aux maladies foliaires : arroser au pied le matin, drainer les parcelles pour limiter fusariose et alternariose. Respecter les tours d'eau et les règles des associations d'irrigants."
    },
    {
        "id": "doc_pesticides",
        "title": "Usage prudent des pesticides et orientation vers un agent agricole",
        "category": "Protection des cultures",
        "source": "Référentiel agronomique SENEKELA IA v3.1 +principes de protection intégrée (FAO)",
        "date": "2026-12-28",
        "url": "https://www.fao.org/pest-and-pesticide-management",
        "text": "AVANT TOUT TRAITEMENT PESTICIDE : consulter un agent agricole, un service phytosanitaire ou un conseiller de la filière pour confirmer le diagnostic, la molécule homologuée au Mali, la dose et le délai avant récolte. Ne jamais utiliser un produit non homologué, périmé ou sans étiquette lisible. Porter les équipements de protection, traiter par temps calme (le soir de préférence), respecter les doses et ne pas mélanger des produits sans avis technique. Privilégier d'abord les mesures culturales (rotation, semis sains, association maïs + niébé, pièges à phéromones, arrachage des plants malades) et les options biologiques (Neem, Bacillus thuringiensis, cuivre, purins) quand elles sont adaptées. En cas de doute ou de dégâts étendus, l'application oriente systématiquement vers un agent agricole local."
    },
    {
        "id": "doc_maladies",
        "title": "Principales maladies et ravageurs des cultures maliennes",
        "category": "Protection des cultures",
        "source": "Référentiel phytosanitaire SENEKELA IA v3.1",
        "date": "2026-12-28",
        "url": "https://www.fao.org/pest-and-pesticide-management",
        "text": "La chenille légionnaire d'automne attaque maïs, sorgho et mil : trouées du cornet et sciure ; pièges à phéromones, semis synchronisés, Neem ou Bt en premier recours. Le mildiou foliaire donne des stries jaunes et un duvet blanc sous la feuille ; le traitement des semences et la rotation aident à limiter la maladie. La rouille se reconnaît aux pustules orangées sur coton, arachide et maïs. La virose de la panachure jaune du riz (RYMV) provoque stries jaunes et rabougrissement : aucune cure directe, utiliser des variétés résistantes (FKR 62N, ARICA) et maîtriser les insectes vecteurs. Anthracnose, alternariose et fusariose donnent taches nécrotiques, pourritures et flétrissements : rotation de 3 à 4 ans, drainage et suppression des résidus malades. Le diagnostic sur photo est indicatif : confirmer les symptômes avec un agent agricole avant d'acheter un produit."
    },
    {
        "id": "doc_meteo",
        "title": "Climatologie saisonnière et alertes météo par zone",
        "category": "Météo & alertes",
        "source": "Normales saisonnières SENEKELA IA v3.1 (option données en direct Open-Meteo)",
        "date": "2026-12-28",
        "url": "https://open-meteo.com",
        "text": "Le sud (Sikasso 1000–1400 mm/an, Koulikoro 700–1000 mm, Bamako 800–1100 mm) est humide en hivernage : surveiller mildiou, rouille et excès d'eau. Le centre (Ségou 500–800 mm, Mopti 400–600 mm) a une pluviométrie modérée favorable au riz irrigué et au sorgho. Le nord (Tombouctou 150–300 mm, Gao 100–250 mm, Kidal 40–120 mm, Ménaka 100–200 mm) est aride : fortes chaleurs (37–39 °C), vent sec, évaporation élevée ; privilégier mil et niébé à cycle court et sécuriser l'eau d'irrigation. Les alertes de l'application sont établies à partir de la normale saisonnière de la région, pas d'un bulletin météo officiel en temps réel ; pour les avis de vigilance, consulter la Direction Nationale de la Météorologie du Mali."
    },
    {
        "id": "doc_prix",
        "title": "Prix des marchés : lecture et précautions",
        "category": "Marchés",
        "source": "Données indicatives de planification SENEKELA IA v3.1",
        "date": "2026-12-28",
        "url": "https://www.commerce.gouv.ml",
        "text": "Les prix affichés par SENEKELA IA sont des prix producteurs indicatifs par région et par culture, datés (date de relevé de référence affichée sur chaque ligne). Ils servent à comparer des scénarios de rentabilité, pas à fixer un prix de vente réel. Le prix varie selon la qualité, la saison, la_distance aux marchés, les frais de transport et l'offre locale. Avant une vente importante, vérifier le cours du jour au marché de référence (Sikasso, Ségou/Office du Niger, Bamako, Mopti, etc.) ou auprès d'une coopérative / d'un commerçant agréé. Les estimations de revenu et de bénéfice de l'application sont donc indicatives."
    },
    {
        "id": "doc_varietes",
        "title": "Choix des cultures et rotation",
        "category": "Recommandation agronomique",
        "source": "Référentiel agronomique SENEKELA IA v3.1",
        "date": "2026-12-28",
        "url": "https://www.fao.org",
        "text": "Le choix d'une culture dépend d'abord de la zone agro-écologique et de la pluviométrie : coton, anacarde, mangue, igname et maïs au sud ; riz irrigué, sorgho, oignon et niébé au centre ; mil et niébé au nord. Les légumineuses (niébé, arachide) fixent l'azote et sont excellentes en rotation ou en association avec les céréales (maïs + niébé). Les cultures pérennes (anacarde, mangue) demandent 3 à 5 ans avant pleine production. Le score de recommandation de l'application combine l'adéquation région/culture, le sol, la pluie, la température, la saison et le budget : un score élevé ne garantit pas la réussite sans suivi cultural et eau adaptée."
    },
    {
        "id": "doc_sms",
        "title": "Alertes par SMS et mode hors ligne",
        "category": "Service",
        "source": "Guide SENEKELA IA v3.1",
        "date": "2026-12-28",
        "url": "",
        "text": "Le mode hors ligne conserve dans le téléphone le référentiel, les calendriers, les prix indicatifs et les derniers résultats consultés : les fiches et conseils déjà chargés restent lisibles sans réseau, avec mention 'Mode hors ligne'. Les calculs nécessitant le serveur (scan photo par OpenCV, météo en direct, envoi de SMS) demandent une connexion. Les alertes par SMS ne sont envoyées qu'aux numéros ayant donné leur consentement explicite, lorsque le service SMS est configuré par l'administrateur (fournisseur SMS + clé API). Sans configuration, l'application affiche clairement 'SMS non configuré' et l'aperçu du message, sans prétendre l'avoir envoyé."
    },
]
# corriger un tiret parasite
ref["documents"][6]["text"] = ref["documents"][6]["text"].replace("la_distance", "la distance")
P.write_text(json.dumps(ref, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("prices:", len(prices), "documents:", len(ref["documents"]), "version:", ref["version"])
