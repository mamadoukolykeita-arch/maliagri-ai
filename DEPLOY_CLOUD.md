# Déploiement permanent - MaliAgri AI

Objectif : une URL fixe qui n'expire jamais, avec l'interface et l'API sur le **même port**.

## Principe

Le `Dockerfile` à la racine :
1. compile le frontend React (`npm ci` + `npm run build`) ;
2. copie le résultat dans `backend/static/` ;
3. démarre FastAPI, qui sert à la fois l'interface `/` et l'API `/api/...`.

Le fichier `render.yaml` décrit le service gratuit à déployer.

## 1. Mettre le code sur GitHub

```bash
gh repo create TON_PSEUDO/maliagri-ai --public --source . --remote origin --push
```

Remplace `TON_PSEUDO` par ton identifiant GitHub. Si le dépôt existe déjà :

```bash
git remote add origin https://github.com/TON_PSEUDO/maliagri-ai.git
git push -u origin main
```

## 2. Déployer sur Render (gratuit)

1. Ouvre https://dashboard.render.com et connecte-toi avec **GitHub**.
2. **New** → **Blueprint**.
3. Choisis le dépôt `maliagri-ai`, branche `main`.
4. Render détecte `render.yaml` → **Apply**.

Tu obtiens une URL permanente du type :

```text
https://maliagri-ai.onrender.com
```

Le plan gratuit met le service en sommeil après inactivité : la première visite peut prendre ~30 secondes. Le lien, lui, ne change jamais.

## 3. Installer sur le téléphone (appli)

Le site est une **PWA** (manifest + service worker + icônes dans `frontend/public/`).

- iPhone : Safari → **Partager** → **Sur l'écran d'accueil**.
- Android : Chrome → menu ⋮ → **Installer l'application**.

L'icône `M` apparaît sur l'écran d'accueil. L'app s'ouvre en plein écran et fonctionne comme une appli.

## 4. Mettre à jour après une modification

```bash
git add .
git commit -m "Mise à jour"
git push
```

Render redéploie automatiquement.

## Notes

- Les dépendances lourdes et non utilisées (torch, transformers, OpenCV, GeoPandas) sont exclues de `backend/requirements-cloud.txt` pour un déploiement rapide.
- Le token Ngrok présent dans `start_ngrok.py` n'est pas utilisé en production.
- Les fichiers `.pkl`/`.pth` ne sont pas encore branchés sur le code : la recommandation repose sur des règles agronomiques et la détection de maladies est simulée.
