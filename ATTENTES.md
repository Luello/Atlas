# Attentes de T pour l'application

Ce document rassemble, en un seul endroit versionné, tout ce que T a demandé pour l'application au fil des séances
(du 5 au 17 novembre 2026), l'état de chaque demande, les décisions qui attendent T et ce qui reste à construire.

Le détail de chaque lot reste dans le bilan (`donnees/sorties/bilan-premiere-execution.md`, non versionné) et dans les
notes de `propositions/`. Ici, une ligne par attente, avec l'endroit où la retrouver.

**À tenir à jour** : chaque nouvelle demande de T s'ajoute ici, avec sa date, dès qu'elle est formulée. L'état d'une
ligne change avec le commit qui la livre. Une décision de T passe de la section 4 à la section 3.

États : **fait** ; **en partie** (ce qui manque est dit) ; **prévu** (planifié, rien de construit) ; **pas fait** ;
**attend T** (rien ne bouge sans sa décision).

## 1. Ce que l'application doit être

- **La plateforme de référence** pour centraliser l'information publique et comprendre stratégiquement son
  territoire. Elle ne prend pas de fonctions qui n'ont pas leur place ici, comme demander un rendez-vous (14 nov).
- **Un outil tactique et analytique décisif, pas un dictionnaire** qui range des informations. Chaque donnée est
  amenée à l'utilisateur de façon réfléchie, avec le moins de friction possible (15 et 16 nov).
- **Une interface d'analyse et d'accompagnement à la décision**, sur le modèle ergonomique d'une carte de jeu de
  stratégie (CK3) :
  - une carte multicouche et multi-échelle, avec les dimensions à prendre en compte ;
  - une carte hiérarchique, où chaque territoire est rattaché à un plus grand (14 et 15 nov).
- **La centralisation et l'interconnexion des données**, pour comprendre les ressorts et les moyens d'une politique
  publique. On doit savoir qui est compétent, qui décide, qui met en œuvre, qui finance et qui contrôle (16 nov).
  Le 17 nov, T juge cette typologie en six rôles faible, loin du réel : s'en tenir à ce qui est vrai et le
  schématiser.
- **Le maximum d'informations neutres** pour se repérer sociologiquement, sur la composition des territoires comme sur
  les décideurs (11 nov).
- **Des visuels qui portent une lecture ambitieuse** :
  - des repères faciles à saisir ;
  - des illustrations adaptées à ce qui est étudié : élus, monuments, lieux historiques (15 nov).
- **Tout questionner, ne rien laisser au détail** : chaque élément est tactique (15 nov).
- **Des éléments reliés, pas une simple centralisation multicouche** : chaque décision d'interface sert une
  organisation d'ensemble. La carte multi-échelle sert d'interface et renvoie vers des questions, des analyses et des
  capacités stratégiques (16 nov).
- **Une direction artistique cohérente, sans mélange de couleurs**, avec une palette réfléchie par thème. On repère
  d'un coup d'œil si une donnée est une statistique officielle ou non (16 nov).
- **Chaque lieu a ses spécificités** : ne pas comparer des territoires peu comparables. Les situations
  municipales sont largement étayées, articulées avec les autres niveaux quand c'est utile. On comprend tout de
  suite le territoire, ses enjeux et ses acteurs, au-delà des chiffres de l'INSEE et de la liste des élus (17 nov).
- **Des données cohérentes avec l'échelle affichée** : sur une commune, les élus de la commune, pas ceux de la
  métropole ; les liens, dépendances et gouvernances avec les autres niveaux sont schématisés (17 nov).
- **La transparence des calculs** : les choix et le détail des calculs sont expliqués discrètement dans
  l'application, derrière un « ? ». Des détecteurs d'anomalies apportent une explication (7 nov).

## 2. Les demandes et leur état

### Navigation, fiches, espaces

