# Modèles de demande d’archives de terrain au Mali — SENEKELA IA

À utiliser pour solliciter des **vraies photos de feuilles prises au Mali** et des **relevés de rendement mesurés** auprès des institutions agricoles maliennes et régionales. Aucune de ces institutions ne publie actuellement de jeu de photos foliaires en libre téléchargement ; une demande directe est donc nécessaire.

> **Règle d’honnêteté :** une photo ou un relevé n’est accepté que s’il est accompagné de la **région, la culture, la date, la personne/structure qui a observé, le symptôme confirmé par un spécialiste et le consentement de diffusion**. Sans ces éléments, la donnée reste non utilisable pour la validation terrain.

---

## 1. Objet et destinataires

**Objet :** Demande de collaboration — mise à disposition d’archives de photos foliaires et de relevés de rendement pour l’outil agricole SENEKELA IA (Mali)

**Destinataires prioritaires :**
1. **IER — Institut d’Économie Rurale (Mali)** — essais, prospections pathologiques régionales, données de rendement parcellaires.
2. **OPV — Office de Protection des Végétaux (Mali)** — fiches et photographies de surveillance phytosanitaire ; référence institutionnelle : `https://www.ippc.int/fr/countries/mali/`.
3. **AfricaRice** — séries riz (Mali / Sahel) : viroses, blast, essais de rendement.
4. **ICRISAT Afrique de l’Ouest** — séries mil, sorgho, arachide, niébé : mildiou, rouille, anthracnose, essais de rendement.
5. **En complément : USTTB (Bamako), INP-HB (Côte d’Ivoire)** pour les travaux d’imagerie et de pathologie végétale, et les **services agricoles régionaux / coopératives**.

---

## 2. Modèle de courriel / lettre (à adapter)

> **À :** [Direction / service compétent de l’institution]
> **Objet :** Demande d’archives terrain réelles pour SENEKELA IA — [région / culture]
>
> Madame, Monsieur,
>
> Nous développons **SENEKELA IA**, un outil d’aide aux producteurs maliens pour l’identification des maladies des cultures et l’estimation des rendements. L’application est actuellement en service à l’adresse `https://senekela-ia.onrender.com`, avec des données météorologiques, de prix et de rendement réelles et sourcées.
>
> Afin que le module de diagnostic foliaire et le module de rendement soient **validés sur des données réellement observées au Mali** — et non sur des jeux synthétiques ou étrangers — nous souhaiterions obtenir, avec votre accord, des archives de terrain que vous auriez produites :
>
> - **Photos de feuilles** prises au Mali, datées et localisées (région, culture, symptôme observé, validation par un agronome), couvrant les classes suivantes : `chenille_legionnaire`, `mildiou`, `rouille`, `virose_riz`, `anthracnose`, `alternariose`, `fusariose`, `plante_saine`.
> - **Relevés parcellaires mesurés** : région, culture, saison, année, surface délimitée (ha), rendement pesé (kg/ha) et méthode de mesure.
>
> **Objectif quantitatif minimal :** 20 photos validées par classe sur au moins 6 classes (soit 120 photos minimum) et 30 relevés parcelliers validés.
>
> Pour chaque élément, merci d’indiquer : **lieu (région), date d’observation, culture, symptôme ou mesure, identité du responsable de l’observation, et conditions de diffusion / consentement**. Les données seront utilisées uniquement pour la recherche et l’évaluation de SENEKELA IA, avec citation de votre institution et sans cession commerciale. Toute donnée non autorisée sera exclue.
>
> Seriez-vous en mesure de nous orienter vers le service ou le projet détenteur de ces séries, ou de nous indiquer la marche à suivre pour une demande formelle ?
>
> Nous vous remercions par avance pour votre appui à une agriculture malienne fondée sur des données vérifiables.
>
> Cordialement,  
> [Nom] — [Structure / contact]  
> [Téléphone] — [Courriel]

---

## 3. Ce qui est recevable dans SENEKELA IA (à joindre en annexe au courriel)

| Champ photo | Obligatoire | Valeurs attendues |
|---|---|---|
| `region` | oui | Une des 20 régions de l’application (ex. `Sikasso`, `Ségou`, `Koulikoro`, `Mopti`, `Bamako`, `Kayes`…) |
| `crop` | oui | Une des 20 cultures (ex. `Riz`, `Maïs`, `Milet`, `Sorgho`, `Coton`, `Arachide`, `Niébé`, `Tomate`…) |
| `label` | oui | Exactement : `chenille_legionnaire`, `mildiou`, `rouille`, `virose_riz`, `anthracnose`, `alternariose`, `fusariose`, `plante_saine` |
| `observed_date` | oui | Date réelle de prise de vue (`AAAA-MM-JJ`) |
| `observer` | oui | Nom du photographe ou de l’agent |
| `organization` | recommandé | Institution / coopérative / projet |
| `consent` | **oui** | Consentement explicite de diffusion coché |
| Validation | oui | Revue par un agronome muni du jeton serveur (`pending` → `validated`) |

| Champ relevé | Obligatoire | Valeur attendue |
|---|---|---|
| `region`, `crop` | oui | Références exactes ci-dessus |
| `season`, `year` | oui | Ex. `Hivernage`, `2026` |
| `area_ha` | oui | Surface délimitée mesurée (> 0) |
| `measured_yield_kg_ha` | oui | Rendement **pesé** ramené en kg/ha (> 0) |
| `measurement_method` | oui | Description de la pesée et du protocole |
| `observed_date`, `observer`, `organization`, `consent` | oui | Traçabilité et consentement |

**Non recevable :** photos issues d’Internet / ImageNet, jeux étrangers présentés comme maliens, rendements estimés à l’œil, images retouchées, absence de date ou de consentement.

---

## 4. Après réception
Se reporter à `GUIDE_COLLECTE_TERRAIN.md` (section 5 et section 7) pour le dépôt via l’interface ou l’import par lot, puis la revue agronome.
