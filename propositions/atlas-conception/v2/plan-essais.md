# Le plan d'essais (livrable L4)

Chaque point « à vérifier » des documents de la version 2 devient un essai, avec :

- son critère de réussite ;
- son coût ;
- ce qu'il demande avant de commencer ;
- le cycle où il doit être fait ;
- la décision qu'il éclaire.

Les essais jetables, hors du site, sont autorisés par E7. Un essai qui demande un compte, un contact extérieur ou la
modification d'un contrat attend ton accord ; il est marqué **accord**.

Les coûts sont en heures de travail de Claude, ta relecture non comprise, sauf mention contraire. Ceux des essais
géographiques viennent de `recherches/verifications-geographiques.md` ; ceux des essais d'orchestration et de droit
sont des estimations.

## 1. Carte et géographie (G)

| Code | Point à vérifier | Essai | Critère de réussite | Coût | Demande | Cycle | Éclaire |
|---|---|---|---|---|---|---|---|
| G1 | MapLibre 6 et PMTiles tiennent les budgets sur la Côte-d'Or, poste et téléphone | Produire un PMTiles des 698 communes avec DuckDB (`ST_AsMVT`) et le paquet `pmtiles` ; page MapLibre 6.19 avec le fond Plan IGN ; valeurs séparées des géométries (feature-state) ; mesure sur le poste de référence et sur un téléphone de milieu de gamme | Premier affichage utile dans les budgets de la version 1 (7.4 : LCP ≤ 2,5 s sur mobile) ; taille de l'archive notée | 8 h | Aucune (session A de l'essai d'orchestration, V2-02) | C0b | Arbitrage D1, V2-24 |
| G2 | La carte se pilote au clavier et au lecteur d'écran | Parcours au clavier seul, puis avec NVDA, sur la page de G1, avec le tableau synchronisé et la zone `aria-live` | Zoom, déplacement et choix d'une commune au clavier ; la commune choisie est annoncée | 3 h | G1 | C0b | `02-design.md` (2.11) |
| G3 | Les isochrones de la Géoplateforme suffisent pour P1 et P2 | Isochrones de 10, 20 et 30 minutes depuis 10 France services de la Côte-d'Or (S311), espacées d'au moins 250 ms ; population couverte calculée sur les carreaux S351 | 30 réponses en moins de 30 s, sans erreur 429 ; population couverte notée | 3 h | Aucune (session B de l'essai d'orchestration) | C0b | CA-SPAT |
| G4 | DuckDB suffit à l'échelle nationale | Même chaîne que G1 sur le fichier national S002, comparée à tippecanoe sous WSL | Durée et taille mesurées ; on retient DuckDB si sa taille reste dans un facteur 1,5 de celle de tippecanoe | 4 h | Téléchargement du fichier national | C1 | Décision D9 de la version 1 |
| G5 | Les miniatures isométriques tiennent en icônes sur la carte | 867 miniatures en planche d'icônes MapLibre, affichées au zoom 13 et plus sur Montbard et Dijon | Pas de saccade au déplacement sur le poste de référence ; planche de moins de 2 Mo (estimation à vérifier) | 3 h (estimation) | G1 | C1 | Arbitrage C5, `02-design.md` (2.5) |
| G6 | Un fond Plan IGN aux couleurs d'Atlas se lit sous les aplats | Style dérivé du style `epure`, édité dans Maputnik, affiché dans la page de G1 | Le fond se lit sous les aplats ; contrastes du texte conformes | 6 h | G1 | C1 | Arbitrage D1 |
| G7 | Les bâtiments en 3D (BD TOPO) sont fluides | Bâtiments de Dijon en `fill-extrusion` sur la hauteur | Rendu sans saccade au zoom 16 ; part des bâtiments sans hauteur notée | 2 h | G1 | C1 | 4.5 de la version 1 |
| G8 | Un hébergeur sert les archives PMTiles par plages, avec cache | Servir une archive depuis un stockage objet et un CDN ; vérifier CORS et cache des plages | Deuxième lecture d'une tuile servie par le cache, en 100 ms ou moins | 2 h | **Accord** : compte chez un hébergeur | Avant C1 | V2-11 |
| G9 | Le moteur d'itinéraires change peu les durées | Valhalla et OSRM sur 20 itinéraires de la Côte-d'Or | Écart médian de durée de 10 % ou moins, sinon le moteur retenu est documenté | 2 h | G3 | C2 | CA-SPAT |
| G10 | Le RNB couvre la Côte-d'Or | `RNB_21.csv.zip` (90 Mo) : bâtiments actifs par commune, comparés à la BD TOPO et à la part des DPE (S071) qui portent un ID-RNB | Écart noté par commune ; ID-RNB retenu comme identifiant du bâtiment | 4 h | Téléchargement | C2 | Modèle (bâtiment) |
| G11 | Les fichiers fonciers sont accessibles | Conditions d'accès (Cerema, Datafoncier) pour une collectivité et pour un service de l'État | Conditions écrites et sourcées ; place dans Atlas décidée (atelier seulement) | 1 h | Aucune (lecture) | C2 | P7 |
| G12 | La BPE au point remplace les nombres par commune | Contrat et acquisition de `BPE25.parquet`, lu par DuckDB et filtré sur la Côte-d'Or ; comparaison à S085 ; répartition de la qualité de position | Nombres identiques à S085 pour au moins 99 % des couples commune et type | 3 h | **Accord** : nouveau contrat de source | C1 | P1, P2 |
| G13 | Filosofi 2021 et la légende des carreaux | Contrat S351 sur le carroyage 2021 ; légende réécrite d'après la documentation de l'INSEE | Somme des habitants des carreaux notée ; légende conforme à la documentation | 2 h | **Accord** : contrat et site (V2-21) | C0b | V2-21 |
| G14 | Les carreaux de la France entière tiennent en PMTiles | 2,3 millions de carreaux de 200 m, attribut `ind` seul, zooms 10 à 14 | Aucune tuile de plus de 500 Ko ; taille et durée notées | 3 h | G4 | C2 | Décision D9 de la version 1 |
| G15 | L'état des documents d'urbanisme par commune | Contrat des documents d'urbanisme de la Côte-d'Or (GPU) ; carte des trois états (document publié, RNU, ni l'un ni l'autre) | 698 communes classées ; les communes sans l'un ni l'autre listées | 3 h | **Accord** : nouveau contrat | C2 | P7 |
| G16 | Le zonage d'un PLUi se lit sous les aplats | Zonage du PLUi de Dijon Métropole en PMTiles | Zones lisibles au zoom 14 ; libellé et type au survol | 3 h | G15 | C2 | P7 |
| G17 | Les servitudes d'utilité publique sont exploitables | Servitudes de la Côte-d'Or par catégorie, comparées aux monuments (S331) et aux risques (S117) | Part des monuments qui ont une servitude AC1 notée | 3 h | G15 | C2 | P7 |
| G18 | Le nombre d'établissements SIRENE actifs en France | Comptage sur le fichier national | Nombre mesuré (l'extrapolation donne environ 18 millions) | 0,5 h | Téléchargement | C1 | 3.4 |
| G19 | Les licences de l'API Géorisques et du cadastre Etalab ; les agrégats de DVF | Lecture des conditions (la documentation de Géorisques refuse la lecture automatique : lecture à la main) ; agrégats de DVF par commune sans vente individuelle | Licences écrites et sourcées ; agrégats publiables | 3 h (estimation) | Aucune | C2 | V2-22 |
| G20 | Le géocodage d'adresse et les GTFS sous ODbL | Géocodage de 100 adresses de Montbard par la BAN ; inventaire des licences des GTFS de la Côte-d'Or | 100 adresses placées ; licence de chaque GTFS notée | 2 h (estimation) | Aucune | C1 | V2-23, 3.4 |