| Date | Demande de T | État | Où |
|---|---|---|---|
| 6 nov | Un prototype applicatif, avant de répondre aux questions | fait | site SvelteKit |
| 6 nov | Une navigation par thèmes qui permette d'approfondir chacun, au lieu d'une seule page de comparaison | fait | `cf74a39`, puis fiches en quatre espaces |
| 6 nov | Des interfaces réfléchies et élégantes, un parcours utilisateur travaillé | en continu | toute l'application |
| 6 nov | Les cartes | fait | explorateur de cartes, puis carte d'accueil |
| 7 nov | Calculs, choix et détails expliqués derrière un « ? » | fait | `1b68b37` |
| 7 nov | Des détecteurs d'anomalies qui expliquent | fait (seuils provisoires, section 4) | `1b68b37` |
| 13 nov | La fiche A4 d'abord | fait | `390b9ab` |
| 14 nov | Les fiches en quatre espaces : Portrait, Thèmes, Comparer, Produire | fait | `9a2c9ba` |
| 14 nov | L'espace « Produire » | fait : note avant une réunion, dossier de subvention, kits ABS et ROB | `db94b31`, `5c0550d`, `a817e2c` |
| 15 nov | Un signe visuel de hausse ou de baisse d'une année à l'autre (par exemple, les faits de délinquance) | fait : flèches neutres, écart en nombre | `0487b76` |
| 16 nov | Une navigation innovante et ambitieuse, sur une base cartographique, au croisement de toutes les attentes, avec des idées et des questions | proposé : une salle unique (lieu, question, temps, dossier), sept questions pour T | `propositions/navigation-salle.md` |
| 17 nov | Le profil des collectivités, les enjeux et la lecture sont mal amenés, mal interfacés, peu exploitables, et comparent des territoires peu comparables | fait : onglet « Situation », faits du territoire seul en huit sections sourcées, plus aucun écart aux « semblables » ni barre de position ; « Comparer » reste un espace à part (décision 27) | `200d18b` |

### Carte tactique

| Date | Demande de T | État | Où |
|---|---|---|---|
| 14 nov | Une interface tactique multicouche, construite sur les dimensions du territoire | fait | espace « Analyser » (`09d738b`), `contenus/dimensions.yaml` |
| 14 nov | L'axe du temps | fait | `642acf8` |
| 14 nov | Anticiper, avec les projections officielles | fait | `ec38c0d` |
| 15 nov | Une carte multicouche et multi-échelle comme base du tableau de bord, sur les vrais découpages (pas de damier) | fait : la carte est l'accueil de chaque territoire | `bfe6811` |
| 15 nov | Les monuments et lieux clés, affichés avec élégance, en volume | en partie : 867 lieux placés en volume ; les bâtiments de l'IGN en 3D ne sont pas faits | `9183ee5`, `bfe6811` |
| 15 nov | Un panneau de carte nettement plus large | fait | `4443d10` |
| 15 nov | La lecture du survol sur le côté, jamais sous la souris | fait | `4443d10` |
| 15 nov | Une carte hiérarchique : le zoom fait passer d'un niveau à l'autre, sans mettre en avant les voisines | fait | `4443d10` |
| 15 nov | Corriger l'INP | fait : moins de 200 ms sur les quatre pages mesurées | `4b891fe` |
| 16 nov | Zoomer à la molette sans Ctrl | fait | `56f27f7` |
| 16 nov | Une palette par thème, élégante | fait : une rampe par mode de lecture | `ed2f75d` |
| 16 nov | Bannir les « enjeux croisés » posés sous la carte | fait : contenu repris dans l'onglet Enjeux | `56f27f7` |
| 16 nov | Repenser l'onglet « Semblables » | fait : les semblables situent le territoire et donnent des idées de projets | `56f27f7` |
| 16 nov | Caractériser le territoire face aux autres de même échelle | fait : onglet Profil | `56f27f7` |
| 16 nov | Des lieux faciles à masquer | fait : bouton et touche L | `56f27f7` |
| 16 nov | Toutes les variables en aplats, plus de ronds | fait | `ed2f75d` |
| 16 nov | Voir d'un coup d'œil qu'une commune est agricole et quelle est son économie principale | fait : sol dominant, orientation agricole, premier secteur employeur | `ed2f75d` |
| 17 nov | Des couches géographiques activables sur la carte : rural ou urbain, relief, etc., avec de la finesse au sein des villes | fait : calques relief (IGN), occupation du sol (CORINE Land Cover) et habitants au carreau de 200 m (INSEE) ; seuils des carreaux à valider (décision 32) | `776fec4` |
| 16 nov | La photo principale de chaque lieu | fait : 779 photos sous licence libre, avec l'auteur | `4a8efc2` |
| 17 nov | L'onglet « Analyser » devient « Lire le territoire », dédié à cartographier les indicateurs aux différentes échelles des collectivités ; y rassembler le plus possible de données et d'indicateurs, différenciés selon leur origine | en partie : onglet renommé ; couches regroupées et filtrées par origine (statistique publique, registre, déclaration) ; valeur du département en repère, aux échelles de la commune et de l'intercommunalité ; trois couches de plus tirées des registres (établissements SIRENE, associations, monuments historiques) ; 101 couches de plus tirées des répartitions des vues détaillées (âges, familles, catégories sociales, diplômes, activité, logement, déplacements, équipements…), avec les valeurs mêmes des fiches, choisies dans le menu « Aplat » et chargées à la demande (décision 41). Reste à rassembler davantage (section 5, point 3) | `65000cf`, lot « répartitions en couches » |
| 17 nov | L'onglet principal (Territoire) : une base cartographique tactique, orientée vers un avantage décisif dans l'appréhension du territoire au-delà des données, au croisement des besoins des acteurs de terrain des collectivités | attend T : à discuter (décision 36) | `propositions/carte-tactique.md` |

