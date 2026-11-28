# MaliAgri AI 🌱 - Plateforme IA Agronomique du Mali v2.0

MaliAgri AI est une plateforme d'intelligence artificielle complète conçue pour aider les agriculteurs, coopératives et agronomes du Mali à optimiser le choix des cultures, la fertilisation, la prévention des maladies et la rentabilité financière, avec partage à distance par tunnel Ngrok et QR Code interactif.

---

## 🚀 Fonctionnalités Principales

1. **Recommandation de Cultures par IA (Scikit-Learn ML)** :
   - Analyse croisée de la **région du Mali**, du **type de sol**, de la **superficie (ha)**, du **budget (FCFA)** et de la **saison**.
   - Calcul des rendements (t/ha & total), chiffre d'affaires estimé, coûts et bénéfices nets en FCFA.
   - Graphique interactif de comparaison des cultures (Recharts).

2. **Carte Agrométéorologique Interactive du Mali** :
   - Visualisation interactive des 10 régions du Mali (Sikasso, Ségou, Koulikoro, Kayes, Mopti, Tombouctou, Gao, Kidal, Bamako, Ménaka).
   - Informations sur la pluviosité, le type de sol dominant et les cultures adaptées.

3. **Visualisation 3D de la Ferme (Three.js)** :
   - Simulation 3D interactive d'une parcelle agricole malienne avec croissance animée des cultures, éclairage jour/nuit et effets météo.

4. **Détection de Maladies de Plantes par IA (Computer Vision)** :
   - Diagnostic automatique des maladies foliaires (Chenille Légionnaire, Mildiou, Rouille, Virose du riz, Anthracnose).
   - Traitements biologiques (Neem, Purin) et chimiques recommandés.

5. **Météo Animée & Climatologie** :
   - Tableau de bord météo avec prévisions sur 7 jours, humidité du sol, vitesse du vent et fenêtre de semis idéale.

6. **Mode d'Emploi & Partage Ngrok QR Code 📱** :
   - Interface de partage interactif générant un **QR Code dynamique** et un **tunnel Ngrok sécurisé (HTTPS)**.
   - Permet aux utilisateurs sur smartphone ou PC distant d'accéder à l'application et d'effectuer leurs propres requêtes **indépendamment** de l'écran principal.
   - Affichage automatique du QR Code en version ASCII directement dans la console CLI au lancement.

---

## 🛠️ Architecture Technique

- **Backend** : Python 3.12, FastAPI, Scikit-Learn, Pandas, NumPy, Uvicorn, Pillow, PyNgrok, QRCode.
- **Frontend** : React 18, Vite, Three.js (@react-three/fiber), Recharts, Tailwind CSS, Lucide Icons, QRCode.react.

---

## 💻 Démarrage sur cet ordinateur (installation faite)

- Backend Python : environnement `backend/venv` avec **Python 3.13** et toutes les dépendances de `backend/requirements.txt`.
- Frontend : **Node.js/npm** installés et dépendances `npm install` faites dans `frontend/`.
- Tunnel public : `cloudflared` installé (lien https + QR code sans compte).

### Un seul commande pour tout lancer

```bash
cd "/Users/mamadoukolykeita/Documents/MALIAGRI_AI-main"
./partager.sh
```

**Lien permanent (n'expire pas) : https://maliagri-ai.onrender.com**

C'est cette adresse qu'il faut envoyer à tes amis. Elle fonctionne même si ton Mac est éteint.
Le QR code `QR_CODE_MALIAGRI.png` pointe vers ce lien permanent.

Le script `./partager.sh` reste utile seulement pour tester en local :
- Mac : `http://localhost:8000` (interface + API sur le même port),
- téléphone du même Wi-Fi : `http://192.168.1.24:8000`,
- documentation API : `http://localhost:8000/docs`.

Tous les détails sont dans `LIEN_PARTAGE.txt` et `DEPLOY_CLOUD.md`.

### Depuis VS Code

Ouvre le dossier, puis **Terminal → Run Task…** :
- `MaliAgri : TOUT lancer + lien public`
- `MaliAgri : backend FastAPI`
- `MaliAgri : frontend React`
- `MaliAgri : tests`

Interpréteur Python configuré : `backend/venv/bin/python`.

### Tests automatisés

```bash
cd backend
venv/bin/python -m unittest discover -s tests -v
```

### Important pour la présentation

Les fichiers `.pkl`/`.pth` dans `backend/models_trained/` ne sont **pas encore exploités** par le code : `app/services/ml_engine.py` et `app/services/disease_detector.py` utilisent des règles et une détection **simulée**. L'application est donc fonctionnelle pour une démo, mais les « IA » ne sont pas réellement entraînées sur ces modèles.

Le token Ngrok écrit dans `start_ngrok.py` doit être remplacé par le tien (ou ignoré : `partager.sh` utilise Cloudflared, sans token).

## ⚡ Démarrage Rapide

### Option A : Lancement Tout-en-Un (Backend + Frontend + Ngrok + QR Code CLI) 🚀

```bash
# Lancer le script de démarrage interactif
python3 start_ngrok.py
```
Le terminal affichera un **QR Code ASCII** et l'**URL Ngrok**. Scannez simplement le code avec un téléphone !

---

### Option B : Lancement Manuel Local

#### 1. Démarrer le Backend Python FastAPI

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

#### 2. Démarrer le Frontend React Vite

```bash
cd frontend
npm install
npm run dev
```

Accédez à la plateforme sur `http://localhost:5173`.
