# Inventaire de conservation (conception d'Atlas, version 2)

Pièce du livrable L1 (`08-prompt-version-2.md`, section 5). Elle tient les deux invariants posés par T le 26 novembre
(`ATTENTES.md`, section 3, dernière règle ; `08-prompt-version-2.md`, section 2) :

1. **toutes les sources de données évoquées sont conservées**, chargées ou à charger ;
2. **tous les travaux en cours sont conservés** : ce qui est construit, ce qui attend, les décisions 1 à 62.

Rien n'est retiré. Une source impossible à intégrer est dite, avec sa raison. Ce document ne modifie rien dans
l'application. Il a été établi les 27 et 28 novembre 2026, à partir du seul dépôt.

## 0. Comment lire cet inventaire

### Ce qui a été vérifié, et comment

| Vérification | Résultat | Où |
|---|---|---|
| Contrats | 104 sources, de S001 à S372 | `contrats/sources.yaml` |
| Verrou | 104 entrées, une par contrat, aucune en trop | `contrats/sources.lock.yaml` |
| Fichiers bruts | 104 dossiers, un par contrat | `donnees/brutes/` (non versionné) |
| Entrepôt | 100 tables `brut_Sxxx` ; S001 dans les tables `ref_*` ; S349, S350 et S356 lus comme fichiers (images, plan) | `donnees/entrepot.duckdb` |
| Vérification des contrats | 356 lignes, toutes « ok », pour 93 sources ; aucune ligne pour S313, S316, S324, S325, S326, S327, S328, S341, S357, S371, S372 | `donnees/verification.yaml` (26 nov, 17 h 10) |
| Publication | 104 fiches de source ; 5 675 fichiers, 383 Mo, produits le 26 nov à 20 h 50 | `donnees/sorties/site/` |
| Citation dans les pages | 84 identifiants cités dans des pages de territoire, de thème, d'acteurs ou de cartes ; 20 seulement dans `meta.json` | idem |
| Usage par la chaîne | 101 identifiants lus par un module de `proto/` ; S034 et S308 passent par le registre des indicateurs ; **S306 n'est lu nulle part** | `proto/`, `registres/indicateurs_prototype.yaml` |
| Tests | les 104 identifiants apparaissent dans `tests/` ; 408 tests rapides passés le 27 novembre (25 s) | `python -m pytest -m "not chaine"` |

Le site construit (`site/build/`) date du 16 novembre : il est périmé. « Publiée » veut donc dire ici : présente dans
la publication de la chaîne du 26 novembre, lue par le site en développement. Aucun site n'est déployé.

### Codes des fichiers (colonne « Où évoquée »)

