# Salle des cartes : un avantage tactique, une lecture approfondie

Demande de T du 19 novembre 2026 au soir :

> Il faut aussi organiser la façon de fournir un avantage tactique et une lecture approfondie aux utilisateurs depuis
> l'interface. Peut-être dépasser le simple panneau latéral et trouver un moyen presque inspiré des jeux de gestion
> historique pour identifier rapidement la situation, les prérogatives et marges de manœuvre de chacun, les acteurs,
> les autres données thématiques intégrées.

Cette note propose des **pistes à discuter**. Rien n'est construit. Le croquis
`propositions/croquis-salle-jeu.html` les pose toutes sur une seule scène, Dijon. Il est produit par
`propositions/croquis_salle_jeu.py` à partir des fichiers publiés du prototype : aucune valeur, aucun nom et aucune
date n'y est inventé.

## Ce que ces jeux font bien

Les jeux de gestion et de grande stratégie historique demandent au joueur de comprendre vite une situation dense :
des centaines de provinces, des acteurs aux pouvoirs différents, des ressources limitées. Leur interface ne cache pas
la complexité. Elle l'ordonne, avec une dizaine de procédés éprouvés :

| Procédé du jeu | Ce qu'il résout | Équivalent proposé ici |
|---|---|---|
| Barre de ressources toujours visible | La situation d'ensemble, sans rien ouvrir | Bandeau de situation (piste 1) |
| Modes de carte (politique, commerce, religion…) | Changer de lecture d'un clic, sur la même carte | Modes de carte (piste 2) |
| Fiche de personnage ou de province | Ce qu'un acteur possède, peut et doit | Fiche d'acteur ancrée (piste 3) |
| Infobulles imbriquées, épinglables | Comprendre un chiffre sans quitter l'écran | Infobulles qui décomposent (piste 4) |
| Liste de suivi (« outliner ») | Garder sous la main ce qu'on surveille | Suivis (piste 5) |
| Journal des événements | Savoir ce qui vient de changer | Journal (piste 6) |
| Coloration par propriétaire | Voir qui tient quoi | Qui tient la compétence (piste 7) |
| Lignes de relations sur la carte | Alliances, vassalités, routes | Liens tracés (piste 9) |
| Décisions avec conditions | Ce qu'on peut faire, à quelles conditions | Leviers (piste 10) |
| Curseur du temps | Comparer avant et après | Dans le temps (piste 11) |
| Brouillard de guerre | Ce qu'on ne voit pas encore | Ce qu'on ne sait pas (piste 12) |

**Ce qu'on ne prend pas** : scores, classements, objectifs à atteindre, couleurs « bon » ou « mauvais », alertes
qui poussent à agir. Les règles du service l'interdisent : aucun classement public des territoires (RG20), montrer
sans conseiller, rien de personnel (RG31).

## Les quatre questions que l'écran doit résoudre en quelques secondes

1. **Quelle est la situation ici ?** Le bandeau (1), puis la question du thème sur la carte.
2. **Qui peut quoi ?** Le mode « qui tient la compétence » (7), puis la fiche de l'acteur (3).
3. **Avec quelles marges ?** Les moyens de la fiche (3), expliqués par les infobulles (4).
4. **Qui d'autre agit, et quand ?** La chaîne d'acteurs (8), les liens (9), le journal (6).

Ces pistes prolongent les décisions du 18 novembre au soir (décision 43) : on garde la carte avec deux fenêtres
ancrées, et un seul mode de carte à la fois. Les cinq fenêtres décidées y trouvent leur place :

| Fenêtre décidée | Où elle va |
|---|---|
| Ici | Bandeau de situation, et « L'essentiel » |
| Qui est dans quoi | Fiche d'acteur, rubrique « Avec qui » ; mode « Liens » |
| Qui fait quoi | Mode « qui tient la compétence » ; fiche, rubrique « Ce qu'elle tient » |
| Pour agir | Leviers, dans la fiche |
| Quand | Journal |

## Les pistes

Pour chaque piste : ce que c'est, les données (déjà publiées, ou à charger d'après `propositions/donnees-par-theme.md`),
et ce qui reste à décider.

### 1. Bandeau de situation

Les sept grands thèmes, aujourd'hui de simples onglets, deviennent sept jauges en haut de la carte. Chaque jauge montre :

- une **mesure clé** et sa valeur ;
- une **bande** : la moitié centrale des communes semblables en gris, la médiane en trait fin, la valeur du territoire
  en trait épais ;
- la **position**, dans la formulation déjà validée : au-dessus, dans ou au-dessous de la moitié centrale.

Un clic ouvre le thème. Le survol donne la phrase complète, les repères (intercommunalité, département) et la source.

À Dijon, par exemple, l'épargne brute vaut 17,4 % des recettes de fonctionnement, au-dessus de la moitié centrale des
116 communes semblables (de 10,9 à 16,2).