### Tableau de bord et atouts décisifs

| Date | Demande de T | État | Où |
|---|---|---|---|
| 15 nov | Des fonctions tactiques qui apportent une plus-value décisive | conçu | `propositions/atouts-tactiques.md` |
| 15 nov | Un tableau de bord par collectivité, avec un suivi réfléchi des forces et des faiblesses | en partie : le panneau de la carte (Profil, Enjeux) en tient lieu. Les cadrans par famille, « ce qui a changé » et « mon suivi » ne sont pas faits. La coloration en forces et faiblesses attend T | atouts A |
| 15 nov | Dix idées, puis des interfaces et des visuels à valider | fait | `propositions/maquettes-atouts.html` |
| 15 nov | Repenser le « cockpit » (trop naïf sur les sujets sociaux et politiques) et la « signature » (peu de plus-value) | fait : abandonnés au profit de la carte d'accueil | `bfe6811` |
| 15 nov | Un espace dédié aux seuils réglementaires, tenu à jour | en partie : un moteur et un brouillon du registre des obligations existent. Rien n'est publié avant validation | `e08358e`, `propositions/obligations-a-valider.md` |

### Acteurs, politique, sociologie

| Date | Demande de T | État | Où |
|---|---|---|---|
| 11 nov | Les agents de la fonction publique visés et les fonctions à leur offrir | analyse faite, approfondie le 14 nov | bilan, 14 nov |
| 11 nov | Une dimension sur les acteurs politiques et sur les sociologies du territoire : qui est où, rattaché à quel parti | fait : thème « Acteurs et gouvernance », composition sociale, « Qui vit ici », nuances | `8e8c8e9`, `1e9271d` |
| 15 nov | Les couleurs politiques, pour les personnes et pour les territoires | fait : nuance attribuée par le ministère de l'Intérieur | `1e9271d`, `4443d10` |
| 15 nov | Intégrer les données politiques (organisation territoriale, personnes, couleurs) dans toute la navigation | fait pour l'essentiel : carte hiérarchique, « Qui décide », onglet Acteurs | `4443d10`, `5e17ece` |
| 15 nov | Les visages des élus, un clic vers d'autres informations, les réseaux sociaux | en partie : initiales pour tous et lien vers les déclarations publiées par la HATVP. Les photos des parlementaires ne sont pas publiées : l'Assemblée et le Sénat exigent un accord préalable. Les réseaux sociaux ne sont pas faits | section 4 |
| 16 nov | Remplacer « nuance non attribuée » par des données officielles | impossible : aucune source officielle ne donne la couleur politique des communes de moins de 3 500 habitants environ. Une autre couche est proposée | section 4 |
| 16 nov | Qui est compétent, qui décide, qui met en œuvre, qui finance et qui contrôle ; les liens, décisions et financements ; les contacts | fait. Le financement donne les dépenses de chaque collectivité compétente dans les fonctions de la politique (balances de la DGFiP, décisions 37 et 38) et, pour la mobilité, les taux du versement mobilité en vigueur sur le territoire (URSSAF, décision 39) ; la mise en œuvre de la mobilité nomme les réseaux de transport public qui desservent le territoire, avec leurs lignes, leur autorité organisatrice et le transporteur que nomment les horaires (transport.data.gouv.fr, décision 40), repris dans l'état des lieux de chaque commune et intercommunalité ; restent incomplets les contrats avec les opérateurs (délégations de service public, conventions) | onglet Acteurs (`9d73815`, `5e17ece`), `509a20c`, `15e221b`, `244c1e9` |
| 16 nov | Les référentiels nationaux : RNE, BANATIC, SIRENE, RNA, HATVP (représentants d'intérêts et déclarations) | fait : RNE, BANATIC, HATVP, SIRENE (établissements du département, personnes morales nommées) et RNA (associations actives) ; listes d'activités et de catégories par politique en brouillon, à relire | `d1b139e`, `b971c1b` |
| 16 nov | Les sources locales : arrêtés de délégation, délibérations, organigrammes, statuts, procès-verbaux, conventions, budgets, rapports d'activité, marchés | en partie : le mécanisme de versement est fait, aucune pièce n'est versée | `contenus/documents_locaux.yaml` |
| 16 nov | L'origine de chaque donnée reconnaissable par sa couleur, sa police ou son affichage | fait : six marques typographiques, sans couleur ajoutée | `contenus/provenances.yaml` |
| 17 nov | Cohérence d'échelle : sur une commune, ne pas montrer les élus de la métropole, mais schématiser les liens, dépendances et gouvernances | fait : délégués de la commune au conseil communautaire (ou ses sièges et la règle de droit quand le répertoire ne les nomme pas), sénateurs sur la page du département seulement ; schéma « Liens et gouvernance » en tête de l'onglet Acteurs | `200d18b` |
| 17 nov | Abandonner la typologie « compétent, décide, met en œuvre, finance, contrôle, cherche à peser », trop faible : s'en tenir à ce qui est vrai et le schématiser | fait : rubriques factuelles (qui exerce la compétence, assemblée qui délibère, présents sur le territoire, financement) ; contrôle dans le schéma ; représentants d'intérêts sur la page du département | `200d18b` |
| 17 nov | Intégrer les données sur les maires de mon-maire.fr | non repris : le site interdit toute reproduction sans accord écrit ; son contenu utile vient des sources ouvertes (mairie, adresse, téléphone et horaires de l'annuaire de l'administration ; maire du répertoire des élus) | décision 28 |

### Données et thèmes

| Date | Demande de T | État | Où |
|---|---|---|---|
| 6 nov | Intégrer beaucoup plus de données | fait : lots 1 à 9, puis patrimoine, nuances, usage du sol, gouvernance | bilan |
| 11 nov | Poursuivre l'intégration des sources et le plan de charge | fait : lots 1 à 17 | bilan |
| 11 nov | Les DPE : leur intérêt et leur exploitation | fait : étiquettes F et G | `96aa9b5` |
| 11 nov | Tout ce qui sert la capacité d'analyse et de décision, organisé avec l'existant ; agréger les sources en parallèle | fait : lots 3 à 9 | bilan |
| 13 nov | Agriculture et climat | fait : agriculture et cours d'eau ; climat par renvoi vers Climadiag Commune | `1208f6c` |
| 14 nov | Le vieillissement | fait : éventail des trois scénarios de l'INSEE | `cede9f6` |
| 15 nov | Projections jusqu'en 2070 | fait | `cede9f6` |
| 15 nov | Un plan de kits de documents réglementaires | fait : huit kits planifiés, deux construits (ABS, ROB) | `propositions/kits-documents.md` |
| 15 nov | Des familles de thèmes et des questions tirées des besoins des collectivités | fait | `7a932b0` |
| 15 nov | La presse locale : ce qui se dit, par thème, dans toute l'application | prévu (lot 10) | `propositions/suite-et-anticipation.md` |
| 15 nov | Les projets et investissements publics : entreprises liées, travaux lancés et à venir | en partie : aides DETR et DSIL ; marchés publics notifiés par les acheteurs publics du département (données essentielles de la commande publique), avec leurs titulaires, dans l'onglet « Situation » (décisions 22, 33, 34 et 35) ; avis de marché à venir (BOAMP) non chargés | `a43aecd` |
| 15 nov | La vie économique des entreprises : créations, pertes, types de marché | prévu (lot 12) | idem |
| 16 nov | Ne pas oublier les acteurs, les politiques, les médias et les enjeux économiques | acteurs et politiques faits ; médias et enjeux économiques = lots 10 à 12 | section 5 |
| 17 nov | Les petites communes souffrent d'indicateurs maigres et de comparaisons sans objet : étayer largement les situations municipales, les articuler avec les autres niveaux | fait : employeurs nommés, associations, mairie et horaires, équipements présents et absents, comptes et projets aidés, rattachements ; liens aux autres niveaux dans le schéma | `200d18b` |

### Méthode

| Date | Demande de T | État | Où |
|---|---|---|---|
| 5 nov | Réaliser la première exécution en autonomie, jusqu'au bilan ; ne s'arrêter que pour un registre, un seuil ou une règle | fait | bilan |
| 6 nov | Mesurer l'INP | fait : tâche `python taches.py inp` | `6e1b3c8` |
| 13 nov | Prévoir en détail l'organisation de la suite | fait | `propositions/suite-et-anticipation.md` |
| 14 nov | Approfondir les besoins des agents, selon la diversité des postes et des missions | fait : la fiche « rendez-vous » devient une note avant une réunion | bilan, 14 nov |
| 16 nov | Dix postes des collectivités, cinq besoins clés, dix pratiques du quotidien, et dix fonctions clés à en tirer | analyse faite, à valider par T. Deux manques en ressortent : l'export sourcé et la veille (section 5, points 6 à 8) | `propositions/postes-besoins-fonctions.md` |
| 14 nov | Mener les lots suivants en parallèle | fait : lots 15, 16 et 17 | `5a92f99`, `e08358e` |

## 3. Règles posées par T en séance

Elles complètent `CLAUDE.md`.

- Pas de prédiction du climat pour l'instant : un simple renvoi vers Climadiag Commune (15 nov).
- Les projections du grand âge vont jusqu'en 2070, l'horizon de l'INSEE, avec la mention de l'incertitude (15 nov).
- Pas de fonction étrangère à la compréhension du territoire, comme la prise de rendez-vous (14 nov).
- Carte :
  - les vrais découpages territoriaux ;
  - des aplats, jamais de ronds ;
  - aucune voisine mise en avant ;
  - la lecture du survol sur le côté ;
  - la molette zoome sans Ctrl (15 et 16 nov).
- La carte est la page d'accueil de chaque territoire ; le portrait passe dans son panneau (15 nov).
- Le patrimoine est chargé, avec des coordonnées contrôlées. Un lieu sans coordonnées sûres n'est pas placé (15 nov).
- Nuances politiques :
  - affichées en couleur (décision du soir du 15 nov, qui renverse celle du matin) ;
  - toujours la nuance attribuée par le ministère, avec son libellé officiel ;
  - jamais croisées dans « Lire le territoire » (ex-« Analyser ») ni utilisées pour comparer.
- Photos de personnes : les parlementaires seulement, si la licence le permet ; des initiales pour les élus locaux
  (15 nov).
- Couleurs : une palette par thème et une direction artistique sobre ; la provenance d'une donnée se lit d'un coup
  d'œil (16 nov).
- Échelle : une page montre les données et les personnes de son propre niveau ; les autres niveaux apparaissent
  par leurs liens avec lui, schématisés (17 nov).
- Pas de comparaison entre territoires peu comparables : chaque lieu a ses spécificités (17 nov).

## 4. Décisions qui attendent T

Ces décisions sont regroupées ici ; le détail est à l'endroit indiqué. Rien n'y est tranché par le prototype.

### Registres, seuils, règles

1. Questions de la première exécution : population et budget de FI1 à FI3, épargne négative, L02, Q01, S033,
   outre-mer, protocole de l'INP (bilan, « Questions ouvertes »).
2. Seuils provisoires :
   - détecteurs d'anomalies ;
   - seuils d'évolution de ±0,25 et ±1 % par an ;
   - D03N et D03M en divergent ;
   - classe « 0 » des couches où les zéros dominent (bilan, 7, 14 et 16 nov).
3. Champ « sens » au registre des indicateurs, vocabulaire « atouts et points de vigilance », affichage public des
   points signalés, seuils de « ce qui a changé » et de « ce qui distingue » (`propositions/atouts-tactiques.md`).
4. Vues détaillées et couche de densité, publiées hors du registre : faut-il les y inscrire (bilan, 6 nov) ?
5. Registre des obligations : neuf questions, dont l'ajout de la population totale
   (`propositions/obligations-a-valider.md`).
6. Kits : ordre des huit kits, relecture par les référents, double vérification des références
   (`propositions/kits-documents.md`).
7. Noms et ordre des familles de thèmes et des dimensions (`contenus/dimensions.yaml`).
8. F-CAR-02 révisée dans `registres/fonctions.yaml` (aplats partout, à ta demande) : à reporter dans le dossier de
   conception.
9. Autres questions de lot restées ouvertes, dans le bilan : ED2, NR2, lots 3, 5, 6, 9, 10, 13 et 14 ;
   `contenus/outils.yaml` (lot 15) et le glossaire, à relire.

### Politique et personnes

10. Familles de nuances et leurs couleurs, classements discutables, libellés UG, ENS et UXD (`contrats/nuances.yaml`).
11. Une couche « vote des électeurs » (législatives de 2024 par commune) pour les communes sans nuance. Elle dirait
    le vote des habitants, jamais la couleur du conseil.
12. Sénateurs : garder le répertoire national des élus (encore à 2020), ou prendre les résultats de 2026 ?
13. Photos des parlementaires : demander l'accord de l'Assemblée et du Sénat, ou rester aux initiales. Les comptes
    officiels de réseaux sociaux sont aussi à décider.
14. Conseillers départementaux : les résultats de 2021 n'ont pas de licence précisée.

### Carte et poids du site

15. Familles des catégories : sol dominant, orientation agricole, grands secteurs employeurs.
16. « Ce qui distingue » apparaît deux fois, sous la carte et dans le Profil.
17. 61 Mo de vignettes photo non recompressées.
18. L'explorateur de cartes à 3,3 s, le poids total du site, la licence ODbL des contours (bilan, 6 nov).

### Acteurs et politiques publiques

19. Fondements et ressources de `contenus/politiques.yaml`, règle de mots qui rattache un projet DETR ou DSIL à une
    politique, services de l'annuaire retenus, classement des sources en familles (`contenus/provenances.yaml`).
20. BANATIC coche le développement économique pour 1 intercommunalité sur 19. Faut-il vérifier la source, ou poser
    une règle de droit pour les compétences obligatoires ?

### Plan de charge

21. Presse locale : médias retenus, rubriques exclues, durée de conservation.
22. Marchés publics : nommer les entreprises titulaires, et à partir de quel montant. Appliqué à titre provisoire :
    une personne morale diffusible est nommée quel que soit le montant ; un entrepreneur individuel, une unité à
    diffusion restreinte ou un titulaire sans SIRET ne le sont jamais.
23. Vie des entreprises : procédures collectives en nombres seulement, ou nominatives.
24. Ordre de développement des atouts (`propositions/atouts-tactiques.md`, « Ordre proposé »).

### Validation extérieure

25. L'avis de l'expert de la Côte-d'Or sur 20 communes (H4). Le classeur `donnees/sorties/relecture-experte-H4.xlsx`
    est prêt.

### Navigation

26. La salle unique et ses sept questions : fusion des trois cartes et de « Comparer », portes d'entrée, missions,
    dossier, « À regarder », graphe d'acteurs, maquette avant construction (`propositions/navigation-salle.md`,
    section 18). En partie tranchée le 17 novembre : pas de salle unique, mais deux espaces aux rôles distincts,
    « Lire le territoire » et « Territoire » (décision 36). Les autres questions restent ouvertes.

