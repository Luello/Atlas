# Salle des cartes, troisième version : une question à la fois

Réponse au retour de T du 19 novembre 2026 sur la carte d'accueil. Note de conception du prototype, à discuter avec T :
les sous-thèmes, leurs lectures et les seuils d'affichage sont des propositions.

## Ce que T a constaté

| Constat de T | Cause dans la version du 18 novembre |
|---|---|
| Chaque section met trop d'éléments sur la carte. | Un grand thème posait tous ses lieux : à Dijon, en Économie, 5 000 établissements employeurs, les mairies, les chambres consulaires… Les 671 mairies entraient dans trois thèmes. |
| Les badges « +N » et les pictogrammes rendent la carte illisible. | Le compteur « +N » montrait la densité au lieu de la résorber : chaque case gardait un édifice et un badge. |
| En zoomant sur une ville, il n'y a pas de niveau inférieur. | Sous la commune, la carte n'avait rien à montrer : ni rue, ni voie ferrée, ni rivière, ni zone d'activité. L'aplat de la commune remplissait tout l'écran d'une seule couleur. |
| L'onglet « Situation » est trop général. | C'était l'état des lieux de la fiche, le même quel que soit le thème choisi : rien ne le reliait à la carte. |
| L'onglet « Couches » étale des statistiques sans les expliquer. | Il listait toutes les couches du thème, avec leurs valeurs, sans dire ce qu'elles signifient ni ce qui ressort. |
| Les onglets « Acteurs » et « Lieux » ne font pas comprendre qui pèse dans le domaine. | « Acteurs » montrait toutes les politiques et tous les élus ; « Lieux » listait jusqu'à 6 642 lieux par famille, sans dire leur rôle. |

## Le principe : une question à la fois

Un grand thème est trop large pour être lu d'un seul regard. Chacun est découpé en trois ou quatre **questions**
(sous-thèmes), celles que posent les agents dans leurs dossiers. Exemple pour l'économie :

1. **Qui fait l'emploi ici ?** Les établissements et les secteurs qui emploient, les zones d'activité.
2. **D'où viennent ceux qui y travaillent ?** Les navettes entre domicile et travail, les gares.
3. **Les entreprises se renouvellent-elles ?** Les créations, le tissu d'entreprises, les chambres consulaires.
4. **Que produit la terre ?** L'agriculture, ses terres et ses organismes.

Une question décide de tout ce qui s'affiche :

- **la carte** : sa couche par défaut, les seuls lieux qui y répondent, et les zones du plan qui la concernent ;
- **« L'essentiel »** : trois à cinq constats sur le territoire, chacun relié à sa couche ;
- **« Acteurs »** : la chaîne de la politique publique concernée (qui a la compétence, qui décide, qui finance et
  combien, qui agit sur le terrain, qui contrôle) ;
- **« Lieux »** : les lieux de la question, rangés selon leur rôle dans la question.

Le registre est dans `contenus/sous-themes.yaml` (proposition à valider par T). Toutes les couches restent disponibles,
repliées sous « Toutes les couches du thème ».

## La carte

### Moins de lieux, choisis par la question

- **Seuls les lieux de la question** sont posés. « Qui fait l'emploi ici ? » montre les grands employeurs et les zones
  d'activité. Elle ne montre ni les mairies, ni les crèches.
- **Des seuils plus stricts** (à valider par T), selon l'échelle :
  - vu de loin, seulement les organismes dont l'action dépasse la commune et les établissements d'au moins 250 salariés ;
  - à l'échelle des communes, les établissements d'au moins 50 salariés ;
  - à l'échelle des rues, ceux d'au moins 10 salariés.

  Une question peut fixer ses propres seuils.
- **Plus de badge « +N ».** Quand deux lieux se disputent une place à l'écran, le moins prioritaire n'est pas dessiné.
  La légende dit combien de lieux sont posés et combien restent à découvrir en approchant. La liste du panneau les donne
  tous.
- **Les mairies** ne sont posées que pour les questions qui en parlent (vie démocratique, services de proximité). La
  mairie de la commune de la page est toujours repérée par son nom.

### Un niveau sous la commune : le plan

