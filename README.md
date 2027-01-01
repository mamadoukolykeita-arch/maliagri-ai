# SENEKELA IA 🌱

Assistant agronomique du Mali : **recommandation de cultures**, **scan de feuille automatique (OpenCV + ML)**, **assistant vocal documentaire (RAG)**, **calendrier cultural & alertes par zone**, **prix des marchés (81 relevés réels WFP/PAM + estimations indicatives)**, **météo réelle en direct (Open-Meteo, repli MET Norway)**, **rendements calibrés sur FAOSTAT 2024**, **mode sombre**, **mode hors ligne** et **alertes SMS**.

Lien public officiel : **https://senekela-ia.onrender.com**

---

## Fonctionnalités

- **Recommandation de culture** : moteur déterministe et explicable (région, sol, saison, pluviométrie, température, budget) → score, rendement, coût, revenu, bénéfice net, ROI, fenêtre de semis, alertes budget/irrigation, **source + niveau de confiance + orientation agent**, historique SQLite et export CSV.
- **Diagnostic des maladies par photo (OpenCV + modèle entraîné)** : détection automatique dès la prise/import de la photo ; extraction de 12 indicateurs visuels (vert/jaune/brun, lésions, taches, bords, netteté, HSV) + `MLP 128-64` retenu par validation croisée 3 plis et comparaison de 5 algorithmes + ensemble sur **320 000 échantillons** (8 classes, accuracy test 81,53 % · macro-F1 81,55 % · CV F1 80,29 %), fusion avec symptômes/culture, contrôle de qualité de la photo, traitements biologique/chimique, prévention, **sources + confiance + orientation vers un agent avant tout pesticide**. Résultat indicatif (jeu synthétique calibré, non validé sur photos terrain).
- **Assistant vocal RAG** : entrée à la voix (Web Speech API `fr-FR`) ou au clavier, réponse vocale optionnelle ; les réponses sont construites **exclusivement à partir des documents vérifiés et données structurées** du référentiel, avec citations (titre, origine, date, pertinence), niveau de confiance et orientation agent (surtout pesticides). Aucune réponse inventée.
- **Calendrier cultural & alertes par zone** : fenêtres de semis par région et saison, alertes agroclimatiques/phytosanitaires datées (chaleur, pluie, sécheresse, vent, risque foliaire, prudence pesticide, date des prix), chacune avec source et confiance.
- **Prix des marchés par région** : **81 prix de détail réellement observés** (WFP/PAM VAM Mali, 2025–2026) marqués « Réel (observé) » avec marché, date et lien source ; les autres combinaisons affichent une estimation clairement marquée « Indicatif ».
- **Météo** : prévisions réelles en direct **Open-Meteo** par défaut aux coordonnées des 20 régions (7 jours), avec repli automatique sur **MET Norway** (`api.met.no`) puis, si le direct est indisponible, sur la normale saisonnière signalée comme telle.
- **Vigilances officielles (v6.3)** : lecture en direct des alertes publiées par l'**Agence Nationale de la Météorologie du Mali (Mali-Météo, ex-DNM)** sur `https://malimeteo.ml/alertes/` (`GET /api/official-alerts`, affichées dans l'onglet Calendrier), avec liens vers les bulletins officiels et l'**Office de Protection des Végétaux (OPV)** via la page IPPC Mali.
- **Données terrain & validation agronome (v6.3)** : onglet « Explorer → Terrain » + API `/api/field/*` pour déposer des photos de feuilles étiquetées et des relevés parcelliers réels (kg/ha, méthode, observateur, consentement). Le jeu démarre à **0** : une donnée n'est comptée « réelle validée » qu'après revue par un agronome muni de `AGRONOMIST_REVIEW_TOKEN`. `/api/field/status` et `/api/field/evaluation` indiquent honnêtement si les modèles restent « non validés sur terrain ».
- **Scénario 0 € (v6.4)** : `GET /api/field/export` télécharge le jeu terrain complet en ZIP (photos + métadonnées) et `POST /api/field/import` le réimporte sans doublons ; le réimport de données validées exige le jeton agronome. Côté alertes, les **notifications PWA locales** (lorsque l'app est ouverte, vérification toutes les 10 min) offrent une alternative gratuite aux SMS, sans faux envoi.
- **Mode hors ligne (PWA)** : service worker + cache local du référentiel, des calendriers, des prix et des derniers résultats ; mention explicite des fonctions nécessitant une connexion (scan photo, RAG, SMS).
- **Alertes SMS** : inscription avec **consentement explicite** et désinscription, enregistrée en SQLite. Envoi réel uniquement si un fournisseur est configuré (`TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM`) ; sinon l'API et l'UI affichent clairement **« SMS non configuré »** + aperçu du message, sans prétendre l'avoir envoyé.

Pas de `random.choice`, pas de valeurs météo aléatoires, pas de fallback JS qui recalcule à côté de l'API.

---

## Base de données

- Source de référence : `backend/data/agro_reference.json` (v6.2.0).
- Base SQLite : `backend/data/senekela.db`, générée et validée par `backend/scripts/build_database.py` :
  - **20 régions du Mali**, 5 sols, **20 cultures**, 400 scores région/culture, 60 calendriers, 8 maladies, 8 tags de symptômes, 20 profils météo, **400 prix de marché datés (81 réels + 319 indicatifs)**, rendements nationaux réels FAOSTAT 2024 par culture, **9 documents sources RAG**, historique des analyses et abonnés SMS.
- Exports CSV/GeoJSON : `crop_data.csv`, `soil_data.csv`, `market_prices.csv`, `mali_geojson.json`.

---

## Données réelles intégrées (v6.2)

| Source | Données | Utilisation | Lien |
| --- | --- | --- | --- |
| **Open-Meteo** | Prévisions en direct (température, humidité, vent, pluie, 7 jours) aux coordonnées des 20 régions | Écran Météo, par défaut | https://open-meteo.com |
| **MET Norway (api.met.no)** | Prévisions en direct (température, humidité, vent, précipitations en mm, 7 jours) — repli automatique si Open-Meteo ne répond pas | Écran Météo & alertes, repli | https://www.met.no/en/About-us/API |
| **WFP (PAM) VAM Food Prices Mali (HDX)** | 81 prix de détail réellement observés au kg, marchés nommés, 2025-05 → 2026-10 | Écran Marchés + prix affiché dans la recommandation | https://data.humdata.org/dataset/wfp-food-prices-for-mali |
| **FAOSTAT 2024 — Mali (HDX)** | Rendements nationaux réels en kg/ha pour les 20 cultures | Base du calibrage des rendements parcelliers et du modèle de rendement | https://data.humdata.org/dataset/mli-faostat-crops-livestock-production |

| **Mali-Météo (ex-DNM)** | Vigilances officielles actives et bulletins de vigilance nationale | Onglet Calendrier, `GET /api/official-alerts` | https://malimeteo.ml/alertes/ |
| **IPPC / OPV Mali** | Autorité phytosanitaire officielle (orientation avant tout pesticide) | Liens officiels, `GET /api/referrals` | https://www.ippc.int/fr/countries/mali/ |

Les lignes issues de ces sources sont distinguées des estimations indicatives dans l'API (`/api/reference`, `/api/markets`, `/api/weather/{region}`) et dans l'interface. **Reste à acquérir :** un jeu de vraies photos de feuilles maliennes étiquetées par un agronome et des relevés parcelliers ; le circuit de dépôt et de validation est prêt dans l'onglet « Terrain » (`/api/field/*`), avec `AGRONOMIST_REVIEW_TOKEN` à configurer côté serveur.

**Kit de collecte terrain (aucune donnée inventée) :** `GUIDE_COLLECTE_TERRAIN.md` (protocole + seuils), `FICHE_TERRAIN_IMPRIMABLE.md` (fiche à imprimer), `DEMANDES_ARCHIVES_MALI.md` (modèles de demande à l'IER, l'OPV, AfricaRice, ICRISAT, USTTB/INP-HB) et `backend/scripts/import_terrain_lot.py` (import par lot avec contrôle des références, consentement explicite et sauvegarde ZIP).

### Activation des options serveur (configuration réelle)
Définir ces variables dans Render → Environment (ne jamais les committer) :
- `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM` : active l'envoi réel des SMS aux abonnés ayant consenti ; sans ces variables, `/api/sms/status` affiche « SMS non configuré » et `/api/sms/send` renvoie un aperçu sans rien envoyer.
- `AGRONOMIST_REVIEW_TOKEN` : active la revue agronome des photos et relevés terrain ; sans ce jeton, les dépôts restent « en attente » et ne sont jamais comptés comme données réelles validées.
- `SENEKELA_DATA_DIR` : dossier de données (base SQLite, photos terrain, évaluation). Pour une persistance Render, monter un disque persistant (ex. `/var/data`) puis définir `SENEKELA_DATA_DIR=/var/data`. **Important :** sur le plan Render Free, le disque persistant n'est pas disponible ; utiliser alors l'export/import ZIP de l'onglet « Terrain » avant chaque redéploiement (`GET /api/field/export`, `POST /api/field/import`).

---

## Entraînement de tous les modèles (v6.2)

```bash
cd backend
venv/bin/python scripts/train_all_models.py
```

Trois modèles réels sont entraînés, comparés (RandomForest, ExtraTrees, HistGradientBoosting, MLP) puis validés par **validation croisée 3 plis** + **jeu de test séparé (20 %)** :

| Artefact | Rôle | Jeu | Résultat test | CV |
| --- | --- | --- | --- | --- |
| `leaf_disease_model.pkl` | Scan de feuille (12 features OpenCV, 8 classes) | 320 000 | accuracy 0,8153 · macro-F1 0,8155 | macro-F1 0,8029 |
| `crop_type_model.pkl` | Choix de culture (10 features agro) | 45 000 | accuracy 1,0000 · macro-F1 1,0000 | macro-F1 0,9992 |
| `crop_yield_model.pkl` | Rendement indicatif (t/ha, base FAOSTAT 2024) | 45 000 | MAE 0,1086 · R² 0,9991 | R² 0,9960 |

- Script complet : `backend/scripts/train_all_models.py` ; détails : `backend/models_trained/README.md`.
- Rapport machine-readable : `backend/models_trained/training_report.json`, consultable via `GET /api/models`.
- Features OpenCV : `backend/app/services/leaf_scanner.py` ; wrapper agro : `backend/app/models/crop_predictor.py`.
- Jeux synthétiques calibrés sur le référentiel vérifié (dont les rendements réels FAOSTAT 2024) : résultats **indicatifs**, pas une validation terrain. Pour une validation agronomique complète, collecter des **vraies photos de feuilles étiquetées** et des **relevés de rendement parcellaires** puis ré-entraîner.

---

## Démarrage local

```bash
cd backend
venv/bin/python -m uvicorn app.main:app --reload --port 8000
# ouvrir http://localhost:8000
```

Développement frontend : `cd frontend && npm run dev`
Tests : `cd backend && venv/bin/python -m unittest discover -s tests -v`

---

## Déploiement

Render construit l'image Docker (`Dockerfile`) depuis ce dépôt et sert l'API + le frontend sur le même port. Le service s'appelle `senekela-ia` et l'URL officielle est `https://senekela-ia.onrender.com`. Détails : `DEPLOY_CLOUD.md`, `LIEN_PARTAGE.txt`.
