# Territoires : prototype du cycle 0 (Côte-d'Or)

Chaîne de calcul reproductible et fiches statiques pour les 698 communes et les 19 intercommunalités de la
Côte-d'Or. Le prototype sert à tester quatre hypothèses avant de construire le service (cycle 1) :

| Hypothèse | Critère | Comment la mesurer |
|---|---|---|
| H1 La chaîne est reproductible | Mêmes empreintes de résultats ; aucune étape manuelle ; durée documentée | `python taches.py h1` |
| H2 Les fiches statiques sont légères et rapides | LCP ≤ 2,5 s ; INP ≤ 200 ms ; CLS ≤ 0,1 sur mobile ; poids et temps de génération relevés | `python taches.py site` puis `python taches.py mesurer` |
| H3 La géographie versionnée tient | Série de population recalculée dans le millésime 2026, communes nouvelles comprises : totaux identiques aux populations publiées par l'INSEE | `donnees/sorties/controles.yaml` |
| H4 Les comparaisons et les points d'attention sont pertinents | Au moins 95 % des communes ont un groupe de 30 membres ; taux d'acceptation des points relevé par un expert de la Côte-d'Or sur 20 communes | `donnees/sorties/controles.yaml`, puis relecture écrite par l'expert |

Ce n'est pas le service : pas de compte, pas d'espace agent, une seule région.

## Prérequis

- Python 3.11 ou plus récent ; Node 22.17 ou plus récent (pour le site).
- Un accès Internet à `api.insee.fr`, `www.insee.fr`, `www.data.gouv.fr`, `static.data.gouv.fr`,
  `data.ofgl.fr` et `registry.npmjs.org`. L'API Melodi de l'INSEE est gratuite, sans compte ni clé
  (30 requêtes par minute).
- Environ 20 Go d'espace disque : 14,8 Go de fichiers bruts et 2,2 Go d'entrepôt mesurés le 2 décembre 2026,
  plus le site construit (2 à 3 Go).

## Démarrage

```bash
python taches.py installer   # pip install -e ".[dev]" et npm ci dans site/
python taches.py tout        # télécharge les 13 sources, calcule et publie les fiches JSON
python taches.py verifier    # À LIRE : contrats confrontés aux fichiers réels (voir ci-dessous)
python taches.py site        # fiches HTML dans site/build, plus le poids mesuré dans site/mesure.json
python taches.py relecture   # classeur de relecture experte des points signalés (H4), sur données réelles
```

`taches.py` fonctionne à l'identique sous Windows, macOS et Linux ; plusieurs tâches s'enchaînent
(`python taches.py tout verifier`) et `python taches.py --liste` les présente toutes. Sous Linux et macOS,
`make <tâche>` fait la même chose.

**Sous Windows.** Activer un environnement Python 3.11 ou plus récent (par exemple
`conda create -n territoires python=3.12` puis `conda activate territoires`) et installer Node.js 22.17 ou plus
récent. Les fichiers produits sont en UTF-8 avec des fins de ligne « \n » sur tous les systèmes : les empreintes
(H1) sont donc comparables d'un poste à l'autre. Si le dépôt est versionné avec git, `.gitattributes` empêche la
conversion des fins de ligne.

Ouvrir les fiches : `cd site` puis `npm run preview`, ou servir `site/build` avec n'importe quel serveur statique
(les pages sont des dossiers avec `index.html`).
La commande `python -m proto --help` liste les étapes.

## Dépôt GitHub et site en ligne

Le code est publié sur <https://github.com/Luello/Atlas> : branche `main` (le prototype) et branche `conception-v2`
(la proposition de conception, dans `propositions/atlas-conception/v2/`). Depuis un poste neuf :

```bash
git clone https://github.com/Luello/Atlas.git
cd Atlas
python taches.py installer tests   # dépendances, puis registres, lint et tests sur sources synthétiques
python taches.py tout site         # télécharge les sources, calcule, construit site/build
```

