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
- **Une plateforme d'intelligence territoriale nativement géographique** : la carte comme socle de la navigation,
  de l'analyse et de la préparation des décisions, et non un observatoire auquel on ajoute une carte ; comprendre,
  anticiper, agir ; un contexte de travail qui ne se perd jamais ; des vues synchronisées dans les deux sens ; trois
  niveaux de lecture (synthèse, explication, exploration experte) et trois questions (où est l'enjeu, pourquoi il
  compte, quelles décisions il éclaire) ; des connaissances reliées par des chaînes vérifiables ; aucune
  intelligence artificielle à ce stade ; le système de design Atlas inchangé (26 nov).
- **Une application pensée comme un tout**, sur le fond et sur la forme, dans l'imbrication de ses éléments et de
  ses fonctions, avec une stratégie de développement **optimisée pour un travail mené avec Claude** (26 nov).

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
| 17 nov | L'onglet principal (Territoire) : une base cartographique tactique, orientée vers un avantage décisif dans l'appréhension du territoire au-delà des données, au croisement des besoins des acteurs de terrain des collectivités | fait en partie le 18 novembre, après les réponses de T (décision 42) : la carte tactique est l'onglet « Carte » de chaque territoire ; voir la ligne suivante | `propositions/carte-tactique.md`, section 14 |
| 18 nov | « Centre de commandement territorial » et « atlas stratégique et opérationnel » : depuis une carte multi-échelle, repérer vite tout ce qui touche une problématique (acteurs, données, règles), tout approfondir, sans dire à l'agent quoi faire ; une lecture par échelle ; la dimension politique jusqu'aux échelles fines ; des institutions identifiables, avec des fenêtres (prérogatives, décisionnaires, échéances, services, situation), des liens vers les sources et des photos ; un moteur d'intrication (croisements spatial, fonctionnel, stratégique) ; la carte comme un jeu | fait en partie (pas encore committé) : la carte tactique remplace l'onglet « Carte » des 718 territoires de la Côte-d'Or, thème Atlas clair. Deux planches (« Accueillir une activité économique », « Mobilité et desserte »), une question par échelle ; six registres choisis d'après les besoins des agents (le territoire, les acteurs, les règles, les moyens, les projets, le calendrier), tous reliés : désigner une pièce, un lieu, une ligne ou une date allume ce qui y est relié, sur la carte, dans le panneau et sur la frise. Pièces à leur siège (annuaire, SIRENE géocodé pour les personnes morales, mairie du siège des groupements), rangées au bord avec la ville et la distance hors du cadre ; lieux (établissements employeurs, gares, arrêts, friches et risques approchés) ; fiche de chaque pièce (rôles, décisionnaires par initiales, contacts, relations, dates, position, sources) ; réseau ; calendrier ; fil d'enquête ; rapprochements « se rencontrent ici ». Correction BANATIC faite. Photos de sièges : 2 trouvées à l'adresse même (bâtiment protégé à moins de 60 m) ; parlementaires toujours en attente (décision 13). Reste : règles cartographiées (Géoportail de l'urbanisme, Géorisques, ANCT), registre des échéances légales, secteur et parcelle, séances avec des agents, mesure de l'INP sur le site construit | `proto/tactique.py`, `contenus/planches.yaml`, `site/src/lib/composants/CarteTactique.svelte`, `tests/test_tactique.py` |
| 18 nov (soir) | Retour sur la carte tactique construite : l'interface n'est ni agréable ni claire à utiliser ; les liens hiérarchiques (la ville dans la métropole) ne se lisent pas ; la segmentation en registres n'est pas lisible du tout. La carte doit servir de base ; le reste est agencé dans des fenêtres qui font comprendre les agencements entre acteurs. Se mettre d'accord, avant de reconstruire, sur ce qui est montré, les affichages et les onglets, et la façon d'interfacer les moyens et les modalités d'action : l'utilisateur ne doit jamais arriver sur une interface incompréhensible, pleine d'éléments dont on ne comprend pas l'organisation. Rassembler beaucoup d'idées, puis en discuter | décidé le soir même, point par point (décision 43) ; maquette cliquable faite le soir même, sur données réelles, pour la Côte-d'Or, Dijon Métropole, Dijon, la CC du Montbardois et Montbard : à valider par T avant de reconstruire le composant du site, avec le brouillon du registre des leviers | `propositions/carte-tactique-pistes.md` (sections 13 et 14), `propositions/croquis-carte-tactique.html` (produit par `propositions/croquis_carte_tactique.py`), `propositions/maquette-carte-tactique-v2.html` (produite par `propositions/maquette_carte_tactique_v2.py`), `propositions/leviers-brouillon.yaml` |
| 18 nov (nuit) | Retour sur la maquette v2 : « très mal interfacé » ; l'onglet « qui fait quoi » est nul (pas clair, mal organisé, mélange d'infos, appliqué à rien). Revenir complètement à la carte multicouche et multi-échelle de la veille : partir des grands thèmes et approfondir largement depuis l'interface ; des points d'intérêt liés au thème, avec des fenêtres dédiées, mûrement réfléchies, qui accueillent toutes les données aux différentes échelles ; rien proposé au hasard, tout justifié et approfondi ; ergonomie et esthétique très soignées ; comme les monuments, les acteurs affichés sur la carte, avec des codes visuels très réfléchis | fait en partie (pas encore committé) : la carte d'accueil (« Lire la carte ») pose, pour chacun des sept grands thèmes, ses propres lieux, en maquettes isométriques comme les monuments : 1 033 organismes de l'annuaire de l'administration, 36 gares, 14 602 établissements employeurs des personnes morales (SIRENE), et les monuments sous « Environnement ». Trois codes visuels, une question chacun : la forme dit ce qu'est le lieu (17 formes), la couleur du toit qui est derrière (11 familles), le socle jusqu'où il agit (0 à 3 marches). Trois paliers d'affichage, comme les niveaux de la carte ; un édifice par case d'écran et un compteur « +12 » pour le reste, détaillé par famille au survol, qui rapproche la carte au clic. Familles à montrer ou cacher dans la colonne de gauche. Onglet « Lieux du thème » : liste par famille, « compétents ici, installés ailleurs », « pourquoi ces lieux, et pas d'autres » ; fenêtre de chaque lieu : pourquoi il est dans le thème (mission et source), les autres thèmes où il se lit, jusqu'où il agit (périmètre montré sur la carte), accueil du public, rattachement, établissement et entreprise, marchés publics remportés, desserte d'une gare, le thème autour du lieu à trois échelles (commune, intercommunalité, département), les lieux du même type au plus près. Registre à valider (décision 44). La maquette v2 n'est pas reprise | `contenus/acteurs-carte.yaml`, `proto/carte_acteurs.py`, `site/src/lib/composants/SalleDesCartes.svelte`, `site/src/lib/iso.js`, `tests/test_carte_acteurs.py` |
| 19 nov | Retour sur la carte d'accueil : creuser les thèmes et leurs sous-thèmes avec de vraies lectures ; chaque thème pose trop d'éléments sur la carte ; en s'approchant d'une ville, il n'y a pas de niveau inférieur, on ne distingue ni les axes ni les points importants, seulement un aplat de couleur inesthétique et chargé ; l'onglet « Situation » est trop général et l'on ne comprend pas à quoi il sert ; l'onglet « Couches » n'est qu'un étalage de chiffres descriptifs ; l'onglet « Acteurs » doit permettre de comprendre en profondeur ceux qui pèsent dans le domaine, de même que « Lieux du thème » ; la multiplication des points d'intérêt rend la carte illisible. Une réflexion d'interface et d'analyse, pas un correctif | fait (pas encore committé), à valider par T (décision 45) : chaque grand thème est découpé en trois à cinq questions (25 en tout, « Qui fait l'emploi ? », « La population évolue-t-elle ? »…) ; une question choisit la couche de la carte, les lieux posés (rangés par rôle), les zones du plan, les constats du panneau et la politique publique lue. Carte : plus de compteurs « +12 » ; trois paliers plus stricts (250, 50 puis 10 salariés) ; sous la commune, un plan tiré de la BD TOPO de l'IGN (autoroutes et routes numérotées, rues nommées, voies ferrées, tramway, rivières et plans d'eau, zones d'activité ou d'intérêt), l'aplat s'efface en s'approchant ; numéros de route espacés à l'écran. Panneau en trois onglets : « L'essentiel » (constats de la question en phrases : valeur, lecture, repères de l'intercommunalité et du département, position parmi les communes semblables, évolution depuis la première année connue), « Acteurs » (la chaîne de la politique de la question résumée : compétence, décision, dépenses, terrain), « Lieux » (rangés par rôle et par tranche d'effectif, zones comprises, et pourquoi chaque lieu est là) | `propositions/salle-des-cartes-v3.md`, `contenus/sous-themes.yaml`, `proto/sous_themes.py`, `proto/plan.py`, `site/src/lib/composants/SalleDesCartes.svelte`, `site/src/lib/composants/ChaineActeurs.svelte`, `site/src/lib/server/territoire.js`, `tests/test_sous_themes.py`, `tests/test_plan.py` |
| 19 nov (soir) | La page d'un territoire ne doit avoir que la carte et ses boutons, sans défilement vers autre chose en dessous ; à l'échelle des rues, les noms font de grosses étiquettes laides qui inondent la carte ; compléter encore la carte, de façon réfléchie ; organiser un avantage tactique et une lecture approfondie depuis l'interface, en dépassant le simple panneau latéral, presque comme un jeu de gestion historique : voir vite la situation, les prérogatives et marges de manœuvre de chacun, les acteurs, les autres données des thèmes ; depuis toutes les données extérieures repérées, une liste exhaustive et étendue des données à intégrer à la lecture de chaque thème ; retirer la légende du socle, incompréhensible | fait en partie (pas encore committé), à valider par T (décision 46) : l'onglet « Carte » n'a plus que la carte, sur toute la hauteur de l'écran, sans défilement ni pied de page (en-tête compact, fil d'Ariane et codes masqués sur cette page, calques dans un menu sous 1 100 pixels) ; ce qui était dessous (portrait, thèmes à approfondir, communes voisines) passe dans l'onglet « Thèmes », sur une page de vue d'ensemble. Noms de rues seulement à l'échelle des rues, petits, sans pastille, en nombre limité ; noms des quartiers et lieux-dits (BD TOPO), en petites capitales ; zones du plan hors question en teintes pâles, par catégorie, au niveau détaillé ; légende du socle retirée. Inventaire des données par question (chargées, repérées, à ajouter, avec priorité). Douze pistes de lecture tactique, avec un croquis sur données réelles de Dijon : bandeau de situation, modes de carte, fiche d'acteur ancrée, infobulles imbriquées, suivis, journal, qui tient la compétence, chaîne d'acteurs selon le mode, liens, leviers, temps, ce qu'on ne sait pas ; seuls le bandeau et les infobulles sont construits depuis (ligne suivante) | `propositions/salle-des-cartes-lecture-tactique.md`, `propositions/croquis-salle-jeu.html` (produit par `propositions/croquis_salle_jeu.py`), `propositions/donnees-par-theme.md`, `site/src/lib/composants/SalleDesCartes.svelte`, `site/src/lib/site.css`, `site/src/routes/*/[slug]/themes/`, `proto/plan.py`, `contrats/sources.yaml` (S356, couche « habitat »), `tests/test_plan.py` |
| 19 nov (soir, suite) | Construire d'abord, parmi les douze pistes, le bandeau de situation et les infobulles imbriquées | fait (pas encore committé), à valider par T (décision 46) : au-dessus de la carte, un bandeau de sept jauges, une par grand thème, avec la mesure clé, sa valeur et la bande des communes semblables (moitié centrale, médiane, position du territoire), ou le premier repère (département, France) pour une intercommunalité ou un département, qui n'ont pas de comparaison ; « Pas de valeur publiée ici » et la raison en clair quand la mesure n'est pas diffusée. Cliquer une jauge ouvre son thème ; la survoler ouvre une infobulle (phrase publiée, ce que c'est, comment c'est calculé, où se situe le territoire, repères, source et fiabilité, lien vers la fiche de la mesure) ; recliquer la jauge du thème ouvert l'épingle, Échap la ferme ; « communes semblables » et la source ouvrent une seconde infobulle (groupe, effectif, chiffres, lien de comparaison ; producteur, licence, lien vers la source). Le thème ouvert remplace la liste des thèmes à gauche ; sous 1 100 pixels, la liste des questions passe dans le menu ; au doigt, le bandeau défile et un toucher épingle l'infobulle. Vérifié à 1 440, 1 000 et 375 pixels de large, sans défilement de la page, sur Dijon, Montbard, Dijon Métropole et la Côte-d'Or | `contenus/sous-themes.yaml` (bloc `jauges`, proposition), `proto/sous_themes.py`, `tests/test_sous_themes.py`, `site/src/lib/server/territoire.js`, `site/src/lib/composants/SalleDesCartes.svelte`, `site/src/lib/composants/CoquilleTerritoire.svelte` |
| 20 nov | Construire « Qui tient la compétence » (piste 7), puis continuer le développement en arbitrant soi-même les choix, dans la limite de cinq heures | fait (pas encore committé), à valider par T (décision 47) : un second mode de lecture de la carte colore chaque commune par la structure qui exerce la compétence pivot de la politique choisie (registre des groupements de la DGCL, ou la loi à défaut), avec la légende, l'infobulle et le panneau « L'essentiel » qui disent qui l'exerce, les compétences confiées et les structures emboîtées ; « Acteurs » montre la chaîne de la politique (piste 8) ; puis la fiche ancrée (piste 3) : ouverte depuis le fil d'Ariane ou d'un clic sur le territoire de la page, posée sur la carte et reliée à lui par un trait, en cinq rubriques (qui exerce quoi, ses moyens, qui décide, ses groupements, qui contrôle). Vérifié à 1 440, 1 000 et 375 pixels de large, sans défilement de la page, sur Montbard, Dijon Métropole et la Côte-d'Or | `proto/politiques.py`, `proto/competences.py` (nouveau), `proto/publication.py`, `tests/test_competences.py` (nouveau), `site/src/lib/server/donnees.js`, `site/src/lib/server/territoire.js`, `site/src/routes/cartes/competences.json/+server.js` (nouveau), `site/src/lib/composants/SalleDesCartes.svelte` |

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
| 20 nov (suite) | Approfondir une fonction « Acteurs » : une grande fenêtre ouverte depuis la thématique sur la carte, dont l'onglet « Acteurs » n'est que la porte d'entrée. Cinq questions d'agent : qui intervient ; qui peut décider de quoi (compétences légales, délégations, pouvoirs effectifs) ; comment les acteurs sont liés (relations hiérarchiques, fonctionnelles, contractuelles, financières, de gouvernance) ; comment se prend une décision (circuit, validations, consultations, blocages) ; sur quelles informations s'appuyer (sources officielles, actualité, degré de certitude). Des organigrammes et schémas d'organisation, une typologie de relations explicite et sourcée, trois profondeurs (liens directs, acteurs clés, chemin institutionnel) ; tableau des sources proposées (RNE, BANATIC, annuaire de l'administration, SIRENE, Légifrance, sites des collectivités ; commande publique, budgets et subventions, recueils d'actes ; HATVP) | fait (pas encore committé), à valider par T (décision 49) : l'onglet « Acteurs » devient une porte (les cinq questions, chacune avec sa réponse en une ligne, et qui exerce la compétence pivot ici) ; la fenêtre s'ouvre sur la politique de la question lue. « Qui intervient » : acteurs par groupe, avec leur rôle vu de chez eux et le degré de certitude ; élus du territoire. « Qui décide » : organigramme (assemblée, exécutif, adjoints ou vice-présidents ; délégations et organisation des services dites manquantes), tableau qui exerce et qui délibère, politique par politique, puis la chaîne de la politique. « Liens » : schéma centré sur le territoire, sept familles de relations, chacune avec son trait, un signe de certitude au milieu de chaque trait, vue en liste ; acteurs clés d'une politique ; chemin maillon par maillon jusqu'à un acteur choisi, chaque maillon avec sa source. « Circuits » : six circuits tirés des articles de loi (délibération, budget, transfert de compétence, PLU, délégation de service public, DETR), qui agit à chaque étape ici, les seuils de population, ce qui peut bloquer. « Sources » : certitude des relations, sources avec producteur, date d'acquisition et licence, articles cités, ce qui manque et où le trouver. Vérifié à 1 440, 1 000 et 375 pixels de large, sans défilement de la page, sur Montbard, Dijon Métropole et la Côte-d'Or | `contenus/reseau.yaml` (nouveau, proposition), `proto/reseau.py` (nouveau), `proto/politiques.py`, `proto/publication.py`, `tests/test_reseau.py` (nouveau), `site/src/lib/reseau.js` (nouveau), `site/src/lib/composants/FenetreActeurs.svelte` (nouveau), `site/src/lib/composants/SalleDesCartes.svelte` |
| 20 nov (suite, 2) | L'espace « Acteurs » doit être lié à la thématique étudiée ; son ergonomie est à approfondir : les liens et schémas entre acteurs ne sont pas clairs du tout. Il faut identifier clairement les institutions, leur rôle dans la thématique et les acteurs clés. Enrichir la page de toutes les autres sources (médias ou autres). Favoriser de petites images ou vignettes pour mieux identifier les acteurs | fait (pas encore committé), à valider par T (décision 50) : la fenêtre lit le thème de la carte (et, au choix, une de ses questions), avec un sélecteur de thème ; « Qui intervient » commence par les acteurs clés (règles écrites, dites à côté de chacun), puis six rangées (décident, État, services, professions et représentants, société, terrain), chaque acteur avec sa vignette (la maquette de son lieu sur la carte, les initiales des élus), son rôle dans le thème et son degré de certitude ; « Liens » devient un organigramme par échelon (État, région, département, intercommunalités, communes, services, terrain), traits étiquetés en mots simples, vue en liste ; ajoutés : établissements employeurs du thème, médias (presse, radio, télévision), représentants d'intérêts déclarés à la HATVP, tissu associatif. Blasons et logos des institutions : pas encore (question de droits, à décider). Vérifié à 1 440, 1 000 et 375 pixels sur Montbard, Dijon Métropole et la Côte-d'Or | `site/src/lib/acteurs-theme.js` (nouveau), `site/src/lib/composants/FenetreActeurs.svelte`, `site/src/lib/composants/SalleDesCartes.svelte`, `contenus/sous-themes.yaml` (bloc `acteurs`), `tests/test_acteurs_theme.py` et `tests/js/acteurs_theme.mjs` (nouveaux) |
| 20 nov (suite, 3) | Ajouter blasons et logos des institutions, en vérifiant d'abord les droits | fait (pas encore committé), à valider par T (décision 51) : droits vérifiés (armoiries communales sans réglementation particulière, dessin protégé par le droit d'auteur, bloc-marque de l'État réservé, logos déposés comme marques) ; blasons des communes repris de Wikimedia Commons quand le fichier est libre et son auteur nommé, crédités au survol et dans la fiche, servis par le site ; ni blason ni logo pour le département, la région, l'État, les organismes et les entreprises. 446 blasons retenus sur 462 fichiers inventoriés, 440 publiés (communes de la géographie en vigueur). Vérifié à 1 440 et 375 pixels sur Montbard et Dijon : vignette chargée, crédit au survol, dans la fiche et sous la règle des acteurs clés, aucune erreur dans la console ; sur une intercommunalité, les communes membres forment une seule carte regroupée, donc sans blason | `propositions/blasons-et-logos.md` (nouveau), `contrats/sources.yaml` (S357), `contenus/provenances.yaml`, `proto/blasons.py` (nouveau), `proto/acquisition.py`, `proto/publication.py`, `site/src/routes/blasons/[code].png/+server.js` (nouveau), `site/src/lib/server/donnees.js`, `site/src/lib/acteurs-theme.js`, `site/src/lib/composants/FenetreActeurs.svelte`, `site/src/lib/composants/SalleDesCartes.svelte`, `tests/test_blasons.py` (nouveau), `tests/test_politiques.py`, `tests/test_acquisition.py`, `tests/synthetique.py`, `tests/js/acteurs_theme.mjs` |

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
| 15 nov | La vie économique des entreprises : créations, pertes, types de marché | fait pour l'essentiel (pas encore committé), à valider par T : salariés et établissements employeurs par secteur (Urssaf, décision 50), établissements ouverts et fermés par an et par grand secteur (décision 60), salariés selon la sphère de l'économie et procédures collectives (décision 61). La part des micro-entreprises n'est pas disponible à la commune | idem, décisions 50, 60 et 61 |
| 16 nov | Ne pas oublier les acteurs, les politiques, les médias et les enjeux économiques | acteurs et politiques faits ; les médias du territoire sont parmi les acteurs (décision 50), mais ce qu'ils disent (lot 10) n'est pas fait ; enjeux économiques en partie (lots 11 et 12) | section 5 |
| 17 nov | Les petites communes souffrent d'indicateurs maigres et de comparaisons sans objet : étayer largement les situations municipales, les articuler avec les autres niveaux | fait : employeurs nommés, associations, mairie et horaires, équipements présents et absents, comptes et projets aidés, rattachements ; liens aux autres niveaux dans le schéma | `200d18b` |
| 20 nov (suite) | Proposer des sources de données et des pistes d'analyse qui aident réellement les agents des collectivités dans leurs besoins et leurs pratiques, pour chaque thématique et sous-thématique | fait, à valider par T : pour chacune des 25 questions, qui s'en sert et pour quel acte (ABS, ROB, PLU, PLH, PCAET, dossier DETR…), les sources chargées et à ajouter (avec priorité), des pistes d'analyse qui croisent les sources sans conseiller ni classer, et les acteurs et circuits de la fenêtre « Acteurs » à relier ; état des sources proposées par T pour les acteurs ; ordre proposé, en commençant par six pistes qui n'exigent aucune source nouvelle (ou seulement des colonnes de plus dans un fichier déjà chargé). Aucune pratique n'a encore été confrontée à des agents | `propositions/sources-et-analyses-par-sous-theme.md` |
| 20 nov (suite, 2) | Intégrer largement de nouvelles données (l'économie ne peut pas se résumer à la Caf) et penser leur place dans les différents panneaux d'analyse, avec des visuels clairs, pertinents, à fort potentiel de compréhension et d'action | fait (pas encore committé), à valider par T (décision 50) : nouvelle source S358 (Urssaf, salariés et établissements employeurs du secteur privé par commune et activité, chaque année depuis 2006) ; deux courbes et un graphique d'écarts par secteur (barres divergentes, année de repère au choix, secteurs dans l'ordre de la nomenclature) sur la page du thème ; dans « L'essentiel » de la carte, une petite courbe à côté de chaque évolution et le graphique des écarts pour « Qui fait l'emploi ? » ; série « salariés du secteur privé » en aplat d'évolution dans l'espace d'analyse ; tableau « où vont les nouvelles données » dans la note des sources. Vérifié à 1 440, 1 000 et 375 pixels sur Montbard, Dijon Métropole et la Côte-d'Or. Restent les autres sources de priorité 1 de la note | `contrats/sources.yaml` (S358), `contenus/provenances.yaml`, `proto/vues/economie.py`, `proto/vues/methodes.py`, `proto/approfondissement.py`, `contenus/dimensions.yaml`, `contenus/sous-themes.yaml`, `site/src/lib/composants/graphiques/Ecarts.svelte` (nouveau), `site/src/lib/composants/Vue.svelte`, `site/src/lib/server/territoire.js`, `tests/test_urssaf.py` (nouveau), `tests/synthetique.py`, `propositions/sources-et-analyses-par-sous-theme.md` |
| 21 nov | « Poursuis » (suite de la demande du 20 novembre d'intégrer largement de nouvelles données) | fait (pas encore committé), à valider par T (décision 52) : nouvelle source S359 (Dares et France Travail, inscrits en catégories A, B, C par commune, sexe et tranche d'âge, moyenne du 4e trimestre, de 2016 à la dernière année publiée ; la première année du fichier, incohérente avec la série de la Dares par zone d'emploi, est écartée) ; courbe et écarts par tranche d'âge sur la page du thème « Emploi et économie » ; dans « L'essentiel », petite courbe pour « Qui fait l'emploi ? » et « Où sont les revenus modestes ? », et graphique des écarts par âge pour la seconde ; série « demandeurs-emploi » dans l'espace d'analyse, sans aplat ni pourcentage (nombres arrondis à 5) ; le graphique des écarts dit le moment de la mesure (« au 4e trimestre », « fin ») ; les fiches des sources publient « Limites et ruptures ». Vérifié à 1 440, 1 000 et 375 pixels sur Montbard, Dijon, Dijon Métropole et la Côte-d'Or, sans défilement de la page ni erreur. Restent RPLS, demande de logement social, carte des loyers, REI, dotations, MaPrimeRénov', professionnels de santé, décès, migrations | `contrats/sources.yaml` (S359), `contenus/provenances.yaml`, `proto/vues/economie.py`, `proto/vues/methodes.py`, `proto/approfondissement.py`, `proto/publication.py`, `contenus/dimensions.yaml`, `contenus/sous-themes.yaml`, `site/src/lib/composants/graphiques/Ecarts.svelte`, `site/src/lib/server/territoire.js`, `site/src/routes/sources-et-methode/sources/[id]/+page.svelte`, `tests/test_france_travail.py` (nouveau), `tests/synthetique.py`, `propositions/sources-et-analyses-par-sous-theme.md` |
| 21 nov (suite) | « Poursuis le développement », puis « prépare en parallèle d'autres données prévues » (25 novembre : « reprends ») | fait pour la source suivante de la note (pas encore committé), à valider par T (décision 53) : nouvelle source S360 (répertoire RPLS du SDES, parc des bailleurs sociaux logement par logement, sans adresse) ; sur la page du thème « Logement », le parc, trois répartitions comparées à la Côte-d'Or (pièces, financement initial, étiquette énergie) et les entrées dans le parc sur dix ans selon leur origine ; dans « L'essentiel », la répartition par pièces pour « Se loger selon ses moyens ? » et par étiquette énergie pour « Les logements sont-ils économes ? » ; un zéro n'a plus de barre dans les répartitions. Vérifié à 1 440, 1 000 et 375 pixels sur Montbard, Dijon, Dijon Métropole et la Côte-d'Or, sans défilement de la page ni erreur. Préparation en parallèle de huit autres sources (S361 à S368) : fiches de préparation, terminées le 25 novembre (S367 intégrée ensuite, ligne suivante) | `contrats/sources.yaml` (S360), `contenus/provenances.yaml`, `proto/vues/habitat.py`, `proto/vues/base.py`, `proto/vues/methodes.py`, `proto/approfondissement.py`, `contenus/sous-themes.yaml`, `site/src/lib/composants/SalleDesCartes.svelte`, `site/src/lib/composants/graphiques/Repartition.svelte`, `site/src/lib/site.css`, `tests/test_rpls.py` (nouveau), `tests/synthetique.py`, `propositions/sources-et-analyses-par-sous-theme.md`, `propositions/preparation-sources/` |
| 25 nov | « Reprends » (suite de « poursuis le développement » et de « prépare en parallèle d'autres données prévues ») | fait (pas encore committé), à valider par T (décisions 54 et 55) : nouvelle source S367 (décès domiciliés de l'INSEE, chaque année depuis 2008), première des huit sources préparées. Sur la page du thème « Démographie », naissances et décès sur une seule courbe à deux séries, et le solde naturel de chaque année en barres au-dessus ou au-dessous de zéro ; dans « L'essentiel », le solde naturel pour « La population évolue-t-elle ? » ; deux séries de plus sur l'axe du temps de « Lire le territoire ». Les huit fiches S361 à S368 sont rédigées, avec l'état de chaque source, l'ordre proposé et les décisions qui l'attendent | `contrats/sources.yaml` (S367), `contenus/provenances.yaml`, `contenus/dimensions.yaml`, `contenus/sous-themes.yaml`, `proto/vues/societe.py`, `proto/vues/base.py`, `proto/vues/methodes.py`, `proto/approfondissement.py`, `proto/publication.py`, `site/src/lib/composants/graphiques/BarresAnnuelles.svelte` (nouveau), `Vue.svelte`, `SalleDesCartes.svelte`, `site/src/lib/server/territoire.js`, `site/src/lib/texte.js`, `EspaceAnalyse.svelte`, `site/src/lib/styles/analyser.css`, `tests/test_etat_civil.py` (nouveau), `tests/js/texte.mjs`, `propositions/preparation-sources/` |
| 25 nov (suite) | « Oui, S368 » (intégrer les migrations résidentielles) | fait (pas encore committé), à valider par T (décision 56) : nouvelle source S368, partie A (recensement, lieu de résidence un an avant). Sur la page du thème « Démographie », la part des habitants qui vivaient dans un autre logement un an plus tôt, selon l'endroit, comparée à la Côte-d'Or et à la France, et l'âge de ceux qui vivaient dans une autre commune ; dans « L'essentiel », une quatrième question du thème, « Qui arrive, et d'où ? » | `contrats/sources.yaml` (S368), `contenus/provenances.yaml`, `contenus/sous-themes.yaml`, `proto/vues/societe.py`, `proto/vues/base.py`, `proto/vues/methodes.py`, `proto/approfondissement.py`, `SalleDesCartes.svelte`, `site/src/lib/site.css`, `tests/test_migrations.py` (nouveau), `tests/synthetique.py`, `propositions/` |
| 25 et 26 nov | « Oui, S363 » (intégrer les taux votés de la fiscalité locale), puis « Oui, reprends S363 » | fait (pas encore committé), à valider par T (décision 57) : nouvelle source S363, forme A (taux votés publiés par la DGFiP). Sur la page du thème « Finances locales », la courbe des taux de taxe foncière sur le bâti votés par la commune et par l'intercommunalité, le tableau « Qui vote quel taux » (trois taxes, taxes annexes, taux global, ordures ménagères), et pour l'intercommunalité et le département le nombre de communes qui ont relevé, abaissé ou gardé leur taux ; sur la carte, trois couches ; dans « L'essentiel », une quatrième question des institutions, « Quels impôts locaux ? », avec un graphique compact ; deux séries sur l'axe du temps ; une partie « Rétrospective : taux votés » dans le rapport d'orientation budgétaire | `contrats/sources.yaml` (S363), `contenus/provenances.yaml`, `contenus/sous-themes.yaml`, `contenus/dimensions.yaml`, `contenus/cartes.yaml`, `proto/vues/institutions.py`, `proto/vues/base.py`, `proto/vues/methodes.py`, `proto/approfondissement.py`, `proto/publication.py`, `Courbe.svelte`, `Empilees.svelte`, `SalleDesCartes.svelte`, `site/src/lib/server/territoire.js`, `tests/test_taux_votes.py` (nouveau), `tests/synthetique.py`, `propositions/` |
| 26 nov (suite) | « Quelles sont les prochaines étapes ? Vérifie que les éléments prioritaires à intégrer sont bien les prochaines » | vérifié, à décider par T (décision 58) : non. Les cinq fiches encore à intégrer (`propositions/preparation-sources/`) et les bases d'imposition attendent toutes une décision de T ou la réponse d'un producteur ; elles ne sont que six des 41 sources de priorité 1 qui restent dans la note des sources ; l'ordre de cette note place d'abord la fenêtre « Acteurs » et les pistes sans source nouvelle, qui ne sont pas construites ; 21 sources de priorité 1 ne sont dans aucun palier de cet ordre. La note disait le fichier SIRENE chargé sans dates de création ni de fermeture : il les a (326 116 établissements, dont 196 332 fermés). État de chaque source de priorité 1 ajouté à la note, section 5 corrigée ; aucune source chargée, aucun organisme contacté | `ATTENTES.md`, `propositions/sources-et-analyses-par-sous-theme.md`, `propositions/preparation-sources/LISEZ-MOI.md` |
| 26 nov (suite 2) | « Comptes OFGL d'abord » (première étape proposée par la décision 58) | fait (pas encore committé), à valider par T (décision 59) : nouvelles sources S369 et S370 (comptes des groupements à fiscalité propre et des départements, OFGL, Licence Ouverte 2.0). Sur la page du thème « Finances locales » d'une intercommunalité et du département, dépenses, recettes, épargne et dette de leur propre budget, la somme de leurs communes à part, et pour chaque territoire le tableau « Les moyens de chaque structure » ; dans la fiche ancrée, « Ses moyens » donne le budget de la structure avant les mesures de ses communes ; rapport d'orientation budgétaire complété. Les indicateurs du registre (taux d'épargne brute, capacité de désendettement, dépenses par habitant) restent calculés sur la somme des communes : décision de T | `contrats/sources.yaml` (S369, S370), `contenus/provenances.yaml`, `proto/acquisition.py`, `proto/chargement.py`, `proto/vues/institutions.py`, `proto/vues/methodes.py`, `site/src/lib/server/territoire.js`, `SalleDesCartes.svelte`, `Vue.svelte`, `tests/test_comptes_propres.py` et `tests/js/budget_propre.mjs` (nouveaux), `tests/synthetique.py`, `propositions/` |
| 26 nov (suite 3) | « Palier 2 : créations » (piste « Créations et cessations » de la note des sources) | fait (pas encore committé), à valider par T (décision 60) : aucune source nouvelle, le répertoire SIRENE déjà chargé (S347). Sur la page du thème « Emploi et économie » de chaque territoire, « Établissements ouverts et fermés » (une courbe par an depuis l'entrée en vigueur de la nomenclature d'activités actuelle, jusqu'à la dernière année complète) et « Ouvertures et fermetures par grand secteur » (cinq dernières années, solde par secteur) ; la courbe est le graphique compact de « Les entreprises se renouvellent-elles ? » dans « L'essentiel » ; deux séries de plus sur l'axe du temps | `proto/vues/economie.py`, `proto/approfondissement.py`, `proto/vues/methodes.py`, `contenus/dimensions.yaml`, `contenus/sous-themes.yaml`, `tests/test_ouvertures.py` (nouveau), `propositions/` |
| 26 nov (suite 4) | « Il y avait des éléments prioritaires que j'avais évoqués ? Au regard de l'économie par exemple, ou d'autres dimensions sociétales plus proches des intérêts des collectivités » | répondu, à décider par T (décision 58, complétée) : oui, trois demandes du 15 novembre que la vérification de la décision 58 n'avait pas reprises, parce qu'elle ne portait que sur la note des sources : la presse locale (lot 10, rien de construit, décision 21), les projets et investissements publics (lot 11, en partie : marchés notifiés et aides DETR et DSIL ; restent les travaux à venir et les autres aides) et la vie économique des entreprises (lot 12, en partie depuis la décision 60 ; restent les types de marché et les procédures collectives, décision 23). Les autres demandes de T sur la société (vieillissement, délinquance, passoires thermiques, agriculture, sociologie, petites communes) sont faites ; restent ouverts le tableau de bord, les seuils réglementaires, les pièces locales, la veille et l'export sourcé. Proposé par Claude : relire les priorités par ce que chaque niveau de collectivité exerce et finance (accueil du jeune enfant et écoles pour la commune, aides sociales et collèges pour le département) | `ATTENTES.md` |
| 26 nov (suite 5) | « Vie des entreprises » (le chantier du 15 novembre : types de marché, procédures collectives, part des micro-entreprises) | fait (pas encore committé), à valider par T (décision 61) : deux sources nouvelles. S371 (INSEE, Flores) : sur la page du thème « Emploi et économie », « Salariés selon la sphère de l'économie » (présentielle ou productive), comparés à la Côte-d'Or et à la France, avec les établissements employeurs et la part de la fonction publique ; une couche de plus sur la carte. S372 (BODACC, DILA) : « Procédures collectives ouvertes » chaque année depuis 2008 et « Procédures collectives par grand secteur » sur cinq ans, en nombres seulement, sans aucun nom ; une série de plus sur l'axe du temps. La part des micro-entreprises n'est pas disponible : aucun fichier ouvert ne les distingue à la commune. En passant, « Dans le temps » écrit les comptes sans décimale et au singulier sous 2 (« 1 procédure en 2025 », et non « 1,0 procédures ») | `contrats/sources.yaml` (S371, S372), `contenus/provenances.yaml`, `contenus/dimensions.yaml`, `contenus/sous-themes.yaml`, `proto/procedures.py` (nouveau), `proto/acquisition.py`, `proto/vues/economie.py`, `proto/vues/methodes.py`, `proto/approfondissement.py`, `site/src/lib/server/territoire.js`, `tests/test_vie_entreprises.py` (nouveau), `tests/js/evolution_series.mjs` (nouveau), `tests/synthetique.py`, `tests/test_acquisition.py`, `propositions/` |
| 26 nov (suite 6) | Faire d'Atlas une plateforme d'intelligence territoriale nativement géographique (« comprendre, anticiper, agir ») : `ELEMENTS_1`, `ELEMENTS_2`, cahier « Conception systémique, architecture produit et stratégie de développement » (texte reçu tronqué à la section 23) et quatre références visuelles. Travail de conception d'abord : analyse de l'existant, modèle de connaissances, architecture de navigation, écrans et parcours, carte centrale, interactions, évolutions techniques, ordre des cycles. **Ne rien construire ni modifier avant validation** | proposition faite, attend T (décision 62) : huit dossiers. Rien n'a été construit ni modifié dans l'application | `propositions/atlas-conception/` (00 à 07) |
| 26 nov (suite 7) | Évaluer la proposition de conception sur le fond, le design applicatif et la façon de la développer : ce qui manque, ce qui doit être amélioré | fait (réponse en séance) : lacunes relevées, dont les chantiers de T absents des cycles (presse locale, travaux à venir, kits 3 à 8, tableau de bord), l'absence de maquettes et de lien avec les jetons du système de design, le positionnement face aux outils existants, les utilisateurs de l'État, la contribution des collectivités, le chiffrage et la migration de la carte. Intégration dans une version 2 du dossier si T le demande | `propositions/atlas-conception/` |
| 26 nov (suite 8) | Conserver toutes les sources évoquées et tous les travaux en cours ; réfléchir très largement à la façon la plus optimale de développer avec Claude ; penser l'application entière, fond et forme, dans l'imbrication de ses éléments et de ses fonctions, avec une stratégie de développement ; dire de quel prompt Claude a besoin pour avancer en arbitrant | fait, attend T : prompt de la version 2 avec ses arbitrages pré-remplis (A1 à E7) et ce que T doit fournir ; T coche, puis lance | `propositions/atlas-conception/08-prompt-version-2.md` |
| 26 nov (suite 9) | Dix questions de contrôle sur la proposition : prise en compte de la synthèse, plan de développement optimisé, ambition, aucune paresse dans le design ou le fonctionnel, travail committé, recherche approfondie sur l'orchestration de Claude, application décisive et difficile à reproduire, architecture maquettée, chaque détail pensé avec au moins dix intérêts directs | fait (réponse en séance) : réponses franches, la plupart négatives à ce stade. Erreur corrigée dans la proposition (le dépôt git existe ; rien n'est committé depuis le 18 novembre à 10 h 44). Prompt de la version 2 complété : arbitrages A5 à A7 et E1 bis, exigences de qualité (section 4 bis : couverture, relecture adverse, matrice des intérêts, défendabilité, plan mesuré, recherche sourcée sur Claude, architecture maquettée) | `propositions/atlas-conception/00`, `01`, `07`, `08` |
| 27 nov | « Agis sur tous ces points » : committer le travail en cours, puis produire la conception version 2 selon le prompt (arbitrages par défaut acceptés ; B4, D5 et E1 bis restent ouverts) ; puis « Réessayez » et « reprends » après quatre arrêts par la limite d'usage (27 nov au 2 déc) | fait les 28 nov et 2 déc, à valider par T : livrables L1 à L5 (synthèse, référentiel commun, fond, design, technique et cycles, carte d'imbrication, inventaire de conservation, décisions V2-01 à V2-39, matrice de couverture (831 exigences, aucune sans réponse), matrice des intérêts (219 éléments), réponses aux 56 lacunes, spécification des éléments, défendabilité, stratégie avec Claude, maquettes et leurs outils de capture, plan d'essais (57 essais), cycle 0 bis en 33 tâches) ; relecture adverse faite (52 trouvailles, chacune corrigée ou tranchée par une décision). Pas fait : l'essai d'orchestration réel (deux sessions parallèles), refusé tant que T n'a pas fait confiance au dépôt (V2-02) | `propositions/atlas-conception/v2/00-synthese.md`, branche `conception-v2` |
| 2 déc | « créé en local ce repot » : créer en local le dépôt de sauvegarde (E1 bis, V2-01) | fait : dépôt nu `C:\Users\To\Documents\sauvegardes-git\territoires-prototype.git`, hors du dossier du projet, branché comme distant `sauvegarde` ; `main` et `conception-v2` envoyées et vérifiées (mêmes empreintes de commit, `git fsck` sans erreur). Limite : ce poste n'a qu'un disque ; la copie protège d'une suppression du dossier du projet ou d'une fausse manœuvre git, pas d'une panne du disque ni d'un vol. V2-01 reste ouverte pour une copie hors du poste | `Documents/sauvegardes-git/` |
| 2 déc (suite) | « Rédige un .md exhaustif de ce que l'application doit produire fonctionnellement et vise à proposer. Je veux être sûr que tout est bien pensé, articulé et conçu » | fait, à valider par T : un seul document rassemble la version 1, la version 2, ce fichier et le prototype en treize sections (promesse et refus, règles, territoires et 27 questions, objets et relations, politiques, données, interface et 21 zones, sort des pages actuelles et des douze pistes, capacités et lentilles, analyses, exports et kits, données ouvertes, anticipation, atelier, onze parcours, périmètre par cycle, renvois). Contrôlé contre les dix pratiques, les dix fonctions clés, les 27 questions et les demandes de ce fichier. Il dit aussi ce qui n'est pas encore bien pensé : dix décisions nouvelles (V2-40 à V2-49, rangées dans `v2/decisions-ordonnees.md`), les décisions déjà ouvertes, le travail de conception qui me revient, ce qui n'a jamais été éprouvé. Rien n'est construit ni modifié dans l'application | `propositions/atlas-conception/v2/perimetre-fonctionnel.md`, `v2/decisions-ordonnees.md`, `v2/00-synthese.md`, `v2/referentiel-commun.md` |
| 2 déc (suite 2) | « Fais en sorte que l'application soit fonctionnelle sur ce repo : https://github.com/Luello/Atlas.git » ; précisé par T : le code sur GitHub, un clone qui s'installe et tourne, et le site en ligne sur GitHub Pages ; dépôt public déjà créé ; adresse de courriel des commits remplacée par l'adresse « noreply » de GitHub | fait : `main` et `conception-v2` envoyées sur GitHub après connexion de T (mêmes empreintes) ; auteur des commits réécrit sur les deux branches (ancien historique gardé dans `territoires-prototype-avant-noreply-2026-12-02.bundle`, à côté du dépôt de sauvegarde) ; intégration continue d'origine (`.github/workflows/ci.yml` : tests sous Linux et Windows, construction du site) gardée seule ; sa première exécution a révélé que la chaîne s'arrêtait sur une source non acquise (corrigé, avec deux tests : l'indicateur reste « pas encore disponible », avec sa raison) ; le site s'y construit à partir du référentiel et des contours (S001, S002). **Reste rouge, à juste titre** : `npm run mesurer` signale deux feuilles de style bloquantes sur la fiche type (feuille commune de 51 137 octets pour un seuil d'intégration de 50 000 ; salle des cartes, 90 101 octets), régression H2 antérieure à cette demande, présente aussi en local (la mesure du 16 novembre n'en signalait aucune) : alléger la feuille commune, ou seuil à revoir par T ; site constructible sous l'adresse `/Atlas` (tâches `pages` et `publier`, branche `gh-pages` sans historique), construit et parcouru sans erreur. Le site complet pèse 2,0 Go, deux fois la limite de 1 Go de GitHub Pages (1,7 Go pour les pages des 698 communes) ; aucun réglage simple ne le ramène sous 1 Go ; T a choisi « Publier quand même » : site publié le 2 décembre sur https://luello.github.io/Atlas/ (GitHub a activé Pages de lui-même à l'arrivée de la branche `gh-pages` ; envoi d'environ 19 minutes, déploiement réussi ; fiche, carte, navigation et recherche vérifiées en ligne, sans erreur). GitHub peut demander de réduire le site : solution de repli, un site réduit (mode « vitrine ») ou un autre hébergeur Le site en ligne rend publics les points d'attention (décision 3, V2-05 ouverte) | `README.md` (section « Dépôt GitHub et site en ligne »), `taches.py`, `site/vite.config.js` |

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
- Toutes les sources de données évoquées sont conservées, chargées ou à charger, tout comme les travaux en cours :
  aucune n'est retirée d'une conception ou d'une feuille de route ; une source impossible à intégrer est dite, avec
  sa raison (26 nov).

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
23. Vie des entreprises : procédures collectives en nombres seulement, ou nominatives. Appliqué à titre provisoire
    depuis le 26 novembre (décision 61) : en nombres seulement, à la commune du siège, sans aucun nom.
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

### Carte tactique (18 nov)

42. La carte tactique de l'onglet « Territoire » (`propositions/carte-tactique.md`, section 12) :
    - le principe « la plateforme rapproche, l'agent conclut » : montrer, relier, rapprocher et dire ce qu'on ne sait
      pas, sans noter, classer, prévoir ni recommander ; les croisements stratégiques réécrits en juxtapositions
      factuelles « à prendre en compte » ;
    - les six registres comme ossature (terrain, acteurs, règles, projets, échéances, leviers) et leurs noms ;
    - la première planche complète : « Accueillir une activité économique » ou « Mobilité et desserte » ;
    - les photos des sièges d'institutions et des portraits d'exécutifs, sous licence libre ;
    - le thème : sombre, comme le moodboard, ou « Atlas » clair (à voir avec le projet de conception) ;
    - le géocodage des sièges et des établissements, qui modifie les contrats de quatre sources ;
    - la correction de la chaîne « Économie » pour les compétences obligatoires des intercommunalités (voir plus
      bas) ;
    - la maquette mise devant deux ou trois agents, avec une tâche réelle.

    **Réponses de T le 18 novembre** : la carte tactique remplace l'onglet « Carte » de chaque territoire, pour toute
    la Côte-d'Or ; les registres sont à choisir d'après les besoins des collectivités, et les champs de données
    doivent être reliés entre eux ; les deux planches (activité économique, mobilité et desserte) ; thème Atlas clair
    seulement ; photos des sièges et des parlementaires ; géocodage des sièges et des établissements ; correction
    BANATIC tout de suite. Restent ouverts : le principe « la plateforme rapproche, l'agent conclut » (T n'a pas
    objecté) et les séances avec des agents.

    ~~À signaler~~ (corrigé le 18 novembre, avec son test) : le registre BANATIC ne déclare ni le développement
    économique ni les zones d'activité pour la CC du
    Montbardois (trois groupements seulement les déclarent en Côte-d'Or), alors que la loi les confie à toute
    communauté de communes ou d'agglomération (articles L. 5214-16 et L. 5216-5 du CGCT). La chaîne « Économie et
    tourisme » affiche donc « aucun groupement ne la déclare », ce qui est inexact. Correction proposée, à faire à
    part avec son test : s'appuyer sur la loi quand le registre se tait (`propositions/carte-tactique.md`,
    section 11).

43. ~~La refonte de la carte tactique~~ (`propositions/carte-tactique-pistes.md`, sections 12 et 13) : tranchée par
    T le 18 novembre au soir.
    - Principes de lecture validés en sept, après discussion : « dense, mais ordonné » (pas de plafond d'éléments) ;
      « tout se lit ensemble » (l'essentiel sans ouvrir de fiche, les liens visibles sur la carte, emblèmes et sigles
      officiels gardés, jamais de sigle fabriqué).
    - Écran : la carte et deux fenêtres ancrées ; parcours guidé pour la première visite ; les quatre onglets de page
      restent, seul l'onglet Carte est refait.
    - Cinq fenêtres à la place des six registres : Ici, Qui est dans quoi, Qui fait quoi, Pour agir, Quand ; un mode
      de carte à la fois, lié à la fenêtre.
    - Acteurs : le périmètre de l'acteur désigné et les sièges regroupés ; les cercles 1 et 2 dans « Qui fait
      quoi », les délégataires seulement si une source publiée les désigne.
    - Hiérarchie : le fil, les contours emboîtés, ce que la commune a confié, les périmètres des syndicats.
    - Moyens et modalités : fiches levier, parcours d'une procédure, guichet des financements ; un registre des
      leviers rédigé par le prototype, à valider par T.
    - Arrivée calme et visite guidée ; l'économie d'abord, à Dijon et à Montbard ; une maquette cliquable avant de
      reconstruire le site.
    - Maquette faite le soir même : `propositions/maquette-carte-tactique-v2.html` (note, section 14). En attente :
      l'avis de T sur la maquette, et sa validation du registre des leviers (`propositions/leviers-brouillon.yaml`),
      qui n'est pas publié dans le site tant qu'il n'est pas validé.
    - **Maquette rejetée par T le 18 novembre dans la nuit** (« très mal interfacé ») : ni la maquette v2 ni ses cinq
      fenêtres ne sont reprises ; retour à la carte multicouche et multi-échelle, avec les lieux de chaque thème
      (décision 44). Le registre des leviers reste un brouillon non publié.

### Lieux du thème sur la carte (18 nov, nuit)

44. Le registre `contenus/acteurs-carte.yaml`, proposé par le prototype, décide de ce qui est posé sur la carte de
    chaque thème. À valider, point par point :
    - le rattachement de 66 types de l'annuaire de l'administration aux sept grands thèmes, chacun avec sa mission
      en une phrase (un type entre dans un thème quand sa mission répond à la question du thème) ; 97 organismes de 90
      autres types ne sont pas encore rattachés, et le bilan publié le dit ;
    - les 11 familles (couleur du toit : collectivités, État, justice, sécurité, protection sociale, emploi,
      chambres et ordres, employeurs privés, publics, de l'économie sociale et solidaire, transport) et les 17 formes
      (silhouette : mairie, siège, préfecture, guichet, usine, ferme, gare…) ;
    - le ressort de chaque type, traduit en socle : la commune (aucun), plusieurs communes ou l'intercommunalité
      (une marche), l'arrondissement ou le département (deux), plusieurs départements ou la région (trois). Le
      périmètre tracé vient des communes que l'annuaire rattache au service quand il en donne plusieurs ; sinon du
      ressort du type ; « quelques communes autour du lieu » sans liste publiée n'est jamais tracé ;
    - les employeurs : un établissement employeur entre dans « Économie » ; son activité (NAF) ou sa catégorie
      juridique l'ajoute à d'autres thèmes (soins, action sociale, petite enfance, transports, déchets et énergie,
      bailleurs sociaux) ; famille publique pour la catégorie juridique 7, économie sociale et solidaire d'après le
      répertoire, privée sinon ;
    - les paliers d'affichage, seuils d'affichage et non statistiques : de loin, les organismes qui agissent au-delà
      d'une commune et les établissements d'au moins 50 salariés ; à l'échelle des communes (sous 100 m par pixel),
      tous les organismes et les établissements d'au moins 10 salariés ; à l'échelle des rues (sous 30 m par pixel),
      tous. La liste du panneau les donne toujours tous ;
    - l'onglet « Acteurs » du panneau (élus, liens et gouvernance, politiques publiques) est resté en l'état : à
      revoir si T le juge aussi confus que l'onglet « qui fait quoi » de la maquette.

### Questions de chaque thème et plan sous la commune (19 nov)

45. Le registre `contenus/sous-themes.yaml`, proposé par le prototype, découpe chaque grand thème en questions et
    décide, pour chacune, de ce que la carte et le panneau montrent. À valider, point par point :
    - les 25 questions, leurs libellés et la couche que la carte ouvre pour chacune (la première de la liste) ;
    - les rôles des lieux de chaque question et leur raison en une phrase (« Grands établissements », « Accompagnent
      l'emploi », « Zones d'activité »…), les types d'organismes, activités (NAF) et tranches d'effectif retenus, les
      natures de zones de la BD TOPO ;
    - les paliers d'affichage, seuils d'affichage et non statistiques, qui remplacent ceux de la décision 44 : de
      loin, les organismes qui agissent au-delà d'une commune, les monuments classés et les établissements d'au moins
      250 salariés ; à l'échelle des communes, les organismes et les établissements d'au moins 50 salariés ; à
      l'échelle des rues (sous 30 m par pixel), ceux d'au moins 10 salariés. Plus de compteur sur la carte : la
      légende dit combien de lieux attendent qu'on s'approche, la liste les donne tous ;
    - les modèles de lecture de 12 couches (« {nom} offre plus d'emplois qu'elle ne compte d'actifs occupés… ») et
      leur seuil de bascule (100 pour l'indicateur de concentration d'emploi et l'indice de vieillissement, 50 % pour les
      parts, 0 pour les soldes et les évolutions) : ce sont des repères de lecture, pas des seuils statistiques, mais
      ils disent « plus » ou « moins » ; T peut préférer ne garder que la valeur et les repères ;
    - la nouvelle source S356, la BD TOPO de l'IGN lue sur la Géoplateforme (Licence Ouverte) : routes d'importance 1
      à 4, voies ferrées, cours et plans d'eau, zones d'activité ou d'intérêt, dans le rectangle du département
      (3,8 Mo publiés en 324 carreaux de 10 km et un fichier d'axes, chargés en s'approchant) ;
    - le panneau en trois onglets, « L'essentiel », « Acteurs » et « Lieux », qui remplacent « Situation »,
      « Couches », « Acteurs » et « Lieux du thème » ; toutes les couches du thème restent accessibles, repliées sous
      les questions.

### Carte seule, lecture tactique et données par thème (19 nov, soir)

46. Points à valider, après la demande de T du 19 novembre au soir :
    - **la carte seule** dans l'onglet « Carte » : le portrait, les thèmes à approfondir et les communes voisines
      passent dans l'onglet « Thèmes » (nouvelle page de vue d'ensemble, avant le choix d'un thème) ; sur la page de la
      carte, le fil d'Ariane, les codes officiels et la date des données sont masqués (ils restent dans les autres
      onglets) ;
    - **la couche « habitat » de S356** (proposition) : noms des quartiers, lieux-dits habités et châteaux de la BD
      TOPO (7 147 objets dans le rectangle du département), posés à l'échelle des communes pour les quartiers les plus importants, tous à
      l'échelle des rues ; un nom identique à celui d'une commune n'est pas répété ;
    - **les zones du plan hors question**, en teintes pâles par catégorie, au niveau détaillé seulement ;
    - **les pistes de lecture tactique** (`propositions/salle-des-cartes-lecture-tactique.md`, section « À décider ») :
      lesquelles construire et dans quel ordre (le bandeau et les infobulles sont construits) ; la mesure clé de chaque
      thème dans le bandeau, posée dans le bloc `jauges` de `contenus/sous-themes.yaml` (proposition : évolution
      annuelle de la population, taux de pauvreté, concentration d'emploi, logements vacants, accessibilité aux
      médecins généralistes, espaces naturels, agricoles et forestiers consommés, taux d'épargne brute ; un test exige
      une mesure comparée aux communes semblables par thème) ; « Ce que c'est » reprend le glossaire, écrit pour la
      commune (le taux d'épargne brute parle de « la commune » aussi sur la fiche du département) ; la liste des modes de
      carte et la place de la nuance politique ; les compétences du mode « qui tient la compétence » ; le journal
      (passé seulement, ou aussi les échéances légales, registre à écrire) ; maquette ou construction directe ;
    - **l'inventaire des données** (`propositions/donnees-par-theme.md`) : les sources à ajouter et leur ordre ; aucune
      n'est encore vérifiée contre un fichier.

### Qui tient la compétence (20 nov)

47. Choix tranchés par Claude le 20 novembre (T a demandé de continuer en arbitrant soi-même), à valider par T :
    - **un second mode de lecture**, « Qui tient la compétence », à côté des questions du thème (bouton en haut de la
      colonne de gauche, touche C, adresse `?l=competence&p=eau`) ; on choisit l'une des onze politiques du registre
      `contenus/politiques.yaml`, la compétence lue est sa compétence pivot ; le thème ouvert propose sa première
      politique ; les lieux de la question s'effacent dans ce mode ;
    - **qui exerce, quand plusieurs groupements déclarent la compétence** (règle du prototype) : une intercommunalité à
      fiscalité propre membre d'un syndicat qui la déclare aussi la lui a confiée, la carte montre le syndicat ; entre
      deux syndicats emboîtés, ou avec un syndicat à la carte, le registre ne dit pas qui fait quoi (l'un peut produire,
      l'autre distribuer) : les deux restent montrés, et c'est dit ; le croquis du 19 novembre prenait le premier
      groupement par ordre alphabétique, ce qui était faux ;
    - **les communes partagées** (plusieurs structures restent, par exemple les syndicats de bassin qui couvrent toute
      une intercommunalité membre) : teinte grise plus soutenue avec leur nombre, sans choisir ; chaque structure se
      souligne depuis la légende ou le panneau ;
    - **les couleurs** : quatre teintes validées pour la vision des couleurs (toutes paires confondues), attribuées
      pour que deux structures voisines n'aient jamais la même (au-delà de quatre, la même teinte hachurée ; aucune
      politique n'en a eu besoin) ; la commune elle-même en hachure d'encre ; les noms des structures sont écrits sur
      la carte : la couleur n'est jamais seule à dire qui ;
    - **le panneau** : « L'essentiel » dit qui l'exerce sur le territoire de la page (avec les compétences confiées et
      les structures emboîtées), puis dans le département ; « Acteurs » montre la chaîne de la politique choisie
      (piste 8).
    - **les communes partagées, en gris froid** : le premier gris, chaud, se confondait avec le fond de plan ; trois gris
      bleutés, plus couvrants, selon le nombre de structures (deux, trois, quatre ou plus).

48. **La fiche ancrée (piste 3)**, choix tranchés par Claude le 20 novembre, à valider par T :
    - **où elle s'ouvre** : depuis le nom du territoire dans le fil d'Ariane (au-dessus de la carte), ou d'un clic sur
      le territoire de la page sur la carte ; Échap la ferme ;
    - **où elle se pose** : à droite de la carte, la légende restant à gauche ; un trait la relie au centre du
      territoire et suit la carte quand on la déplace ; si la fiche ou la légende couvre le territoire, la carte glisse
      pour le montrer dans la place libre. Quand la carte fait moins de 640 pixels de large, la fiche se pose en bas,
      à la place de la légende ; au téléphone, en bas de l'écran, sans trait, et choisir une politique la referme ;
    - **cinq rubriques en accordéon**, une ouverte à la fois : « Qui exerce quoi » (pour chacune des onze politiques,
      la structure qui l'exerce sur le territoire, ou le nombre de structures et de communes partagées ; un clic montre
      la politique sur la carte), « Ses moyens » (les quatre mesures financières déjà publiées, avec leur position
      parmi les communes semblables et l'infobulle des jauges), « Qui décide » (l'assemblée et l'exécutif, avec le
      lien vers les déclarations à la HATVP), « Ses groupements » (sept au plus, les autres dans l'onglet « Acteurs »),
      « Qui contrôle » (préfecture, chambre régionale des comptes, comptable public, et l'absence de tutelle) ;
    - **ce qui n'est pas encore disponible, et le dit** : les comptes de l'intercommunalité ou du département
      eux-mêmes (les comptes des groupements et des départements de l'OFGL ne sont pas chargés : « Ses moyens » y
      additionne les mesures des communes, et la fiche le dit) ; les groupements dont le département est membre et le contrôle de ses
      actes (les articles propres aux départements ne sont pas saisis ; la première version disait à tort qu'il n'était
      membre d'aucun groupement, corrigé) ;
    - **les sigles restent écrits comme leur source** : « rivières et inondations (GEMAPI) », pas « (gemapi) ».

### La fonction « Acteurs » (20 nov, suite)

49. Choix tranchés par Claude le 20 novembre, à valider par T (et par un juriste pour les circuits) :
    - **une fenêtre, une porte** : l'onglet « Acteurs » du panneau ne montre plus la chaîne ni les sous-vues ; il
      pose les cinq questions, chacune avec sa réponse en une ligne, et qui exerce la compétence pivot ici ; chaque
      question ouvre la grande fenêtre sur sa vue (Échap ferme d'abord l'acteur choisi, puis la fenêtre) ; la fenêtre
      lit la politique de la question ouverte, et l'on peut en changer ;
    - **la typologie des relations** (`contenus/reseau.yaml`) : sept familles (gouvernance, compétence, hiérarchie,
      contrôle, argent, contrat, présence), chacune avec son trait (plein, double, flèche, tireté, pointillé, mixte,
      fin), et treize types (membre, préside, rend compte, exerce pour, compétences propres, délégation, contrôle de
      légalité, contrôle des comptes, comptable public, subventionne, perçoit, exploite, présent) ;
    - **cinq degrés de certitude**, chacun avec un signe posé au milieu du trait (la couleur n'est jamais seule) :
      inscrite dans un registre (●), prévue par la loi (§), déclarée par l'organisme (◐), déduite par une règle du
      prototype (≈), incertaine (?). Un groupement qui déclare la compétence pivot sans l'exercer d'après la règle de
      la décision 47 est « déduit » ; syndicats emboîtés ou à la carte, « incertains » ; au département, la carte ne
      dit que qui déclare la compétence pivot, donc « registre » (la première publication disait « déduite », corrigé) ;
    - **trois profondeurs** : liens directs (le territoire, ses groupements, qui le contrôle, qui exerce pour lui, ses
      élus) ; acteurs clés d'une politique (y compris par l'intermédiaire d'un autre groupement) ; chemin
      institutionnel, maillon par maillon, en préférant les liens de gouvernance et de compétence, puis de contrôle,
      puis d'argent et de contrat, puis de présence ;
    - **la présence sur le terrain** (établissements, guichets) est masquée par défaut dans le schéma, pour qu'il reste
      lisible ; une case l'ajoute ; au-delà de douze acteurs dans un groupe, « Et N autres : déplier » ;
    - **six circuits de décision** tirés des articles cités (une délibération, le budget, transférer une compétence,
      élaborer ou réviser le PLU, confier un service public à un opérateur, obtenir une subvention DETR), avec les
      seuils de population (3 500 habitants pour la convocation et le débat d'orientation budgétaire, 10 000 ou
      50 000 pour la commission consultative des services publics locaux) ; les deux branches sont montrées quand la
      population est inconnue ou à moins de 5 % du seuil. Ce sont des propositions **à faire relire par un juriste** ;
      le département n'en a pas encore (articles propres non saisis), et la fenêtre le dit ;
    - **les élus** : seuls ceux qui président (maire, président de l'intercommunalité, du département, de la région)
      entrent dans le schéma ; les adjoints et vice-présidents sont dans l'organigramme ; les délégations de fonctions
      ne sont dans aucun registre national : « pas encore disponibles (arrêtés de délégation non versés) » ;
    - **les sources** : chaque relation dit sa source (code, producteur, date d'acquisition par le prototype, licence) ou
      l'article qui la fonde ; ce qui manque est listé avec les pièces à verser et où les trouver. Les articles de loi
      sont saisis à la main : l'API Légifrance n'est pas branchée, la date de version des articles n'est donc pas
      vérifiée.

### Acteurs du thème et données nouvelles (20 nov, suite 2)

50. Choix tranchés par Claude le 20 novembre, à valider par T :
    - **la fenêtre suit le thème** : ouverte depuis la carte, elle lit le thème et la question de la carte ; un
      sélecteur change de thème, des pastilles choisissent une question ou « Tout le thème » ; les politiques des
      questions choisies donnent les chaînes ; « Qui décide », « Circuits » et « Sources » gardent le choix d'une
      politique ;
    - **six rangées, les mêmes pour tous les thèmes** : décident et exercent ; l'État ; services publics et
      opérateurs ; professions, chambres et représentants d'intérêts ; société civile et médias ; sur le terrain
      (employeurs, opérateurs). Le rattachement des familles de l'annuaire aux rangées est au registre
      (`contenus/sous-themes.yaml`, bloc `acteurs`) ;
    - **acteurs clés, par règles écrites et dans cet ordre** (au plus trois de chaque, la raison dite à côté) : qui
      exerce la compétence ici ; la région ou le département quand la loi leur donne le rôle ; les services clés du
      thème (registre `cles`), regroupés en une carte quand ils sont en plusieurs lieux sur le territoire (les CCAS
      d'une intercommunalité) ; les employeurs de 250 salariés et plus, sinon ceux de la tranche la plus haute à
      partir de 50 ;
    - **employeurs montrés à partir d'une tranche qui grandit avec le territoire** : 10 salariés pour une commune, 50
      pour une intercommunalité, 250 pour le département ; **médias** : ceux du territoire, et ceux d'au moins dix
      salariés ailleurs dans le département ; **services de l'annuaire** : ceux du territoire, et pour chaque type
      absent, le plus proche qui le couvre ;
    - **vignettes** : la maquette du lieu sur la carte (forme selon la nature, toit selon la famille, socle selon
      jusqu'où il agit), pour qu'un acteur se reconnaisse d'une vue à l'autre ; les élus en initiales, avec l'anneau de
      leur nuance quand elle est publiée ; aucune photographie d'élu local. Blasons et logos (Wikidata, Wikimedia
      Commons) : non construits, leurs licences et le droit des marques sont à examiner ;
    - **organigramme par échelon** à la place du schéma en étoile : sept bandes de l'État au terrain, six acteurs au
      plus par bande (« Et N autres »), traits étiquetés en mots simples et décalés quand deux acteurs ont plusieurs
      liens ; sur mobile, chaque acteur porte ses liens en phrases ;
    - **données de l'Urssaf** (source S358, proposée) : salariés et établissements employeurs du secteur privé en deux
      courbes (jamais un double axe) ; écarts par secteur depuis une année de repère au choix du lecteur (la première
      année, cinq ans avant la dernière, l'année d'avant), secteurs dans l'ordre de la nomenclature ; détail par
      secteur non publié sous le seuil de diffusion des répartitions ; une case vide du fichier compte pour zéro ;
    - **une petite courbe à côté de chaque évolution** de « L'essentiel », et un graphique compact au plus par question
      (registre `vues` des questions).

### Blasons et logos (20 nov, suite 3)

51. Règles proposées par Claude le 20 novembre après vérification des droits (`propositions/blasons-et-logos.md`), à
    valider par T et à faire relire par un juriste avant une mise en ligne publique :
    - **communes** : le blason de Wikidata (P94), seulement si le fichier de Commons est dans le domaine public ou
      sous licence Creative Commons BY ou BY-SA et si son auteur est nommé (lu dans la description du fichier quand
      les métadonnées ne le donnent pas) ; sinon, la maquette du lieu ;
    - **crédit** au survol de chaque vignette et dans la fiche de l'acteur (auteur, licence, lien vers la page du
      fichier) ; vignette PNG de 120 pixels servie par le site, aucun appel à un service tiers depuis le navigateur ;
    - **département et région** : ni blason (celui du département sur Commons est une proposition des années 1950,
      celui de la région une composition de contributeur) ni logo (marques déposées) ;
    - **État** : jamais le bloc-marque Marianne, réservé à ses services ; **organismes, entreprises, médias** :
      aucun logo ;
    - à décider : demander aux collectivités l'autorisation de montrer leur logo, ou s'en tenir aux blasons.

### Inscrits à France Travail (21 nov)

52. Choix tranchés par Claude le 21 novembre, à valider par T (source S359, proposée, suite de la demande du
    20 novembre d'intégrer largement de nouvelles données) :
    - **la source** : le fichier communal de la Dares (inscrits en catégories A, B, C, moyenne du 4e trimestre, dix
      ans glissants, par sexe et tranche d'âge), rangé en statistique publique ; ce ne sont pas les chômeurs au sens
      du BIT, la note du champ le dit ;
    - **les nombres tels que publiés** : arrondis au multiple de 5 par le producteur ; le total est celui qu'il publie,
      jamais la somme du détail ; un territoire de plusieurs communes additionne les arrondis ;
    - **aucun taux** (le fichier ne donne pas de population de référence) ; **pas d'évolution en pourcentage ni
      d'aplat d'évolution** sur la carte : la Dares prévient que l'arrondi fausse l'évolution des petites communes. Le
      seuil à partir duquel une évolution serait montrée est à décider par T ;
    - **où** : courbe et écarts par tranche d'âge (barres divergentes, année de repère au choix du lecteur) sur la page
      du thème « Emploi et économie » ; petite courbe dans « L'essentiel » de « Qui fait l'emploi ? » et de « Où sont
      les revenus modestes ? », et le graphique des écarts par âge dans cette seconde question ; série
      « demandeurs-emploi » dans l'espace d'analyse ; détail par âge non publié sous le seuil de diffusion des
      répartitions ;
    - **rupture signalée** : l'inscription automatique de nouveaux publics (loi pour le plein emploi) et les
      changements de procédure peuvent déplacer les niveaux ; la fiche de la source en donne la date. Les fiches des
      sources publient désormais la précision de chaque contrat (« Limites et ruptures »), à laquelle renvoient les
      notes des vues de l'Urssaf et de la Dares ;
    - **première année écartée** : le 4e trimestre 2015 du fichier communal est inférieur d'environ 31 % à 2016 dans
      les 698 communes, alors que la série de la Dares par zone d'emploi ne baisse pas (zone de Dijon : 32 370, puis
      31 160). Il n'est pas repris (contrat corrigé, raison sur la fiche de la source). À décider : le signaler à la
      Dares.

### Parc des bailleurs sociaux (21 nov, suite)

53. Choix tranchés par Claude le 21 novembre, à valider par T (source S360, proposée : répertoire RPLS du SDES,
    logement par logement, colonnes utiles seulement, adresses non téléchargées) :
    - **ce qui est compté** : tous les logements du fichier ouvert au 1er janvier, loués ou non (le fichier ne le dit
      pas), sans les logements non conventionnés des sociétés d'économie mixte ; ce n'est pas l'inventaire SRU, la
      note le dit ; la situation en quartier prioritaire est celle que déclare le bailleur ;
    - **à quels prix** : le fichier ne publie pas les loyers ; le financement initial en donne une idée, montré avec
      les catégories du producteur dans l'ordre de ses codes, sans regroupement (aucun regroupement officiel n'est
      publié avec le fichier) ;
    - **où** : sur la page du thème « Logement », le parc (nombre, quartiers prioritaires, conventionnés, maisons),
      trois répartitions comparées à la Côte-d'Or (pièces, financement, étiquette énergie) et les entrées dans le
      parc sur dix ans selon leur origine (construits, achetés, sur plan) ; dans « L'essentiel », la répartition
      par pièces pour « Se loger selon ses moyens ? » et par étiquette énergie pour « Les logements sont-ils
      économes ? » (le graphique compact de « L'essentiel » accepte désormais les répartitions) ;
    - **règles reprises** : seuil de diffusion des répartitions, commune absente du fichier sans vue, date tirée du
      millésime de l'adresse téléchargée (jamais écrite en dur) ;
    - **fiches des sources** : « Chez le diffuseur » mène à la page du jeu quand le contrat la nomme (Dares, SDES),
      plutôt qu'à l'adresse d'export filtrée ;
    - **zéros** : les échelles ordonnées (pièces, étiquettes) montrent leurs zéros ; un zéro n'a pas de barre, la
      largeur minimale ne sert qu'aux petites valeurs.

### Naissances, décès et solde naturel (25 nov)

54. Choix tranchés par Claude le 25 novembre, à valider par T (source S367, proposée : décès domiciliés de l'INSEE, par
    commune et par an ; les naissances viennent de S028, déjà chargée) :
    - **une courbe, deux séries** : naissances et décès sur la même échelle et dans la même unité (nombre par an) ; la
      vue « Naissances domiciliées » devient « Naissances et décès domiciliés » ;
    - **solde naturel de chaque année** : des barres au-dessus ou au-dessous de zéro (nouveau type `barres_annuelles`),
      pour voir dans quel sens il penche et quand il a changé de sens ; le signe est écrit devant chaque valeur, la
      couleur ne le porte jamais seule, et un sens n'est ni bon ni mauvais en soi ;
    - **petites communes** : 569 communes sur 698 ont moins de cinq décès en 2025. Les nombres annuels sont montrés tels
      que l'INSEE les publie (il n'y a pas de secret du producteur), avec une note disant qu'un écart peut tenir à
      quelques événements et que le total de la période est plus solide. À décider par T : les garder année par année,
      ou ne montrer que le total de la période sous un seuil (aucun seuil n'est proposé) ;
    - **rien de déduit** : une année absente d'un des deux fichiers n'a pas de solde ; aucun solde migratoire annuel
      n'est calculé (les populations légales de deux années voisines ne se comparent pas) ;
    - **à vérifier auprès de l'INSEE** : les données de la dernière année sont-elles provisoires (le fichier ne porte
      aucun code qui le dise) ; où sont domiciliées les personnes qui vivaient en établissement (Ehpad, hôpital) ;
    - **vocabulaire** : « solde naturel » sert aussi pour la période entre deux recensements (S025) ; le titre de la
      vue précise « chaque année » ;
    - **« Lire le territoire »** : séries « Décès domiciliés » et « Solde naturel » sur l'axe du temps de la population ;
      une série qui passe par zéro montre sa ligne de zéro. La règle du registre des dimensions (un pourcentage
      d'évolution seulement pour les effectifs assez grands et réguliers) y est désormais suivie comme sur la carte :
      naissances, décès, solde naturel, créations d'entreprises, vacance, espaces consommés, montants financiers… donnent
      leurs deux valeurs sans pourcentage (« −238 % » d'un solde n'avait pas de sens) ;
    - **écriture** : vrai signe moins sur les axes et dans tous les nombres du site, accord au singulier (« 0 naissance », « 1 naissance »), pas de
      demi-graduation quand tous les nombres sont entiers.

### Sources préparées, décisions à prendre (25 nov)

55. Huit fiches dans `propositions/preparation-sources/` (S361 à S368 ; état, ordre proposé et décisions dans
    `LISEZ-MOI.md`). Une fiche n'est pas une intégration : S367, S368 (partie A) et S363 (forme A) sont chargées. Aucun
    organisme n'a été contacté.
    - **ordre proposé** : ~~S368 (migrations résidentielles, partie A)~~ (25 novembre, décision 56), puis ~~S363 (taux
      votés de la fiscalité locale, forme A)~~ (26 novembre, décision 57) ;
    - **S361 (carte des loyers)** : 676 communes sur 698 portent la valeur d'un groupe de communes. Ne rien montrer
      pour elles, ou montrer la valeur du groupe en le disant ?
    - **S364 (dotations) et bases fiscales de l'OFGL** : aucune licence affichée. Écrire à l'OFGL ?
    - **S362 (demande de logement social) et S365 (MaPrimeRénov')** : pas de fichier par commune. Demander les fichiers
      (DHUP ou GIP SNE ; Anah, DREAL ou DDT) ?
    - **S366 (professionnels de santé)** : département seulement, licence ODbL (partage à l'identique) à lire avec le
      juriste. Une série départementale sert-elle la question ?
    - **formulaire public du SNE** : envoyé six fois le 21 novembre pour lire le contenu des rapports, sans compte ni
      donnée personnelle, mais sans l'accord préalable de T ; aucun envoi depuis. Règle proposée : aucun envoi de
      formulaire sans l'accord de T.

### Qui arrive, et d'où (25 nov, suite)

56. Choix tranchés par Claude le 25 novembre, à valider par T (source S368, partie A : recensement de l'INSEE, principaux
    indicateurs des migrations résidentielles ; la base des flux, partie B, et le fichier détail, partie C, ne sont pas
    chargés) :
    - **une question de plus** dans « Population et âges » : « Qui arrive, et d'où ? » (solde migratoire apparent sur la
      carte, ménages emménagés depuis moins de deux ans, un graphique compact). Un graphique par question au plus : celui
      de « La population évolue-t-elle ? » reste le solde naturel ;
    - **en part de tous les habitants** d'un an ou plus : on lit à la fois combien ont changé de logement et d'où ils
      viennent ; le « même logement » est dit dans la note, sans barre (il écraserait les autres) ;
    - **catégories de l'INSEE**, avec un seul regroupement : « Autre région de France » réunit la métropole et les
      départements d'outre-mer ; « Étranger ou collectivité d'outre-mer » est sa modalité « hors métropole ou DOM » ;
    - **intercommunalité et département** : « une autre commune » y compte les déplacements internes. Le texte le dit, et le
      département est lu par ceux qui vivaient hors de ses limites ;
    - **petits effectifs, seuils existants** : sous 200 personnes, l'effectif est « environ », sans comparaison ni rappel du
      recensement précédent ; sous vingt habitants ayant changé de logement (428 communes), les nombres d'ensemble
      seulement, sans l'origine ; sous vingt arrivants (457 communes), pas d'âge ; sous vingt habitants (4 communes), rien.
      À confirmer par T : appliquer ainsi le seuil de diffusion aux personnes décrites, et non à toute la population ;
    - **recensements comparés** : le dernier à six ans ou plus, comme le conseille l'INSEE (2023 et 2017) ; la période 2012
      n'est pas montrée ;
    - **le mot** : « vivaient ailleurs un an plus tôt », jamais « déménagements » (le recensement compte des personnes). Les
      départs ne sont pas dans ce fichier, donc aucun solde n'est calculé ;
    - **ordre de la page « Démographie »** : naissances et décès, soldes entre deux recensements et arrivées sont réunis ;
    - **au passage** : sur un petit écran, le repère « À interpréter avec prudence » ne pousse plus la page hors de
      l'écran (page « Démographie » de Montbard) ;
    - **suite possible** : la partie B (d'où l'on vient et où l'on part, par zones emboîtées) pour les territoires d'au moins
      2 000 habitants, et un âge plus fin (jeu détaillé de l'INSEE, 157 Mo) si les personnes âgées comptent.

### Quels impôts locaux (26 nov)

57. Choix tranchés par Claude les 25 et 26 novembre, à valider par T (source S363, forme A : taux votés publiés par la
    DGFiP, Licence Ouverte ; ni bases ni produits ; les formes B et C de la fiche ne sont pas chargées) :
    - **une question de plus** dans « Institutions, finances et gouvernance » : « Quels impôts locaux ? », avec trois
      couches (taux communal de taxe foncière sur le bâti, son évolution depuis la première année du fichier, taux
      intercommunal) et un graphique compact ;
    - **taxes montrées** : le foncier bâti en courbe et sur la carte ; le foncier non bâti, l'habitation (résidences
      secondaires et logements vacants) et les ordures ménagères dans le tableau « Qui vote quel taux », avec la GEMAPI,
      la taxe spéciale d'équipement et la taxe additionnelle, pour que la somme redonne le taux global publié. La
      majoration sur les résidences secondaires (une commune) est dite en note. La CFE (fichier jumeau) n'est pas chargée ;
    - **jamais de somme d'un territoire à l'autre** : la commune et l'intercommunalité montrent chacune le taux qu'elles
      votent ; l'intercommunalité et le département, le nombre de communes qui ont relevé, abaissé ou gardé leur taux,
      sans nom ni classement ; le département, qui ne vote plus ce taux, n'a pas de valeur ;
    - **série ouverte en 2021**, comme le propose la fiche ; aucun écart n'est calculé depuis un taux nul (cinq communes
      nouvelles ont un taux d'habitation à zéro en 2021, sans explication dans le fichier) ;
    - **ordures ménagères** : un taux vide reste « non renseigné », avec la possibilité d'une redevance ; jamais un zéro ;
    - **à décider par T** : un groupe de comparaison et un seuil d'écart « notable » (aucun proposé) ; les plafonds légaux
      (moyennes départementales introuvables en données ouvertes) ; les bases et produits (licence de l'OFGL, ou code pour
      le REI) ; la CFE ;
    - **un seul graphique compact par question**, le premier publié pour le territoire : la règle est désormais dans le
      code ; « L'essentiel » sait aussi montrer en petit une courbe (dernière valeur au bout de chaque trait) et des
      barres empilées ;
    - **couleurs du sens** : bleu pour relevé, ocre pour abaissé, gris pour le même taux, les mêmes sur la carte et dans
      les barres ; trio vérifié deux à deux pour toutes les visions des couleurs ;
    - **rapport d'orientation budgétaire** : une partie « Rétrospective : taux votés ».

### Prochaines étapes (26 nov)

58. Vérification du 26 novembre, demandée par T (« vérifie que les éléments prioritaires à intégrer sont bien les
    prochaines ») ; état de chaque source dans `propositions/sources-et-analyses-par-sous-theme.md`, section « État des
    sources de priorité 1 » :
    - **47 sources de priorité 1** dans la note des sources ; 6 sont chargées (Urssaf, France Travail, RPLS, décès,
      migrations résidentielles, taux votés) ;
    - **les six suivantes prévues sont toutes bloquées** : carte des loyers, dotations, professionnels de santé,
      MaPrimeRénov', demande de logement social (décision 55) et bases d'imposition (décision 57) attendent une
      décision de T ou la réponse d'un producteur ; aucune ne peut être intégrée aujourd'hui ;
    - **l'ordre de la note** (à valider par T) place d'abord les sources de la fenêtre « Acteurs » (palier 1) et les
      pistes sans source nouvelle (palier 2) : aucune n'est construite, sauf la vacance qui dure à la commune ; les
      sièges de la commune et les dépenses par fonction se lisent déjà dans la fenêtre « Acteurs », sans la mise en
      regard proposée ;
    - **21 sources de priorité 1 ne sont rangées dans aucun palier** (accueil du jeune enfant, indices de position
      sociale, zones d'emploi, liste des permis, émissions de gaz à effet de serre, zonages de l'ANCT, etc.) ;
    - **une erreur de la note corrigée** : le fichier SIRENE chargé (S347) a les dates de création et de fermeture
      (326 116 établissements, dont 196 332 fermés) : la piste « Créations et cessations » ne demande aucune colonne de
      plus. Quelques dates sont aberrantes (an 3, dates à venir) : à écarter et à dire ;
    - **ordre proposé par Claude**, à valider par T : 1. ~~les comptes des groupements et des départements (OFGL,
      palier 1)~~ (26 novembre, décision 59, à la demande de T : « Comptes OFGL d'abord ») ; 2. les pistes du palier 2 : ~~créations et cessations~~ (26 novembre, décision 60), élèves et naissances, l'offre réelle de
      transport, le poids de la commune dans l'intercommunalité, ce que coûte chaque politique ; 3. SISPEA et les
      contrats de concession (palier 1) ; 4. des fiches pour les sources communales de priorité 1 non rangées (accueil
      du jeune enfant, indices de position sociale, zones d'emploi, émissions de gaz à effet de serre) ; 5. le palier 4
      (lieux et zones) ;
    - **à décider par T** : cet ordre ; les questions de la décision 55 ; un compte sur la plateforme PISTE pour l'API
      Légifrance (aucun compte créé) ;
    - **complément du 26 novembre, à la question de T** (« il y avait des éléments prioritaires que j'avais
      évoqués ? ») : cette vérification ne reprenait que la note des sources, que Claude a rédigée. Trois demandes de T
      du 15 novembre n'y figuraient pas (lots 10 à 12 de `propositions/suite-et-anticipation.md`) : la presse locale
      (décision 21), les projets et investissements publics (travaux à venir publiés au BOAMP, Fonds vert, fonds
      européens) et la vie économique des entreprises (types de marché, procédures collectives, décision 23). Claude
      propose de les faire passer avant l'ordre ci-dessus, puisque ce sont des demandes de T : à confirmer par T.

### Comptes des intercommunalités et du département (26 nov)

59. Choix tranchés par Claude le 26 novembre, à valider par T (sources S369 et S370 : comptes des groupements à
    fiscalité propre et des départements publiés par l'OFGL ; Licence Ouverte 2.0 affichée sur les deux jeux ; budget
    principal seul, comme pour les communes ; seul le département pilote est téléchargé ; personne n'a été contacté) :
    - **le budget de la structure elle-même** : sur la page d'une intercommunalité et du département, « Dépenses,
      recettes et épargne » et « Encours de dette » montrent désormais son propre budget ; la somme des budgets de ses
      communes, qui en tenait lieu, devient un graphique à part (« … de ses communes, additionnées ») ; les séries de
      l'axe du temps suivent ; un groupement absent du fichier (siège hors du département) est « pas encore
      disponible », avec sa raison ;
    - **« Les moyens de chaque structure »** : un tableau sur chaque territoire, une colonne par structure qui agit sur
      lui (commune, intercommunalité, département ; au département, intercommunalités et communes additionnées chacune
      à leur niveau), en milliers d'euros, au dernier exercice de la structure de la page ; aucune somme ne mêle deux
      niveaux, parce que les sommes versées de l'un à l'autre (attributions de compensation, subventions) seraient
      comptées deux fois ;
    - **fiche ancrée, « Ses moyens »** : le budget de l'intercommunalité ou du département (dépenses de fonctionnement,
      épargne brute, encours de dette, en millions d'euros), puis les mesures de ses communes, additionnées ;
    - **rapport d'orientation budgétaire** : la partie « fonctionnement et épargne » ajoute la somme des communes et
      le tableau des moyens ;
    - **à décider par T** : pour une intercommunalité et le département, les indicateurs du registre FI1 à FI3
      (dépenses de fonctionnement par habitant, taux d'épargne brute, capacité de désendettement) restent calculés sur
      la somme de leurs communes ; les calculer sur leur propre budget ? Tant que ce n'est pas tranché, « Quelles marges
      financières ? » garde ses constats et n'a pas de graphique compact, pour ne pas montrer côte à côte deux
      périmètres. La phrase de FI1 dit « La commune dépense… » même pour une intercommunalité ou le département : la
      corriger ? Les budgets annexes (eau, assainissement, déchets) et les comptes consolidés de l'OFGL (budget
      principal et annexes, flux internes retirés) : les montrer ?

### Ouvertures et fermetures d'établissements (26 nov)

60. Choix tranchés par Claude le 26 novembre, à valider par T (piste « Créations et cessations », palier 2 de la
    note des sources : aucune source nouvelle, le répertoire SIRENE déjà chargé, S347 ; personne n'a été contacté) :
    - **« Établissements ouverts et fermés »** (thème « Emploi et économie », sur chaque territoire) : une courbe par
      an des établissements ouverts (année de leur date de création) et fermés (année où commence leur dernière
      période au répertoire, celle où ils sont fermés), depuis l'entrée en vigueur de la nomenclature d'activités
      actuelle (NAF rév. 2) jusqu'à la dernière année complète du fichier ; la lecture donne ce qu'ont ouvert les
      entrepreneurs individuels et la différence, qui est la variation du nombre d'établissements en activité. C'est le
      graphique compact de « Les entreprises se renouvellent-elles ? » dans « L'essentiel » ;
    - **« Ouvertures et fermetures par grand secteur »** : un tableau des cinq dernières années complètes, par grand
      secteur de la nomenclature en 10 postes, dans son ordre, avec le solde ; la lecture nomme les secteurs où les
      fermetures dépassent les ouvertures. Sous le seuil de diffusion des répartitions (20 ouvertures et fermetures),
      le détail n'est pas publié : 214 communes sur 698 ;
    - **ce que disent les notes** : un établissement qui déménage reçoit un nouveau numéro et compte comme fermé puis
      ouvert ; tous les établissements inscrits sont comptés (sociétés civiles comprises, d'où le poids des activités
      immobilières) ; une fermeture déclarée après coup est inscrite à sa date, les dernières années peuvent encore
      changer ; les dates hors des années complètes (an 3, dates à venir, année en cours) sont écartées ;
    - **axe du temps** : deux séries, « Établissements ouverts » et « Établissements fermés », que « Dans le temps »
      ne répète pas sous le graphique de la question ;
    - **valeurs vérifiées** : en Côte-d'Or, 14 138 établissements ouverts en 2025 (dont 8 739 par des entrepreneurs
      individuels) et 9 964 fermés ; à Montbard, 78 ouverts et 63 fermés, et de 2021 à 2025 plus de fermetures que
      d'ouvertures dans la construction (11 ouverts, 17 fermés) ;
    - **à signaler** : un pic de fermetures en 2016 dans le département (8 101, contre 5 761 en 2015 et 6 151 en
      2017), dont la cause n'est pas vérifiée ; il se voit sur la courbe, sans explication ;
    - **à décider par T** : la période (depuis la NAF rév. 2 pour la courbe, cinq ans pour le tableau) ; montrer à
      part, ou écarter, les sociétés civiles immobilières ; une couche « établissements ouverts pour 1 000 habitants »
      sur la carte ; vérifier sur le fichier historique de l'INSEE que la dernière période d'un établissement fermé
      commence bien à sa fermeture (fichier plus lourd, non chargé).

### Sphères de l'économie et procédures collectives (26 nov)

61. Choix tranchés par Claude le 26 novembre, à valider par T (« Vie des entreprises » : lot 12 de
    `propositions/suite-et-anticipation.md`, demande de T du 15 novembre ; personne n'a été contacté) :
    - **« types de marché »** : lus comme la partition de l'INSEE entre la sphère présentielle (activités tournées
      vers les personnes présentes sur le territoire, habitants ou touristes) et la sphère productive (biens surtout
      consommés ailleurs, services aux entreprises de cette sphère). Source S371 (Flores, Licence Ouverte 2.0) : un
      seul millésime publié (2024), aucune valeur sous secret en Côte-d'Or. Sur la page du thème « Emploi et
      économie », « Salariés selon la sphère de l'économie », comparés à la Côte-d'Or et à la France, avec les
      établissements employeurs de chaque sphère et les salariés de la fonction publique ; une couche « sphère
      présentielle » sur la carte et dans la question « Qui fait l'emploi ? ». Sous le seuil des répartitions
      (20 salariés), rien n'est publié : 421 communes sur 698 ;
    - **procédures collectives** : source S372 (annonces du BODACC, DILA, licence ouverte), réduite dès l'acquisition
      à la date, au type d'annonce, au numéro SIREN et à la nature du jugement, sans aucun nom ni texte. Comptés : les
      jugements d'ouverture de sauvegarde, de redressement et de liquidation judiciaire, l'année du jugement, une seule
      fois (rectificatifs et doublons écartés) ; ni les conversions en liquidation, ni les extensions à une autre
      personne. L'entreprise est rattachée à la commune de son siège par le répertoire SIRENE ; une annonce sans
      numéro, ou d'une entreprise absente du répertoire du département, ne compte que pour le département, qui le
      dit. « Procédures collectives ouvertes » (courbe depuis 2008, avec les liquidations) et « Procédures collectives
      par grand secteur » (cinq ans ; colonnes redressements, liquidations et ensemble, les sauvegardes, rares, ne
      comptant que dans l'ensemble, ce qu'une note dit, pour que le tableau tienne dans sa carte ; détail sous le seuil
      des répartitions non publié : 687 communes sur 698) ; série « procédures collectives » sur l'axe du temps et dans
      « Dans le temps » de « Les entreprises se renouvellent-elles ? ». Une année compte une fois parues ses annonces
      (deux mois après sa fin) ;
    - **« Dans le temps »** : un compte entier s'écrit désormais sans décimale et, sous 2, avec son unité au singulier
      (« 1 procédure en 2025 », et non « 1,0 procédures ») ; la correction vaut aussi pour les établissements des
      petites communes ;
    - **part des micro-entreprises** : pas disponible. Le fichier communal des créations de l'INSEE ne distingue que
      les entrepreneurs individuels (déjà dit dans la courbe des ouvertures, décision 60) ;
    - **valeurs vérifiées** : en Côte-d'Or, 66,4 % des salariés dans la sphère présentielle (64,2 % en France), 71,1 %
      à Dijon Métropole, 79,6 % à Dijon, 55,8 % à Montbard ; 443 procédures ouvertes en 2025 (dont 279 liquidations
      judiciaires), dont 45 sans commune connue ; de 2021 à 2025, 1 764 procédures (1 118 liquidations, 614
      redressements, 32 sauvegardes) ; à Dijon, 140 en 2025 ; à Montbard, une liquidation judiciaire ;
    - **à signaler** : un creux en 2020 et 2021 (219 puis 203 procédures, contre 366 en 2019), dont la cause n'est
      pas vérifiée ici ; environ une annonce d'ouverture sur dix n'a pas de numéro SIREN, chaque année ;
    - **à décider par T** : la lecture de « types de marché » ; les procédures à la commune ou seulement à
      l'intercommunalité (décision 23 et question du lot 12) ; un taux (procédures pour 1 000 établissements), qui
      demanderait de choisir le dénominateur ; les défaillances de la Banque de France au département.

### Vision et architecture d'Atlas (26 nov)

62. Proposition de conception du 26 novembre (`propositions/atlas-conception/00-synthese.md`), en réponse à la
    demande de T du même jour. Rien n'est construit avant la validation de T. Décisions qui l'attendent :
    - **D1** : la nature d'Atlas : un étage public pré-calculé et un atelier authentifié ;
    - **D2** : le moteur de carte : MapLibre GL et tuiles vectorielles PMTiles statiques (ADR-05, ADR-14) ;
    - **D3** : trois espaces (la salle, mes dossiers, sources et méthode) et des capacités transversales, au lieu des
      sept espaces d'`ELEMENTS_1` ;
    - **D4** : la posture « agir » : outiller l'arbitrage sans classer ; enjeux signés, dans l'atelier seulement ;
    - **D5** : des symboles proportionnels pour les seuls effectifs, en exception à « jamais de ronds » ;
    - **D6** : DuckDB pour la chaîne, PostgreSQL et PostGIS pour l'atelier, API en Python (ADR-02) ;
    - **D7** : ProConnect et habilitations au cycle 2 (ADR-08) ;
    - **D8** : les données internes des collectivités à partir du cycle 4, avec un territoire volontaire ;
    - **D9** : construire national, publier département par département ;
    - **D10** : l'ordre des cycles (dossier 7, section 7.8) ;
    - **D11** : les noms des documents de référence, et « Atlas » pour le produit comme pour le système de design ;
    - **D12** : committer par chantier le travail fait depuis le 18 novembre à 10 h 44 (le dépôt existe : 80 commits
      du 5 au 18 novembre ; la proposition disait à tort qu'il n'existait pas), et choisir un dépôt distant privé
      pour la sauvegarde.

    À signaler : le cahier de T reçu s'arrête au milieu de la section 23, et `ELEMENTS_1` au début de la section 5.2.

### Conception, version 2 (28 nov)

63. Version 2 de la conception (`propositions/atlas-conception/v2/00-synthese.md`), en réponse au prompt du 26 novembre,
    revue le 2 décembre après la relecture adverse. Rien n'est branché sur le site ; ni registre, ni seuil, ni règle
    n'a changé. Les 49 décisions qui attendent T sont rangées dans `v2/decisions-ordonnees.md` (V2-40 à V2-49
    ajoutées le 2 décembre par le périmètre fonctionnel, `v2/perimetre-fonctionnel.md`, section 12) :
    - **bloquantes maintenant** (elles arrêtent une tâche du cycle 0 bis) : V2-01 (dépôt distant ; sauvegarde locale faite le 2 décembre ; copie du code hors du poste sur GitHub, dépôt public `Luello/Atlas`, dès la connexion de T à GitHub ; les données, hors du dépôt, restent sans copie hors du poste), V2-02 (confiance au
      dépôt dans Claude Desktop), V2-03 (garde-fous), V2-04 (seuil de taille des fichiers), V2-05 (points signalés :
      public ou atelier), V2-06 (tableau de bord en cadrans), V2-21 (légende fausse des carreaux Filosofi), V2-24
      (version de MapLibre), V2-19 (découpe d'`ATTENTES.md`, lignes périmées de `CLAUDE.md`), V2-13 (séances avec de
      vrais utilisateurs), V2-27 (sens de « incertain »), V2-23 (données sous ODbL), V2-32 (entrée des 88 couches sans
      question), V2-33 (contrat commun des objets, établissements), V2-31 (sens de « déclaré »), V2-29 (choix
      d'interface de la spécification), V2-30 (raccourcis d'un caractère), V2-36 (champ des intentions), V2-41
      (quatre types de relations manquants), V2-42 (place des jauges de situation) ;
    - **avant l'ouverture publique** : V2-07 (porteur), V2-08 (presse locale, B4), V2-09 (nuances politiques), V2-10
      (libellés des thèmes : ceux du registre ou plus courts), V2-28 (nom d'un élu sur la fiche d'institution), V2-34
      (frise au cycle 1), V2-35 (entrée des finances), V2-37 (lentille « Compétences »), V2-40 (« Produire » sans
      compte), V2-44 (calendrier de l'échelle nationale), V2-49 (données ouvertes : éditeur, licence, personnes),
      V2-43 (« ce qui a changé » : trois fonctions, trois cycles), V2-47 (ce qu'on ne sait pas, au-delà des
      valeurs), V2-45 (contacts des institutions) ;
    - **avant l'atelier** : V2-11 (hébergement, D5), V2-12 (entrée des élus), V2-46 (liste de suivi sans compte) ;
    - **différées** : V2-14 à V2-18, V2-20, V2-22, V2-25, V2-26, V2-38 (deux champs du registre des indicateurs),
      V2-39 (réglages des méthodes d'analyse), V2-48 (leviers : place et cycle).

    Tes règles que la version 2 appliquait sans les écrire sont reprises comme invariants, avec leur contrôle
    (`v2/reponses-aux-lacunes.md`, INV1 à INV7 : aucune IA, pas de fonction étrangère, pas de reporting, niveau
    affiché, climat, voisines, coordonnées).

    Arbitrages de Claude, à valider par T : les familles de codes du référentiel commun (HC pour les sources hors
    contrat de l'inventaire, EM et PV pour les écarts et points de la spécification, GF pour les garde-fous, CT pour
    les cas de test, N et F pour les nouveaux essais, INV et AN pour les invariants et les méthodes) ; la numérotation
    des classes à partir de 0 dans la maquette, comme la chaîne et le site.

## 5. Ce qui reste à construire

Le 26 novembre, T a demandé une conception d'ensemble avant toute fonction nouvelle. La proposition
(`propositions/atlas-conception/07-technique-et-feuille-de-route.md`, section 7.8) réordonne cette liste en cycles ;
elle attend la décision 62. D'ici là, la liste ci-dessous reste celle du prototype.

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
   - ~~les finances des intercommunalités (agrégats de l'OFGL pour les groupements à fiscalité propre)~~ (26
     novembre, décision 59 : vues et séries ; pas encore de couche sur la carte) ;
   - les données des quartiers (IRIS) pour les villes découpées ;
   - une couche par source chargée chaque fois qu'elle se rapporte à une commune.
4. **Carte tactique de l'onglet « Territoire »** (décisions 36 et 42, `propositions/carte-tactique.md`, sections 13
   et 14) : ~~lots A (problématiques, objets et liens), B (acteurs sur la carte), C (calendrier), E (rapprochements)~~
   construits le 18 novembre, avec la correction de la chaîne « Économie » ; restent le cadre dans l'adresse, les lots
   D (règles : Géoportail de l'urbanisme, Géorisques, ANCT) et F (secteur et parcelle), le registre des échéances
   légales et d'autres planches. Le 18 novembre au soir, T a demandé une refonte de l'interface (décision 43) :
   ~~maquette cliquable sur Dijon et Montbard~~ (faite le soir même, rejetée par T dans la nuit). ~~Lieux de chaque
   thème sur la carte d'accueil, avec leurs fenêtres~~ (18 novembre dans la nuit, registre à valider, décision 44) ;
   restent les types de l'annuaire non rattachés, les équipements publics (écoles, santé) et les lieux des autres
   sources (friches, risques, projets aidés) posés par thème. ~~Questions de chaque thème, plan sous la commune,
   panneau « L'essentiel », « Acteurs », « Lieux »~~ (19 novembre, registre à valider, décision 45) ; restent des
   lectures pour les autres couches, la base permanente des équipements (BPE) pour la question « Les services du
   quotidien sont-ils proches ? », les bâtiments et le cadastre au palier des rues, et des séances avec des agents.
   ~~Bandeau de situation et infobulles (pistes 1 et 4)~~ (19 novembre au soir, décision 46) ; ~~qui tient la
   compétence (pistes 7 et 8) et fiche ancrée (piste 3)~~ (20 novembre, décisions 47 et 48) ; restent les autres
   pistes du 19 novembre au soir, ~~les comptes des groupements et des départements (OFGL) pour leurs moyens~~ (26
   novembre, décision 59), et les groupements et le contrôle du département dans sa fiche. ~~Fenêtre « Acteurs »~~ (20 novembre, décision 49) ;
   restent les marchés publics comme relations contractuelles (titulaires des marchés des acheteurs du territoire),
   les délégations de service public et concessions (SISPEA pour l'eau), les liens vers Légifrance et la date de
   version des articles, les circuits du département, les délibérations publiées (format SCDL) pour montrer le
   circuit réel à côté du circuit légal, et les sources de `propositions/sources-et-analyses-par-sous-theme.md`.
   ~~Fenêtre liée au thème, acteurs clés, organigramme par échelon, données de l'Urssaf~~ (20 novembre, décision
   50) ; ~~blasons des communes~~ (20 novembre, décision 51 ; logos selon la décision de T) ; ~~inscrits à France
   Travail~~ (21 novembre, décision 52) ; ~~parc des bailleurs sociaux (RPLS)~~ (21 novembre, décision 53) ;
   ~~décès et solde naturel~~ (25 novembre, décision 54) ; ~~migrations résidentielles~~ (25 novembre, décision 56) ;
   ~~taux votés de la fiscalité locale~~ (26 novembre, décision 57) ; ~~comptes des groupements et des départements~~
   (26 novembre, décision 59) ; restent 40 sources de priorité 1 de la note des sources (état de chacune dans sa
   section « État des sources de priorité 1 », décision 58) : six fiches prêtes mais bloquées par une décision de T ou
   un producteur (carte des loyers, dotations, professionnels de santé, MaPrimeRénov', demande de logement social,
   bases d'imposition), des dates SIRENE déjà chargées, et 33 sources sans fiche ; les
   pistes sans source nouvelle ; et des graphiques compacts pour les autres questions.
5. **Tableau de bord complet** : cadrans par famille, « ce qui a changé », « mon suivi ». Sa coloration dépend de la
   décision 3.
6. **« Quoi de neuf depuis une date »** et dossier partagé.
7. **Presse locale**, « ce qui se dit » (lot 10 ; décision 21).
8. ~~**Vie économique des entreprises**~~ (lot 12 ; décision 23) : ~~créations et fermetures~~ (26 novembre, décision
   60) ; ~~types de marché et procédures collectives~~ (26 novembre, décision 61) ; la part des micro-entreprises
   n'est pas disponible à la commune ; restent les défaillances de la Banque de France (au département, à vérifier).
9. **Kits** 3 à 8 : PLU, artificialisation, PLH, PCAET, convention territoriale globale, risques (décision 6).
10. **Obligations et seuils publiés**, après validation du registre (décision 5).
11. **Visages et comptes officiels** des parlementaires (décision 13).
12. **Bâtiments de l'IGN en volume** sur la carte.
13. **Pièces locales** versées pour un premier territoire : arrêtés de délégation, organigramme, budget.
14. **La salle unique**, en neuf étapes utilisables une à une (`propositions/navigation-salle.md`, section 17 ;
    décision 26). Plusieurs points ci-dessus y trouvent leur place : tableau de bord (5), « depuis le… » (6),
    missions et kits (9).

Hors périmètre pour l'instant, par décision de T : la prédiction du climat (projections DRIAS).
