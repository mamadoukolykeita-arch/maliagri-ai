"""Génère SENEKELA_IA_Documentation.pdf et .docx à partir d'un contenu unique et vérifié."""
from pathlib import Path
from shutil import copyfile

from docx import Document
from docx.shared import Pt, RGBColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

ROOT = Path(__file__).resolve().parents[2]
BASENAME = "SENEKELA_IA_Documentation"
VERSION = "6.4.0"

TITLE = "SENEKELA IA"
SUBTITLE = "L'intelligence du champ malien"
HEADER = f"Fiche de synthèse & documentation produit — v{VERSION} (données réelles vérifiées)"

SECTIONS = [
    ("1. Présentation générale", [
        "SENEKELA IA est une plateforme d'intelligence artificielle agronomique conçue pour les producteurs, coopératives et conseillers agricoles du Mali. Elle aide à prendre des décisions fiables : choix de culture, diagnostic des maladies par photo (détection directe dès la prise de photo), calendrier cultural, alertes, météo réelle, vigilances officielles, prix des marchés et assistant vocal documentaire.",
        "Chaque conseil est sourcé, daté et accompagné d'un niveau de confiance ; en cas de doute, surtout avant tout traitement pesticide, l'application oriente vers un agent agricole ou le service phytosanitaire local.",
    ]),
    ("2. Interface v6.4", [
        "Mode sombre par défaut, avec bascule clair/sombre ; interface en vert profond et or, tableau de bord allégé (4 accès rapides + lien assistant vocal).",
        "Scan : la détection se lance automatiquement dès la sélection de la photo (caméra ou galerie).",
        "Les lignes issues de données réelles sont marquées « Réel (observé) » ; les estimations restent marquées « Indicatif ».",
        "Onglet « Explorer → Terrain » : dépôt de photos de feuilles et de relevés parcelliers réels, avec revue agronome obligatoire avant toute promotion en « donnée réelle validée », et sauvegarde/restauration ZIP du jeu terrain (scénario 0 €).",
        "Calendrier & alertes : notifications PWA locales gratuites sur l'appareil lorsque l'application est ouverte (alternative aux SMS), en plus des vigilances officielles Mali-Météo.",
    ]),
    ("3. Modules fonctionnels", [
        "Recommandation de culture : région, sol, saison, surface, budget → score, rendement indicatif calibré sur FAOSTAT 2024, coût, revenu, bénéfice net, fenêtre de semis, prix observé WFP/PAM quand disponible, sources et confiance.",
        "Scan de feuille : photo analysée par OpenCV (12 indicateurs) + modèle ML, avec détection automatique, probabilités, qualité d'image et prudence sanitaire.",
        "Calendrier & alertes : fenêtres de semis/récolte par zone, alertes datées ; notifications PWA locales gratuites (app ouverte, vérification toutes les 10 min) ; envoi SMS réel uniquement avec Twilio configuré et consentement explicite (sinon « SMS non configuré » et aperçu, sans faux envoi).",
        "Vigilance officielle : lecture en direct des alertes actives de l'Agence Nationale de la Météorologie du Mali (Mali-Météo, ex-DNM) sur malimeteo.ml/alertes/, avec liens vers les bulletins officiels et l'OPV via la page IPPC Mali.",
        "Météo réelle en direct : Open-Meteo par défaut aux coordonnées des 20 régions, repli automatique sur MET Norway (api.met.no), puis normale saisonnière signalée « live_unavailable » si le direct est indisponible.",
        "Marchés : 81 prix de détail réellement observés (WFP/PAM VAM Mali, 2025–2026) + estimations indicatives pour les combinaisons non couvertes, avec marché, date et lien source.",
        "Assistant vocal RAG : réponses issues uniquement des documents vérifiés indexés, avec citations.",
        "Guide & partage : documentation intégrée, QR code officiel, lien de partage, panneaux « Données réelles intégrées » et « Modèles entraînés ».",
    ]),
    ("4. Architecture technique", [
        "Backend : Python 3.13, FastAPI, SQLite, scikit-learn, OpenCV, joblib, SMS Twilio optionnel.",
        "Frontend : React 18, Vite, Tailwind CSS, Lucide, PWA, mode sombre/clair.",
        "Déploiement : Docker / Render (service web unique : API + frontend compilé).",
        "Dépôt : https://github.com/mamadoukolykeita-arch/senekela-ia",
        "Domaine : https://senekela-ia.onrender.com",
    ]),
    ("5. Données réelles intégrées (v6.3)", [
        "Météo en direct — Open-Meteo (https://open-meteo.com) puis MET Norway (https://api.met.no) en repli : prévisions réelles par coordonnées régionales pour les 20 régions du Mali ; si les deux sources directes échouent, la normale saisonnière est affichée et signalée comme telle.",
        "Prix des marchés — WFP (PAM) VAM Food Prices Mali via HDX (https://data.humdata.org/dataset/wfp-food-prices-for-mali) : 81 relevés réels de prix de détail au kg, marchés nommés, dates 2025-05 à 2026-10. Les autres combinaisons restent des estimations indicatives clairement étiquetées.",
        "Rendements nationaux — FAOSTAT « Production:Crops and Livestock Products » Mali 2024 via HDX (https://data.humdata.org/dataset/mli-faostat-crops-livestock-production) : rendements réels en kg/ha pour les 20 cultures, utilisés comme base du calibrage des estimations parcellaires (modulées par zone agro-climatique).",
        "Vigilances officielles — Agence Nationale de la Météorologie du Mali (Mali-Météo, ex-DNM) : https://malimeteo.ml/alertes/ (alertes lues telles que publiées, sans réécriture) ; orientation phytosanitaire — Office de Protection des Végétaux (OPV) : https://www.ippc.int/fr/countries/mali/.",
    ]),
    ("6. Modèles de machine learning (v6.2.0, statut v6.3)", [
        "Modèles réels comparés (RandomForest, ExtraTrees, HistGradientBoosting, MLP) par validation croisée 3 plis puis évalués sur un jeu de test séparé (20 %). Les jeux d'entraînement restent des profils synthétiques calibrés sur le référentiel vérifié (dont les rendements réels FAOSTAT 2024) : résultats indicatifs, pas une validation sur photos de terrain étiquetées.",
        "Scan de feuille : 320 000 profils (8 classes), MLP 128-64 — acc 81,53 % · F1 81,55 % · CV F1 80,29 %.",
        "Choix de culture : 45 000 profils, HistGradientBoosting 240 it. — acc/F1 100 % · CV F1 99,92 %.",
        "Rendement indicatif : 45 000 profils, ExtraTrees 120 arbres — R² 0,9991 · MAE 0,1086 t/ha · CV R² 0,9960.",
        "Ré-entraînement : cd backend && venv/bin/python scripts/train_all_models.py",
    ]),
    ("7. Référentiel et circuit terrain", [
        "20 régions du Mali (10 régions historiques + Bamako, Koutiala, Bougouni, San, Dioïla, Nioro du Sahel, Nara, Kita, Bandiagara, Douentza, Taoudénit), 5 types de sols, 20 cultures, 8 maladies, 400 lignes de prix (81 réelles + 319 indicatives), 9 documents RAG indexés. Stockage : backend/data/senekela.db + agro_reference.json.",
        "Circuit terrain (/api/field/*, onglet « Terrain ») : dépôt de photos de feuilles réelles (région, culture, étiquette, date, observateur, consentement) et de relevés parcelliers réels (rendement kg/ha, surface, méthode de mesure, date, observateur, consentement). Le jeu terrain démarre à zéro ; aucune donnée n'est pré-remplie ni générée.",
        "Une donnée n'est comptée « réelle validée » qu'après revue par un agronome authentifié par AGRONOMIST_REVIEW_TOKEN côté serveur. Tant que les seuils ne sont pas atteints (20 photos validées par classe sur au moins 6 classes ; 30 relevés parcelliers validés), /api/field/status et /api/models maintiennent le statut « non_validé_terrain » et l'étiquette « jeux synthétiques calibrés ». /api/field/evaluation ne calcule des métriques que sur les données validées.",
        "Persistance sans coût (v6.4) : GET /api/field/export télécharge un ZIP complet (photos, métadonnées, statuts de revue) à conserver avant chaque redéploiement ; POST /api/field/import le réimporte sans doublons et exige le jeton agronome si l'archive contient des données « validées ». Un disque persistant ou un stockage objet reste recommandé pour une conservation automatique.",
    ]),
    ("8. Sécurité, limites et éthique", [
        "Aucune invention : pas de météo inventée, pas de réponse RAG hors documents, pas de faux envoi SMS ; les notifications PWA sont locales (app ouverte) et ne prétendent pas être des SMS ni un push serveur.",
        "Chaque sortie affiche source, date et niveau de confiance ; les données réelles et indicatives sont distinguées.",
        "Les pesticides ne sont jamais prescrits de manière autonome : orientation vers un agent agricole / service phytosanitaire (OPV).",
        "Le scan de feuille n'est pas validé sur un jeu de vraies photos de terrain étiquetées par un agronome malien : une collecte réelle reste nécessaire pour une validation agronomique.",
        "Les métriques ML sont publiées honnêtement (jeux synthétiques calibrés, pas des photos de terrain).",
    ]),
    ("9. Activation des options serveur et lancement local", [
        "Variables optionnelles (voir .env.example, à définir dans Render → Environment) : TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM pour l'envoi réel de SMS ; AGRONOMIST_REVIEW_TOKEN pour la revue agronome des données terrain.",
        "Backend : cd backend && python -m venv venv && source venv/bin/activate && pip install -r requirements-cloud.txt && uvicorn app.main:app --reload",
        "Frontend : cd frontend && npm install && npm run build (servi par le backend via backend/static).",
        "Tests : cd backend && venv/bin/python -m unittest discover -s tests -v",
    ]),
]