### Situation, acteurs et calques (17 nov)

27. L'espace « Comparer » reste en place, à part du panneau de la carte : le garder, le réduire aux comparaisons
    choisies par l'agent, ou le retirer ?
28. mon-maire.fr interdit toute reproduction sans autorisation écrite : demander cet accord, ou s'en tenir aux sources
    ouvertes (choix du prototype) ?
29. Âge, sexe et profession des élus : le répertoire les publie, le prototype ne les charge pas (décision du 11 nov).
    La maintenir ?
30. Libellés des tranches d'effectif salarié repris de la nomenclature de l'INSEE ; listes d'activités et de
    catégories juridiques par politique, en brouillon (`contenus/politiques.yaml`).
31. Le répertoire national des élus ne nomme pas les conseillers communautaires de nombreuses communes (21 lignes
    pour la CC des Terres d'Auxois) : la fiche donne alors les sièges du registre des groupements et la règle de
    droit, sans nommer personne.
32. Seuils des habitants au carreau de 200 m (1, 10, 50, 150 et 400 habitants pour 4 ha) et regroupement de CORINE
    Land Cover en quatre familles : à valider.

### Marchés publics (17 nov)

33. Source des marchés : le prototype lit le fichier consolidé publié sur data.gouv.fr par un projet tiers (Colmo,
    decp.info, code ouvert, Licence Ouverte 2.0), parce que les jeux du ministère de l'Économie ne comptaient aucun
    marché de la commune de Dijon notifié depuis 2025, contre 126 dans le fichier consolidé. Garder cette source,
    revenir aux jeux du ministère, ou demander au ministère d'où vient l'écart ?
34. Acheteurs retenus : les personnes morales de droit public dont le siège est dans le département. Les organismes
    nationaux qui n'y ont qu'un établissement (ONF, CNRS…) sont écartés : leurs marchés faisaient les quatre
    cinquièmes du total. La couverture reste inégale selon les années et les plateformes de publication ; les montants
    sont ceux déclarés à la notification, jamais additionnés.
35. Lecture du fichier consolidé, appliquée à titre provisoire : un marché est identifié par son acheteur, son objet,
    sa date de notification et son montant. Le fichier publie en effet des marchés deux fois, par deux plateformes
    (1 256 cas dans le département, 277 lignes de Dijon pour 2024 ramenées à 157), et des accords-cadres à plusieurs
    attributaires en une ligne par titulaire. Une date de notification antérieure à 2016 (décret créant les données
    essentielles) est tenue pour une erreur de saisie et n'est pas montrée ; un montant nul n'est pas montré.

### Les deux cartes (17 nov)

36. L'onglet « Territoire » comme base cartographique tactique, au-delà des données : partage des rôles avec « Lire
    le territoire », premier usage à servir, mémoire de terrain partagée, « où agir » sans classer, sources à charger,
    entretiens avec des agents (`propositions/carte-tactique.md`, section 6).

### Balances comptables de la DGFiP (18 nov)

37. Lecture des balances, appliquée à titre provisoire : dépenses réelles du budget principal seul, sans les
    opérations d'ordre. Fonctionnement : charges (classe 6) moins les atténuations, sans les dotations aux provisions
    (compte 68), soit le périmètre des « dépenses de fonctionnement » de l'OFGL, retrouvé à l'euro près pour les
    17 communes présentes. Équipement : immobilisations, subventions d'équipement versées et travaux (comptes 20, 21
    et 23). Une collectivité qui vote par fonction (la région) : son chapitre 90x ou 93x est lu comme la fonction x,
    ce que l'acquisition contrôle chaque fois sur les libellés du plan de comptes. Les balances croisant nature et
    fonction ne couvrent que les budgets qui renseignent une fonction (74 budgets principaux pour la Côte-d'Or) ; une
    collectivité absente est nommée, rien n'est estimé. À valider ; faut-il aussi lire les budgets annexes (transports,
    eau, assainissement), où se trouve souvent l'essentiel de ces services ?