Sous 100 m par pixel (l'échelle des communes), un plan apparaît, tiré de la BD TOPO de l'IGN (nouvelle source S356,
Licence Ouverte) :

- **les axes**, hiérarchisés par leur importance dans le réseau :
  - autoroutes et grandes liaisons en trait épais, avec leur numéro (A31, N274, D971) ;
  - routes de liaison en trait moyen ;
  - rues principales en trait fin, nommées à l'échelle des rues ;
- **les voies ferrées et le tramway**, les cours d'eau et plans d'eau nommés (l'Ouche, la Tille, le lac Kir) ;
- **les zones d'activité et d'intérêt de la question** : zones industrielles et commerciales pour l'emploi, hôpitaux
  pour les soins, établissements d'enseignement pour la formation, stations d'épuration pour l'environnement. Elles
  apparaissent en surface hachurée, avec leur nom.

L'aplat s'efface en même temps (opacité 35 % sous 30 m par pixel) : la couleur garde la lecture statistique, le plan
donne les repères. Le plan est découpé en carreaux de 10 km, chargés à la demande. La page reste légère (H2).

## Le panneau : trois onglets au lieu de quatre

### « L'essentiel » (remplace « Situation » et « Couches »)

1. **La question**, en titre.
2. **Trois à cinq constats**, chacun une phrase composée par modèle (RG30) à partir des valeurs publiées :
   - **la valeur ici**, avec celles de l'intercommunalité et du département quand elles sont publiées ;
   - **la position parmi les communes semblables**, avec la formulation déjà validée (au-dessus, dans ou au-dessous de
     la moitié centrale) ;
   - **l'évolution**, quand une série existe ;
   - **une lecture**, quand la définition de l'indicateur la permet sans rien supposer. Exemple : un indicateur de
     concentration d'emploi au-dessus de 100 signifie que la commune offre plus d'emplois qu'elle n'a d'actifs
     occupés ; c'est la définition, pas une opinion.

   Chaque constat porte un bouton « Voir sur la carte ».
3. **Les chiffres de la question** : un tableau à trois échelles (commune, intercommunalité, département), avec leur
   source et leur période.
4. **Ce que montre la carte** : la couche, les lieux et les zones posés pour cette question, en une phrase.

L'état des lieux général de la fiche reste dans la suite de la page, sous la carte. Il n'a plus d'onglet à lui.

### « Acteurs » : qui agit sur cette question, ici

1. **En bref**, pour la politique publique de la question (par exemple « Développement économique »), une ligne par
   rôle :
   - **compétence** : la commune, l'intercommunalité, la région ;
   - **décision** : l'assemblée et l'exécutif ;
   - **financement**, avec les montants des comptes publics ;
   - **action sur le terrain** : opérateurs et services de l'État ;
   - **contrôle** : préfecture, chambre régionale des comptes ;
   - **influence** : représentants d'intérêts déclarés.

   Ce sont les chaînes déjà calculées (`acteurs/communes/<commune>.json`), filtrées sur la politique de la question
   au lieu d'être toutes montrées.
2. **Le détail** de la chaîne, dépliable, avec le périmètre de chaque acteur montré sur la carte.
3. **La gouvernance** (liens entre collectivités, élus) passe dans une sous-vue secondaire. Elle reste ouverte d'office
   pour les questions de la dimension « Institutions ».

### « Lieux » : les lieux de la question, par rôle

- Les lieux sont rangés par **rôle dans la question**, pas par famille administrative. Pour « Qui fait l'emploi ? » :
  « Grands employeurs (250 salariés et plus) », « Employeurs de 50 à 249 salariés », « Zones d'activité »,
  « Accompagnent les entreprises ».
- Dans un rôle, les employeurs sont groupés par tranche d'effectif, puis classés par ordre alphabétique. Aucun
  territoire n'est classé (RG20).
- Pour chaque rôle, un chiffre qui situe : « 41 établissements de 250 salariés et plus à Dijon, sur 112 dans le
  département ».
- La fiche d'un lieu ne change pas, mais « Pourquoi ce lieu » cite la question.

## Ce qui reste à décider avec T

1. Les questions de chaque thème, leurs couches et leurs lieux (`contenus/sous-themes.yaml`).
2. Les seuils d'affichage des employeurs sur la carte (250, 50 et 10 salariés proposés).
3. Les modèles de lecture des constats (par exemple « plus d'emplois que d'actifs occupés »).
4. L'entrée de la BD TOPO comme source (S356), et les catégories de zones retenues pour chaque question.