## 2. Recherche et performance (R)

| Code | Point à vérifier | Essai | Critère de réussite | Coût | Demande | Cycle |
|---|---|---|---|---|---|---|
| R1 | L'index statique national tient en quelques mégaoctets | Index des communes, intercommunalités, institutions et questions de la France, découpé par deux lettres ; poids total et poids moyen d'une tranche | Tranche moyenne sous 50 Ko compressée (estimation à confirmer) ; première réponse en moins de 100 ms | 2 h | Aucune | C1 |
| R2 | Zoom du navigateur à 200 % | Captures de la salle à 1 440 px avec un zoom de 200 % | Mise en page du téléphone, sans défilement horizontal | 1 h | Aucune | C0b |
| R3 | Repli sans WebGL 2 | Ouvrir la salle dans un navigateur sans WebGL 2 | Le tableau équivalent s'ouvre sur le même lieu et la même question | 1 h | G1 | C0b |

## 3. Méthode avec Claude (O)

Les essais O1 à O14 viennent de `recherches/orchestration-claude-code.md`, section 5. Leurs coûts sont des
estimations.

| Code | Point à vérifier | Critère de réussite | Coût |
|---|---|---|---|
| O1 | Les fonctionnalités citées existent dans la version installée (`claude --version`, `/doctor`, `/doctor prompt-audit`) | Liste des fonctions présentes ; liste des consignes périmées de `CLAUDE.md` | 0,5 h |
| O2 | Le coût réel en jetons des fichiers chargés (`/context all`, avant et après `SalleDesCartes.svelte` et `ATTENTES.md`) | Coûts mesurés, à la place des estimations | 0,5 h |
| O3 | Un crochet s'exécute sous Windows, en forme « exec » et en forme « shell » | Les deux formes passent | 1 h |
| O4 | Une règle `ask` interrompt bien en mode auto (sur `atlas.css`) | Interruption constatée, sinon crochet `PreToolUse` | 0,5 h |
| O5 | Une règle par chemin se charge et se décharge | Chargée à l'ouverture d'un composant, disparue après compaction | 1 h |
| O6 | Un worktree importe `proto` depuis lui-même | `taches.py tests-rapides` passe dans le worktree, sur son propre code | 1 h |
| O7 | Le lien des données brutes dans un worktree, sous Windows | Lien créé ; aucun accès concurrent à l'entrepôt | 1 h |
| O8 | Deux chaînes en parallèle avec `PROTO_DONNEES` distincts | Aucune gêne mutuelle | 1 h |
| O9 | La durée réelle des tests et les tests les plus lents (`--durations=20`) | Liste des tests lents ; plan pour atteindre 5 min | 1 h |
| O10 | Le coût du crochet `Stop` léger sur une journée | Coût par tour acceptable ; aucun faux blocage | Une journée d'usage |
| O11 | Le plan revient après `/compact` | Plan relu depuis le disque | 0,5 h |
| O12 | La configuration du projet dans une session en worktree de l'app de bureau | `cwd` et répertoire du projet affichés et justes | 0,5 h |
| O13 | Greffon d'intelligence du code (Python, Svelte) | Disponibilité ; lectures de fichiers économisées | 1 h |
| O14 | Un flux dynamique de sous-agents sur trois contrats | Coût et qualité notés avant d'étendre aux 104 | 2 h |
| O15 | **L'essai d'orchestration réel** : deux sessions parallèles en worktree (G1 et G3) | Durée, résumés de contexte, interventions de T, conflits à la fusion mesurés et comparés au travail à la suite | Le coût de G1 et G3, plus 1 h de mesure ; **attend V2-02** |