38. Fonctions M57 rattachées à chaque politique publique (`fonctions` dans `contenus/politiques.yaml`), brouillon du
    prototype : mobilité = fonction 8 entière, voirie comprise ; eau = 731 à 734 ; déchets = 72 ; rivières = 735 ;
    urbanisme = 510, 513, 515, 518 et 58 ; habitat = 55 ; économie = 6 ; social et santé = 4 ; énergie = 512, 514 et
    75 ; écoles, culture et sport = 2 et 3 ; numérique = 57. À valider, en particulier la voirie dans la mobilité.

### Versement mobilité (18 nov)

39. Taux lus dans la table de l'URSSAF (open.urssaf.fr), dits en vigueur à la date de sa mise à jour, jamais à la date
    du jour. La table ne nomme pas la collectivité qui a voté chaque taux : le versement local n'est rattaché à aucune
    collectivité ; le versement régional et rural l'est à la région, que la loi en charge (article L. 4332-8-1 du code
    général des collectivités territoriales, ajouté aux financements de la mobilité dans `contenus/politiques.yaml`, à
    relire). La table ne porte aucun versement local à Corcelles-les-Monts ni à Flavignerot, membres de Dijon
    Métropole, quand ses 21 autres communes sont à 2 % : le prototype le montre tel quel. Faut-il signaler l'écart à
    l'URSSAF ou à la métropole ?