| Code | Fichier |
|---|---|
| C | `contrats/sources.yaml` |
| A | `ATTENTES.md` |
| N | `propositions/sources-et-analyses-par-sous-theme.md` (note des sources, avec l'« État des sources de priorité 1 ») |
| I | `propositions/donnees-par-theme.md` (inventaire du 19 novembre) |
| P | `propositions/preparation-sources/` (fiches S361 à S368) |
| V1 | `propositions/atlas-conception/00` à `07` (surtout `02` et `03`) |
| K | cahier de T, `v2/sources/cahier-conception-systemique.md` (section 15) |
| E1, E2 | `v2/sources/ELEMENTS_1.md`, `ELEMENTS_2.md` |
| S | `propositions/suite-et-anticipation.md` (lots 10 à 12) |
| T | `propositions/carte-tactique.md` (sections 9 et 10) |
| KD | `propositions/kits-documents.md` |

### États d'une source

- **chargée et publiée** : contrat, verrou, table et publication vérifiés (voir ci-dessus). « À valider par T » : contrat
  proposé par le prototype, chargé, en attente de la décision citée.
- **chargée non publiée** : téléchargée et chargée, mais rien n'en sort dans la publication, sauf sa fiche.
- **contrat proposé** : un contrat est rédigé (dans une fiche), rien n'est téléchargé.
- **fiche préparée** : la source est décrite et profilée dans `propositions/preparation-sources/`, sans blocage.
- **bloquée** : ne peut pas être intégrée aujourd'hui ; la raison est dite (licence, accès, personnel, décision).
- **évoquée seulement** : citée dans un document, sans fiche ni contrat.

### Cycles

Les cycles sont ceux de la version 1 (`07-technique-et-feuille-de-route.md`, section 7.8) : **C0b** fondations,
**C1** lire et relier, **C2** analyser et garder, **C3** anticiper, **C4** préparer les arbitrages, **C5** suivre.

- « **(v1)** » : la version 1 le dit. Sa ligne « Données à charger » ne place que neuf familles : BAN, bassins de vie
  et zones d'emploi (C1) ; BPE géolocalisée et FINESS (C2) ; Légifrance et dotations (C3) ; pièces locales (C4) ;
  données internes (C5).
- « **(proposé)** » : la version 1 ne dit rien ; c'est une proposition, **à valider par T**.
- Pour une source déjà chargée, « C0b (parité) » veut dire : reprise sur le nouveau socle de carte, parce que le
  cycle 0 bis exige « Montbard et Dijon identiques à l'onglet Carte actuel » (v1, 7.8). C'est une déduction de la
  version 1, donc une proposition.
- L'arbitrage B3 pré-rempli (`08`, section 4) vaut pour toutes les sources à charger : **l'acquisition continue en
  parallèle** ; aucune interface nouvelle sur l'ancienne carte. La colonne « Cycle » dit donc quand la source
  **apparaît dans l'interface**, pas quand on la télécharge.

### Place proposée

Elle suit le modèle de connaissances de la version 1 (`02-modele-de-connaissances.md`) : **objet** (Territoire,
Équipement, Infrastructure, Service, Zonage, Valeur, Institution, Personne, Mandat, Compétence, Réglementation,
Dispositif, Document stratégique, Politique publique, Projet, Financement, Décision, Événement), **question** de
`contenus/sous-themes.yaml` (27 questions, citées par leur identifiant `theme/question`, par exemple `population/evolution`),
**couche** ou **capacité** (lentille, comparer, temps, analyse spatiale, export, dossier).

## 1. Les 104 sources sous contrat

Toutes sont **chargées**. Toutes ont une fiche publiée dans « Sources et méthode ». La colonne « Où évoquée »
commence toujours par C. Les sources S356 à S372 sont des propositions du prototype, chargées et publiées, **à valider
par T** (décision citée).

| Id | Source | Producteur | État | Où évoquée | Place proposée dans Atlas | Cycle |
|---|---|---|---|---|---|---|
| S001 | Référentiel géographique (COG 2026, EPCI, populations de référence) | INSEE, DGCL ; paquet Etalab | chargée et publiée | C, I, P, V1 | Territoire (référentiel, table de passage de 36 961 codes, dont 1 992 anciens codes) · toutes les questions · sélecteur, fil d'Ariane | C0b (v1 : « identifiants et contrats d'abord ») |
| S002 | Contours des communes 2026 (100 m) | data.gouv.fr, d'après Admin Express (IGN) ; ODbL | chargée et publiée (fond de carte ; identifiant cité seulement dans `meta.json`) | C, I, V1 | Territoire (géométrie) · tuiles des communes | C0b (v1 : tuiles PMTiles) |
| S015 | Grille communale de densité à 7 niveaux | INSEE | chargée et publiée | C, I | Territoire (attribut) · groupes de semblables · comparer | C0b (parité) |
| S023 | Recensement 2023, population par sexe et âge (POP1) | INSEE | chargée et publiée | C, N, I | Valeur · `population/evolution`, `population/ages` · aplats, répartitions | C0b (parité) |
| S024 | Populations municipales, 1968 à 2023 | INSEE | chargée et publiée | C, N, I | Valeur (série) · `population/evolution` · aplat, temps | C0b (parité) |
| S025 | Série historique du recensement (naissances et décès entre deux recensements) | INSEE | chargée et publiée | C, A, N, I, P | Valeur · `population/evolution` | C0b (parité) |
| S026 | Recensement 2023, déplacements domicile-travail | INSEE | chargée et publiée | C, N, I | Valeur · `economie/navettes`, `services/deplacements` | C0b (parité) |
| S027 | Recensement 2023, emploi au lieu de travail | INSEE | chargée et publiée | C, N, I | Valeur · `economie/emploi` · jauge du bandeau (concentration d'emploi) | C0b (parité) |
| S028 | Naissances domiciliées | INSEE | chargée et publiée | C, A, N, I, P | Valeur · `population/evolution` ; piste « élèves et naissances » (`cohesion/formation`) | C0b (parité) ; piste au C1 (proposé) |
| S029 | Recensement 2023, population active | INSEE | chargée et publiée | C, N, I | Valeur · `economie/navettes` | C0b (parité) |
| S030 | Recensement 2023, ménages et couples | INSEE | chargée et publiée | C, N, I | Valeur · `population/menages` | C0b (parité) |
| S032 | Recensement 2023, familles | INSEE | chargée et publiée | C, N, I | Valeur · `population/menages` | C0b (parité) |
| S033 | Revenus localisés (Filosofi), commune | INSEE | chargée et publiée | C, A, N, I, P | Valeur · `cohesion/revenus` · jauge (taux de pauvreté) | C0b (parité) |
| S034 | Foyers allocataires des Caf par prestation | Cnaf | chargée et publiée (par le registre des indicateurs) | C, N, I | Valeur · `population/ages`, `cohesion/revenus`, `logement/acces` · kit ABS | C0b (parité) |
| S042 | Établissements et effectifs salariés (Flores), 17 secteurs | INSEE | chargée et publiée | C, N, I | Valeur · `economie/emploi` | C0b (parité) |
| S049 | Créations d'entreprises (SIDE) | INSEE | chargée et publiée | C, N, I | Valeur · `economie/entreprises` | C0b (parité) |
| S065 | Recensement 2023, logement | INSEE | chargée et publiée | C, N, I | Valeur · `logement/parc`, `population/menages` | C0b (parité) |
| S066 | Logements vacants du parc privé (LOVAC) | Cerema, DGALN | chargée et publiée | C, N, I | Valeur · `logement/parc` · jauge (vacance) ; piste « vacance qui dure » construite à la commune | C0b (parité) ; à l'IRIS au C1 (proposé) |
| S068 | Logements autorisés et commencés (Sitadel, séries communales) | SDES | chargée et publiée | C, N, I | Valeur · `logement/construction` | C0b (parité) |
| S069 | Statistiques DVF (ventes et prix par commune) | Etalab, d'après la DGFiP | chargée et publiée | C, N, I, P, V1 | Valeur · `logement/acces` | C0b (parité) |
| S071 | Diagnostics de performance énergétique (DPE) | ADEME | chargée et publiée | C, N, I, P | Valeur · `logement/energie` (étiquettes F et G) | C0b (parité) |
| S075 | Communes et inventaire SRU | Ministère de la Transition écologique | chargée et publiée | C, N, I, P | Valeur, Dispositif · `logement/acces` | C0b (parité) |
| S077 | Consommation d'espaces naturels, agricoles et forestiers | Cerema | chargée et publiée | C, N, I, P, V1 | Valeur · `environnement/foncier`, `logement/construction` · jauge ; kit artificialisation | C0b (parité) |
| S079 | Sites de Cartofriches | Cerema | chargée et publiée (comptes par commune ; positions non posées sur la carte, T) | C, N, I, P | Zonage ou lieu · `environnement/foncier` | C0b (parité) ; positions au C2 (proposé) |
| S085 | Base permanente des équipements 2025 (nombres par commune) | INSEE | chargée et publiée | C, N, I, P, V1 | Équipement (compté) · `population/ages`, `services/soins`, `services/proximite` | C0b (parité) ; version géolocalisée au C2 (v1), voir 2.2 |
| S096 | Accessibilité potentielle localisée (APL) aux généralistes | DREES | chargée et publiée | C, N, I, P, V1 | Valeur · `services/soins` · jauge | C0b (parité) |
| S105 | Annuaire de l'éducation | Éducation nationale | chargée et publiée | C, N, I, V1 | Équipement (UAI) · `cohesion/formation`, `services/proximite` | C0b (parité) |
| S106 | Effectifs d'élèves par école | DEPP | chargée et publiée | C, N, I, V1 | Valeur, Équipement · `cohesion/formation` | C0b (parité) |
| S111 | Recensement 2023, diplômes et formation | INSEE | chargée et publiée | C, N, I | Valeur · `cohesion/formation` | C0b (parité) |
| S112 | Délinquance enregistrée par commune | SSMSI | chargée et publiée | C, N, I | Valeur · `cohesion/droit` · flèches de hausse et de baisse | C0b (parité) |
| S116 | Arrêtés de catastrophe naturelle (GASPAR) | Ministère de la Transition écologique (Géorisques) | chargée et publiée | C, N, I, V1 | Événement · `environnement/risques` | C0b (parité) ; « ce qui a changé » au C3 (v1) |
| S117 | Risques majeurs par commune (GASPAR, DDRM) | idem | chargée et publiée | C, N, I, V1 | Zonage (à la commune) · `environnement/risques` · kit risques | C0b (parité) |
| S133 | Consommation d'électricité et de gaz par commune | Agence ORE | chargée et publiée | C, N, I | Valeur · `environnement/energie`, `logement/energie` | C0b (parité) |
| S135 | Registre des installations de production d'électricité | ODRÉ (RTE, Enedis…) | chargée et publiée | C, N, I | Équipement, Valeur · `environnement/energie` | C0b (parité) |
| S148 | Haut et très haut débit fixe | Arcep | chargée et publiée | C, N, I, V1 | Valeur · `services/proximite` | C0b (parité) |
| S151 | Comptes des communes (OFGL) | OFGL, DGCL, DGFiP | chargée et publiée | C, N, I, P, V1 | Financement · `institutions/finances` · jauge (épargne brute) ; kit ROB | C0b (parité) |
| S209 | Projets aidés (DETR, DSIL, DPV, DSID) | DGCL | chargée et publiée | C, N, I, P, V1, S | Projet, Financement (relation « argent ») · `institutions/etat` · kit subvention | C0b (parité) ; relations au C1 (proposé) |
| S210 | Impôt sur le revenu par collectivité (IRCOM) | DGFiP | chargée et publiée | C, N, I, P, V1 | Valeur · `cohesion/revenus` | C0b (parité) |
| S301 | Répertoire national des élus, conseillers municipaux | Ministère de l'Intérieur | chargée et publiée | C, N, I, V1 | Personne, Mandat · `institutions/democratie` · fenêtre Acteurs, organigramme | C0b (parité) ; fiche d'objet au C1 (v1) |
| S302 | Répertoire national des élus, conseillers communautaires | idem | chargée et publiée | C, N, I, V1 | Personne, Mandat (délégués de la commune, décision 31) | C0b (parité) ; C1 (v1) |
| S303 | Répertoire national des élus, conseillers départementaux | idem | chargée et publiée | C, N, I, V1 | Personne, Mandat | C0b (parité) ; C1 (v1) |
| S304 | Répertoire national des élus, députés | idem | chargée et publiée | C, N, I, V1 | Personne, Mandat | C0b (parité) ; C1 (v1) |
| S305 | Répertoire national des élus, sénateurs | idem | chargée et publiée (page du département ; identifiant cité seulement dans `meta.json`) | C, N, I, V1 | Personne, Mandat · décision 12 (répertoire ou résultats de 2026) | C0b (parité) ; C1 (v1) |
| S306 | Code officiel géographique 2026, communes et leur canton | INSEE | **chargée non publiée** : seule sa fiche de source est publiée ; aucun module ni registre ne la lit (les cantons viennent de S307) | C, I | Territoire (canton) · à rattacher au référentiel, ou à garder comme contrôle de S307 (proposé) | C0b (proposé : décider si la chaîne la lit) |
| S307 | Correspondance communes, cantons, circonscriptions | Ministère de l'Intérieur | chargée et publiée (élus du canton et de la circonscription) | C, I | Territoire (canton, circonscription) · calque de périmètre | C0b (parité) ; calques au C1 (proposé, v1 4.4 sans cycle) |
| S308 | Municipales 2026, participation au premier tour | idem | chargée et publiée (par le registre des indicateurs) | C, N, I | Valeur · `institutions/democratie` | C0b (parité) |
| S309 | Petites villes de demain | ANCT | chargée et publiée | C, N, I, V1 | Dispositif · `institutions/etat`, `economie/entreprises` · parcours 6.10 | C0b (parité) ; « ce qui a changé depuis » au C3 (v1) |
| S310 | Action cœur de ville | Caisse des Dépôts, d'après l'ANCT | chargée et publiée (identifiant cité seulement dans `meta.json`) | C, N, I | Dispositif · `institutions/etat` | C0b (parité) |
| S311 | France services | ANCT | chargée et publiée (identifiant cité seulement dans `meta.json`) | C, N, I, V1 | Service · `cohesion/droit`, `services/proximite`, `institutions/etat` | C0b (parité) ; distances au C2 (v1, parcours 6.2) |
| S312 | Aires d'attraction des villes 2020 | INSEE | chargée et publiée | C, I, V1 | Territoire (fonctionnel) · calque de périmètre ; groupes de semblables | C0b (parité) |
| S313 | Recensement 2023, catégories socioprofessionnelles | INSEE | chargée et publiée | C, N, I | Valeur · `economie/emploi` | C0b (parité) |
| S314 | Flux domicile-travail entre communes | INSEE | chargée et publiée | C, N, I, P, V1 | Valeur (origine-destination) · `economie/navettes` | C0b (parité) ; flux au C2 (v1 : « réutilise flux ») |
| S315 | APL aux infirmiers, kinésithérapeutes, dentistes, sages-femmes | DREES | chargée et publiée | C, N, I, P, V1 | Valeur · `services/soins` | C0b (parité) |
| S316 | Capacités d'hébergement touristique | INSEE | chargée et publiée | C, I | Valeur · `economie/emploi` (vue économie, planche « activité économique ») | C0b (parité) |
| S317 | Orientation technico-économique des communes (OTEX 2020) | ADEME (TACCT), d'après Agreste | chargée et publiée | C, N, I | Valeur (catégorie) · `economie/agriculture` · couche « orientation agricole » | C0b (parité) |
| S318 | Chefs d'exploitation de 55 ans ou plus | idem | chargée et publiée (identifiant cité seulement dans `meta.json`) | C, N, I | Valeur · `economie/agriculture` (piste « reprises à venir ») | C0b (parité) |
| S319 | Surface agricole irriguée | idem | chargée et publiée (idem) | C, N, I | Valeur · `economie/agriculture` | C0b (parité) |
| S320 | Surface agricole et exploitations par culture (intercommunalité) | idem | chargée et publiée | C, N, I | Valeur · `economie/agriculture` | C0b (parité) |
| S321 | État écologique des cours d'eau | ADEME (TACCT), d'après les agences de l'eau | chargée et publiée | C, N, I | Valeur · `environnement/eau` | C0b (parité) |
| S322 | Projections de population 2018-2070 (Omphale), départements et régions | INSEE | chargée et publiée | C, N, I, V1, S | Valeur (projection) · `population/evolution` (département) | C0b (parité) ; C3 (v1 : projections) |
| S323 | Projections par sexe et âge (Omphale) | INSEE | chargée et publiée | C, N, I, V1, S | Valeur (projection) · `population/ages` | C0b (parité) ; C3 (v1) |
| S324 | Populations légales | INSEE | chargée et publiée | C, N, I, S | Valeur · seuils légaux (registre des obligations) | C0b (parité) ; simulation de seuils au C3 (v1) |
| S325 | Population par âge, à l'IRIS | INSEE | chargée et publiée | C, N, I, V1 | Territoire (IRIS), Valeur · `population/ages` | C1 (v1 : zoom sémantique jusqu'à l'IRIS) |
| S326 | Logements, à l'IRIS | INSEE | chargée et publiée (vue « quartiers » ; identifiant cité seulement dans `meta.json`) | C, N, I, V1 | Territoire (IRIS), Valeur · `logement/parc` | C1 (v1) |
| S327 | Actifs et chômage, à l'IRIS | INSEE | chargée et publiée (idem) | C, I, V1 | Territoire (IRIS), Valeur · `economie/emploi` | C1 (v1) |
| S328 | Familles, à l'IRIS | INSEE | chargée et publiée (idem) | C, N, I, V1 | Territoire (IRIS), Valeur · `population/menages` | C1 (v1) |
| S329 | Revenus et pauvreté par IRIS (Filosofi 2021) | INSEE | chargée et publiée (idem) | C, N, I, V1 | Territoire (IRIS), Valeur · `cohesion/revenus` | C1 (v1) |
| S330 | Contours des IRIS de la Côte-d'Or | IGN, INSEE | chargée et publiée | C, I, V1 | Territoire (IRIS, géométrie) · tuiles des IRIS | C1 (v1) |
| S331 | Monuments historiques (Mérimée) | Ministère de la Culture | chargée et publiée | C, N, I, V1 | Équipement (lieu, maquette isométrique) · `environnement/patrimoine` | C0b (parité) |
| S332 | Musées de France (Muséofile) | Ministère de la Culture | chargée et publiée | C, N, I, V1 | Équipement (lieu) · `environnement/patrimoine` | C0b (parité) |
| S333 | Municipales 2026, élus au premier tour | Ministère de l'Intérieur | chargée et publiée (nuances ; identifiant cité seulement dans `meta.json`) | C, N, I, V1 | Personne, nuance du conseil · `institutions/democratie` (décision 10) | C0b (parité) |
| S334 | Municipales 2026, élus au second tour | idem | chargée et publiée (idem) | C, N, I, V1 | idem | C0b (parité) |
| S335 | Municipales 2026, listes du premier tour (libellés des nuances) | idem | chargée et publiée (idem) | C, N, I, V1 | Nuance (libellés officiels) | C0b (parité) |
| S336 | Législatives 2024, second tour par circonscription | idem | chargée et publiée (idem) | C, N, I, V1 | Personne, nuance des députés (décision 11 : vote par commune, voir 2.5) | C0b (parité) |
| S337 | Sénatoriales 2026, sénateurs élus | idem | chargée et publiée (idem) | C, N, I, V1 | Personne, nuance (décision 12) | C0b (parité) |
| S338 | Sénatoriales 2026, candidatures (libellés des nuances) | idem | chargée et publiée (idem) | C, N, I, V1 | Nuance | C0b (parité) |
| S340 | Occupation du sol par commune (CORINE 2018, niveau 1) | OFB, d'après CORINE | chargée et publiée (couche « sol dominant » ; identifiant cité seulement dans `meta.json`) | C, N, I | Valeur (catégorie) · `environnement/foncier`, `economie/agriculture` | C0b (parité) |
| S341 | Image principale des monuments et musées (Wikidata, Commons) | contributeurs de Wikidata et Wikimedia Commons | chargée et publiée (779 photos créditées ; 2 photos de sièges) | C, N, I | Équipement (vignette photo) · `environnement/patrimoine` ; fiche d'institution | C0b (parité) |
| S342 | Groupements, adhésions et compétences (BANATIC) | DGCL | chargée et publiée | C, N, I, V1 | Institution, Compétence, relations « gouvernance » et « compétence » · lentille compétences | C0b (parité) ; C1 (v1 : lentille et chaînes vérifiables) |
| S343 | Répertoire national des élus, conseillers régionaux | Ministère de l'Intérieur | chargée et publiée | C, N, I, V1 | Personne, Mandat | C0b (parité) ; C1 (v1) |
| S344 | Annuaire de l'administration (Service-public.fr) | DILA | chargée et publiée (1 033 organismes posés par thème) | C, N, I, V1, T | Institution, Service · lieux du thème, fenêtre Acteurs | C0b (parité) ; fiche d'objet au C1 (v1) |
| S345 | Représentants d'intérêts établis dans le département | HATVP | chargée et publiée | C, N, I, V1 | Institution · rangée « professions et représentants » de la fenêtre Acteurs | C0b (parité) |
| S346 | Liste des déclarations publiées | HATVP | chargée et publiée (lien dans « Qui décide » ; identifiant cité seulement dans `meta.json`) | C, N, I, V1 | Personne (lien vers la déclaration) | C0b (parité) |
| S347 | Répertoire SIRENE, établissements du département | INSEE | chargée et publiée (14 602 employeurs posés ; ouvertures et fermetures, décision 60) | C, A, N, I, V1, T | Institution, lieu · `economie/emploi`, `economie/entreprises` | C0b (parité) ; à l'échelle nationale, base de l'atelier au C2 (v1, 7.4) |
| S348 | Répertoire national des associations (Waldec) | Ministère de l'Intérieur | chargée et publiée | C, N, I, V1 | Institution · `cohesion/droit` | C0b (parité) |
| S349 | Estompage du relief (BD ALTI), image de la Côte-d'Or | IGN | chargée et publiée (calque) | C, I | Calque du fond | C0b (parité) |
| S350 | CORINE Land Cover, image de la Côte-d'Or | Copernicus ; ministère de la Transition écologique | chargée et publiée (calque) | C, N, I | Calque du fond · `environnement/foncier` (familles, décision 32) | C0b (parité) |
| S351 | Filosofi carroyé à 200 m, carreaux du département | INSEE | chargée et publiée (calque « habitants au carreau ») | C, N, I, V1 | Territoire (carreau), Valeur · `cohesion/revenus` (seuils, décision 32) | C1 (v1 : carreaux) ; populations concernées au C2 (v1) |
| S352 | Commande publique consolidée (DECP, decp.info) | acheteurs publics ; consolidation Colmo | chargée et publiée (décisions 22, 33 à 35) | C, N, I, V1 | Projet, relation « contrat » (titulaires) · `economie/emploi`, `institutions/etat` | C0b (parité) ; relations contractuelles au C1 (proposé) |
| S353 | Balances comptables nature-fonction | DGFiP | chargée et publiée (décisions 37 et 38) | C, N, I, P, V1 | Financement (dépenses par fonction) · chaîne d'acteurs ; piste « ce que coûte chaque politique » | C0b (parité) ; piste au C1 (proposé) |
| S354 | Taux du versement mobilité | Urssaf ; **ODbL** | chargée et publiée (décision 39) | C, N, I, V1 | Financement · `services/deplacements` | C0b (parité) |
| S355 | Horaires des transports publics (GTFS) | réseaux, via transport.data.gouv.fr ; Licence Ouverte et **ODbL** (SNCF) | chargée et publiée (36 gares, arrêts et lignes ; décision 40) | C, N, I, V1, T | Infrastructure (arrêts, lignes), Institution (transporteur) · `services/deplacements` ; piste « offre réelle » | C0b (parité) ; piste au C1 (proposé) |
| S356 | BD TOPO : routes, voies ferrées, eau, zones, quartiers et lieux-dits | IGN | chargée et publiée, à valider par T (décisions 45 et 46) | C, A, N, I, V1 | Infrastructure, Zonage · plan sous la commune | C0b (v1 : fond BD TOPO en tuiles ou Plan IGN) |
| S357 | Armoiries des communes (Wikidata, Commons) | contributeurs de Wikidata et Commons | chargée et publiée, à valider par T (décision 51 ; 440 blasons) | C, A | Territoire (vignette) · fenêtre Acteurs | C0b (parité) |
| S358 | Établissements employeurs et salariés du privé, par activité | Urssaf ; **ODbL** | chargée et publiée, à valider par T (décision 50) | C, A, N, P | Valeur (série) · `economie/emploi` · écarts par secteur, aplat d'évolution | C0b (parité) |
| S359 | Inscrits à France Travail (catégories A, B, C) | Dares, France Travail | chargée et publiée, à valider par T (décision 52) | C, A, N | Valeur (série) · `economie/emploi`, `cohesion/revenus` | C0b (parité) |
| S360 | Logements des bailleurs sociaux (RPLS) | SDES | chargée et publiée, à valider par T (décision 53) | C, A, N, P | Valeur · `logement/acces`, `logement/energie` | C0b (parité) |
| S363 | Taux votés de la fiscalité directe locale (forme A) | DGFiP | chargée et publiée, à valider par T (décision 57) | C, A, N, P, V1 | Financement · `institutions/fiscalite` · trois couches ; kit ROB. Formes B, C et CFE : section 2.4 | C0b (parité) |
| S367 | Décès domiciliés par commune et par année | INSEE | chargée et publiée, à valider par T (décision 54) | C, A, N, P | Valeur (série) · `population/evolution` · barres annuelles | C0b (parité) |
| S368 | Migrations résidentielles, principaux indicateurs (partie A) | INSEE | chargée et publiée, à valider par T (décision 56) | C, A, N, P | Valeur · `population/arrivees`. Parties B et C : section 2.4 | C0b (parité) |
| S369 | Comptes des groupements à fiscalité propre (OFGL) | OFGL, DGCL, DGFiP | chargée et publiée, à valider par T (décision 59 ; pas encore de couche) | C, A, N, V1 | Financement · `institutions/finances` · fiche « Ses moyens », tableau des moyens | C0b (parité) ; couche au C1 (proposé) |
| S370 | Comptes des départements (OFGL) | idem | chargée et publiée, à valider par T (décision 59 ; seul le département pilote) | C, A, N, V1 | Financement · `institutions/finances` | C0b (parité) |
| S371 | Salariés selon la sphère de l'économie (Flores) | INSEE | chargée et publiée, à valider par T (décision 61) | C, A | Valeur · `economie/emploi` · couche « sphère présentielle » | C0b (parité) |
| S372 | Procédures collectives (BODACC), département | DILA, d'après les greffes | chargée et publiée, à valider par T (décisions 23 et 61 ; comptes sans nom) | C, A, N | Événement (compté) · `economie/entreprises` | C0b (parité) ; « ce qui a changé » au C3 (v1) |

Les identifiants S361, S362, S364, S365 et S366 n'ont pas de contrat : ce sont des fiches (section 2.4).

## 2. Les sources hors contrat

Elles sont numérotées HC01 à HC126 (« hors contrat »). Jusqu'au 28 novembre, elles l'étaient H01 à H126, ce qui
recoupait les hypothèses H1 à H14 (`referentiel-commun.md`, « Familles de codes »).

Aucune n'est téléchargée, sauf mention. « p1 », « p2 », « p3 » : priorité donnée par la note des sources (N) ou, à
défaut, par l'inventaire du 19 novembre (I) ; 1 change la réponse, 2 l'approfondit, 3 est utile mais coûteuse. « Palier »
renvoie à l'ordre de la note (section « Ordre proposé ») ; « aucun palier » : la note ne la range nulle part. Les
producteurs, noms exacts et licences de ces sources **n'ont pas été vérifiés sur un fichier**, sauf dans les fiches (P).

### 2.1 Les familles du cahier de T, et où elles vont

Le cahier (section 15) nomme dix-huit familles. Plusieurs regroupent des sources déjà sous contrat : elles ne sont pas
répétées. Les doublons sont regroupés ici.

| Famille du cahier | Sous contrat (section 1) | Hors contrat (section 2.2) |
|---|---|---|
| INSEE | S001, S015, S023 à S033, S042, S049, S065, S085, S111, S306, S312 à S316, S322 à S330, S351, S367, S368, S371 | HC08, HC09, HC38, HC47, HC51, HC52, HC54, HC66, S368-B, S368-C |
| IGN | S002 (Admin Express), S330, S349, S356 | HC02, HC04, HC06, HC07, HC22 |
| BAN | — | HC01 |
| BANATIC | S342 | — |
| SIRENE | S347 (et S049) | HC62 |
| Base permanente des équipements | S085 | HC25, HC26 |
| DGCL | S209 | S364, HC116 |
| DGFiP | S069 (DVF, par Etalab), S210, S353, S363 | S363-B, S363-C, S363-CFE, HC05 (avec Etalab), HC74, HC106, HC107, HC108 |
| OFGL | S151, S369, S370 | S363-B, S364, HC105 |
| Répertoire national des élus | S301 à S305, S343 | HC120 |
| data.gouv.fr | plateforme, pas une source : 41 contrats en mode `datagouv` | — |
| Géorisques | S116, S117 (base GASPAR) | HC14, HC15, HC16 |
| Géoportail de l'urbanisme | — | HC13 |
| DVF | S069 (statistiques communales) | HC74 |
| transport.data.gouv.fr | S355 | HC75 à HC78, HC80 |
| OpenStreetMap | — | HC12 |
| Légifrance | — (articles saisis à la main) | HC96 |
| Portails open data locaux | — | HC97 à HC100 |

La version 1 (`03`, dernière ligne du tableau 3.2) ajoutait « CAF, APL de la DREES, Cerema, ADEME, éducation (UAI),
Mérimée, BODACC, marchés publics, RPLS » : ce sont S034, S096 et S315, S066, S077 et S079, S071, S105, S331, S372, S352
et S360, tous chargés ; seul FINESS (HC24) ne l'est pas.

### 2.2 Les sources à charger, une par une

#### Référentiels, géographie, zonages

| Id | Source | Producteur | État | Où évoquée | Place proposée dans Atlas | Cycle |
|---|---|---|---|---|---|---|
| HC01 | Base adresse nationale (BAN) | IGN, Etalab | évoquée seulement (p1 dans I) | K, V1, I, T | Géocodage des lieux sans coordonnées ; recherche d'adresse (parcours 6.7) ; clé d'interopérabilité | C1 (v1) |
| HC02 | Services de la Géoplateforme : géocodage, isochrones, tuiles vectorielles du Plan IGN | IGN | évoquée seulement ; vérifié par `recherches/verifications-geographiques.md` : fonds sans clé ni limite de débit, isochrones à 5 par seconde ; à mesurer sur la Côte-d'Or (essai G3) | V1 (03, 05, 07), 08 | Fond de carte ; analyse spatiale (isochrones) | fond au C0b (v1, 7.3) ; isochrones au C2 (v1) |
| HC03 | Référentiel national des bâtiments (RNB) | IGN et partenaires ; existence confirmée, Licence Ouverte 2.0 (`recherches/verifications-geographiques.md`) | évoquée seulement ; couverture de la Côte-d'Or à mesurer (essai G10) | V1, 08 | Infrastructure (identifiant de bâtiment, relie BD TOPO, DPE, cadastre) | C2 (proposé) |
| HC04 | BD TOPO, bâtiments (usage, hauteur, date) ; bâtiments en volume | IGN | évoquée seulement (`ATTENTES`, section 5, point 12) | A, I, V1 (4.5, 5.5) | Infrastructure (bâti) · palier des rues ; relief du bâti au plus fort zoom seulement | « plus tard » (v1, 5.5) ; après le C2 (proposé) |
| HC05 | Plan cadastral | DGFiP, Etalab | évoquée seulement (lot F de la carte tactique) | V1, I, T, A | Territoire (parcelle) · parcours 6.7 | C2 (proposé) |
| HC06 | Occupation du sol à grande échelle (OCS GE) | IGN | évoquée seulement (p1, aucun palier) | N, I, KD | Zonage, Valeur · `environnement/foncier`, `logement/construction` ; kit artificialisation | C2 (proposé) |
| HC07 | Photographies aériennes (BD ORTHO) | IGN | évoquée seulement (p3) | I | Calque du fond | C2 (proposé) |
| HC08 | Bassins de vie | INSEE | évoquée seulement | V1 (02, 4.4, 7.8) | Territoire (fonctionnel), calque de périmètre | C1 (v1) |
| HC09 | Zones d'emploi 2020 | INSEE | évoquée seulement (p1, aucun palier) | V1, N, I | Territoire (fonctionnel) · `economie/navettes` | C1 (v1) |
| HC10 | Secteurs scolaires, secteurs de recrutement des collèges | conseil départemental | évoquée seulement (p2) | V1 (4.4), N, I | Territoire (secteur), calque · `cohesion/formation` | C1 (proposé) |
| HC11 | Bureaux de vote et leurs périmètres | INSEE, communes | évoquée seulement (p3) | I | Territoire (bureau) · `institutions/democratie` ; jamais croisé avec la socio-économie (règle de T) | C2 (proposé) |
| HC12 | OpenStreetMap (commerces, chemins, équipements absents ailleurs) | contributeurs ; ODbL | évoquée seulement ; à arbitrer : l'ODbL impose le partage à l'identique d'une base dérivée | K, V1, I, E1 (« commerces et services ») | Équipement | aucun avant l'arbitrage de T (proposé) |
| HC13 | Géoportail de l'urbanisme : zones des PLU, servitudes, SCoT | IGN, standard CNIG | évoquée seulement (lot D ; p1, palier 4) | K, V1, N, I, T, KD | Zonage, Document stratégique · `logement/construction`, `environnement/foncier` ; kit PLU ; parcours 6.7 | C2 (proposé) |
| HC14 | Géorisques, zonages : prévention des risques, zones inondables, installations classées (Seveso), cartographie des aléas | Ministère de la Transition écologique | évoquée seulement (lot D ; p1, palier 4) | K, V1, N, I, T, KD | Zonage, Équipement · `environnement/risques` ; kit risques | C2 (proposé) |
| HC15 | Retrait-gonflement des argiles, cavités | BRGM, Géorisques | évoquée seulement (p2) | V1, N, I | Zonage · `environnement/risques` | C2 (proposé) |
| HC16 | Anciens sites industriels, secteurs d'information sur les sols (CASIAS) | Géorisques | évoquée seulement (p2) | I | Zonage · `environnement/risques` | C2 (proposé) |
| HC17 | Potentiel radon | IRSN | évoquée seulement (p3) | I | Valeur · `environnement/risques` | C1 (proposé) |
| HC18 | Zones naturelles : ZNIEFF, Natura 2000, réserves, arrêtés de biotope (INPN) | OFB, Muséum | évoquée seulement (p1, aucun palier) | V1 (02), N, I, T | Zonage · `environnement/patrimoine` | C2 (proposé) |
| HC19 | Abords des monuments, sites patrimoniaux remarquables, sites classés et inscrits (Atlas des patrimoines) | Culture, DREAL | évoquée seulement (p1, aucun palier) | N, I, T | Zonage · `environnement/patrimoine` ; avis de l'architecte des Bâtiments de France | C2 (proposé) |
| HC20 | Trame verte et bleue | région (SRADDET) | évoquée seulement (p2) | I | Zonage · `environnement/patrimoine` | C2 (proposé) |
| HC21 | Climats du vignoble de Bourgogne (patrimoine mondial) | UNESCO, Culture | évoquée seulement (p2) | I | Zonage · `environnement/patrimoine` | C2 (proposé) |
| HC22 | Haies | IGN | évoquée seulement (p3) | I | Infrastructure (linéaire) | C2 (proposé) |
| HC23 | Forêts publiques et leurs aménagements | ONF | évoquée seulement (p3) | I | Zonage · `economie/agriculture` | C2 (proposé) |

#### Équipements, services, santé, social

| Id | Source | Producteur | État | Où évoquée | Place proposée dans Atlas | Cycle |
|---|---|---|---|---|---|---|
| HC24 | FINESS : établissements sanitaires, sociaux et médico-sociaux, avec capacités | Ministère de la Santé (DREES) | évoquée seulement (p1, palier 4) | V1, N, I | Équipement · `population/ages`, `services/soins` ; parcours 6.1 et 6.3 | C2 (v1) |
| HC25 | Base permanente des équipements géolocalisée | INSEE | évoquée seulement (p1, palier 4) ; fichier au point confirmé (`recherches/verifications-geographiques.md`) ; qualité des positions à mesurer (essai G12) | K, V1, N, I, A | Équipement (point) · `services/proximite` ; distances | C2 (v1) |
| HC26 | Base permanente des équipements, édition précédente | INSEE | évoquée seulement (piste « ce qui a fermé ») | N | Équipement · « ce qui a changé » | C3 (proposé) |
| HC27 | Équipements sportifs (recensement) | Ministère des Sports | évoquée seulement (p2) | N, I, E1 | Équipement · `services/proximite` | C2 (proposé) |
| HC28 | Lieux culturels (base Basilic) | Ministère de la Culture | évoquée seulement (p2) | N, I, E1 | Équipement · `services/proximite` | C2 (proposé) |
| HC29 | Couverture mobile | Arcep | évoquée seulement (p2) | N, I | Valeur · `services/proximite` | C1 (proposé) |
| HC30 | Raccordement à la fibre, à l'immeuble | Arcep | évoquée seulement (p3) | I | Valeur · `services/proximite` | C2 (proposé) |
| HC31 | Centres de secours | SDIS | évoquée seulement (p2) | N, I | Équipement · `environnement/risques` | C2 (proposé) |
| HC32 | Temps d'accès aux urgences et aux maternités | DREES | évoquée seulement (p2) | I | Valeur · `services/soins` | C1 (proposé) |
| HC33 | Zonage des agences régionales de santé (zones d'intervention prioritaire) | ARS | évoquée seulement (p1, aucun palier) | N, I | Zonage, Dispositif · `services/soins` | C1 (proposé) |
| HC34 | Espaces conseil France Rénov', communes en opération programmée, parc privé à occupation modeste (trois jeux de l'Anah) | Anah | évoquée seulement ; repérés dans la fiche S365, non téléchargés, colonnes non vérifiées | I, P | Service, Dispositif · `logement/energie`, `logement/parc` | C1 (proposé) |
| HC35 | Organismes de formation (Qualiopi), centres de formation d'apprentis | Ministère du Travail | évoquée seulement (p2) | N, I | Équipement · `cohesion/formation` | C2 (proposé) |
| HC36 | Effectifs des collèges et lycées, par formation | Éducation nationale | évoquée seulement (p2) | I | Valeur, Équipement · `cohesion/formation` | C1 (proposé) |
| HC37 | Conseils citoyens, maisons de quartier | collectivités | évoquée seulement (p3 ; « souvent absentes ») | I | Équipement · `cohesion/droit` | C4 (proposé, avec les pièces locales) |
| HC38 | Population par nationalité et immigration | INSEE | évoquée seulement (p3) | I | Valeur (comptes agrégés) · `population/evolution` | C1 (proposé) |
| HC39 | Taux de couverture en accueil du jeune enfant | Cnaf (ONAPE) | évoquée seulement (p1, aucun palier) ; manque du kit CTG | N, I, KD, A (décision 58) | Valeur · `population/ages` ; kit CTG | C1 (proposé) |
| HC40 | Prix et capacités des EHPAD | CNSA | évoquée seulement (p2) | N, I | Équipement · `population/ages` | C2 (proposé) |
| HC41 | Allocation personnalisée d'autonomie, prestation de compensation du handicap | DREES (département) | évoquée seulement (p2) | N, I | Valeur · `population/ages` | C1 (proposé) |
| HC42 | Données sur les personnes handicapées (pour l'ABS) | non précisé | évoquée seulement (manque du kit ABS) | KD | Valeur · kit ABS | C1 (proposé) |
| HC43 | Allocataires par configuration familiale | Cnaf | évoquée seulement (p2) | N, I | Valeur · `population/menages` | C1 (proposé) |
| HC44 | Quartiers prioritaires (contours 2024) et leurs données | ANCT, INSEE | évoquée seulement (p1, palier 4) | V1, N, I, T | Territoire (quartier), Valeur · `cohesion/revenus` | C1 (proposé, zoom sémantique) |
| HC45 | Contrats de ville et leurs signataires | ANCT, préfectures | évoquée seulement (p2) | N, I | Dispositif, relation · `cohesion/revenus` | C1 (proposé) |
| HC46 | Indices de position sociale des écoles et des collèges | DEPP | évoquée seulement (p1, aucun palier) ; jamais en classement | N, I, A | Valeur (établissement) · `cohesion/formation` | C1 (proposé) |
| HC47 | Jeunes ni en emploi, ni en études, ni en formation | INSEE | évoquée seulement (p2) | N, I | Valeur · `cohesion/formation` | C1 (proposé) |
| HC48 | Associations reconnues d'utilité publique, agréments jeunesse et sport | Intérieur, Sports | évoquée seulement (p3) | I | Institution · `cohesion/droit` | C1 (proposé) |
| HC49 | Professionnels de santé : comptage communal de 2013, démographie de la DREES, jeu « âges moyens » | divers | évoquée seulement ; écartées ou non profilées par la fiche S366 (périmé ; mailles non vérifiées ; non profilé) | P | à revoir si S366 reste bloquée | aucun (proposé) |
| HC50 | Annuaire santé | Assurance maladie (Ameli) | **bloquée (personnel)** : fichier nominatif, non téléchargé ; un champ sensible ne doit jamais être lu | P | aucune donnée nominative ; des comptes seulement si T le décide | aucun |

#### Économie, emploi, agriculture

| Id | Source | Producteur | État | Où évoquée | Place proposée dans Atlas | Cycle |
|---|---|---|---|---|---|---|
| HC51 | Salaires (base Tous salariés) | INSEE | évoquée seulement (p2) | N, I | Valeur · `economie/emploi` | C1 (proposé) |
| HC52 | Emploi public par versant (SIASP) | INSEE | évoquée seulement (p2 dans N, p3 dans I) | N, I | Valeur · `economie/emploi` | C1 (proposé) |
| HC53 | Masse salariale du secteur privé | Urssaf | évoquée seulement ; S358 ne charge que les effectifs et les établissements | I, S | Valeur · `economie/emploi` | C1 (proposé) |
| HC54 | Mode de transport des navettes, par flux | INSEE | évoquée seulement (p2) | N, I | Valeur (flux) · `economie/navettes` | C2 (proposé ; v1 « flux ») |
| HC55 | Offres d'emploi déposées | France Travail (API) | **bloquée (accès)** : clé d'API requise, donc un compte, que seul T peut accepter (p3) | I | Valeur · `economie/emploi` | C1 (proposé) |
| HC56 | Série de la Dares par zone d'emploi | Dares | évoquée seulement ; lue comme contrôle de S359 (décision 52), non chargée | A | contrôle de qualité de S359 | C0b (proposé, contrôle) |
| HC57 | Inventaire des zones d'activité économique | intercommunalités, Cerema | évoquée seulement (p1, palier 4) | N, I | Zonage · `economie/entreprises` | C2 (proposé) |
| HC58 | Territoires d'industrie, lauréats de France 2030 | ANCT, Bpifrance, État | évoquée seulement (p2 ; « à vérifier ») | I, S | Dispositif, Projet · `economie/entreprises` | C1 (proposé) |
| HC59 | Entreprises agréées ESUS (économie sociale et solidaire) | Ministère de l'Économie | évoquée seulement (p3) | I | Institution · `economie/entreprises` | C1 (proposé) |
| HC60 | Ventes et cessions (BODACC) | DILA | évoquée seulement (lot 12) ; S372 ne charge que les procédures collectives | S | Événement · `economie/entreprises` | C3 (proposé) |
| HC61 | Défaillances d'entreprises, au département | Banque de France | évoquée seulement ; maille et licence « à vérifier » (demande de T, lot 12) | A (section 5, point 8 ; décision 61), S | Valeur (série départementale) · `economie/entreprises` | acquisition en parallèle (B3) ; C1 (proposé) |
| HC62 | Part des micro-entreprises | aucun fichier ouvert | **bloquée (accès)** : aucun fichier ouvert ne les distingue à la commune (décision 61) | A, S | `economie/entreprises` | aucun tant qu'aucune source n'est trouvée |
| HC63 | Fichier historique SIRENE (périodes des établissements) | INSEE | évoquée seulement : contrôle proposé de la décision 60 (fichier lourd, non chargé) | A | contrôle de qualité de S347 | C0b (proposé, contrôle) |
| HC64 | Registre parcellaire graphique (cultures déclarées) | IGN, ASP | évoquée seulement (p1, aucun palier) | N, I | Zonage (îlot) · `economie/agriculture` | C2 (proposé) |
| HC65 | Aires d'appellation (AOC, AOP, IGP) | INAO | évoquée seulement (p1, aucun palier) | N, I | Zonage · `economie/agriculture` | C2 (proposé) |
| HC66 | Recensement agricole 2020, tableaux communaux complets | Agreste | évoquée seulement (p2 ; secret fréquent) | I | Valeur · `economie/agriculture` | C1 (proposé) |
| HC67 | Agriculture biologique : opérateurs et surfaces | Agence Bio | évoquée seulement (p2) | N, I | Valeur · `economie/agriculture` | C1 (proposé) |

#### Logement, urbanisme, mobilité

| Id | Source | Producteur | État | Où évoquée | Place proposée dans Atlas | Cycle |
|---|---|---|---|---|---|---|
| HC68 | Registre des copropriétés | Anah | évoquée seulement (p1, aucun palier) ; manque du kit PLH | N, I, KD | Équipement (copropriété) · `logement/parc` | C2 (proposé) |
| HC69 | Opérations programmées d'amélioration de l'habitat, opérations de revitalisation du territoire | Anah, ANCT | évoquée seulement (p2) | N, I, T | Dispositif, Zonage · `logement/parc` | C1 (proposé) |
| HC70 | Base de données nationale des bâtiments (BDNB) | CSTB | évoquée seulement (p2) | N, I | Infrastructure (bâtiment) · `logement/energie` | C2 (proposé) |
| HC71 | Zonage A/B/C et zones tendues | Ministère du Logement | évoquée seulement (p2) | I | Dispositif · `logement/acces` | C1 (proposé) |
| HC72 | Liste des permis de construire et d'aménager (Sitadel) | SDES | évoquée seulement (p1, aucun palier) | N, I | Événement, lieu · `logement/construction` | C2 (proposé) |
| HC73 | Enveloppes foncières du SRADDET et des SCoT | région, syndicats de SCoT | évoquée seulement (p1, aucun palier) | N, I | Dispositif · `environnement/foncier` | C1 (proposé) |
| HC74 | DVF géolocalisé (mutations à la parcelle) | Etalab, Cerema | évoquée seulement ; agrégats seulement (données personnelles indirectes, v1) | K, V1, I | Valeur · `logement/acces` | C2 (proposé, agrégats) |
| HC75 | Aménagements cyclables | Vélo et Territoires, transport.data.gouv.fr | évoquée seulement (p1, aucun palier) | N, I | Infrastructure · `services/deplacements` | C2 (proposé) |
| HC76 | Aires de covoiturage, parkings relais | transport.data.gouv.fr | évoquée seulement (p2) | V1, N, I | Équipement · `services/deplacements` | C2 (proposé) |
| HC77 | Bornes de recharge des véhicules électriques | transport.data.gouv.fr | évoquée seulement (p2) | V1, I | Équipement · `services/deplacements` | C2 (proposé) |
| HC78 | Zones à faibles émissions | transport.data.gouv.fr | évoquée seulement (p3) | V1, I | Zonage · `services/deplacements` | C2 (proposé) |
| HC79 | Accidents corporels de la circulation | ONISR | évoquée seulement (p2) | N, I | Événement (lieu) · `services/deplacements` | C2 (proposé) |
| HC80 | Autocars à longue distance (FlixBus, BlaBlaCar Bus) | opérateurs, via transport.data.gouv.fr | évoquée seulement ; non chargés, à trancher par T (décision 40) | A | Infrastructure · `services/deplacements` | C0b si T les veut (proposé) |
| HC81 | Comptages routiers | département, DIR Centre-Est | évoquée seulement (p3) | I | Valeur (point) · `services/deplacements` | C2 (proposé) |

#### Eau, déchets, énergie, climat

| Id | Source | Producteur | État | Où évoquée | Place proposée dans Atlas | Cycle |
|---|---|---|---|---|---|---|
| HC82 | Services d'eau et d'assainissement (SISPEA) : gestionnaire, mode de gestion, prix, pertes | OFB | évoquée seulement (p1, palier 1) | V1, N, I, A | Institution, relation « contrat » · `environnement/eau` ; tranche les syndicats emboîtés de la fenêtre Acteurs | C1 (proposé) |
| HC83 | Qualité de l'eau du robinet (Hub'Eau) | ARS | évoquée seulement (p1, palier 4) | V1, N, I | Valeur · `environnement/eau` | C1 (proposé) |
| HC84 | Prélèvements d'eau (BNPE, Hub'Eau) | agences de l'eau | évoquée seulement (p1, aucun palier) | N, I | Équipement (ouvrage) · `environnement/eau` | C2 (proposé) |
| HC85 | Niveaux des nappes, débits des rivières | BRGM, Hub'Eau | évoquée seulement (p2) | I | Valeur (station) · `environnement/eau` | C2 (proposé) |
| HC86 | Captages et périmètres de protection | ARS | évoquée seulement (p2) | I | Zonage · `environnement/eau` | C2 (proposé) |
| HC87 | Stations de traitement des eaux usées (conformité) | Ministère de la Transition écologique | évoquée seulement (p2) | N, I | Équipement · `environnement/eau` | C2 (proposé) |
| HC88 | Collecte et traitement des déchets (SINOE), déchèteries | ADEME | évoquée seulement (p1, aucun palier) | N, I | Valeur, Équipement · `environnement/eau` (déchets) | C1 (proposé) |
| HC89 | Arrêtés de restriction d'eau en période de sécheresse | préfectures (producteur du jeu non précisé) | évoquée seulement (p1, aucun palier) | N | Événement · `environnement/risques` | C3 (proposé) |
| HC90 | Émissions de gaz à effet de serre et de polluants | observatoire régional (OREC), Atmo | évoquée seulement (p1, aucun palier) ; manque du kit PCAET | N, I, KD, A (décision 58) | Valeur · `environnement/energie` ; kit PCAET | C1 (proposé) |
| HC91 | État d'avancement des PCAET | ADEME | évoquée seulement (p1, aucun palier) | N, I | Document stratégique · `environnement/energie` | C1 (proposé) |
| HC92 | Qualité de l'air | Atmo Bourgogne-Franche-Comté | évoquée seulement (p2) | I | Valeur · `environnement/energie` | C1 (proposé) |
| HC93 | Zones d'accélération des énergies renouvelables | communes, préfecture | évoquée seulement (p2) | N, I | Zonage · `environnement/energie` | C2 (proposé) |
| HC94 | Réseaux de chaleur | SDES, FEDENE | évoquée seulement (p3) | I | Infrastructure · `environnement/energie` | C2 (proposé) |
| HC95 | Projections climatiques (DRIAS, TRACC) | Météo-France | **bloquée (décision de T : hors périmètre)** (`ATTENTES`, section 3 et fin de la section 5) ; un renvoi vers Climadiag Commune est construit | A, S, I | lien depuis `environnement` (renvoi existant) | aucun tant que T ne lève pas la règle |

