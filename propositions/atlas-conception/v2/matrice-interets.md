# Matrice des intérêts (conception d'Atlas, version 2)

Pièce du livrable L1 (`08-prompt-version-2.md`, section 5). Elle répond à l'exigence de qualité n° 3 (section 4 bis) :
chaque objet, fonction, composant d'écran, question et source doit avoir **au moins dix intérêts directs**, chacun
rattaché à un parcours, une question, une fonction ou un utilisateur nommé. Un élément sous le seuil est fusionné,
enrichi ou justifié en une phrase.

Établie le 28 novembre 2026, à partir du seul dépôt. Proposition à valider par T. Ce document ne modifie ni le site,
ni un registre, ni un seuil, ni une règle. Les codes (U, P, CA, DI, LE, modules, zones, cycles) sont ceux de
`referentiel-commun.md` ; aucun code nouveau n'est créé.

## Plan

0. Ce qui a été lu
1. Méthode et règles de comptage
2. Les objets (28 lignes)
3. Les capacités et les fonctions : capacités transversales, dispositions, lentilles, 25 modules (42 lignes)
4. Les composants d'écran : les 21 zones de la maquette
5. Les 27 questions
6. Les sources : les 104 sources sous contrat, puis les sources hors contrat par famille
7. Le bilan : éléments par verdict, éléments sous le seuil et leur sort, enseignements pour la feuille de route

## 0. Ce qui a été lu

| Fichier | Ce qu'on en tire ici |
|---|---|
| `v2/referentiel-commun.md` | Les codes U1 à U10, P1 à P11, CA-*, DI-*, LE-*, les 25 modules, les 21 zones, les cycles |
| `02-modele-de-connaissances.md`, section 2.2 (et 2.3 à 2.6) | Les objets, leurs sources, leurs usages et leurs limites |
| `06-parcours.md` | Les dix points de P1 à P10 : données, interactions, analyses, relations, décisions ; la matrice 6.11 |
| `v2/01-fond.md`, section 1.3 et 1.4 | Le besoin de U7, U8, U9 et leurs parcours (P11 pour U7 ; P2 et P10 pour U8 ; P4 et P7 pour U9) ; le contenu de la fiche « rendez-vous » ; le protocole de séance (H7 : deux secrétaires de mairie, un maire, un DGS) ; le calendrier des échéances (1.7) |
| `v2/02-design.md`, sections 2.7, 2.10, 2.12 | Les sorties de chaque disposition, les exports et leur preuve, la frontière du compte |
| `v2/carte-imbrication.md`, sections 2 à 4 | Les objets servis par chaque question ; la source de chaque couche ; la correspondance des capacités et des modules ; les liens « nourrit » et ceux qui manquent |
| `v2/maquettes/architecture.js` | Les 25 modules (rôle, données, `nourrit`) et les 21 zones (module, données) |
| `v2/defendabilite.md` | Ce qui est un actif difficile à reproduire (section 7) |
| `v2/inventaire-conservation.md`, sections 1 à 3 | L'état et la place proposée de chaque source et de chaque travail |
| `donnees/sorties/site/cartes/questions.json` (registre `contenus/sous-themes.yaml`) | Les 27 questions : couches, lieux par rôle, politiques, séries, lectures, jauges |
| `contenus/dimensions.yaml` | Les métiers et les documents (`usages`) de chaque thème |
| `contrats/sources.yaml` | Nom, producteur, géographie des 104 sources (le contrat n'a pas de champ « usage » : l'usage est lu dans l'inventaire et dans la carte d'imbrication) |
| `propositions/kits-documents.md` | Les huit kits : destinataires (« Pour qui »), données mobilisées, manques |
| `propositions/postes-besoins-fonctions.md` | Les dix postes, les cinq besoins et les postes qu'ils concernent |
| `04-experience.md`, `05-analyse-et-rigueur.md` | Les représentations et leurs limites (4.5), le contexte (4.6), les états (4.8) ; les opérations (5.1), les risques de la rigueur (5.4) |

## 1. Méthode et règles de comptage

### 1.1 Ce qui compte comme un intérêt

Un intérêt est **une entrée d'une colonne**. Le total d'une ligne est la somme des entrées de ses huit colonnes. Une
entrée ne compte que si le lien se lit dans un fichier de la section 0 ; sinon elle est exclue, ou écrite « (à
vérifier) » et **non comptée**.

| Colonne | Une entrée compte quand… |
|---|---|
| **Utilisateurs (U)** | l'utilisateur porte un parcours que l'élément sert (table 1.2) ; ou son métier est nommé pour le thème de la question (`dimensions.yaml`, `metiers`), ou il est le destinataire d'un kit que l'élément alimente (table 1.3) ; ou, pour U7, U8 et U9, l'élément figure dans son besoin écrit (`01-fond.md`, 1.3) ; ou il est cité par le protocole de séance (`01-fond.md`, 1.4). **U10** n'est compté que pour un élément de l'étage public qui répond à un besoin d'habitant nommé par une question (`cohesion/droit`, `services/*`, lieux « guichet ») ou qui sert la transparence (provenance, élus publiés, déclarations publiées). |
| **Parcours (P)** | l'élément figure dans l'un des dix points du parcours (`06-parcours.md`) ou dans sa colonne de la matrice 6.11. P11 n'a pas encore ses dix points : il compte seulement pour ce que `01-fond.md` (1.3) met dans la fiche « rendez-vous » (la commune en une phrase, les trois chiffres, les compétences et qui les tient, les projets aidés DETR et DSIL, les échéances, les élus en fonction) et pour l'export qui la produit. |
| **Questions** | l'élément est une couche, un lieu, une politique ou une série de la question (`questions.json`), ou la carte d'imbrication (2.4) ou l'inventaire (colonne « Place proposée ») l'y rattache. **Pour une fonction ou une zone**, la question compte quand la fonction porte un champ de la question : sa définition et le rail (CH-QUEST, DI-EXP, zone `questions`) ; ses couches et ses lieux (PU-CARTE et la zone `carte`) ; ses séries (CA-TEMPS, PU-TEMPS, zones `serie` et `frise`) ; ses politiques (LE-COMP, DI-ACT, CH-GRAPHE, PU-COMP) ; ses politiques et les rôles de ses lieux (zone `decisions`) ; ses lectures (PU-PANNEAU, zone `synthese`). Une fonction ou une zone qui lit n'importe quelle couche affichée sans champ propre (légende, survol, répartition, comparaison, tableau, export, calcul) ne compte aucune question : elle compte ses parcours. |
| **Fonctions nourries** | le code CA-*, DI-*, LE-* ou le module est relié à l'élément par `architecture.js` (`nourrit`, zones), par la carte d'imbrication (sections 3 et 4) ou par l'inventaire. Un lien que la carte d'imbrication marque « à ajouter » compte, car il est justifié par un document ; un lien qu'elle marque « à vérifier » ne compte pas. |
| **Décisions éclairées** | la décision est dans la liste fermée 1.4, avec son ancrage. |
| **Documents alimentés** | le document est dans la liste fermée 1.4, avec son ancrage. |
| **Risques réduits** | le risque est dans la liste fermée 1.4, avec sa source, et l'élément y oppose une parade écrite (règle, état, méthode). |
| **Données valorisées** | la source (S…, HC…) ou le fichier publié est rendu utilisable par l'élément : lu, relié, comparé ou montré par lui. |

**Pas de doublon.** Un même intérêt n'apparaît qu'une fois sur la ligne : une décision n'est pas répétée en document
(le rapport d'orientation budgétaire est un document ; les orientations budgétaires votées ne sont pas comptées en
plus) ; une source comptée en « Données » ne l'est pas ailleurs ; un utilisateur n'est compté qu'une fois même s'il
porte plusieurs parcours de la ligne. Le script qui calcule les totaux refuse une ligne où la même entrée figure
dans deux colonnes.

**Directs seulement.** Un module de la chaîne ne sert aucun utilisateur directement : sa colonne U reste vide, et ses
décisions et documents aussi ; ses intérêts sont les parcours qui nomment son produit, les fonctions qu'il nourrit,
les risques qu'il réduit et les données qu'il valorise. Un élément n'hérite pas des intérêts de ce qu'il nourrit.

### 1.2 Qui porte chaque parcours

Le référentiel nomme les utilisateurs et les parcours sans les relier, sauf pour l'État (`01-fond.md`, 1.3). Les
porteurs de P1 à P10 sont **proposés ici, à valider par T** ; chacun cite ce qui le justifie.

| Parcours | Porteurs | Pourquoi |
|---|---|---|
| P1 | U4 | Entrée par la CC du Montbardois (06, 6.1) ; dossier de subvention (pratique 2, besoin 4 : postes 4 et 6) |
| P2 | U4, U8 | « Qui pourrait porter une antenne » : commune, intercommunalité (06, 6.2) ; U8 d'après `01-fond.md` (1.3) |
| P3 | U2, U3 | « Que va changer le vieillissement pour la commune » (06, 6.3) ; métiers du thème population : élus, direction générale (`dimensions.yaml`) |
| P4 | U1, U9 | « Chercher qui est compétent et qui appeler » (pratique 5 ; besoin 3 : postes 1 et 2) ; U9 d'après `01-fond.md` |
| P5 | U2, U3 | « Position de la commune en réunion » (06, 6.5) ; le DGS « conseille les élus » (poste 1) |
| P6 | U3, U6 | Résultat « annexe du ROB » ; le kit ROB est « pour Finances, DGS » (`kits-documents.md`) |
| P7 | U4, U9 | Poste 6 « urbanisme et planification » ; U9 d'après `01-fond.md` |
| P8 | U3, U4 | Entrée par l'intercommunalité, disposition Acteurs (06, 6.8) |
| P9 | U2, U3, U6 | « Le choix revient aux élus » (06, 6.9) ; besoin 5 « anticiper » : postes 1 et 5 |
| P10 | U4, U8 | Poste 4 « chef de projet de territoire (Petites villes de demain) » ; U8 d'après `01-fond.md` |
| P11 | U7 | Référentiel ; `01-fond.md` (1.3) |

**Conséquence, dès la méthode** : U1 (secrétaire de mairie, prioritaire au cycle 1) ne porte qu'un parcours, P4, et
U5 (analyste) aucun. Ils sont comptés surtout par les règles des métiers, des besoins et de la séance H7 (1.3). C'est
un manque des parcours, repris au bilan (7.4).

### 1.3 Postes, besoins, kits et métiers rapportés aux codes U

Les dix postes de `postes-besoins-fonctions.md` ne portent pas les codes du référentiel. La correspondance retenue :

