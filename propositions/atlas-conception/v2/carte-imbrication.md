# Carte d'imbrication (conception d'Atlas, version 2)

Pièce du livrable L1 (`08-prompt-version-2.md`, section 5). Elle répond à l'exigence P-5-02 de
`matrice-couverture.md`, et à C-1-02, A1-14 et A1-31 (« aucune carte d'imbrication »). Proposition à valider par T.
Ce document ne modifie ni le site, ni un registre, ni un seuil, ni une règle.

## 0. Comment lire ce document

### Ce qui a été lu

| Fichier | Ce qu'on en tire |
|---|---|
| `v2/referentiel-commun.md` | Les codes : étages, espaces ES-*, dispositions DI-*, lentilles LE-*, capacités CA-*, objets, cycles C0b à C5 |
| `v2/maquettes/architecture.js` | Les 25 modules (`nourrit`, `donnees`, `code`, `etat`) et les 21 zones d'écran |
| `v2/maquettes/salle.js`, `salle.html`, `construire_donnees.py` | Ce que la maquette lit et écrit réellement (adresse, exports, panneaux) |
| `02-modele-de-connaissances.md` (2.1 à 2.5) | Le contrat commun des objets, les objets, la table des relations |
| `04-experience.md` (4.2, 4.4, 4.6, 4.7, 4.9) | Espaces, capacités, zoom sémantique, contexte partagé, dispositions |
| `05-analyse-et-rigueur.md` (5.1, 5.2) | Les trois contrats de données, les opérations, le registre des indicateurs |
| `06-parcours.md` (6.11) | Quelles capacités chaque parcours sollicite |
| `07-technique-et-feuille-de-route.md` (7.2, 7.8) | Les modules de la version 1, les cycles, le chemin critique |
| `donnees/sorties/site/cartes/questions.json` | Les 27 questions : couches, lieux par rôle, politiques, séries, lectures |
| `donnees/sorties/site/cartes/competences.json` | 11 politiques, 146 porteurs, 698 communes, source S342 |
| `donnees/sorties/site/cartes/couches.json`, `indicateurs/*.json` | La fiche d'indicateur et l'identifiant de source de chaque couche |
| `donnees/sorties/site/recherche.json`, `cartes/acteurs.json`, `cartes/plan.json`, `acteurs/intercommunalites/242101491-cc-du-montbardois.json` | Ce que la recherche, les lieux et le réseau publient vraiment |
| `contenus/acteurs-carte.yaml` | La forme de chacun des 66 types de lieux (« guichet » ou non) |
| `proto/sous_themes.py`, `proto/publication.py`, `proto/vues/*.py` | La source des couches sans fiche d'indicateur |
| `v2/inventaire-conservation.md` | L'état réel des sources (section 1) et des travaux (section 3) |
| `v2/03-technique-et-cycles.md` (3.3, 3.6 à 3.8, 3.12, 3.13), `v2/cycle-0-bis.md` (sections 2 à 4), `v2/decisions-ordonnees.md` | Le chemin critique chiffré, les tâches T0b-01 à T0b-33, les décisions V2-xx (écrits le 28 novembre par d'autres travaux de la version 2 ; lus dans leur état de ce jour) |

### Méthode

- Deux petits scripts, gardés hors du dépôt, ont croisé `questions.json`, `couches.json`, `indicateurs/*.json` et
  `architecture.js`. Les tableaux des sections 2 et 4.4 en sortent tels quels.
- Les liens « nourrit » sont ceux d'`architecture.js`. Les liens « nourri par » en sont **calculés** (inverse exact).
- Un lien qui ne vient d'aucun fichier est marqué **à vérifier**. Un lien que je propose d'ajouter est marqué
  **à ajouter** ; il cite le document qui le justifie.
- Aucun code nouveau n'est inventé. Quand une fonction n'a pas de module, je l'écris « **aucun module** ».

### Conventions

- États d'un module : ceux d'`architecture.js` (existe, partiel, proposé, à vérifier).
- États d'une source : ceux de l'inventaire (chargée et publiée, bloquée, évoquée seulement…).
- Cycles : ceux du référentiel. Quand la version 1 ou l'inventaire en donnent un autre, c'est dit (section 7).
- Questions : `theme/question`, comme dans le référentiel (l'inventaire écrit `theme.question`).

## 1. Le principe

1. **Un seul contexte** (CA-CTX, module PU-CTX) : lieu, sélection, question, couche, période, comparaison,
   disposition. Il est dans l'adresse. Toutes les vues le lisent ; aucune ne l'écrit (04, 4.6, règles 1 et 2).
2. **Les vues émettent des intentions** (« sélectionner 21425 », « période 2019 ») ; le contexte les applique, puis
   tout se recalcule. Le flux est à sens unique.
3. **Des objets à contrat commun** (02, 2.1) : identifiant préfixé, type, validité, géométrie ou rattachement,
   provenance, certitude. Une famille qui le respecte hérite de la carte, de la fiche, de la recherche, de l'export.
4. **Trois contrats de données seulement** (05, 5.1) : la table territoriale (les valeurs), la collection d'objets
   localisés, le graphe (les relations).
5. **Une seule table des relations** (02, 2.4) : de, type, vers, territoire, début, fin, source, preuve, règle,
   nature, certitude, version.
6. **Des questions qui assemblent** (`questions.json`) : couches → valeurs ; lieux par rôle → équipements, services,
   institutions ; politiques → compétences et porteurs ; séries → temps. Une question est un contenu, pas du code.
7. **Des capacités transversales** (CA-*) qui servent toutes les questions sans rien savoir d'elles.
8. **Des dispositions** (DI-*) qui changent le panneau, jamais la charpente ; des **lentilles** (LE-*) qui changent
   ce que la carte colore.
9. **Une chaîne datée en amont** : chaque fichier publié porte la version des données ; un dossier garde le contexte
   et cette version (04, 4.6, règle 7).
10. **Ce qui ne tient pas encore** : le contrat commun des objets n'a aucun module, et la version des données n'est
    dans aucun fichier (sections 4 et 6).


## 2. Matrice objets × questions

### 2.1 D'un champ de la question à un objet

| Champ de `questions.json` | Objet (02, 2.2) | Où la correspondance se lit |
|---|---|---|
| (toujours) | **Territoire** : commune, intercommunalité, département | chaque couche porte `valeurs` (698 communes), `epci` et `departement` |
| `couches` | **Valeur** d'un **Indicateur** | `cartes/couches.json` → champ `fiche` → `indicateurs/<fiche>.json` → `source.id` |
| `series` | **Valeur** dans le temps (capacité CA-TEMPS) | `series/<id>.json` |
| `lieux[].organismes`, type de forme « guichet » | **Service** (prestation rendue au public) | `contenus/acteurs-carte.yaml`, champ `forme` (25 types « guichet ») ; annuaire S344 |
| `lieux[].organismes`, autres formes | **Institution** | idem (administration, siège, préfecture, chambre, justice, école, mairie) |
| `lieux[].employeurs` | **Institution** : établissement SIRENE (S347), posé comme lieu, filtré par activité (NAF) ou tranche d'effectif | `cartes/employeurs/<thème>.json` ; `cartes/acteurs.json` (sources S344, S355, S347) |
| `lieux[].zones` | **Équipement** : nature d'une zone d'activité ou d'intérêt de la BD TOPO | `cartes/plan.json` (source S356, 97 natures) |
| `lieux[].gares` | **Infrastructure** (gare) | `cartes/acteurs.json` (source S355) |
| `lieux[].monuments` | **Équipement** (monuments S331, musées S332) | `cartes/acteurs.json`, clé `patrimoine` |
| `politiques` | **Politique publique** → **Compétence** → **Institution** porteuse (relation « responsabilité ») | `cartes/competences.json` (S342 ; la loi quand aucun groupement ne déclare) |
| `gouvernance: true` | **Personne**, **Mandat** | une seule question : `institutions/democratie` |
| source de la couche | objet que l'inventaire donne à la source (Financement, Événement, Zonage ou Dispositif, Équipement compté…) | `inventaire-conservation.md`, section 1, colonne « Place proposée » |

Les couches sans fiche d'indicateur (30 sur 70) n'ont pas d'identifiant de source dans `couches.json` (seulement le
nom du producteur). Leur source a été lue dans le code de la chaîne : `proto/vues/societe.py` (S023, S030, S032,
S111, S313), `proto/vues/economie.py` (S026, S042), `proto/vues/habitat.py` (S065), `proto/publication.py`
(S042, S001 et S077, S331, S333, S340, S347, S348), l'inventaire pour S317, S363 et S371.

### 2.2 La matrice

Colonnes : **Ter** territoire · **Val** valeur · **Sér** série · **Équ** équipement · **Inf** infrastructure ·
**Ins** institution · **Ser** service · **Com** compétence et politique publique · **Per** personne et mandat ·
**Fin** financement ou projet · **Évé** événement · **Zon** zonage ou dispositif.

| Question | Ter | Val | Sér | Équ | Inf | Ins | Ser | Com | Per | Fin | Évé | Zon |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `cohesion/revenus` | ● | ● | ● |  |  |  | ● | ● |  |  |  |  |
| `cohesion/formation` | ● | ● |  | ● |  | ● | ● | ● |  |  |  |  |
| `cohesion/droit` | ● | ● |  |  |  | ● | ● |  |  |  |  |  |
| `economie/emploi` | ● | ● | ● | ● |  | ● | ● | ● |  |  |  |  |
| `economie/navettes` | ● | ● | ● |  | ● | ● |  | ● |  |  |  |  |
| `economie/entreprises` | ● | ● | ● |  |  | ● | ● | ● |  |  |  |  |
| `economie/agriculture` | ● | ● |  | ● |  | ● |  | ● |  |  |  |  |
| `environnement/foncier` | ● | ● | ● | ● |  | ● |  | ● |  |  |  | ● |
| `environnement/risques` | ● | ● |  | ● |  | ● |  | ● |  |  | ● |  |
| `environnement/eau` | ● | ● |  | ● |  | ● |  | ● |  |  |  |  |
| `environnement/energie` | ● | ● | ● | ● |  | ● | ● | ● |  |  |  |  |
| `environnement/patrimoine` | ● | ● |  | ● |  | ● |  |  |  |  |  |  |
| `institutions/finances` | ● | ● | ● |  |  | ● |  |  |  | ● |  |  |
| `institutions/fiscalite` | ● | ● |  |  |  | ● | ● |  |  | ● |  |  |
| `institutions/democratie` | ● | ● |  |  |  | ● |  |  | ● |  |  |  |
| `institutions/etat` | ● | ● |  |  |  | ● |  |  |  | ● |  |  |
| `logement/parc` | ● | ● | ● |  |  |  | ● | ● |  |  |  |  |
| `logement/acces` | ● | ● |  |  |  | ● | ● | ● |  |  |  | ● |
| `logement/energie` | ● | ● |  |  |  | ● | ● | ● |  |  |  |  |
| `logement/construction` | ● | ● | ● |  |  | ● |  | ● |  |  |  |  |
| `population/evolution` | ● | ● | ● |  |  | ● |  | ● |  |  |  |  |
| `population/arrivees` | ● | ● |  |  |  | ● | ● | ● |  |  |  |  |
| `population/ages` | ● | ● | ● | ● |  | ● | ● | ● |  |  |  |  |
| `population/menages` | ● | ● |  |  |  |  | ● | ● |  |  |  |  |
| `services/soins` | ● | ● | ● | ● |  | ● | ● | ● |  |  |  |  |
| `services/deplacements` | ● | ● |  |  | ● | ● |  | ● |  |  |  |  |
| `services/proximite` | ● | ● |  | ● |  |  | ● | ● |  |  |  |  |
| **Questions** | **27** | **27** | **12** | **11** | **2** | **23** | **15** | **21** | **1** | **3** | **1** | **2** |

### 2.3 Ce que dit la matrice

- **Deux objets portent tout** : le territoire et la valeur (27 questions sur 27). La table territoriale est le
  contrat central.
- **Les institutions viennent tout de suite après** (23 questions), puis les compétences (21). C'est la valeur
  propre d'Atlas : « qui peut agir ici » est présent presque partout.
- **Six questions n'ont aucune politique** : `cohesion/droit`, `environnement/patrimoine`, `institutions/finances`,
  `institutions/fiscalite`, `institutions/democratie`, `institutions/etat`. Le panneau y écrit « Cette question ne
  renvoie pas encore à une compétence du registre » (`salle.js`, ligne 413). Pour `institutions/fiscalite`, le rôle
  « Votent les taux » (mairie, intercommunalité) existe pourtant parmi les lieux : la compétence fiscale n'a pas de
  politique dans `competences.json`. À trancher par T.
- **Six objets du modèle ne sont mobilisés par aucune question** : réglementation (seulement en fondement, champ
  `fondements` de `competences.json`), document stratégique, décision, scénario, dossier, géographie à façon. Le
  dispositif ne l'est que par S075 (inventaire SRU, `logement/acces`). Ils attendent les cycles 2 à 4 (section 3).
- **Projet, événement, zonage n'entrent que par une couche agrégée** : `subventions-d-investissement-de-l-etat-recues-par-habitant`
  (S209), `arretes-de-catastrophe-naturelle` (S116), `friches-recensees` (S079). Aucun n'est un lieu posé sur la
  carte : le contrat « collection d'objets localisés » n'est pas encore servi pour eux.
- **Les établissements SIRENE ont deux places possibles** dans le modèle : « Institution » (personne morale,
  identifiant SIREN) et « Équipement » (identifiant SIRET possible). L'inventaire les range en « Institution, lieu »
  (S347). Les EHPAD (NAF 87.10, 87.30) et les crèches (88.91) de `population/ages` sont pourtant des équipements au
  sens de 02 (« lieu physique qui rend un service »). Le contrat commun doit trancher : un établissement est-il un
  objet, ou un rôle d'une institution ? À trancher par T.
- **12 couches sur 70 ont une lecture** (modèle de phrase dans `questions.json`, clé `lectures`). Les 58 autres
  n'ont que la phrase générique « Classe … sur 5 » (`salle.js`, lignes 96 à 106). C'est un manque de contenu
  (inventaire EA15), pas de code.
- **6 séries publiées sur 24 ne servent aucune question** : `deces`, `etablissements-fermes`,
  `etablissements-ouverts`, `solde-naturel`, `taux-foncier-bati-commune`, `taux-foncier-bati-intercommunalite`.
  Elles servent les vues de thème (`vues` de 8 questions) ; elles n'ont pas d'entrée dans la frise de la salle.
- **88 couches publiées sur 158 ne sont rattachées à aucune question.** Elles servent aujourd'hui « Lire le
  territoire » et l'explorateur de cartes (inventaire TR41, TR42). Avec « un seul composant de carte » (critère du
  cycle 0 bis), il leur faut une entrée : une question, ou le gestionnaire de couches (07, 7.5). À décider.

### 2.4 Le détail, question par question

| Question | Nom | Couches → Valeur (indicateur, source) | Séries | Lieux par rôle → objets | Politiques → compétence (pivot) |
|---|---|---|---|---|---|
| `cohesion/revenus` | Où sont les revenus modestes ? | `taux-de-pauvrete` (R02, S033) ; `niveau-de-vie-median` (R01, S033) ; `foyers-allocataires-du-rsa-pour-100-menages` (R05, S034) ; `part-des-foyers-fiscaux-imposes` (R03I, S210) | demandeurs-emploi | Versent les aides et accompagnent : Ser caf, ccas, mds, cpam, msa · Conseillent les ménages en difficulté : Ser bdf, pcb, france_services | social (action sociale intercommunale) |
| `cohesion/formation` | Les habitants sont-ils formés ? | `part-des-personnes-sans-diplome` (ED2, S111) ; `diplome-le-plus-eleve-des-15-ans-ou-plus-bac-5-ou-plus` (sans fiche, S111) ; `eleves-des-ecoles-pour-1-000-habitants` (ED1, S106) | — | Établissements d'enseignement : Équ (BD TOPO : Collège, Lycée, Université, Enseignement supérieur) · Orientent et forment : Ins inspection_academique, greta, afpa ; Ser cio, cij, mission_locale | education (écoles maternelles et élémentaires) |
| `cohesion/droit` | Où trouver de l'aide, où s'engager ? | `associations-actives-pour-1-000-habitants` (sans fiche, S348) | — | Accès au droit et aide aux victimes : Ser mjd, point_justice, bav | aucune |
| `economie/emploi` | Qui fait l'emploi ? | `premier-grand-secteur-employeur` (sans fiche, S042) ; `indicateur-de-concentration-d-emploi` (E03, S027) ; `etablissements-employeurs-pour-1-000-habitants` (E04, S042) ; `salaries-selon-la-sphere-de-l-economie-sphere-presentielle` (sans fiche, S371) | salaries-prives, emplois, demandeurs-emploi | Grands établissements (250 salariés et plus) : Ins (SIRENE : tranches 32) · Établissements de 50 à 249 salariés : Ins (SIRENE : tranches 21 à 31) · Établissements de 10 à 49 salariés : Ins (SIRENE : tranches 11 à 12) · Zones d'activité : Équ (BD TOPO : Zone industrielle, Usine, Divers industriel, Divers commercial, Marché, Parc des expositions) · Accompagnent l'emploi : Ins ddets ; Ser france_travail, maison_emploi, agefiph | economie (développement économique) |
| `economie/navettes` | Qui vient y travailler ? | `part-des-actifs-travaillant-hors-de-leur-commune-de-residence` (E06, S026) ; `indicateur-de-concentration-d-emploi` (E03, S027) ; `ou-travaillent-les-actifs-qui-habitent-ici-dans-la-commune` (sans fiche, S026) ; `comment-ils-vont-travailler-transports-en-commun` (sans fiche, S026) | actifs, emplois | Gares : Inf (gares) · Grands établissements, où vont les actifs : Ins (SIRENE : tranches 32) | mobilite (autorité organisatrice de la mobilité) |
| `economie/entreprises` | Les entreprises se renouvellent-elles ? | `creations-d-entreprises-pour-1-000-habitants` (E05, S049) ; `etablissements-inscrits-au-repertoire-sirene-pour-1-000-habitants` (sans fiche, S347) ; `etablissements-selon-leur-nombre-de-salaries-0-salarie` (sans fiche, S042) | creations, etablissements-employeurs, procedures-collectives | Chambres consulaires : Ins cci, chambre_metier_reg, artisanat_reg · Développement économique : Ins epci, cr · Services de l'État pour les entreprises : Ins sie, bureau_de_douane, drddi ; Ser bdf | economie (développement économique) |
| `economie/agriculture` | Que produit la terre ? | `part-des-terres-agricoles` (sans fiche, S340) ; `orientation-agricole-dominante` (sans fiche, S317) ; `population-de-15-ans-ou-plus-par-categorie-socioprofessionnelle-agriculteurs-exploitants` (sans fiche, S313) | — | Exploitations et industries agroalimentaires employeuses : Ins (SIRENE : NAF 01, 02, 10, 11 ; tranches 11) · Accompagnent l'agriculture et le foncier agricole : Ins chambre_agriculture, safer, draf · Élevages et sites agricoles : Équ (BD TOPO : Elevage, Divers agricole, Haras) | economie (développement économique) |
| `environnement/foncier` | Combien d'espace consomme-t-on ? | `espaces-naturels-agricoles-et-forestiers-consommes-en-part-de-la-surface` (F01, S077) ; `part-des-territoires-artificialises` (sans fiche, S340) ; `friches-recensees` (F04, S079) ; `occupation-du-sol-dominante` (sans fiche, S340) | espaces-consommes | Planifient et veillent sur le foncier : Ins epci, safer, dreal_ut · Carrières : Équ (BD TOPO : Carrière) | urbanisme (plan local d'urbanisme) |
| `environnement/risques` | À quels risques est-on exposé ? | `arretes-de-catastrophe-naturelle` (EN1, S116) | — | Secours : Équ (BD TOPO : Caserne de pompiers) · Gèrent les rivières et les risques : Ins service_navigation, dreal_ut, asn | rivieres (gestion des milieux aquatiques) |
| `environnement/eau` | D'où vient l'eau, où vont les déchets ? | `occupation-du-sol-dominante` (sans fiche, S340) | — | Eau potable et assainissement : Équ (BD TOPO : Station de pompage, Usine de production d'eau potable, Station d'épuration) · Déchets : Ins (SIRENE : NAF 38) ; Équ (BD TOPO : Déchèterie) | eau (service public de l'eau potable), dechets (collecte des déchets ménagers) |
| `environnement/energie` | Où en est la transition énergétique ? | `puissance-d-electricite-renouvelable-installee-par-habitant` (NR2, S135) ; `consommation-residentielle-d-electricite-et-de-gaz-par-habitant` (NR1, S133) | consommation-logements | Production d'énergie : Ins (SIRENE : NAF 35) ; Équ (BD TOPO : Centrale électrique) · Accompagnent la transition : Ins ademe ; Ser fr_renov | energie (plan climat-air-énergie) |
| `environnement/patrimoine` | Quel patrimoine protéger ? | `immeubles-proteges-au-titre-des-monuments-historiques` (sans fiche, S331) ; `part-des-forets-et-milieux-semi-naturels` (sans fiche, S340) | — | Monuments protégés et musées de France : Équ (monuments, musées) · Veillent sur le patrimoine et les paysages : Ins sdac, caue | aucune |
| `institutions/finances` | Quelles marges financières ? | `taux-d-epargne-brute` (FI2, S151) ; `capacite-de-desendettement` (FI3, S151) ; `depenses-de-fonctionnement-par-habitant` (FI1, S151) | epargne-brute, encours-dette, depenses-fonctionnement | Comptables publics : Ins tresorerie, paierie_departementale, dr_fip | aucune |
| `institutions/fiscalite` | Quels impôts locaux ? | `taux-communal-de-taxe-fonciere-sur-le-bati` (sans fiche, S363) ; `evolution-du-taux-communal-de-taxe-fonciere-sur-le-bati` (sans fiche, S363) ; `taux-intercommunal-de-taxe-fonciere-sur-le-bati` (sans fiche, S363) | — | Votent les taux : Ins mairie, epci · Calculent et recouvrent l'impôt : Ins dr_fip ; Ser sip | aucune |
| `institutions/democratie` | Qui gouverne ? | `participation-au-premier-tour-des-elections-municipales` (A01, S308) ; `nuance-du-conseil-municipal` (sans fiche, S333) | — | Collectivités : Ins mairie, epci, cg, cr | aucune |
| `institutions/etat` | Que fait l'État ici ? | `subventions-d-investissement-de-l-etat-recues-par-habitant` (FI5, S209) | — | Représentent l'État : Ins prefecture, prefecture_region, sous_pref · Juridictions : Ins ta, ti | aucune |
| `logement/parc` | Le parc est-il occupé ? | `vacance-de-plus-de-deux-ans-dans-le-parc-prive` (L02, S066) ; `part-des-logements-vacants-recensement` (L01V, S065) ; `part-des-residences-secondaires` (L01S, S065) | vacants-prives, logements | Aident à remettre des logements sur le marché : Ser anah, fr_renov | habitat (programme local de l'habitat) |
| `logement/acces` | Se loger selon ses moyens ? | `taux-de-logements-sociaux-au-sens-de-la-loi-sru` (L04, S075) ; `prix-median-au-m2-des-maisons` (L05, S069) ; `statut-d-occupation-locataire-du-parc-social-vide` (sans fiche, S065) | — | Bailleurs sociaux : Ins (SIRENE) · Aident à se loger : Ins dreal_ut ; Ser caf, crous | habitat (programme local de l'habitat) |
| `logement/energie` | Les logements sont-ils économes ? | `part-des-etiquettes-f-et-g-parmi-les-dpe-de-logements` (L06, S071) ; `energie-de-chauffage-fioul` (sans fiche, S065) ; `epoque-de-construction-avant-1919` (sans fiche, S065) | — | Aident à rénover : Ins ademe, caue ; Ser fr_renov, anah | habitat (programme local de l'habitat), energie (plan climat-air-énergie) |
| `logement/construction` | Construit-on ? | `logements-commences-pour-1-000-habitants` (L03, S068) ; `espaces-naturels-agricoles-et-forestiers-consommes-en-part-de-la-surface` (F01, S077) ; `epoque-de-construction-depuis-2006` (sans fiche, S065) | logements-commences | Planifient et conseillent : Ins epci, caue, dreal_ut | urbanisme (plan local d'urbanisme), habitat (programme local de l'habitat) |
| `population/evolution` | La population évolue-t-elle ? | `evolution-annuelle-moyenne-de-la-population` (D02, S024) ; `variation-annuelle-de-la-population-due-au-solde-naturel` (D03N, S025) ; `variation-annuelle-de-la-population-due-au-solde-migratoire-apparent` (D03M, S025) ; `densite-de-population` (sans fiche, S001, S077) | population | Décident de l'urbanisme et de l'habitat : Ins epci, mairie | urbanisme (plan local d'urbanisme), habitat (programme local de l'habitat) |
| `population/arrivees` | Qui arrive, et d'où ? | `variation-annuelle-de-la-population-due-au-solde-migratoire-apparent` (D03M, S025) ; `anciennete-d-emmenagement-moins-de-2-ans` (sans fiche, S065) | — | Décident de l'urbanisme et de l'habitat : Ins epci, mairie · Aident ceux qui s'installent : Ser caf, crous, france_services | habitat (programme local de l'habitat), urbanisme (plan local d'urbanisme) |
| `population/ages` | Quels âges, quels besoins ? | `part-des-75-ans-ou-plus` (D04, S023) ; `indice-de-vieillissement` (D05, S023) ; `naissances-pour-1-000-habitants` (D06, S028) ; `structure-par-age-moins-de-15-ans` (sans fiche, S023) | naissances | Accueil des jeunes enfants : Ins (SIRENE : NAF 88.91) · Hébergement des personnes âgées : Ins (SIRENE : NAF 87.10, 87.30) ; Équ (BD TOPO : Maison de retraite) · Accompagnent les familles et l'autonomie : Ser pmi, mda | social (action sociale intercommunale) |
| `population/menages` | Comment vivent les ménages ? | `part-des-menages-d-une-personne` (D07, S030) ; `part-des-familles-monoparentales` (D08, S032) ; `types-de-familles-couple-avec-enfant` (sans fiche, S032) ; `personnes-vivant-seules-par-age-80-ans-ou-plus` (sans fiche, S030) | — | Soutiennent les familles et les personnes seules : Ser caf, ccas, mds, pif | social (action sociale intercommunale), habitat (programme local de l'habitat) |
| `services/soins` | Se soigner près de chez soi ? | `accessibilite-aux-medecins-generalistes` (S01, S096) ; `equipements-par-domaine-sante-et-action-sociale` (sans fiche, S085) ; `part-des-75-ans-ou-plus` (D04, S023) | apl-medecins | Hôpitaux et établissements de soins : Ins (SIRENE : NAF 86.10) ; Équ (BD TOPO : Hôpital, Etablissement hospitalier) · Organisent et remboursent les soins : Ins ars, ars_antenne ; Ser cpam | social (action sociale intercommunale) |
| `services/deplacements` | Se déplacer sans voiture ? | `part-des-menages-sans-voiture` (M02, S065) ; `part-des-actifs-allant-travailler-en-voiture` (M01, S026) ; `comment-ils-vont-travailler-transports-en-commun` (sans fiche, S026) | — | Gares : Inf (gares) · Transporteurs de voyageurs : Ins (SIRENE : NAF 49.1, 49.3) | mobilite (autorité organisatrice de la mobilité) |
| `services/proximite` | Les services du quotidien sont-ils proches ? | `equipements-pour-1-000-habitants` (Q01, S085) ; `part-des-locaux-raccordables-a-la-fibre` (N01, S148) ; `equipements-par-domaine-commerces` (sans fiche, S085) | — | Guichets publics : Ser france_services, point_accueil_numerique, sip · Bureaux de poste : Équ (BD TOPO : Poste) | numerique (réseau d'initiative publique) |


## 3. Matrice objets × capacités × espaces × cycles

Une ligne par objet du référentiel. « Contrat » : celui des trois contrats de données de 05 (5.1) qui le porte :
**table** (table territoriale), **objets** (collection d'objets localisés), **graphe** (table des relations).
Le cycle est celui où l'objet **apparaît dans l'interface** (convention de l'inventaire, section 0).

| Objet | Contrat | Capacités et lentilles qui le servent | Espace, dispositions | Cycle | État aujourd'hui (source, fichier publié) | Modules |
|---|---|---|---|---|---|---|
| **Territoire** | objets (contour) ; clé de la table | CA-CTX (lieu, sélection), CA-RECH, CA-CMP (semblables, voisines), CA-TAB, CA-EXPO, CA-SPAT ; toutes les lentilles | ES-SALLE, toutes ; ES-SM (référentiel) | C0b (référentiel, tuiles à parité) ; IRIS et carreaux au C1 (07, 7.8) | existe : S001 (34 969 communes, 1 255 groupements, une table de passage de 36 961 codes, dont 1 992 anciens codes) ; contours de la Côte-d'Or seulement (S002, S330, S351) ; `communes/` (698), `intercommunalites/` (19), `departements/` (1) | CH-REF, CH-PUB, PU-CARTE, PU-CTX |
| **Équipement** | objets | CA-RECH (« plus tard », référentiel), CA-SPAT (distance, isochrone), CA-TAB, CA-EXPO | ES-SALLE : DI-EXP (lieux de la question), DI-DIAG | C0b (lieux posés, parité) ; BPE géolocalisée et FINESS au C2 (07, 7.8) | partiel : monuments S331, musées S332, écoles S105 ; BPE en nombres par commune (S085) ; natures BD TOPO (S356, `cartes/plan.json`) ; BPE géolocalisée (HC25), FINESS (HC24) évoquées seulement | CH-PUB, PU-CARTE ; **aucun module** pour le contrat « objets » |
| **Infrastructure** | objets | CA-SPAT (réseau des isochrones), CA-TAB | ES-SALLE : DI-EXP | C0b (plan, gares, à parité) ; isochrones au C2 | existe : gares, arrêts et lignes (S355), routes et voies (S356), `cartes/plan/` | CH-PUB, PU-CARTE |
| **Service** | objets | CA-RECH, CA-SPAT (parcours P2) | ES-SALLE : DI-EXP, DI-ACT (rangée « services ») | C0b (parité) ; distances au C2 | existe : 25 types « guichet » de l'annuaire (S344, 1 033 organismes posés) ; France services (S311) ; `cartes/acteurs.json` | CH-PUB, PU-CARTE, PU-COMP |
| **Zonage** | objets | LE-RISQ, CA-SPAT (intersections, P7) | ES-SALLE : DI-PREP (contraintes) | zonages au C2 (proposé, inventaire EA12) ; LE-RISQ au C3 | partiel : risques à la commune (S117), friches comptées (S079) ; zonages eux-mêmes à charger (HC13, HC14, HC15) | **aucun module** (LE-RISQ n'en a pas) |
| **Indicateur** | table (définition) | CA-PROV (« ? »), CA-RECH (61 indicateurs dans `recherche.json`) | ES-SM ; ES-SALLE (exploration) | C0b : règles d'agrégation et de comparabilité à ajouter (05, 5.2) | existe : `registres/indicateurs_prototype.yaml`, `indicateurs/*.json` (61) ; manquent l'agrégation, la normalisation, les représentations compatibles, la nature (05, 5.2) | CH-CALC, PU-SM |
| **Valeur** (la population en est une) | table | CA-CMP, CA-TEMPS, CA-PROV, CA-TAB, CA-EXPO, CA-GARD (avec la version) | ES-SALLE, toutes ; ES-DOSS | C0b (parité) ; IRIS au C1 | existe : table `valeurs` (1,56 million de lignes), 158 couches, 24 séries ; sept états (RG17) | CH-CALC, CH-PUB, PU-CARTE, PU-PANNEAU, PU-DIAG, PU-TEMPS |
| **Institution** | graphe et objets | LE-COMP, CA-RECH (aujourd'hui les seules intercommunalités et le département), CA-SIGN (déclarer) | ES-SALLE : DI-ACT ; fiche d'institution | C0b (fenêtre Acteurs à parité) ; fiche d'objet unique au C1 (07, 7.8) | partiel : S342, S344, S347, S348 ; `acteurs/` (719 fichiers) | CH-GRAPHE, PU-COMP |
| **Personne** (rôle public) | objets | DI-ACT ; CA-RECH « plus tard » (élus) | ES-SALLE : DI-ACT | C1 (fiche d'objet, inventaire S301) | existe : S301 à S305, S343, S333 à S338 ; minimisation (02, 2.6) | CH-GRAPHE, PU-COMP |
| **Mandat** | graphe | CA-TEMPS (chronologie), DI-ACT | ES-SALLE : DI-ACT | C1 ; dates de validité à ajouter avant (bitemporel, `manque` de CH-GRAPHE) | partiel : début de mandat publié ; les relations publiées n'ont ni début ni fin (section 4.5) | CH-GRAPHE, PU-COMP |
| **Compétence** | graphe (relation « responsabilité ») | LE-COMP ; « Quelles décisions ? » (zone `decisions`) | ES-SALLE : DI-EXP (panneau), DI-ACT | C1 (LE-COMP maquettée) | partiel : `cartes/competences.json` (11 politiques, 146 porteurs) ; circuits à relire par un juriste | CH-GRAPHE, PU-COMP |
| **Réglementation** | graphe (preuve d'une relation) | LE-COMP (fondement), CA-PROV | ES-SALLE : DI-ACT ; ES-SM | C3 (Légifrance, 07, 7.8) | articles saisis à la main (`fondements`) ; Légifrance bloquée, accès (HC96) | CH-GRAPHE |
| **Dispositif** | graphe (condition) | simulation de seuils ; DI-PREP | ES-SALLE : DI-PREP | C3 (registre des obligations, 07, 7.8) | brouillon : `propositions/obligations.yaml`, `proto/obligations.py` (« non publié ») ; S075, S309, S310 chargées | **aucun module** |
| **Document stratégique** | objets | LE-RISQ, DI-PREP | ES-SALLE : DI-PREP | C2 (HC13, proposé) | à charger (HC13, HC91) | **aucun module** |
| **Politique publique** | graphe (catalogue) | LE-COMP ; les questions (21 sur 27) | ES-SALLE : DI-EXP, DI-ACT | C0b (parité) | existe : `contenus/politiques.yaml`, 11 politiques publiées ; à valider par T | CH-GRAPHE, CH-QUEST |
| **Projet** | objets et graphe (« argent », « contrat ») | LE-FIN (projets financés), DI-ACT | ES-SALLE : DI-ACT ; plus tard la lentille | relations au C1 (proposé, inventaire S209 et S352) ; LE-FIN au C3 | chargé : S209, S352 ; Fonds vert, fonds européens, BOAMP évoqués (HC102 à HC104) | CH-GRAPHE, CH-CALC |
| **Financement** | table et graphe (flux) | LE-FIN, CA-CMP (P6), CA-TEMPS | ES-SALLE : DI-DIAG ; plus tard la lentille | couches au C0b (parité) ; LE-FIN au C3 | chargé : S151, S369, S370, S353, S354, S363 ; dotations bloquées (S364) | CH-CALC ; **aucun module** pour LE-FIN |
| **Décision** | objets | DI-PREP | ES-DOSS | C4 (pièces locales, 07, 7.8) | absente : SCDL (HC97), pièces locales (HC123, aucune versée) | AT-INTERNE, AT-DOSS |
| **Événement** | objets (datés) | CA-TEMPS (« ce qui a changé ») | ES-SALLE (bandeau « nouveau millésime », 04, 4.8) | C3 (journal d'événements, 07, 7.8) | partiel : arrêtés (S116), procédures collectives comptées (S372), dates SIRENE | **aucun module** pour le journal |
| **Scénario** | table (hypothèses) | DI-PREP | ES-DOSS | C4 | proposé | AT-DOSS, AT-API |
| **Dossier** | — (conteneur) | CA-GARD, CA-EXPO | ES-DOSS ; DI-PREP | C2 (compte) | proposé ; les kits « Produire » existent sans compte (inventaire TR47) | AT-DOSS, AT-BASE |
| **Géographie à façon** | objets (territoire `atlas:`) | CA-CMP (choix libre), CA-SPAT | ES-SALLE ; ES-DOSS (gardée) | C2 : l'agrégation vers une géographie à façon est un calcul de service (05, 5.1, « Où calculer ») | proposé ; la maquette n'a qu'une liste de comparaison (`cmp`, Maj + clic), pas un territoire nommé | AT-API ; **aucun module** pour le moteur |

### Ce que dit ce tableau

- **Le contrat « collection d'objets localisés » n'a aucun module.** Les lieux sont publiés par cinq fichiers de la
  chaîne (`carte_acteurs.py`, `patrimoine.py`, `plan.py`, `transports.py`, `entreprises.py`), qu'aucun module
  d'`architecture.js` ne cite. Aucun schéma commun n'est nommé. C'est la position 3 du principe ; elle n'est pas
  construite.
- **Six fonctions sans module touchent dix objets** : contrat des objets, moteur analytique (CA-SPAT), LE-FIN,
  LE-RISQ, registre des obligations, journal d'événements.
- **La disposition DI-PREP sert six objets, tous de l'atelier ou à charger** (zonage, dispositif, document
  stratégique, décision, scénario, dossier). Avant le cycle 2, elle n'affiche qu'un panneau de permission
  (`salle.js`, `panneauPreparer`) : c'est cohérent avec la frontière du compte.


## 4. Fonction par fonction

Le référentiel ne relie pas les codes CA-*, LE-* et DI-* aux modules ; `architecture.js` ne cite aucun de ces codes.
La correspondance ci-dessous rapproche le rôle écrit dans `architecture.js` de la définition du référentiel. Elle est
**à valider par T**.

### 4.1 Les capacités transversales

| Code | Module | Données (fichier publié, source) | Dépend de | Nourrit | Si elle manque | Cycle, état |
|---|---|---|---|---|---|---|
| CA-CTX | PU-CTX | Adresse de la page. Site actuel : `m` et `q` (`SalleDesCartes.svelte`, lignes 796 à 849). Maquette : `d`, `t`, `q`, `c`, `s`, `l`, `pol`, `cmp` (`salle.js`, lignes 44 à 59) | PU-HOTE (déclaré) ; intentions de toutes les vues | PU-CARTE, PU-PANNEAU, PU-TEMPS, PU-DIAG, PU-COMP, PU-RECH, AT-DOSS (déclarés) ; PU-EXPORT (lien de la vue) **à ajouter** | Plus de lien partageable ; chaque vue garde son état : c'est le défaut de la navigation par fonctions (04, 4.1) | C0b ; partiel |
| CA-RECH | PU-RECH | `recherche.json` : 808 entrées (698 communes, 61 indicateurs, 19 intercommunalités, 16 thèmes, 13 anciennes communes, 1 département) ; adresses BAN (HC01) au C1 | CH-PUB (index) ; CH-REF (anciens codes) ; CH-QUEST pour les questions **à ajouter** | PU-CTX (intention « lieu ») | On n'entre plus que par la carte et le fil d'Ariane ; P7 (adresse) impossible | C1 ; partiel. **Ni questions ni institutions** (hors groupements) dans l'index publié ; la maquette indexe elle-même les 27 questions (zone `recherche`) |
| CA-CMP | PU-DIAG (aucun module propre) | `communes/*.json` (`semblables`, `voisines`, `groupe`), `groupes/*.json` (20), couches (valeurs des 698 communes) | CH-CALC (`comparaison.py`, groupes de 30, H4) ; CH-REF (voisinages) ; PU-CTX | PU-DIAG (tableau), PU-PANNEAU (écarts aux semblables, clé `enjeux`), PU-EXPORT | Plus de « situer sans classer » ; P3, P6, P10 (06, 6.11) | C1 ; partiel. Le choix « semblables, voisines, intercommunalité » (`etat.compare`) n'est pas écrit dans l'adresse de la maquette |
| CA-TEMPS | PU-TEMPS | `series/*.json` (24) ; champ `periode` de chaque couche | CH-CALC (séries), CH-REF (géographie du millésime, H3), PU-CTX | PU-DIAG (déclaré) ; PU-PANNEAU (zone `serie`) et PU-CARTE (millésime) par PU-CTX **à ajouter** | Ni frise, ni « ce qui a changé » (C3) ; P3, P6, P10 | C1 (référentiel) ; partiel. La période (`etat.an`) n'est pas dans l'adresse de la maquette |
| CA-PROV | PU-SM, et `site/src/lib/provenance.js` (inventaire TR06), non cité par `architecture.js` | `sources/*.json` (104), `catalogue.json`, `glossaire.json`, `controles.json` ; champs `methode`, `source`, `periode` des couches et des indicateurs | CH-ACQ (contrat, licence, date d'acquisition), CH-CALC (`methode.py`), CH-CTRL ; **aucun lien déclaré** | PU-PANNEAU (zone `exploration`), PU-EXPORT (preuve), PU-COMP (source et certitude de chaque relation) ; **aucun lien déclaré** | Un chiffre sans sa preuve ; l'export perd ce qui le distingue (05, 5.5, « fiche de preuve ») | C0b ; existe |
| CA-EXPO | PU-EXPORT ; `docx.js`, `FicheA4`, kits « Produire » | Vue courante. Maquette : PNG (titre, unité, période, classes, « Source : <producteur> ») ; CSV (code, commune, valeur, état, unité, période, source) ; lien (`salle.js`, lignes 588 à 606) | PU-PANNEAU, PU-DIAG (déclarés) ; PU-CARTE (PNG), PU-CTX (lien), PU-SM (preuve) **à ajouter** | aucun déclaré ; AT-DOSS au C2 (un export gardé) **à vérifier** | P1, P2 et P6 n'aboutissent plus (critère du C2, 07, 7.8) | C1 (PNG, CSV, lien), C1 fin (Word), C2 (diaporama) ; partiel. L'export ne joint ni le calcul ni la version des données, et donne le producteur au lieu de l'identifiant de source |
| CA-TAB | **aucun module** ; bouton « Voir la carte en tableau » (`salle.html`, ligne 84), sans zone `data-zone` | Les mêmes couches | PU-CARTE, PU-CTX | CA-EXPO (CSV) | La carte WebGL n'a plus d'équivalent accessible (RGAA, 04, 4.10 ; 07, 7.3) | C0b ; les composants `Tableau` et `Grille` existent (inventaire TR39) |
| CA-SPAT | **aucun module** : le module `analyses` de 07 (7.2) n'est pas dans `architecture.js` | Carreaux (S351), BPE géolocalisée (HC25), FINESS (HC24), Géoplateforme (HC02, quotas à vérifier), BD TOPO (S356) | AT-API et AT-TACHES (« analyses à la demande lourdes ») ; contrat « objets » ; CH-REF | PU-CARTE (couche), PU-DIAG (tableau), PU-PANNEAU (phrase), PU-EXPORT, AT-DOSS (« la même spécification nourrit », 05, 5.1) | P1, P2, P7, P8 (06, 6.11) | C2 ; proposé |
| CA-GARD | AT-DOSS | Contexte (PU-CTX) et version des données | AT-ID, AT-API, AT-BASE ; PU-CTX ; version des données (`manque` de CH-PUB) | ES-DOSS, DI-PREP | 8 parcours sur 10 (06, 6.11) | C2 ; proposé |
| CA-SIGN | AT-CONTRIB | Déclarations des collectivités, signalements | AT-ID (compte pour déclarer), AT-API | CH-GRAPHE (certitude « déclaré dans l'atelier », distincte du « déclaré » du registre : V2-31) | Les relations absentes de BANATIC restent absentes (02, 2.6) | C2 ; proposé |

### 4.2 Les lentilles

| Code | Module | Données (fichier publié, source) | Dépend de | Nourrit | Si elle manque | Cycle, état |
|---|---|---|---|---|---|---|
| LE-COMP | PU-COMP, sur CH-GRAPHE | `cartes/competences.json` (S342 ; 11 politiques ; 146 porteurs ; `par_commune` pour 698 communes ; `fondements`) ; `acteurs/*/*.json` (relations avec source et certitude) | CH-GRAPHE, CH-REF, CH-QUEST (politiques de la question), PU-CTX | PU-PANNEAU (zone `decisions`, « Quelles décisions ? »), AT-DOSS (déclarés) ; PU-CARTE (aplats par porteur en disposition Acteurs, `salle.js`, ligne 193) **à ajouter** | « Qui peut agir ici » disparaît : 10 parcours sur 10 (06, 6.11) | C1 ; partiel (maquettée) |
| LE-FIN | **aucun module** | Couches `fi1` à `fi3`, `fi5` ; séries `epargne-brute`, `encours-dette`, `depenses-fonctionnement`, `taux-foncier-bati-*` ; sources S151, S369, S370, S353, S354, S363, S209 | CH-CALC (`finances.py`), CH-GRAPHE (relations « argent »), CA-CMP, CA-TEMPS | PU-PANNEAU, PU-DIAG, PU-EXPORT (annexe du ROB, P6) | P6 et P9 | C3 ; les données sont chargées, l'interface ne l'est pas |
| LE-RISQ | **aucun module** | Arrêtés (S116), risques à la commune (S117) ; zonages à charger (HC14, HC15, HC16) | contrat « objets » (zonages), CA-SPAT (intersections) | DI-PREP (contraintes, P7), PU-PANNEAU | P4 et P7 | C3 ; zonages au C2 (proposé) |

### 4.3 Les dispositions

| Code | Modules | Données | Dépend de | Nourrit | Cycle, état |
|---|---|---|---|---|---|
| DI-EXP | PU-CARTE, PU-PANNEAU (synthèse, explication, exploration, trois questions), CH-QUEST (rail) | `questions.json`, couches, `communes/*.json`, `lectures` | CA-CTX, CA-PROV, LE-COMP (zone `decisions`) | CA-EXPO | C0b (parité) ; partiel |
| DI-DIAG | PU-DIAG, PU-TEMPS | Classes et valeurs de la couche (698 communes) ; semblables, voisines, membres de l'intercommunalité (`salle.js`, `territoiresCompares`) | CA-CMP, CA-TEMPS ; PU-CARTE (cliquer une classe allume ses communes) | CA-EXPO (tableau sourcé), AT-DOSS | C1 ; partiel |
| DI-ACT | PU-COMP, CH-GRAPHE | `competences.json` ; réseau de la CC du Montbardois : 81 relations, dont 27 de S347, 25 de S342, 14 du droit, 7 de S344, 3 de S355, 2 de S209, 1 de S303, 1 de S343, 1 de S354 | LE-COMP (dans la maquette, activer la lentille fait passer en Acteurs : `salle.js`, ligne 653) | PU-PANNEAU ; CA-EXPO (matrice des responsabilités, à construire) | C1 ; partiel |
| DI-PREP | AT-DOSS, AT-ID | Options, critères, pièces (atelier) | CA-GARD ; AT-INTERNE (C4) ; LE-RISQ ; dispositifs (C3) | ES-DOSS (note de décision) | C2 pour garder ; C4 pour options et poids (07, 7.8) ; proposé |

LE-COMP et DI-ACT sont **la même chose dans la maquette** : la lentille ouvre la disposition. Le référentiel leur
donne deux codes, et la version 1 range les lentilles parmi les capacités « accessibles depuis n'importe quel
contexte » (04, 4.2). À trancher : une lentille qui colore la carte en Explorer, ou un raccourci vers Acteurs.


### 4.4 Les 25 modules

Tableau tiré d'`architecture.js` par script. « Nourri par » est l'inverse exact des `nourrit` déclarés ; « modules en
aval » compte tout ce qui dépend du module, de proche en proche (lui-même exclu).

| Module | État | Données (architecture.js) | Nourri par (calculé) | Nourrit (déclaré) | Zones | Modules en aval |
|---|---|---|---|---|---|---|
| CH-ACQ | existe | 104 sources sous contrat ; 15 Go de fichiers bruts ; 100 tables brut_* | **aucun** | CH-REF, CH-CALC, CH-GRAPHE | — | 14 |
| CH-REF | partiel | ref_communes (34 969), ref_epci (1 255), ref_passage (36 961 lignes, dont 1 992 anciens codes) ; contours : Côte-d'Or seulement (698 communes, IRIS) | CH-ACQ | CH-CALC, CH-PUB | — | 12 |
| CH-CALC | existe | Table valeurs : 1,56 million de lignes | CH-ACQ, CH-REF | CH-PUB | — | 11 |
| CH-GRAPHE | partiel | BANATIC (S342), répertoire des élus, SIRENE, annuaire de l'administration ; articles de loi | CH-ACQ, AT-CONTRIB | CH-PUB | — | 11 |
| CH-QUEST | existe | 7 thèmes, 27 questions, 70 couches | **aucun** | CH-PUB | questions | 11 |
| CH-PUB | partiel | donnees/sorties/site : 5 675 fichiers, 383 Mo, 158 couches | CH-REF, CH-CALC, CH-GRAPHE, CH-QUEST | PU-HOTE | — | 10 |
| CH-CTRL | existe | 516 tests ; manifeste H1 | **aucun** | **aucun** | — | 0 |
| PU-HOTE | proposé | Arbitrage D5 (hébergement, V2-11) : à instruire | CH-PUB | PU-CTX | — | 9 |
| PU-CTX | partiel | Adresse de la page ; aucun serveur | PU-HOTE, PU-RECH | PU-CARTE, PU-PANNEAU, PU-TEMPS, PU-DIAG, PU-COMP, PU-RECH, AT-DOSS | contexte, ariane, dispositions | 8 |
| PU-CARTE | proposé | cartes/couches/*.json (valeurs) ; tuiles des contours | PU-CTX | PU-PANNEAU, PU-DIAG | carte, legende, survol | 4 |
| PU-PANNEAU | partiel | communes/*.json, cartes/questions.json (lectures) | PU-CTX, PU-CARTE, PU-COMP | PU-EXPORT | synthese, explication, feuille | 1 |
| PU-RECH | partiel | recherche.json (index statique) ; adresses : BAN | PU-CTX | PU-CTX | recherche | 8 |
| PU-TEMPS | partiel | series/*.json (24 séries) | PU-CTX | PU-DIAG | serie, frise | 3 |
| PU-DIAG | partiel | couches, fiches, groupes/*.json | PU-CTX, PU-CARTE, PU-TEMPS | PU-EXPORT, AT-DOSS | repartition, tableau | 2 |
| PU-COMP | partiel | cartes/competences.json, acteurs/*/*.json | PU-CTX | PU-PANNEAU, AT-DOSS | lentilles, decisions, institution | 3 |
| PU-EXPORT | partiel | Ce que montre la vue, avec sa provenance | PU-PANNEAU, PU-DIAG | **aucun** | exporter | 0 |
| PU-SM | existe | sources/*.json, catalogue.json, glossaire.json | **aucun** | **aucun** | exploration | 0 |
| AT-ID | à vérifier | — | **aucun** | AT-API | — | 15 |
| AT-API | proposé | Lit les versions publiées ; écrit dans la base de l'atelier | AT-ID, AT-BASE | AT-DOSS, AT-CONTRIB, AT-TACHES | — | 14 |
| AT-BASE | proposé | Hébergement à qualifier (D5) | **aucun** | AT-API | — | 15 |
| AT-DOSS | proposé | Contexte (PU-CTX) + version des données | PU-CTX, PU-DIAG, PU-COMP, AT-API, AT-TACHES, AT-INTERNE | **aucun** | garder | 0 |
| AT-CONTRIB | proposé | — | AT-API | CH-GRAPHE | — | 12 |
| AT-TACHES | proposé | — | AT-API | AT-DOSS | — | 1 |
| AT-OBS | proposé | — | **aucun** | **aucun** | — | 0 |
| AT-INTERNE | proposé | Hébergement qualifié requis | **aucun** | AT-DOSS | — | 1 |

Ce qui casse si le module manque, et ce qui manque au module :

| Module | S'il manque | Liens et contenus manquants |
|---|---|---|
| CH-ACQ | Toute la chaîne (14 modules en aval) | CH-ACQ → CH-CTRL **à ajouter** (CH-CTRL vérifie les empreintes, H1). `proto/chargement.py` (entrepôt, vérification des contrats) n'est cité par aucun module |
| CH-REF | Calcul dans la géographie du millésime (H3), voisinages, tuiles | CH-REF → CH-GRAPHE **à ajouter** : `competences.publier` reçoit les territoires (`proto/publication.py`, ligne 117). `proto/cartographie.py` est cité par CH-REF **et** par CH-PUB : deux propriétaires, contre la règle « un module a un propriétaire » (07, 7.7) |
| CH-CALC | Toutes les valeurs, leurs états, les semblables, les points signalés | CH-CALC → CH-CTRL **à ajouter**. Non cités : `anticiper.py` (projections), `approfondissement.py` et `proto/vues/` (vues détaillées), `finances.py`, `etat_des_lieux.py`, `enjeux.py`, `anomalies.py`, `methode.py` |
| CH-GRAPHE | LE-COMP, DI-ACT, « Quelles décisions ? » | Non cités : `gouvernance.py`, `acteurs.py`, `nuances.py`, `marches.py`, `mobilite.py`, `entreprises.py`. Relations publiées sans territoire, début, fin, preuve, règle ni version (section 4.5) |
| CH-QUEST | Le rail des questions, les lieux du thème, les politiques de la question : DI-EXP perd son entrée | Déclaré sans entrée, mais `sous_themes.publier` lit les couches, les séries, `cartes/plan.json` et `cartes/employeurs/` déjà publiés (`proto/sous_themes.py`, lignes 59 à 63) : CH-PUB → CH-QUEST **à ajouter** (ordre d'exécution). Sa zone (`questions`) est une zone d'écran servie par un module de la chaîne : aucun module public ne porte le rail |
| CH-PUB | Tout l'étage public (10 modules en aval) | Version des données dans chaque fichier, PMTiles (déclarés). CH-PUB → AT-BASE (« un chargement versionné de la base de l'atelier », 02, 2.7) et CH-PUB → PU-SM **à ajouter**. `tactique.py` publie `tactique/` (718 fichiers) que plus aucun composant n'importe (inventaire, section 5, point 7) |
| CH-CTRL | H1 (reproductibilité) ; rien d'autre dans le graphe déclaré | **Isolé.** Entrées CH-ACQ, CH-CALC, CH-PUB et sortie vers PU-SM (`controles.json` est publié) **à ajouter**. `empreintes.py`, `relecture.py` non cités |
| PU-HOTE | Tout l'étage public (9 modules en aval) | État « proposé » alors que tout le public en dépend ; hébergement (D5 de `08`) « à instruire ». Il ne nourrit que PU-CTX : données et contexte passent par le même lien (section 5) |
| PU-CTX | Toutes les vues (8 modules en aval) | Intentions de PU-CARTE, PU-TEMPS, PU-DIAG, PU-COMP vers PU-CTX **à ajouter** (clic, brossage, catégorie, objet ouvert : 04, 4.7). PU-CTX → PU-EXPORT (lien de la vue) **à ajouter** |
| PU-CARTE | PU-PANNEAU, PU-DIAG, PU-EXPORT, AT-DOSS | PU-COMP → PU-CARTE (aplats des porteurs) et PU-CARTE → PU-EXPORT (PNG) **à ajouter**. Non cités : `plan.py`, `calques.py`, `raster.py` (fond et calques), `iso.js` (lieux en volume) |
| PU-PANNEAU | La réponse elle-même ; PU-EXPORT | PU-SM → PU-PANNEAU (zone `exploration`, dans le panneau) et PU-TEMPS → PU-PANNEAU (zone `serie`, dans l'explication) **à ajouter**. La zone `serie` lit toujours `series/population.json` ; `population/ages` nomme pourtant la série `naissances` |
| PU-RECH | L'entrée par le nom | Index publié sans questions ni institutions (section 4.1) : CH-QUEST → index **à ajouter** |
| PU-TEMPS | La frise, la série du diagnostic | Ne nourrit que PU-DIAG. La période doit passer par PU-CTX, puisque « toutes les vues compatibles suivent » (04, 4.7) |
| PU-DIAG | Répartition, tableau comparé, export du tableau | Intention PU-DIAG → PU-CTX (une classe cliquée filtre la carte) **à ajouter**. `PageComparaison` (inventaire TR44) n'est pas cité |
| PU-COMP | « Quelles décisions ? », DI-ACT | PU-COMP → PU-CARTE **à ajouter**. Aucune entrée de données propre : `competences.json` lui arrive par PU-HOTE puis PU-CTX |
| PU-EXPORT | P1, P2, P5, P6 | Entrées PU-CARTE, PU-CTX, PU-SM **à ajouter**. Preuve incomplète : ni calcul ni version (section 4.1) |
| PU-SM | CA-PROV : le « ? » derrière chaque chiffre | **Isolé.** Entrée CH-PUB (`sources/`, `catalogue.json`, `glossaire.json`, `controles.json`) et sorties PU-PANNEAU, PU-EXPORT, PU-COMP **à ajouter**. Non cités : `provenance.js`, `Provenance.svelte`, `BadgeFiabilite.svelte`, `Methode.svelte` |
| AT-ID | Tout l'atelier | Ses 15 modules en aval passent par AT-CONTRIB → CH-GRAPHE : la contribution enrichit le graphe, l'étage public n'en a pas besoin pour fonctionner. Chiffre trompeur. État « à vérifier » (D3 de `08`, les élus) ; ProConnect est une dépendance extérieure (H12) |
| AT-API | Dossiers, contributions, tâches | « Lit les versions publiées » : CH-PUB → AT-API **à ajouter**. Il exécute les « analyses à la demande lourdes », alors que le référentiel met « toute l'analyse à la demande » dans l'étage public (E-PUB) : la frontière est à trancher |
| AT-BASE | AT-API | Sans entrée : le chargement versionné par la chaîne (02, 2.7) **à ajouter** ; hébergement (D5 de `08`) |
| AT-DOSS | CA-GARD, ES-DOSS, DI-PREP : 8 parcours sur 10 | Puits de six flux. La « version des données » qu'il garde ne vient d'aucun module (CH-PUB ne l'écrit pas encore) |
| AT-CONTRIB | CA-SIGN | AT-CONTRIB → CH-GRAPHE suppose des relations datées (fin d'une relation, 02, 2.5) : le `manque` de CH-GRAPHE passe avant |
| AT-TACHES | Exports lourds, analyses au-delà de 2 s (07, 7.4) | AT-TACHES → PU-EXPORT (exports lourds) **à ajouter** |
| AT-OBS | Budgets de performance (07, 7.4), journal des accès (07, 7.6) | **Isolé.** Entrées PU-HOTE (mesures LCP, INP), AT-API, AT-INTERNE **à ajouter** |
| AT-INTERNE | P9 ; le cycle 4 | Sans entrée ; il nourrit AT-DOSS directement. Le cloisonnement par organisation (07, 7.6) demande AT-INTERNE → AT-API → AT-BASE. Le mécanisme de versement existe (`contenus/documents_locaux.yaml`, inventaire TR10) et n'est pas cité |

### 4.5 Cohérence des `nourrit` d'`architecture.js`

**Une seule boucle : PU-CTX → PU-RECH → PU-CTX.** Ce n'est pas une faute de conception : c'est la règle 2 du
contexte (la recherche émet une intention, le contexte la redistribue). Mais `nourrit` mêle deux flux :

- des **données** (CH-PUB → PU-HOTE, PU-DIAG → PU-EXPORT) ;
- des **intentions** (PU-RECH → PU-CTX).

La recherche est la seule vue dont l'intention est déclarée. Proposition : séparer `nourrit` (données) et un second
champ pour les intentions vers PU-CTX. Le nom du champ est à choisir par T ; je n'en invente pas.

**Sources et puits.**

| Constat | Modules | Normal ? |
|---|---|---|
| Sans entrée | CH-ACQ, AT-ID | Oui : sources ouvertes ; ProConnect |
| Sans entrée | CH-QUEST, CH-CTRL, PU-SM, AT-BASE, AT-OBS, AT-INTERNE | Non (section 4.4) |
| Sans sortie | PU-EXPORT, AT-DOSS | Oui : produits finaux |
| Sans sortie | CH-CTRL, PU-SM, AT-OBS | Non |
| Isolés (ni entrée ni sortie) | CH-CTRL, PU-SM, AT-OBS | Non : deux existent (CH-CTRL, PU-SM) |
| Non atteints depuis CH-ACQ | CH-QUEST, CH-CTRL, PU-SM, AT-ID, AT-API, AT-BASE, AT-CONTRIB, AT-TACHES, AT-OBS, AT-INTERNE | L'atelier ne reçoit rien de la chaîne dans le graphe déclaré, alors qu'AT-API « lit les versions publiées » |

**Le retour AT-CONTRIB → CH-GRAPHE** n'est pas une boucle (rien ne revient vers l'atelier), mais il remonte d'un
étage. Une déclaration doit entrer dans une **version publiée** suivante, jamais en direct dans l'étage public :
à écrire dans le module (à vérifier).

**Entre les documents et les fichiers publiés.**

| Écart | Où | Conséquence |
|---|---|---|
| Une relation publiée porte `certitude`, `de`, `politiques`, `source`, `texte`, `type`, `vers`. La table de 02 (2.4) demande aussi territoire, début, fin, preuve, règle, nature, version | `acteurs/intercommunalites/242101491-cc-du-montbardois.json` ; 02, 2.4 | Pas de « telle qu'elle était » ; AT-CONTRIB ne peut pas clore une relation. T0b-13 (`cycle-0-bis.md`) porte les douze champs de 02 (2.4), plus `vu_le` |
| 8 relations sur 81 sont publiées avec la certitude `incertain`. Pour 02 (2.4), « incertain (?) » est une hypothèse, **non publiée**. Dans le prototype, c'est autre chose : plusieurs structures couvrent la commune et le registre ne dit pas laquelle agit (`competences.json`, `methode`, points 3 et 4) | idem ; 02, 2.4 | Deux sens pour un même mot. À trancher par T : renommer l'un des deux |
| Deux séries de codes D : `00-synthese.md` (D1 à D12 : D5 symboles proportionnels, D9 échelle nationale) et `08-prompt-version-2.md` (D1 à D6 : D3 identité, D5 hébergement). `architecture.js` cite D9 au sens de `00` et D3, D5 au sens de `08` | `architecture.js` (CH-REF, PU-HOTE, AT-ID, AT-BASE) ; 04, 4.5 (« décision D5 ») | « D5 » désigne deux décisions. `decisions-ordonnees.md` donne un code V2-xx à chaque décision (D5 y devient V2-11) ; `architecture.js` devrait l'employer |
| Deux séries de codes H : les hypothèses et dépendances de 07 et 03 (H12 ProConnect, H13 porteur public) et les sources à charger de l'inventaire (H12 OpenStreetMap, H13 Géoportail de l'urbanisme) | 07, 7.8 ; `03-technique-et-cycles.md`, 3.13 ; `inventaire-conservation.md`, section 1 | « H13 » désignait un porteur ou une source. **Résolu le 28 novembre** : l'inventaire note désormais ses sources HC01 à HC126 ; H1 à H14 ne désignent plus que les hypothèses |
| La zone `lentilles` est servie par PU-COMP. LE-FIN et LE-RISQ n'ont pas de module | `architecture.js`, zones | La zone n'a de module que pour une lentille sur trois |
| CA-CTX met la période et la comparaison dans l'adresse. La maquette ne les y écrit pas (`ecrireAdresse` : `d`, `t`, `q`, `c`, `l`, `s`, `pol`, `cmp`) | `salle.js`, lignes 52 à 59 | Un lien partagé perd la période et le type de comparaison |
| La zone `recherche` annonce « 27 questions » dans l'index. `recherche.json` n'en a aucune | `architecture.js` ; `recherche.json` | La maquette fabrique son index ; le site devra le publier |
| La disposition « Finances » de la version 1 (04, 4.9) devient la lentille LE-FIN au cycle 3. Le parcours P6 commence encore par « disposition « Finances » » (06, 6.6), et U6 (responsable des finances) est prioritaire au cycle 1 | référentiel ; 06, 6.6 | P6 n'a pas d'entrée avant le C3, sauf par DI-DIAG et les couches `fi1` à `fi3` (chargées) |

**Les modules de la version 1 (07, 7.2) et les 25 modules.**

| Version 1 | Version 2 | Écart |
|---|---|---|
| `referentiel` | CH-REF | — |
| `sources` | CH-ACQ, CH-CTRL | — |
| `entites` (objets au contrat commun) | **aucun** | Premier pas du chemin critique de la version 1, sans module |
| `relations` | CH-GRAPHE | En partie : institutions et compétences, pas la table de toutes les relations |
| `indicateurs` | CH-CALC | — |
| `analyses` (spécifications, `executer(spec, contexte)`) | **aucun** | AT-API et AT-TACHES l'exécutent sans le contenir |
| `cartographie` | CH-REF et CH-PUB | Deux propriétaires |
| `publication` | CH-PUB, CH-QUEST | — |
| `service` | AT-API | — |
| `dossiers` | AT-DOSS, AT-BASE | — |
| `identite` | AT-ID | — |
| `site/contexte` | PU-CTX | — |
| `site/composants` | PU-CARTE à PU-SM | — |
| — | PU-HOTE, AT-CONTRIB, AT-TACHES, AT-OBS, AT-INTERNE | Nouveaux en version 2 |


## 5. Le schéma

### 5.1 L'ensemble

Lecture :

- `==>` **flux de données**, par versions datées. La version des données n'est encore dans aucun fichier (`manque`
  de CH-PUB) : le schéma la montre comme elle doit être.
- `-.->` **flux de contexte** : CA-CTX (PU-CTX) vers les vues ; et, en retour, les **intentions** des vues.
- `-->` autre dépendance déclarée.
- Un lien marqué « à ajouter » n'est pas dans `architecture.js` ; il est justifié à la section 4.4.
- Couleur du cadre : état du module (existe, partiel, proposé, à vérifier) ; pointillé : **aucun module**.

`architecture.js` fait passer toutes les données de l'étage public par PU-CTX (PU-HOTE → PU-CTX). Le schéma sépare
les deux flux, comme le demande la règle 4 du contexte (04, 4.6 : « les requêtes ont une clé ») : les données vont
de PU-HOTE aux vues, le contexte de PU-CTX aux vues. C'est une proposition.

```mermaid
flowchart TB
  SRC[("Sources ouvertes<br/>104 contrats, verrou")]

  subgraph CHAINE["Chaîne de données, hors ligne : Python, DuckDB"]
    direction TB
    CH_ACQ["CH-ACQ<br/>acquisition"]
    CH_REF["CH-REF<br/>référentiel"]
    CH_CALC["CH-CALC<br/>valeurs, états, semblables"]
    CH_GRAPHE["CH-GRAPHE<br/>institutions, compétences"]
    CH_QUEST["CH-QUEST<br/>27 questions"]
    CH_PUB["CH-PUB<br/>publication"]
    CH_CTRL["CH-CTRL<br/>contrôles, H1"]
    X_OBJ["Contrat commun des objets<br/>aucun module"]
  end

  VERS[["Fichiers publiés, datés<br/>donnees/sorties/site<br/>version des données : à ajouter"]]

  subgraph PUBLIC["Étage public E-PUB : sans compte"]
    direction TB
    PU_HOTE["PU-HOTE<br/>hébergement, cache"]
    PU_CTX{{"PU-CTX · CA-CTX<br/>contexte partagé"}}
    subgraph VUES["Vues de la salle ES-SALLE"]
      PU_RECH["PU-RECH · CA-RECH"]
      PU_CARTE["PU-CARTE<br/>carte, légende, survol"]
      PU_PANNEAU["PU-PANNEAU<br/>trois niveaux · DI-EXP"]
      PU_TEMPS["PU-TEMPS · CA-TEMPS"]
      PU_DIAG["PU-DIAG · CA-CMP<br/>DI-DIAG"]
      PU_COMP["PU-COMP · LE-COMP<br/>DI-ACT"]
    end
    PU_SM["PU-SM · CA-PROV<br/>ES-SM"]
    PU_EXPORT["PU-EXPORT · CA-EXPO"]
  end

  subgraph ATELIER["Atelier E-ATE : avec compte, cycle 2"]
    direction TB
    AT_ID["AT-ID<br/>ProConnect"]
    AT_BASE[("AT-BASE")]
    AT_API["AT-API"]
    X_ANA["Moteur analytique · CA-SPAT<br/>aucun module"]
    AT_TACHES["AT-TACHES"]
    AT_CONTRIB["AT-CONTRIB · CA-SIGN"]
    AT_DOSS["AT-DOSS · CA-GARD<br/>ES-DOSS · DI-PREP"]
    AT_INTERNE["AT-INTERNE<br/>cycle 4"]
    AT_OBS["AT-OBS"]
  end

  SRC ==> CH_ACQ
  CH_ACQ ==> CH_REF & CH_CALC & CH_GRAPHE
  CH_REF ==> CH_CALC
  CH_REF ==> CH_PUB
  CH_CALC ==> CH_PUB
  CH_GRAPHE ==> CH_PUB
  CH_QUEST ==> CH_PUB
  CH_ACQ ==>|à ajouter| X_OBJ
  X_OBJ ==>|à ajouter| CH_PUB
  CH_REF -->|à ajouter| CH_GRAPHE
  CH_PUB ==>|version datée| VERS
  VERS -->|à ajouter| CH_QUEST
  CH_PUB -->|à ajouter| CH_CTRL
  CH_CTRL -->|à ajouter| VERS

  VERS ==> PU_HOTE
  PU_HOTE -->|déclaré| PU_CTX
  PU_HOTE ==>|données datées| VUES
  PU_CTX -.->|contexte| VUES
  VUES -.->|intentions| PU_CTX
  PU_CARTE --> PU_PANNEAU & PU_DIAG
  PU_TEMPS --> PU_DIAG
  PU_COMP --> PU_PANNEAU
  PU_COMP -->|à ajouter| PU_CARTE
  PU_PANNEAU --> PU_EXPORT
  PU_DIAG --> PU_EXPORT
  PU_CARTE -->|à ajouter| PU_EXPORT
  PU_CTX -.->|à ajouter| PU_EXPORT
  VERS ==>|à ajouter| PU_SM
  PU_SM -->|à ajouter| PU_PANNEAU & PU_EXPORT

  VERS ==>|à ajouter| AT_BASE
  AT_ID --> AT_API
  AT_BASE --> AT_API
  AT_API --> AT_DOSS & AT_CONTRIB & AT_TACHES
  AT_API -->|à ajouter| X_ANA
  X_ANA -->|à ajouter| VUES
  AT_TACHES --> AT_DOSS
  AT_CONTRIB -->|version suivante| CH_GRAPHE
  PU_CTX -.->|contexte| AT_DOSS
  PU_DIAG --> AT_DOSS
  PU_COMP --> AT_DOSS
  AT_INTERNE --> AT_DOSS
  AT_INTERNE -->|à ajouter| AT_API
  AT_API -->|à ajouter| AT_OBS

  classDef existe fill:#e3efe3,stroke:#3d7a3d,color:#1d2b1d
  classDef partiel fill:#f6eed6,stroke:#9a7a1f,color:#2b2410
  classDef propose fill:#e4e9f3,stroke:#4a5f8c,color:#161d2b
  classDef verifier fill:#f4e1e1,stroke:#9a3d3d,color:#2b1616
  classDef absent fill:#ffffff,stroke:#666666,stroke-dasharray:5 5,color:#333333
  class CH_ACQ,CH_CALC,CH_QUEST,CH_CTRL,PU_SM existe
  class CH_REF,CH_GRAPHE,CH_PUB,PU_CTX,PU_PANNEAU,PU_RECH,PU_TEMPS,PU_DIAG,PU_COMP,PU_EXPORT partiel
  class PU_HOTE,PU_CARTE,AT_API,AT_BASE,AT_DOSS,AT_CONTRIB,AT_TACHES,AT_OBS,AT_INTERNE propose
  class AT_ID verifier
  class X_OBJ,X_ANA absent
```

### 5.2 Une question suivie de la source à la phrase : `population/ages`, Montbard

Le contexte est celui que la maquette ouvre par défaut (`salle.js`, ligne 41) : disposition Explorer, thème
population, question `ages`, couche `indice-de-vieillissement`, sélection 21425 (Montbard). Les valeurs viennent des
fichiers publiés le 26 novembre ; rien n'est recalculé ici.

```mermaid
flowchart TB
  subgraph S["Sources sous contrat"]
    S023[("S023 · recensement 2023,<br/>âges détaillés (POP1)")]
    S028[("S028 · naissances domiciliées")]
    S001[("S001 · COG 2026")]
    S342[("S342 · BANATIC")]
    S347[("S347 · SIRENE")]
    S344[("S344 · annuaire")]
    S356[("S356 · BD TOPO")]
  end

  subgraph C["Chaîne"]
    ACQ["CH-ACQ<br/>tables brut_*, empreintes au verrou"]
    REF["CH-REF<br/>communes au 1er janvier 2026,<br/>anciens codes rattachés"]
    CALC["CH-CALC<br/>D05 indice de vieillissement · D04 · D06<br/>sept états, groupe de semblables"]
    GRAPHE["CH-GRAPHE<br/>politique social, pivot<br/>« action sociale intercommunale »"]
    QUEST["CH-QUEST<br/>population/ages : 4 couches,<br/>1 série, 3 rôles de lieux"]
  end

  subgraph F["Fichiers publiés : version des données à ajouter"]
    F1["cartes/couches/indice-de-vieillissement.json<br/>21425 : 193 pour 100 jeunes, k = 4<br/>dernière des 5 classes : 153 ou plus"]
    F2["cartes/questions.json<br/>lecture de la couche, seuil 100"]
    F3["communes/21425-montbard.json<br/>enjeu vieillissement :<br/>4 repères sur 4 s'écartent des semblables"]
    F4["series/naissances.json, 2008 à 2025"]
    F5["indicateurs/d05-indice-de-vieillissement.json<br/>méthode, source S023"]
    F6["cartes/competences.json<br/>social à Montbard : aucune structure déclarée"]
    F7["cartes/employeurs/, cartes/acteurs.json,<br/>cartes/plan.json"]
  end

  subgraph V["La salle · DI-EXP"]
    CTX{{"PU-CTX<br/>?d=explorer&t=population&q=ages<br/>&c=indice-de-vieillissement&s=21425"}}
    CARTE["PU-CARTE<br/>aplat ; hachures pour 169 communes non diffusées"]
    SYN["PU-PANNEAU ① synthèse<br/>Indice de vieillissement à Montbard : 193 pour 100 jeunes (2023).<br/>On y compte plus de personnes de 65 ans ou plus<br/>que de jeunes de moins de 20 ans."]
    EXPL["PU-PANNEAU ② explication<br/>écarts aux semblables ; série"]
    EXPLO["PU-SM ③ exploration<br/>méthode, source, millésime"]
    DEC["PU-COMP · Quelles décisions ?<br/>Petite enfance, social et santé :<br/>aucune structure ne la déclare ici"]
    LIEUX["Lieux de la question<br/>crèches NAF 88.91 · hébergement des personnes âgées<br/>NAF 87.10, 87.30, maisons de retraite · PMI, MDA"]
  end

  EXP["PU-EXPORT<br/>PNG : titre, classes, « Source : INSEE »<br/>CSV des 698 communes · lien de la vue"]

  S023 & S028 & S001 & S342 & S347 & S344 & S356 ==> ACQ
  ACQ ==> REF & CALC & GRAPHE
  REF ==> CALC
  CALC ==> F1 & F3 & F4 & F5
  GRAPHE ==> F6
  QUEST ==> F2
  ACQ ==> F7
  F1 ==> CARTE & SYN
  F2 ==> SYN
  F3 & F4 ==> EXPL
  F5 ==> EXPLO
  F6 ==> DEC
  F7 ==> LIEUX
  CTX -.->|contexte| CARTE & SYN & EXPL & DEC & LIEUX
  CARTE -.->|clic : sélection 21425| CTX
  SYN --> EXP
  CARTE --> EXP
  CTX -.->|lien| EXP
```

| Pas | Ce qui se passe | Fichier ou code | Ce qui manque |
|---|---|---|---|
| 1. Source | Jeu `DS_RP_TD_POPULATION_AGESEX_PRINC`, millésime 2023, Licence Ouverte 2.0 | `indicateurs/d04-part-des-75-ans-ou-plus.json`, champ `source` ; `contrats/sources.yaml` | — |
| 2. Acquisition | Table `brut_S023`, empreinte au verrou | CH-ACQ ; `contrats/sources.lock.yaml` | — |
| 3. Géographie | « Communes dans leurs limites au 1er janvier 2026 : un code ancien est rattaché à la commune actuelle » | `indicateurs/d04-….json`, champ `methode.calcul` ; CH-REF | — |
| 4. Calcul | D05 : 192,583, écrit « 193 » ; classe d'indice `k = 4` (dernière classe, « 153 ou plus ») ; 169 communes « non diffusé » | `cartes/couches/indice-de-vieillissement.json` ; CH-CALC, `proto/cartographie.py` (ligne 313) | La règle d'agrégation de l'indicateur (05, 5.2) |
| 5. Question | `population/ages` nomme la couche, la série `naissances`, trois rôles de lieux, la politique `social` | `cartes/questions.json` ; CH-QUEST | — |
| 6. Phrase | Modèle de phrase de la couche, valeur au-dessus du seuil 100 : « On y compte plus de personnes de 65 ans ou plus que de jeunes de moins de 20 ans. » | `questions.json`, clé `lectures` ; `salle.js`, `phraseSynthese` (lignes 96 à 106) | — |
| 7. Explication | Quatre écarts aux semblables (D04, D05, D07, S01), groupe « Communes de 3 500 à 9 999 habitants, bourgs ruraux » (693 communes) | `communes/21425-montbard.json`, clés `enjeux`, `groupe`, `groupe_taille` | La maquette trace `series/population.json`, pas la série `naissances` de la question |
| 8. Décisions | « Petite enfance, social et santé » : aucune structure ne déclare la compétence pour Montbard dans le registre | `competences.json`, `par_commune` vide pour 21425 ; `salle.js`, `troisQuestions` | État « non déclaré » montré tel quel, sans deviner : conforme |
| 9. Exploration | Méthode de la couche, source, millésime, fiche de l'indicateur | `couches.json`, champ `methode` ; zone `exploration` (PU-SM) | Le lien vers la fiche de source pointe vers le code du site, pas vers une page publiée |
| 10. Export | PNG avec titre, unité, période, classes, « Source : INSEE. Hachures : non diffusé. Contours : IGN. » ; CSV ; lien | `salle.js`, `exporter` (lignes 588 à 606 le 27 novembre ; 613 et suivantes après correction) | Ni calcul, ni identifiant S023, ni version des données ; période et comparaison absentes du lien |

**Un écart trouvé en suivant la donnée.** La chaîne publie l'indice de classe `k` en partant de 0
(`proto/cartographie.py`, lignes 313 à 315 : `comptes[k] += 1`), et le site le lit ainsi
(`SalleDesCartes.svelte`, ligne 576 : `classes.classes[v.k]`). La maquette du 27 novembre le lisait en partant de 1
(`salle.js`, ligne 211 : `[i + 1, teinte]` ; ligne 104 : `classes[v.k - 1]` ; lignes 433 et 616). Chaque commune
y était donc peinte une classe trop bas, et les communes de la première classe (`k = 0`) prenaient la teinte « sans
donnée ». Montbard (`k = 4`) y apparaissait dans la classe « De 115 à moins de 153 » au lieu de « 153 ou plus ».
*Corrigé le 28 novembre (EM1) : la maquette lit `c.classes?.[v.k]` (`salle.js`, ligne 119) ; vérifié dans le
navigateur (`maquettes/LISEZMOI.md`).* La
phrase de synthèse n'est pas touchée ici, parce que la couche a un modèle de phrase ; elle l'est pour les 58
couches qui n'en ont pas. Ce document ne corrigeait rien ; la correction est faite dans la maquette.


## 6. Les chemins de dépendance

### 6.1 Le chemin critique

**Dans le graphe déclaré** (`architecture.js`, champ `nourrit`).

- **Le couloir obligé de l'étage public : CH-PUB → PU-HOTE → PU-CTX.** Neuf modules publics sur dix ne sont
  atteints depuis CH-ACQ que par lui. Sans CH-PUB, on perd 9 modules publics ; sans PU-HOTE, 8 ; sans PU-CTX, 7.
  Retirer n'importe quel autre module ne coupe aucun autre module public de la chaîne. Le dixième, PU-SM, n'est
  atteint par rien (section 6.2).
- **De la source à l'export (9 modules)** : CH-ACQ → CH-REF → CH-CALC → CH-PUB → PU-HOTE → PU-CTX → PU-CARTE →
  PU-PANNEAU → PU-EXPORT.
- **Le plus long chemin (10 modules)** part de l'atelier : AT-ID → AT-API → AT-CONTRIB → CH-GRAPHE → CH-PUB →
  PU-HOTE → PU-CTX → PU-CARTE → PU-PANNEAU → PU-EXPORT. Il vient du seul retour AT-CONTRIB → CH-GRAPHE.
- **Ce retour gonfle l'atelier.** Avec lui, AT-ID et AT-BASE ont 15 descendants chacun ; sans lui, 4 (AT-API,
  AT-CONTRIB, AT-DOSS, AT-TACHES). Or l'étage public doit marcher sans l'atelier (V2-11 : « Sans réponse. L'étage
  public se construit »). Le retour doit passer par une version publiée suivante (section 4.5).
- **PU-HOTE est « proposé »** et cite « Décision D5 (hébergement) : à instruire ». V2-11 (`decisions-ordonnees.md`)
  ne bloque que l'atelier et garde l'étage public « sur un hébergement ordinaire en France ou dans l'Union ». Le
  choix de cet hébergeur n'est dans aucune décision du groupe 2 (« avant l'ouverture publique ») : **à vérifier**.

**Le chemin critique écrit** (07, 7.8 ; repris avec des durées dans `03-technique-et-cycles.md`, 3.13), posé sur les
modules et sur les tâches de `cycle-0-bis.md`.

| Étape | Sessions (03, 3.13) | Modules d'`architecture.js` | Tâches du C0b | Écart |
|---|---|---|---|---|
| 1. Identifiants et contrats d'objets | 3,5 | **aucun module** (CH-REF pour les seuls territoires) | T0b-09, T0b-10, T0b-11, T0b-12 | L'étape qui « débloque tout le reste » n'a pas de module |
| 2. Table des relations et contexte partagé | 5 | CH-GRAPHE, PU-CTX | T0b-13, T0b-14, T0b-15, T0b-16 | T0b-13 donnait huit champs à la relation, et 02 (2.4) en demande douze. *Corrigé le 28 novembre : T0b-13 et 03 (3.3) reprennent les douze champs, plus `vu_le`.* |
| 3. Carte MapLibre et PMTiles à parité | 12 | CH-PUB (PMTiles dans `manque`), PU-HOTE, PU-CARTE | T0b-18 à T0b-23 | PU-HOTE et PU-CARTE sont « proposé » |
| 4. Fiche d'objet et recherche | 8 | PU-RECH ; la fiche d'objet unique : **aucun module** (PU-PANNEAU le plus proche, à vérifier) | — (C1, `cycle-0-bis.md`, section 4) | — |
| 5. API et base de l'atelier | 10 | AT-API, AT-BASE | — (C2) | AT-API « lit les versions publiées » mais ne reçoit rien de CH-PUB |
| 6. Identité ProConnect | 5, plus le délai extérieur (H12 au sens de 07) | AT-ID | — (C2) | Le graphe met AT-ID **avant** AT-API (AT-ID nourrit AT-API) ; 07 et 03 la mettent après |
| 7. Dossiers | 8 | AT-DOSS | — (C2) | — |
| 8. Moteur d'analyse | 12 | **aucun module** (`analyses`, 07, 7.2) | — (C2) | AT-API et AT-TACHES l'exécutent sans le contenir |

**Ce qui bloque le plus de fonctions.**

| Rang | Ce qui manque | Fonctions bloquées | Où c'est prévu |
|---|---|---|---|
| 1 | Le contrat commun des objets | CA-RECH, CA-SPAT, CA-TAB, CA-EXPO, LE-COMP, LE-RISQ ; tous les lieux (section 3) | T0b-09, T0b-10 (vague 3 et 4) ; aucun module |
| 2 | Le couloir CH-PUB → PU-HOTE → PU-CTX | Toutes les vues publiques | T0b-15, T0b-16, T0b-18, T0b-19 |
| 3 | La version des données | CA-GARD, CA-EXPO (preuve), CA-TEMPS (« versions des données »), PU-HOTE (cache), AT-DOSS | T0b-07 (vague 1) ; 03, 3.8 |
| 4 | AT-ID et AT-BASE | CA-GARD, CA-SIGN, DI-PREP, AT-DOSS, AT-CONTRIB, AT-TACHES | C2 ; ProConnect (H12 au sens de 07) et V2-11 |
| 5 | Le moteur d'analyse | CA-SPAT ; la géographie à façon ; les vues des décisions 52 à 61 (03, 3.3) | C2 ; aucun module |

### 6.2 Les orphelins

**Dans le graphe déclaré.**

| Module | État | Constat | Lien à ajouter (justification) |
|---|---|---|---|
| CH-CTRL | existe | Ni entrée ni sortie | CH-CTRL → CH-PUB : `controles.json` est publié dans `donnees/sorties/site/` |
| PU-SM | existe | Ni entrée ni sortie | CH-PUB → PU-SM ; PU-SM → PU-PANNEAU et PU-EXPORT (CA-PROV, section 4.1 ; T0b-17) |
| AT-OBS | proposé | Ni entrée ni sortie | Il mesure les trois étages (03, 3.6) ; son journal des accès est exigé avant AT-INTERNE (07, 7.6) |
| CH-QUEST | existe | Sans entrée | CH-CALC et CH-GRAPHE → CH-QUEST : une question nomme des couches et des politiques (`questions.json`) |
| AT-BASE | proposé | Sans entrée | Normal pour une base ; elle doit recevoir AT-CONTRIB et AT-DOSS (écritures) : **à vérifier** |
| AT-INTERNE | proposé | Sans entrée | Normal : pièces d'un territoire volontaire (C4) |

**Les fonctions sans module.** Contrat commun des objets ; fiche d'objet unique ; CA-CMP (servie par PU-DIAG) ;
CA-TAB ; CA-SPAT ; LE-FIN ; LE-RISQ ; registre des obligations ; journal d'événements ; moteur de la géographie à
façon. Dix fonctions, dont deux sur le chemin critique (étapes 1 et 8).

**Dans le code.**

| Orphelin | Constat | Ce qu'en dit la version 2 |
|---|---|---|
| `CarteTactique.svelte` (2 588 lignes), `SchemaLiens.svelte` (264 lignes) | Importés nulle part (inventaire, 5.7) | V2-20 : retirer après la parité, avec l'accord de T |
| Sortie `tactique/` (718 fichiers), `proto/tactique.py` | Publiée ; V2-20 range la route tactique dans le code sans usage | V2-20 |
| S306 | Chargée, lue nulle part | V2-20 |
| `proto/obligations.py`, `propositions/obligations.yaml` | « Non publié » | Registre des obligations au C3 (07, 7.8) |
| `propositions/leviers-brouillon.yaml` | Brouillon | Inventaire, section 3 |
| 33 des 46 fichiers de `proto/` (hors `proto/vues/`) | Cités par aucun module d'`architecture.js` | Dont `approfondissement.py` (les vues par thème que 03, 3.3, refond), les cinq fichiers des lieux (`carte_acteurs.py`, `patrimoine.py`, `plan.py`, `transports.py`, `entreprises.py`), `finances.py` (LE-FIN), `empreintes.py` (manifeste de H1) et `fichiers.py` (UTF-8 et « 
 »). Le champ `code` des modules est à compléter |

**Dans le contenu publié.**

| Orphelin | Nombre | Où |
|---|---|---|
| Couches rattachées à aucune question | 88 sur 158 | Section 2.3 ; elles doivent avoir une entrée avant la bascule (T0b-30) |
| Séries sans question | 6 sur 24 | Section 2.3 |
| Couches sans modèle de phrase | 58 sur 70 | Section 2.3 (contenu, inventaire EA15) |
| Objets du modèle sans question | 6 | Section 2.3 |
| Questions et institutions absentes de `recherche.json` | 27 questions ; toutes les institutions hors groupements | Section 4.1 |

### 6.3 Conséquences pour l'ordre des cycles

| Constat | Conséquence | Cycle | Déjà prévu ? |
|---|---|---|---|
| Le contrat des objets ouvre le chemin critique sans module | Donner à ce contrat un module dans `architecture.js` avant la vague 3 du C0b. Code et nom à choisir par T | C0b | Tâches oui (T0b-09, T0b-10) ; module non |
| La version des données manque partout (CH-PUB, `manque`) | L'archivage d'abord : sans lui, ni dossier, ni export daté, ni « ce qui a changé » | C0b, vague 1 | Oui (T0b-07) |
| CA-TAB et CA-PROV sont au C0b ; PU-SM est isolé ; CA-TAB n'a pas de module | Câbler PU-SM au panneau et à l'export ; donner une zone ou un module au tableau | C0b | Oui (T0b-17) ; graphe non |
| 88 couches sans question disparaissent avec l'ancienne carte | Une entrée pour chacune (question ou gestionnaire de couches, 07, 7.5) avant T0b-30 | C0b | Non : **à décider par T** |
| La période et la comparaison ne sont pas dans l'adresse de la maquette | Le magasin du contexte les met dans l'adresse | C0b | Oui (T0b-15) |
| CA-EXPO dépend de PU-SM, de PU-CTX (lien) et de la version | L'export avec preuve du C1 suppose T0b-07, T0b-15 et T0b-17 faits | C1 | Oui, si le C0b est tenu |
| CA-SPAT dépend des objets localisés (HC24, HC25), d'AT-API, d'AT-TACHES et d'un moteur sans module | Le moteur d'analyse (étape 8, 12 sessions) est le dernier pas du chemin critique et la condition de CA-SPAT. Trancher ce qui reste précalculé dans l'étage public (05, 5.1, « Où calculer ») | C2 | En partie |
| AT-ID attend ProConnect (H12 au sens de 07 ; délai extérieur inconnu) | Demander le raccordement avant le C2. Proposition, **à valider par T** | C1 | Non : 03 (3.12) le compte au C2 |
| AT-CONTRIB clôt et ajoute des relations | La table bitemporelle (T0b-13) doit précéder AT-CONTRIB | C0b avant C2 | Oui |
| LE-FIN au C3, données chargées, U6 au C1, P6 sans entrée | Soit avancer LE-FIN, soit ouvrir P6 par DI-DIAG et les couches `fi1` à `fi3` | C1 ou C3 | **À trancher par T** |
| LE-RISQ au C3 attend les zonages | Les zonages (HC14 à HC16 de l'inventaire ; EA12) doivent être chargés au C2. 07 (7.8) ne les met dans aucune ligne « Données à charger » | C2 puis C3 | **À vérifier** |
| AT-OBS est isolé | Les mesures de l'API au C2 (03, 3.6) ; le journal des accès avant AT-INTERNE | C2, puis C4 | En partie (03, 3.6) |


## 7. Les cycles : où les documents ne disent pas la même chose

Le référentiel fait foi (section 0). Ce tableau ne relève que les écarts et les accords utiles à la lecture des
sections 3 et 6.

| Fonction | Référentiel | 07 (7.8) | `03-technique-et-cycles.md` (3.13) | `cycle-0-bis.md` | Inventaire | Écart |
|---|---|---|---|---|---|---|
| CA-CTX | 0 bis | 0 bis | 0 bis | T0b-15 | — | Aucun |
| CA-TAB, CA-PROV | 0 bis | — | — | T0b-17 | — | Aucun |
| LE-COMP | 1 (maquettée) | 1 | 1 | T0b-24 (parité avec la salle actuelle) | — | Aucun : parité au C0b, lentille de la version 2 au C1 |
| CA-RECH | 1 | 1 | 1 | hors C0b (section 4) | — | Aucun |
| CA-TEMPS | 1 (frise, séries, millésimes, versions) | 2 (« frise ») | — au C1 ; « ce qui a changé » au C3 | période dans le contexte (T0b-15) | TR40, EA06 : frise au C2 (v1) ; EA42 : C2 et C3 | **Oui** : la frise au C1 ou au C2 |
| CA-EXPO | 1 (PNG, CSV, lien), 1 fin (Word), 2 (diaporama) | 2 (« fiche de preuve ») | 1 (« exports avec preuve, Word ») | — | — | Léger : la « fiche de preuve » de 07 est-elle l'export du C1 ? **À vérifier** |
| CA-SPAT | 2 | 2 | 2 | — | HC24, HC25 : C2 (v1) | Aucun |
| CA-GARD | 2 (compte) | 2 | 2 | — | — | Aucun |
| CA-SIGN | 2 (compte pour déclarer) | — | 2 (« contributions ») | — | — | Aucun |
| AT-ID et AT-API | — | API avant identité (chemin critique) | API avant identité (étapes 5 et 6) | — | — | **Oui** avec `architecture.js` (AT-ID nourrit AT-API) |
| LE-FIN | 3 | — (la disposition « Finances » de 04, 4.9) | 3 | — | données chargées (S151, S369, S370) | **Oui** : U6 est au cycle 1 (référentiel), P6 commence par « Finances » (06, 6.6) |
| LE-RISQ | 3 | — | 3 | — | HC14 à HC16 : C2 (proposé) | **Oui** : 07 ne charge les zonages à aucun cycle |
| Table des relations | — | 0 bis | 0 bis | T0b-13 : les douze champs de 02 (2.4), plus `vu_le` | — | Non. *Corrigé le 28 novembre : T0b-13 n'avait que huit champs.* |


## 8. Rapport court

**Incohérences dans `architecture.js`.**

1. Le contrat commun des objets, la fiche d'objet unique et le moteur d'analyse n'ont pas de module. Ce sont les
   étapes 1, 4 (en partie) et 8 du chemin critique.
2. Trois modules sont isolés : CH-CTRL et PU-SM (qui existent), AT-OBS. PU-SM porte la provenance (CA-PROV) et ne
   nourrit ni le panneau ni l'export.
3. `nourrit` mêle données et intentions (seule boucle : PU-CTX ↔ PU-RECH).
4. Le retour AT-CONTRIB → CH-GRAPHE rend l'étage public dépendant de l'atelier (15 descendants pour AT-ID au lieu
   de 4). Il doit passer par une version publiée.
5. AT-API « lit les versions publiées » sans lien depuis CH-PUB ; AT-ID passe avant AT-API, à l'inverse de 07 et 03.
6. CA-TAB, CA-CMP, LE-FIN, LE-RISQ n'ont pas de module ; la zone `lentilles` n'en a que pour LE-COMP.
7. 33 des 46 fichiers de `proto/` ne sont cités par aucun module.
8. Les codes D citent deux séries : D9 vient de `00-synthese.md`, D3 et D5 de `08-prompt-version-2.md`.

**Incohérences entre documents.**

1. Les codes H avaient deux sens : H12 et H13 sont ProConnect et le porteur dans 07 et 03, OpenStreetMap et le
   Géoportail de l'urbanisme dans l'inventaire. *Résolu le 28 novembre : l'inventaire les note HC12 et HC13.*
2. La table des relations avait douze champs dans 02 (2.4), huit dans T0b-13. *Corrigé le 28 novembre : T0b-13 et 03
   (3.3) en ont maintenant douze, plus `vu_le`.*
3. « Incertain » n'est pas publié selon 02 (2.4) ; 8 relations sur 81 le sont dans le prototype.
4. La frise est au C1 dans le référentiel et au C2 dans 07 et dans l'inventaire.
5. LE-FIN est au C3, alors qu'U6 est au C1 et que P6 commence par « Finances ».
6. LE-RISQ attend des zonages qu'aucune ligne « Données à charger » de 07 ne prévoit.
7. La maquette lisait l'indice de classe `k` à partir de 1 ; la chaîne et le site, à partir de 0. Chaque commune y
   était peinte une classe trop bas (section 5.2). *Corrigé le 28 novembre (EM1, `maquettes/LISEZMOI.md`).*
8. L'adresse de la maquette n'a ni période ni comparaison ; `recherche.json` n'a ni questions ni institutions.

**Le chemin critique.** Les objets et leurs identifiants, puis le couloir CH-PUB → PU-HOTE → PU-CTX, par lequel passent
neuf modules publics sur dix. La version des données (T0b-07) conditionne l'export, le temps et les dossiers.
L'atelier dépend de ProConnect et de V2-11.

**Les orphelins.**

- Graphe : CH-CTRL, PU-SM, AT-OBS.
- Fonctions sans module : dix (section 6.2).
- Code : `CarteTactique.svelte`, `SchemaLiens.svelte`, la sortie `tactique/` et S306 (V2-20) ; `obligations.py`.
- Contenu : 88 couches sur 158 et 6 séries sur 24 sans question ; 58 couches sur 70 sans phrase.

**À trancher par T**, chacun avec son numéro dans `decisions-ordonnees.md` : le module du contrat des objets et la
place des établissements SIRENE (V2-33) ; l'entrée des 88 couches avant la bascule (V2-32) ; le sens d'« incertain »
(V2-27) et celui de « déclaré » (V2-31) ; la frise au C1 ou au C2 (V2-34) ; l'entrée de P6 avant le C3 (V2-35) ; un
champ distinct pour les intentions (V2-36) ; une lentille qui colore ou un raccourci vers Acteurs (V2-37).