## 4. Droit (J)

Ces essais sont des relectures par un juriste, à trouver avec le porteur. Leurs coûts sont des jours de juriste,
estimés.

| Code | Ce qui est à relire | Critère | Coût | Cycle | Éclaire |
|---|---|---|---|---|---|
| J1 | Les circuits de compétences (11 politiques, règles par défaut, fondements) | Note écrite ; chaque règle publiée a un fondement relu | 3 à 5 jours | C0b à C1 | LE-COMP, décision 49 |
| J2 | Les nuances politiques sur l'étage public : republication et regroupement en familles | Note écrite (article 9 du RGPD, exceptions) | 0,5 jour | Avant l'ouverture publique | V2-09 |
| J3 | Les sources publiées sans licence affichée (S364, S363 forme B) | Note écrite, source par source | 0,5 jour | C1 | V2-25 |
| J4 | Les blasons et logos (droit d'auteur, droit des marques) | Note écrite | 0,5 jour | C1 | Décision 51 |
| J5 | DVF (durée de conservation) ; tuiles mêlant des sources sous ODbL | Note écrite | 0,5 jour | C2 | V2-22, V2-23 |
| J6 | Les 32 obligations restantes (H10) | Base légale et seuil confirmés pour chacune | 5 jours | C3 | H6, H10 |

## 5. Validation avec des utilisateurs et des experts (V)

| Code | Hypothèse | Essai | Critère | Coût | Demande | Cycle |
|---|---|---|---|---|---|---|
| V1 | H4 | Relecture des points d'attention de 20 communes par un expert de la Côte-d'Or (classeur existant) | Taux d'acceptation relevé | 1 jour d'expert, 2 h de préparation | **Accord** : contact de l'expert | C0b |
| V2 | H7, H8 | Questionnaire écrit sur dix phrases, puis cinq séances de 45 minutes (`01-fond.md`, 1.4) | Quatre personnes sur cinq réussissent les tâches en cinq minutes ; aucun contresens sur les phrases retenues | 6 h de séances, 1 jour de préparation et de synthèse | **Accord** (V2-13) | C1 |
| V3 | H11 | Cinq séances avec des agents de l'État sur la fiche « rendez-vous » | Informations essentielles trouvées en deux minutes | 4 h de séances, 0,5 jour de préparation (estimation) | **Accord** | C2 |
| V4 | H14 | Dix dossiers DETR ou DSIL publiés, comparés à l'export | Contexte repris pour l'essentiel | 3 h de Claude | Aucune (dossiers publiés) | C1 |
| V5 | H5 | Documents d'ABS pour trois CCAS | Avis favorable, comparé à leur dernière analyse | 2 jours | **Accord** | C2 |

## 6. Identité (I)

| Code | Point à vérifier | Essai | Critère | Coût | Demande | Cycle |
|---|---|---|---|---|---|---|
| I1 | Les communes de la Côte-d'Or ont une identité ProConnect (H12) | Recensement documentaire (Suite territoriale de l'ANCT, annuaires publics) | Part des communes équipées, sourcée | 2 h | Aucune | C1 |
| I2 | Le raccordement à ProConnect et les données transmises | Dossier de raccordement, déposé par le porteur | Raccordement accordé ; données reçues notées | — | **Le porteur** | Avant C2 |