### Transports publics (18 nov)

40. Réseaux, arrêts et lignes lus dans les horaires que les réseaux publient sur transport.data.gouv.fr. Quatre jeux
    desservent la Côte-d'Or : Divia (Dijon Métropole), Côte&Bus (agglomération de Beaune), Mobigo en Côte-d'Or (région)
    et les trains et cars de la SNCF. Les autocars à longue distance (FlixBus, BlaBlaCar Bus) ne sont pas chargés. Un
    arrêt est placé dans une commune d'après les contours simplifiés à 100 m : un arrêt à moins de 100 m d'une limite
    peut être compté chez la voisine (114 des 1 127 arrêts de Divia). Une commune sans arrêt le dit, avec le nombre
    d'arrêts proches de sa limite comptés chez une voisine (9 des 327 communes sans arrêt). Toutes les lignes publiées
    comptent, services scolaires et à la demande compris. Le transporteur est celui que nomme le fichier des horaires :
    « KEOLIS DIJON » pour Divia, « MOBIGO 21 » pour Mobigo, qui ne nomme pas les autocaristes ; aucun n'est montré pour
    les gares, le fichier de la SNCF nommant un transporteur par défaut. À trancher : charger les autocars à longue
    distance ; ne compter que les lignes ouvertes à tous (sans les services scolaires) ; faire des arrêts une couche
    de « Lire le territoire » (avec la décision 36).