- **Données** : publiées (indicateurs et comparaisons des fiches).
- **À décider** : la mesure clé de chaque thème. Le croquis propose : évolution de la population, taux de pauvreté,
  concentration d'emploi, logements vacants, accès aux médecins généralistes, espaces consommés, épargne brute.

### 2. Modes de carte

À gauche de la carte, une colonne de modes. Chacun change la lecture de toute la carte :

| Mode | Ce que la carte montre | Données |
|---|---|---|
| Question (aujourd'hui) | La couche et les lieux de la question du thème | publiées |
| Qui tient la compétence | Chaque commune colorée par la structure qui porte la compétence choisie | publiées (BANATIC, S342) |
| Qui gouverne | Nuance de la liste du maire, assemblée de l'intercommunalité | publiées (S333 à S335) ; familles de nuances à valider |
| Moyens | Épargne brute, désendettement, dépenses d'équipement par habitant | publiées pour les communes ; groupements à charger (OFGL) |
| Liens | Adhésions aux syndicats, navettes domicile-travail | publiées (S342, S314) |
| Dans le temps | Une couche à deux dates, avec un curseur | séries publiées (population, dette, construction) |

- **À décider** : la liste des modes, leur ordre, et si « Qui gouverne » colore par nuance politique (décision du
  15 novembre : familles de nuances à valider).

### 3. Fiche d'acteur ancrée

Un clic sur une commune, un groupement ou un organisme ouvre sa fiche **à côté du lieu**, reliée à lui par un trait.
Elle reste ouverte pendant qu'on déplace la carte. Cinq rubriques :

1. **Ce qu'il tient, ce qu'il a confié** : pour chacune des onze politiques, qui la porte pour ce territoire. À Dijon,
   la commune garde les écoles ; Dijon Métropole porte la mobilité, l'eau, les déchets, l'urbanisme et l'habitat ;
   le département est chef de file de l'action sociale.
2. **Ses moyens** : épargne brute, capacité de désendettement, dette et son évolution, dépenses de fonctionnement et
   d'équipement, aides de l'État reçues, taux qu'il fixe (versement mobilité). Chaque ligne porte sa position.
3. **Qui décide** : l'assemblée et l'exécutif, avec les liens vers les déclarations publiées par la HATVP.
4. **Avec qui** : groupements dont il est membre, avec ses sièges (Dijon : 42 délégués sur 85 au conseil
   métropolitain) ; programmes de l'État (Action cœur de ville, Petites villes de demain, France services).
5. **Qui le contrôle** : préfecture, chambre régionale des comptes, comptable public, avec le fondement juridique.

- **Données** : complètes pour les communes. Pour les groupements, il manque les moyens : comptes des groupements
  (OFGL) et taux d'imposition (REI), à charger. En attendant, la rubrique dit « pas encore disponible » et pourquoi.
- **À décider** : faut-il deux fiches à la fois (comparer Dijon et Dijon Métropole côte à côte) ?

### 4. Infobulles imbriquées

Chaque chiffre s'explique au survol, sans quitter la carte :

- la **définition**, tirée du glossaire ;
- le **calcul** avec les montants (« 217 739 003 € de recettes de fonctionnement, 179 751 499 € de dépenses,
  37 987 504 € d'épargne brute ») ;
- la **position** et le groupe de comparaison ;
- les **repères** (intercommunalité, département) et la **source**.

Un terme souligné dans une bulle ouvre une seconde bulle : « communes semblables » donne le groupe, sa taille et sa
moitié centrale. Une bulle s'épingle d'un clic, pour qu'on puisse la lire et suivre ses termes soulignés.

- **Données** : publiées. Le glossaire n'a pas encore d'entrée « communes semblables » ni « recettes réelles de
  fonctionnement » : à écrire.
- **À décider** : le geste pour épingler (clic, ou attente d'une seconde).

### 5. Suivis

L'agent épingle les territoires, acteurs et lieux qu'il suit. La liste reste dans la fenêtre de droite, avec un
chiffre de rappel par élément, et ramène la carte dessus d'un clic. Elle est gardée dans le navigateur de l'agent :
rien n'est envoyé, rien n'est partagé.

- **À décider** : le chiffre de rappel (population et évolution dans le croquis).

### 6. Journal

En bas de l'écran, une ligne repliée : ce qui vient de se passer, daté, le plus récent d'abord. À Dijon :

- les marchés notifiés ;
- les débuts de mandat ;
- un nouveau taux de versement mobilité ;
- les subventions de l'État aux projets.

Un clic pose l'événement sur la carte et ouvre la fiche de l'acteur concerné. Déplié, le journal se filtre par thème.

- **Données** : datées dans plusieurs sources déjà chargées :
  - marchés (S352) ;
  - subventions (S209) ;
  - élus (S301 à S305, date de début de mandat) ;
  - versement mobilité (S354) ;
  - arrêtés de catastrophe naturelle (S116) ;
  - logements commencés (S068).

  Les échéances légales (vote du budget, débat d'orientation budgétaire) demandent un registre avec leur fondement :
  à écrire, à valider par T.
- **À décider** : faut-il montrer les échéances à venir, ou seulement le passé ?

### 7. Qui tient la compétence, sur la carte

C'est le mode le plus parlant du croquis. On choisit une compétence ; chaque commune prend la couleur de la structure
qui la porte. Pour le service public de l'eau potable en Côte-d'Or :

- 45 groupements le portent pour 623 communes ;
- 75 communes le gardent elles-mêmes.

Le morcellement se voit d'un regard, ce qu'aucun tableau ne montre. Survoler une couleur donne le groupement, son
nombre de communes et sa fiche.

- **Données** : publiées (chaînes d'acteurs calculées depuis BANATIC).
- **À décider** : la liste des compétences proposées. Les onze politiques du registre `contenus/politiques.yaml`
  sont un point de départ.

### 8. La chaîne d'acteurs suit le mode de carte

La fenêtre de droite garde les onglets décidés (L'essentiel, Acteurs, Lieux). En mode « qui tient la compétence »,
« Acteurs » montre la chaîne de la politique, rôle par rôle : compétence, décision, financement, action sur le terrain,
contrôle, chacun avec son fondement.

- **Données** : publiées.

### 9. Liens tracés sur la carte (sans croquis)

Quand une fiche est ouverte, des arcs fins relient l'acteur :

- à son siège ;
- aux communes membres ;
- aux structures auxquelles il a confié une compétence.

Une seule famille de liens à la fois, avec sa légende. Les navettes domicile-travail (S314) se tracent de la même façon,
en mode « Liens ».

- **À décider** : le nombre maximal d'arcs avant de regrouper (la carte du 18 novembre a montré la limite).

### 10. Leviers, avec leurs conditions (sans croquis)

Dans la fiche, une rubrique « Pour agir » liste les leviers que le droit donne à cet acteur sur la question en cours.
Pour chacun :

- le fondement ;
- la décision nécessaire ;
- les conditions, avec ce que disent les données du territoire (par exemple : « zone d'activité : compétence de
  l'intercommunalité ; inventaire des zones à charger »).

Comme les décisions d'un jeu, mais sans recommandation.

- **Données** : registre `propositions/leviers-brouillon.yaml`, non publié, **à valider par T**.

### 11. Dans le temps (sans croquis)

Un curseur sous la carte fait défiler les années d'une série (population depuis 1968, dette depuis 2018, logements
commencés). La bande des jauges peut montrer la valeur passée en pointillé.

- **Données** : séries publiées pour une partie des indicateurs.

### 12. Ce qu'on ne sait pas (sans croquis)

Ce qu'on ne sait pas se voit sur la carte, comme dans un jeu. Une commune sans valeur est hachurée, et la légende dit
pourquoi :

- secret statistique ;
- source non chargée ;
- donnée pas encore publiée.

C'est l'application visible des sept états d'une donnée (RG17).

## L'écran proposé

- **En haut** : l'en-tête compact (déjà en place), puis le bandeau de situation.
- **À gauche** : la colonne des modes.
- **Au centre** : la carte, seule sur la page, sans défilement (en place depuis le 19 novembre).
- **À droite** : la fenêtre de la question (L'essentiel, Acteurs, Lieux), avec les suivis en pied.
- **Sur la carte** : la fiche d'acteur, ancrée au lieu cliqué ; les infobulles par-dessus.
- **En bas** : le journal, sur une ligne, dépliable.

Sur un écran de 1000 × 640 pixels, la carte garde aujourd'hui 414 pixels de haut. Le bandeau (60 pixels) et le journal
(40 pixels) la réduiraient à environ 314. Il faudra peut-être replier le bandeau en une ligne sous 700 pixels de haut.

Sur téléphone :

- le bandeau défile horizontalement ;
- les modes passent dans un menu ;
- la fiche s'ouvre en feuille depuis le bas ;
- le journal se lit dans un onglet.

## Ordre proposé

1. **Bandeau et infobulles qui décomposent** : tout est publié, l'apport est immédiat.
2. **Mode « qui tient la compétence »** : BANATIC est chargé, et la carte montre ce qu'aucun autre outil ne montre.
3. **Fiche d'acteur** : complète pour les communes. Charger ensuite les comptes des groupements (OFGL) et le REI pour
   les intercommunalités.
4. **Journal**, à partir des dates déjà publiées.
5. **Liens**, puis **dans le temps**.
6. **Leviers**, une fois le registre validé par T.

## À décider avec T

1. Les pistes à construire, et dans quel ordre.
2. La mesure clé de chaque thème dans le bandeau.
3. La liste des modes de carte, et la place de la nuance politique.
4. La liste des compétences du mode « qui tient la compétence ».
5. Le journal : seulement le passé, ou aussi les échéances légales (registre à écrire).
6. Le registre des leviers (`propositions/leviers-brouillon.yaml`).
7. Faut-il une maquette cliquable de la piste choisie avant de la construire dans le site, ou directement dans la
   salle des cartes comme le 19 novembre ?