## 7. La salle dans le navigateur (N)

Les points PV1 à PV14 de `specification-elements.md` (section 7) se vérifient dans un navigateur ou dans le code.
PV15 et PV16 sont des décisions de T : elles sont dans `decisions-ordonnees.md` (V2-28 et V2-29), pas ici.

| Code | Points | Essai | Critère de réussite | Coût | Demande | Cycle |
|---|---|---|---|---|---|---|
| N1 | Gestes et toucher : PV1, PV2, PV4 à PV7, PV9 | Sur la maquette, puis sur la page de G1 : double toucher, « toucher puis glisser », Maj + glisser, redimensionnement du panneau, mouvement réduit, glisser de la poignée, choix dans la recherche au toucher, hauteur basse à 375 × 812. Chrome en émulation du toucher, puis un téléphone réel. Puis les parcours P3, P4 et P6 joués sur la maquette, gestes comptés (`reponses-aux-lacunes.md`, 5.1) | Chaque point a une réponse observée, notée dans `specification-elements.md` (7) ; chaque écart a une correction proposée ; le nombre de gestes de chaque parcours est relevé et comparé au décompte attendu | 4 h (estimation) | Un téléphone réel pour Safari iOS (le tien) | C0b, avant T0b-16 et T0b-19 |
| N2 | Clavier, focus et contraste : PV3, PV8, PV10 | Parcours au clavier dans Chrome, Firefox et Safari ; arrêts de tabulation du canevas et de `#carte` ; retour du focus à la fermeture du dialogue ; contraste des traits de sélection et de comparaison mesuré sur les teintes les plus foncées | Un seul arrêt de tabulation sur la carte ; focus rendu au bouton d'origine ; contraste des traits de 3 : 1 ou plus (critère WCAG 1.4.11) | 2 h (estimation) | Aucune | C0b, avec G2, avant T0b-29 |
| N3 | Données de la chaîne et du site : PV11 à PV14 | Lecture de `proto/publication.py` (« Aucune exploitation »), du registre des indicateurs (code Sxxx d'une couche), de `cartes/acteurs.json` (« le plus proche, à N km ») et des composants du site (répartition, « Comparer », fiche d'institution, extrait Word) | Chaque point a sa réponse, avec le fichier et la ligne ; PV11 est porté à T s'il touche une règle | 2 h (estimation) | Aucune (lecture) ; ta décision pour PV11 si c'est une règle | C0b, avant T0b-11 et T0b-15 |

