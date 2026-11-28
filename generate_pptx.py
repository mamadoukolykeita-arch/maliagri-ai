# generate_pptx.py - Script de génération de la présentation PowerPoint de MaliAgri AI
import os
import sys

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.enum.text import PP_ALIGN
    from pptx.dml.color import RGBColor
except ImportError:
    print("Installation de python-pptx requise.")
    sys.exit(1)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Couleurs du thème MaliAgri AI
EMERALD_DARK = RGBColor(9, 21, 14)       # #09150E
EMERALD_PRIMARY = RGBColor(16, 185, 129) # #10B981
TEAL_ACCENT = RGBColor(20, 184, 166)     # #14B8A6
BG_CARD = RGBColor(12, 28, 20)          # #0C1C14
TEXT_WHITE = RGBColor(255, 255, 255)
TEXT_MUTED = RGBColor(203, 213, 225)
GOLD_ACCENT = RGBColor(245, 158, 11)

blank_slide_layout = prs.slide_layouts[6]

slides_data = [
    {
        "title": "MaliAgri AI 🌱",
        "subtitle": "Plateforme Décisionnelle et d'Intelligence Artificielle Agronomique du Mali",
        "bullets": [
            "Auteur / Présentateur : Projet MaliAgri AI",
            "Stack Technique : Python FastAPI (Backend) + React Vite 18 (Frontend)",
            "Intelligence Artificielle : Scikit-Learn (Machine Learning) & Vision Informatique",
            "Accessibilité : Partage Réseau Universel par Tunnel Ngrok & QR Code Interactif"
        ]
    },
    {
        "title": "1. Contexte & Enjeux Agricoles au Mali 🇲🇱",
        "subtitle": "Soutenir la prise de décision des producteurs et agronomes maliens",
        "bullets": [
            "Variabilité Climatique : Précipitations irrégulières entre Sikasso, Ségou, Mopti et le Nord.",
            "Optimisation des Intrants : Risques financiers liés au choix des semences et engrais en FCFA.",
            "Maladies et Ravageurs : Menaces récurrentes (Chenille légionnaire, Mildiou, Rouille).",
            "Solution MaliAgri AI : Un outil centralisé, intuitif, accessible sur PC et Smartphone."
        ]
    },
    {
        "title": "2. Module 1 : Recommandation IA des Cultures 🌾",
        "subtitle": "Machine Learning pour maximiser les rendements et les bénéfices en FCFA",
        "bullets": [
            "Données d'Entrée : Région malienne, type de sol, superficie (ha), budget (FCFA), saison.",
            "Moteur ML (Scikit-Learn) : Évaluation croisée des cultures (Maïs, Coton, Riz, Sorgho, Niébé...).",
            "Analyse Financière : Estimation des rendements (t/ha), chiffre d'affaires et bénéfice net.",
            "Visualisation : Graphiques comparatifs interactifs des performances économiques."
        ]
    },
    {
        "title": "3. Module 2 : Carte Agrométéo & Ferme 3D Interactive 🗺️🏡",
        "subtitle": "Immersive 3D & Cartographie Régionale",
        "bullets": [
            "Zonage Régional : Couverture des 10 régions du Mali avec sols dominants et pluviométrie.",
            "Simulation 3D (Three.js) : Parcelle agricole interactive avec croissance animée des plants.",
            "Effets Météo 3D : Contraintes climatiques (Soleil, Pluie, Nuit) et contrôle d'irrigation.",
            "Widget Climat : Prévisions météo sur 7 jours et fenêtres de semis optimales."
        ]
    },
    {
        "title": "4. Module 3 : Diagnostic IA des Maladies Foliaires 🍃",
        "subtitle": "Protection phytosanitaire intelligente et traitements éco-responsables",
        "bullets": [
            "Détection par Vision : Diagnostic instantané sur photo de feuille ou échantillon.",
            "Maladies Ciblées : Chenille légionnaire, Mildiou filaire, Rouille, Virose du riz...",
            "Traitements Biologiques : Recettes d'Huile de Neem, purin d'ortie et méthodes bio.",
            "Traitements Chimiques Raisonnés : Conseils de dosage et sécurité en cas d'urgence."
        ]
    },
    {
        "title": "5. Partage Réseau & Tunnel Ngrok avec QR Code 📱",
        "subtitle": "Déploiement universel et navigation multi-utilisateurs indépendante",
        "bullets": [
            "Tunneling Ngrok Sécurisé : URL HTTPS publique générée automatiquement au lancement.",
            "Scan QR Code CLI & Web : QR Code affiché dans le terminal et dans l'onglet Mode d'emploi.",
            "Autonomie Totale : Plusieurs utilisateurs sur smartphone font leurs propres requêtes.",
            "Flexibilité : Basculement automatique sur Localtunnel / IP local en cas de besoin."
        ]
    },
    {
        "title": "6. Conclusion & Perspectives d'Avenir 🚀",
        "subtitle": "Vers une agriculture malienne connectée et résiliente",
        "bullets": [
            "Bilan : Outil decisionnel complet combinant IA, 3D, météo et accessibilité mobile.",
            "Impact : Reduction des pertes financières et meilleure anticipation climatique.",
            "Perspectives : Intégration d'imagerie satellite (NDVI) et capteurs de sol IoT en temps réel.",
            "Déploiement : Extension aux coopératives agricoles et pays membres de la CEDEAO/UEMOA."
        ]
    }
]

for slide_info in slides_data:
    slide = prs.slides.add_slide(blank_slide_layout)
    
    # Fond sombre
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = EMERALD_DARK

    # En-tete (Titre)
    txBox = slide.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(11.7), Inches(1.2))
    tf = txBox.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = slide_info["title"]
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = EMERALD_PRIMARY
    
    p2 = tf.add_paragraph()
    p2.text = slide_info["subtitle"]
    p2.font.size = Pt(14)
    p2.font.color.rgb = GOLD_ACCENT

    # Boite de contenu principal (Bullets)
    content_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.7), Inches(4.5))
    ctf = content_box.text_frame
    ctf.word_wrap = True
    
    for i, bullet_text in enumerate(slide_info["bullets"]):
        cp = ctf.paragraphs[0] if i == 0 else ctf.add_paragraph()
        cp.text = "• " + bullet_text
        cp.font.size = Pt(18)
        cp.font.color.rgb = TEXT_WHITE
        cp.space_after = Pt(18)

output_path = "/home/lex_luthor/Documents/A-projets puissants/MaliAgri_AI/MaliAgri_AI_Presentation.pptx"
prs.save(output_path)
print(f"Presentation PowerPoint generee avec succes : {output_path}")