#### Institutions, finances, droit, actes, presse

| Id | Source | Producteur | État | Où évoquée | Place proposée dans Atlas | Cycle |
|---|---|---|---|---|---|---|
| HC96 | Légifrance : articles en vigueur et versions (API PISTE) | DILA | **bloquée (accès)** : compte PISTE requis, accord de T (décision 58) ; articles saisis à la main dans `contenus/politiques.yaml` et `reseau.yaml` | K, V1, N, I, A | Réglementation (LEGIARTI, ELI) · compétences, circuits, obligations | C3 (v1) |
| HC97 | Délibérations et actes au format SCDL | collectivités | évoquée seulement (p1, palier 1 ; publications à recenser) | V1, N, I, A | Décision · `institutions/democratie` ; circuit réel à côté du circuit légal | C1 (proposé) |
| HC98 | Subventions versées aux associations (SCDL, « Le Compte Asso ») | collectivités, État | évoquée seulement (p2) | N, I | Financement · `cohesion/droit` | C1 (proposé) |
| HC99 | Budgets primitifs et comptes administratifs en données ouvertes | collectivités | évoquée seulement (p3) | I | Financement · `institutions/finances` | C1 (proposé) |
| HC100 | Portails open data locaux (Opendatasoft, data.gouv.fr) | collectivités | évoquée seulement ; un connecteur par portail | K, V1 | Financement, Décision, Équipement | C4 (proposé, avec les pièces locales) |
| HC101 | Contrats de concession (données essentielles) | acheteurs publics | évoquée seulement (p1, palier 1) | V1, N, A | relation « contrat » (délégataire, échéance) · eau, déchets, transports | C1 (proposé) |
| HC102 | Avis de marchés et de concessions à venir (BOAMP) | DILA | évoquée seulement (p2) ; demande de T (lot 11, décision 58) | A, N, I, S, T | Événement (échéance), Projet · `institutions/etat` ; calendrier des échéances | acquisition en parallèle (B3) ; C3 (proposé) |
| HC103 | Fonds vert : projets financés | Ministère de la Transition écologique | évoquée seulement (p2) ; demande de T (lot 11) | A, N, I, S, V1 (02) | Projet, Financement · `institutions/etat` | acquisition en parallèle (B3) ; C1 (proposé) |
| HC104 | Fonds européens : opérations de la région | région | évoquée seulement ; « à vérifier » (lot 11) | A, S, V1 (02) | Projet, Financement | acquisition en parallèle (B3) ; C1 (proposé) |
| HC105 | Budgets annexes et comptes consolidés | OFGL | évoquée seulement ; non chargés, à décider par T (décision 59) | A | Financement · eau, assainissement, déchets | C1 (proposé) |
| HC106 | Budgets annexes des balances | DGFiP | évoquée seulement ; non lus, à décider par T (décision 37) | A | Financement (dépenses par fonction) | C1 (proposé) |
| HC107 | Strate officielle de la DGFiP | DGFiP | évoquée seulement (manque du kit ROB) | KD | comparer · `institutions/finances` | C1 (proposé) |
| HC108 | Plafonds légaux des taux (moyennes départementales) | DGFiP | **bloquée (accès)** : introuvables en données ouvertes (décision 57) | A, N | Valeur · `institutions/fiscalite` (marge de fiscalité) | C1 si une source est trouvée (proposé) |
| HC109 | Recueils des actes administratifs (préfecture, collectivités) | préfecture de la Côte-d'Or, collectivités | évoquée seulement (p3 ; PDF, lecture coûteuse) | N, I | Décision · `institutions/etat` | C4 (proposé) |
| HC110 | Journal officiel, nominations | DILA | évoquée seulement (p3) | N | Personne, Mandat (préfets, sous-préfets, directeurs) | C1 (proposé) |
| HC111 | Contrats signés avec l'État (CRTE, contrats Petites villes de demain) | ANCT, préfectures | évoquée seulement (CRTE p1, aucun palier ; contrats p2) | N, I | Dispositif, relation | C1 (proposé) |
| HC112 | Zonages de l'ANCT (France Ruralités Revitalisation, villages d'avenir…) | ANCT | évoquée seulement (p1, aucun palier ; lot D) | N, I, T | Dispositif, Zonage · `institutions/etat` | C1 (proposé) |
| HC113 | Catalogue des aides aux collectivités (Aides-territoires) | Aides-territoires | évoquée seulement (p1, aucun palier) | N, I | Dispositif · capacités d'action (v1, 5.3) | C4 (proposé) |
| HC114 | Élections antérieures (européennes 2024, présidentielle 2022, départementales et régionales 2021) | Ministère de l'Intérieur | évoquée seulement (p2) | N, I | Valeur · `institutions/democratie` | C1 (proposé) |
| HC115 | Résultats des départementales 2021 | Ministère de l'Intérieur | **bloquée (licence)** : licence non précisée (décision 14) | A | Personne, nuance | C1 si la licence est établie (proposé) |
| HC116 | Longueur de voirie de la DGF (« VOIRIE DGF ») | DGCL | évoquée seulement ; citée dans la fiche S364 pour expliquer une rupture ; hors export proposé | P | Valeur (critère de dotation) | C3 avec S364 (v1) |
| HC117 | Vote des électeurs : législatives 2024 par commune (couche) | Ministère de l'Intérieur | évoquée seulement ; attend T (décision 11) | A | Valeur · `institutions/democratie` ; jamais croisée ni utilisée pour comparer (règle de T) | C1 si T l'accepte (proposé) |
| HC118 | Photos des parlementaires | Assemblée nationale, Sénat | **bloquée (licence)** : accord préalable exigé (décision 13) | A | Personne (portrait) | C1 si l'accord est obtenu (proposé) |
| HC119 | Comptes officiels des élus sur les réseaux sociaux | divers | évoquée seulement ; à décider par T (décision 13) | A | Personne (lien) | C1 (proposé) |
| HC120 | Âge, sexe et profession des élus | Ministère de l'Intérieur (colonnes de S301 à S305) | évoquée seulement ; publiées par le répertoire, non chargées (décision 29) ; agrégats seulement (v1, 2.6) | A, V1 | Valeur agrégée, si T le décide | aucun tant que la décision du 11 novembre tient |
| HC121 | mon-maire.fr | site privé | **bloquée (licence)** : reproduction interdite sans accord écrit (décision 28) ; son contenu utile vient déjà des sources ouvertes | A | aucune | aucun |
| HC122 | Logos des collectivités et des organismes ; blasons du département et de la région ; bloc-marque de l'État | collectivités, organismes, État | **bloquée (licence)** : marques déposées, droit d'auteur, bloc-marque réservé (décision 51) | A, `propositions/blasons-et-logos.md` | Institution (vignette) | C1 pour les logos autorisés, si T demande l'autorisation (proposé) |
| HC123 | Pièces locales : arrêtés de délégation, délibérations, organigrammes, statuts, procès-verbaux, conventions, budgets, rapports d'activité, marchés | collectivités | évoquée seulement ; mécanisme de versement prêt, **aucune pièce versée** (`contenus/documents_locaux.yaml`) | A (section 5, point 13), N, V1 | Décision, Mandat, Document · atelier | C4 (v1) |
| HC124 | Données internes des collectivités : projets, budgets votés, objectifs, plan pluriannuel, engagements pluriannuels (kit ROB) | collectivités | évoquée seulement ; territoire volontaire et hébergement qualifié à trouver (arbitrage A5, D8) | E1 (« Piloter »), V1, 08, KD | Projet, Financement, Scénario · atelier, dossiers | C4 et C5 (v1) |
| HC125 | Presse locale : flux publics du quotidien régional, des rédactions locales de France 3 et d'ici, des sites d'information de l'agglomération dijonnaise, de la presse hebdomadaire ; communiqués des collectivités | médias locaux, collectivités | évoquée seulement ; **attend T** (décision 21 ; arbitrage B4 non coché) ; conditions de réutilisation de chaque flux à vérifier ; titres et liens seulement (droits voisins) | A (section 5, point 7), S (lot 10), `atouts-tactiques.md` (I) | Événement (article : titre, média, date, lien) · rubrique « Ce qui se dit » par territoire et par thème | collecte en parallèle dès la décision 21 (B3) ; rubrique au C1 (proposé) |
| HC126 | Indicateurs « Mon Diagnostic Artificialisation » (renvoi) | Cerema | évoquée seulement ; renvoi proposé par le kit 4 | KD | lien · `environnement/foncier` ; kit artificialisation | C2 avec le kit (proposé) |

