# Carte tactique : pistes pour la refonte, à discuter

Note de travail du 18 novembre 2026 au soir. Elle répond au retour de T sur la carte tactique construite le jour
même :

- l'interface n'est ni agréable ni claire à utiliser ;
- les liens hiérarchiques (la ville dans la métropole) ne se lisent pas ;
- la segmentation en registres n'est pas lisible du tout ;
- la carte doit servir de base, et le reste être agencé dans des fenêtres qui font comprendre les agencements entre
  acteurs.

T demande de s'accorder, avant de reconstruire, sur quatre points :

- ce qui doit être montré ;
- les affichages ;
- les onglets ;
- la façon d'interfacer les moyens et les modalités d'action.

L'utilisateur ne doit jamais arriver sur une interface incompréhensible.

**Rien n'est reconstruit dans le site.** La note rassemble des idées, les range et dit ce que je recommande. T a
tranché les onze décisions le soir même (section 13). La maquette cliquable qui en découle est décrite à la
section 14. Les croquis sont
dans `propositions/croquis-carte-tactique.html`. Ils utilisent le vrai fond de carte et des données réellement
publiées pour Dijon et Dijon Métropole. Les textes de droit des croquis sont illustratifs et restent à vérifier.

## En bref

Ma recommandation tient en sept points :