À chaque envoi, GitHub vérifie le dépôt sur des machines neuves (`.github/workflows/ci.yml`, onglet « Actions ») :
registres, lint et tests sous Linux et sous Windows, puis construction du site à partir du référentiel et des
contours des communes (S001 et S002). Les autres sources n'y sont pas téléchargées : leurs indicateurs restent
« pas encore disponibles ».

**Le site en ligne** est servi par GitHub Pages à l'adresse <https://luello.github.io/Atlas/>. Il est construit sur
le poste, pas sur GitHub : la chaîne complète demande environ 17 Go de données (fichiers bruts et entrepôt), plus
que le disque d'une machine GitHub (14 Go).

```bash
python taches.py pages     # site/build-pages : adresses sous /Atlas, styles dans des fichiers communs
python taches.py publier   # envoie site/build-pages sur la branche gh-pages du distant « github »
```

Une seule fois, avant la première publication :

1. `git remote add github https://github.com/Luello/Atlas.git` ;
2. sur GitHub, *Settings* → *Pages* → *Build and deployment* : *Deploy from a branch*, branche `gh-pages`,
   dossier `/ (root)`.

La branche `gh-pages` ne contient que le site construit ; elle est remplacée à chaque publication, sans historique.
GitHub Pages limite un site à 1 Go : `publier` refuse au-delà, sauf avec `PAGES_AU_DELA_DE_1_GO=oui`.
Mesure du 2 décembre 2026 : `site/build-pages` fait 2,0 Go (42 911 fichiers), dont 1,7 Go pour les 698 communes
(26 pages chacune) et 0,47 Go de fichiers `__data.json` (navigation sans rechargement). Le site complet dépasse donc
la limite ; le choix entre publier quand même, publier un site réduit ou changer d'hébergeur revient à T.

## Première exécution : vérifier les contrats

