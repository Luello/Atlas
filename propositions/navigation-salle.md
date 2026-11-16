# Navigation : une salle d'analyse construite autour de la carte

Note de conception pour T, rédigée par le prototype le 16 novembre 2026, en réponse à sa demande d'une navigation
innovante et ambitieuse, au croisement de toutes ses attentes, sur une base cartographique. Rien n'est développé. Les
choix qui demandent une décision sont rappelés à la fin.

## 1. Le constat : treize portes, et peu de liens entre les pièces

L'application rassemble beaucoup de choses, mais elle les présente comme une centralisation : chaque ensemble de
données a sa porte.

- **Trois cartes qui se recouvrent** :
  - la carte d'accueil de chaque territoire ;
  - l'espace « Analyser » ;
  - l'explorateur de cartes.
- **Treize entrées** :
  - quatre dans l'en-tête : Territoires, Analyser, Indicateurs, Sources et méthode ;
  - quatre espaces par territoire : Portrait, Thèmes, Comparer, Produire ;
  - cinq onglets dans le panneau de la carte : Profil, Enjeux, Lecture, Acteurs, Lieux.
- **Des données rangées par thème ou par source**, alors que l'agent arrive avec une question : « qui porte la
  mobilité ici ? », « que dire au conseil sur le vieillissement ? ».
- **Peu de liens.** Un élu, un syndicat, un projet aidé ou un monument apparaissent quelque part ; on ne passe pas de
  l'un à l'autre. Seul l'onglet Acteurs relie déjà une politique, ses acteurs et leur périmètre sur la carte.
- **Explorer et produire sont séparés.** Ce qu'on a trouvé en explorant ne nourrit pas le document qu'on prépare.

## 2. Le principe : une seule salle, quatre coordonnées

Il y a un seul lieu de travail : **la salle**. La carte y est toujours présente. On ne change pas de page, on change
l'une des quatre coordonnées de ce que l'on regarde :

| Coordonnée | Ce qu'elle dit | Exemples | Comment on la change |
|---|---|---|---|
| **Lieu** | Où l'on regarde | Côte-d'Or, CC du Montbardois, Montbard, un quartier, le périmètre d'un syndicat | Clic ou zoom sur la carte, fil d'Ariane, barre de commande |
| **Question** | Ce que l'on cherche à savoir | « Qui porte la mobilité ? », « Qui est fragile, et où ? » | Rail des questions, suites proposées, barre de commande |
| **Temps** | Quand | Passé (séries), aujourd'hui, ce qui vient (échéances, projections officielles) | Frise sous la carte |
| **Dossier** | Ce que l'on garde | Chiffres, acteurs, cartes, lieux épinglés | Épingle sur chaque élément |

- **Tout l'état tient dans l'adresse de la page.** Une analyse se partage et se met en favori, et rien n'est stocké
  chez le visiteur.
- **Chaque coordonnée garde les autres.** Changer de lieu garde la question ; changer de question garde le lieu et le
  temps.

C'est ce que fait la carte d'un jeu de grande stratégie comme CK3 : la carte ne sert pas de décor, elle sert à entrer
dans les personnes, les titres, les décisions. Ici, elle fait entrer dans les questions, les acteurs et les
documents.

