# FICHE TERRAIN — SENEKELA IA (Mali) · à imprimer

**Région : _______________________    Village / parcelle : _______________________    Date : ____ / ____ / 2026**
**Observateur : _____________________    Structure : _______________________    Téléphone : ________________**
**Consentement explicite du contributeur pour diffusion des photos/relevés : ☐ Oui  ☐ Non** *(sans « Oui », la donnée n'est pas recevable)*

> **Prise de vue :** smartphone, lumière naturelle, sans filtre ni retouche, feuille nette cadrée de dessus. **1 photo = 1 étiquette.** Aucune photo trouvée sur Internet / ImageNet. N'écrire que ce qui a été **réellement observé**.

## 1. Checklist photos — 20 minimum par classe, sur au moins 6 classes

| ☐ | Étiquette exacte (à recopier telle quelle dans `photos.csv`) | Culture | Repère à confirmer sur la feuille | N° photos | Nom du fichier JPG |
|---|---|---|---|---|---|
| ☐ | `plante_saine` | __________ | Limbe intact, aucune tache ni déformation | ____ / 20 | __________________ |
| ☐ | `chenille_legionnaire` | __________ | Trous / morsures, fragments ou sciure visibles | ____ / 20 | __________________ |
| ☐ | `mildiou` | __________ | Taches chlorotiques / décoloration, feutrage éventuel | ____ / 20 | __________________ |
| ☐ | `rouille` | __________ | Pustules orange-brun poudreuses sur le limbe | ____ / 20 | __________________ |
| ☐ | `virose_riz` | __________ | Mosaïque, striures, enroulement / nanisme (riz) | ____ / 20 | __________________ |
| ☐ | `anthracnose` | __________ | Taches nécrotiques sombres, contours nets | ____ / 20 | __________________ |
| ☐ | `alternariose` | __________ | Taches brunes concentriques (« cibles »), halos jaunes | ____ / 20 | __________________ |
| ☐ | `fusariose` | __________ | Jaunissement unilatéral, brunissement vasculaire | ____ / 20 | __________________ |

**Total photos réellement prises au Mali : ______**    **Classes atteignant 20 : ______ / 8** *(seuil : ≥ 6)*

**Pour chaque photo, noter :** `filename.jpg ; région ; culture ; étiquette ; AAAA-MM-JJ ; observateur ; organisation ; consentement=Oui`

## 2. Grille de relevés parcellaires — 30 minimum (mesurés et pesés)

| N° | Région | Culture | Saison / Année | Surface délimitée (ha) | Récolte **pesée** (kg) | Rendement calculé (kg/ha) | Méthode de mesure (ex. « pesée sur 0,25 ha, 3 points ») | Date | Observateur |
|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | |
| 2 | | | | | | | | | |
| 3 | | | | | | | | | |
| 4 | | | | | | | | | |
| 5 | | | | | | | | | |

*Reproduire cette grille pour atteindre 30 relevés. **Aucune estimation à l'œil** : la surface est délimitée et la récolte est pesée.*

## 3. Revue agronome (à faire après dépôt dans `#explore/terrain`)

**Nom de l'agronome : _______________________    Date de revue : ____________**
**Décision : ☐ `validated`   ☐ `rejected`   ☐ `pending`    Observations : ______________________________________**

## 4. Rappel de la chaîne d'honnêteté

1. Dépôt dans `https://senekela-ia.onrender.com/#explore/terrain` ou import par lot (`backend/scripts/import_terrain_lot.py`) → statut `pending`.
2. Revue par l'agronome avec le jeton configuré sur Render → `validated`.
3. **Export ZIP** depuis la carte « Sauvegarde & restauration » avant chaque redéploiement Render (disque Free éphémère), puis réimport après.
4. Seuils de validation : **≥ 20 photos validées/classe sur ≥ 6 classes** et **≥ 30 relevés validés**. En dessous, l'application reste honnêtement « Indicatif · non_validé_terrain ».

*Référence détaillée : `GUIDE_COLLECTE_TERRAIN.md`.*