| Poste | Code | Remarque |
|---|---|---|
| 1 Directeur général des services | U3 | — |
| 2 Secrétaire général de mairie (petites communes) | U1 | — |
| 3 Directeur ou collaborateur de cabinet | **aucun** | **Code manquant, signalé** : le référentiel n'a pas de code pour le cabinet |
| 4 Chef de projet de territoire (Petites villes de demain, contrats avec l'État) | U4 | Rapprochement : le chef de projet peut être communal (à vérifier) |
| 5 Responsable des finances | U6 | — |
| 6 Urbanisme et planification | U4 | Rapprochement : U4 nomme « habitat » |
| 7 Développeur économique (intercommunalité) | U4 | — |
| 8 Directeur de l'action sociale ou du CCAS | **aucun** | **Code manquant, signalé** : c'est le destinataire du kit ABS (« CCAS, CIAS ») et du test H5 |
| 9 Transition écologique et mobilités | U4 | Rapprochement : U4 nomme « mobilité » |
| 10 Chargé d'études, d'observatoire ou d'évaluation | U5 | — |

**Besoins** (section 2 du même fichier), utilisés pour les capacités, les lentilles, les dispositions et les modules
de l'étage public et de l'atelier : besoin 2 « se situer » (postes 1, 4, 5, 10 : U3, U4, U6, U5) ; besoin 3 « savoir
qui fait quoi » (postes 1, 2, 3, 4 : U3, U1, U4 ; le poste 3 n'a pas de code) ; besoin 4 « produire sans repartir de
zéro » (postes 2, 4, 5, 6, 8, 9 : U1, U4, U6 ; le poste 8 n'a pas de code) ; besoin 5 « anticiper et rester à jour »
(postes 1, 5, 6, 8 : U3, U6, U4). Le besoin 1 (« lire vite », tous les postes) **n'est pas utilisé** : il donnerait
les mêmes codes à tout élément de lecture, ce serait du remplissage. Les **pratiques** 1 à 10 et les **fonctions
clés** 1 à 10 du même fichier (sections 3 et 4) servent d'ancrage aux décisions et aux documents (liste 1.4) ; elles
ne donnent pas d'utilisateur par elles-mêmes.

**Métiers des thèmes** (`dimensions.yaml`) : population → U2, U3, U4 ; cohésion → U2 ; économie → U2, U4 ;
logement → U2, U4 ; services → U2, U3, U4 ; environnement → U4 ; institutions → U2, U3, U6. Les métiers « action
sociale », « petite enfance et éducation », « politique de la ville », « santé », « numérique », « risques et
sécurité civile », « agriculture » n'ont pas de code (même signalement que le poste 8).

**Kits** (« Pour qui ») : ABS → CCAS et CIAS (aucun code) ; ROB → U6, U3 ; diagnostic de PLU → U4 ; rapport triennal
d'artificialisation → U4 ; PLH → U4 ; PCAET → U4 ; CTG → aucun code ; information sur les risques (DICRIM, PCS) → U3,
U2.

**U5** est compté pour un élément qui rend une donnée comparable, réutilisable ou fine (poste 10 : « des chiffres
fiables, comparables et réutilisables ») : comparaison, séries longues, provenance, export en tableau, Sources et
méthode, données à l'IRIS, au carreau ou en flux.

### 1.4 Les listes fermées

Ces listes évitent le remplissage : une décision, un document ou un risque qui n'y est pas ne compte pas. Chaque
entrée cite son ancrage.

**Décisions éclairées.**

| Décision | Ancrage |
|---|---|
| choix du site | P1 |
| demande de labellisation ; itinérance | P2 (deux décisions) |
| programmation (logement adapté, portage de repas) | P3 |
| à qui s'adresser ; préparer une convention | P4 (deux décisions) |
| position de la commune en réunion | P5 |
| orientations budgétaires | P6 (comptée seulement quand le ROB n'est pas déjà compté en document) |
| faisabilité ; consultation à prévoir | P7 (deux décisions) |
| ouvrir une discussion ; créer une entente | P8 (deux décisions) |
| priorités d'investissement | P9 |
| ajuster le plan d'action | P10 |
| vote des taux | `institutions/fiscalite`, rôle « Votent les taux » |
| attribution d'une subvention d'investissement de l'État ; contrôle de légalité d'un acte | `institutions/etat`, rôle « Représentent l'État » (« contrôle des actes, subventions ») |
| contrôle des obligations de logement social | `logement/acces`, rôle « Aident à se loger » (DREAL, « contrôle des obligations de logement social ») |
| dimensionner une école ou un EHPAD | pratique 9 (`postes-besoins-fonctions.md`) ; capacité « prospective » (05, 5.3) |
| anticiper une obligation de seuil | pratique 8 ; simulation de seuils (05, 5.5) |
| instruire un dossier | besoin de U9 (`01-fond.md`, 1.3) |
| repérer les communes d'un programme, sans classement | besoin de U8 (`01-fond.md`, 1.3) |

**Documents alimentés.**

| Document | Ancrage |
|---|---|
| ABS (analyse des besoins sociaux) | kit 1 ; thèmes population et cohésion ; P3 |
| ROB (rapport d'orientation budgétaire) | kit 2 ; P6 ; thèmes population et institutions |
| diagnostic de PLU | kit 3 ; thèmes population et logement |
| RTA (rapport triennal d'artificialisation) | kit 4 ; thème environnement |
| PLH | kit 5 ; thème logement |
| PCAET | kit 6 ; thème environnement (« plan climat ») |
| CTG (convention territoriale globale) | kit 7 ; thème cohésion |
| DICRIM et PCS | kit 8 ; thème environnement (« plan communal de sauvegarde ») |
| contrat de ville | thème cohésion |
| PEDT (projet éducatif de territoire) | thème population |
| stratégie économique | thème économie |
| plan d'action PVD ou ACV | thème économie (« Petites villes de demain, Action cœur de ville ») ; P10 |
| bilan SRU | thème logement |
| OPAH | thème logement (« opération d'amélioration de l'habitat ») |
| CLS (contrat local de santé) | thème services ; P1 (« contrat local de santé s'il existe ») |
| plan de mobilité | thème services |
| SDAASP (schéma d'amélioration de l'accessibilité des services) | thème services |
| analyse financière | thème institutions |
| dossier de subvention | P1 ; thème institutions ; kit « Produire » (inventaire TR47) |
| note avant une réunion | P5 ; kit « Produire » (TR47) |
| note d'arbitrage | P9 ; sortie de DI-PREP (`02-design.md`, 2.7) |
| fiche « rendez-vous » | P11 (`02-design.md`, 2.10) |
| extrait de diagnostic | sortie de DI-DIAG ; export Word (`02-design.md`, 2.10) |
| matrice des responsabilités | P4 ; sortie de DI-ACT |
| tableau sourcé (CSV) | export (`02-design.md`, 2.10) |
| carte avec légende et source (PNG) | export ; tâche 4 de la séance (« une carte pour le conseil municipal ») |
| diaporama du conseil | export (`02-design.md`, 2.10, C2) |
| liste des contraintes documentées | P7 (résultat) |
| état sourcé des évolutions | P10 (résultat) |

**Risques réduits.**

| Risque (libellé court) | Source |
|---|---|
| secret pris pour un zéro | `CLAUDE.md` (sept états, RG17) |
| valeur devinée | `CLAUDE.md` |
| classement public | `CLAUDE.md` (RG20) |
| aplat d'un effectif | 04, 4.5 |
| effet du découpage | 05, 5.4 |
| erreur écologique | 05, 5.4 |
| valeur descendue trop fin | 05, 5.4 (différences de granularité) |
| petit effectif surinterprété | 05, 5.4 |
| champ de la donnée oublié | 05, 5.4 (biais de sélection) |
| millésimes non comparables | 05, 5.4 |
| comparaison au premier venu | 05, 5.4 (différences structurelles) |
| fausse précision | 05, 5.4 (incertitude) |
| corrélation prise pour une cause | 05, 5.4 |
| poids cachés | 05, 5.4 (pondérations multicritères) |
| se tromper d'autorité compétente | 06, 6.4 ; 02, 2.6 |
| transfert récent ignoré | 06, 6.4 (limites) |
| influence inférée | 02, 2.4 (« ce qu'on ne déduit jamais ») |
| donnée personnelle exposée | `CLAUDE.md` (RG31) ; 02, 2.6 |
| chiffre sans source dans un document | 05, 5.5 (fiche de preuve) |
| perte du contexte | 04, 4.1 et 4.6 |
| analyse reprise sur des données changées | 04, 4.6, règle 7 |
| évolution prise pour un effet | 06, 6.10 |
| contraintes prises pour un certificat d'urbanisme | 06, 6.7 |
| projection communale fabriquée | 06, 6.3 |
| zone d'influence trompeuse | 04, 4.5 (Voronoï) |
| échéance oubliée | 07, 7.8 (cycle 3 : « ne rien rater ») ; `01-fond.md`, 1.7 |
| document refait de zéro | besoin 4 (« produire sans repartir de zéro ») |
| commune fusionnée mal rattachée | 02, 2.5 ; H3 |
| chaîne non reproductible | H1 (`CLAUDE.md`) |
| simulation prise pour une prévision | 02, 2.2 (Scénario) ; 07, 7.8 (cycle 4) |
| recommandation implicite | 07, 7.8 (cycle 4 : « pris pour une recommandation ») ; B1 |
| carte inaccessible | 04, 4.10 (RGAA) ; `02-design.md`, 2.11 |
| surcharge d'indicateurs | 04, 4.10 (« dense mais ordonné ») |
| erreur de droit | 07, 7.8 (cycle 3) ; relecture d'un juriste |
| licence non respectée | inventaire (ODbL, accords préalables, mentions) |

### 1.5 Les verdicts

- **≥ 10** : le seuil est atteint.
- **fusionné avec X** : l'élément est le double d'un autre (mêmes usages) ; ses intérêts sont ceux de X.
- **enrichi par Y** : un ajout précis, écrit dans un document de la version 2 ou de l'inventaire, lui donnerait des
  intérêts vérifiables ; il n'est pas compté tant qu'il n'est pas fait.
- **justifié : …** : une phrase dit pourquoi l'élément reste utile sous le seuil.

Le verdict est donné par le total. Un élément à 10 ou plus peut porter une remarque ; elle est écrite au bilan.

### 1.6 Ce que la méthode ne garantit pas

- La table 1.2 et les rapprochements de 1.3 sont des propositions : si T les change, les colonnes U changent.
- Le total mesure l'étendue des usages, pas leur poids : un intérêt de P1 vaut un intérêt de P10.
- Les sources hors contrat (section 6.2) ne sont pas vérifiées sur un fichier (inventaire, section 2) ; leurs
  intérêts sont ceux que les documents leur donnent, pas ceux qu'un essai a montrés.
- Les totaux sont calculés par un script, ligne à ligne, sur les listes de ce document (hors du dépôt). Le bilan
  (section 7) recompte les lignes publiées.

## 2. Les objets

Les 23 objets de 02 (2.2), les trois natures de 02 (2.3) (contrainte, signal, enjeu ou opportunité), le dossier et la
géographie à façon : 28 lignes. La colonne « Questions » reprend la matrice objets × questions de la carte
d'imbrication (2.2) ; la colonne « Fonctions », sa section 3. Une entrée « #n » (un groupe de questions ou une plage de
sources) compte pour n. Une entrée suivie de « (à vérifier) » est affichée mais n'entre pas dans le total.

| Élément | Utilisateurs (U) | Parcours (P) | Questions | Fonctions nourries | Décisions éclairées | Documents alimentés | Risques réduits | Données valorisées | Total | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| **Territoire** | U1, U2, U3, U4, U5 (IRIS, carreaux), U6, U7 (la commune en une phrase), U8, U9 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 | les 27 questions | CA-CTX, CA-RECH, CA-CMP, CA-TAB, CA-EXPO, CA-SPAT, LE-COMP, LE-FIN, LE-RISQ, CH-REF, CH-PUB, PU-CARTE, PU-CTX | choix du site (P1) ; faisabilité (P7, palier de la parcelle) ; repérer les communes d'un programme (U8) | ABS (IRIS) ; fiche « rendez-vous » | commune fusionnée mal rattachée (table de passage de 36 961 codes, dont 1 992 anciens codes) ; millésimes non comparables (contour daté par millésime, H3) | S001 ; S002 ; S330 ; S351 ; S342 ; S312 ; `communes/` (698) ; `intercommunalites/` (19) ; `departements/` (1) | 76 | ≥ 10 |
| **Équipement** | U2, U3, U4, U9 (P7, monuments), U10 (`services/soins`, `services/proximite`) | P1, P3, P7, P8 | cohesion/formation, economie/emploi, economie/agriculture, environnement/foncier, environnement/risques, environnement/eau, environnement/energie, environnement/patrimoine, population/ages, services/soins, services/proximite | CA-RECH (plus tard), CA-SPAT, CA-TAB, CA-EXPO, DI-EXP, DI-DIAG, CH-PUB, PU-CARTE | choix du site (P1) ; programmation (P3, établissements pour personnes âgées) ; dimensionner une école ou un EHPAD ; ouvrir une discussion (P8) ; créer une entente (P8) | diagnostic de PLU (kit 3) ; CTG (kit 7) ; SDAASP ; CLS (P1) | — | S105 ; S106 ; S331 ; S332 ; S085 ; S356 (`cartes/plan.json`, 97 natures) ; S347 pour les EHPAD et les crèches (objet ou rôle : à trancher par T) (à vérifier) ; HC24 et HC25 (à charger) (à vérifier) | 43 | ≥ 10 |
| **Infrastructure** | U2, U3, U4, U8, U10 (`services/deplacements`, gares) | P1, P2, P5 | economie/navettes, services/deplacements | CA-SPAT (réseau des isochrones), CA-TAB, DI-EXP, CH-PUB, PU-CARTE | choix du site (P1) ; itinérance (P2) ; position de la commune en réunion (P5) | plan de mobilité ; PCAET (kit 6, mobilités) ; note avant une réunion (P5) | zone d'influence trompeuse (isochrones sur le réseau plutôt que Voronoï, 04, 4.5) | S355 ; S356 ; S148 ; `cartes/plan/` | 26 | ≥ 10 |
| **Service** | U2, U3, U4, U8 (carte des France services), U10 (`cohesion/droit`, `services/*`, guichets) | P2, P3 (CCAS) | cohesion/revenus, cohesion/formation, cohesion/droit, economie/emploi, economie/entreprises, environnement/energie, institutions/fiscalite, logement/parc, logement/acces, logement/energie, population/arrivees, population/ages, population/menages, services/soins, services/proximite | CA-RECH, CA-SPAT (P2), DI-EXP, DI-ACT (rangée « services »), CH-PUB, PU-CARTE, PU-COMP | demande de labellisation (P2) ; itinérance (P2) ; repérer les communes d'un programme (U8) | SDAASP | zone d'influence trompeuse (ressorts officiels, 04, 4.5) | S344 ; S311 ; `cartes/acteurs.json` (25 types « guichet », 1 033 organismes posés) | 37 | ≥ 10 |
| **Zonage** | U1, U2 (kit 8), U3 (kit 8), U4, U9 | P1, P4, P7 | environnement/foncier (friches, S079) | LE-RISQ, CA-SPAT (intersections, P7), DI-PREP | faisabilité (P7) ; consultation à prévoir (P7) ; choix du site (P1, contraintes) ; instruire un dossier (U9) | liste des contraintes documentées (P7) ; DICRIM et PCS (kit 8) ; diagnostic de PLU (kit 3, risques) | contraintes prises pour un certificat d'urbanisme (06, 6.7) | S116 ; S117 ; S079 ; HC13 à HC16 (à charger) (à vérifier) | 23 | ≥ 10 |
| **Population** (une mesure) | U1 (séance, tâches 1 et 3), U2, U3, U4, U5 (âges à l'IRIS), U6 (kit ROB), U8 | P1 (population couverte), P2 (habitants hors zone), P3, P10 | population/evolution, population/arrivees, population/ages, population/menages, cohesion/revenus, services/soins | CA-SPAT (populations concernées), CA-TEMPS (depuis 1968), CH-CALC | choix du site (P1) ; demande de labellisation (P2) ; itinérance (P2) ; programmation (P3) ; dimensionner une école ou un EHPAD ; anticiper une obligation de seuil | ABS ; ROB ; diagnostic de PLU ; PEDT ; CTG ; PLH | donnée personnelle exposée (jamais une personne, des groupes par critères) ; secret pris pour un zéro ; projection communale fabriquée (projection au département seulement, 06, 6.3) | S023 ; S024 ; S025 ; S028 ; S030 ; S032 ; S033 ; S034 ; S322 ; S323 ; S351 | 46 | ≥ 10 |
| **Indicateur** | U3 (P6), U5 (définition, comparabilité), U6 (P6, ratio choisi), U10 (Sources et méthode) | P6 (ratio choisi) | les 22 questions qui ont au moins une couche avec fiche d'indicateur (toutes sauf cohesion/droit, economie/agriculture, environnement/eau, environnement/patrimoine, institutions/fiscalite) | CA-PROV, CA-RECH (61 indicateurs), CH-CALC, PU-SM | — | — | aplat d'un effectif et millésimes non comparables (nature, agrégation et comparabilité à ajouter au registre, 05, 5.2) (à vérifier) | `registres/indicateurs_prototype.yaml` ; `indicateurs/*.json` (61) ; `recherche.json` (entrées « indicateur ») | 34 | ≥ 10 |
| **Valeur** | U1 (séance, tâches 1, 3, 5), U2, U3, U4, U5, U6, U7 (trois chiffres), U8, U9 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 | les 27 questions | CA-CMP, CA-TEMPS, CA-PROV, CA-TAB, CA-EXPO, CA-GARD (avec la version), CH-CALC, CH-PUB, PU-CARTE, PU-PANNEAU, PU-DIAG, PU-TEMPS | repérer les communes d'un programme (U8, sans classement) ; ajuster le plan d'action (P10) | tableau sourcé (CSV, état en clair) ; carte avec légende et source (PNG) ; extrait de diagnostic (trois chiffres) ; fiche « rendez-vous » (trois chiffres) | secret pris pour un zéro (sept états) ; valeur devinée (« pas encore disponible ») ; petit effectif surinterprété (fiabilité) ; millésimes non comparables (géographie du millésime) ; fausse précision (fiabilité) | table `valeurs` (1,56 million de lignes) ; 158 couches ; 24 séries | 73 | ≥ 10 |
| **Institution** | U1 (P4, séance tâche 2), U2, U3, U4, U7 (qui tient les compétences), U8, U9 (à qui parler) | P1 (ARS), P2 (porteurs, préfecture), P3, P4, P5, P7 (ABF), P8, P9 (financeurs), P10 (ANCT), P11 | les 23 questions qui posent des institutions (toutes sauf cohesion/revenus, logement/parc, population/menages, services/proximite) | LE-COMP, CA-RECH (groupements), CA-SIGN, DI-ACT, CH-GRAPHE, PU-COMP | à qui s'adresser (P4) ; préparer une convention (P4) ; ouvrir une discussion (P8) ; créer une entente (P8) ; position de la commune en réunion (P5) ; demande de labellisation (P2) ; instruire un dossier (U9) | note avant une réunion (P5) | se tromper d'autorité compétente ; influence inférée (relations typées et sourcées) | S342 ; S344 ; S347 ; S348 ; `acteurs/` (719 fichiers) | 61 | ≥ 10 |
| **Acteur** (un rôle) | U2, U3, U4 | P3 (lentille acteurs), P8 (disposition Acteurs) | — | DI-ACT | — | — | — | `cartes/acteurs.json` (rangées) ; `questions.json` (clé `acteurs`, acteurs clés des 7 thèmes) | 8 | fusionné avec Institution : « un rôle, pas un objet de plus » (02, 2.2) ; ses usages sont ceux de l'institution dans une situation |
| **Personne** (rôle public) | U2, U3, U6, U7 (élus en fonction), U10 (élus publiés) | P11 | institutions/democratie | DI-ACT, CA-RECH (plus tard : élus), CH-GRAPHE, PU-COMP | — | fiche « rendez-vous » (élus) | donnée personnelle exposée (minimisation, 02, 2.6) ; influence inférée | S301 à S305 ; S343 ; S333 à S338 ; S346 | 27 | ≥ 10 |
| **Mandat** | U2, U3, U6, U7, U10 | P11 | institutions/democratie | CA-TEMPS (chronologie), DI-ACT, CH-GRAPHE, PU-COMP | — | fiche « rendez-vous » (élus en fonction) | — | S301 à S305 ; S343 | 18 | ≥ 10 |
| **Compétence** | U1 (P4, séance tâche 2), U2, U3, U4, U7, U9 (qui tient la compétence) | P1 (santé), P3 (autonomie), P4 (GEMAPI), P5, P7 (urbanisme), P8, P11 | les 21 questions qui ont une politique (toutes sauf cohesion/droit, environnement/patrimoine, institutions/finances, institutions/fiscalite, institutions/democratie, institutions/etat) | LE-COMP, DI-EXP (zone `decisions`), DI-ACT, CH-GRAPHE, PU-COMP | à qui s'adresser (P4) ; préparer une convention (P4) ; ouvrir une discussion (P8) ; créer une entente (P8) ; position de la commune en réunion (P5) ; instruire un dossier (U9) | fiche « rendez-vous » ; note avant une réunion (P5) | se tromper d'autorité compétente (règles par défaut, fondement écrit) ; erreur de droit (fondements ; relecture d'un juriste à faire) ; transfert récent ignoré (aucune parade écrite) (à vérifier) | S342 ; `cartes/competences.json` (11 politiques, 146 porteurs, 698 communes) | 51 | ≥ 10 |
| **Responsabilité** (une relation) | U1, U2, U3, U9 | P3 (organigramme), P4 (matrice) | — | LE-COMP, DI-ACT | — | matrice des responsabilités (P4) | — | — | 9 | fusionné avec Compétence : « une relation, pas un objet » (02, 2.2) ; la carte d'imbrication (section 3) les tient sur une seule ligne |
| **Réglementation** | U1 (P4), U9 | P4 (Légifrance) | — | LE-COMP (fondement), CA-PROV, CH-GRAPHE | anticiper une obligation de seuil (fondement d'une obligation) | — | erreur de droit (article dans sa version datée) | `fondements` de `competences.json` (articles saisis à la main) ; HC96 Légifrance (accès bloqué) (à vérifier) | 9 | enrichi par HC96 (Légifrance, C3 ; 07, 7.8) et le calendrier des échéances (`01-fond.md`, 1.7), où chaque échéance porte son article : la réglementation devient la preuve de chaque compétence et de chaque obligation |
| **Dispositif** | U2, U3, U4, U6, U7 (échéances), U8 (programmes), U9 (échéances) | P1 (aides mobilisables), P9 (obligations à venir), P10 (programme, S309), P11 (échéances) | logement/acces (S075) | DI-PREP | anticiper une obligation de seuil ; contrôle des obligations de logement social ; repérer les communes d'un programme (U8) ; ajuster le plan d'action (P10) ; priorités d'investissement (P9) | bilan SRU ; plan d'action PVD ou ACV (P10) ; dossier de subvention (P1) | échéance oubliée (calendrier, `01-fond.md`, 1.7) ; erreur de droit (échéance non vérifiée non publiée, H10) | S075 ; S309 ; S310 ; `propositions/obligations.yaml` (43 obligations, 11 vérifiées) | 27 | ≥ 10 |
| **Document stratégique** | U4, U9 (échéances des documents) | P1 (contrat local de santé), P7 (PLU) | — | LE-RISQ, DI-PREP | instruire un dossier (U9) | — | échéance oubliée (bilan du PLU, PLH et PCAET à six ans, `01-fond.md`, 1.7) | HC13 et HC91 (à charger) (à vérifier) | 8 | enrichi par HC13 (Géoportail de l'urbanisme, C2) et HC91 (état des PCAET, C1) : les dates d'approbation nourrissent le calendrier des échéances, et les zones du PLU le parcours P7 |
| **Politique publique** | U1 (séance, tâche 2 : l'eau potable), U2, U3, U4 | P4 (rivières), P5 (mobilité) | les 21 questions qui ont une politique | LE-COMP, DI-EXP, DI-ACT (liste des politiques), CH-GRAPHE, CH-QUEST | position de la commune en réunion (P5) | — | — | `contenus/politiques.yaml` (11 politiques) ; `cartes/competences.json` (porteurs par politique) | 35 | ≥ 10 |
| **Projet** | U2, U3, U4, U6, U7 (projets aidés), U8 (suivre les projets) | P1 (aides), P5 (marchés), P9 (projets subventionnés), P10 (projets aidés), P11 | institutions/etat (S209) | LE-FIN (projets financés), DI-ACT, CH-GRAPHE, CH-CALC | attribution d'une subvention d'investissement de l'État ; priorités d'investissement (P9) ; ajuster le plan d'action (P10) | dossier de subvention (P1, H14) ; fiche « rendez-vous » (DETR, DSIL) | — | S209 ; S352 ; HC102 à HC104 (à charger) (à vérifier) | 23 | ≥ 10 |
| **Financement** | U1 (P4, taxe GEMAPI), U2, U3, U6, U9 | P4, P5 (versement mobilité), P6, P9 | institutions/finances, institutions/fiscalite, institutions/etat | LE-FIN, CA-CMP (P6), CA-TEMPS, DI-DIAG, CH-CALC | vote des taux ; priorités d'investissement (P9) ; position de la commune en réunion (P5, moyens) | ROB (kit 2) ; analyse financière ; note d'arbitrage (P9) | — | S151 ; S369 ; S370 ; S353 ; S354 ; S363 ; S364 (dotations, fiche bloquée) (à vérifier) | 29 | ≥ 10 |
| **Décision** (acte) | U2, U3, U4, U6, U9 | P7 (l'acte de chaque contrainte), P9 (budget et plan pluriannuel internes) | — | DI-PREP, AT-INTERNE, AT-DOSS | priorités d'investissement (P9) | note d'arbitrage (P9) | — | HC97 (SCDL) et HC123 (pièces locales) : aucune chargée ni versée (à vérifier) | 12 | ≥ 10 |
| **Événement** | U4, U7 (échéances), U8, U9 (échéances) | P10 (« ce qui a changé depuis »), P11 (échéances) | environnement/risques (arrêtés) | CA-TEMPS (« ce qui a changé ») | ajuster le plan d'action (P10) ; anticiper une obligation de seuil (calendrier) | état sourcé des évolutions (P10) ; DICRIM et PCS (arrêtés, kit 8) | échéance oubliée | S116 ; S372 ; S347 (dates des établissements) | 16 | ≥ 10 |
| **Contrainte** (02, 2.3) | U4, U9 (contraintes documentées) | P1 (zonages), P7 | — | LE-RISQ, DI-PREP (« le lieu et ses contraintes »), CA-PROV (« partout, avec sa source ») | faisabilité (P7) ; consultation à prévoir (P7) ; instruire un dossier (U9) | liste des contraintes documentées (P7) | contraintes prises pour un certificat d'urbanisme | S116 ; S117 ; S331 (périmètres des monuments, P7) | 15 | ≥ 10 |
| **Signal** (point d'attention, 02, 2.3) | U2 et U3 (P3 passe par la zone `explication`, qui montre les points ; 06 ne nomme pas les signaux) (à vérifier) | — | — | PU-PANNEAU (zone `explication`), CH-CALC (`vigilance.py`), CA-PROV (la règle derrière un « ? ») | — | — | recommandation implicite (règle déterministe, publiée et validée, pas un jugement) | `communes/*.json` (clé `points`) | 5 | justifié : c'est la seule sortie de règle que T valide ; son affichage public est une décision de T (`CLAUDE.md`) et sa pertinence attend la relecture H4, avant laquelle aucun usage ne peut être compté |
| **Enjeu ou opportunité** (02, 2.3) | — | — | — | AT-DOSS, DI-PREP | — | — | recommandation implicite (jugement nommé et daté, jamais publié) | — | 3 | justifié : c'est un jugement de l'utilisateur, gardé dans son dossier (C2) ; lui donner des usages publics ferait publier un jugement, ce que 02 (2.3) et la fiche « rendez-vous » (« ni enjeu, ni note ») excluent |
| **Scénario** | U2, U3, U4, U6 | P1 (tester un emplacement), P9 (options, critères, poids) | — | DI-PREP, AT-DOSS, AT-API | choix du site (P1) ; priorités d'investissement (P9) | note d'arbitrage (P9) | simulation prise pour une prévision ; poids cachés (multicritère transparent, sensibilité) ; recommandation implicite | HC124 (données internes, C4) (à vérifier) | 15 | ≥ 10 |
| **Dossier** | U2, U3, U4, U6, U8, U9 | P1, P3, P5, P6, P7, P8, P9, P10 | — | CA-GARD, CA-EXPO, DI-PREP, AT-DOSS, AT-BASE | position de la commune en réunion (P5, « Mes dossiers ») ; priorités d'investissement (P9, « Mes dossiers ») | note avant une réunion (P5) ; note d'arbitrage (P9) | analyse reprise sur des données changées (version des données gardée) ; document refait de zéro ; perte du contexte (le contexte est gardé) | — | 26 | ≥ 10 |
| **Géographie à façon** | U5 (comparaison au choix libre) | P8 (sélection multiple : le parcours ne dit pas qu'elle devient un territoire) (à vérifier) | — | CA-CMP (choix libre), CA-SPAT, AT-API | — | — | — | — | 4 | enrichi par le calcul d'agrégation vers une géographie à façon (05, 5.1, « Où calculer » ; C2) : P8 et DI-DIAG pourraient alors la nommer ; aujourd'hui la maquette n'a qu'une liste de comparaison (Maj + clic) |

Ce que dit cette famille, en bref (le détail est au bilan, section 7) :

- **Territoire, valeur et institution** dépassent 60 intérêts : ce sont les fondations (carte d'imbrication, 2.3).
- **Sept objets sont sous le seuil.** Deux sont fusionnés (acteur, responsabilité : 02 les définit comme un rôle et
  une relation). Trois attendent une source à charger ou un calcul (réglementation, document stratégique,
  géographie à façon). Deux sont justifiés par leur nature (signal, enjeu ou opportunité).
- **La décision (acte) atteint le seuil sans aucune donnée** : ses usages sont écrits (P7, P9), ses sources (HC97,
  HC123) ne sont ni chargées ni versées.

## 3. Les capacités et les fonctions

Capacités transversales (3.1), dispositions (3.2), lentilles (3.3), puis les 25 modules d'`architecture.js` (3.4).
La colonne « Fonctions » ne compte que ce que l'élément **nourrit** (et, pour une capacité, une disposition ou une
lentille, le module qui la porte, d'après la carte d'imbrication, section 4) ; ce dont il dépend n'est pas compté. Un
lien que la carte d'imbrication marque « à ajouter » compte et le dit.

Les besoins 2 à 5 (1.3) donnent les utilisateurs d'une capacité quand aucun parcours ne les nomme. Les modules de la
chaîne (CH-*) et les modules de service de l'atelier (AT-ID, AT-API, AT-BASE, AT-TACHES, AT-OBS) ne servent personne
directement (1.1) : leurs colonnes « Utilisateurs », « Décisions » et « Documents » restent vides.

### 3.1 Les capacités transversales

| Élément | Utilisateurs (U) | Parcours (P) | Questions | Fonctions nourries | Décisions éclairées | Documents alimentés | Risques réduits | Données valorisées | Total | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| **CA-CTX** contexte partagé | U1, U2, U3, U4, U6, U7 (P11), U8, U9 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 | — | PU-CTX (module), PU-CARTE, PU-PANNEAU, PU-TEMPS, PU-DIAG, PU-COMP, PU-RECH, AT-DOSS, PU-EXPORT (lien de la vue, à ajouter) | — | — | perte du contexte (04, 4.1 et 4.6) | — | 29 | ≥ 10 |
| **CA-RECH** recherche unifiée | U1 (séance, tâche 1), U2, U3, U4, U9 | P1 (« CC du Montbardois »), P4 (« inondation »), P7 (adresse, BAN) | — | PU-RECH (module), PU-CTX (intention « lieu ») | — | — | commune fusionnée mal rattachée (13 anciennes communes dans l'index) | `recherche.json` (808 entrées) ; HC01 BAN (C1, à charger) (à vérifier) ; les 27 questions et les institutions (absentes de l'index publié) (à vérifier) | 12 | ≥ 10 |
| **CA-CMP** comparer | U1 (séance, tâche 3), U2, U3, U4, U5, U6, U8 (comparaison aux semblables) | P3, P6, P10 | — | PU-DIAG (module), PU-PANNEAU (écarts aux semblables), PU-EXPORT | programmation (P3, écart aux semblables) ; ajuster le plan d'action (P10, semblables hors programme) ; repérer les communes d'un programme (U8) | ROB (P6) ; extrait de diagnostic (tableau comparé) ; tableau sourcé (CSV) | classement public (sans rang, RG20) ; comparaison au premier venu (groupes de 30, H4) | `communes/*.json` (semblables, voisines, groupe) ; `groupes/*.json` (20) | 23 | ≥ 10 |
| **CA-TEMPS** temps | U2, U3, U4, U5 (séries longues), U6, U8 | P3, P6, P10 | les 12 questions qui ont une série (cohesion/revenus, economie/emploi, economie/navettes, economie/entreprises, environnement/foncier, environnement/energie, institutions/finances, logement/parc, logement/construction, population/evolution, population/ages, services/soins) | PU-TEMPS (module), PU-DIAG, PU-PANNEAU (zone `serie`, à ajouter), PU-CARTE (millésime, à ajouter) | ajuster le plan d'action (P10) ; dimensionner une école ou un EHPAD (projections, pratique 9) | état sourcé des évolutions (P10) ; ROB (série sur dix ans, P6) | évolution prise pour un effet (06, 6.10) ; millésimes non comparables (géographie du millésime, H3) | `series/*.json` (24) ; S024 (1968 à 2023) ; S322 ; S323 (jusqu'en 2070) | 35 | ≥ 10 |
| **CA-PROV** provenance | U1 (séance, tâche 5 : le hachurage), U2, U3, U5, U10 (transparence) | P1 (« avec preuves »), P3 (« diagnostic sourcé »), P4 (relations « avec leur certitude »), P5 (« note sourcée »), P7 (l'acte et la date), P10 (« état sourcé ») | — | PU-SM (module, avec `provenance.js`), PU-PANNEAU (zone `exploration`, à ajouter), PU-EXPORT (preuve, à ajouter), PU-COMP (source et certitude, à ajouter) | — | — | chiffre sans source dans un document (fiche de preuve, 05, 5.5) ; secret pris pour un zéro (état derrière chaque « ? ») ; valeur devinée (raison en clair) ; licence non respectée (licence et mention par source) | `sources/*.json` (104) ; `catalogue.json` ; `glossaire.json` ; `controles.json` | 23 | ≥ 10 |
| **CA-EXPO** exporter avec la preuve | U1 (séance, tâche 4), U2, U3, U4, U5 (tableau), U6, U7 (fiche « rendez-vous »), U8, U9 | P1, P2, P3, P5, P6, P7, P8, P9, P10, P11 | — | PU-EXPORT (module), AT-DOSS (un export gardé, au C2) (à vérifier) | — | carte avec légende et source (PNG) ; tableau sourcé (CSV) ; extrait de diagnostic (Word) ; fiche « rendez-vous » ; diaporama du conseil ; dossier de subvention (H14) ; note avant une réunion (P5) ; ROB (annexe « prête à coller », P6) | chiffre sans source dans un document ; document refait de zéro (besoin 4) | — | 30 | ≥ 10 |
| **CA-TAB** voir en tableau | — | — | — | CA-EXPO (CSV) | — | — | carte inaccessible (RGAA 4.1 ; repli si WebGL 2 manque, `02-design.md`, 2.8) | `cartes/couches/*.json` (les mêmes couches) | 3 | justifié : c'est l'équivalent accessible exigé par le RGAA (`02-design.md`, 2.11) et le repli quand la carte ne s'affiche pas (2.8) ; il sert tout utilisateur de la carte sans qu'un parcours le nomme. Il n'a ni module ni zone (`data-zone`) : à ajouter |
| **CA-SPAT** analyse spatiale | U3, U4, U5 (carreaux), U8, U9 | P1, P2, P7, P8 | — | PU-CARTE, PU-DIAG, PU-PANNEAU, PU-EXPORT, AT-DOSS | choix du site (P1) ; demande de labellisation (P2) ; itinérance (P2) ; faisabilité (P7, intersections) ; ouvrir une discussion (P8, doublons proches) ; créer une entente (P8) | dossier de subvention (P1) ; liste des contraintes documentées (P7) | zone d'influence trompeuse (isochrones, 04, 4.5) | S351 (carreaux) ; S356 (réseau routier) ; HC02, HC24, HC25 (à charger ; quotas de HC02 à vérifier) (à vérifier) | 25 | ≥ 10 |
| **CA-GARD** garder | U1 (besoin 4), U2, U3, U4, U6, U8, U9 | P1, P3, P5, P6, P7, P8, P9, P10 | — | AT-DOSS (module), DI-PREP, ES-DOSS | position de la commune en réunion (P5, épingler) ; priorités d'investissement (P9) | note avant une réunion (P5) ; note d'arbitrage (P9) | analyse reprise sur des données changées (version des données) ; perte du contexte | — | 24 | ≥ 10 |
| **CA-SIGN** signaler, déclarer | U10 (tout le monde signale, sans compte), U1 et U3 (« agent habilité de la collectivité », sans code précis) (à vérifier) | — | — | AT-CONTRIB (module), CH-GRAPHE (certitude « déclaré ») | — | — | transfert récent ignoré (déclaration avec sa pièce, `01-fond.md`, 1.6) ; donnée personnelle exposée (« une donnée sur un tiers » est refusée) | — | 5 | enrichi par le modèle de contribution (`01-fond.md`, 1.6 ; B2, C2) : aucun parcours ne nomme encore le signalement ni la déclaration ; un parcours « déclarer une compétence » le rattacherait à P4 et P8 |

### 3.2 Les dispositions

| Élément | Utilisateurs (U) | Parcours (P) | Questions | Fonctions nourries | Décisions éclairées | Documents alimentés | Risques réduits | Données valorisées | Total | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| **DI-EXP** Explorer | U1 (séance, tâche 1), U2, U3, U4, U8, U9 | P1, P2, P3, P4 (entrée par une question) | les 27 questions (le rail) | PU-CARTE, PU-PANNEAU, CH-QUEST (modules), CA-EXPO | — | carte avec légende et source (PNG, sa sortie) | — | `cartes/questions.json` (lectures comprises) ; `communes/*.json` | 44 | ≥ 10 |
| **DI-DIAG** Diagnostiquer et comparer | U1 (séance, tâche 3), U2, U3, U4, U5, U6, U8 | P3, P6, P10 | — | PU-DIAG, PU-TEMPS (modules), CA-EXPO, AT-DOSS | programmation (P3) ; ajuster le plan d'action (P10) ; repérer les communes d'un programme (U8) | tableau sourcé (CSV) ; extrait de diagnostic (Word, C1 fin) ; ROB (P6) | classement public ; comparaison au premier venu | `cartes/couches/*.json` (698 communes) ; `groupes/*.json` | 24 | ≥ 10 |
| **DI-ACT** Acteurs | U1, U2, U3, U4, U6, U7 (P11), U8, U9 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 | les 21 questions qui ont une politique | PU-COMP, CH-GRAPHE (modules), PU-PANNEAU, CA-EXPO (matrice, à construire) | à qui s'adresser (P4) ; préparer une convention (P4) ; ouvrir une discussion (P8) ; créer une entente (P8) ; instruire un dossier (U9) | matrice des responsabilités (sa sortie) | se tromper d'autorité compétente ; influence inférée (cinq degrés de certitude) | `cartes/competences.json` ; les sources des 81 relations de la CC du Montbardois : S342 ; S344 ; S347 ; S355 ; S209 ; S303 ; S343 ; S354 | 61 | ≥ 10 |
| **DI-PREP** Préparer (compte) | U2, U3, U4, U6, U9 | P5 (« disposition Préparer »), P7 (le lieu et ses contraintes), P9 | — | AT-DOSS, AT-ID (modules), ES-DOSS (note de décision) | priorités d'investissement (P9) ; position de la commune en réunion (P5) ; faisabilité (P7) | note d'arbitrage (sa sortie) ; note avant une réunion (P5) ; liste des contraintes documentées (P7) | poids cachés (critères et poids de l'utilisateur, sensibilité) ; recommandation implicite (« le choix revient aux élus ») | — | 19 | ≥ 10 |

### 3.3 Les lentilles

| Élément | Utilisateurs (U) | Parcours (P) | Questions | Fonctions nourries | Décisions éclairées | Documents alimentés | Risques réduits | Données valorisées | Total | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| **LE-COMP** Compétences | U1, U2, U3, U4, U6, U7 (P11), U8, U9 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 | les 21 questions qui ont une politique | PU-COMP (module), PU-PANNEAU (zone `decisions`), AT-DOSS, PU-CARTE (aplats par porteur, à ajouter) | à qui s'adresser (P4) ; préparer une convention (P4) ; instruire un dossier (U9) | fiche « rendez-vous » (les compétences et qui les tient) | se tromper d'autorité compétente ; erreur de droit (fondements écrits ; relecture d'un juriste à faire) | S342 ; `cartes/competences.json` (11 politiques, 146 porteurs, 698 communes) ; `acteurs/*/*.json` | 53 | ≥ 10 |
| **LE-FIN** Finances | U2, U3, U6 | P6, P9 | — | PU-PANNEAU, PU-DIAG, PU-EXPORT (aucun module) | vote des taux ; priorités d'investissement (P9) ; attribution d'une subvention d'investissement de l'État (projets financés) | ROB (P6) ; analyse financière ; note d'arbitrage (P9) | — | S151 ; S369 ; S370 ; S353 ; S354 ; S363 ; S209 | 21 | ≥ 10 |
| **LE-RISQ** Risques | U1, U2 (kit 8), U3 (kit 8), U4, U9 | P4, P7 | — | DI-PREP (contraintes), PU-PANNEAU (aucun module) | faisabilité (P7) ; consultation à prévoir (P7) ; à qui s'adresser (P4) | DICRIM et PCS (kit 8) ; liste des contraintes documentées (P7) | contraintes prises pour un certificat d'urbanisme | S116 ; S117 ; HC14 à HC16 (zonages à charger) (à vérifier) | 17 | ≥ 10 |

### 3.4 Les 25 modules

| Élément | Utilisateurs (U) | Parcours (P) | Questions | Fonctions nourries | Décisions éclairées | Documents alimentés | Risques réduits | Données valorisées | Total | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| **CH-ACQ** acquisition | — | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 (chacun nomme une source sous contrat) | — | CH-REF, CH-CALC, CH-GRAPHE, CH-CTRL (à ajouter) | — | — | chaîne non reproductible (verrou d'empreintes, H1) ; licence non respectée (licence au contrat) ; valeur devinée (contrat corrigé d'après les valeurs réelles) | les 104 sources sous contrat ; `contrats/sources.lock.yaml` | 123 | ≥ 10 |
| **CH-REF** géographie versionnée | — | P1 (carreaux), P2 (carreaux), P3 (IRIS), P8 (voisinages) | — | CH-CALC, CH-PUB, CH-GRAPHE (à ajouter) | — | — | commune fusionnée mal rattachée ; millésimes non comparables (H3) | S001 ; S002 ; S330 | 12 | ≥ 10 |
| **CH-CALC** calcul | — | P3 (écart aux semblables), P6 (groupe de 30), P10 (évolutions comparées), P11 (trois chiffres) | — | CH-PUB, CH-CTRL (à ajouter) | — | — | secret pris pour un zéro ; valeur devinée ; petit effectif surinterprété ; comparaison au premier venu ; fausse précision | table `valeurs` (1,56 million de lignes) ; `registres/indicateurs_prototype.yaml` | 13 | ≥ 10 |
| **CH-GRAPHE** graphe des relations | — | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 (« relations » dans les dix, 06, 6.11) | les 21 questions qui ont une politique | CH-PUB | — | — | se tromper d'autorité compétente ; influence inférée ; erreur de droit (fondements) | S342 ; S344 ; S347 ; S301 à S305 et S343 ; S355 ; S209 ; S354 ; `fondements` (articles) | 49 | ≥ 10 |
| **CH-QUEST** questions | — | P1, P2, P3, P4 (entrée par une question) | les 27 questions | CH-PUB, PU-RECH (questions dans l'index, à ajouter) | — | — | surcharge d'indicateurs (une question par sous-thème, trois couches ou quatre) | `contenus/sous-themes.yaml` ; `cartes/questions.json` ; 70 couches rattachées | 37 | ≥ 10 |
| **CH-PUB** publication | — | — | — | PU-HOTE, AT-BASE (à ajouter), PU-SM (à ajouter), AT-API (à ajouter) | — | — | chaîne non reproductible (aucun horodatage publié) ; donnée personnelle exposée (rien de personnel publié, RG31) | `donnees/sorties/site` (5 675 fichiers) ; 158 couches publiées | 8 | justifié : module de passage, il ne sert aucun utilisateur directement (règle 1.1) ; tout l'étage public en dépend (10 modules en aval). Il gagnera « analyse reprise sur des données changées » quand il écrira la version des données dans chaque fichier |
| **CH-CTRL** contrôles | — | — | — | PU-SM (`controles.json`, à ajouter) | — | — | chaîne non reproductible (manifeste H1) ; commune fusionnée mal rattachée (contrôle H3) ; comparaison au premier venu (contrôle H4) | `controles.json` | 5 | enrichi par les liens CH-ACQ, CH-CALC et CH-PUB vers CH-CTRL, et CH-CTRL vers PU-SM (carte d'imbrication, 4.4) : ses contrôles deviendraient la preuve lisible derrière le « ? » |
| **PU-HOTE** hébergement | — | — | — | PU-CTX | — | — | — | — | 1 | justifié : l'hébergement (V2-11) ne sert aucun usage par lui-même ; il conditionne les neuf modules publics en aval |
| **PU-CTX** contexte (zones `contexte`, `ariane`, `dispositions`) | U1, U2, U3, U4, U6, U7 (P11), U8, U9 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 | — | PU-CARTE, PU-PANNEAU, PU-TEMPS, PU-DIAG, PU-COMP, PU-RECH, AT-DOSS, PU-EXPORT (à ajouter) | — | — | perte du contexte | `communes/*.json` (fil d'Ariane) | 29 | ≥ 10 |
| **PU-CARTE** carte (zones `carte`, `legende`, `survol`) | U1, U2, U3, U4, U6, U8, U9 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | les 27 questions (couches et lieux) | PU-PANNEAU, PU-DIAG, PU-EXPORT (PNG, à ajouter) | repérer les communes d'un programme (U8, carte des programmes) | carte avec légende et source (PNG) ; diaporama du conseil (une diapositive par carte) | secret pris pour un zéro (hachures) ; carte inaccessible (clavier, annonces, `02-design.md`, 2.11) ; aplat d'un effectif (règle de 04, 4.5, non vérifiée sur les 158 couches) (à vérifier) | `cartes/couches/*.json` ; S002 (contours) ; `cartes/acteurs.json` (lieux) ; `cartes/plan.json` (S356) | 56 | ≥ 10 |
| **PU-PANNEAU** panneau (zones `synthese`, `explication`, `feuille`) | U1 (séance, tâche 1 : une phrase), U2, U3, U4, U5, U6, U7 (la commune en une phrase) | P3 (synthèse puis explication), P11 | les 11 questions dont une couche a une lecture (economie/emploi, economie/navettes, economie/agriculture, environnement/foncier, environnement/patrimoine, institutions/finances, population/evolution, population/arrivees, population/ages, population/menages, services/deplacements) | PU-EXPORT | — | extrait de diagnostic (la synthèse) ; fiche « rendez-vous » (la phrase) | surcharge d'indicateurs (trois niveaux de lecture, `02-design.md`, 2.2) | `communes/*.json` ; `cartes/questions.json` (lectures) ; `series/population.json` | 27 | ≥ 10 |
| **PU-RECH** recherche (zone `recherche`) | U1, U2, U3, U4, U9 | P1, P4, P7 | — | PU-CTX | — | — | commune fusionnée mal rattachée | `recherche.json` | 11 | ≥ 10 |
| **PU-TEMPS** temps (zones `serie`, `frise`) | U2, U3, U4, U5, U6, U8 | P3, P6, P10 | les 12 questions qui ont une série (cohesion/revenus, economie/emploi, economie/navettes, economie/entreprises, environnement/foncier, environnement/energie, institutions/finances, logement/parc, logement/construction, population/evolution, population/ages, services/soins) | PU-DIAG, PU-PANNEAU (zone `serie`, à ajouter) | ajuster le plan d'action (P10) ; dimensionner une école ou un EHPAD | état sourcé des évolutions (P10) | évolution prise pour un effet ; millésimes non comparables | `series/*.json` (24) | 29 | ≥ 10 |
| **PU-DIAG** diagnostic (zones `repartition`, `tableau`) | U1 (séance, tâche 3), U2, U3, U4, U5, U6, U8 | P1 (tableau des sites), P2 (tableau par intercommunalité), P3, P6, P10 | — | PU-EXPORT, AT-DOSS | programmation (P3) ; ajuster le plan d'action (P10) ; repérer les communes d'un programme (U8) | tableau sourcé (CSV) ; ROB (P6) ; extrait de diagnostic (tableau comparé) | classement public (ordre choisi, colonne marquée, pas de rang) ; comparaison au premier venu | `cartes/couches/*.json` ; `communes/*.json` ; `groupes/*.json` | 25 | ≥ 10 |
| **PU-COMP** compétences (zones `lentilles`, `decisions`, `institution`) | U1, U2, U3, U4, U6, U7 (P11), U8, U9 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 | les 21 questions qui ont une politique | PU-PANNEAU, AT-DOSS, PU-CARTE (à ajouter) | à qui s'adresser (P4) ; préparer une convention (P4) ; ouvrir une discussion (P8) ; créer une entente (P8) ; instruire un dossier (U9) | matrice des responsabilités ; fiche « rendez-vous » | se tromper d'autorité compétente ; influence inférée | `cartes/competences.json` ; `acteurs/*/*.json` | 54 | ≥ 10 |
| **PU-EXPORT** exports (zone `exporter`) | U1 (séance, tâche 4), U2, U3, U4, U5, U6, U7, U8, U9 | P1, P2, P3, P5, P6, P7, P8, P9, P10, P11 | — | — | — | carte avec légende et source (PNG) ; tableau sourcé (CSV) ; extrait de diagnostic (Word) ; fiche « rendez-vous » ; diaporama du conseil ; dossier de subvention (H14) ; note avant une réunion (P5) ; ROB (annexe « prête à coller », P6) | chiffre sans source dans un document ; document refait de zéro | — | 29 | ≥ 10 |
| **PU-SM** Sources et méthode (zone `exploration`) | U5, U10, U1, U2 et U3 (séance, tâche 5 : le sens du hachurage se lit aussi dans la légende) (à vérifier) | — | — | PU-PANNEAU, PU-EXPORT, PU-COMP (trois liens à ajouter) | — | — | chiffre sans source dans un document ; licence non respectée (mentions) ; secret pris pour un zéro (glossaire des états) | `sources/*.json` (104) ; `catalogue.json` ; `glossaire.json` ; `controles.json` | 12 | ≥ 10 |
| **AT-ID** identité | — | — | — | AT-API | — | — | — | — | 1 | justifié : socle du compte ; ses intérêts sont ceux du dossier (8 parcours, CA-GARD). État « à vérifier » (arbitrage D3) et dépendance extérieure (ProConnect, H12) |
| **AT-API** service de l'atelier | — | — | — | AT-DOSS, AT-CONTRIB, AT-TACHES | — | — | — | — | 3 | justifié : module de service, sans usage direct ; la frontière avec l'étage public (« analyses à la demande lourdes ») est à trancher (carte d'imbrication, 4.4) |
| **AT-BASE** base de l'atelier | — | — | — | AT-API | — | — | — | — | 1 | justifié : stockage de l'atelier, sans usage direct ; son hébergement attend V2-11 |
| **AT-DOSS** dossiers (zone `garder`) | U1 (besoin 4), U2, U3, U4, U6, U8, U9 | P1, P3, P5, P6, P7, P8, P9, P10 | — | — | position de la commune en réunion (P5) ; priorités d'investissement (P9) | note avant une réunion (P5) ; note d'arbitrage (P9) | analyse reprise sur des données changées ; perte du contexte ; document refait de zéro | — | 22 | ≥ 10 |
| **AT-CONTRIB** contributions | U10 (signaler) | — | — | CH-GRAPHE | — | — | transfert récent ignoré ; donnée personnelle exposée | — | 4 | enrichi par le modèle de contribution (`01-fond.md`, 1.6 ; C2), comme CA-SIGN dont il est le module |
| **AT-TACHES** tâches longues | — | — | — | AT-DOSS, PU-EXPORT (exports lourds, à ajouter) | — | — | — | — | 2 | justifié : il ne sert qu'à partir du moment où CA-SPAT et les exports lourds existent (C2 ; analyses au-delà de 2 s, 07, 7.4) |
| **AT-OBS** observation | — | — | — | — | — | — | — | — | 0 | justifié : isolé ; il tient les budgets de performance (H2) et le journal des accès (07, 7.4 et 7.6), qui protègent le service sans servir un parcours ; entrées PU-HOTE, AT-API et AT-INTERNE à ajouter |
| **AT-INTERNE** données internes | U2, U3, U6 | P9, P10 (« (●) » dans 06, 6.11) (à vérifier) | — | AT-DOSS | priorités d'investissement (P9) | note d'arbitrage (P9) | donnée personnelle exposée (cloisonnement par organisation, 07, 7.6) | HC123 et HC124 (pièces locales, données internes : aucune versée) (à vérifier) | 8 | enrichi par les données internes d'un territoire volontaire (A5, C4) : budgets et plans pluriannuels (HC124) donneraient à P9 sa partie interne, que 06 (6.9) dit manquante |

Ce que dit cette famille, en bref :

- **Les plus servis** : DI-ACT (61), PU-CARTE (56), PU-COMP (54), LE-COMP (53), CH-GRAPHE (49). « Qui peut agir
  ici » est l'usage le plus partagé, comme le disait 06 (6.11).
- **LE-FIN (21) et LE-RISQ (17) dépassent le seuil sans module** ; CA-SPAT (25) aussi. Ce sont les manques les plus
  servis de la feuille de route (section 7).
- **Jumeaux** : CA-CTX et PU-CTX, CA-RECH et PU-RECH, CA-EXPO et PU-EXPORT, CA-GARD et AT-DOSS, CA-SIGN et
  AT-CONTRIB, LE-COMP, DI-ACT et PU-COMP ont presque les mêmes intérêts : une capacité et le module qui la porte.
  Ils ne sont pas fusionnés, parce que le référentiel les tient pour des codes distincts ; LE-COMP et DI-ACT sont
  « la même chose dans la maquette » (carte d'imbrication, 4.3), à trancher par T.
- **Sous le seuil** : CA-TAB, CA-SIGN, CH-PUB, CH-CTRL, PU-HOTE, AT-ID, AT-API, AT-BASE, AT-CONTRIB, AT-TACHES,
  AT-OBS, AT-INTERNE. Ce sont des fondations sans usage direct (justifiées) ou des modules qui attendent un ajout
  écrit (enrichis).

## 4. Les composants d'écran : les 21 zones de la maquette

Une ligne par zone d'`architecture.js`, avec le rôle, les données et les liens de `specification-elements.md`
(sections 2 et 3). La colonne « Fonctions » donne le module de la zone et la capacité, la disposition ou la lentille
qu'elle porte ; les liens d'une zone vers une autre (rubrique « Liens » de la spécification) ne sont pas comptés.

| Élément | Utilisateurs (U) | Parcours (P) | Questions | Fonctions nourries | Décisions éclairées | Documents alimentés | Risques réduits | Données valorisées | Total | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `contexte` (bandeau) | U1, U2, U3, U4, U6, U7 (P11), U8, U9 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 | — | PU-CTX, CA-CTX | — | — | perte du contexte (le bandeau dit ce qui est montré, `02-design.md`, 2.8) | `cartes/couches/*.json` (champ `periode`) ; S342 (« Registre des groupements », en DI-ACT) | 24 | ≥ 10 |
| `ariane` (fil du lieu) | — | — | — | PU-CTX, CA-CTX | — | — | perte du contexte (dire où l'on est) | `communes/*.json` (champ `fil`) ; `intercommunalites/*.json` (champ `fil`) | 5 | fusionné avec `contexte` : même module (PU-CTX), même rôle (dire le contexte en vigueur) ; aucun parcours ne nomme le fil, et la maquette le perd sous 768 px (EM6) |
| `recherche` | U1 (séance, tâche 1), U2, U3, U4, U9 | P1, P4, P7 | les 27 questions (indexées par la maquette, absentes de `recherche.json`) (à vérifier) | PU-RECH, CA-RECH | — | — | commune fusionnée mal rattachée (champ `a` des anciennes communes) | `recherche.json` | 12 | ≥ 10 |
| `dispositions` | U2, U3, U4, U6 | P5 (« disposition Préparer »), P8 (« disposition Acteurs »), P9 (« disposition Préparer »), P6 (« disposition Finances », devenue la lentille LE-FIN) (à vérifier) | — | PU-CTX, DI-EXP, DI-DIAG, DI-ACT, DI-PREP | — | — | surcharge d'indicateurs (quatre dispositions au lieu de sept ; seul le panneau change) | — | 13 | ≥ 10 |
| `garder` | U1 (besoin 4), U2, U3, U4, U6, U8, U9 | P1, P3, P5, P6, P7, P8, P9, P10 | — | AT-DOSS, CA-GARD | position de la commune en réunion (P5) ; priorités d'investissement (P9) | note avant une réunion (P5) ; note d'arbitrage (P9) | analyse reprise sur des données changées (version des données envoyée) ; perte du contexte | `meta.json` (`mise_a_jour`, `geographie`) | 24 | ≥ 10 |
| `exporter` | U1 (séance, tâche 4), U2, U3, U4, U5, U6, U7, U8, U9 | P1, P2, P3, P5, P6, P7, P8, P9, P10, P11 | — | PU-EXPORT, CA-EXPO | — | carte avec légende et source (PNG) ; tableau sourcé (CSV) ; extrait de diagnostic (Word) ; fiche « rendez-vous » ; diaporama du conseil ; dossier de subvention (H14) ; note avant une réunion (P5) ; ROB (P6) | chiffre sans source dans un document (code Sxxx, période, états) ; document refait de zéro | `cartes/couches/*.json` (couche courante) | 32 | ≥ 10 |
| `questions` (rail) | U1 (séance, tâche 1 : le vieillissement), U2, U3, U4, U6 | P1, P2, P3, P4 (entrée par une question) | les 27 questions | CH-QUEST, DI-EXP | — | — | surcharge d'indicateurs (une à quatre couches par question) | `cartes/questions.json` ; `contenus/sous-themes.yaml` | 41 | ≥ 10 |
| `lentilles` | U1, U2, U3, U4, U6, U7 (P11), U8, U9 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 | — | PU-COMP, LE-COMP, LE-FIN (désactivée jusqu'au C3), LE-RISQ (désactivée jusqu'au C3) | à qui s'adresser (P4) ; préparer une convention (P4) ; instruire un dossier (U9) | — | se tromper d'autorité compétente (le nom du porteur est toujours écrit, la couleur ne suffit pas) | `cartes/competences.json` ; S342 | 29 | ≥ 10 |
| `carte` | U1, U2, U3, U4, U6, U8, U9 | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | les 27 questions (couches et lieux) | PU-CARTE, CA-TAB (son équivalent accessible), LE-COMP (qui tient la compétence, en DI-ACT) | repérer les communes d'un programme (U8) | carte avec légende et source (PNG) ; diaporama du conseil | secret pris pour un zéro (secret en motif) ; carte inaccessible (équivalent en tableau, rôle « région ») | S002 (contours) ; `cartes/couches/*.json` ; `cartes/acteurs.json` (lieux) ; `cartes/plan.json` (S356) | 56 | ≥ 10 |
| `legende` | U1, U2, U3 (séance, tâche 5 : le hachurage) | — | — | PU-CARTE | — | carte avec légende et source (PNG, légende dessinée) | secret pris pour un zéro (motif et effectif de chaque état) ; carte inaccessible (la teinte n'est jamais seule) | `cartes/couches/*.json` (classes, états, source) | 8 | justifié : c'est la lecture obligatoire de la carte (classes, états, source), testée par la tâche 5 de la séance ; elle sert chaque question à travers la carte, sans champ propre à une question |
| `survol` | — | — | — | PU-CARTE | — | — | secret pris pour un zéro (le mot de l'état, sans unité) | `cartes/couches/*.json` (valeur `t`) | 3 | justifié : lecture de confort hors de l'état partagé, masquée aux lecteurs d'écran parce que son contenu est déjà dans le panneau ; le survol n'est jamais nécessaire (`02-design.md`, 2.6) |
| `synthese` (niveau ①) | U1 (séance, tâche 1 : une phrase), U2, U3, U7 (une phrase, trois chiffres) | P3 (synthèse), P11 | les 11 questions dont une couche a une lecture | PU-PANNEAU, DI-EXP, DI-DIAG | — | extrait de diagnostic (la synthèse, les trois chiffres) ; fiche « rendez-vous » | secret pris pour un zéro (la nature de la valeur est dite) | `cartes/questions.json` (lectures) ; `communes/*.json` (commune, intercommunalité, Côte-d'Or) | 25 | ≥ 10 |
| `explication` (niveau ②) | U2, U3, U4, U5, U6 (besoin 2, se situer) | P3 (évolution, semblables) | — | PU-PANNEAU, CA-CMP (écarts aux semblables) | programmation (P3) | ABS (P3) | comparaison au premier venu (le groupe est nommé) ; classement public (« au-dessus », « au-dessous », sans rang) | `communes/*.json` (`enjeux`, `groupe`, `groupe_taille`) | 13 | ≥ 10 |
| `exploration` (niveau ③) | U5, U10 (transparence) | P1, P3, P4, P5, P7, P10 (résultats « sourcés » ou « avec preuves ») | — | PU-SM, CA-PROV | — | — | chiffre sans source dans un document (méthode reprise dans le CSV) | `cartes/couches/*.json` (`methode`, `source`, `periode`, `fiche`) ; `indicateurs/*.json` ; `sources/*.json` | 14 | ≥ 10 |
| `decisions` (« Où ? Pourquoi ? Quelles décisions ? ») | U1 (séance, tâche 2), U2, U3, U4, U7, U9 | P1, P3, P4, P5, P7, P8, P11 | les 27 questions (politiques, ou rôles des lieux pour les six questions sans politique) | PU-COMP, LE-COMP, DI-EXP (ferme le panneau), DI-ACT (liste des 11 compétences) | à qui s'adresser (P4) ; instruire un dossier (U9) ; position de la commune en réunion (P5) | fiche « rendez-vous » (qui tient les compétences) | recommandation implicite (« montré sans recommandation ») ; se tromper d'autorité compétente (pivot et fondement) | `cartes/competences.json` ; `cartes/questions.json` (lieux : rôle, pourquoi) | 52 | ≥ 10 |
| `repartition` | U3, U4, U5, U6 (besoin 2, se situer) | — | — | PU-DIAG, DI-DIAG | — | — | classement public (des classes, pas un rang) | `cartes/couches/*.json` (`classes[].n`, `etats[].n`) | 8 | justifié : c'est la position de la commune parmi les 698 sans rang (RG20), le pendant de la légende en Diagnostiquer ; aucun parcours ne la nomme, et le lien avec le survol annoncé par la maquette n'existe pas (EM24) |
| `tableau` (territoires comparés) | U1 (séance, tâche 3), U2, U3, U4, U5, U6, U8 | P3, P6, P10 | — | PU-DIAG, CA-CMP, DI-DIAG | programmation (P3) ; ajuster le plan d'action (P10) ; repérer les communes d'un programme (U8) | tableau sourcé (CSV) ; extrait de diagnostic (tableau comparé) ; ROB (P6) | classement public (ordre alphabétique par défaut, EM5 corrigé) ; comparaison au premier venu | `communes/*.json` (`semblables`, `voisines`) ; `cartes/couches/*.json` | 23 | ≥ 10 |
| `serie` | U2, U3, U4, U5, U6, U8 | P3, P6, P10 | les 12 questions qui ont une série (spécification ; la maquette ne lit que la population, EM14) | PU-TEMPS, CA-TEMPS | ajuster le plan d'action (P10) | état sourcé des évolutions (P10) | évolution prise pour un effet | `series/*.json` (24) | 27 | ≥ 10 |
| `frise` | U2, U3, U4, U5, U6, U8 | P3 (jusqu'en 2070), P10 (avant, après) | les 12 questions qui ont une série (spécification ; la maquette ne lit que la population, EM14) | PU-TEMPS, CA-TEMPS | ajuster le plan d'action (P10) | — | millésimes non comparables (une vue incompatible le dit, règle 6) ; évolution prise pour un effet | `series/*.json` (années) | 26 | ≥ 10 |
| `institution` (fiche) | U1, U3, U4, U9 | P4 (« clic sur le syndicat → fiche »), P8 (adhésions, conventions) | — | PU-COMP, DI-ACT | à qui s'adresser (P4) ; préparer une convention (P4) ; ouvrir une discussion (P8) ; créer une entente (P8) | — | influence inférée (relations typées, cinq degrés de certitude) ; se tromper d'autorité compétente | `intercommunalites/242101491-cc-du-montbardois.json` ; `acteurs/intercommunalites/242101491-cc-du-montbardois.json` (81 relations) | 16 | ≥ 10 |
| `feuille` (téléphone) | — | — | — | PU-PANNEAU | — | — | carte inaccessible (mise en page du téléphone au zoom 200 %) | — | 2 | fusionné avec `synthese`, `explication` et `decisions` : « même contenu que le panneau, en feuille du bas » (`architecture.js`) ; la zone n'est posée sur aucun élément de la maquette (EM22) |

Ce que dit cette famille, en bref :

- **Les zones les plus servies** portent un champ de la question : `carte` (56), `decisions` (52)
  et `questions` (41). Les trois servent les 27 questions ; `decisions` le fait en disant qui agit : par les
  politiques pour 21 questions, par les rôles des lieux pour les six qui n'ont pas de politique.
- **Cinq zones sont sous le seuil.** `ariane` et `feuille` sont fusionnées (même module, même contenu) ; `legende`,
  `survol` et `repartition` sont justifiées : ce sont des lectures de la couche affichée, sans champ propre.
- **La zone `garder` atteint le seuil sans fonctionner avant le C2** : avant le compte, elle n'ouvre que l'état
  « permission » (`02-design.md`, 2.12).

## 5. Les 27 questions

Une ligne par question de `questions.json`. La colonne « Questions » reste vide : une question ne se sert pas
elle-même. La colonne « Fonctions » suit la règle 1.1 : toute question nourrit CH-QUEST, le rail de DI-EXP et la
carte ; une question qui a des séries nourrit aussi CA-TEMPS et PU-TEMPS ; une question qui a une politique, LE-COMP
et PU-COMP ; une question dont une couche a une lecture, PU-PANNEAU. La colonne « Données » donne d'abord les sources
des couches (carte d'imbrication, 2.4), puis celles des lieux (S344 pour les organismes, S347 pour les employeurs,
S356 pour les zones, S355 pour les gares, S331 et S332 pour le patrimoine), S342 quand la question a une politique,
enfin les sources sous contrat que l'inventaire y place sans qu'elles soient encore montrées. Les sources non
chargées sont affichées sans être comptées.

| Élément | Utilisateurs (U) | Parcours (P) | Questions | Fonctions nourries | Décisions éclairées | Documents alimentés | Risques réduits | Données valorisées | Total | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `cohesion/revenus` Où sont les revenus modestes ? | U2, U3 (P3), U4 (kit PLH), U5 (IRIS, carreaux) | P3 (revenus) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : demandeurs-emploi), PU-TEMPS, LE-COMP (politiques : social), PU-COMP | programmation (P3) | ABS (revenus, RSA) ; CTG (revenus) ; contrat de ville ; PLH (revenus) | secret pris pour un zéro (670 communes sur 698 en secret pour le taux de pauvreté) | S033 ; S034 ; S210 ; S344 ; S342 ; S329 (proposée par l'inventaire) ; S351 (proposée par l'inventaire) ; S359 (proposée par l'inventaire) | 26 | ≥ 10 |
| `cohesion/formation` Les habitants sont-ils formés ? | U2 | — | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), LE-COMP (politiques : education), PU-COMP | dimensionner une école ou un EHPAD (élèves des écoles) | CTG (écoles) ; PEDT (rangé au thème population par `dimensions.yaml`) (à vérifier) | — | S111 ; S106 ; S356 ; S344 ; S342 ; S028 (proposée par l'inventaire) ; S105 (proposée par l'inventaire) | 15 | ≥ 10 |
| `cohesion/droit` Où trouver de l'aide, où s'engager ? | U2, U10 (accès au droit) | — | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux) | — | — | — | S348 ; S344 ; S112 (proposée par l'inventaire) ; S311 (proposée par l'inventaire) ; HC37, HC48, HC98 (non chargées) (à vérifier) | 9 | enrichi par HC48 et HC98 (associations reconnues, subventions aux associations, C1 proposé) et par une politique, qui lui manque (carte d'imbrication, 2.3) ; c'est l'une des deux questions tournées vers l'habitant |
| `economie/emploi` Qui fait l'emploi ? | U2, U4, U5 (IRIS) | — | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : salaries-prives, emplois, demandeurs-emploi), PU-TEMPS, LE-COMP (politiques : economie), PU-COMP, PU-PANNEAU (lecture) | — | stratégie économique ; ABS (emploi) ; diagnostic de PLU (emplois) | — | S042 ; S027 ; S371 ; S347 ; S356 ; S344 ; S342 ; S313 (proposée par l'inventaire) ; S316 (proposée par l'inventaire) ; S327 (proposée par l'inventaire) ; S352 (proposée par l'inventaire) ; S358 (proposée par l'inventaire) ; S359 (proposée par l'inventaire) | 27 | ≥ 10 |
| `economie/navettes` Qui vient y travailler ? | U2, U3 (P5), U4, U5 (flux) | P5 (navettes), P8 (flux) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : actifs, emplois), PU-TEMPS, LE-COMP (politiques : mobilite), PU-COMP, PU-PANNEAU (lecture) | position de la commune en réunion (P5) ; ouvrir une discussion (P8) ; créer une entente (P8) | diagnostic de PLU (flux) ; PCAET (mobilités) ; note avant une réunion (P5) | — | S026 ; S027 ; S355 ; S347 ; S342 ; S029 (proposée par l'inventaire) ; S314 (proposée par l'inventaire) | 27 | ≥ 10 |
| `economie/entreprises` Les entreprises se renouvellent-elles ? | U2, U4, U8 (P10) | P10 (commerces, SIRENE) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : creations, etablissements-employeurs, procedures-collectives), PU-TEMPS, LE-COMP (politiques : economie), PU-COMP | ajuster le plan d'action (P10) | stratégie économique ; plan d'action PVD ou ACV (P10) | — | S049 ; S347 ; S042 ; S344 ; S342 ; S309 (proposée par l'inventaire) ; S372 (proposée par l'inventaire) | 21 | ≥ 10 |
| `economie/agriculture` Que produit la terre ? | U2, U4 | — | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), LE-COMP (politiques : economie), PU-COMP, PU-PANNEAU (lecture) | — | diagnostic de PLU (agriculture) ; PCAET (agriculture) | — | S340 ; S317 ; S313 ; S347 ; S356 ; S344 ; S342 ; S318 (proposée par l'inventaire) ; S319 (proposée par l'inventaire) ; S320 (proposée par l'inventaire) | 20 | ≥ 10 |
| `environnement/foncier` Combien d'espace consomme-t-on ? | U4, U9 (contraintes) | P7 (consommation d'espaces) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : espaces-consommes), PU-TEMPS, LE-COMP (politiques : urbanisme), PU-COMP, PU-PANNEAU (lecture) | faisabilité (P7) ; instruire un dossier (U9) | RTA ; diagnostic de PLU (consommation d'espaces, friches) ; PCAET ; liste des contraintes documentées (P7) | — | S077 ; S340 ; S079 ; S344 ; S356 ; S342 ; S350 (proposée par l'inventaire) | 24 | ≥ 10 |
| `environnement/risques` À quels risques est-on exposé ? | U1 (P4), U2 (kit 8), U3 (kit 8), U4, U9 | P4 (entrée), P7 (zonages de risques) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), LE-COMP (politiques : rivieres), PU-COMP | à qui s'adresser (P4) ; préparer une convention (P4) ; faisabilité (P7) ; instruire un dossier (U9) | DICRIM et PCS ; diagnostic de PLU (risques) ; PCAET (risques) ; liste des contraintes documentées (P7) ; matrice des responsabilités (P4) | se tromper d'autorité compétente (politique « rivières ») | S116 ; S356 ; S344 ; S342 ; S117 (proposée par l'inventaire) ; HC14, HC15, HC16 (non chargées) (à vérifier) | 27 | ≥ 10 |
| `environnement/eau` D'où vient l'eau, où vont les déchets ? | U1 (séance, tâche 2), U2 (kit 8), U3 (kit 8), U4 | P4 (sa question d'entrée, « Qui gère l'eau et les risques ? », n'existe plus sous ce nom) (à vérifier) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), LE-COMP (politiques : eau, dechets), PU-COMP | — | PCAET (S321) ; DICRIM et PCS (S321) | se tromper d'autorité compétente (syndicats emboîtés) | S340 ; S356 ; S347 ; S342 ; S321 (proposée par l'inventaire) ; HC82, HC83 (non chargées) (à vérifier) | 17 | ≥ 10 |
| `environnement/energie` Où en est la transition énergétique ? | U4 | — | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : consommation-logements), PU-TEMPS, LE-COMP (politiques : energie), PU-COMP | — | PCAET (S133, S135) | — | S135 ; S133 ; S347 ; S356 ; S344 ; S342 ; HC90, HC91 (non chargées) (à vérifier) | 15 | ≥ 10 |
| `environnement/patrimoine` Quel patrimoine protéger ? | U4, U9 (P7) | P7 (monuments) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), PU-PANNEAU (lecture) | consultation à prévoir (P7, architecte des Bâtiments de France) ; faisabilité (P7) | liste des contraintes documentées (P7) | — | S331 ; S340 ; S332 ; S344 ; S341 (proposée par l'inventaire) ; HC18, HC19 (non chargées) (à vérifier) | 15 | ≥ 10 |
| `institutions/finances` Quelles marges financières ? | U2, U3, U6 | P5 (comptes), P6, P9 | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : epargne-brute, encours-dette, depenses-fonctionnement), PU-TEMPS, PU-PANNEAU (lecture) | priorités d'investissement (P9) ; position de la commune en réunion (P5, moyens) | ROB (kit 2) ; analyse financière ; note d'arbitrage (P9) | — | S151 ; S344 ; S369 (proposée par l'inventaire) ; S370 (proposée par l'inventaire) ; S364 (non chargées) (à vérifier) | 21 | ≥ 10 |
| `institutions/fiscalite` Quels impôts locaux ? | U2, U3, U6 | P6 (taux votés) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux) | vote des taux | ROB (P6) ; analyse financière | — | S363 ; S344 ; S363-B, S363-C, S363-CFE (non chargées) (à vérifier) | 12 | ≥ 10 |
| `institutions/democratie` Qui gouverne ? | U2, U3, U6, U7 (élus en fonction), U10 (élus publiés) | P11 | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux) | — | fiche « rendez-vous » (élus) | donnée personnelle exposée (élus dans leur seule fonction publique) | S308 ; S333 ; S344 ; S301 (proposée par l'inventaire) ; S334 (proposée par l'inventaire) | 16 | ≥ 10 |
| `institutions/etat` Que fait l'État ici ? | U2, U3, U4, U6, U7, U8 (projets aidés) | P1 (aides), P9 (projets subventionnés), P10 (projets aidés), P11 (DETR, DSIL) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux) | attribution d'une subvention d'investissement de l'État ; contrôle de légalité d'un acte ; priorités d'investissement (P9) ; ajuster le plan d'action (P10) ; repérer les communes d'un programme (U8, S309 et S310) | dossier de subvention (P1) ; fiche « rendez-vous » (projets aidés) ; ROB (subventions, kit 2) | — | S209 ; S344 ; S309 (proposée par l'inventaire) ; S310 (proposée par l'inventaire) ; S311 (proposée par l'inventaire) ; S352 (proposée par l'inventaire) ; HC103 (non chargées) (à vérifier) | 27 | ≥ 10 |
| `logement/parc` Le parc est-il occupé ? | U2, U4, U8 (P10) | P10 (vacance) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : vacants-prives, logements), PU-TEMPS, LE-COMP (politiques : habitat), PU-COMP | ajuster le plan d'action (P10) | PLH (parc, vacance) ; OPAH ; plan d'action PVD ou ACV (P10) ; état sourcé des évolutions (P10) | champ de la donnée oublié (deux vacances, deux champs : parc privé depuis deux ans, recensement ; chaque couche le dit dans son titre) | S066 ; S065 ; S344 ; S342 ; S326 (proposée par l'inventaire) | 22 | ≥ 10 |
| `logement/acces` Se loger selon ses moyens ? | U2, U4 | — | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), LE-COMP (politiques : habitat), PU-COMP | contrôle des obligations de logement social ; anticiper une obligation de seuil (si l'obligation SRU figure au registre des obligations) (à vérifier) | PLH (SRU, prix) ; bilan SRU | — | S075 ; S069 ; S065 ; S347 ; S344 ; S342 ; S034 (proposée par l'inventaire) ; S360 (proposée par l'inventaire) ; S361, S362 (non chargées) (à vérifier) | 18 | ≥ 10 |
| `logement/energie` Les logements sont-ils économes ? | U2, U4 | — | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), LE-COMP (politiques : habitat, energie), PU-COMP | — | PLH (DPE F et G) ; OPAH | — | S071 ; S065 ; S344 ; S342 ; S133 (proposée par l'inventaire) ; S360 (proposée par l'inventaire) ; S365 (non chargées) (à vérifier) | 15 | ≥ 10 |
| `logement/construction` Construit-on ? | U2, U4, U8 (P10) | P10 (logements commencés) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : logements-commences), PU-TEMPS, LE-COMP (politiques : urbanisme, habitat), PU-COMP | ajuster le plan d'action (P10) | PLH (construction) ; diagnostic de PLU (construction) ; RTA (consommation d'espaces) | — | S068 ; S077 ; S065 ; S344 ; S342 | 20 | ≥ 10 |
| `population/evolution` La population évolue-t-elle ? | U2, U3, U4, U6 (kit ROB), U8 (P10) | P3 (décès, projections), P10 (population) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : population), PU-TEMPS, LE-COMP (politiques : urbanisme, habitat), PU-COMP, PU-PANNEAU (lecture) | ajuster le plan d'action (P10) ; anticiper une obligation de seuil ; dimensionner une école ou un EHPAD (projections) | ROB (population) ; diagnostic de PLU (population) ; état sourcé des évolutions (P10) | projection communale fabriquée (projections au département seulement) | S024 ; S025 ; S001 ; S077 ; S344 ; S342 ; S023 (proposée par l'inventaire) ; S028 (proposée par l'inventaire) ; S322 (proposée par l'inventaire) ; S367 (proposée par l'inventaire) | 32 | ≥ 10 |
| `population/arrivees` Qui arrive, et d'où ? | U2, U3, U4 | — | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), LE-COMP (politiques : habitat, urbanisme), PU-COMP, PU-PANNEAU (lecture) | — | diagnostic de PLU (population) | — | S025 ; S065 ; S344 ; S342 ; S368 (proposée par l'inventaire) ; S368-B, S368-D (non chargées) (à vérifier) | 15 | ≥ 10 |
| `population/ages` Quels âges, quels besoins ? | U1 (séance, tâches 1 et 3), U2, U3, U4, U5 (IRIS) | P1 (population âgée couverte), P3 (entrée) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : naissances), PU-TEMPS, LE-COMP (politiques : social), PU-COMP, PU-PANNEAU (lecture) | programmation (P3) ; dimensionner une école ou un EHPAD ; choix du site (P1) | ABS (âges) ; CTG (naissances, âges) ; PEDT | projection communale fabriquée | S023 ; S028 ; S347 ; S356 ; S344 ; S342 ; S034 (proposée par l'inventaire) ; S085 (proposée par l'inventaire) ; S323 (proposée par l'inventaire) ; S325 (proposée par l'inventaire) | 32 | ≥ 10 |
| `population/menages` Comment vivent les ménages ? | U2, U3, U4, U5 (IRIS) | P3 (personnes seules) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), LE-COMP (politiques : social, habitat), PU-COMP, PU-PANNEAU (lecture) | programmation (P3) | ABS (ménages, familles) ; CTG (familles) ; PLH (ménages) ; diagnostic de PLU (ménages) | — | S030 ; S032 ; S344 ; S342 ; S065 (proposée par l'inventaire) ; S328 (proposée par l'inventaire) | 22 | ≥ 10 |
| `services/soins` Se soigner près de chez soi ? | U2, U3, U4, U10 | P1 (entrée), P3 (accessibilité aux soins) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), CA-TEMPS (séries : apl-medecins), PU-TEMPS, LE-COMP (politiques : social), PU-COMP | choix du site (P1) | CLS (P1) ; ABS (santé) | — | S096 ; S085 ; S023 ; S347 ; S356 ; S344 ; S342 ; S315 (proposée par l'inventaire) ; S366, HC24 (non chargées) (à vérifier) | 24 | ≥ 10 |
| `services/deplacements` Se déplacer sans voiture ? | U2, U3, U4, U10 | P5 (lignes, versement mobilité) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), LE-COMP (politiques : mobilite), PU-COMP, PU-PANNEAU (lecture) | position de la commune en réunion (P5) | plan de mobilité ; PCAET (mobilités) ; ABS (mobilité) ; note avant une réunion (P5) | — | S065 ; S026 ; S355 ; S347 ; S342 ; S354 (proposée par l'inventaire) | 22 | ≥ 10 |
| `services/proximite` Les services du quotidien sont-ils proches ? | U2, U3, U4, U8 (France services), U10 | P2 (entrée), P8 (équipements) | — | CH-QUEST, DI-EXP (rail), PU-CARTE (couches et lieux), LE-COMP (politiques : numerique), PU-COMP | demande de labellisation (P2) ; itinérance (P2) ; ouvrir une discussion (P8) ; créer une entente (P8) ; repérer les communes d'un programme (U8) | SDAASP ; CTG (équipements) ; diagnostic de PLU (équipements) | — | S085 ; S148 ; S344 ; S356 ; S342 ; S105 (proposée par l'inventaire) ; S311 (proposée par l'inventaire) ; HC25 (non chargées) (à vérifier) | 27 | ≥ 10 |

Ce que dit cette famille, en bref :

- **Une question est sous le seuil** : `cohesion/droit`, qui n'a ni politique, ni série, ni lecture, ni parcours.
  Deux sources proposées par l'inventaire (HC48, HC98) et une politique l'enrichiraient.
- **Les questions des institutions passent le seuil par leurs parcours, pas par leurs fonctions** : aucune des quatre
  n'a de politique (carte d'imbrication, 2.3), et seule `institutions/finances` a des séries.
- **Les questions servies par le plus de parcours** sont `institutions/etat` (P1, P9, P10, P11) et
  `institutions/finances` (P5, P6, P9) ; neuf questions ne sont nommées par aucun parcours. C'est le reflet des dix
  parcours, écrits avant les 27 questions (section 7).

## 6. Les sources

### 6.1 Les 104 sources sous contrat

Une ligne par source, dans l'ordre de l'inventaire (section 1). Trois paires de **jumeaux stricts** sont réunies et
le disent dans leur libellé : S333 et S334 (élus des deux tours des municipales), S335 et S338 (libellés des nuances),
S318 et S319 (deux parts du recensement agricole, même place, même secret) ; 104 sources font donc 101 lignes. S304
(députés) et S305 (sénateurs) ne sont pas réunis : la première est lue par les fiches et par la note avant une
réunion, la seconde par la seule page du département.

Les colonnes appliquent les règles 1.1 à 1.4, lues ainsi pour une source :

- **Questions** : l'inverse exact de la section 5 (couches, lieux, S342 pour les politiques) ; une question où
  l'inventaire place la source sans qu'elle y soit montrée est écrite « (place proposée) » et compte. S001 compte les
  27 questions (« toutes les questions », inventaire).
- **Parcours** : un des dix points du parcours nomme la source, par son code ou par sa donnée (entre parenthèses, ce
  qu'il nomme : « routes » pour S356, « LOVAC » pour S066) ; P11 compte pour le contenu de la fiche « rendez-vous ».
- **Utilisateurs** : porteurs des parcours (1.2), métiers du thème de chaque question, destinataires des kits ;
  besoins de U8 et U9 (`01-fond.md`, 1.3) ; séance H7 pour U1 (tâches 1 à 3 : trouver sa commune, l'âge, l'eau
  potable, les semblables) ; U5 pour une donnée fine (IRIS, carreau, flux), une série ou les groupes de semblables ;
  U10 pour une question tournée vers l'habitant ou la transparence.
- **Fonctions** : CH-CALC (indicateur du registre `indicateurs_prototype.yaml`), PU-CARTE (couche de la carte
  d'imbrication 2.4, lieux, calques, contours), PU-PANNEAU (lecture de `questions.json` ou vue détaillée de `themes/`),
  PU-DIAG (fiche d'indicateur), CA-TEMPS et PU-TEMPS (série de `series/`), DI-ACT et PU-COMP (fichiers `acteurs/`),
  CH-GRAPHE (relations typées de ces fichiers), CA-EXPO et PU-EXPORT (kits « Produire » qui lisent la source), LE-FIN
  et LE-RISQ selon leur définition, et les places de l'inventaire (calques, « ce qui a changé », distances). **CH-ACQ,
  PU-SM et CA-PROV ne sont pas comptés** : ils servent les 104 sources de la même façon (contrat, fiche de source,
  provenance) ; les compter ajouterait trois entrées identiques à chaque ligne.
- **Documents** : les kits livrés d'après le code du site (`territoire.js` : PLAN_ABS, PLAN_ROB, `kitSubvention`,
  `noteReunion`), l'usage RDV des indicateurs (`catalogue.json`) pour la fiche « rendez-vous », les kits en plan quand
  une donnée qu'ils nomment n'a qu'une source sous contrat (`kits-documents.md`), les documents des parcours et ceux
  dont le nom désigne la donnée (bilan SRU, analyse financière, plan de mobilité). Quand un parcours et un kit donnent
  le même document, il est compté une fois, avec ses deux ancrages.
- **Risques** : seulement quand le contrat ou un document écrit la parade (secret repris tel quel, table de passage,
  champs personnels limités, licence, précision du producteur, limite d'un parcours).
- **Données** : ce que la source rend utilisable une fois publiée : couches des questions, fiches d'indicateur,
  séries, jauge, lieux, relations des fichiers `acteurs/`, fichiers propres.

| Élément | Utilisateurs (U) | Parcours (P) | Questions | Fonctions nourries | Décisions éclairées | Documents alimentés | Risques réduits | Données valorisées | Total | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| S001 Référentiel géographique (COG 2026, EPCI, populations de référence) | U1, U2, U3, U4, U5, U6, U8 | — | les 27 questions (inventaire : « toutes les questions ») | CH-CALC (indicateurs D01), CH-REF (référentiel, table de passage), PU-CARTE (couches des questions), CA-RECH (communes, anciennes communes, intercommunalités), PU-RECH (`recherche.json`), CA-CMP (tranche de population des groupes), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; ROB (kit livré) ; dossier de subvention (kit livré) ; note avant une réunion (kit livré) ; fiche « rendez-vous » (usage RDV de l'indicateur) | commune fusionnée mal rattachée (table de passage de 36 961 codes, dont 1 992 anciens codes) ; comparaison au premier venu (même densité, même tranche, même région) | 1 couche des questions ; 1 fiche d'indicateur ; `recherche.json` (698 communes, 13 anciennes, 19 intercommunalités) ; table de passage (36 961 anciens codes) | 54 | ≥ 10 |
| S002 Contours des communes 2026 (100 m) | — | — | — | CH-REF (contours), PU-CARTE (contours, zone `carte`) | — | — | licence non respectée (ODbL) | contours des 698 communes | 4 | justifié : fond de toutes les couches (zone `carte`) ; ses usages sont ceux de la carte, comptés à la section 4, et ne sont pas recopiés ici |
| S015 Grille communale de densité à 7 niveaux | U1, U2, U3, U4, U5, U6, U8 | P3 (semblables), P6 (groupe de 30 semblables), P10 (semblables hors programme) | — | CH-CALC (indicateurs C01), CA-CMP (niveau de densité des groupes, `proto/comparaison.py`), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | programmation (P3) ; ajuster le plan d'action (P10) | ABS (P3 ; kit livré) ; ROB (P6 ; kit livré) ; état sourcé des évolutions (P10) ; dossier de subvention (kit livré) ; fiche « rendez-vous » (usage RDV de l'indicateur) | comparaison au premier venu (même densité, même tranche, même région) | 1 fiche d'indicateur | 24 | ≥ 10 |
| S023 Recensement 2023, population par sexe et âge (POP1) | U1, U2, U3, U4, U10 | P3 (âges) | population/evolution (place proposée), population/ages, services/soins | CH-CALC (indicateurs D04, D05), PU-CARTE (couches des questions), PU-PANNEAU (lecture ; vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | programmation (P3) | ABS (P3 ; kit livré) ; dossier de subvention (kit livré) ; note avant une réunion (kit livré) ; CTG (kit en plan) | — | 3 couches des questions ; 2 fiches d'indicateur | 25 | ≥ 10 |
| S024 Populations municipales, 1968 à 2023 | U2, U3, U4, U5, U6, U8 | P3 (évolution depuis 1968), P10 (population) | population/evolution | CH-CALC (indicateurs D02), PU-CARTE (couches des questions), PU-PANNEAU (lecture ; vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-TEMPS (séries), PU-TEMPS, CA-EXPO (kits « Produire »), PU-EXPORT | programmation (P3) ; ajuster le plan d'action (P10) | ABS (P3 ; kit livré) ; état sourcé des évolutions (P10) ; ROB (kit livré) ; dossier de subvention (kit livré) ; note avant une réunion (kit livré) ; fiche « rendez-vous » (usage RDV de l'indicateur) ; diagnostic de PLU (kit en plan) | millésimes non comparables (populations recalculées dans le COG 2026, H3) | 1 couche des questions ; 1 fiche d'indicateur ; série `population` ; jauge du bandeau (`questions.json`) | 31 | ≥ 10 |
| S025 Série historique du recensement (naissances et décès entre deux recensements) | U2, U3, U4 | — | population/evolution, population/arrivees | CH-CALC (indicateurs D03N, D03M), PU-CARTE (couches des questions), PU-PANNEAU (lecture ; vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) | — | 2 couches des questions ; 2 fiches d'indicateur | 17 | ≥ 10 |
| S026 Recensement 2023, déplacements domicile-travail | U2, U3, U4, U10 | — | economie/navettes, services/deplacements | CH-CALC (indicateurs E06, M01), PU-CARTE (couches des questions), PU-PANNEAU (lecture ; vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) | — | 4 couches des questions ; 2 fiches d'indicateur | 20 | ≥ 10 |
| S027 Recensement 2023, emploi au lieu de travail | U2, U4, U5 | — | economie/emploi, economie/navettes | CH-CALC (indicateurs E03), PU-CARTE (couches des questions), PU-PANNEAU (lecture ; vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-TEMPS (séries), PU-TEMPS, CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) | — | 1 couche des questions ; 1 fiche d'indicateur ; séries `emplois`, `actifs` ; jauge du bandeau (`questions.json`) | 20 | ≥ 10 |
| S028 Naissances domiciliées | U2, U3, U4, U5 | — | cohesion/formation (place proposée), population/evolution (place proposée), population/ages | CH-CALC (indicateurs D06), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-TEMPS (séries), PU-TEMPS, CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) ; CTG (kit en plan) | — | 1 couche des questions ; 1 fiche d'indicateur ; série `naissances` | 21 | ≥ 10 |
| S029 Recensement 2023, population active | U2, U4 | — | economie/navettes (place proposée) | PU-PANNEAU (vues détaillées), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) | — | — | 7 | enrichi par une couche de `economie/navettes`, où l'inventaire la place sans qu'elle y soit montrée |
| S030 Recensement 2023, ménages et couples | U2, U3, U4 | P3 (personnes seules) | population/menages | CH-CALC (indicateurs D07), PU-CARTE (couches des questions), PU-PANNEAU (lecture ; vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | programmation (P3) | ABS (P3 ; kit livré) ; dossier de subvention (kit livré) ; diagnostic de PLU (kit en plan) ; PLH (kit en plan) | — | 2 couches des questions ; 1 fiche d'indicateur | 19 | ≥ 10 |
| S032 Recensement 2023, familles | U2, U3, U4 | — | population/menages | CH-CALC (indicateurs D08), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) ; CTG (kit en plan) | — | 2 couches des questions ; 1 fiche d'indicateur | 16 | ≥ 10 |
| S033 Revenus localisés (Filosofi), commune | U2, U3, U4 | P3 (revenus) | cohesion/revenus | CH-CALC (indicateurs R01, R02), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | programmation (P3) | ABS (P3 ; kit livré) ; dossier de subvention (kit livré) ; note avant une réunion (kit livré) ; fiche « rendez-vous » (usage RDV de l'indicateur) ; PLH (kit en plan) ; CTG (kit en plan) | secret pris pour un zéro (repris tel quel ; 670 communes en secret pour le taux de pauvreté) | 2 couches des questions ; 2 fiches d'indicateur ; jauge du bandeau (`questions.json`) | 24 | ≥ 10 |
| S034 Foyers allocataires des Caf par prestation | U2, U3, U4 | — | cohesion/revenus, logement/acces (place proposée), population/ages (place proposée) | CH-CALC (indicateurs R05), PU-CARTE (couches des questions), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) | fausse précision (arrondi à 5 du producteur, contrat) | 1 couche des questions ; 1 fiche d'indicateur | 16 | ≥ 10 |
| S042 Établissements et effectifs salariés (Flores), 17 secteurs | U2, U4 | — | economie/emploi, economie/entreprises | CH-CALC (indicateurs E04), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | dossier de subvention (kit livré) | — | 3 couches des questions ; 1 fiche d'indicateur | 15 | ≥ 10 |
| S049 Créations d'entreprises (SIDE) | U2, U4, U5 | — | economie/entreprises | CH-CALC (indicateurs E05), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-TEMPS (séries), PU-TEMPS, CA-EXPO (kits « Produire »), PU-EXPORT | — | dossier de subvention (kit livré) | — | 1 couche des questions ; 1 fiche d'indicateur ; série `creations` | 16 | ≥ 10 |
| S065 Recensement 2023, logement | U2, U3, U4, U5, U10 | — | logement/parc, logement/acces, logement/energie, logement/construction, population/arrivees, population/menages (place proposée), services/deplacements | CH-CALC (indicateurs L01S, L01V, M02), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-TEMPS (séries), PU-TEMPS, CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) ; diagnostic de PLU (kit en plan) ; PLH (kit en plan) | champ de la donnée oublié (vacance au sens du recensement, dite dans le titre) | 8 couches des questions ; 3 fiches d'indicateur ; série `logements` ; jauge du bandeau (`questions.json`) | 38 | ≥ 10 |
| S066 Logements vacants du parc privé (LOVAC) | U2, U4, U5, U8 | P10 (LOVAC) | logement/parc | CH-CALC (indicateurs L02), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-TEMPS (séries), PU-TEMPS, CA-EXPO (kits « Produire »), PU-EXPORT | ajuster le plan d'action (P10) | état sourcé des évolutions (P10) ; ABS (kit livré) ; dossier de subvention (kit livré) ; note avant une réunion (kit livré) ; fiche « rendez-vous » (usage RDV de l'indicateur) ; PLH (kit en plan) | secret pris pour un zéro (secret du producteur repris tel quel, contrat) ; champ de la donnée oublié (parc privé, vacance de plus de deux ans) | 1 couche des questions ; 1 fiche d'indicateur ; série `vacants-prives` ; jauge du bandeau (l'inventaire la donne à S066 ; `questions.json` la donne à L01V, S065) (à vérifier) | 26 | ≥ 10 |
| S068 Logements autorisés et commencés (Sitadel, séries communales) | U2, U4, U5, U8 | P10 (logements commencés) | logement/construction | CH-CALC (indicateurs L03), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-TEMPS (séries), PU-TEMPS, CA-EXPO (kits « Produire »), PU-EXPORT | ajuster le plan d'action (P10) | état sourcé des évolutions (P10) ; dossier de subvention (kit livré) ; diagnostic de PLU (kit en plan) ; PLH (kit en plan) | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | 1 couche des questions ; 1 fiche d'indicateur ; série `logements-commences` | 23 | ≥ 10 |
| S069 Statistiques DVF (ventes et prix par commune) | U2, U4 | — | logement/acces | CH-CALC (indicateurs L05), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) ; PLH (kit en plan) | — | 1 couche des questions ; 1 fiche d'indicateur | 14 | ≥ 10 |
| S071 Diagnostics de performance énergétique (DPE) | U2, U4 | — | logement/energie | CH-CALC (indicateurs L06), PU-CARTE (couches des questions), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) ; PLH (kit en plan) | champ de la donnée oublié (« parmi les DPE », dit dans le titre) | 1 couche des questions ; 1 fiche d'indicateur | 14 | ≥ 10 |
| S075 Communes et inventaire SRU | U2, U4 | — | logement/acces | CH-CALC (indicateurs L04), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | contrôle des obligations de logement social | ABS (kit livré) ; dossier de subvention (kit livré) ; fiche « rendez-vous » (usage RDV de l'indicateur) ; PLH (kit en plan) ; bilan SRU (nommé par le thème) | — | 1 couche des questions ; 1 fiche d'indicateur | 17 | ≥ 10 |
| S077 Consommation d'espaces naturels, agricoles et forestiers | U2, U3, U4, U5, U9 | P7 | environnement/foncier, logement/construction, population/evolution | CH-CALC (indicateurs F01), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-TEMPS (séries), PU-TEMPS, CA-EXPO (kits « Produire »), PU-EXPORT | faisabilité (P7) ; consultation à prévoir (P7) ; instruire un dossier (U9) | liste des contraintes documentées (P7) ; dossier de subvention (kit livré) ; note avant une réunion (kit livré) ; fiche « rendez-vous » (usage RDV de l'indicateur) ; diagnostic de PLU (kit en plan) ; RTA (usage RT de F01, kit en plan) ; PCAET (kit en plan) | — | 2 couches des questions ; 1 fiche d'indicateur ; série `espaces-consommes` ; jauge du bandeau (`questions.json`) | 32 | ≥ 10 |
| S079 Sites de Cartofriches | U4 | — | environnement/foncier | CH-CALC (indicateurs F04), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | dossier de subvention (kit livré) ; diagnostic de PLU (kit en plan) | champ de la donnée oublié (friches « recensées », dit dans le titre) | 1 couche des questions ; 1 fiche d'indicateur | 13 | ≥ 10 |
| S085 Base permanente des équipements 2025 (nombres par commune) | U2, U3, U4, U10 | P8 (BPE) | population/ages (place proposée), services/soins, services/proximite | CH-CALC (indicateurs Q01), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | ouvrir une discussion (P8) ; créer une entente (P8) | ABS (kit livré) ; dossier de subvention (kit livré) ; note avant une réunion (kit livré) ; diagnostic de PLU (kit en plan) ; CTG (kit en plan) | — | 3 couches des questions ; 1 fiche d'indicateur | 25 | ≥ 10 |
| S096 Accessibilité potentielle localisée (APL) aux généralistes | U2, U3, U4, U5, U10 | P1, P3 | services/soins | CH-CALC (indicateurs S01), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-TEMPS (séries), PU-TEMPS, CA-EXPO (kits « Produire »), PU-EXPORT | choix du site (P1) ; programmation (P3) | dossier de subvention (P1 ; kit livré) ; ABS (P3 ; kit livré) ; note avant une réunion (kit livré) ; fiche « rendez-vous » (usage RDV de l'indicateur) ; CLS (P1, « s'il existe ») | — | 1 couche des questions ; 1 fiche d'indicateur ; série `apl-medecins` ; jauge du bandeau (`questions.json`) | 27 | ≥ 10 |
| S105 Annuaire de l'éducation | U2, U3, U4, U10 | — | cohesion/formation (place proposée), services/proximite (place proposée) | — | — | — | — | — | 6 | justifié : rattache chaque école de S106 à sa commune ; sans lui, la couche « élèves des écoles » (ED1) n'existe pas |
| S106 Effectifs d'élèves par école | U2 | — | cohesion/formation | CH-CALC (indicateurs ED1), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) ; CTG (kit en plan) | — | 1 couche des questions ; 1 fiche d'indicateur | 13 | ≥ 10 |
| S111 Recensement 2023, diplômes et formation | U2 | — | cohesion/formation | CH-CALC (indicateurs ED2), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) | — | 2 couches des questions ; 1 fiche d'indicateur | 13 | ≥ 10 |
| S112 Délinquance enregistrée par commune | U2, U10 | — | cohesion/droit (place proposée) | PU-PANNEAU (vues détaillées) | — | — | secret pris pour un zéro (secret du producteur repris tel quel, contrat) | — | 5 | enrichi par une couche de `cohesion/droit` (place proposée par l'inventaire : « flèches de hausse et de baisse ») |
| S116 Arrêtés de catastrophe naturelle (GASPAR) | U1, U2, U3, U4, U9 | P4 | environnement/risques | CH-CALC (indicateurs EN1), PU-CARTE (couches des questions), LE-RISQ, CA-TEMPS (« ce qui a changé », C3), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | à qui s'adresser (P4) ; préparer une convention (P4) ; instruire un dossier (U9) | matrice des responsabilités (P4) ; dossier de subvention (kit livré) ; fiche « rendez-vous » (usage RDV de l'indicateur) ; DICRIM et PCS (kit en plan) | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | 1 couche des questions ; 1 fiche d'indicateur | 25 | ≥ 10 |
| S117 Risques majeurs par commune (GASPAR, DDRM) | U1, U2, U3, U4, U9 | P4 | environnement/risques (place proposée) | LE-RISQ, PU-PANNEAU (vues détaillées) | à qui s'adresser (P4) ; préparer une convention (P4) ; instruire un dossier (U9) | matrice des responsabilités (P4) ; diagnostic de PLU (kit en plan) ; PCAET (kit en plan) ; DICRIM et PCS (kit en plan) | — | — | 16 | ≥ 10 |
| S133 Consommation d'électricité et de gaz par commune | U2, U4, U5 | — | environnement/energie, logement/energie (place proposée) | CH-CALC (indicateurs NR1), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-TEMPS (séries), PU-TEMPS, CA-EXPO (kits « Produire »), PU-EXPORT | — | dossier de subvention (kit livré) ; PCAET (kit en plan) | secret pris pour un zéro (secret du producteur repris tel quel, contrat) ; commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) ; millésimes non comparables (séries comparables depuis 2018, contrat) | 1 couche des questions ; 1 fiche d'indicateur ; série `consommation-logements` | 21 | ≥ 10 |
| S135 Registre des installations de production d'électricité | U4 | — | environnement/energie | CH-CALC (indicateurs NR2), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | dossier de subvention (kit livré) ; PCAET (kit en plan) | — | 1 couche des questions ; 1 fiche d'indicateur | 12 | ≥ 10 |
| S148 Haut et très haut débit fixe | U2, U3, U4, U10 | — | services/proximite | CH-CALC (indicateurs N01), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) | — | 1 couche des questions ; 1 fiche d'indicateur | 15 | ≥ 10 |
| S151 Comptes des communes (OFGL) | U2, U3, U5, U6 | P5 (comptes), P6, P9 (comptes) | institutions/finances | CH-CALC (indicateurs FI1, FI2, FI3), PU-CARTE (couches des questions), PU-PANNEAU (lecture ; vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-TEMPS (séries), PU-TEMPS, LE-FIN, CA-EXPO (kits « Produire »), PU-EXPORT | position de la commune en réunion (P5) ; priorités d'investissement (P9) | note avant une réunion (P5 ; kit livré) ; ROB (P6 ; kit livré) ; note d'arbitrage (P9) ; dossier de subvention (kit livré) ; fiche « rendez-vous » (usage RDV de l'indicateur) ; analyse financière (nommé par le thème) | — | 3 couches des questions ; 3 fiches d'indicateur ; séries `depenses-fonctionnement`, `epargne-brute`, `encours-dette` ; jauge du bandeau (`questions.json`) | 35 | ≥ 10 |
| S209 Projets aidés (DETR, DSIL, DPV, DSID) | U2, U3, U4, U6, U7, U8 | P1 (DETR), P9 (projets subventionnés), P10 (projets aidés), P11 (DETR, DSIL) | institutions/etat | CH-CALC (indicateurs FI5), CH-GRAPHE (relations typées), PU-CARTE (couches des questions), PU-DIAG (fiche d'indicateur, répartition, semblables), DI-ACT (fenêtre Acteurs), PU-COMP, LE-FIN, CA-EXPO (kits « Produire »), PU-EXPORT | choix du site (P1) ; priorités d'investissement (P9) ; ajuster le plan d'action (P10) ; attribution d'une subvention d'investissement de l'État | dossier de subvention (P1 ; kit livré) ; note d'arbitrage (P9) ; état sourcé des évolutions (P10) ; fiche « rendez-vous » (P11 ; usage RDV de l'indicateur) ; ROB (kit livré) ; note avant une réunion (kit livré) | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | 1 couche des questions ; 1 fiche d'indicateur ; 2 519 relations | 34 | ≥ 10 |
| S210 Impôt sur le revenu par collectivité (IRCOM) | U2 | — | cohesion/revenus | CH-CALC (indicateurs R03, R03I), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) ; dossier de subvention (kit livré) | secret pris pour un zéro (secret du producteur repris tel quel, contrat) | 1 couche des questions ; 2 fiches d'indicateur | 14 | ≥ 10 |
| S301 Répertoire national des élus, conseillers municipaux | U2, U3, U6, U7, U10 | P11 (élus en fonction) | institutions/democratie (place proposée) | CH-GRAPHE (relations typées), PU-PANNEAU (vues détaillées), DI-ACT (fenêtre Acteurs), PU-COMP, CA-EXPO (kits « Produire »), PU-EXPORT | — | fiche « rendez-vous » (P11) ; note avant une réunion (kit livré) | donnée personnelle exposée (élus dans leur fonction : champs limités au contrat) | 698 relations | 17 | ≥ 10 |
| S302 Répertoire national des élus, conseillers communautaires | U10 | — | — | CH-GRAPHE (relations typées), PU-PANNEAU (vues détaillées), DI-ACT (fenêtre Acteurs), PU-COMP | — | — | donnée personnelle exposée (élus dans leur fonction : champs limités au contrat) | 292 relations | 7 | justifié : seule source des délégués de la commune au conseil communautaire (décision 31), lue par la fenêtre Acteurs |
| S303 Répertoire national des élus, conseillers départementaux | U10 | — | — | CH-GRAPHE (relations typées), PU-PANNEAU (vues détaillées), DI-ACT (fenêtre Acteurs), PU-COMP, CA-EXPO (kits « Produire »), PU-EXPORT | — | note avant une réunion (kit livré) | donnée personnelle exposée (élus dans leur fonction : champs limités au contrat) | 718 relations ; conseillers départementaux de la note avant une réunion | 11 | ≥ 10 |
| S304 Répertoire national des élus, députés | U10 | — | — | PU-PANNEAU (vues détaillées), CA-EXPO (kits « Produire »), PU-EXPORT | — | note avant une réunion (kit livré) | donnée personnelle exposée (élus dans leur fonction : champs limités au contrat) | vue « parlementaires » des fiches | 7 | justifié : seule source des députés, lus par les fiches et par la note avant une réunion |
| S305 Répertoire national des élus, sénateurs | U10 | — | — | — | — | — | donnée personnelle exposée (élus dans leur fonction : champs limités au contrat) | page du département | 3 | fusionné avec S337 : même usage (les sénateurs du département) ; la décision 12 dit laquelle des deux garder |
| S306 Code officiel géographique 2026, communes et leur canton | — | — | — | CH-REF (« à rattacher au référentiel, ou à garder comme contrôle de S307 » : à décider) (à vérifier) | — | — | — | — | 0 | fusionné avec S307 : même usage (le canton de chaque commune) ; l'inventaire propose de la rattacher au référentiel ou de la garder comme contrôle de S307 |
| S307 Correspondance communes, cantons, circonscriptions | — | — | — | CH-REF (cantons, circonscriptions), PU-CARTE (calque de périmètre, proposé au C1) | — | — | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | — | 3 | justifié : seule source du canton et de la circonscription de chaque commune ; sans elle, S303 et S304 ne se rattachent à aucune commune |
| S308 Municipales 2026, participation au premier tour | U2, U3, U6 | — | institutions/democratie | CH-CALC (indicateurs A01), PU-CARTE (couches des questions), PU-DIAG (fiche d'indicateur, répartition, semblables), CA-EXPO (kits « Produire »), PU-EXPORT | — | dossier de subvention (kit livré) ; fiche « rendez-vous » (usage RDV de l'indicateur) | — | 1 couche des questions ; 1 fiche d'indicateur | 13 | ≥ 10 |
| S309 Petites villes de demain | U2, U3, U4, U6, U8 | P10 | economie/entreprises (place proposée), institutions/etat (place proposée) | CA-TEMPS (« ce qui a changé depuis », C3), PU-PANNEAU (vues détaillées), CA-EXPO (kits « Produire »), PU-EXPORT | ajuster le plan d'action (P10) ; repérer les communes d'un programme, sans classement (U8) | état sourcé des évolutions (P10) ; note avant une réunion (kit livré) | évolution prise pour un effet (P10, limite) | date d'entrée dans le programme (P10) | 18 | ≥ 10 |
| S310 Action cœur de ville | U2, U3, U6, U8 | — | institutions/etat (place proposée) | — | repérer les communes d'un programme, sans classement (U8) | plan d'action PVD ou ACV (nommé par le thème) | — | — | 7 | justifié : seule source du programme Action cœur de ville, que le besoin de U8 nomme (« carte des programmes ») |
| S311 France services | U2, U3, U4, U6, U8, U10 | P2 | cohesion/droit (place proposée), institutions/etat (place proposée), services/proximite (place proposée) | CA-SPAT (distances, C2 ; parcours 6.2) | demande de labellisation (P2) ; itinérance (P2) ; repérer les communes d'un programme, sans classement (U8) | SDAASP (nommé par le thème) | — | — | 15 | ≥ 10 |
| S312 Aires d'attraction des villes 2020 | — | — | — | PU-CARTE (calque de périmètre, proposé au C1), CA-CMP (l'inventaire dit « groupes de semblables » ; `proto/comparaison.py` ne lit que la densité et la population) (à vérifier), PU-PANNEAU (vues détaillées), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) | — | — | 5 | justifié : seule source du territoire fonctionnel (aire d'attraction), lue par le kit ABS et les fiches ; son rôle dans les groupes de semblables est à vérifier |
| S313 Recensement 2023, catégories socioprofessionnelles | U2, U4 | — | economie/emploi (place proposée), economie/agriculture | PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) | — | 1 couche des questions | 10 | ≥ 10 |
| S314 Flux domicile-travail entre communes | U2, U3, U4, U5 | P5, P8 (flux) | economie/navettes (place proposée) | PU-PANNEAU (vues détaillées) | position de la commune en réunion (P5) ; ouvrir une discussion (P8) ; créer une entente (P8) | note avant une réunion (P5) ; diagnostic de PLU (kit en plan) | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | — | 14 | ≥ 10 |
| S315 APL aux infirmiers, kinésithérapeutes, dentistes, sages-femmes | U2, U3, U4, U10 | P1 | services/soins (place proposée) | PU-PANNEAU (vues détaillées), CA-EXPO (kits « Produire »), PU-EXPORT | choix du site (P1) | dossier de subvention (P1) ; ABS (kit livré) ; CLS (P1, « s'il existe ») | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | — | 14 | ≥ 10 |
| S316 Capacités d'hébergement touristique | U2, U4 | — | economie/emploi (place proposée) | PU-PANNEAU (vues détaillées) | — | — | — | — | 4 | justifié : seule mesure du tourisme, dans la vue économie ; une couche de `economie/emploi` (place proposée) la ferait passer au seuil |
| S317 Orientation technico-économique des communes (OTEX 2020) | U2, U4 | — | economie/agriculture | PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées) | — | — | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | 1 couche des questions | 7 | justifié : seule orientation agricole par commune, couche de `economie/agriculture` |
| S318 + S319 Chefs d'exploitation de 55 ans ou plus ; Surface agricole irriguée (jumeaux stricts : deux parts du recensement agricole (TACCT), même place, même secret) | U2, U4 | — | economie/agriculture (place proposée) | — | — | — | secret pris pour un zéro (secret du producteur repris tel quel, contrat) ; commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | — | 5 | enrichi par la piste « reprises à venir » de `economie/agriculture` (inventaire) ; identifiants cités seulement dans `meta.json` |
| S320 Surface agricole et exploitations par culture (intercommunalité) | U2, U4 | — | economie/agriculture (place proposée) | PU-PANNEAU (vues détaillées) | — | — | secret pris pour un zéro (secret du producteur repris tel quel, contrat) | — | 5 | justifié : seule source des cultures, à l'intercommunalité ; elle ne se descend pas à la commune |
| S321 État écologique des cours d'eau | U2, U3, U4 | — | environnement/eau (place proposée) | PU-PANNEAU (vues détaillées) | — | PCAET (kit en plan) ; DICRIM et PCS (kit en plan) | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | — | 8 | enrichi par une couche de `environnement/eau`, où l'inventaire la place, et par les kits PCAET et DICRIM quand ils seront construits |
| S322 Projections de population 2018-2070 (Omphale), départements et régions | U2, U3, U4 | P3 | population/evolution (place proposée) | PU-PANNEAU (vues détaillées) | programmation (P3) ; dimensionner une école ou un EHPAD | ABS (P3) | projection communale fabriquée (département seulement, P3) | — | 10 | ≥ 10 |
| S323 Projections par sexe et âge (Omphale) | U2, U3, U4 | P3 | population/ages (place proposée) | PU-PANNEAU (vues détaillées), CA-EXPO (kits « Produire »), PU-EXPORT | programmation (P3) ; dimensionner une école ou un EHPAD | ABS (P3 ; kit livré) | projection communale fabriquée (département seulement, P3) | — | 12 | ≥ 10 |
| S324 Populations légales | U3, U6 | — | — | PU-PANNEAU (vues détaillées), CA-EXPO (kits « Produire »), PU-EXPORT | anticiper une obligation de seuil | ABS (kit livré) ; ROB (kit livré) | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | — | 9 | enrichi par la simulation de seuils et le registre des obligations (C3, v1 ; 43 obligations, 11 vérifiées) |
| S325 Population par âge, à l'IRIS | U2, U3, U4, U5 | P1 (âges à l'IRIS), P3 (âges à l'IRIS) | population/ages (place proposée) | PU-PANNEAU (vues détaillées), CA-EXPO (kits « Produire »), PU-EXPORT | choix du site (P1) ; programmation (P3) | dossier de subvention (P1) ; ABS (P3 ; kit livré) | — | tableau des quartiers (`demographie/quartiers`) | 15 | ≥ 10 |
| S326 Logements, à l'IRIS | U2, U4, U5 | — | logement/parc (place proposée) | CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) | — | colonnes du tableau des quartiers (parc social, vacance) | 8 | enrichi par le zoom jusqu'à l'IRIS (C1, v1) |
| S327 Actifs et chômage, à l'IRIS | U2, U4, U5 | — | economie/emploi (place proposée) | CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) | — | colonne du tableau des quartiers (chômage) | 8 | enrichi par le zoom jusqu'à l'IRIS (C1, v1) |
| S328 Familles, à l'IRIS | U2, U3, U4, U5 | — | population/menages (place proposée) | CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) | — | colonne du tableau des quartiers (familles monoparentales) | 9 | enrichi par le zoom jusqu'à l'IRIS (C1, v1) |
| S329 Revenus et pauvreté par IRIS (Filosofi 2021) | U2, U5 | — | cohesion/revenus (place proposée) | CA-EXPO (kits « Produire »), PU-EXPORT | — | ABS (kit livré) | secret pris pour un zéro (secret du producteur repris tel quel, contrat) | colonnes du tableau des quartiers (niveau de vie, pauvreté) | 8 | enrichi par le zoom jusqu'à l'IRIS (C1, v1) |
| S330 Contours des IRIS de la Côte-d'Or | U5 | — | — | CH-REF (contours des IRIS), PU-CARTE (tuiles des IRIS, C1), PU-PANNEAU (vues détaillées) | — | — | — | contours des IRIS | 5 | enrichi par les tuiles des IRIS (C1, v1), fond des cinq sources à l'IRIS |
| S331 Monuments historiques (Mérimée) | U4, U9 | P7 | environnement/patrimoine | PU-CARTE (couches des questions) | faisabilité (P7) ; consultation à prévoir (P7) ; instruire un dossier (U9) | liste des contraintes documentées (P7) | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) ; contraintes prises pour un certificat d'urbanisme (P7, limite) | 1 couche des questions ; lieux : 860 monuments (`cartes/lieux.json`) | 13 | ≥ 10 |
| S332 Musées de France (Muséofile) | U4 | — | environnement/patrimoine | PU-CARTE (lieux du patrimoine) | — | — | — | lieux : 20 musées (`cartes/lieux.json`) | 4 | fusionné avec S331 : mêmes lieux du patrimoine, même question, même fichier `cartes/lieux.json` (20 musées pour 860 monuments) |
| S333 + S334 Municipales 2026, élus au premier tour ; Municipales 2026, élus au second tour (jumeaux stricts : élus au premier et au second tour des municipales 2026 : même contenu, même usage) | U2, U3, U6, U10 | — | institutions/democratie, institutions/democratie (place proposée) | PU-CARTE (couches des questions) | — | — | donnée personnelle exposée (élus dans leur fonction : champs limités au contrat) ; influence inférée (« relié par ce conseil, rien de plus », 02, 2.4) | 1 couche des questions ; couche « nuance du conseil municipal » | 11 | ≥ 10 |
| S335 + S338 Municipales 2026, listes du premier tour (libellés des nuances) ; Sénatoriales 2026, candidatures (libellés des nuances) (jumeaux stricts : libellés officiels des nuances, municipales et sénatoriales : même grille, même usage) | — | — | — | — | — | — | donnée personnelle exposée (ni nom ni prénom chargés) | libellés officiels des nuances | 2 | justifié : libellés officiels des nuances, sans lesquels S333, S334, S336 et S337 n'affichent qu'un code (principe des sigles officiels) |
| S336 Législatives 2024, second tour par circonscription | U10 | — | — | — | — | — | donnée personnelle exposée (élus dans leur fonction : champs limités au contrat) ; influence inférée (« relié par ce conseil, rien de plus », 02, 2.4) | nuance des députés | 4 | enrichi par le vote par commune (décision 11, inventaire 2.5), qui attend T |
| S337 Sénatoriales 2026, sénateurs élus | U10 | — | — | — | — | — | donnée personnelle exposée (élus dans leur fonction : champs limités au contrat) ; influence inférée (« relié par ce conseil, rien de plus », 02, 2.4) | nuance des sénateurs (décision 12) | 4 | justifié : porte aussi l'usage de S305 (sénateurs du département) ; la décision 12 dit laquelle garder |
| S340 Occupation du sol par commune (CORINE 2018, niveau 1) | U2, U4 | — | economie/agriculture, environnement/foncier, environnement/eau, environnement/patrimoine | PU-CARTE (couches des questions), PU-PANNEAU (lecture) | — | — | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | 4 couches des questions | 13 | ≥ 10 |
| S341 Image principale des monuments et musées (Wikidata, Commons) | U4 | — | environnement/patrimoine (place proposée) | PU-CARTE (vignettes des lieux) | — | — | licence non respectée (auteur de chaque fichier crédité) | lieux : 779 photos créditées | 5 | justifié : seules vignettes des lieux du patrimoine et des fiches d'institution, chacune avec son crédit |
| S342 Groupements, adhésions et compétences (BANATIC) | U1, U2, U3, U4, U7, U9, U10 | P4 (GEMAPI), P5 (compétences), P8 (syndicats), P11 (compétences) | cohesion/revenus, cohesion/formation, economie/emploi, economie/navettes, economie/entreprises, economie/agriculture, environnement/foncier, environnement/risques, environnement/eau, environnement/energie, logement/parc, logement/acces, logement/energie, logement/construction, population/evolution, population/arrivees, population/ages, population/menages, services/soins, services/deplacements, services/proximite | CH-GRAPHE (relations typées), LE-COMP, DI-ACT (fenêtre Acteurs), PU-COMP | à qui s'adresser (P4) ; préparer une convention (P4) ; position de la commune en réunion (P5) ; ouvrir une discussion (P8) ; créer une entente (P8) ; instruire un dossier (U9) | matrice des responsabilités (P4) ; note avant une réunion (P5) ; fiche « rendez-vous » (P11) | donnée personnelle exposée (nom du président non gardé) ; se tromper d'autorité compétente (registre, puis règles par défaut) ; transfert récent ignoré (aucune parade écrite ; P4, limite) (à vérifier) | 22 326 relations ; `cartes/competences.json` (11 politiques, 146 porteurs, 698 communes) | 49 | ≥ 10 |
| S343 Répertoire national des élus, conseillers régionaux | U10 | — | — | CH-GRAPHE (relations typées), DI-ACT (fenêtre Acteurs), PU-COMP | — | — | donnée personnelle exposée (élus dans leur fonction : champs limités au contrat) | 718 relations ; conseillers régionaux de l'organigramme | 7 | justifié : seule source des élus régionaux, dans l'organigramme par échelon des 718 fichiers `acteurs/` |
| S344 Annuaire de l'administration (Service-public.fr) | U2, U3, U4, U6, U8, U10 | P1 (ARS), P2 (préfecture), P3 (CCAS, ARS) | cohesion/revenus, cohesion/formation, cohesion/droit, economie/emploi, economie/entreprises, economie/agriculture, environnement/foncier, environnement/risques, environnement/energie, environnement/patrimoine, institutions/finances, institutions/fiscalite, institutions/democratie, institutions/etat, logement/parc, logement/acces, logement/energie, logement/construction, population/evolution, population/arrivees, population/ages, population/menages, services/soins, services/proximite | CH-GRAPHE (relations typées), PU-CARTE (lieux du thème), DI-ACT (fenêtre Acteurs), PU-COMP | choix du site (P1) ; demande de labellisation (P2) ; itinérance (P2) ; programmation (P3) ; contrôle de légalité d'un acte (préfecture) ; contrôle des obligations de logement social (DREAL) | dossier de subvention (P1) ; ABS (P3) | donnée personnelle exposée (personnes affectées non demandées) | lieux : 1 033 organismes posés par thème ; 416 relations | 48 | ≥ 10 |
| S345 Représentants d'intérêts établis dans le département | U10 | — | — | DI-ACT (fenêtre Acteurs), PU-COMP | — | — | donnée personnelle exposée (organisations seulement) ; influence inférée (« relié par ce conseil, rien de plus », 02, 2.4) | rangée « professions et représentants » | 6 | justifié : rangée « professions et représentants » de la fenêtre Acteurs, au titre de la transparence (U10) |
| S346 Liste des déclarations publiées | U10 | — | — | — | — | — | donnée personnelle exposée (élus dans leur fonction : champs limités au contrat) ; influence inférée (« relié par ce conseil, rien de plus », 02, 2.4) | lien vers la déclaration dans « Qui décide » | 4 | justifié : un lien vers chaque déclaration publiée, sans rien en déduire (transparence) |
| S347 Répertoire SIRENE, établissements du département | U2, U3, U4, U5, U8, U10 | P10 (commerces) | economie/emploi, economie/navettes, economie/entreprises, economie/agriculture, environnement/eau, environnement/energie, logement/acces, population/ages, services/soins, services/deplacements | CH-GRAPHE (relations typées), PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), CA-TEMPS (séries), PU-TEMPS, DI-ACT (fenêtre Acteurs), PU-COMP | ajuster le plan d'action (P10) | état sourcé des évolutions (P10) | donnée personnelle exposée (entrepreneurs individuels jamais nommés) | 1 couche des questions ; séries `etablissements-ouverts`, `etablissements-fermes` ; lieux : 14 602 employeurs posés ; 1 243 relations | 32 | ≥ 10 |
| S348 Répertoire national des associations (Waldec) | U2, U10 | — | cohesion/droit | PU-CARTE (couches des questions), DI-ACT (fenêtre Acteurs), PU-COMP | — | — | donnée personnelle exposée (organisations seulement) | 1 couche des questions | 8 | enrichi par HC48 et HC98 (associations reconnues, subventions aux associations, C1 proposé), comme `cohesion/droit` |
| S349 Estompage du relief (BD ALTI), image de la Côte-d'Or | — | — | — | PU-CARTE (calque « relief ») | — | — | — | `calques/relief.png` | 2 | justifié : calque du fond pour la lisibilité de la carte ; aucun usage propre au-delà de la carte |
| S350 CORINE Land Cover, image de la Côte-d'Or | U4 | — | environnement/foncier (place proposée) | PU-CARTE (calque « occupation ») | — | — | licence non respectée (mention de Copernicus) | calque « occupation » (familles, décision 32) | 5 | justifié : calque du fond tiré de la même donnée que S340 (CORINE), qui porte ses usages communaux |
| S351 Filosofi carroyé à 200 m, carreaux du département | U2, U4, U5, U8 | P1, P2 | cohesion/revenus (place proposée) | PU-CARTE (calque « carreaux »), CA-SPAT (populations concernées, C2) | choix du site (P1) ; demande de labellisation (P2) ; itinérance (P2) | dossier de subvention (P1) | petit effectif surinterprété (valeurs approchées sous 11 ménages ; seuils, décision 32) | calque « habitants au carreau » | 15 | ≥ 10 |
| S352 Commande publique consolidée (DECP, decp.info) | U2, U3, U4, U6 | P5 (marchés) | economie/emploi (place proposée), institutions/etat (place proposée) | — | position de la commune en réunion (P5) | note avant une réunion (P5) | donnée personnelle exposée (entrepreneurs individuels jamais nommés) | — | 10 | ≥ 10 |
| S353 Balances comptables nature-fonction | U3, U6 | P6 | — | DI-ACT (fenêtre Acteurs), PU-COMP, LE-FIN | — | ROB (P6) ; analyse financière (nommé par le thème) | — | dépenses par fonction (piste « ce que coûte chaque politique », C1) | 9 | enrichi par la piste « ce que coûte chaque politique » (C1, inventaire) |
| S354 Taux du versement mobilité | U2, U3, U4, U10 | P5 | services/deplacements (place proposée) | CH-GRAPHE (relations typées), DI-ACT (fenêtre Acteurs), PU-COMP | position de la commune en réunion (P5) | note avant une réunion (P5) ; plan de mobilité (nommé par le thème) | licence non respectée (ODbL) | 718 relations | 14 | ≥ 10 |
| S355 Horaires des transports publics (GTFS) | U2, U3, U4, U10 | P5 | economie/navettes, services/deplacements | CH-GRAPHE (relations typées), PU-CARTE (gares, lignes), DI-ACT (fenêtre Acteurs), PU-COMP | position de la commune en réunion (P5) | note avant une réunion (P5) ; plan de mobilité (nommé par le thème) | licence non respectée (ODbL pour la SNCF) | lieux : 36 gares, arrêts et lignes ; 847 relations | 17 | ≥ 10 |
| S356 BD TOPO : routes, voies ferrées, eau, zones, quartiers et lieux-dits | U2, U3, U4, U8, U10 | P1 (routes), P2 (routes) | cohesion/formation, economie/emploi, economie/agriculture, environnement/foncier, environnement/risques, environnement/eau, environnement/energie, population/ages, services/soins, services/proximite | PU-CARTE (plan sous la commune), CA-SPAT (réseau routier des isochrones, P1 et P2) | choix du site (P1) ; demande de labellisation (P2) ; itinérance (P2) | dossier de subvention (P1) | — | lieux : `cartes/plan.json` (plan BD TOPO) | 24 | ≥ 10 |
| S357 Armoiries des communes (Wikidata, Commons) | — | — | — | DI-ACT (fenêtre Acteurs), PU-COMP | — | — | licence non respectée (auteur de chaque fichier crédité) | lieux : 440 blasons | 4 | justifié : vignette de la commune dans la fenêtre Acteurs, à valider par T (décision 51) |
| S358 Établissements employeurs et salariés du privé, par activité | U2, U4, U5 | — | economie/emploi (place proposée) | PU-PANNEAU (vues détaillées), CA-TEMPS (séries), PU-TEMPS | — | — | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) ; licence non respectée (ODbL) ; champ de la donnée oublié (secteur privé, effectifs de fin d'année) | séries `salaries-prives`, `etablissements-employeurs` | 12 | ≥ 10 |
| S359 Inscrits à France Travail (catégories A, B, C) | U2, U4, U5 | — | cohesion/revenus (place proposée), economie/emploi (place proposée) | PU-PANNEAU (vues détaillées), CA-TEMPS (séries), PU-TEMPS | — | — | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) ; fausse précision (arrondi à 5 du producteur, contrat) | série `demandeurs-emploi` | 11 | ≥ 10 |
| S360 Logements des bailleurs sociaux (RPLS) | U2, U4 | — | logement/acces (place proposée), logement/energie (place proposée) | PU-PANNEAU (vues détaillées) | — | — | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) ; champ de la donnée oublié (parc déclaré par les bailleurs) | — | 7 | enrichi par une couche de `logement/acces` (place proposée par l'inventaire, décision 53) |
| S363 Taux votés de la fiscalité directe locale (forme A) | U2, U3, U5, U6 | P6 | institutions/fiscalite | PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées), CA-TEMPS (séries), PU-TEMPS, LE-FIN, CA-EXPO (kits « Produire »), PU-EXPORT | vote des taux | ROB (P6 ; kit livré) | commune fusionnée mal rattachée (rattachée au COG 2026 par la table de passage, contrat) | 3 couches des questions ; séries `taux-foncier-bati-commune`, `taux-foncier-bati-intercommunalite` | 21 | ≥ 10 |
| S367 Décès domiciliés par commune et par année | U2, U3, U4, U5 | P3 (décès) | population/evolution (place proposée) | PU-PANNEAU (vues détaillées), CA-TEMPS (séries), PU-TEMPS | programmation (P3) | ABS (P3) | champ de la donnée oublié (décès domiciliés) | série `solde-naturel` | 13 | ≥ 10 |
| S368 Migrations résidentielles, principaux indicateurs (partie A) | U2, U3, U4 | — | population/arrivees (place proposée) | PU-PANNEAU (vues détaillées) | — | — | — | — | 5 | enrichi par une couche de `population/arrivees` (place proposée) et par les parties B et D (inventaire, 2.4) |
| S369 Comptes des groupements à fiscalité propre (OFGL) | U2, U3, U5, U6 | P5 (« comptes » : ceux de l'intercommunalité, sans que le parcours le dise) (à vérifier) | institutions/finances (place proposée) | PU-PANNEAU (vues détaillées), CA-TEMPS (séries), PU-TEMPS, LE-FIN, CA-EXPO (kits « Produire »), PU-EXPORT | — | ROB (kit livré) ; analyse financière (nommé par le thème) | champ de la donnée oublié (budget principal seul) | séries `depenses-fonctionnement`, `epargne-brute`, `encours-dette` ; fiche « Ses moyens », tableau des moyens | 18 | ≥ 10 |
| S370 Comptes des départements (OFGL) | U2, U3, U6 | — | institutions/finances (place proposée) | PU-PANNEAU (vues détaillées), LE-FIN | — | analyse financière (nommé par le thème) | champ de la donnée oublié (budget principal seul) | — | 8 | justifié : seul compte du département pilote ; même usage que S151, à l'échelon du département |
| S371 Salariés selon la sphère de l'économie (Flores) | U2, U4 | — | economie/emploi | PU-CARTE (couches des questions), PU-PANNEAU (vues détaillées) | — | — | champ de la donnée oublié (hors défense) | 1 couche des questions | 7 | justifié : seule source des sphères de l'économie (décision 61), couche « sphère présentielle » |
| S372 Procédures collectives (BODACC), département | U2, U4, U5 | — | economie/entreprises (place proposée) | CA-TEMPS (« ce qui a changé », C3), PU-PANNEAU (vues détaillées), PU-TEMPS | — | — | donnée personnelle exposée (SIREN jamais publié, comptes sans nom) | série `procedures-collectives` | 9 | enrichi par la veille sur la vie des entreprises (fonction clé 9, lot 12 ; `postes-besoins-fonctions.md`) |

Ce que dit cette famille, en bref :

- **61 lignes sur 101 passent le seuil ; 40 restent dessous** : 3 fusionnées (S305 avec
  S337, S306 avec S307, S332 avec S331), 16 enrichies par un ajout déjà écrit (une couche à une place proposée, le
  zoom à l'IRIS, la simulation de seuils, une piste de l'inventaire), 21 justifiées. Les justifiées sont des sources
  d'appui (contours, calques, libellés, vignettes, rattachements : S002, S105, S307, S335 et S338, S341, S349, S350,
  S357), la seule source d'une donnée que rien d'autre ne donne (S302, S304, S310, S312, S316, S317, S320, S343, S370,
  S371), des sources de transparence (S345, S346) et S337, qui porte aussi l'usage de S305.
- **Les sources les plus servies** sont le référentiel (S001, 54), BANATIC (S342, 49), l'annuaire (S344, 48), le
  logement du recensement (S065, 38), les comptes des communes (S151, 35) et les projets aidés (S209, 34) : chacune
  nourrit à la fois la carte, la fenêtre Acteurs ou les kits, et plusieurs parcours. La médiane des 101 lignes est 13.
- **Les élus, les nuances et la transparence** (S302, S304, S305, S335 à S338, S343, S345, S346) restent sous le
  seuil : aucune question ne les place. S301 (17), S303 (11), S333 et S334 (11) le passent, les premiers par
  `institutions/democratie`, S303 par la note avant une réunion et les relations. Ils servent la
  fenêtre Acteurs et la note avant une réunion, sans parcours propre.
- **Les sources à l'IRIS** (S326 à S330) attendent le zoom du cycle 1 : aujourd'hui, elles ne vivent que dans le
  tableau des quartiers du kit ABS.
- **S306 n'est lue par rien** (inventaire) : c'est la seule source à zéro.

### 6.2 Les sources hors contrat, par famille

Une ligne par famille de l'inventaire (section 2.2), plus une ligne pour les fiches préparées et les parties non
chargées (section 2.4). **Ces sources ne sont pas vérifiées sur un fichier** (méthode, 1.6) : leurs intérêts sont ceux
que leur donne la colonne « Place proposée » de l'inventaire, avec les parcours qui nomment leur donnée. Toutes les
entrées sont donc des propositions. Une famille additionne les intérêts de ses sources ; elle passe le seuil plus
facilement qu'une source seule, et le total ne dit pas que chaque source le passe. Les sources bloquées (HC50, HC55,
HC62, HC95, HC96, HC108, HC115, HC118, HC121, HC122 ; S361 à S366 pour la plupart) gardent leur place : le blocage
dit pourquoi elles ne sont pas chargées, pas qu'elles sont inutiles. Les sources de la famille « Économie » n'ont ni
parcours ni décision : les parcours P1 à P10 n'en nomment aucune (voir 7.4).

| Élément | Utilisateurs (U) | Parcours (P) | Questions | Fonctions nourries | Décisions éclairées | Documents alimentés | Risques réduits | Données valorisées | Total | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| Référentiels, géographie, zonages (HC01 à HC23, 23 sources) | U1, U2, U3, U4, U5, U6, U8, U9 | P1 (isochrones, HC02), P2 (isochrones), P4 (zonages de prévention, HC14), P7 (adresse HC01, cadastre HC05, PLU HC13, zonages HC14), P8 (isochrones) | environnement/foncier (HC06, HC13), logement/construction (HC06, HC13), economie/navettes (HC09), cohesion/formation (HC10), institutions/democratie (HC11), environnement/risques (HC14 à HC17), environnement/patrimoine (HC18 à HC21), economie/agriculture (HC23) | CA-RECH (recherche d'adresse, HC01), PU-RECH (adresses : BAN), CA-SPAT (isochrones, HC02), PU-CARTE (fond, calques, zonages), LE-RISQ (zonages, HC14 à HC16) | choix du site (P1) ; demande de labellisation (P2) ; itinérance (P2) ; à qui s'adresser (P4) ; préparer une convention (P4) ; faisabilité (P7) ; consultation à prévoir (P7 ; avis de l'architecte des Bâtiments de France, HC19) ; ouvrir une discussion (P8) ; créer une entente (P8) ; instruire un dossier (U9 : contraintes d'un lieu) | liste des contraintes documentées (P7) ; matrice des responsabilités (P4) ; dossier de subvention (P1) ; RTA (kit artificialisation, HC06) ; diagnostic de PLU (kit PLU, HC13) ; DICRIM et PCS (kit risques, HC14) | contraintes prises pour un certificat d'urbanisme (P7, limite) ; licence non respectée (HC12 : ODbL à arbitrer) | S356 et S071 (reliés par HC03) ; S331 (abords des monuments, HC19) | 46 | ≥ 10 |
| Équipements, services, santé, social (HC24 à HC50, 27 sources) | U2, U3, U4, U10 | P1 (FINESS, BPE géolocalisée), P3 (établissements pour personnes âgées, FINESS), P8 (équipements, distances) | population/ages (HC24, HC39 à HC41), services/soins (HC24, HC32, HC33), services/proximite (HC25, HC27 à HC30), environnement/risques (HC31), logement/energie (HC34), logement/parc (HC34), cohesion/formation (HC35, HC36, HC46, HC47), cohesion/droit (HC37, HC48), population/evolution (HC38), population/menages (HC43), cohesion/revenus (HC44, HC45) | PU-CARTE (équipements en points), CA-SPAT (distances, HC25), CA-TEMPS (« ce qui a changé », HC26) | choix du site (P1) ; programmation (P3) ; ouvrir une discussion (P8) ; créer une entente (P8) | dossier de subvention (P1) ; ABS (P3 ; manque du kit, HC42) ; CTG (manque du kit, HC39) ; contrat de ville (HC45) | donnée personnelle exposée (HC50 bloquée : fichier nominatif jamais lu) ; classement public (HC46 : « jamais en classement ») | S085 (version géolocalisée HC25, édition précédente HC26) | 32 | ≥ 10 |
| Économie, emploi, agriculture (HC51 à HC67, 17 sources) | U2, U4, U5 | — | economie/emploi (HC51 à HC53, HC55), economie/navettes (HC54), economie/entreprises (HC57 à HC62), economie/agriculture (HC64 à HC67) | PU-CARTE (zones d'activité, îlots, appellations), CA-TEMPS (ventes et cessions, C3), CH-CTRL (contrôles de S359 et de S347 : HC56, HC63) | — | — | — | S359 (contrôlée par HC56) ; S347 (contrôlée par HC63) ; S358 (complétée par HC53) ; S372 (complétée par HC60) | 14 | ≥ 10 |
| Logement, urbanisme, mobilité (HC68 à HC81, 14 sources) | U2, U3, U4, U10 | — | logement/parc (HC68, HC69), logement/energie (HC70), logement/acces (HC71, HC74), logement/construction (HC72), environnement/foncier (HC73), services/deplacements (HC75 à HC81) | PU-CARTE (zonages, aménagements, équipements) | — | PLH (manque du kit, HC68) ; OPAH (HC69) | donnée personnelle exposée (HC74 : agrégats seulement) | S355 (autocars, décision 40) | 15 | ≥ 10 |
| Eau, déchets, énergie, climat (HC82 à HC95, 14 sources) | U4 | — | environnement/eau (HC82 à HC88), environnement/risques (HC89), environnement/energie (HC90 à HC94) | DI-ACT (syndicats emboîtés, HC82), CH-GRAPHE (relation « contrat », HC82), CA-TEMPS (restrictions d'eau, C3), LE-RISQ (restrictions d'eau) | — | PCAET (manque du kit, HC90 ; avancement, HC91) | se tromper d'autorité compétente (HC82 tranche les syndicats emboîtés) | S342 (syndicats emboîtés de la fenêtre Acteurs : le lien n'est pas écrit source à source) (à vérifier) | 10 | ≥ 10 |
| Institutions, finances, droit, actes, presse (HC96 à HC126, 31 sources) | U1, U2, U3, U4, U6, U7, U9 | P1 (Fonds vert, HC103), P4 (Légifrance, HC96), P6 (strates, HC107), P9 (budget et plan pluriannuel internes, HC123 et HC124), P11 (échéances, HC102) | institutions/democratie (HC97, HC114, HC117), cohesion/droit (HC98), institutions/finances (HC99, HC107), institutions/etat (HC102, HC103, HC109, HC112), institutions/fiscalite (HC108), environnement/foncier (HC126) | LE-COMP (articles, circuits, HC96), LE-FIN (budgets, strate : HC99, HC105 à HC107), CA-CMP (strate officielle, HC107), CH-GRAPHE (relation « contrat », HC101), CA-TEMPS (calendrier des échéances, HC102), AT-INTERNE (HC123, HC124), AT-DOSS (HC124) | choix du site (P1) ; à qui s'adresser (P4) ; préparer une convention (P4) ; priorités d'investissement (P9) ; vote des taux (marge de fiscalité, HC108) ; attribution d'une subvention d'investissement de l'État (Fonds vert, HC103) ; anticiper une obligation de seuil (obligations, HC96) | ROB (manque du kit : HC107, HC124) ; dossier de subvention (P1) ; note d'arbitrage (P9) ; fiche « rendez-vous » (P11) ; matrice des responsabilités (P4) ; RTA (renvoi du kit, HC126) ; analyse financière (HC99) | erreur de droit (HC96 : articles en vigueur et versions) ; échéance oubliée (HC102) ; donnée personnelle exposée (HC118, HC120) ; licence non respectée (HC115, HC118, HC121, HC122 bloquées) | S353 (budgets annexes, décision 37) ; S369 et S370 (budgets annexes, décision 59) ; S363 (plafonds, décision 57) ; S336 (vote par commune, décision 11) ; répertoire des élus S301 à S305 (âge, sexe, profession, décision 29) | 48 | ≥ 10 |
| Fiches préparées et parties non chargées (S361 à S368-D, inventaire 2.4, 13 éléments) | U2, U3, U4, U5, U6, U10 | P6 (dotations, S364) | logement/acces (S361, S362), institutions/fiscalite (S363-B, S363-C, S363-CFE), institutions/finances (S364), population/evolution (S364), logement/energie (S365), services/soins (S366), population/arrivees (S368-B, S368-D) | LE-FIN (produit d'un point de taux, dotations) | vote des taux (S363-B) ; anticiper une obligation de seuil (simulation de seuils, S364) | PLH (kit, S362) ; ROB (P6) | licence non respectée (S363-B, S364 sans licence ; S366 sous ODbL à lire avec un juriste) | S363 (complétée par B, C et CFE) ; S368 (parties B, C et D) | 22 | ≥ 10 |

Ce que dit cette famille, en bref :

- **Les zonages et les données d'équipement à la commune et au point** (familles 1 et 2) sont les plus attendus par
  les parcours : P1, P2, P4, P7 et P8 les nomment. Sur les huit données marquées en gras (manquantes) dans
  `06-parcours.md`, sept sont dans ces deux familles (équipements géolocalisés, isochrones deux fois, FINESS,
  zonages de prévention, adresse, zones du PLU et cadastre) ; la huitième, le budget interne de P9, est dans la
  famille 6.
- **L'économie et la mobilité n'ont aucun parcours** : la vie des entreprises (lot 12) est une demande de T sans
  parcours écrit ; la presse (HC125, lot 10) n'a aucun intérêt compté, faute de place décidée (décision 21).
- **Les institutions et les finances** relient le plus de fonctions (LE-COMP, LE-FIN, CA-CMP, AT-INTERNE, AT-DOSS) :
  c'est la famille qui ouvre l'atelier.

## 7. Le bilan

Les chiffres de cette section sont recalculés par le script sur les lignes publiées des sections 2 à 6.

### 7.1 Éléments couverts et intérêts par élément

| Famille | Lignes | Minimum | Moyenne | Médiane | ≥ 10 | Fusionnés | Enrichis | Justifiés |
|---|---|---|---|---|---|---|---|---|
| Objets (section 2) | 28 | 3 | 27,1 | 24,5 | 21 | 2 | 3 | 2 |
| Capacités, dispositions, lentilles, modules (section 3) | 42 | 0 | 24,0 | 22,5 | 30 | 0 | 4 | 8 |
| Zones de la maquette (section 4) | 21 | 2 | 21,6 | 23 | 16 | 2 | 0 | 3 |
| Questions (section 5) | 27 | 9 | 21,0 | 21 | 26 | 0 | 1 | 0 |
| Sources sous contrat (section 6.1 : 104 sources en 101 lignes) | 101 | 0 | 14,3 | 13 | 61 | 3 | 16 | 21 |
| **Ensemble** | **219** | **0** | **19,3** | **15** | **154** | **7** | **24** | **34** |

- **219 lignes couvrent 222 éléments** : 28 objets, 42 fonctions (10 capacités, 4 dispositions, 3 lentilles,
  25 modules), 21 zones, 27 questions, 104 sources sous
  contrat (trois paires de jumeaux en une ligne). S'y ajoutent **7 lignes de familles hors contrat** (126 sources HC
  et 13 fiches ou parties de l'inventaire, 2.4), de 10 à 48 intérêts, tenues à part : une famille additionne ses
  sources et ne se compare pas à un élément seul.
- **Le maximum est CH-ACQ (123)** : sa colonne « Données » compte les 104 sources. Sans lui, le maximum est 76 (objet
  Territoire).
- **Les 4 234 intérêts des 219 lignes** se répartissent ainsi : fonctions 816, utilisateurs 775, questions 702, données 679,
  parcours 445, documents 360, décisions 241, risques 216. Décisions et risques sont les colonnes les plus minces :
  ce sont des listes fermées (1.4), et un risque n'est compté que si sa parade est écrite.
- **Sensibilité à la colonne « Questions »**, la plus généreuse pour les fonctions et les zones (règle 1.1) : sans
  elle, la moyenne passe de 19,3 à 16,1, la médiane de 15 à 14, et 148 lignes restent à 10 ou plus au lieu de 154.
  Six lignes seulement dépendent d'elle pour passer le seuil ; le verdict d'ensemble ne tient donc pas à cette règle.
- **47 entrées des matrices sont marquées « (à vérifier) »**, plus une dans la table des postes (1.3) ; aucune n'est
  comptée (liste en 7.6).

### 7.2 Les éléments sous le seuil, et leur sort

65 lignes sur 219 sont sous le seuil. Aucune n'est proposée à la suppression : la consigne est de conserver toutes
les sources et tous les travaux en cours (`08-prompt-version-2.md`, points 1 et 2), et le seuil dit où un élément manque d'usage écrit, pas
qu'il est inutile.

| Verdict | Nombre | Éléments |
|---|---|---|
| **Fusionné** | 7 | Acteur avec Institution ; Responsabilité avec Compétence ; `ariane` avec `contexte` ; `feuille` avec `synthese`, `explication` et `decisions` ; S305 avec S337 (décision 12) ; S306 avec S307 ; S332 avec S331 |
| **Enrichi** | 24 | Réglementation (HC96) ; Document stratégique (HC13, HC91) ; Géographie à façon (agrégation, C2) ; CA-SIGN et AT-CONTRIB (modèle de contribution, `01-fond.md`, 1.6) ; CH-CTRL (liens à ajouter) ; AT-INTERNE (territoire volontaire, C4) ; `cohesion/droit` (HC48, HC98, une politique) ; S029, S112, S360, S368 (une couche à la place que l'inventaire propose) ; S321 (couche de `environnement/eau`, kits PCAET et DICRIM) ; S318 et S319 (piste « reprises à venir ») ; S324 (simulation de seuils, registre des obligations) ; S326 à S329 (zoom jusqu'à l'IRIS, C1) ; S330 (tuiles des IRIS) ; S336 (vote par commune, décision 11) ; S348 (HC48, HC98) ; S353 (piste « ce que coûte chaque politique ») ; S372 (veille sur la vie des entreprises, lot 12) |
| **Justifié** | 34 | Signal ; Enjeu ou opportunité ; CA-TAB ; CH-PUB ; PU-HOTE ; AT-ID ; AT-API ; AT-BASE ; AT-TACHES ; AT-OBS ; `legende` ; `survol` ; `repartition` ; S002 ; S105 ; S302 ; S304 ; S307 ; S310 ; S312 ; S316 ; S317 ; S320 ; S335 et S338 ; S337 ; S341 ; S343 ; S345 ; S346 ; S349 ; S350 ; S357 ; S370 ; S371 |

Trois sortes d'éléments sont sous le seuil :

1. **Les fondations sans usage direct** : modules de service de l'atelier (AT-ID, AT-API, AT-BASE, AT-TACHES,
   AT-OBS), hébergement (PU-HOTE), passage de la chaîne (CH-PUB), contours, calques, libellés et vignettes (S002,
   S330, S335 et S338, S341, S349, S350, S357), rattachements (S105, S307). Leurs intérêts sont ceux de ce qu'ils
   portent ; la règle « directs seulement » (1.1) les leur refuse, à dessein.
2. **Les éléments qui attendent un ajout déjà écrit** : une donnée à charger (HC13, HC91, HC96, HC48, HC98), un
   cycle (zoom à l'IRIS au C1, contribution au C2, simulation de seuils au C3, données internes au C4) ou une couche à
   une place que l'inventaire propose. Ce sont les 24 « enrichis » : la feuille de route les règle sans rien
   inventer.
3. **Les doubles** : sept fusions, dont trois de sources (S305 et S337 attendent la décision 12 ; S306 n'est lue par
   rien).

### 7.3 Enseignements pour la feuille de route

**Très servis, pas encore construits.**

| Élément | Intérêts | Ce qui manque | Où c'est écrit |
|---|---|---|---|
| CA-SPAT (analyse spatiale) | 25 | Aucun module ; isochrones, populations concernées, équipements géolocalisés | `06-parcours.md`, 6.11 (quatre parcours) ; familles 1 et 2 hors contrat (46 et 32) |
| LE-FIN (finances) | 21 | Aucun module ; P6 demandait une « disposition Finances », qui n'existe plus (à vérifier, zone `dispositions`) | référentiel (cycle 3) ; section 3 |
| LE-RISQ (risques) | 17 | Aucun module ; zonages de prévention à charger (HC14 à HC16) | P4 ; famille 1 hors contrat |
| Zonages et équipements au point (hors contrat, familles 1 et 2) | 46 et 32 | Sept des huit données en gras de `06-parcours.md` | 6.2 |
| Kits en plan | diagnostic de PLU : 9 sources sous contrat déjà chargées ; PLH : 8 ; CTG : 6 ; PCAET : 5 ; DICRIM et PCS : 3 ; RTA : 1 (F01, usage RT) | Le kit seul : les données sont chargées | `kits-documents.md` ; fonction clé 5 (« deux sur huit ») |
| Registre des obligations | Dispositif 27 ; S324 enrichi | Publication du registre (11 obligations vérifiées sur 43) | fonction clé 8 (« brouillon, non publié ») ; `01-fond.md`, 1.7 |
| Événement, Scénario, Décision (acte) | 16, 15, 12 | « Ce qui a changé » et le calendrier (C3), les scénarios (C4) ; aucune délibération chargée (HC97, HC123) | section 2 |
| Zoom à l'IRIS | S326 à S330 sous le seuil, S325 au-dessus | Le palier IRIS de la carte (C1) | inventaire, cycle des sources à l'IRIS |

Le gain le moins coûteux est dans les **kits en plan** : leurs données sont toutes sous contrat et publiées ; seul le
plan type manque. Le gain le plus attendu par les parcours est l'**analyse spatiale avec ses données au point**.

**Construits, peu servis.**

- **CH-PUB (8) et CH-CTRL (5)** : la chaîne publie et contrôle sans servir directement ; CH-CTRL gagnerait ses liens
  à CH-ACQ, CH-CALC et CH-PUB (section 3).
- **S306** est chargée et lue par rien (0) ; **S349** (relief, 2) et **S335 et S338** (libellés, 2) ne servent que
  d'appui.
- **Les sources que l'inventaire dit citées seulement dans `meta.json`** sont presque toutes sous le seuil : S002,
  S305, S310, S318 et S319, S326 à S329, S335 à S338 (sauf S333 et S334), S346. Elles sont publiées, mais aucune page
  ne les montre : c'est là que l'écart entre « chargé » et « servi » est le plus net. S311, S333 et S334, S340 font
  exception.
- **Les zones `legende`, `survol` et `repartition`** sont construites dans la maquette et justifiées : elles lisent la
  couche affichée sans champ propre.

**Jumeaux à trancher par T.** Les paires capacité et module (CA-CTX et PU-CTX, CA-RECH et PU-RECH, CA-EXPO et
PU-EXPORT, CA-GARD et AT-DOSS, CA-SIGN et AT-CONTRIB) ; LE-COMP, DI-ACT et PU-COMP (« la même chose dans la
maquette », carte d'imbrication, 4.3) ; S305 et S337 (décision 12) ; S306 et S307 ; S340 et S350 (la même donnée
CORINE, en part communale et en image).

### 7.4 Ce que la matrice dit des parcours

- **Les utilisateurs prioritaires du cycle 1 sont inégalement servis.** Sur les 226 lignes (familles comprises), U2
  apparaît dans 167, U4 dans 153, U3 dans 134 ; **U1 dans 54 et U5 dans 59**, presque autant que les utilisateurs de
  l'État au cycle 2 (U8 : 55, U9 : 49). U1 ne porte qu'un parcours (P4) et U5 aucun (1.2) : leurs intérêts viennent
  des besoins, de la séance H7 et de la règle des données fines, pas d'un parcours.
- **Neuf questions ne sont nommées par aucun parcours** : `cohesion/formation`, `cohesion/droit`, `economie/emploi`,
  `economie/agriculture`, `environnement/eau`, `environnement/energie`, `logement/acces`, `logement/energie`,
  `population/arrivees`. Les dix parcours ont été écrits avant les 27 questions.
- **L'économie n'a aucun parcours** : ni dans les sources sous contrat (S042, S049, S358, S371, S372 ne sont nommées
  par aucun parcours ; S347 seulement par P10, pour les commerces) ni dans la famille hors contrat (6.2). Les lots 10
  à 12 demandés par T (presse, investissements, vie des entreprises) n'ont pas de parcours écrit.
- **P11 n'a pas ses dix points** : il ne compte que par le contenu de la fiche « rendez-vous » (1.1).
- **À proposer à T, sans rien trancher** : un parcours porté par U1 (la secrétaire de mairie seule, besoin 4 :
  « produire sans repartir de zéro »), un parcours porté par U5 (comparer et réutiliser), un parcours économique
  (développeur économique, poste 7), et les dix points de P11.

### 7.5 Codes et listes qui manquent (signalés ; rien n'est créé)

- **Codes d'utilisateurs** : le cabinet (poste 3) ; le directeur de l'action sociale ou du CCAS (poste 8), destinataire
  des kits ABS et CTG et du test H5 ; les métiers des thèmes sans code (action sociale, petite enfance et éducation,
  politique de la ville, santé, numérique, risques et sécurité civile, agriculture).
- **Document absent de la liste fermée** : le CRTE, nommé par l'usage de sept indicateurs (`catalogue.json`) et par
  F-DOC-07 (« Autres kits : PLH, PCAET, CRTE, budget vert »), n'est pas dans la liste 1.4 ; il n'est compté nulle
  part.
- **Légende des usages des indicateurs** : `catalogue.json` porte les codes POR, THE, ABS, SUB, PF, RDV, RT, CRTE
  sans légende dans le dépôt ; SUB, RDV et RT sont lus ici d'après `registres/fonctions.yaml` (F-DOC-03, F-RDV-01,
  F-DOC-04).
- **Un défaut de la matrice elle-même** : trois lignes (Dispositif, `economie/entreprises`, `logement/parc`) comptent
  à la fois la décision « ajuster le plan d'action (P10) » et le document « plan d'action PVD ou ACV (P10) », ce que
  la règle 1.1 interdit. L'excès est d'un intérêt par ligne ; aucune ne change de verdict (27, 21 et 22). À corriger
  à la prochaine reprise.

### 7.6 Les points « à vérifier »

**De la méthode** (section 1) : les porteurs de P1 à P10 (table 1.2, tous à valider par T) ; les rapprochements des
postes 4, 6, 7 et 9 avec U4 (le chef de projet peut être communal) ; la correspondance des kits en plan avec les
sources « par donnée nommée qui n'a qu'une source » (6.1) ; la légende des usages des indicateurs (7.5).

**Des données à charger**, citées dans les lignes sans être comptées : HC02 (quotas), HC13 à HC16, HC19, HC24, HC25,
HC83, HC91, HC96 à HC98, HC102 à HC104, HC123, HC124 ; S362, S363-CFE, S364, S365, S368-D.

**De fond**, élément par élément :

| Élément | Ce qui est à vérifier |
|---|---|
| Équipement ; S347 | Les EHPAD et les crèches de SIRENE : objet Équipement ou rôle d'une institution (à trancher par T) |
| Compétence ; S342 | « Transfert récent ignoré » : aucune parade écrite (P4, limite) |
| Eau, déchets, énergie (6.2) | Le lien entre SISPEA (HC82) et les syndicats emboîtés de BANATIC n'est pas écrit source à source |
| Indicateur | Nature, agrégation et comparabilité à ajouter au registre (05, 5.2) avant de compter deux risques |
| Signal | Ses utilisateurs : `06-parcours.md` ne nomme pas les signaux |
| Géographie à façon | P8 fait une sélection multiple sans dire qu'elle devient un territoire |
| Financement | S364 (dotations) : fiche bloquée |
| Scénario | HC124 (données internes, C4) |
| PU-CARTE ; zone `carte` | La règle « pas d'aplat d'un effectif » (04, 4.5) n'est pas vérifiée sur les 158 couches |
| CA-EXPO | L'export gardé dans un dossier (AT-DOSS, C2) |
| CA-SIGN | Quels utilisateurs déclarent : le référentiel ne leur donne pas de code |
| CA-RECH ; zone `recherche` | Les 27 questions et les institutions sont absentes de `recherche.json` |
| Zone `dispositions` | La « disposition Finances » de P6 n'existe plus : elle est devenue LE-FIN |
| PU-SM | Tâche 5 de la séance : le sens du hachurage se lit aussi dans la légende |
| AT-INTERNE | P9 et P10 (« (●) » dans 06, 6.11) ; aucune donnée interne versée |
| `environnement/eau` | La question d'entrée de P4 (« Qui gère l'eau et les risques ? ») n'existe plus sous ce nom |
| `cohesion/formation` | Le PEDT est rangé au thème population par `dimensions.yaml` |
| `logement/acces` | « Anticiper une obligation de seuil » vaut si l'obligation SRU figure au registre des obligations |
| S066 | La jauge du bandeau : l'inventaire la donne à S066, `questions.json` à L01V (S065) |
| S306 | La rattacher au référentiel ou la garder comme contrôle de S307 (à décider) |
| S312 | « Groupes de semblables » selon l'inventaire ; `proto/comparaison.py` ne lit que la densité et la population |
| S369 | P5 nomme « les comptes » sans dire ceux de l'intercommunalité |
