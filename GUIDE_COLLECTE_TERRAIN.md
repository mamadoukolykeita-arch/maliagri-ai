# SENEKELA IA — Kit de collecte de données terrain réelles au Mali

Ce guide explique comment alimenter **honnêtement** le jeu terrain de SENEKELA IA avec de vraies photos et de vrais relevés pris au Mali, sans aucune donnée inventée ni importée d’un autre pays.

**État de référence :** `/api/field/status` → `0` photo validée, `0` relevé validé, modèles `non_validé_terrain` (« jeux synthétiques calibrés »). Il n’existe pas de jeu public libre de photos de feuilles étiquetées par agronome au Mali couvrant nos 8 classes ; les jeux étrangers (Ouganda, Côte d’Ivoire, Pakistan, etc.) ne sont donc pas importés comme données maliennes.

---

## 1. Objectifs chiffrés (seuils réels du serveur)

| Critère | Seuil | Effet |
|---|---|---|
| Photos de feuilles validées | **≥ 20 photos par classe**, sur **≥ 6 des 8 classes** (soit au minimum 120 photos validées) | `leaf_scan` passe de `non_validé_terrain` à `réel validé` et une évaluation terrain est calculée |
| Relevés parcellaires validés | **≥ 30 relevés validés** | `crop_yield` passe de `non_validé_terrain` à `réel validé` |

Chaque dépôt commence en `pending` et ne devient `validated` qu’après revue par un agronome muni du jeton `AGRONOMIST_REVIEW_TOKEN` configuré côté serveur. Aucun import ZIP ne peut contourner cette revue.

## 2. Les 8 étiquettes acceptées (exactes, sensible à la casse)

`chenille_legionnaire`, `mildiou`, `rouille`, `virose_riz`, `anthracnose`, `alternariose`, `fusariose`, `plante_saine`

Priorité de collecte recommandée (cultures maliennes + Classes les plus utiles) :

| Classe | Cultures prioritaires | Repère visuel à documenter |
|---|---|---|
| `plante_saine` | Riz, Maïs, Mil, Sorgho, Manioc*, Coton, Niébé | Feuille intacte, sans tache ni déformation |
| `chenille_legionnaire` | Maïs, Mil, Sorgho, Riz | Dégâts de mastication, trous, sciure/fragments sur feuille et plant |
| `mildiou` | Mil, Sorgho, Maïs, Tomate, Oignon | Taches chlorotiques/infectieuses, feutrage ou décoloration selon culture |
| `rouille` | Mil, Sorgho, Maïs, Haricot vert | Pustules orange-brun poudreuses sur la face supérieure du limbe |
| `virose_riz` | Riz | Mosaïque, striures, nanisme, enroulement / déformation du limbe |
| `anthracnose` | Sorgho, Maïs, Mangue, Haricot vert, Tomate | Taches nécrotiques foncées, contours souvent nets, parfois lésions sur tige/fruit |
| `alternariose` | Tomate, Pomme de terre, Sésame, Coton | Taches brunes concentriques avec halos jaunes (« taches en cibles ») |
| `fusariose` | Maïs, Sorgho, Tomate, Coton, Niébé | Jaunissement/flétrissement unilatéral, brunissement vasculaire, pourriture base/tige |

\* Le manioc n’est pas dans la liste des 20 cultures de l’application ; si tu collectes du manioc, commence par Riz/Maïs/Mil/Sorgho qui sont référencés.

## 3. Protocole photo (pour que la photo soit réellement exploitable)

1. **Prise de vue** : smartphone, **lumière naturelle**, sans filtre, sans retouche, sans flash direct si évitable.
2. **Cadrage** : la feuille occupe l’essentiel de l’image, nette, observée de dessus ; ajouter si possible une seconde photo du plant entier pour le contexte (une seule photo par dépôt).
3. **Métadonnées obligatoires** dans `#explore/terrain` :
   - `region` : une des 20 régions exactes (ex. `Sikasso`, `Ségou`, `Koulikoro`, `Mopti`, `Bamako`, `Kayes`, `Tombouctou`, `Gao`, `Kidal`, `Ménaka`, `Taoudénit`, `Bandiagara`, `Bougouni`, `Dioïla`, `Douentza`, `Kita`, `Koutiala`, `Nara`, `Nioro du Sahel`, `San`)
   - `crop` : une des 20 cultures exactes (ex. `Riz`, `Maïs`, `Milet`, `Sorgho`, `Coton`, `Arachide`, `Niébé`, `Tomate`, `Oignon`, `Mangue`, `Anacarde`, `Igname`, `Patate douce`, `Pomme de terre`, `Fonio`, `Gombo`, `Haricot vert`, `Chou`, `Pastèque`, `Sésame`)
   - `label` : une des 8 classes ci-dessus
   - `observed_date` : date réelle de prise de vue (AAAA-MM-JJ)
   - `observer` : nom réel du photographe
   - `organization` : recommandé (producteur, coopérative, IER, OPV, projet…)
   - `consent` : **case à cocher obligatoire** (consentement explicite du contributeur)