FOOTER = "SENEKELA IA — l'intelligence du champ malien. Chaque conseil est sourcé, explicable et prudent."


def make_pdf(path: Path):
    styles = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=styles["Normal"], fontSize=9, leading=13, spaceAfter=5, textColor=colors.HexColor("#24382c"))
    head = ParagraphStyle("head", parent=styles["Heading2"], fontSize=12, leading=15, spaceBefore=10, spaceAfter=5, textColor=colors.HexColor("#0e3b2c"))
    title = ParagraphStyle("title", parent=styles["Title"], fontSize=20, textColor=colors.HexColor("#0e3b2c"))
    sub = ParagraphStyle("sub", parent=styles["Normal"], fontSize=11, textColor=colors.HexColor("#168755"), spaceAfter=3)
    meta = ParagraphStyle("meta", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#65776c"), spaceAfter=12)
    story = [Paragraph(TITLE, title), Paragraph(SUBTITLE, sub), Paragraph(HEADER, meta)]
    for heading, paras in SECTIONS:
        story.append(Paragraph(heading, head))
        for p in paras:
            story.append(Paragraph(p.replace("&", "&amp;").replace("<", "&lt;"), body))
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(FOOTER, meta))
    SimpleDocTemplate(str(path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                      topMargin=16 * mm, bottomMargin=16 * mm, title=f"{TITLE} — documentation v{VERSION}").build(story)


def make_docx(path: Path):
    doc = Document()
    doc.add_heading(TITLE, level=0)
    p = doc.add_paragraph(SUBTITLE)
    p.runs[0].font.color.rgb = RGBColor(0x16, 0x87, 0x55)
    doc.add_paragraph(HEADER)
    for heading, paras in SECTIONS:
        doc.add_heading(heading, level=1)
        for text in paras:
            doc.add_paragraph(text)
    doc.add_paragraph(FOOTER)
    doc.save(str(path))


def main():
    pdf = ROOT / f"{BASENAME}.pdf"
    docx = ROOT / f"{BASENAME}.docx"
    make_pdf(pdf)
    make_docx(docx)
    for target in (ROOT / "frontend/public/docs", ROOT / "backend/static/docs", ROOT / "frontend/dist/docs"):
        if target.exists():
            copyfile(pdf, target / f"{BASENAME}.pdf")
            copyfile(docx, target / f"{BASENAME}.docx")
    print(f"Généré : v{VERSION} → {pdf.name}, {docx.name}")


if __name__ == "__main__":
    main()