### Répartitions en couches (18 nov)

41. « Les séries des vues détaillées en couches » (section 5, point 3) est lu comme les répartitions des vues
    détaillées : chaque ligne d'une vue en parts devient une couche de « Lire le territoire » (101 couches, déclarées
    dans `contenus/dimensions.yaml`, clé `repartitions`). Les séries dans le temps restent dans « Dans le temps ». La
    commune, l'intercommunalité et le département prennent chacun la valeur de leur propre fiche ; une fiche qui ne
    publie pas la vue garde son état (« Moins de 20 cas », secret, hors du fichier). Ces couches sont hors du registre
    des indicateurs : à valider. À trancher :
    - la lecture elle-même : est-ce bien ce que T attendait ?
    - les lignes écartées parce qu'un indicateur du registre les cartographie déjà : 75 ans ou plus (D04), voiture
      pour aller travailler (M01), ménages sans voiture (M02) ;
    - les vues aux lignes variables, laissées de côté parce qu'une ligne absente n'y vaut pas zéro : salariés par
      secteur, destinations des espaces consommés, filières d'électricité renouvelable, lieux de travail et origine
      des actifs (flux de mobilité professionnelle) ;
    - les parts des petites communes : montrées dès 20 cas, avec leur fiabilité au survol (« indicatif » sous 200) ;
      faut-il un seuil plus haut pour la carte ?

    À signaler : `site/src/routes/lire-le-territoire/+page.server.js` écarte de « Lire le territoire » toutes les
    couches de catégories (`!c.categories`) — occupation du sol dominante, orientation agricole, premier secteur
    employeur — et pas seulement la nuance du conseil municipal que le commentaire vise. Faut-il les y remettre ?