### 2.3 Les familles de couches d'`ELEMENTS_1` et d'`ELEMENTS_2`

Ces deux documents ne nomment aucune source. `ELEMENTS_1` (section 4.2) liste des familles de couches ; `ELEMENTS_2`
reprend les mêmes attentes (équipements, infrastructures, projets) sans en ajouter. Chaque famille trouve ses sources
dans les sections 1 et 2.

| Famille de couches | Sources |
|---|---|
| Administratives : communes, intercommunalités, départements, régions, quartiers, périmètres institutionnels | S001, S002, S330, S342, S307, HC44 |
| Démographiques : population, densité, évolution, âges, ménages, répartition | S015, S023 à S025, S028, S030, S032, S324, S351, S367, S368 |
| Sociales et économiques : revenus, précarité, emploi, activités, logement, vulnérabilités | S033, S034, S042, S347, S358, S359, S360, S371, S065, HC53 |
| Équipements et infrastructures : écoles, santé, services publics, sport et culture, transports, infrastructures, commerces et services | S105, S106, HC24, HC25, S344, S311, HC27, HC28, S355, S356, S085, HC12 |
| Environnementales et réglementaires : risques, contraintes, zonages, occupation des sols, espaces naturels, documents d'urbanisme | S116, S117, HC14, HC13, S340, S350, HC06, HC18, HC19 |
| Financières et institutionnelles : périmètres de compétences, opérations financées, projets d'investissement, dispositifs contractuels, périmètres d'intervention | S342, S209, S352, HC102, HC103, HC104, S309, S310, HC111, S344 |
| « Piloter » : projets, budgets, financements, objectifs, réalisations (`ELEMENTS_1`, section 3.5) | HC124 |