Les codes des producteurs (dimensions et modalités de Melodi, noms de colonnes des fichiers de data.gouv.fr et de
l'OFGL) n'ont pas pu être confirmés depuis l'environnement où le prototype a été écrit. Chaque code non confirmé
porte `a_verifier: true` dans `contrats/sources.yaml`. **Aucune valeur n'est devinée** : tant qu'une mesure n'est pas
vérifiée, l'indicateur est publié à l'état « pas encore disponible », avec sa raison.

1. Lancer `python taches.py tout`, puis `python taches.py verifier`. Chaque ligne donne `ok`, `ambigu` ou `absent`, avec les valeurs
   réellement présentes dans le fichier (dimensions, modalités, colonnes).
2. Corriger le contrat d'après ces valeurs. Exemple : si `AGE=Y_GE75` est absente et que la liste propose `Y75T999`,
   remplacer la modalité. Le détail complet est dans `donnees/verification.yaml`.
3. Si un jeu Melodi est introuvable, le chercher :
   `python -m proto sources --chercher FILOSOFI`, puis reporter l'identifiant dans `acquisition.jeu`.
4. Relancer `python taches.py hors-ligne` (sans retélécharger). Quand toutes les lignes sont `ok`, retirer `a_verifier: true`
   et mettre à jour `verifie_le`.
5. Lancer `python taches.py h1` : deux exécutions verrouillées et la comparaison de leurs manifestes.

Les erreurs de téléchargement sont dans `donnees/rapport_acquisition.yaml`. Une source en erreur n'arrête pas
la chaîne : ses indicateurs restent « pas encore disponibles ».

## Organisation du dépôt

```
contrats/sources.yaml        contrat de chaque source : mode d'acquisition, mesures, colonnes, secret, licence
contrats/sources.lock.yaml   verrou : URL et empreinte sha256 de chaque fichier téléchargé (généré, versionné)
registres/                   registres de conception (fonctions, règles, décisions, hypothèses, modules)
registres/indicateurs_prototype.yaml   les indicateurs calculés par le prototype et leur calcul
proto/                       la chaîne : acquisition, chargement, vérification, calcul, comparaison,
                             points signalés, contrôles H3 et H4, publication, empreintes (H1)
tests/                       tests sur sources SYNTHÉTIQUES (forme réelle, valeurs tirées au hasard)
orchestration/               actifs Dagster, facultatif (ADR-03)
site/                        SvelteKit 3 et adapter-static : une page HTML par page du site (ADR-06)
scripts/                     cohérence des registres
taches.py                    tâches (installer, tout, verifier, tests, h1, site, mesurer, relecture, pages, publier…)
.github/workflows/ci.yml     intégration continue : tests sous Linux et Windows, construction du site
CLAUDE.md                    consignes pour Claude Code : contexte, règles à respecter, première exécution
donnees/                     fichiers bruts, entrepôt DuckDB, sorties (non versionné)
```

## Sources

| Id | Source | Producteur | Mode |
|---|---|---|---|
| S001 | Référentiel géographique (COG 2026, EPCI, populations de référence 2023) | INSEE, DGCL ; paquet Etalab | npm, intégrité vérifiée |
| S002 | Contours des communes 2026, d'après Admin Express (IGN) | data.gouv.fr | fichier (ODbL) |
| S015 | Grille communale de densité à 7 niveaux, 2026 | INSEE | fichier |
| S023 | Recensement 2023, population par sexe et âge | INSEE | Melodi `DS_RP_TD_POPULATION_AGESEX_PRINC` |
| S024 | Populations municipales (séries, 1968 à 2023) | INSEE | Melodi `DS_POPULATIONS_HISTORIQUES` |
| S025 | Recensement, série historique (naissances et décès entre deux recensements) | INSEE | Melodi `DS_RP_SERIE_HISTORIQUE` |
| S026 | Recensement 2023, déplacements domicile-travail | INSEE | Melodi `DS_RP_NAVETTES_PRINC` |
| S027 | Recensement 2023, emploi au lieu de travail | INSEE | Melodi `DS_RP_EMPLOI_LT_PRINC` |
| S028 | Naissances domiciliées par commune (état civil) | INSEE | Melodi `DS_ETAT_CIVIL_NAIS_COMMUNES` |
| S029 | Recensement 2023, population active | INSEE | Melodi `DS_RP_EMPLOI_LR_PRINC` |
| S030 | Recensement 2023, ménages et couples | INSEE | Melodi `DS_RP_MENAGES_PRINC` |
| S032 | Recensement 2023, familles (exploitation complémentaire) | INSEE | Melodi `DS_RP_FAMILLE_COMP` |
| S033 | Revenus localisés (Filosofi) | INSEE | Melodi `DS_FILOSOFI_CC` |
| S065 | Recensement 2023, logement | INSEE | Melodi `DS_RP_LOGEMENT_PRINC` |
| S068 | Logements autorisés et commencés, séries annuelles communales (Sitadel) | SDES | API DiDo, extraction filtrée |
| S069 | Statistiques DVF (prix au m² et ventes) | Etalab, d'après la DGFiP | data.gouv.fr |
| S075 | Communes et inventaire SRU | Ministère de la Transition écologique | data.gouv.fr (cp1252) |
| S066 | Logements vacants du parc privé (LOVAC) | Cerema, DGALN | data.gouv.fr |
| S077 | Consommation d'espaces naturels, agricoles et forestiers | Cerema | data.gouv.fr |
| S034 | Foyers allocataires des Caf par prestation, par commune | Cnaf | export data.caf.fr, quatre colonnes |
| S042 | Établissements et effectifs salariés (Flores) | INSEE | Melodi `DS_FLORES_A17` |
| S049 | Créations d'entreprises (SIDE) | INSEE | Melodi `DS_SIDE_CREA_COM` |
| S079 | Sites référencés dans Cartofriches | Cerema | data.gouv.fr, sans colonne de propriétaire |
| S085 | Base permanente des équipements | INSEE | Melodi `DS_BPE` |
| S096 | Accessibilité potentielle localisée aux médecins généralistes | DREES | data.gouv.fr |
| S105 | Annuaire de l'éducation (commune de chaque école) | Éducation nationale | export data.education.gouv.fr |
| S106 | Effectifs d'élèves par école du premier degré | Éducation nationale (DEPP) | export data.education.gouv.fr |
| S111 | Recensement 2023, diplômes et formation | INSEE | Melodi `DS_RP_DIPLOMES_PRINC` |
| S112 | Délinquance enregistrée par la police et la gendarmerie, par commune | Ministère de l'Intérieur (SSMSI) | data.gouv.fr (csv.gz) |
| S116 | Arrêtés de catastrophe naturelle (GASPAR) | Ministère de la Transition écologique | fichier zip, une table lue |
| S117 | Risques majeurs recensés par commune (DDRM, GASPAR) | Ministère de la Transition écologique | même archive que S116, une autre table lue |
| S133 | Consommation annuelle d'électricité et de gaz par commune | Agence ORE | data.gouv.fr (zip) |
| S135 | Registre national des installations de production d'électricité | ODRÉ | export Opendatasoft |
| S148 | Déploiements du haut et très haut débit fixe, par commune | Arcep | data.gouv.fr (couche, table .dbf lue) |
| S151 | Comptes des communes (agrégats) | OFGL | data.ofgl.fr |
| S209 | Subventions DETR, DSIL, DPV, DSID | DGCL | data.gouv.fr |
| S071 | DPE des logements existants (depuis juillet 2021) | ADEME | API data-fair, export paginé de cinq champs |
| S210 | Impôt sur le revenu par collectivité (IRCOM) | DGFiP | data.gouv.fr, un .xls par département |
| S301 à S305 | Répertoire national des élus : municipaux, communautaires, départementaux, députés, sénateurs | Ministère de l'Intérieur | data.gouv.fr ; noms, fonctions et dates seulement |
| S306 | Code officiel géographique 2026 (canton de chaque commune) | INSEE | fichier |
| S307 | Correspondance communes, cantons et circonscriptions législatives | Ministère de l'Intérieur | data.gouv.fr (xlsx) |
| S308 | Municipales 2026, premier tour : inscrits et votants par commune | Ministère de l'Intérieur | data.gouv.fr ; ni liste, ni nuance |
| S309 à S311 | Petites villes de demain, Action cœur de ville, France services | ANCT, Banque des Territoires | data.gouv.fr, export Opendatasoft |
| S312 | Aires d'attraction des villes 2020, communes au 1er janvier 2026 | INSEE | fichier (xlsx, styles ignorés) |
| S313 | Recensement 2023, population par catégorie socioprofessionnelle | INSEE | Melodi `DS_RP_POPULATION_COMP` |
| S314 | Flux domicile - lieu de travail entre communes (recensement 2020) | INSEE | fichier zip |
| S315 | APL aux infirmiers, kinésithérapeutes, chirurgiens-dentistes, sages-femmes | DREES | data.gouv.fr, quatre classeurs |
| S316 | Capacités d'hébergement touristique | INSEE | Melodi `DS_TOUR_CAP` |
| S317 à S319 | Recensement agricole 2020 par commune : orientation dominante, exploitants de 55 ans ou plus, irrigation | ADEME (TACCT), d'après Agreste | data.gouv.fr |
| S320 | Surface agricole utilisée par type de culture et par intercommunalité (recensement agricole 2020) | ADEME (TACCT), d'après Agreste | data.gouv.fr |
| S321 | État écologique des cours d'eau par commune | ADEME (TACCT), d'après les agences de l'eau | data.gouv.fr |
| S322, S323 | Projections de population 2018-2070 (Omphale 2022), départements : trois scénarios, et âges du scénario central | INSEE | insee.fr (xlsx) |
| S324 | Populations légales : municipale, comptée à part, totale | INSEE | Melodi `DS_POPULATIONS_REFERENCE` |
| S325 à S328 | Recensement par IRIS : population par âge, logements, actifs et chômeurs, familles | INSEE | Melodi (`DS_RP_*_IRIS`) |
| S329 | Revenus, pauvreté et niveau de vie par IRIS (Filosofi 2021) | INSEE | insee.fr (zip) |
| S330 | Contours des IRIS de la Côte-d'Or (Contours... IRIS®) | IGN, INSEE | Géoplateforme (WFS) |
| S331 | Immeubles protégés au titre des monuments historiques (base Mérimée) | Ministère de la Culture | data.gouv.fr ; colonnes utiles seulement, aucune personne liée à l'édifice |
| S332 | Musées de France (base Muséofile) | Ministère de la Culture | data.gouv.fr |
| S333, S334 | Municipales 2026, conseillers élus au premier et au second tour : nom, prénom, commune, nuance de la liste | Ministère de l'Intérieur | data.gouv.fr ; ni date de naissance, ni profession |
| S335 | Municipales 2026, listes candidates : libellés des nuances | Ministère de l'Intérieur | data.gouv.fr ; grille des nuances seulement, aucun candidat |
| S336 | Législatives 2024, résultats définitifs du second tour par circonscription | Ministère de l'Intérieur | data.gouv.fr ; nom, prénom et nuance des candidats, voix non chargées |
| S337, S338 | Sénatoriales 2026 : sénateurs élus, libellés des nuances | Ministère de l'Intérieur | data.gouv.fr ; ni date de naissance, ni profession |
| S340 | Occupation du sol des communes (Corine Land Cover, niveau 1) : surfaces artificialisées, agricoles, forêts, zones humides, eau | OFB, d'après Corine Land Cover (AEE, SDES) | Géoplateforme de l'OFB (WFS) ; identifiant d'objet retiré, car tiré à chaque demande |
| S341 | Image principale des monuments historiques et musées de France | Wikidata et Wikimedia Commons | API de Wikidata et de Commons ; licences libres seulement, auteur et licence affichés sous chaque photo, vignettes servies par le site |
| S342 | Groupements de collectivités (BANATIC) : groupements, membres, compétences exercées | Ministère de l'Intérieur (DGCL) | fichier national réduit au département à l'acquisition, avec la table de passage code INSEE - SIREN ; ni le nom du président, ni le téléphone ou le courriel du siège d'un syndicat |
| S343 | Répertoire national des élus : conseillers régionaux | Ministère de l'Intérieur | data.gouv.fr ; noms, fonctions et dates seulement |
| S344 | Annuaire de l'administration : services publics du département | DILA | API de l'annuaire, export filtré ; contacts institutionnels seulement, jamais la personne affectée |
| S345 | Répertoire des représentants d'intérêts : organisations établies dans le département et activités déclarées | HATVP | archive nationale réduite au département ; ni dirigeants, ni collaborateurs, ni travailleurs indépendants |
| S346 | Liste des déclarations publiées des responsables publics | HATVP | fichier hatvp.fr ; lien vers la page de l'élu à la HATVP seulement, ni contenu ni photo |

## Règles appliquées

- **Sept états** d'une donnée (RG17) : valeur, zéro, secret, non diffusé à cette échelle, hors du champ,
  pas encore disponible, sans objet. Un zéro n'est jamais un secret.
- **Secret** du producteur repris tel quel (RG42). Absence dans LOVAC ou Filosofi = secret ; absence dans la BPE,
  dans les fichiers DETR ou dans GASPAR = zéro ; absence de l'inventaire SRU = hors du champ. Délinquance : « ndiff »
  reste « non diffusé », et une somme qui en contient un n'est pas calculée. Absence d'école (effectifs) ou de site
  (Cartofriches) = zéro ; absence dans le fichier de la Cnaf = hors du champ, avec sa raison. Les nombres de foyers de
  la Cnaf sont arrondis à 5 par le producteur.
- **Petits effectifs** (RG16) : dénominateur sous 20, non publié ; sous 100, fiabilité abaissée. Recensement (RG41) :
  « fiable » à partir de 500, « prudence » de 200 à 499, « indicatif » sous 200 ; exploitation complémentaire non
  publiée sous 2 000 habitants.
- **Fiabilité** en trois niveaux (RG22) ; la règle la plus prudente l'emporte.
- **Géographie** au 1er janvier 2026 : les codes anciens sont rattachés par la table de passage (RG01) ; effectifs
  additionnés, valeurs non additives non reconstituées (RG02).
- **Intercommunalités** recalculées à partir des communes : somme, ou rapport des sommes pour un taux (RG10) ; la
  fiche dit sur combien de communes la valeur repose. La population de l'EPCI est la somme de ses communes : le
  fichier `epci.json` du paquet Etalab porte une population d'un millésime antérieur pour 1 246 EPCI sur 1 255.
- **Comparaison** (RG18) : même niveau de grille de densité, même tranche de population, même région ; élargie à
  la France sous 30 communes. Position : « proche », « plus élevée », « plus faible » par rapport à la moitié
  centrale (RG19). Aucun classement publié (RG20).
- **Points signalés** (V-POS) : 10 % les plus élevés ou les plus faibles du groupe, trois au plus par famille, jamais
  pour un indicateur de contexte neutre.
- **Phrases de lecture** sans date écrite en dur : les années viennent de la période réelle des données.
- **Raisons en clair** sous chaque valeur (petit effectif, secret, source pas encore intégrée) ; les codes de règle
  restent dans le code et la documentation, jamais sur la fiche.
- **Anciennes communes** (RG06) : recherchables, elles mènent à leur commune actuelle, qui affiche un bandeau et
  les cite dans son cartouche. Par code (postal ou officiel), seules les communes actuelles répondent.
- **Portrait** : socle fixe de neuf cartes (Spécifications, § 3), puis deux cartes au plus tirées des points
  d'attention. Les indicateurs du socle que le prototype ne calcule pas encore sont « pas encore disponibles ».
- **Groupe de comparaison** : une page par groupe liste ses communes, par ordre alphabétique et sans valeur.
- **Date de mise à jour** (RG23) : date de la dernière acquisition d'un contenu nouveau, lue dans le verrou ; elle
  ne change pas tant que les empreintes ne changent pas, ce qui garde H1.

## Parcours de l'application

- **Accueil** : recherche globale (territoire, thème, indicateur ; touche « / » depuis toute page), trois entrées, thèmes, cartes.
- **Territoire** : la page d'une commune, d'une intercommunalité ou du département s'ouvre sur sa **carte**
  (`SalleDesCartes.svelte`) : les vraies limites du département, sept modes de lecture (touches 1 à 7) et leurs couches,
  calques des limites, des lieux clés du patrimoine et des quartiers. La carte est hiérarchique : un zoom ou les boutons
  « Intercommunalités | Communes » font passer d'un niveau à l'autre, le fil d'Ariane rappelle le rattachement
  (département, intercommunalité, commune) ; sur une commune, son intercommunalité est cernée et les autres sont
  estompées. Le survol se lit dans une fiche rangée sur le côté, jamais sous le pointeur. Un clic ouvre le territoire
  en gardant le mode et la couche ; la caméra glisse d'une échelle à l'autre. Le panneau donne le portrait, la lecture de chaque
  couche (valeur, repère du département, position dans la distribution, définition), les **acteurs** et les lieux.
  L'onglet « Acteurs » se lit par politique publique ou par élus (noms et fonctions, initiales au lieu de photos,
  nuance attribuée par le ministère de l'Intérieur avec son libellé et la couleur de sa famille, `proto/nuances.py` et
  `contrats/nuances.yaml`). Le **profil** situe le territoire parmi
  ceux de son échelle : son identité en quatre traits (sol dominant, premier secteur employeur, orientation agricole,
  densité), puis ce qui le distingue de son groupe de comparaison (valeurs hors de l'intervalle interquartile, chacune
  ouvre sa couche sur la carte) et les communes semblables du département, que la carte peut cerner. Les **enjeux**
  croisent les indicateurs par question (lignes qui s'écartent, puis les autres) et montrent ce que des communes
  semblables ont financé. La molette zoome dans la carte ; le bouton des lieux ou la touche L les cache. Suivent les
  points signalés, les thèmes à approfondir et ce que la fiche ne dit pas, puis une page par thème, la comparaison, et
  les sources avec le texte pour un dossier et l'export.
- **Politiques publiques lues par acteur** (`proto/politiques.py`, `contenus/politiques.yaml`) : pour onze
  politiques (mobilité, eau, déchets, rivières, urbanisme, habitat, économie, social, énergie, éducation, numérique),
  qui est **compétent** (registre des groupements : compétence pivot et compétences liées, couverture du territoire,
  adhésion directe ou par l'intercommunalité, collectivité compétente par défaut quand aucun groupement ne la déclare,
  avec son fondement), qui **décide** (conseil, président et vice-présidents du répertoire des élus, lien vers ses
  déclarations à la HATVP quand une seule page correspond), qui **met en œuvre** (services du groupement, services de
  l'annuaire de l'administration), qui **finance** (ressource prévue par la loi, projets aidés par la DETR et la DSIL
  dont l'intitulé évoque la politique), qui **contrôle** (préfecture, chambre régionale des comptes, comptable public,
  rapport d'activité du groupement), et qui **déclare chercher à peser** (organisations du département inscrites au
  répertoire des représentants d'intérêts, par domaine). Chaque acteur garde ses contacts institutionnels et peut
  montrer son périmètre sur la carte. Ce que les registres ne disent pas (délégation d'un vice-président, opérateur,
  budget voté) attend une pièce locale (`contenus/documents_locaux.yaml` : arrêté de délégation, délibération de
  désignation, organigramme, statuts, procès-verbal, convention, budget, rapport d'activité, marché public), versée à
  la main avec son adresse, jamais extraite automatiquement. Un fichier par territoire (`acteurs/`) et un fichier
  commun, demandés à l'ouverture de l'onglet.
- **Provenance** (`contenus/provenances.yaml`) : chaque source appartient à une famille, statistique publique, donnée
  administrative, déclaration, document local, contribution libre ou règle de droit. Une marque typographique la
  signale devant chaque source citée, sans couleur ajoutée : petites capitales à empattements pour la statistique
  publique, capitales sur fond sourd pour un registre, italique tireté pour une déclaration, filet à gauche pour une
  pièce locale, pointillés pour une contribution libre, paragraphe pour une règle de droit.
- **Lieux clés** (`proto/patrimoine.py`) : monuments historiques et musées de France placés à leurs coordonnées,
  contrôlées contre la commune déclarée (code officiel ou nom, tolérance de 300 m) ; un lieu non placé reste compté,
  sans position. Pictogramme en volume selon le type d'édifice nommé par la notice, jamais une représentation de
  l'édifice ; liste par ordre alphabétique, lien vers la notice de la plateforme POP. Photo principale tirée de
  Wikidata (`proto/photos.py`) quand elle est sous licence libre et que son auteur est nommé : vignette servie par le
  site, aucun appel d'un navigateur à un service tiers. Les photos des notices POP, pour la plupart « diffusion RMN-GP »
  et tous droits réservés, ne sont pas reprises.
- **Thème** : points signalés, chiffres clés, vues détaillées tirées des mêmes fichiers (`proto/approfondissement.py`), à
  l'échelle de la commune, de l'intercommunalité ou du département. Les quinze thèmes ont des données ; certains
  indicateurs restent à venir. Sécurité n'a que des vues détaillées, sans chiffre clé.
- **Indicateurs** : catalogue des 57 indicateurs, fiche de chacun (définition, calcul, écart avec la cible, répartition, valeurs
  par commune par ordre alphabétique, CSV).
- **Cartes** : atlas et explorateur en SVG, sans bibliothèque (`proto/cartographie.py`) : toujours des aplats par classes,
  jamais de cercles ; un effectif est rapporté à la population ou à la surface (taux pour 1 000 habitants, part de la
  surface, par habitant), avec la valeur brute dans la fiche de survol. Chaque mode de lecture a sa rampe de couleur
  (`contenus/cartes.yaml`) ; les écarts au repère gardent la rampe divergente d'Atlas ; les cartes de catégories
  (occupation du sol, orientation agricole, premier secteur employeur) ont trois couleurs au plus. Secret hachuré,
  liste équivalente alphabétique.

Les vues détaillées n'ajoutent aucun indicateur au registre : elles appliquent les mêmes règles (secret repris tel quel,
non-diffusion sous 20 cas, fiabilité selon l'effectif, phrases par modèles, aucune liste classée par valeur).

## Résultats du 6 novembre 2026 (13 sources réelles)

- **H1** : `reproductible: true`, 0 fichier différent sur 1 553. Chaîne verrouillée en 3 min 44 s.
- **H2** (laboratoire, Lighthouse 13.6, profil mobile, serveur sans compression, sept pages) : LCP 1,5 à 1,7 s sur six pages,
  **3,3 s sur l'explorateur de cartes** ; CLS au plus 0,001 ; TBT 240 à 340 ms ; accessibilité 100. INP (vraie fenêtre
  Chrome, processeur ralenti 4 fois, 18 gestes réels, 3 passages) : médiane du pire geste 112 à 176 ms selon le parcours ;
  pire valeur observée 232 ms (saisie de recherche) et 216 ms (choix d'une commune sur la carte), une fois sur trois.
  7 982 pages construites en 3 à 5 min. Premier chargement d'une fiche : 150 Ko compressés, polices comprises.
- **H3** : 201 totaux sur 201 conformes.
- **H4** : 99,8 % à 100 % des communes avec un groupe de 30 ; relecture experte à faire.
- **Tests** : 64.

## Résultats de la première exécution (4 novembre 2026, sans accès aux producteurs)

L'environnement d'écriture n'atteignait que npm, PyPI et GitHub. Seul le référentiel (S001) était donc réel ;
les autres indicateurs sont « pas encore disponibles ».

- **H1** : deux exécutions complètes donnent les mêmes 719 fichiers, même empreinte globale. Durée : 8 s pour
  la France entière (chargement 0,7 s, calcul 6,6 s, publication 0,4 s). À refaire avec toutes les sources.
- **H2** (laboratoire, Lighthouse 13, profil mobile, serveur sans compression) : LCP 2,0 à 2,1 s ; CLS 0 à 0,003 ;
  TBT 10 à 70 ms ; accessibilité 100. Sur des fiches complètes (valeurs synthétiques) : LCP 2,0 à 2,3 s, CLS au plus
  0,039. INP mesuré sur recherche et navigation, processeur ralenti 4 fois : 72 ms au plus. Construction de 720
  pages : 7 à 9 s. Premier chargement d'une fiche : 131 Ko compressés, polices comprises. Restent les mesures de
  terrain.
- **H3** : région Bourgogne-Franche-Comté, 2 802 670 habitants publiés = recalculés. La série 2017 rattachée au
  millésime 2026 et les totaux départementaux seront contrôlés quand S024 sera chargée.
- **H4** : non mesurable sans les sources (aucun indicateur comparable disponible). La relecture des points
  signalés par un expert se fait par écrit, sur 20 communes.
- **Tests** : 31 tests sur sources synthétiques, dont la chaîne complète de bout en bout. Les sources synthétiques
  reprennent la forme supposée des fichiers : elles testent le code, pas les contrats.

## Licence

Code sous EUPL 1.2. Données : licences des producteurs (Licence Ouverte 2.0 pour les sources statistiques citées ;
MIT pour le paquet npm d'Etalab ; ODbL 1.0 pour les contours, attribués sur chaque carte).
