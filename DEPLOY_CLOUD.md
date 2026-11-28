# Hébergement permanent - MaliAgri AI ✅

**EN LIGNE :** https://maliagri-ai.onrender.com

Le site est déployé sur Render depuis le dépôt GitHub :
https://github.com/mamadoukolykeita-arch/maliagri-ai

Le `Dockerfile` compile le frontend React puis lance FastAPI qui sert **l'interface et l'API sur le même port**. Le `render.yaml` décrit le service gratuit.

## Installer sur le téléphone (PWA)

- iPhone : Safari → **Partager** → **Sur l'écran d'accueil**.
- Android : Chrome → menu ⋮ → **Installer l'application**.

L'icône verte `M` apparaît sur l'écran d'accueil.

## Mettre à jour

```bash
cd "/Users/mamadoukolykeita/Documents/MALIAGRI_AI-main"
git add .
git commit -m "Mise à jour"
git push
```

Render redéploie automatiquement. Le lien ne change pas.

## À savoir

- Plan gratuit : le service s'endort après inactivité ; première visite ~50 secondes.
- Ton Mac peut rester éteint.
- Les dépendances lourdes inutilisées (torch, transformers, OpenCV, GeoPandas) sont exclues de `backend/requirements-cloud.txt`.
- Les fichiers `.pkl`/`.pth` ne sont pas encore branchés : démonstration fonctionnelle, pas de vrai modèle chargé.