## 3. L'écran

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│ Côte-d'Or › CC du Montbardois › Montbard     [ Ctrl K  Lieu, acteur, question… ]  ◷ 2024 │
├────┬───────────────────────────────────────────────────────┬─────────────────────────────┤
│ 1  │                                                       │ QUI PORTE LA MOBILITÉ ?     │
│ 2  │                                                       │ Réponse en une phrase       │
│ 3  │                       CARTE                           │ Chiffres clés, marqués      │
│ 4  │          (lentille choisie par la question)           │   selon leur provenance     │
│ 5  │                                                       │ ─ Qui agit                  │
│ 6  │                                                       │ ─ Ce qui vient              │
│ 7  │                                                       │ ─ Pour aller plus loin →    │
│    │  [Valeur | Écart | Évolution | Qui agit | Lieux]      │                             │
│ ★  ├───────────────────────────────────────────────────────┤ Pile : Montbardois › Région │
│    │  Frise : 2013 ─────●──── 2024 ┊ 2030 ─ 2050 ─ 2070    ├─────────────────────────────┤
│    │                                                       │ DOSSIER (3)  [Produire ▸]   │
└────┴───────────────────────────────────────────────────────┴─────────────────────────────┘
```

- **Le fil** (en haut à gauche) : la hiérarchie du lieu, comme on la remonte dans CK3, du comté au royaume. Chaque
  niveau est cliquable.
- **La barre de commande** (Ctrl K ou « / ») : une seule case pour aller à un lieu, un acteur, un élu, une question ou
  une action (« Montbard mobilité », « Comparer Montbard et Châtillon », « Préparer le ROB »).
- **Le rail des questions** (à gauche) : les sept familles, aux touches 1 à 7. Chacune s'ouvre sur ses trois à six
  questions. Ce ne sont pas des couches : ce sont des questions.
- **La carte** (au centre) : la question choisit sa lentille, c'est-à-dire la façon de colorer la carte. On peut en
  changer en bas.
- **La réponse** (à droite) : la réponse à la question pour ce lieu, toujours dans le même ordre :
  1. une phrase écrite par modèle ;
  2. les chiffres clés, avec leur marque de provenance et leur tendance ;
  3. la position parmi les semblables, sans rang ;
  4. **qui agit** ;
  5. **ce qui vient** ;
  6. **pour aller plus loin** : les questions suivantes.
- **La pile** : le chemin de l'enquête (Montbardois, puis Mobilité, puis Région Bourgogne-Franche-Comté), pour revenir
  en arrière comme dans un navigateur.
- **Le dossier** (en bas à droite) : ce qu'on a épinglé, prêt à devenir un document. Il n'apparaît que s'il n'est pas
  vide.
- **★ À regarder** : les quelques points du lieu qui demandent attention (section 10). Ils n'apparaissent qu'après
  décision de T.

**Sur téléphone** : la carte occupe le haut de l'écran et la réponse monte en feuille par le bas. Les questions
passent en pastilles horizontales, et le dossier dans un onglet.

**Par défaut, l'écran ne montre que le fil, la carte et la réponse.** Le reste apparaît quand il sert.

## 4. Les gestes

| Geste | Effet |
|---|---|
| Clic sur un territoire | Change de lieu, garde la question |
| Molette, pincement | Zoom ; le niveau change seul (section 7) |
| Maj + clic sur un territoire | L'ajoute à la comparaison (jusqu'à cinq) |
| Clic sur un nom (élu, syndicat, monument, projet) | Ouvre sa fiche dans le panneau, montre son empreinte sur la carte, l'ajoute à la pile |
| Survol d'un chiffre ou d'un terme | Infobulle : définition, puis méthode, puis source. Les infobulles s'emboîtent et se figent d'une touche, comme dans CK3 |
| Épingle (touche P) | Ajoute l'élément au dossier |
| Échap, ou Retour arrière | Remonte la pile |
| 1 à 7 | Famille de questions |
| L, T | Lieux affichés ou masqués, frise du temps |

## 5. Les questions comme navigation

Une question n'est ni une page ni une couche. C'est **une lentille complète** :

- une coloration de la carte ;
- une réponse dans le panneau ;
- les acteurs qui agissent sur ce sujet ;
- ce qui vient : échéances, projections, données attendues ;
- deux ou trois questions suivantes ;
- le document qu'elle nourrit.

Les questions des familles existent déjà (`contenus/dimensions.yaml`) ; il faut les détailler. Exemples :

| Famille | Question | Lentille | Qui agit | Suites |
|---|---|---|---|---|
| Population | Comment la population vieillit-elle ? | Part des 75 ans ou plus, éventail jusqu'en 2070 | Département, CCAS, CIAS | Qui est isolé ? Préparer l'ABS |
| Cohésion | Qui est fragile, et où ? | Pauvreté, par quartier en ville | CCAS, CAF, maisons du département | Ce que des communes semblables ont financé |
| Services et mobilités | Qui porte la mobilité ? | Qui exerce la compétence, commune par commune | La chaîne de la politique « mobilité » | Comment les habitants se déplacent-ils ? |
| Institutions | Quelles marges de manœuvre ? | Épargne brute par habitant | Exécutif, comptable public | Préparer le ROB |
| Environnement | À quels risques est-on exposé ? | Arrêtés de catastrophe naturelle | Préfecture, syndicats de rivière | Information sur les risques (DICRIM) |

**Les suites sont le cœur de la navigation.** C'est la « redirection » vers d'autres questions, analyses et
capacités : chaque réponse ouvre deux ou trois portes choisies, jamais une liste de tout.

**Le mode expert** garde l'accès aux 43 couches, par la barre de commande (« toutes les couches »), pour qui veut
composer sa carte.

## 6. Les entités reliées

L'application manipule neuf sortes de choses :

1. territoires ;
2. organisations (groupements, services, opérateurs, organisations d'influence) ;
3. personnes (élus) ;
4. politiques publiques ;
5. projets et financements ;
6. lieux ;
7. indicateurs ;
8. sources ;
9. documents (pièces locales, kits).

Chacune a une **fiche** au même gabarit, qui s'ouvre dans le panneau par-dessus la réponse, comme les fenêtres d'un
personnage dans CK3 :

- **ce qu'elle est** : nature, provenance, date ;
- **ses liens** :
  - un syndicat : ses communes membres, ses compétences, son conseil, ses projets ;
  - un élu : ses mandats, ses territoires, sa déclaration HATVP ;
  - un monument : sa protection, sa commune, ses contraintes d'urbanisme ;
- **son empreinte sur la carte** : périmètre, mandats, position (déjà fait pour les acteurs : « Voir sur la carte ») ;
- **où elle apparaît ailleurs** : les rétroliens, par exemple les politiques où ce syndicat est compétent ;
- **l'épingle**.

Le graphe vient de ce qui est déjà chargé : BANATIC, répertoire des élus, annuaire, HATVP, DETR et DSIL,
patrimoine. SIRENE, RNA et les marchés publics l'enrichiront.

**Je déconseille un graphe en réseau** (des points reliés par des traits) : il impressionne mais se lit mal au-delà
de vingt nœuds, et il range mal les rôles. La chaîne des rôles (compétent, décide, met en œuvre, finance, contrôle)
et l'empreinte sur la carte disent la même chose plus clairement.

## 7. Le zoom qui change le sens

Le zoom ne change pas seulement la finesse du dessin. Il change ce que la réponse met en avant :

| Niveau | Ce que la carte montre | Ce que la réponse met en avant |
|---|---|---|
| Département | Les intercommunalités | Les écarts entre intercommunalités, les compétences départementales |
| Intercommunalité | Ses communes | Qui exerce quoi, les écarts entre communes membres, le conseil communautaire |
| Commune | Ses quartiers (villes découpées), ses lieux | Les services, les élus, les lieux, la position parmi les semblables |
| Quartier | Les IRIS | Revenus, âges, logement ; ce que la commune y fait |

La question reste la même ; sa réponse s'adapte à l'échelle. « Qui porte la mobilité ? » montre au département la
mosaïque des autorités organisatrices, et à la commune la chaîne complète.

## 8. Les lentilles de la carte

Une lentille dit comment la carte est colorée. La question propose la sienne, et on peut en changer :

- **Valeur** : la valeur de l'indicateur (aplats, une rampe par famille) ;
- **Écart** : l'écart au département ou aux semblables, en rampe divergente ;
- **Évolution** : la tendance sur la période, à partir des séries publiées ;
- **Qui agit** : la carte de la compétence, chaque commune colorée par le groupement qui l'exerce. La mosaïque des
  syndicats à la carte devient visible, et je ne connais pas d'outil public qui la montre politique par politique ;
- **Semblables** : le groupe de comparaison du lieu, cerné ;
- **Lieux** : patrimoine, et plus tard équipements ;
- **Nuance** : la nuance politique attribuée, comme contexte seulement, jamais croisée avec une autre lentille.

**Quand une réponse n'est pas spatiale** (finances d'une commune, organigramme d'un conseil), la carte se met en
retrait : elle se réduit, s'estompe et ne garde que le lieu cerné, au lieu de forcer un aplat sans intérêt.

## 9. Le temps

- **Une frise unique sous la carte**, avec trois zones :
  - **le passé** : les séries, et la carte de l'année choisie quand la couche en a plusieurs ;
  - **aujourd'hui** ;
  - **ce qui vient** :
    - les projections officielles, toujours en éventail ;
    - les échéances réglementaires, après validation du registre ;
    - la prochaine diffusion attendue d'une source.
- **« Depuis le… »** : une date dans l'adresse fait ressortir ce qui a été publié ou a changé depuis. C'est la
  veille, sans rien mémoriser chez le visiteur.
- **Comparer deux dates** : un rideau qui glisse sur la carte, avec une année à gauche et une autre à droite.

## 10. À regarder

Quelques points du lieu qui demandent attention, comme les alertes en haut de l'écran de CK3. Jamais plus de cinq :

- une échéance proche (ROB, ABS) ;
- une tendance qui s'inverse ;
- un indicateur qui sort de la moitié centrale de ses semblables ;
- une donnée publiée depuis la date choisie.

Cela suppose l'affichage public des points d'attention et leurs seuils : **décision de T**.

## 11. Le dossier, de l'exploration au document

- On épingle en chemin : un chiffre, une carte (l'état de la salle), un acteur, un lieu, un projet.
- Le dossier se range par question.
- **« Produire »** en tire :
  - une note avant une réunion ;
  - un kit (ABS, ROB, subvention), avec les éléments épinglés déjà cochés ;
  - un export Word ou une impression.
- **« Présenter »** déroule les cartes épinglées en plein écran, l'une après l'autre, chacune avec sa phrase et sa
  source. L'agent montre aux élus exactement ce qu'il a regardé, pas une capture d'écran.
- Le dossier tient dans l'adresse. Au-delà d'une douzaine d'éléments, l'adresse devient trop longue : on peut
  enregistrer le dossier dans un fichier sur son poste, puis le rouvrir en le déposant sur la page. Le service ne
  garde rien.

## 12. Les missions : « Je prépare… »

Une deuxième porte d'entrée, à côté de la recherche d'un lieu. L'agent choisit ce qu'il prépare :

- un conseil municipal ou communautaire ;
- le rapport d'orientation budgétaire ;
- l'analyse des besoins sociaux ;
- un diagnostic de PLU ;
- une demande de subvention ;
- une rencontre avec un acteur.

Une mission propose :

- un parcours de questions dans le rail, marquées « vue » au fur et à mesure ;
- un dossier qui se remplit en chemin ;
- un document à la fin.

C'est une suite de questions qu'on peut quitter à tout moment, pas un tunnel. Les kits actuels deviennent la dernière
étape des missions.

## 13. Ce qui se fond, ce qui reste

| Aujourd'hui | Demain |
|---|---|
| Carte d'accueil, espace « Analyser », explorateur de cartes | Une seule salle ; « Analyser » devient le mode expert |
| Onglets Profil, Enjeux, Lecture, Acteurs, Lieux | Sections de la réponse et fiches d'entités |
| Espace « Comparer » | Lentille Semblables et Maj + clic |
| Espace « Produire » | Dossier et missions |
| Pages de thème | **Gardées** comme lecture longue : imprimables, accessibles sans carte, trouvables par les moteurs de recherche. La réponse y renvoie (« lire tout le thème ») |
| En-tête à quatre entrées | Marque, barre de commande, méthode |

Les pages statiques restent la base : légères (H2), lisibles sans JavaScript. La salle s'y ajoute et charge ses
données à la demande.

## 14. Ce qu'il faut questionner

- **Trop à la fois.** Une salle qui montre tout redevient un cockpit. Par défaut, elle ne montre que le fil, la
  carte et la réponse ; le reste apparaît quand il sert.
- **La carte n'est pas toujours la bonne forme.** D'où la carte en retrait (section 8), et un équivalent en
  tableau ou en texte pour chaque lentille (accessibilité).
- **Le classement.** Aucun tri par valeur, ni dans les tableaux des lentilles ni dans la barre de commande ; des
  positions (« dans le quart le plus haut »), jamais des rangs.
- **La neutralité.** La lentille Nuance ne se combine avec aucune autre et ne sert à aucune comparaison.
- **Les données manquantes.** Certaines réponses restent incomplètes (opérateurs, marchés, budgets). La réponse le
  dit à sa place, comme l'onglet Acteurs le fait déjà.
- **La vitesse.** Chaque lentille se charge à la demande (environ 25 Ko). Les gestes restent sous 200 ms : les
  garde-fous de l'INP s'étendent à la salle.
- **La longueur de l'adresse**, si le dossier grossit (section 11).

## 15. Inspirations : ce qu'on prend, ce qu'on laisse

| Référence | Ce qu'on prend | Ce qu'on laisse |
|---|---|---|
| CK3, EU4 | Carte hiérarchique, modes de carte, fenêtres de personnages reliées, infobulles emboîtées, alertes en haut, liste de suivi | Graphisme, icônes, vocabulaire, toute logique de jeu |
| Civilization VI | Lentille qui change quand on sélectionne un élément | — |
| Terminal Bloomberg | Un contexte qui suit dans toutes les vues ; des commandes au clavier | La densité, la jargonnerie |
| Linear, Raycast | La barre de commande unique | — |
| Our World in Data | Bascule carte, courbe, tableau sur la même donnée | Le classement des pays |
| Google Maps | Feuille qui monte par le bas sur téléphone, couches en pastilles | — |
| Felt, Google Earth | Visite guidée d'une carte (« Présenter ») | — |
| Wikipédia, Notion | Aperçu au survol, rétroliens | — |

## 16. Un parcours : la mobilité de la CC du Montbardois

1. L'agent tape « mobilité Montbardois ». La salle s'ouvre sur la CC du Montbardois, question « Qui porte la
   mobilité ? ».
2. La réponse dit qu'aucun groupement ne déclare la compétence : la région l'exerce. Au zoom du département, la
   lentille « Qui agit » montre la mosaïque : 14 groupements sont autorités organisatrices, et la région l'est pour
   les 262 autres communes.
3. Un clic sur « Conseil régional » ouvre sa fiche (président, vice-présidents, lien HATVP, contact). La carte cerne
   la région et la pile s'allonge.
4. Retour. Les suites proposent :
   - « Comment les habitants se déplacent-ils ? » (part de la voiture, flux domicile-travail) ;
   - « Ce que des intercommunalités semblables ont financé » (projets DETR et DSIL) ;
   - « Préparer une note pour le conseil ».
5. L'agent épingle trois éléments, ouvre « Produire », obtient une note sourcée, et la présente au conseil avec
   « Présenter ».

## 17. Ordre de construction proposé

Chaque étape est utilisable seule.

| Ordre | Étape | Effort | Dépend de T |
|---|---|---|---|
| 1 | Le rail des questions et la réponse ordonnée, en reprenant les onglets actuels | Moyen | Questions par famille |
| 2 | Les fiches d'entités, la pile et l'empreinte sur la carte | Moyen | Non |
| 3 | La barre de commande (l'index de recherche existe) | Faible | Non |
| 4 | Le dossier dans l'adresse, « Produire » et « Présenter » | Moyen | Non |
| 5 | La lentille « Qui agit » (carte des compétences) | Moyen | Non |
| 6 | La frise du temps et « Depuis le… » | Moyen | Non |
| 7 | Les missions « Je prépare… » | Moyen à élevé | Liste des missions |
| 8 | Fusion des trois cartes ; « Analyser » devient le mode expert | Moyen | Oui |
| 9 | « À regarder » | Faible | Affichage et seuils |

## 18. Questions pour T

1. **Une seule salle.** Fond-on la carte d'accueil, « Analyser », l'explorateur de cartes et « Comparer » en une
   seule salle, les pages de thème restant comme lecture longue ?
2. **Les portes d'entrée.** Par lieu et par mission (« Je prépare… »), ou aussi par métier ? Je déconseille
   l'entrée par métier : elle enferme chacun dans ses questions.
3. **Les missions.** Lesquelles en premier ? Je propose le ROB, un conseil municipal et la rencontre d'un acteur.
4. **Le dossier.** Seulement dans l'adresse, avec sa limite d'une douzaine d'éléments, ou aussi dans un fichier que
   l'agent enregistre sur son poste ?
5. **À regarder.** Lève-t-on le blocage sur l'affichage public des points d'attention et leurs seuils ? Cette
   partie en dépend.
6. **Le graphe en réseau des acteurs** : d'accord pour s'en passer, au profit de la chaîne des rôles et de
   l'empreinte sur la carte ?
7. **La suite.** Une maquette cliquable sur données réelles (Montbard et la CC du Montbardois), avant de
   construire ? Ou directement les étapes 1 à 3 dans la salle existante ?