### 2.4 Les sources préparées (fiches S361 à S368) et leurs parties non chargées

Les **six fiches bloquées** que T a nommées sont S361, S362, S364, S365, S366 et les bases d'imposition (S363-B ; la
forme C est prête mais attend la même décision). Toutes attendent T ou un producteur. Personne n'a été contacté.

| Id | Source | Producteur | État | Où évoquée | Place proposée dans Atlas | Cycle |
|---|---|---|---|---|---|---|
| S361 | Carte des loyers (loyers d'annonce) | ANIL, d'après SeLoger et leboncoin ; Licence Ouverte, mention demandée | **bloquée (décision)** : fiche prête et chargeable ; 676 communes sur 698 portent la valeur d'un groupe de communes ; montrer ou non (décision 55) | A, N, P, I | Valeur · `logement/acces` (piste « loyer et revenus ») | C1 dès la décision (proposé) |
| S362 | Demandes et attributions de logement social | DHUP, GIP SNE | **bloquée (accès et licence)** : aucun fichier par code de commune, seulement un formulaire à session ; licence non établie ; à demander au ministère (décision 55) | A, N, P, I, KD | Valeur · `logement/acces` ; kit PLH | C1 après réponse du ministère (proposé) |
| S363-B | Bases, taux et produits de la fiscalité locale (base simplifiée) | OFGL | **bloquée (licence)** : aucune licence affichée (décisions 55 et 57) | A, N, P, I | Financement · `institutions/fiscalite` (produit d'un point de taux) | C1 dès la licence (proposé) |
| S363-C | Recensement des éléments d'imposition (REI), 1982 à 2025 | DGFiP ; Licence Ouverte | **fiche préparée** : licence claire, fichier national lourd (111 Mo décompressé) ; « code pour le REI » à décider (décision 57) | A, P, I | Financement · `institutions/fiscalite` | C1 (proposé) |
| S363-CFE | Cotisation foncière des entreprises (jeu jumeau « professionnels » des taux votés) | DGFiP ; Licence Ouverte | **contrat proposé** (bloc jumeau de la fiche S363), non chargé ; à décider par T (décision 57) | A, P | Financement · `institutions/fiscalite` | C1 (proposé) |
| S364 | Dotations de l'État et leurs critères (DGF, population DGF), communes et intercommunalités | DGCL, via l'OFGL | **bloquée (licence)** : aucune licence affichée ; site de la DGCL injoignable les 21 et 25 novembre (décision 55) | A, N, P, I, V1 | Financement, Valeur · `institutions/finances`, `population/evolution` ; simulation de seuils | C3 (v1 : « dotations ») |
| S365 | Dossiers MaPrimeRénov' | Anah | **bloquée (accès)** : aucun fichier communal ; repli départemental (cumul mensuel, sans montant) ; à demander (décision 55) | A, N, P, I | Valeur · `logement/energie` (piste « rénover, combien le font ») | C1 si un fichier communal existe (proposé) |
| S366 | Professionnels de santé libéraux (effectifs, âge, sexe) | Assurance maladie ; ODbL | **bloquée (décision et licence)** : département seulement ; ODbL à lire avec un juriste ; utilité à décider (décision 55) | A, N, P, I | Valeur · `services/soins` (piste « les départs à venir ») | C1 (proposé) |
| S368-B | Migrations résidentielles, base des flux 2023 | INSEE ; Licence Ouverte | **contrat proposé** (second contrat de la fiche, identifiant à attribuer), non chargé (décision 56, « suite possible ») | A, P, I | Valeur (flux d'arrivée et de départ) · `population/arrivees` | C2 (proposé ; v1 « flux ») |
| S368-C | Migrations résidentielles, fichier détail MIGCOM 2023 | INSEE | **fiche préparée** : décrit, non retenu (fichier détail pondéré, 178 Mo) | P | aucune tant que T ne la demande pas | aucun (proposé) |
| S368-D | Jeu détaillé de l'INSEE pour un âge plus fin des arrivants (157 Mo) | INSEE | évoquée seulement (décision 56, « suite possible ») | A | Valeur · `population/arrivees` | C2 (proposé) |

Les identifiants S363-B, S363-C, S363-CFE, S368-B, S368-C et S368-D sont posés par cet inventaire pour nommer les
parties des fiches ; ils ne sont dans aucun contrat. Les fiches S367, S368 (partie A) et S363 (forme A) sont intégrées
(section 1).

## 3. Les travaux

### Comment lire cette section

- **construit et vérifié** : présent dans le dépôt et committé ; lu par une route du site ou par la chaîne, ou couvert
  par les 408 tests rapides passés le 27 novembre. « Vérifié » ne veut dire ni « validé par T », ni « regardé à
  l'écran » : aucune page n'a été ouverte pour cet inventaire.
- **construit, à valider par T** : même chose, et `ATTENTES.md` le marque « à valider par T » (décision citée).
- **en attente** : pas construit.
- **abandonné ou remplacé** : on dit par quoi.

Sort en version 2 : **gardé tel quel**, **transformé** (on dit comment) ou **déplacé** (on dit vers quel cycle). Il
s'appuie sur la version 1 (`00` à `07`) et sur les arbitrages pré-remplis de `08` (section 4) :

- deux étages (A1) ;
- MapLibre et PMTiles, migration progressive derrière un interrupteur (D1) ;
- trois espaces (C1) ;
- quatre dispositions : Explorer, Diagnostiquer et comparer, Acteurs, Préparer (C2) ;
- langage visuel validé conservé et porté sur la nouvelle carte (C5) ;
- acquisition des données en parallèle, aucune interface nouvelle sur l'ancienne carte (B3).

Quand la version 1 ne dit rien, le sort est marqué « **(proposé)** » : il est **à valider par T**.

`ATTENTES.md` dit de nombreux travaux du 18 au 26 novembre « pas encore committés ». Le dépôt les contient : cinq
commits du 26 novembre à 23 h (`8c7c422` à `a7c1fea`), 85 commits sur `main` au 27 novembre, aucun dépôt distant.
Le dossier `propositions/atlas-conception/v2/` n'était pas suivi ce jour-là ; il est committé depuis le 28 novembre
sur la branche `conception-v2` (`b7ab254`), non fusionnée.

### 3.1 Ce qui est construit

#### Chaîne, registres et données

| Id | Travail | Où | État | Sort en v2 | Cycle |
|---|---|---|---|---|---|
| TR01 | Chaîne Python et DuckDB : contrats, verrou, téléchargement, entrepôt, vérification, publication | `proto/`, `taches.py`, `contrats/`, `donnees/verification.yaml` | construit et vérifié | transformé : devient le module « chaîne » du socle ; ses vues deviennent des spécifications du moteur analytique (v1, 7.2 et 5) | C0b (v1) |
| TR02 | Référentiel des territoires (communes, groupements, département, région) | S001, tables `ref_*` | construit et vérifié | gardé tel quel ; étendu à la France, publié département par département (A4) | C0b (v1) |
| TR03 | Table des valeurs et registre des indicateurs | `registres/indicateurs_prototype.yaml` | construit et vérifié | transformé : chaque indicateur reçoit ses règles d'agrégation et de comparabilité (v1, 5.2) | C0b (v1) |
| TR04 | Groupes de comparaison (semblables) et page des groupes | route `groupes/[slug]` | construit et vérifié ; avis de l'expert attendu (décision 25) | transformé : capacité transversale « comparer » | C1 (v1 : « comparaison simple ») |
| TR05 | Points signalés et détecteurs d'anomalies, seuils provisoires | chaîne ; décision 2 | construit et vérifié ; seuils à valider (décision 2) | déplacé : « signaux validés », aucun signal sans règle publiée | C3 (v1) |
| TR06 | Transparence derrière un « ? » et six marques typographiques de provenance | `site/src/lib/provenance.js` | construit et vérifié | transformé : inspecteur de provenance, chaque valeur mène à sa preuve | C1 (proposé) |
| TR07 | Site statique SvelteKit lisant la publication de la chaîne | `site/`, `donnees/sorties/site/` | construit et vérifié ; le site construit (`site/build/`, 16 nov) est périmé | gardé : devient l'étage public pré-calculé (A1) | C0b (v1) |
| TR08 | Relations, référentiels nationaux : RNE, BANATIC, HATVP, SIRENE, RNA ; délégués au conseil communautaire | S301 à S305, S342, S343, S347, S352… | construit et vérifié | transformé : une seule table des relations, chaque lien avec sa source (v1, 2) | C0b (v1) |
| TR09 | Financement : dépenses par fonction M57 (balances DGFiP), versement mobilité, marchés publics, aides DETR et DSIL | décisions 22, 33 à 35, 37 à 39 | construit et vérifié ; règles provisoires à valider | transformé : lentille « finances » des quatre dispositions (C2) ; marchés en relations contractuelles | C1 (proposé) |
| TR10 | Mécanisme de versement des pièces locales | `contenus/documents_locaux.yaml` | construit et vérifié ; **aucune pièce versée** | gardé ; pièces versées pour un premier territoire | C4 (v1) |
| TR11 | Contenus : dimensions, politiques, provenances, outils, glossaire | `contenus/*.yaml` | construit et vérifié ; à relire (décisions 7, 9, 19, 30) | gardé tel quel | C0b (v1 : « Réutilise : registres, contenus ») |
| TR12 | Registre des lieux du thème (66 types de l'annuaire rattachés aux sept thèmes) | `contenus/acteurs-carte.yaml` | construit, à valider par T (décision 44) | gardé tel quel | C0b (parité) |
| TR13 | Questions de thème : 27 questions, la couche ouverte et le panneau de chacune | `contenus/sous-themes.yaml` | construit, à valider par T (décision 45) | gardé ; chaque question devient une entrée de la disposition « Explorer » (proposé) | C0b (parité) |
| TR14 | Vues de thème des sources S358 à S372 (Urssaf, France Travail, RPLS, décès, migrations, taux votés, comptes OFGL, SIRENE, sphères, procédures collectives) | chaîne et panneaux | construit, à valider par T (décisions 50 à 61) | transformé : vues réécrites en spécifications ; affichage repris à parité | C0b puis C2 (v1 : moteur analytique) |
| TR15 | Répartitions des vues détaillées en 101 couches | `contenus/dimensions.yaml`, clé `repartitions` | construit et vérifié (décision 41) | transformé : couches servies en tuiles, couleur par état d'entité (feature-state) | C0b (v1, 7.3) |
| TR16 | Projections officielles jusqu'en 2070, éventail de trois scénarios | chaîne, graphiques | construit et vérifié | déplacé : « projections » de la capacité « anticiper » ; courbes actuelles gardées à parité | C3 (v1) |
| TR17 | Classeur de relecture par l'expert de la Côte-d'Or (20 communes) | `donnees/sorties/relecture-experte-H4.xlsx` | construit et vérifié : fichier présent (6 nov, non versionné) ; attend l'expert (décision 25) | gardé ; dépendance extérieure (v1, 7.8) | aucun cycle (attente extérieure) |
| TR18 | Brouillon du registre des obligations et son moteur | `propositions/obligations.yaml`, `obligations-a-valider.md` | construit, à valider par T (décision 5) : brouillon | déplacé : registre des obligations, relu par un juriste | C3 (v1) |
| TR19 | Tests : 40 fichiers Python, 4 fichiers JavaScript | `tests/` et tests du site | construit et vérifié (408 tests rapides) | gardé ; tests cartographiques ajoutés (captures) | C0b (v1) |
| TR20 | Mesure de l'INP et audits de performance | `python taches.py inp` | construit et vérifié ; mesure faite sur le site du 16 nov | transformé : budgets de performance de la version 1 | C0b (v1, 7.4) |
| TR21 | Dépôt git : 85 commits, le dernier le 26 nov à 23 h ; aucun dépôt distant | `.git` | construit et vérifié | gardé ; arbitrage E1 appliqué dans les faits ; E1 bis (dépôt distant) attend T | C0b (v1 : « Dépôt git ») |

#### Interface

| Id | Travail | Où | État | Sort en v2 | Cycle |
|---|---|---|---|---|---|
| TR22 | Salle des cartes : carte d'accueil hiérarchique par zoom, palette par thème, molette sans Ctrl, survol sur le côté, lieux masquables (touche L) | `site/src/lib/composants/SalleDesCartes` (5 841 lignes), pages des communes, intercommunalités, départements | construit, à valider par T (décisions 44 à 48) | transformé : réécrite sur MapLibre et PMTiles derrière un interrupteur, à parité (Montbard et Dijon identiques) ; un seul composant de carte | C0b (v1) |
| TR23 | Carte seule sans défilement ; portrait, thèmes et voisines dans l'onglet « Thèmes » | idem | construit, à valider par T (décision 46) | gardé (principe) ; la page « Thèmes » rejoint la disposition « Diagnostiquer et comparer » (proposé) | C0b (parité) |
| TR24 | Bandeau de situation et infobulles imbriquées (pistes 1 et 4) | idem | construit, à valider par T (décision 46) | gardé : langage visuel porté sur la nouvelle carte (C5) | C0b (parité) |
| TR25 | Panneau à trois onglets : L'essentiel, Acteurs, Lieux | idem | construit, à valider par T (décision 45) | transformé : trois niveaux de lecture (synthèse, explication, exploration) | C1 (proposé) |
| TR26 | Plan sous la commune (BD TOPO) : rues, bâti, noms discrets | route `cartes/plan` | construit, à valider par T (décisions 45 et 46) | transformé : tuiles vectorielles (Plan IGN, PMTiles) | C0b (v1, 7.3) |
| TR27 | Calques du fond : relief (IGN), occupation du sol (CORINE Land Cover), carreaux de 200 m, quartiers | routes `cartes/calques`, `cartes/quartiers` | construit et vérifié ; seuils à valider (décision 32) | transformé : calques du fond MapLibre | C0b (v1) |
| TR28 | 867 lieux posés en volume (maquettes isométriques, socles) et 779 photos sous licence libre, avec l'auteur | `site/src/lib/iso.js`, routes `cartes/lieux`, `photos/[ref].jpg` | construit et vérifié ; 61 Mo de vignettes à recompresser (décision 17) | gardé : langage visuel porté sur la nouvelle carte (C5) | C0b (parité) |
| TR29 | Aplats partout, plus de ronds (F-CAR-02) | `registres/fonctions.yaml` | construit et vérifié (décision 8) | gardé, avec une exception : symboles proportionnels pour les seuls effectifs (C3, D5 de la décision 62) | C0b (v1) |
| TR30 | Flèches neutres de hausse et de baisse, écart en nombre | composants | construit et vérifié | gardé tel quel | C0b (parité) |
| TR31 | Nuances politiques sur la carte et dans les fiches | `contrats/nuances.yaml` | construit et vérifié ; familles à valider (décision 10) | gardé tel quel | C0b (parité) |
| TR32 | Sol dominant, orientation agricole, premier secteur employeur | carte | construit et vérifié ; familles à valider (décision 15) | gardé tel quel | C0b (parité) |
| TR33 | Situations municipales étayées : employeurs nommés, associations, mairie et horaires | route `cartes/employeurs` | construit et vérifié | gardé ; dans la fiche d'objet | C1 (v1 : fiche d'objet unique) |
| TR34 | « Qui tient la compétence » (pistes 7 et 8), touche C, onze politiques | route `cartes/competences.json` | construit, à valider par T (décision 47) | transformé : lentille compétences et chaînes vérifiables | C1 (v1) |
| TR35 | Fiche ancrée (piste 3) | `SalleDesCartes` | construit, à valider par T (décision 48) | transformé : fiche d'objet unique | C1 (v1) |
| TR36 | Fenêtre « Acteurs » : cinq questions, relations typées et sourcées, trois profondeurs, acteurs clés, vignettes, organigramme par échelon, liée au thème | `site/src/lib/composants/FenetreActeurs` (2 022 lignes), `acteurs-theme.js`, route `acteurs/[dossier]` | construit, à valider par T (décisions 49 et 50) ; circuits à relire par un juriste | transformé : disposition « Acteurs » sur la table des relations | C1 (v1) |
| TR37 | Chaîne d'acteurs | `ChaineActeurs` (567 lignes), dans la fenêtre « Acteurs » | construit, à valider par T (décision 49) | transformé : matrice des responsabilités sur la table des relations (proposé) | C1 (proposé) |
| TR38 | Blasons des communes (Wikidata, domaine public) | route `blasons/[code].png` | construit, à valider par T (décision 51) ; juriste avant une mise en ligne publique | gardé tel quel | C0b (parité) |
| TR39 | Graphiques compacts : Écarts, Courbe, Barres annuelles, Répartition, Empilées, Intervalles, Projets, Carte des quartiers, Liste, Tableau, Grille, Tendance | `site/src/lib/composants/` | construit et vérifié | gardé : composants métier (v1, 7.5) | C0b (parité) |
| TR40 | Axe du temps et séries | route `series/[id].json`, Courbe, Tendance | construit et vérifié | transformé : frise du temps | C2 (v1) |
| TR41 | « Lire le territoire » : couches regroupées et filtrées par origine | `EspaceAnalyse` (703 lignes), route `lire-le-territoire` | construit et vérifié ; « en partie » dans `ATTENTES` (section 2) | transformé : disposition « Diagnostiquer et comparer » | C0b (parité) puis C1 |
| TR42 | Explorateur de cartes | `CarteExplorateur` (283 lignes), route `cartes/[couche]` ; 3,3 s (décision 18) | construit et vérifié | transformé : fondu dans la carte unique (critère « un seul composant de carte ») | C0b (v1) |
| TR43 | Recherche | route `recherche.json` | construit et vérifié | transformé : recherche unifiée (barre de commande, Ctrl K) ; index statique pour l'étage public (D4) | C1 (v1) |
| TR44 | Espace « Comparer » | `PageComparaison`, route `comparer` | construit et vérifié ; son sort attend T (décision 27) | transformé : capacité « comparer », dans « Diagnostiquer et comparer » | C1 (v1) |
| TR45 | Sources et méthode : fiches de source, glossaire, contrôles, indicateurs | `PageSources`, routes `sources-et-methode`, `indicateurs` | construit et vérifié | gardé : troisième espace (C1) | C1 (v1) |
| TR46 | Fiche A4 | `FicheA4` | construit et vérifié | transformé : export avec sa preuve | C2 (v1 : fiche de preuve) |
| TR47 | Espace « Produire » : note avant une réunion, dossier de subvention, kits ABS et ROB, export Word | `NoteReunion`, `KitSubvention`, `KitDocument`, `PageProduire`, `docx.js` | construit et vérifié ; relecture par les référents attendue (décision 6) | transformé : « Mes dossiers » et disposition « Préparer » | C2 (v1) |
| TR48 | Fiches en quatre espaces : Portrait, Thèmes, Comparer, Produire | `PagePortrait`, `PageTheme` | construit et vérifié | transformé : trois espaces, la salle, mes dossiers, sources et méthode (C1) | C1 (v1) |

#### Ce qui a été remplacé ou abandonné

| Id | Travail | Où | État | Sort en v2 | Cycle |
|---|---|---|---|---|---|
| TR49 | Carte tactique de l'onglet « Territoire » : lots A (problématiques, objets, liens), B (acteurs), C (calendrier), E (rapprochements) | `site/src/lib/composants/CarteTactique` (2 588 lignes) | abandonné ou remplacé : remplacé par la salle des cartes (décision 44). **Composant importé nulle part** ; la route `tactique/[dossier]/[slug].json` et le dossier publié `tactique/` existent encore | transformé : les données des lots (problématiques, liens, calendrier) vont dans la table des relations (proposé) ; le composant est archivé (proposé) | C0b (proposé) |
| TR50 | Schéma des liens | `site/src/lib/composants/SchemaLiens` (264 lignes) | abandonné ou remplacé : remplacé par la fenêtre « Acteurs » (décision 49) ; **importé nulle part** | gardé en archive (proposé) | aucun |
| TR51 | Onglet « Situation » (faits du territoire en huit sections) | ancien panneau | abandonné ou remplacé : remplacé par « L'essentiel » (décision 45) | transformé : contenus repris dans les trois niveaux de lecture | C1 (proposé) |
| TR52 | Onglets « Profil », « Semblables » et « Enjeux » | ancien panneau ; absents de `SalleDesCartes` | abandonné ou remplacé : remplacés par le panneau à trois onglets (décision 45) | transformé : semblables vers « comparer » (C1) ; enjeux vers les signaux (C3) ; profil vers la fiche d'objet (C1) (proposé) | C1 et C3 (proposé) |
| TR53 | « Cockpit » et « signature » | `propositions/maquettes-atouts.html` | abandonné ou remplacé : abandonnés au profit de la carte d'accueil (`ATTENTES`, section 2) | gardés en archive | aucun |
| TR54 | Maquettes cliquables de la carte tactique (v1, puis v2 sur Dijon et Montbard) | `propositions/maquette-carte-tactique.html`, `maquette-carte-tactique-v2.html` et leurs générateurs | abandonné ou remplacé : v2 rejetée par T le 18 nov dans la nuit (décision 43) | gardées en archive ; les sept principes de lecture gardés (décision 43) | aucun |
| TR55 | Croquis de la carte tactique et de la « salle de jeu » | `propositions/croquis-carte-tactique.html`, `croquis-salle-jeu.html` et leurs générateurs | abandonné ou remplacé : croquis de discussion, dépassés par la salle des cartes (décisions 43 et 44) | gardés en archive ; matière des maquettes de la v2 (C6) | aucun |
| TR56 | « Enjeux croisés » posés sous la carte | ancienne carte | abandonné ou remplacé : retirés (demande de T du 16 nov) ; contenu repris dans l'onglet Enjeux, lui-même remplacé | sans suite : déjà remplacé | aucun |

#### Propositions et analyses (documents)

| Id | Travail | Où | État | Sort en v2 | Cycle |
|---|---|---|---|---|---|
| TR57 | Note des sources par sous-thème, avec l'« État des sources de priorité 1 » | `propositions/sources-et-analyses-par-sous-theme.md` | construit, à valider par T (décisions 55 et 58) | gardé : base de l'acquisition en parallèle (B3) | en parallèle |
| TR58 | Inventaire des données par thème (19 nov) | `propositions/donnees-par-theme.md` | construit et vérifié : document committé | gardé (section 2 de cet inventaire) | en parallèle |
| TR59 | Fiches de préparation S361 à S368 | `propositions/preparation-sources/` | construit, à valider par T (décision 55) | gardé (section 2.4) | en parallèle |
| TR60 | Plan des huit kits de documents | `propositions/kits-documents.md` | construit, à valider par T (décision 6) : ordre des kits | gardé ; kits dans « Mes dossiers » | C2 (v1) |
| TR61 | Atouts tactiques et leur ordre | `propositions/atouts-tactiques.md` | construit, à valider par T (décision 24) : ordre des atouts | transformé : l'ordre des cycles (A6) remplace l'ordre des atouts (proposé) | — |
| TR62 | Salle unique, sept questions, neuf étapes | `propositions/navigation-salle.md` | construit, à valider par T (décision 26) : proposition, en partie tranchée le 17 nov | transformé : trois espaces et salle MapLibre ; les neuf étapes sont réparties dans les cycles (section 3.2, EA37 à EA45) | C1 à C3 |
| TR63 | Carte tactique (conception) et ses pistes | `propositions/carte-tactique.md`, `carte-tactique-pistes.md` | construit et vérifié : document committé ; la carte qu'il conçoit est remplacée (décision 44) | gardé en archive ; principe « la plateforme rapproche, l'agent conclut » repris par B1 | — |
| TR64 | Salle des cartes : troisième version (« une question à la fois ») ; lecture tactique en douze pistes | `propositions/salle-des-cartes-lecture-tactique.md`, `salle-des-cartes-v3.md` | construit, à valider par T (décisions 46 à 48) : pistes 1, 3, 4, 7 et 8 ; les autres en attente (section 3.2) | gardé : les pistes restantes sont placées dans les cycles | C1 à C4 |
| TR65 | Brouillon du registre des leviers (piste 10) | `propositions/leviers-brouillon.yaml` | en attente : brouillon | déplacé : préparer les arbitrages (proposé) | C4 (proposé) |
| TR66 | Suite et anticipation : lots 10 (presse), 11 (projets et investissements), 12 (vie des entreprises) | `propositions/suite-et-anticipation.md` | construit, à valider par T (décisions 60 et 61) pour le lot 12 ; lots 10 et 11 en attente | gardé ; lots 10 et 11 en acquisition parallèle (B3) | en parallèle |
| TR67 | Blasons et logos : règles de droit | `propositions/blasons-et-logos.md` | construit, à valider par T et par un juriste (décision 51) | gardé tel quel | — |
| TR68 | Dix postes, besoins clés, pratiques, fonctions clés | `propositions/postes-besoins-fonctions.md` | construit, à valider par T : analyse faite | gardé : base des parcours (v1, 6) | — |
| TR69 | Conception d'Atlas, version 1 (`00` à `07`), et prompt de la version 2 (`08`) | `propositions/atlas-conception/` | construit, à valider par T (décision 62) : proposition | transformé par la version 2 | — |

### 3.2 Ce qui attend

#### Les pistes du 19 novembre au soir encore à construire

Source : `propositions/salle-des-cartes-lecture-tactique.md`. Pistes construites : 1, 3, 4, 7 et 8 (lignes TR24, TR34,
TR35).

| Id | Piste | État | Sort en v2 | Cycle |
|---|---|---|---|---|
| EA01 | Piste 2 : les modes de lecture | en attente | transformé : les quatre dispositions (C2) | C1 (proposé) |
| EA02 | Piste 5 : les suivis | en attente | transformé : « mon suivi », qui demande un compte | C2 (proposé) |
| EA03 | Piste 6 : le journal | en attente | transformé : journal d'événements (v1, « À développer » du cycle 3) | C3 (v1) |
| EA04 | Piste 9 : les liens tracés sur la carte | en attente | transformé : chaînes vérifiables | C1 (v1) |
| EA05 | Piste 10 : les leviers | en attente (brouillon TR65) | déplacé | C4 (proposé) |
| EA06 | Piste 11 : dans le temps | en attente | transformé : frise du temps | C2 (v1) |
| EA07 | Piste 12 : ce qu'on ne sait pas | en attente | transformé : capacité transversale, avec les lacunes de chaque lecture | C1 (proposé) |

#### `ATTENTES.md`, section 5 (« Ce qui reste à construire »)

Les points 1, 2 et 8 sont faits, sauf ce qui est dit ci-dessous.

| Id | Point | État | Sort en v2 | Cycle |
|---|---|---|---|---|
| EA08 | Point 3 : les données des quartiers (IRIS) pour les villes découpées | en attente | transformé : zoom sémantique jusqu'à l'IRIS et aux carreaux | C1 (v1) |
| EA09 | Point 3 : une couche par source chargée, chaque fois qu'elle se rapporte à une commune | en attente | gardé ; servie en tuiles | C1 (proposé) |
| EA10 | Point 3 : les comptes OFGL des groupements en couche sur la carte | en attente (décision 59 : vues et séries seulement) | déplacé vers le nouveau socle : aucune interface sur l'ancienne carte (B3) | C0b (parité) ou C1 (proposé) |
| EA11 | Point 4 : le cadre dans l'adresse | en attente | transformé : contexte partagé (magasin de contexte) | C0b (v1) |
| EA12 | Point 4 : lot D (règles : Géoportail de l'urbanisme, Géorisques, ANCT) | en attente (HC13, HC14, HC112) | gardé | C2 (proposé) |
| EA13 | Point 4 : lot F (secteur et parcelle) | en attente (HC05) | gardé | C2 (proposé) |
| EA14 | Point 4 : registre des échéances légales | en attente | transformé : registre des obligations | C3 (v1) |
| EA15 | Point 4 : autres planches ; lectures pour les autres couches ; graphiques compacts pour les autres questions | en attente | déplacé vers le nouveau socle : aucune interface sur l'ancienne carte (B3) | C1 (proposé) |
| EA16 | Point 4 : types de l'annuaire non rattachés ; équipements publics (écoles, santé) ; lieux des autres sources (friches, risques, projets aidés) | en attente | gardé ; avec la BPE géolocalisée et FINESS (HC24, HC25) | C2 (v1) |
| EA17 | Point 4 : la BPE pour « Les services du quotidien sont-ils proches ? » (`services/proximite`) | en attente | gardé ; populations concernées, distances, isochrones | C2 (v1) |
| EA18 | Point 4 : bâtiments et cadastre au palier des rues | en attente (HC04, HC05) | gardé | C2 (proposé) |
| EA19 | Point 4 : séances avec des agents | en attente | gardé : méthode, à chaque cycle | en continu (proposé) |
| EA20 | Point 4 : les groupements et le contrôle du département dans sa fiche | en attente | transformé : fiche d'objet unique | C1 (v1) |
| EA21 | Point 4 : les marchés publics comme relations contractuelles (titulaires des marchés des acheteurs du territoire) | en attente (données S352 chargées) | transformé : relations de la table unique | C1 (v1 : « lire et relier ») |
| EA22 | Point 4 : délégations de service public et concessions (SISPEA pour l'eau) | en attente (HC82, HC101) | gardé | C1 (proposé) |
| EA23 | Point 4 : liens vers Légifrance et date de version des articles | en attente (HC96, **bloquée, accès**) | déplacé | C3 (v1) |
| EA24 | Point 4 : les circuits du département | en attente | gardé ; relecture par un juriste (v1, 7.8) | C1 (proposé) |
| EA25 | Point 4 : délibérations publiées (format SCDL), circuit réel à côté du circuit légal | en attente (HC97) | gardé | C1 (proposé) |
| EA26 | Point 4 : les 40 sources de priorité 1 restantes (six fiches bloquées, dates SIRENE, 33 sources sans fiche) | en attente (section 2) | gardé : acquisition en parallèle (B3) | selon chaque source (section 2) |
| EA27 | Point 5 : tableau de bord complet, cadrans par famille, « ce qui a changé », « mon suivi » | en attente (décision 3) ; « en partie » dans `ATTENTES` (section 2) | transformé : la v1 **écarte** le tableau de bord en tuiles (`05`, ligne « Tableau de bord en tuiles KPI ») ; « ce qui a changé » au C3, « mon suivi » au C2 (proposé) | C2 et C3 |
| EA28 | Point 6 : « quoi de neuf depuis une date » et dossier partagé | en attente | transformé : « ce qui a changé » (C3, v1) ; dossiers (C2, v1) ; dossiers entre organisations (C5, v1) | C2, C3, C5 (v1) |
| EA29 | Point 7 : presse locale, « ce qui se dit » (lot 10) | en attente (décision 21 ; B4 non coché) | gardé : collecte en parallèle dès la décision (HC125) | dès la décision de T |
| EA30 | Point 8 : défaillances de la Banque de France, au département | en attente (HC61, « à vérifier ») | gardé : acquisition en parallèle (B3) | C1 (proposé) |
| EA31 | Point 9 : kits 3 à 8 (PLU, artificialisation, PLH, PCAET, convention territoriale globale, risques) | en attente (décision 6) | déplacé : « Mes dossiers », disposition « Préparer » | C2 (v1 : « Réutilise : kits ») |
| EA32 | Point 10 : obligations et seuils publiés | en attente (décision 5) | déplacé ; « en partie » dans `ATTENTES` (espace des seuils réglementaires) | C3 (v1) |
| EA33 | Point 11 : visages et comptes officiels des parlementaires | en attente ; **bloqué** (licence, décision 13 ; HC118, HC119) | gardé ; initiales en attendant | dès l'accord (proposé) |
| EA34 | Point 12 : bâtiments de l'IGN en volume | en attente (HC04) | gardé ; relief du bâti au plus fort zoom seulement | après le C2 (proposé ; v1 : « plus tard ») |
| EA35 | Point 13 : pièces locales pour un premier territoire | en attente ; mécanisme prêt (TR10) | gardé | C4 (v1) |
| EA36 | Point 14 : la salle unique en neuf étapes | en attente (décision 26) | transformé : étapes réparties ci-dessous | voir EA37 à EA45 |
| EA37 | Étape 1 : le rail des questions et la réponse ordonnée | en attente ; en partie construit (questions de thème, TR13) | transformé : disposition « Explorer » | C1 (proposé) |
| EA38 | Étape 2 : les fiches d'entités, la pile et l'empreinte sur la carte | en attente ; en partie construit (fiche ancrée, TR35) | transformé : fiche d'objet unique | C1 (v1) |
| EA39 | Étape 3 : la barre de commande | en attente (l'index existe, TR43) | transformé : recherche unifiée | C1 (v1) |
| EA40 | Étape 4 : le dossier dans l'adresse, « Produire » et « Présenter » | en attente | transformé : contexte partagé (C0b) ; dossiers (C2) | C0b et C2 (v1) |
| EA41 | Étape 5 : la lentille « Qui agit » | construit, à valider par T (décision 47 ; TR34) | transformé : lentille compétences | C1 (v1) |
| EA42 | Étape 6 : la frise du temps et « Depuis le… » | en attente | transformé : frise (C2) ; « ce qui a changé » (C3) | C2 et C3 (v1) |
| EA43 | Étape 7 : les missions « Je prépare… » | en attente | transformé : disposition « Préparer » et dossiers | C2 (proposé) |
| EA44 | Étape 8 : fusion des trois cartes ; « Analyser » devient le mode expert | en attente | transformé : un seul composant de carte | C0b (v1) |
| EA45 | Étape 9 : « À regarder » | en attente (affichage et seuils) | transformé : signaux validés, enjeux signés dans l'atelier seulement (B1) | C3 (v1) |

#### Demandes de T marquées « en partie » ou « prévu » (`ATTENTES.md`, section 2), non couvertes ci-dessus

| Id | Demande | État | Sort en v2 | Cycle |
|---|---|---|---|---|
| EA46 | Les projets et investissements publics : entreprises liées, travaux lancés et à venir (15 nov) | en attente ; en partie : aides DETR et DSIL, marchés notifiés ; BOAMP, Fonds vert et fonds européens à charger (HC102 à HC104) | gardé : acquisition en parallèle (B3) | C1 et C3 (proposé, section 2.2) |
| EA47 | Les médias du territoire (16 nov) | en attente, avec la presse (EA29) | gardé : idem EA29 | dès la décision de T |
| EA48 | L'export sourcé et la veille, manques relevés par l'analyse des postes (16 nov) | en attente | transformé : export avec preuve (C2) ; veille par « ce qui a changé » (C3) | C2 et C3 (v1) |
| EA49 | Des interfaces réfléchies et élégantes (6 nov) | en attente : « en continu » | gardé : critère de chaque cycle | en continu |

Hors périmètre par décision de T, et gardé comme tel : la prédiction du climat (projections DRIAS, HC95).

### 3.3 Les décisions 1 à 62 (`ATTENTES.md`, section 4)

Ce sont des décisions **qui attendent T** ; aucune n'est retirée. Sort par défaut : **gardée tel quel**, versée au
registre des décisions prévu par l'arbitrage E5 (`ATTENTES.md` scindé en vision, registre des décisions et feuille de
route). Les autres sorts sont dits.

| N° | Objet | État | Sort en v2 |
|---|---|---|---|
| 1 | Questions de la première exécution (FI1 à FI3, épargne négative, L02, Q01, S033, outre-mer, protocole de l'INP) | attend T | gardée |
| 2 | Seuils provisoires (anomalies, évolutions, divergents, classe « 0 ») | attend T ; appliqués à titre provisoire | déplacée au C3 : signaux validés (v1) |
| 3 | Champ « sens », vocabulaire « atouts et points de vigilance », points signalés publics, seuils de « ce qui a changé » | attend T | transformée : B1 garde les enjeux signés **dans l'atelier seulement**, sans score ; à rapprocher (section 5) |
| 4 | Vues détaillées et couche de densité hors du registre | attend T | transformée : un registre de spécifications (v1, 5) (proposé) |
| 5 | Registre des obligations (neuf questions) | attend T | déplacée au C3 (v1 : prérequis du cycle 3) |
| 6 | Kits : ordre, relecture, double vérification | attend T | déplacée au C2 (dossiers) |
| 7 | Noms et ordre des familles de thèmes et des dimensions | attend T | gardée |
| 8 | F-CAR-02 révisée (aplats partout) | attend T (report au dossier de conception) | transformée : exception des symboles proportionnels pour les effectifs (C3, D5) |
| 9 | Autres questions de lot ouvertes ; `outils.yaml` et glossaire à relire | attend T | gardée |
| 10 | Familles de nuances et couleurs | attend T | gardée |
| 11 | Couche « vote des électeurs » (législatives 2024) | attend T (HC117) | gardée |
| 12 | Sénateurs : répertoire (2020) ou résultats de 2026 | attend T | gardée |
| 13 | Photos des parlementaires ; comptes officiels | attend T ; **bloquée** (licence) | gardée (HC118, HC119) |
| 14 | Conseillers départementaux : licence des résultats de 2021 | attend T ; **bloquée** (licence) | gardée (HC115) |
| 15 | Familles des catégories (sol dominant, orientation agricole, secteurs) | attend T | gardée |
| 16 | « Ce qui distingue » affiché deux fois | attend T | gardée ; probablement sans objet : l'onglet Profil n'est plus dans la salle ; à clore par T (proposé) |
| 17 | 61 Mo de vignettes non recompressées | attend T | transformée : budgets de poids (v1, 7.4) au C0b |
| 18 | Explorateur à 3,3 s, poids du site, licence ODbL des contours | attend T | transformée : MapLibre et PMTiles (D1) ; la licence ODbL reste à trancher |
| 19 | Fondements de `politiques.yaml`, règle des projets DETR et DSIL, annuaire, familles de provenances | attend T | gardée ; sert la lentille compétences (C1) |
| 20 | BANATIC : développement économique coché pour 1 groupement sur 19 | attend T | gardée ; règle de droit pour les compétences obligatoires (C1) |
| 21 | Presse locale : médias, rubriques, conservation | attend T (B4 non coché) | gardée ; collecte dès la décision |
| 22 | Marchés : nommer les titulaires, et à partir de quel montant | attend T ; appliquée à titre provisoire | gardée |
| 23 | Procédures collectives : nombres ou noms | attend T ; appliquée à titre provisoire (nombres) | gardée |
| 24 | Ordre de développement des atouts | attend T | transformée : remplacée par l'ordre des cycles (A6) (proposé) |
| 25 | Avis de l'expert de la Côte-d'Or (H4) | attend l'expert | gardée ; dépendance extérieure (v1, 7.8) |
| 26 | La salle unique et ses sept questions | en partie tranchée par T le 17 nov | transformée : trois espaces (C1) et salle MapLibre ; neuf étapes réparties (EA37 à EA45) |
| 27 | Espace « Comparer » : garder, réduire ou retirer | attend T | transformée : capacité transversale « comparer » (C1) |
| 28 | mon-maire.fr : demander l'accord ou s'en tenir aux sources ouvertes | attend T ; **bloquée** (licence) | gardée (HC121) |
| 29 | Âge, sexe et profession des élus non chargés | attend T | gardée ; agrégats seulement (v1, 2.6) |
| 30 | Tranches d'effectif ; listes d'activités par politique | attend T | gardée |
| 31 | Conseillers communautaires non nommés par le répertoire | attend T | gardée |
| 32 | Seuils des carreaux de 200 m ; CORINE en quatre familles | attend T | gardée ; calques du C0b |
| 33 | Source des marchés : fichier consolidé tiers | attend T ; appliquée à titre provisoire | gardée |
| 34 | Acheteurs retenus | attend T ; appliquée à titre provisoire | gardée |
| 35 | Lecture du fichier consolidé (doublons) | attend T ; appliquée à titre provisoire | gardée |
| 36 | L'onglet « Territoire » comme base cartographique tactique | attend T | transformée : la salle MapLibre et ses quatre dispositions ; mémoire de terrain partagée aux dossiers (C2) et aux dossiers entre organisations (C5) (proposé) |
| 37 | Lecture des balances de la DGFiP | attend T ; appliquée à titre provisoire | gardée ; lentille finances |
| 38 | Fonctions M57 rattachées aux politiques | attend T (brouillon) | gardée ; lentille finances |
| 39 | Versement mobilité : lecture des taux | attend T | gardée |
| 40 | Transports publics ; autocars à longue distance | attend T | gardée (HC80) |
| 41 | Répartitions en 101 couches | attend T | gardée ; couches en tuiles au C0b |
| 42 | Carte tactique de l'onglet « Territoire » | construite, puis remplacée (décision 44) | remplacée ; son principe « la plateforme rapproche, l'agent conclut » est repris par B1 |
| 43 | Refonte de la carte tactique, sept principes | **tranchée par T** le 18 nov au soir ; maquette v2 rejetée | gardée : les sept principes restent des règles |
| 44 | Lieux du thème (`acteurs-carte.yaml`) | attend T | gardée |
| 45 | Questions de chaque thème (`sous-themes.yaml`) | attend T | gardée ; le texte dit 25 questions, le registre en compte 27 (section 5) |
| 46 | Carte seule, bandeau, infobulles | attend T | gardée ; portée sur la nouvelle carte (C5) |
| 47 | « Qui tient la compétence » | attend T | transformée : lentille compétences (C1) |
| 48 | Fiche ancrée | attend T | transformée : fiche d'objet unique (C1) |
| 49 | Fenêtre « Acteurs » | attend T et un juriste | transformée : disposition « Acteurs » (C1) |
| 50 | Fenêtre liée au thème ; données de l'Urssaf | attend T | transformée : disposition « Acteurs » (C1) |
| 51 | Blasons et logos | attend T et un juriste | gardée |
| 52 | Inscrits à France Travail (S359) | attend T | gardée ; vue réécrite en spécification (C2) |
| 53 | Parc des bailleurs sociaux (S360) | attend T | gardée ; idem |
| 54 | Naissances, décès, solde naturel (S367) | attend T | gardée ; idem |
| 55 | Huit fiches de sources préparées | attend T | gardée (section 2.4) |
| 56 | Migrations résidentielles (S368, partie A) | attend T | gardée ; idem 52 |
| 57 | Taux votés de la fiscalité locale (S363, forme A) | attend T | gardée ; idem 52 |
| 58 | Ordre des prochaines sources ; lots 10 à 12 | attend T | transformée : acquisition en parallèle (B3) ; ordre à reprendre dans la feuille de route de la v2 (proposé) |
| 59 | Comptes OFGL des groupements et du département (S369, S370) | attend T | gardée ; idem 52 |
| 60 | Établissements ouverts et fermés (SIRENE) | attend T | gardée ; idem 52 |
| 61 | Sphères de l'économie, procédures collectives | attend T | gardée ; idem 52 |
| 62 | Conception d'Atlas, D1 à D12 | attend T | transformée : D1 à D12 deviennent les arbitrages de `08` (tableau ci-dessous) |

Correspondance des décisions D1 à D12 (décision 62) et des arbitrages de `08` :

| Décision 62 | Arbitrage de `08` | Remarque |
|---|---|---|
| D1 nature d'Atlas | A1 | — |
| D2 moteur de carte | D1 | `08` ajoute « derrière un interrupteur » |
| D3 trois espaces | C1 et C2 | `08` ajoute les quatre dispositions |
| D4 posture « agir » | B1 | — |
| D5 symboles proportionnels | C3 | — |
| D6 stockage et serveur | D2 | — |
| D7 identité | D3 | — |
| D8 données internes | A5 | — |
| D9 national, puis département par département | A4 | — |
| D10 ordre des cycles | A6 | — |
| D11 noms | A7 | — |
| D12 committer le travail depuis le 18 nov | E1 | dépassée dans les faits : le travail est committé le 26 nov à 23 h (section 5) |

Les arbitrages A2, A3, B2, B3, B4, C4, C5, C6, D4, D5, D6, E1 bis et E2 à E7 n'ont pas de décision numérotée dans
`ATTENTES.md`.

## 4. Totaux

Comptés par un script sur les tableaux de ce fichier, ligne à ligne. Le tableau des familles (2.1) et celui des couches
(2.3) ne sont pas comptés : ils renvoient à des lignes déjà comptées.

### Sources

| État | Sous contrat (section 1) | Hors contrat (2.2) | Parties de fiches (2.4) | Total |
|---|---|---|---|---|
| chargée et publiée | 103, dont 12 à valider par T (S356 à S360, S363, S367 à S372) | — | — | 103 |
| chargée non publiée | 1 (S306) | — | — | 1 |
| contrat proposé | — | — | 2 (S363-CFE, S368-B) | 2 |
| fiche préparée | — | — | 2 (S363-C, S368-C) | 2 |
| bloquée | — | 10 | 6 | 16 |
| évoquée seulement | — | 116 | 1 (S368-D) | 117 |
| **Total** | **104** | **126** | **11** | **241** |

Les 16 sources bloquées, par raison :

| Raison | Nombre | Lignes |
|---|---|---|
| accès (pas de fichier ouvert, ou compte requis) | 5 | HC55, HC62, HC96, HC108, S365 |
| licence | 6 | HC115, HC118, HC121, HC122, S363-B, S364 |
| accès et licence | 1 | S362 |
| décision de T | 2 | S361 (afficher ou non), HC95 (hors périmètre) |
| décision et licence | 1 | S366 |
| données personnelles | 1 | HC50 |

Les six fiches bloquées que cite `ATTENTES.md` (section 5, point 4) sont toutes là : loyers (S361), dotations (S364),
professionnels de santé (S366), MaPrimeRénov' (S365), demande de logement social (S362), bases d'imposition (S363-B).
Les projets de T le sont aussi : presse locale (HC125), BOAMP (HC102), Fonds vert (HC103), fonds européens (HC104),
Banque de France (HC61).

Doublons : aucun identifiant n'apparaît deux fois. Deux lignes recouvrent une fiche et le disent : HC49 (parties écartées
par la fiche S366) et HC116 (citée par la fiche S364). Les doublons du cahier sont regroupés en 2.1.

Cycle proposé : la version 1 ne place que neuf familles (section 0). Pour presque toutes les autres sources à charger,
le cycle est **proposé, à valider par T**.

### Travaux

| | Construit et vérifié | Construit, à valider par T | En attente | Abandonné ou remplacé | Total |
|---|---|---|---|---|---|
| Construit (3.1, TR01 à TR69) | 36 | 24 | 1 | 8 | 69 |
| Ce qui attend (3.2, EA01 à EA49) | — | 1 | 48 | — | 49 |

| Sort en v2 | Construit (3.1) | Ce qui attend (3.2) | Décisions (3.3) |
|---|---|---|---|
| gardé tel quel (y compris gardé en archive, ou en acquisition parallèle) | 33 | 19 | 43 |
| transformé | 31 | 24 | 15 |
| déplacé | 4 | 6 | 3 |
| remplacé | — | — | 1 (décision 42) |
| sans suite (déjà remplacé) | 1 (TR56) | — | — |
| **Total** | **69** | **49** | **62** |

Les 62 décisions attendent toutes T, sauf la 43 (tranchée le 18 novembre au soir), la 26 (en partie tranchée le
17 novembre) et la 42 (construite, puis remplacée). Sept sont appliquées à titre provisoire (2, 22, 23, 33, 34, 35,
37) ; trois touchent une source bloquée par sa licence (13, 14, 28).

## 5. Incohérences et lacunes

1. **Le travail est committé, mais les documents disent le contraire.** `ATTENTES.md` (section 2) dit de nombreux
   travaux « pas encore committés » ; la décision 62 (sa décision D12 de la version 1) compte « 80 commits » ; `08` (E1) dit « rien n'est
   committé depuis le 18 novembre à 10 h 44 ». Le dépôt comptait 85 commits sur `main` le 27 novembre, dont cinq le 26 novembre à
   23 h ; la version 2 est committée depuis le 28 novembre sur la branche `conception-v2` (`b7ab254`). L'arbitrage E1
   et la décision D12 de la version 1 sont dépassés dans les faits ; E1 bis (dépôt distant) reste ouvert.
2. **25 ou 27 questions.** La décision 45 et `ATTENTES.md` (section 2, demande du 20 novembre) parlent de 25
   questions ; `contenus/sous-themes.yaml` en compte 27. Les deux ajouts sont probablement `population/arrivees`
   (décision 56) et `institutions/fiscalite` (décision 57).
3. **Le tableau de bord.** `ATTENTES.md` (section 5, point 5) demande un tableau de bord complet, avec des cadrans par
   famille ; la version 1 (`05`) écarte le « tableau de bord en tuiles KPI ». À trancher par T.
4. **Les points signalés en public.** La décision 3 pose leur affichage public ; l'arbitrage B1 garde les enjeux
   signés dans l'atelier seulement. À rapprocher.
5. **La salle unique.** La décision 26 est en partie tranchée le 17 novembre (« pas de salle unique, mais deux
   espaces ») ; `ATTENTES.md` (section 5, point 14) garde « la salle unique en neuf étapes » ; la version 1 propose
   trois espaces. Trois états du même sujet coexistent.
6. **Trois ordres concurrents.** L'ordre de la section 5 d'`ATTENTES.md` (« reste celle du prototype »), l'ordre des
   sources de la décision 58 et l'ordre des atouts (décision 24) coexistent avec les cycles de la version 1. Aucun
   n'est validé par T.
7. **Du code et des données sans usage.** `CarteTactique` (2 588 lignes) et `SchemaLiens` (264 lignes) ne sont
   importés nulle part ; la route `tactique/[dossier]/[slug].json` et le dossier publié `tactique/` existent encore.
   S306 est chargée et lue nulle part.
8. **Des contrôles manquants.** Onze sources n'ont aucune ligne dans `donnees/verification.yaml` (S313, S316, S324 à
   S328, S341, S357, S371, S372) ; vingt ne sont citées que dans `meta.json`, jamais dans une page.
9. **Un site construit périmé.** `site/build/` date du 16 novembre ; la mesure de l'INP (« moins de 200 ms sur les
   quatre pages mesurées ») est antérieure à la salle des cartes et à la fenêtre « Acteurs ».
10. **Une parité avec ce qui n'est pas validé.** Le critère du cycle 0 bis (« Montbard et Dijon identiques à l'onglet
    Carte actuel ») reprendrait des choix encore « à valider par T » (décisions 44 à 50). Il faut que T valide ou
    corrige ces choix avant la migration, ou que la parité porte sur une liste.
11. **Des cycles presque tous proposés.** La version 1 ne place que neuf familles de données. Les 126 sources hors
    contrat ont, sauf exception, un cycle « proposé ».
12. **La presse suspendue.** L'arbitrage B4 n'est pas coché et la décision 21 attend. La presse locale (HC125, lot 10) a
    une forme proposée (titres et liens, rubrique « Ce qui se dit ») et un cycle proposé (C1), suspendus à V2-08 et à
    la décision 21.
13. **Des comptes non recomptés.** `ATTENTES.md` (section 5, point 4) dit « 40 sources de priorité 1 », dont « 33
    sources sans fiche ». Cet inventaire ne les a pas recomptées une à une contre la note des sources.
14. **La décision 16 probablement sans objet.** « Ce qui distingue » apparaissait sous la carte et dans le Profil ;
    l'onglet Profil n'est plus dans `SalleDesCartes`. À clore par T.
15. **Les noms de familles du cahier.** « data.gouv.fr » y figure comme une source ; c'est une plateforme (35 contrats
    en mode `datagouv`, 37 avec les deux contrats `url` qui pointent vers data.gouv.fr).

## 6. Ce qui n'a pas pu être vérifié

- **L'écran.** Aucune page n'a été ouverte dans un navigateur. L'aspect, la parité visuelle et le comportement de la
  salle, de la fenêtre « Acteurs » et des graphiques ne sont pas vérifiés.
- **Les sources hors contrat.** Ni producteur exact, ni licence, ni adresse, ni disponibilité n'ont été vérifiés sur
  un fichier, sauf dans les fiches de `propositions/preparation-sources/`. Rien n'a été téléchargé.
- **Les tests.** Seuls les 408 tests rapides ont tourné (`-m "not chaine"`). Les tests lents de la chaîne et les quatre
  fichiers de tests JavaScript n'ont pas tourné.
- **Les performances.** Ni l'INP ni le poids n'ont été mesurés à nouveau.
- **Le droit.** Les circuits de la fenêtre « Acteurs », les règles des blasons et logos, la licence ODbL des contours
  et celle des professionnels de santé n'ont été relus par aucun juriste.
- **Les commits du 26 novembre.** Le dépôt ne dit pas si T a autorisé ces commits ; les « 114 fichiers » cités par E1
  n'ont pas été recomptés.
- **Le classeur H4.** Le fichier existe (6 novembre, non versionné) ; son contenu n'a pas été ouvert.
- **Les autres pièces de la version 2.** `v2/maquettes/`, `v2/matrice-couverture.md` et `v2/recherches/` n'ont pas été
  lus ; ce sont des livrables de la version 2, pas des travaux antérieurs.
- **Les comptes d'`ATTENTES.md`.** Les « 40 sources de priorité 1 » et « 33 sources sans fiche » ne sont pas recomptés
  (section 5, point 13).