4. **Format** : JPEG/PNG lisible, **≤ 8 Mo**.
5. **Vérification terrain** : si possible, faire confirmer le symptôme par un agent agricole / service phytosanitaire avant la revue finale.

## 4. Protocole relevé de rendement (30 minimum)

Chaque relevé doit être **mesuré**, jamais estimé à l’œil :

- `region`, `crop` : références exactes de la section 3
- `season` : `Hivernage` ou `Contre-saison` (ou saison locale documentée)
- `year` : année réelle d’observation
- `area_ha` : surface réellement délimitée et mesurée (ha, > 0)
- `measured_yield_kg_ha` : rendement **pesé** sur cette parcelle délimitée, ramené en kg/ha (> 0)
- `measurement_method` : décrire la méthode (ex. « Pesée sur parcelle délimitée de 0,25 ha, 3 points de récolte »)
- `observed_date`, `observer`, `organization`, `consent`

## 5. Déroulé dans l’application (étape par étape)

1. Ouvrir `https://senekela-ia.onrender.com/#explore/terrain`
2. Déposer les photos et les relevés (ils arrivent en `pending`).
3. Revue agronome : nom du revueur + jeton `AGRONOMIST_REVIEW_TOKEN` (confidentiel, déjà configuré sur Render) → décision `validated` ou `rejected`.
4. Vérifier `/api/field/status` : les compteurs `validated` augmentent ; les modèles ne changent de statut qu’aux seuils.
5. **Avant chaque redéploiement Render** (plan Free = disque éphémère) : cliquer « Télécharger le ZIP » dans la carte « Sauvegarde & restauration du jeu terrain », puis « Réimporter » après redéploiement. L’import refuse toute archive contenant `validated` sans le jeton agronome.

## 6. Où chercher des archives maliennes existantes (non indexées publiquement)

Aucune de ces institutions ne publie de jeu de photos foliaires librement téléchargeable, mais elles détiennent des archives de prospection et peuvent fournir des séries datées et localisées avec accord de partage :

| Institution | Ce qu’on peut lui demander |
|---|---|
| **IER — Institut d’Économie Rurale (Mali)** | Archives d’essais et de prospection pathologique par région/culture, avec photos et relevés de rendement |
| **OPV — Office de Protection des Végétaux (Mali)** | Fiches et photos de vigilance phytosanitaire, campagnes de surveillance : portail de référence `https://www.ippc.int/fr/countries/mali/` |
| **AfricaRice** | Séries riz (Mali / Sahel) : viroses, blast, rendements parcellaires |
| **ICRISAT Afrique de l’Ouest** | Séries mil/sorgho/arachide/niébé : mildiou, rouille, anthracnose, essais rendement |
| **USTTB / INP-HB** | Travaux de imagerie et pathologie végétale (contacter directement les auteurs pour les jeux non publiés) |

Demander à chaque fournisseur : **lieu (région), date, culture, symptôme confirmé par qui, consentement de diffusion, et droit d’usage pour la recherche** — sans ces éléments, une photo ne peut pas être comptée comme « réel validé ». Modèle de courriel prêt à l’emploi : `DEMANDES_ARCHIVES_MALI.md`.

## 7. Import par lot (quand les vraies données arrivent en archive)

Fiche imprimable à emporter au champ : `FICHE_TERRAIN_IMPRIMABLE.md`.

Pour déposer 120+ photos et 30+ relevés d’un coup, sans les saisir une par une :

```bash
# 1. Créer un dossier avec les en-têtes CSV vierges et photos/
python3 backend/scripts/import_terrain_lot.py --init-templates ./lot_terrain

# 2. Copier les vrais JPG dans ./lot_terrain/photos/ et remplir photos.csv / yields.csv
#    photos.csv : filename,region,crop,label,observed_date,observer,organization,consent
#    yields.csv : region,crop,season,year,area_ha,measured_yield_kg_ha,measurement_method,observed_date,observer,organization,consent

# 3. Vérifier localement (aucun envoi)
python3 backend/scripts/import_terrain_lot.py --dir ./lot_terrain --consent-declared --dry-run

# 4. Déposer (statut pending), puis exporter une sauvegarde ZIP
python3 backend/scripts/import_terrain_lot.py --dir ./lot_terrain --consent-declared \
    --backup ./sauvegarde_terrain.zip

# 5. Revue agronome (uniquement si un agronome a réellement vérifié chaque ligne)
AGRONOMIST_REVIEW_TOKEN=<jeton> python3 backend/scripts/import_terrain_lot.py \
    --dir ./lot_terrain --consent-declared --review --reviewer "Dr Nom" \
    --backup ./sauvegarde_terrain.zip

# 6. À tout moment, télécharger la sauvegarde ZIP avant un redéploiement Render Free
python3 backend/scripts/import_terrain_lot.py --export-only ./sauvegarde_terrain.zip
```

Le script **ne génère aucune donnée** : il refuse tout départ sans `--consent-declared`, valide les 20 régions, les 20 cultures, les 8 étiquettes et les dates avant envoi, et laisse chaque élément en `pending` sauf appel explicite de `--review` avec le jeton serveur.