## 5. Ce qui reste à construire

Dans l'ordre proposé. Les numéros renvoient aux décisions de la section 4 dont chaque point dépend.

1. ~~**SIRENE et RNA**~~ : chargés le 17 novembre (établissements, employeurs, associations).
2. **Ce qui finance** :
   - ~~les marchés publics (DECP), avec leurs entreprises titulaires (22, 33 à 35)~~ : chargés le 17 novembre ;
   - ~~les balances comptables de la DGFiP (37, 38)~~ : chargées le 18 novembre (dépenses par fonction) ;
   - ~~les taux du versement mobilité (URSSAF, 39)~~ : chargés le 18 novembre ;
   - ~~les opérateurs de transport (transport.data.gouv.fr, 40)~~ : réseaux, arrêts et lignes chargés le 18
     novembre.
3. **« Lire le territoire » plus fourni** (demande de T du 17 novembre) :
   - ~~les répartitions des vues détaillées en couches (41)~~ : 101 couches le 18 novembre ;
   - les finances des intercommunalités (agrégats de l'OFGL pour les groupements à fiscalité propre) ;
   - les données des quartiers (IRIS) pour les villes découpées ;
   - une couche par source chargée chaque fois qu'elle se rapporte à une commune.
4. **Carte tactique de l'onglet « Territoire »**, après la discussion avec T (décision 36,
   `propositions/carte-tactique.md`).
5. **Tableau de bord complet** : cadrans par famille, « ce qui a changé », « mon suivi ». Sa coloration dépend de la
   décision 3.
6. **« Quoi de neuf depuis une date »** et dossier partagé.
7. **Presse locale**, « ce qui se dit » (lot 10 ; décision 21).
8. **Vie économique des entreprises** (lot 12 ; décision 23).
9. **Kits** 3 à 8 : PLU, artificialisation, PLH, PCAET, convention territoriale globale, risques (décision 6).
10. **Obligations et seuils publiés**, après validation du registre (décision 5).
11. **Visages et comptes officiels** des parlementaires (décision 13).
12. **Bâtiments de l'IGN en volume** sur la carte.
13. **Pièces locales** versées pour un premier territoire : arrêtés de délégation, organigramme, budget.
14. **La salle unique**, en neuf étapes utilisables une à une (`propositions/navigation-salle.md`, section 17 ;
    décision 26). Plusieurs points ci-dessus y trouvent leur place : tableau de bord (5), « depuis le… » (6),
    missions et kits (9).

Hors périmètre pour l'instant, par décision de T : la prédiction du climat (projections DRIAS).