1. **L'arrivée est calme.** On voit :
   - le territoire et sa place (Dijon dans Dijon Métropole, dans la Côte-d'Or) ;
   - une phrase sur le territoire ;
   - quatre portes : « Qui fait quoi ici ? », les deux sujets, « Ce qui arrive ».

   Rien d'autre.
2. **La carte occupe tout l'écran.** Deux fenêtres au plus s'ouvrent dessus. Chacune a pour titre une question.
3. **Les six registres cochables disparaissent.** À leur place, cinq fenêtres, ouvertes depuis une barre :
   - Ici ;
   - Qui est dans quoi ;
   - Qui fait quoi ;
   - Pour agir ;
   - Quand.
4. **La carte change de mode avec la fenêtre ouverte**, un mode à la fois, avec une légende d'une ligne.
5. **La hiérarchie est toujours visible**, de trois façons :
   - un fil complet, de l'État à la commune ;
   - des contours emboîtés sur la carte ;
   - une fenêtre qui dit ce que la commune a confié à la métropole et aux syndicats.
6. **Les acteurs se lisent dans un tableau** croisant les niveaux et les rôles. Désigner un acteur montre son
   périmètre sur la carte, pas seulement son siège.
7. **Les moyens et les modalités d'action passent par des fiches « levier »**, chacune avec :
   - qui peut ;
   - par quelle décision ;
   - dans quel cadre ;
   - avec quel argent ;
   - en combien d'étapes ;
   - où cela s'est fait près d'ici.

   Il faut pour cela un registre des leviers, que T devra valider.

Les décisions à prendre ensemble sont à la section 12.

## 1. Pourquoi l'écran actuel ne marche pas

| Défaut | Ce qu'on voit à Dijon | Pourquoi c'est un problème |
|---|---|---|
| **Tout arrive en même temps** | Neuf zones à l'arrivée : problématique, échelle, registres, légende, zoom, question, panneau à trois onglets, frise, fil d'enquête | On ne sait pas par où commencer, ni ce qui est principal |
| **Des sigles fabriqués** | CCIC, AFTD, DBTC, AEME, SMSD… | Ce sont des monogrammes calculés, que personne ne connaît ; il faut survoler chaque pastille pour savoir de qui il s'agit |
| **Trois codes visuels superposés** | La forme dit la famille, l'anneau dit le rôle, et des pictogrammes s'ajoutent pour les lieux | La légende fait une vingtaine de lignes ; personne ne la retient |
| **Le siège n'explique rien** | Sur la planche « économie » de Dijon, 24 pièces sur 25 ont leur siège dans la ville et s'y entassent | Le siège ne dit ni où l'acteur agit, ni pour qui ; à Dijon, il ne dit rien du tout |
| **La hiérarchie est cachée** | « Dijon membre de Dijon Métropole » est une ligne au fond d'une liste | On ne voit ni l'emboîtement, ni ce que la commune a confié à la métropole |
| **Les registres mélangent deux choses** | « Les règles » est à la fois une catégorie de contenu et un filtre de carte | Les règles ne sont pas cartographiées : cocher le registre ne change presque rien sur la carte |
| **Des acteurs discutables** | « Conseil des géomètres experts » ou « Enlèvement et gardiennage services » sont comptés comme acteurs du développement économique | Le critère est leur code d'activité. Il n'est pas lisible, et il noie les institutions |
| **Des phrases creuses** | « Exerce 2 compétences de cette politique » | La phrase ne dit pas lesquelles ; il faut ouvrir la fiche |
| **Un réseau illisible** | Graphe biparti coupé, dans un panneau de 380 pixels | Un schéma relationnel a besoin de place et d'un point de départ |
| **Aucun mode d'emploi** | Rien ne dit ce qu'on peut faire, ni dans quel ordre | L'agent doit tout deviner |

## 2. Les principes de lecture

Proposés en neuf points, rediscutés avec T le 18 novembre au soir, puis validés en sept. T a écarté deux des
principes proposés :

- « la sobriété » donnait trop peu d'information ;
- « le rangement » cloisonnait trop : le détail réservé aux fiches, des noms plutôt que des sigles et des emblèmes.

1. **La carte est le socle.** Elle n'est jamais couverte à plus d'un tiers, et elle reste manipulable quand une
   fenêtre est ouverte.
2. **Un écran, une question.** La barre du haut se lit comme une phrase d'état, par exemple « Dijon · Accueillir une
   activité économique · Qui fait quoi », avec « Revenir au début ».
3. **Dense, mais ordonné.** L'arrivée est calme ; les vues de travail sont aussi riches que nécessaire. On proscrit
   le désordre, pas la quantité :
   - des groupes nommés ;
   - un ordre stable ;
   - une hiérarchie typographique.

   On ne regroupe que ce qui se superpose.
4. **Tout se lit ensemble.**
   - L'essentiel s'affiche directement : étiquettes, chiffres clés, lecture du survol sur le côté.
   - La fiche n'apporte que l'approfondissement et la source.
   - Les liens se voient sur la carte comme dans le schéma.
5. **Des institutions identifiables.**
   - Chaque institution garde son emblème : la forme dit sa famille.
   - Elle garde aussi son sigle officiel quand il existe (CCI, DRFIP, SITNA) ; jamais un sigle fabriqué.
   - Sans sigle officiel, on écrit un nom court (« Région », « Préfecture »).
6. **Tout reste relié.** Désigner un nom l'allume partout : carte, schéma, liste. C'est l'exigence de T du
   18 novembre.
7. **On montre ce que disent le droit et les données, jamais ce qu'il faudrait faire.** La plateforme rapproche,
   l'agent conclut.

## 3. Ce qui doit être montré

### 3.1 Quatre profondeurs

| Profondeur | Ce qu'on voit | Où |
|---|---|---|
| **L'arrivée** | Le nom, la place dans la hiérarchie, la carte, une phrase, quatre portes | Carte et une carte d'accueil |
| **Une question ouverte** | La réponse en une phrase, la carte dans le mode de la question, un schéma | Carte et une fenêtre |
| **Une fiche** | Un acteur, un lieu, un levier ou une échéance, avec tout ce qui y est relié | Deuxième fenêtre |
| **La source** | Le texte de loi, le jeu de données, la date | Lien ou repli dans la fiche |

### 3.2 Les familles de contenu, et où elles vont

| Contenu | Carte | Fenêtre | Fiche |
|---|---|---|---|
| Repères du territoire (emplois, établissements, foncier consommé) | Mode de carte quand c'est localisé | « Ici » | — |
| Emboîtement (commune, métropole, syndicats, département, région) | Contours emboîtés, périmètres des syndicats | « Qui est dans quoi » | Fiche du groupement |
| Acteurs et rôles pour un sujet | Périmètre de l'acteur désigné | « Qui fait quoi » | Fiche de l'acteur |
| Contrôles (préfecture, chambre régionale des comptes, comptable public) | — | « Qui est dans quoi » (colonne « Qui contrôle ») | Fiche de l'acteur |
| Règles (compétences, documents d'urbanisme, risques) | Zonages et risques, quand ils sont chargés | « Pour agir », partie « Ce qui s'impose » | Fiche de la règle, avec son lien Légifrance |
| Moyens (budgets, dotations, aides, ingénierie) | Projets aidés, zonages qui ouvrent des droits | « Pour agir », partie « Avec quel argent » | Fiche du financement |
| Modalités d'action (régie, marché, convention, délégation, aide, zonage) | — | « Pour agir », partie « Comment » | Fiche levier |
| Projets et marchés | Mode « Projets aidés » | « Quand » | Fiche du projet |
| Calendrier (mandats, conventions, fins de marchés, échéances légales) | — | « Quand » | — |
| Lieux (employeurs, gares, friches, risques, patrimoine) | Selon le mode de carte | — | Fiche du lieu |

### 3.3 Qui compte comme « acteur » ?

C'est la cause principale du désordre. Je propose trois cercles :

1. **Les institutions qui ont un rôle par la loi** : collectivités, groupements, État, chambre régionale des comptes,
   comptable public. Elles sont toujours dans « Qui fait quoi ».
2. **Les organismes qu'une politique désigne** : CCI, chambre des métiers, chambre d'agriculture, France Travail,
   agence régionale de développement, autorité organisatrice. Ils sont dans « Qui fait quoi », sous la ligne
   « Autres organismes ».
3. **Les présences** : établissements et entreprises, même publics. Ce ne sont pas des acteurs de la politique, mais
   des lieux du territoire. Ils sont dans le mode de carte « Employeurs ».

À trancher par T : les entreprises délégataires (Keolis, Effia) appartiennent-elles au cercle 2, en tant
qu'exploitants désignés par contrat ?

## 4. Les liens hiérarchiques : six idées

| N° | Idée | Ce qu'elle montre | Croquis |
|---|---|---|---|
| H1 | **Le fil complet**, toujours en haut : État › Bourgogne-Franche-Comté › Côte-d'Or › Dijon Métropole (23 communes) › Dijon | La place du territoire, en un regard. Chaque niveau est cliquable | Écran d'arrivée |
| H2 | **Les poupées russes sur la carte** : contours emboîtés, de plus en plus épais, nommés au bord. Au dézoom, la commune reste allumée dans sa métropole | L'emboîtement géographique | Écran d'arrivée |
| H3 | **Ce que la commune a confié** : de la commune vers la métropole, puis vers chaque syndicat, avec les compétences transférées (BANATIC) | Ce que la hiérarchie veut dire concrètement : l'eau, le plan local d'urbanisme, la mobilité, le plan climat sont à Dijon Métropole ; le schéma de cohérence territoriale est au syndicat mixte du Scot du Dijonnais | « Qui est dans quoi » |
| H4 | **Le tableau compétences × niveaux** : en lignes les politiques, en colonnes commune, métropole, syndicats, département, région, État | Qui tient quoi, ici, pour toutes les politiques | Variante de « Qui est dans quoi » |
| H5 | **La pile des niveaux** : une carte par niveau, de la commune à la région, avec son exécutif, son assemblée, son budget et ses compétences pour le sujet | Une lecture verticale, comme on remonte les titres dans un jeu de stratégie | — |
| H6 | **Les syndicats comme territoires** : quand on désigne un syndicat, son périmètre réel se dessine sur la carte | Que la commune appartient à plusieurs territoires à la fois | Fiche d'un syndicat |

**Recommandation.** H1 et H2 sont permanents ; H3 est le cœur de la fenêtre « Qui est dans quoi » ; H6 s'applique à
chaque fiche de groupement ; H4 est une variante qu'on peut ajouter ensuite.

## 5. Les agencements entre acteurs : huit schémas

| N° | Schéma | Ce qu'il fait comprendre | Limite |
|---|---|---|---|
| A1 | **Le tableau niveaux × rôles**, pour un sujet : en lignes État, Région, Département, métropole, commune, autres organismes ; en colonnes : compétent, délibère, met en œuvre, finance, contrôle | Tout « qui fait quoi » en un tableau lisible, sans flèches | Peu visuel ; il faut des cases courtes |
| A2 | **La chaîne de décision**, de gauche à droite : la loi fixe le cadre, puis qui est compétent, qui délibère, qui met en œuvre, qui finance, qui contrôle | L'ordre des choses | Le réel n'est pas linéaire ; T a jugé la typologie en rôles faible le 17 novembre |
| A3 | **Le réseau centré** : un acteur au milieu et ses liens directs ; on déplie un cran à la fois (le mode « focus » de Kumu) | Les relations d'un acteur, sans tout le graphe | Ne montre pas l'ensemble |
| A4 | **L'arbre des adhésions** : commune, métropole, syndicats mixtes | Qui est membre de quoi | Seulement les adhésions |
| A5 | **Les flux d'argent** : qui finance qui (dotations de l'État, aides de la région, versement mobilité) | Où passe l'argent | Seulement là où les données existent |
| A6 | **Les périmètres superposés** sur la carte : qui couvre quoi | Que plusieurs acteurs agissent au même endroit | Vite chargé au-delà de quatre périmètres |
| A7 | **La frise des mandats et des conventions** | Qui est en place, et jusqu'à quand | Dépend du registre des échéances, à constituer |
| A8 | **Le carnet par rôle** : qui appeler, avec les contacts institutionnels | Le besoin « qui contacter » | Une liste, pas un schéma |

**Écartés** : la grille pouvoir-intérêt et tout score d'influence. Ce sont des jugements, contraires au principe 9
et à la règle de non-classement.

**Recommandation.** A1 est la vue principale de « Qui fait quoi », et chaque nom ouvre sa fiche. A3 s'ouvre depuis
une fiche (« Voir ses liens »). A6 répond, sur la carte, à l'acteur désigné. A5 viendra quand les flux seront
chargés.

## 6. La carte comme socle : huit idées

1. **Un fond calme** :
   - le territoire en aplat clair, les voisins en gris ;
   - les niveaux supérieurs en contours ;
   - peu de noms ;
   - pas de pastilles par défaut.
2. **Des modes de carte, un à la fois**, au lieu des registres cochables. Chaque mode a son titre-question et une
   légende d'une ligne :
   - « Qui est compétent ? » ;
   - « Où sont les grands employeurs ? » ;
   - « Comment est-on desservi ? » ;
   - « Qu'est-ce qui contraint ? » ;
   - « Où sont les friches ? » ;
   - « Qu'a-t-on financé ? » ;
   - « Quels droits ouvre le lieu ? ».

   C'est le principe des jeux de grande stratégie : on change de carte, on n'empile pas les couches.
3. **Le mode suit la fenêtre.** Ouvrir « Qui fait quoi » met la carte en « Qui est compétent ? ». On peut changer de
   mode à la main. Victoria 3 lie ainsi ses modes de carte à ses panneaux.
4. **Les sièges regroupés** : un seul repère par lieu, avec le nombre (« Dijon · 24 sièges »), qui se déplie en liste
   au clic.
5. **Le survol croisé** : survoler un nom dans une fenêtre allume son lieu ou son périmètre sur la carte, et
   inversement.
6. **Des infobulles emboîtées** : un terme souligné ouvre sa définition, qui ouvre à son tour sa source. Elles se
   figent d'une touche, comme dans Crusader Kings III.
7. **Le zoom change le niveau**, comme T l'a demandé le 15 novembre : département, puis intercommunalité, puis
   commune.
8. **Un acteur désigné, c'est son périmètre** (là où il agit), avec un petit repère pour son siège.

## 7. Agencer l'écran : cinq possibilités

Les cinq sont dessinées dans les croquis.

| N° | Agencement | Pour | Contre |
|---|---|---|---|
| E1 | **Carte et panneau unique** à droite, comme dans Google Maps | Simple et connu ; marche sur téléphone (feuille du bas) | Un seul contenu à la fois ; les schémas larges y sont à l'étroit |
| E2 | **Carte et fenêtres ancrées**, deux au plus, ouvertes depuis une barre : à gauche la question, à droite la fiche | Répond à la demande de T : la carte en socle, des fenêtres pour les agencements ; on compare un schéma et une fiche | Il faut une règle stricte (deux fenêtres, places fixes), sinon on retombe dans le désordre |
| E3 | **Carte et tiroir bas** à onglets, sur toute la largeur | Place pour les tableaux et les frises | La carte perd sa hauteur ; deux zones de lecture |
| E4 | **Écran partagé** : la carte à gauche, le schéma à droite, synchronisés | Montre le mieux l'agencement entre acteurs et territoire | La carte n'est plus le socle, mais une moitié |
| E5 | **Parcours guidé** : quatre ou cinq étapes ; chacune règle la carte et ouvre une fenêtre | Idéal pour une première visite et pour expliquer | Rigide pour un usage quotidien |

**Recommandation.** E2 au quotidien, et E5 pour la première visite et pour « Lire ce sujet pas à pas ». Sur
téléphone, E2 devient E1 : une feuille qui monte du bas, une seule à la fois.

## 8. Onglets et navigation

La page d'un territoire a aujourd'hui quatre onglets : Carte, Thèmes, Comparer, Produire. Le portrait est sous la
carte. Dans la carte, il y a encore des choix de planche, d'échelle et de registres, et trois onglets de panneau.

| N° | Option | Effet |
|---|---|---|
| N1 | **On garde les quatre onglets de page.** Dans « Carte », cinq fenêtres remplacent registres et panneaux | Le plus simple ; le reste du site ne bouge pas |
| N2 | **Des onglets d'intention** : Comprendre, Qui fait quoi, Agir, Anticiper, Produire, chacun sur la même carte | Des mots d'agent ; mais on recrée des portes, ce que la note `navigation-salle.md` critiquait |
| N3 | **Une seule salle**, sans onglets : la carte, la barre des fenêtres et une barre de commande (Ctrl K), comme le proposait la note `navigation-salle.md` | Le plus cohérent à terme ; le plus gros chantier (Thèmes, Comparer et Produire deviennent des fenêtres) |

**Les cinq fenêtres proposées**, qui remplacent les six registres :

| Fenêtre | Question | Contenu | Mode de carte associé |
|---|---|---|---|
| Ici | Qu'y a-t-il ici ? | Les repères chiffrés du sujet | Grands employeurs, ou desserte |
| Qui est dans quoi | À quoi appartient ce territoire, et que lui a-t-il confié ? | Emboîtement, compétences confiées, adhésions, contrôles | Contours et périmètres |
| Qui fait quoi | Qui est compétent, délibère, met en œuvre, finance, contrôle ? | Le tableau niveaux × rôles | Qui est compétent ? |
| Pour agir | Qu'est-ce qui s'impose, avec quoi, et comment ? | Ce qui s'impose, avec quel argent, les leviers | Contraintes, ou droits ouverts |
| Quand | Qu'est-ce qui vient, qu'est-ce qui s'est passé ? | Mandats, projets, marchés, échéances | Projets aidés |

**Le sujet** (aujourd'hui « problématique » ou « planche ») reste un choix en tête : « Accueillir une activité
économique », « Mobilité et desserte », et d'autres à venir. Sans sujet choisi, « Qui fait quoi » montre toutes les
politiques en version courte.

**Recommandation.** N1 maintenant, en gardant la porte ouverte à N3. Il faudra en reparler quand Thèmes et Comparer
seront repensés.

## 9. Interfacer les moyens et les modalités d'action

**Les moyens** sont ce avec quoi on agit :

- l'argent : budget propre, fiscalité, dotations, subventions, programmes ;
- l'ingénierie : agences, CAUE, Banque des territoires, ADEME ;
- le foncier ;
- les droits ouverts par un zonage.

**Les modalités** sont la façon dont on agit, juridiquement :

- régie ;
- marché public ;
- délégation de service public ;
- convention entre collectivités ;
- transfert ou délégation de compétence ;
- société publique locale ;
- régime d'aides ;
- zonage ;
- droit de préemption ;
- contrat avec l'État.

Huit idées :

| N° | Idée | Ce qu'elle apporte |
|---|---|---|
| MA1 | **La fiche levier** : ce que c'est · qui peut, ici · par quelle décision · dans quel cadre · avec quel argent · en combien d'étapes et de temps · où cela s'est fait près d'ici · sources | L'unité de base : une modalité, expliquée pour ce territoire |
| MA2 | **L'entrée par intention** : « accueillir une entreprise », « aménager une zone d'activité », « créer un transport à la demande »… On voit les voies possibles et, pour chacune, qui peut, comment et avec quoi | Part du besoin de l'agent ; aucune voie n'est recommandée, toutes sont montrées |
| MA3 | **Le parcours d'une modalité** : une frise des étapes (délibération, publicité, attribution, contrôle de légalité), avec les délais légaux et l'acteur à chaque étape | Le « comment », concrètement |
| MA4 | **Le guichet des financements**, par financeur (État et préfecture, Région, Département, Europe, Banque des territoires), avec les fenêtres d'appel au calendrier, les projets déjà aidés autour et un lien vers Aides-territoires pour la liste à jour | Les moyens, sans recopier ce qu'Aides-territoires tient déjà |
| MA5 | **Les marges de manœuvre en chiffres** : épargne brute, dépenses par fonction, dette, déjà chargées, sans note ni jugement | Ce dont la collectivité dispose |
| MA6 | **Les droits ouverts par le lieu**, en mode de carte : France Ruralités Revitalisation, opérations de revitalisation de territoire, quartiers prioritaires, zones d'activité | Le moyen qui dépend de l'endroit |
| MA7 | **« Ce que cet acteur peut faire ici »** sur chaque fiche d'acteur : ses leviers | Relie acteurs et moyens |
| MA8 | **Le tableau leviers × acteurs** : qui peut actionner quel levier | Vue d'ensemble pour un sujet |

**Recommandation.** Je recommande MA1, MA3, MA4 et MA7 dans la fenêtre « Pour agir », organisée en trois parties :

- Ce qui s'impose ;
- Avec quel argent ;
- Comment (les leviers).

MA2 peut devenir une porte d'arrivée. MA6 attend le chargement des zonages de l'ANCT.

**Ce que cela demande : un registre des leviers.** Il faut un fichier sourcé, levier par levier :

- l'article qui fonde le levier ;
- qui peut l'utiliser ;
- la décision nécessaire ;
- les étapes et les délais ;
- les financements possibles.

C'est un registre au sens de `CLAUDE.md` : je le rédige, T le valide. Pour commencer, une dizaine de leviers pour
l'économie et huit pour la mobilité.

## 10. La première arrivée : comprendre sans mode d'emploi

1. **Un écran d'arrivée calme.** On y voit le territoire et sa place, une phrase et quatre portes :
   - « Qui fait quoi ici ? » ;
   - « Accueillir une activité économique » ;
   - « Mobilité et desserte » ;
   - « Ce qui arrive ».

   Il n'y a ni pastilles ni légende.
2. **La phrase d'état**, en haut de la carte, par exemple « Vous regardez Dijon · Accueillir une activité économique ·
   Qui fait quoi ». Un bouton « Revenir au début » l'accompagne.
3. **Une visite guidée en quatre étapes**, proposée une fois, puis disponible sur demande :
   1. votre territoire et sa place ;
   2. choisir une question ;
   3. la carte suit le schéma ;
   4. ouvrir une fiche et remonter aux sources.
4. **La légende dans chaque fenêtre**, en une ligne. Il n'y a plus de légende générale.
5. **Un « ? » de lecture** sur chaque fenêtre : comment lire ce tableau, d'où viennent les données. Cette règle est
   déjà posée le 7 novembre.
6. **Des absences qui s'expliquent.** Par exemple : « Aucun projet aidé recensé ici depuis 2018 », avec sa source ;
   ou « Zonages de l'ANCT : à charger ».
7. **Les missions « Je prépare… »** de la note `navigation-salle.md`, comme autre porte d'arrivée.
8. **Un mode simple et un mode complet.** Le mode complet montre tous les modes de carte et tous les acteurs du
   cercle 3.

## 11. La direction visuelle

- **Une palette par usage**, sans mélange :
  - les rôles ont leurs couleurs dans « Qui fait quoi » ;
  - les niveaux (commune, métropole, département, région, État) ont une gamme de bleus dans « Qui est dans quoi » ;
  - chaque mode de carte a sa teinte.
- **Plus de formes d'emblème.** On garde un point pour un siège et des pictogrammes seulement pour les lieux (gare,
  friche, risque).
- **Des noms en minuscules, jamais tronqués au milieu.** Si la place manque, on regroupe.
- **Des fenêtres de l'Atlas** : fond blanc, ombre douce, titre-question en serif, contenu en sans-serif, 360 à 420
  pixels de large, repliables.
- **Le mouvement guide l'œil** : la carte glisse vers le périmètre désigné, la fenêtre s'ouvre depuis la barre. Les
  préférences de mouvement réduit sont respectées.
- **La provenance se lit d'un coup d'œil** : statistique officielle, registre, déclaration, approché. C'est la règle
  du 16 novembre.

## 12. À décider ensemble

| N° | Question | Options | Ma recommandation |
|---|---|---|---|
| D1 | Les principes de la section 2 | Les garder, les amender | Les garder |
| D2 | L'agencement de l'écran | E1 à E5 | E2 au quotidien, E5 pour la première visite |
| D3 | Les onglets de page | N1, N2, N3 | N1 maintenant, N3 à terme |
| D4 | Les fenêtres | Les cinq proposées, ou un autre découpage | Les cinq |
| D5 | Les modes de carte | Un à la fois, liés à la fenêtre ; ou des couches qu'on empile | Un à la fois |
| D6 | Les acteurs sur la carte | Sièges regroupés, périmètres, ou les deux | Les deux : le périmètre de l'acteur désigné, et des sièges regroupés |
| D7 | Qui est « acteur » | Les trois cercles de la section 3.3, et le cas des délégataires | Cercles 1 et 2 dans « Qui fait quoi » ; cercle 3 sur la carte |
| D8 | La hiérarchie | H1 à H6 | H1, H2, H3, H6 |
| D9 | Les moyens et modalités | MA1 à MA8, et le registre des leviers | MA1, MA3, MA4, MA7 ; un registre validé par T |
| D10 | L'arrivée | Écran calme et quatre portes, visite guidée, missions | Écran calme et visite guidée ; missions ensuite |
| D11 | Le premier sujet à refaire complètement | Économie, mobilité | Économie, à Dijon et à Montbard (une ville-centre, une petite ville) |

Une fois ces points tranchés, je propose de faire une maquette cliquable sur Dijon et Montbard, à valider avant de
reconstruire le composant du site.

## 13. Décisions de T (18 novembre au soir)

Prises point par point, après lecture de la note et des croquis.

| N° | Décision |
|---|---|
| D1 | Les principes sont **rediscutés, puis validés en sept** (section 2). « Sobriété » devient « Dense, mais ordonné » ; « Rangement » devient « Tout se lit ensemble ». Les emblèmes et les sigles officiels sont gardés |
| D2 | **Carte et deux fenêtres ancrées** (E2) au quotidien ; parcours guidé (E5) pour la première visite |
| D3 | **On garde les quatre onglets de page** et on refait l'onglet Carte (N1) |
| D4 | **Les cinq fenêtres** : Ici, Qui est dans quoi, Qui fait quoi, Pour agir, Quand |
| D5 | **Un mode de carte à la fois**, lié à la fenêtre ouverte |
| D6 | **Le périmètre de l'acteur désigné et les sièges regroupés** |
| D7 | **Cercles 1 et 2** dans « Qui fait quoi ». Les délégataires n'entrent au cercle 2 que si une source publiée les désigne comme exploitants ; sinon, ce sont des lieux |
| D8 | **Le fil et les contours (H1, H2), ce qui est confié (H3), les périmètres des syndicats (H6)** |
| D9 | **Fiches levier (MA1), parcours (MA3) et guichet des financements (MA4)**, avec un registre des leviers rédigé par le prototype et validé par T |
| D10 | **Arrivée calme et visite guidée** |
| D11 | **Économie d'abord**, à Dijon et à Montbard, puis partout |
| Suite | **Une maquette cliquable** sur données réelles, à valider avant de reconstruire le composant du site |

## 14. La maquette cliquable

La maquette est le fichier `propositions/maquette-carte-tactique-v2.html`. Il s'ouvre seul, dans un navigateur. Il
est produit par `propositions/maquette_carte_tactique_v2.py` à partir du gabarit voisin. Elle couvre le sujet
« Accueillir une activité économique » sur cinq territoires : la Côte-d'Or, Dijon Métropole, Dijon, la CC du
Montbardois et Montbard.

### Ce qui est réel, ce qui ne l'est pas

- **Réel** : le fond de carte, les acteurs, leurs rôles, leurs sièges, leurs périmètres, les lieux, les chiffres et le
  calendrier. Tout est lu dans les fichiers publiés par le prototype (`donnees/sorties/site`).
- **Brouillon** : les leviers et le guichet des financements, dans la fenêtre « Pour agir » (onglet « Comment »). Ils
  viennent de `propositions/leviers-brouillon.yaml`, à vérifier et à faire valider par T. Les liens Légifrance sont
  des recherches sur l'article cité, jamais des identifiants devinés.
- **Pas encore là** :
  - le sujet « Mobilité et desserte » ;
  - les projets aidés placés sur la carte ;
  - les zonages de l'ANCT ;
  - le registre des échéances légales ;
  - le réseau centré sur un acteur.

### Comment elle applique les décisions

| Décision | Dans la maquette |
|---|---|
| Arrivée (D10) | Une fenêtre courte : le nom, ce que la commune a confié à son intercommunalité, un chiffre, quatre portes. La visite guidée en quatre étapes est proposée une fois, à la première ouverture |
| Carte et deux fenêtres (D2) | Une fenêtre à gauche (la question ouverte), une fiche à droite. La carte se recadre dans l'espace libre entre les deux |
| Cinq fenêtres (D4) | Dans la barre du bas ; touches 1 à 5 ; Échap ferme |
| Un mode à la fois (D5) | Chaque fenêtre choisit son mode : Ici montre les employeurs ; Qui est dans quoi, les contours ; Qui fait quoi, qui est compétent ; Pour agir, les risques. Le menu « Carte : … ▾ » en change |
| Périmètre et sièges (D6) | Survoler ou ouvrir un acteur allume son périmètre. Les sièges sont regroupés par commune (« Dijon · 16 sièges ») ; ceux hors champ sont épinglés au bord, avec la direction et la distance |
| Cercles 1 et 2 (D7) | Les établissements recensés par leur seule activité (cercle 3) ne sont pas dans le tableau : ils sont sur la carte, dans « Ici » |
| Hiérarchie (D8) | Le fil (France › … › commune, avec le nombre de communes) ; les boîtes emboîtées et « ce que la commune a confié » ; « à son tour », les syndicats et ce qu'ils exercent ici |
| Leviers (D9) | Fiches levier dépliables (ce que c'est, qui peut ici, par quelle décision, cadre, étapes, près d'ici, fondement) ; le guichet des financements |
| Principes 3 à 5 | Une ligne du tableau qui n'a qu'un acteur l'écrit une fois, en tête ; ses cases disent ce qu'il fait (la phrase publiée, coupée à sa première proposition). Les agences d'un même réseau tiennent en une puce (« France Travail · 3 »). Les sigles sont ceux du nom publié, jamais fabriqués |

L'adresse garde la vue (`#t=commune/21425&f=qui&fiche=…`) : un lien copié rouvre la même vue.

### À regarder en priorité

1. Le tableau « Qui fait quoi » : est-ce que la ligne « une case, une phrase » se lit mieux que des noms répétés ?
2. Le trajet commune → intercommunalité → département, par le fil et par un clic sur la carte.
3. Les fiches levier : la forme, puis le contenu du registre (à valider ligne à ligne).

## 15. Retour de T sur la maquette, et les lieux de chaque thème (18 novembre, dans la nuit)

T rejette la maquette v2 : « très mal interfacé » ; la fenêtre « qui fait quoi » n'est ni claire ni organisée, mêle
les informations et ne s'applique à rien. Elle n'est pas reprise. T demande de revenir à la carte multicouche et
multi-échelle de la veille (la salle des cartes de l'onglet Carte), de partir des grands thèmes et d'approfondir
depuis l'interface, avec des points d'intérêt liés au thème et des fenêtres dédiées ; rien ne doit être proposé au
hasard. Comme les monuments, les acteurs sont posés sur la carte, avec des codes visuels réfléchis.

Ce qui a été construit, dans la salle des cartes :

- **Un registre** (`contenus/acteurs-carte.yaml`, proposition à valider, ATTENTES décision 44) : chaque type de lieu
  a une famille, une forme, un ressort, ses thèmes et sa mission en une phrase. C'est la justification de sa
  présence : la fenêtre la cite, avec sa source.
- **Trois codes visuels, une question chacun** :
  - la forme (silhouette) dit ce qu'est le lieu : mairie, siège, préfecture, guichet, tribunal, usine, ferme,
    entrepôt, école, lieu de soins, gare… ;
  - la couleur du toit dit qui est derrière : collectivités, État, justice, sécurité, protection sociale, emploi,
    chambres et ordres, employeurs privés, publics ou de l'économie sociale et solidaire, transport ; les murs des
    acteurs sont gris clair, ceux des monuments en pierre ;
  - le socle dit jusqu'où il agit : aucun pour la commune, une marche pour plusieurs communes ou l'intercommunalité,
    deux pour l'arrondissement ou le département, trois pour plusieurs départements ou la région.
  Aucun ne classe : la taille d'une maquette ne dit rien, les listes sont alphabétiques.
- **Trois paliers, comme les niveaux de la carte** : de loin, ce qui agit au-delà d'une commune et les établissements
  d'au moins 50 salariés ; à l'échelle des communes, tous les organismes et les établissements d'au moins 10
  salariés ; à l'échelle des rues, tous. Un édifice par case d'écran ; le reste est compté (« +12 ») à côté de
  l'édifice, détaillé par famille au survol, et un clic rapproche la carte de la case. Dense, mais ordonné.
- **La colonne de gauche** donne, sous les couches du thème, ses familles de lieux, à montrer ou cacher, avec leur
  nombre sur le territoire de la page.
- **L'onglet « Lieux du thème »** : la question du thème ; les lieux du territoire par famille ; ceux qui y sont
  compétents sans y être installés (d'après les communes que l'annuaire leur rattache, ou d'après leur ressort) ;
  « pourquoi ces lieux, et pas d'autres » (ce qui est posé, ce qui ne l'est pas, et pourquoi).
- **La fenêtre d'un lieu** : pourquoi il est dans ce thème, et dans quels autres il se lit ; jusqu'où il agit, avec
  son périmètre montré sur la carte ; l'accueil du public (adresse, horaires, téléphone, site, fiche de
  Service-public.fr) ; son rattachement ; pour un employeur, l'établissement, l'entreprise et les marchés publics
  remportés ; pour une gare, sa desserte ; le thème autour du lieu à trois échelles emboîtées (commune,
  intercommunalité, département) ; les lieux du même type au plus près.

Points ouverts : la validation du registre (rattachements, familles, ressorts, paliers d'affichage) ; les 90 types de
l'annuaire encore non rattachés ; les équipements publics et les lieux des autres sources (friches, risques,
projets aidés) à poser par thème ; l'onglet « Acteurs » du panneau, resté en l'état.

## Références consultées

- Paradox, journal de développement de Victoria 3 n° 29 sur l'expérience utilisateur : modes de carte liés aux
  panneaux, infobulles emboîtées, noms qui allument la carte
  ([forum Paradox](https://forum.paradoxplaza.com/forum/developer-diary/victoria-3-dev-diary-29-user-experience.1506484/page-5)).
- Crusader Kings III : moins de modes de carte que l'épisode précédent, liés au zoom
  ([StrategyFront](https://strategyfrontgaming.com/?p=900), [PCGamesN](https://www.pcgamesn.com/crusader-kings-3/review-ck3)).
- Esri, guide de mise en page des applications cartographiques : la carte au centre, des panneaux dimensionnés selon
  leur importance ([ArcGIS](https://developers.arcgis.com/javascript/latest/creating-app-layouts/)).
- Nielsen Norman Group, feuilles du bas : une forme de divulgation progressive, à ne pas empiler
  ([article](https://hn.jakechampion.name/reader/https://www.nngroup.com/articles/bottom-sheet)).
- Salles de crise et « image opérationnelle commune » : la carte remplit l'écran, les panneaux sont ancrés autour,
  les modules spécialisés restent rangés tant qu'on n'en a pas besoin, et on n'affiche que ce qui sert à la vue en
  cours ([SINTEF](https://www.sintef.no/en/publications/publication/1219997/),
  [Knogin](https://knogin.com/developers/psap-common-operating-picture)).
- Kumu, cartographie de systèmes : le mode « focus », qui part d'un élément et déplie ses liens un cran à la fois
  ([documentation](https://docs.kumu.io/disciplines/system-mapping)).
- vie-publique.fr, compétences des collectivités après la loi NOTRe
  ([fiche](https://www.vie-publique.fr/fiches/20112-competences-des-collectivites-territoriales-apres-la-loi-notre-2015)) ;
  collectivites-locales.gouv.fr, coopération entre collectivités
  ([page](https://www.collectivites-locales.gouv.fr/institutions/cooperation-entre-les-collectivites-territoriales-et-leurs-groupements)).
- BANATIC : adhésions aux syndicats mixtes et compétences, mais pas de schéma d'emboîtement tout fait
  ([data.gouv.fr](https://www.data.gouv.fr/datasets/base-nationale-sur-les-intercommunalites/)).
- Aides-territoires : recherche d'aides par structure, territoire et thème, avec des alertes
  ([site](https://aides-territoires.beta.gouv.fr/)).
- Les notes du dépôt : `navigation-salle.md` (la salle, les questions comme navigation, les missions),
  `postes-besoins-fonctions.md` (les besoins des agents) et `carte-tactique.md` (les principes, les quatre
  croisements).