## 8. Faits à vérifier dans les documents (F)

Trois faits restent « à vérifier » dans `01-fond.md` sans être des hypothèses. Ils se vérifient par une lecture de
documents publiés ; un contact (centre de gestion, DGCL) attend ton accord.

| Code | Point à vérifier | Essai | Critère de réussite | Coût | Demande | Cycle | Éclaire |
|---|---|---|---|---|---|---|---|
| F1 | Open Collectivités de la DGCL : ce qu'il publie (fiches de données clés par collectivité), sa licence, son accès (`01-fond.md`, 1.2) | Lecture des pages publiées de la DGCL et de collectivites-locales.gouv.fr | Contenu, licence et accès notés et sourcés ; le recouvrement avec les fiches d'Atlas décrit | 0,5 h (estimation) | Aucune (lecture) | C0b | Positionnement (`defendabilite.md`) |
| F2 | La date des élections départementales et régionales (un report à 2028 a été débattu ; `01-fond.md`, 1.7) | Lecture du texte en vigueur sur Légifrance et des pages du ministère de l'Intérieur | Date et texte qui la fixe notés ; l'échéance n'est publiée qu'après cette vérification (H10) | 0,5 h (estimation) | Aucune (lecture) | C1, avant le calendrier des échéances | H10 |
| F3 | La part des secrétaires de mairie à temps partagé en Côte-d'Or (`01-fond.md`, 1.5) | Lecture des publications du centre de gestion de la Côte-d'Or et des études nationales publiées sur ce métier | Part sourcée, ou « non publiée » écrit tel quel ; le nombre de personnes à servir corrigé s'il y a lieu | 1 h (estimation) | Aucune (lecture) ; **accord** pour écrire au centre de gestion | C1 | U1, V2-13 (recrutement des séances) |

## 9. Le total, et l'ordre

| Famille | Nombre d'essais | Coût |
|---|---|---|
| G Carte et géographie | 20 | 60,5 h |
| R Recherche et performance | 3 | 4 h |
| O Méthode avec Claude | 15 | 12,5 h (O1 à O14 hors O10 : 11,5 h ; O15 : 1 h de mesure, G1 et G3 étant comptés en G), plus une journée d'usage (O10) |
| N Salle dans le navigateur | 3 | 8 h (estimation) |
| F Faits à vérifier | 3 | 2 h (estimation) |
| I Identité | 2 | 2 h, plus le dossier du porteur |
| J Droit | 6 | 10 à 12 jours de juriste |
| V Validation | 5 | environ 6,5 jours (journées de 8 h) : 1 jour d'expert, 10 h de séances, 2 jours pour V5, 2 jours de préparation et de synthèse, 3 h de Claude (V4) |
| **Total** | **57** | **environ 89 h de Claude, plus 10 à 12 jours de juriste et environ 6,5 jours de séances, d'expertise et de préparation** |

Le total de la première version de ce plan (51 essais, environ 82 h) était faux : la somme des lignes G donnait 60,5 h
et non 62,5 h, celle des lignes O 12,5 h et non 14 h (relecture adverse, RA-05 et RA-06). Les familles N et F ont été
ajoutées le 29 novembre (matrice de couverture, 12.4).

**L'ordre recommandé.** Ce qui débloque le chemin critique d'abord, puis ce qui a un délai extérieur.

1. **Tout de suite, sans accord** : O1, O2, O9 ; O3 et O4 (ils deviennent des tests de T0b-03) ; O6, O7 et O8
   (préalables de O15) ; G1 et G3 (dans l'essai O15 dès V2-02) ; G2 ; R2, R3 ; N1, N2, N3 ; F1.
2. **À lancer tout de suite parce que le délai est extérieur** (accord nécessaire) : J1, V1, V2 (questionnaire
   écrit), I1.
3. **Avec ton accord sur le contrat** : G13 (la légende est fausse aujourd'hui).
4. **Au cycle 1** : G4 à G8, G12, G18, G20, R1, J2 à J4, V2 (séances), V4, F2, F3.
5. **Au cycle 2 et après** : le reste.
