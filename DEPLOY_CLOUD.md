# Hébergement permanent — SENEKELA IA ✅

**EN LIGNE :** https://senekela-ia.onrender.com

Le site est déployé sur Render (service `senekela-ia`) depuis le dépôt GitHub :
https://github.com/mamadoukolykeita-arch/senekela-ia

Le `Dockerfile` compile le frontend React puis lance FastAPI qui sert **l'interface et l'API sur le même port**. Le `render.yaml` décrit le service gratuit.

## Installer sur le téléphone (PWA)

- iPhone : Safari → **Partager** → **Sur l'écran d'accueil**.
- Android : Chrome → menu ⋮ → **Installer l'application**.

L'icône SENEKELA IA apparaît sur l'écran d'accueil.

## Mettre à jour

```bash
# depuis le dossier du projet
git add .
git commit -m "Mise à jour SENEKELA IA"
git push
```

Si le déploiement automatique ne se déclenche pas sur le plan gratuit :
Render Dashboard → **Manual Deploy → Deploy latest commit**. Le lien ne change pas.

## À savoir

- Plan gratuit : le service s'endort après inactivité ; première visite ~50 secondes.
- Ton Mac peut rester éteint.
- `backend/requirements-cloud.txt` contient uniquement les dépendances nécessaires à l'API, OpenCV et aux modèles scikit-learn.
- Les trois modèles (`leaf_disease_model.pkl`, `crop_type_model.pkl`, `crop_yield_model.pkl`) sont réellement entraînés (v5, script `backend/scripts/train_all_models.py`) sur des données synthétiques calibrées par le référentiel vérifié ; métriques consultables via `GET /api/models`. Voir `backend/models_trained/README.md`.
- Le diagnostic photo reste indicatif jusqu'à l'obtention de vraies images étiquetées par un agronome.
