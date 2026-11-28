# Atlas : conception, version 2 (28 novembre 2026)

Cette version 2 répond à ton prompt du 26 novembre (`../08-prompt-version-2.md`). Elle reprend la version 1
(`../00-synthese.md` à `../07-technique-et-feuille-de-route.md`) et comble les lacunes de la section 3 du prompt. Elle
ajoute les pièces exigées par la section 4 bis.

**Rien n'est branché sur le site.** Ni registre, ni seuil, ni règle n'a changé. Les maquettes sont des pages à part,
sur les données publiées du prototype. Tout ce qui suit est une proposition, à valider par toi. Les arbitrages du
prompt que tu n'as pas modifiés valent accord (A1 à A7, B1 à B3, C1 à C6, D1 à D4, D6, E1 à E7).

## Ce qui change par rapport à la version 1

1. **Les actifs difficiles à reproduire passent en tête** (`defendabilite.md`). L'interface se refait en deux jours
   par un développeur aidé d'une IA. Ce qui ne se refait pas, c'est le temps humain qualifié accumulé :
   - les contrats de sources ;
   - les règles relues par un juriste ;
   - le graphe des acteurs, avec ses liens documentés ;
   - la méthode de comparaison validée ;
   - les versions archivées ;
   - la confiance d'un porteur.

   Conséquences sur l'ordre du travail :
   - l'archivage de chaque version des données commence au cycle 0 bis : l'historique ne se rattrape pas ;
   - les dossiers du juriste, de l'expert et des séances partent dès la première semaine, en parallèle du code ;
   - les tables de référence sont publiées en données ouvertes au cycle 1 ;
   - on n'investit pas dans l'interface au-delà de la parité tant que le porteur n'est pas connu.
2. **Les utilisateurs de l'État entrent dans la conception** (`01-fond.md`, 1.3). Ce sont le sous-préfet, le délégué
   de l'ANCT et les services déconcentrés (U7 à U9). Un parcours P11 s'y ajoute, la fiche « rendez-vous » (H11). Le
   rôle du porteur est décrit : s'il s'agit de l'ANCT, le DSFR devient obligatoire, et l'interface d'Atlas devra s'y
   plier (V2-07).
3. **L'argument des petites communes est nuancé** (`01-fond.md`, 1.5). En Côte-d'Or, 680 communes sur 698 ont moins
   de 3 500 habitants, mais elles ne regroupent que 45 % de la population, contre 30 % en France. Le premier public à
   convaincre est donc l'intercommunalité, qui touche toutes ses communes.
4. **Exports et extrait Word passent au cycle 1** (CA-EXPO). Un export repris dans un dossier de subvention prouve
   l'usage (H14). Le calendrier des échéances et les lentilles Finances et Risques passent au cycle 3. La frise et les
   séries passent au cycle 1 (CA-TEMPS) ; la version 1 les plaçait au cycle 2.
5. **La carte migre question par question**, derrière un interrupteur (`?carte=maplibre`). Chaque question a un
   critère de parité, et l'ancienne carte n'est retirée qu'un cycle plus tard (`03-technique-et-cycles.md`, 3.2). La
   recherche propose MapLibre 6, qui exige WebGL 2 ; le tableau équivalent sert de repli (V2-24).
6. **La chaîne passe des vues par thème aux objets** (3.3), en trois étapes :
   - des objets à contrat commun ;
   - une table des relations bitemporelle : les douze champs de la version 1, plus la date où Atlas apprend la
     relation ;
   - des spécifications d'analyse exécutées par un seul moteur.
7. **Le développement avec Claude a sa méthode** (`developpement-avec-claude.md`, livrable L2) :
   - une tâche tient dans une session ;
   - « terminé » a une définition ;
   - l'état est écrit dans des fichiers, pas dans la conversation ;
   - douze garde-fous sont proposés (GF1 à GF12) ;
   - des mesures de départ sont posées, avec leurs cibles.

   Chaque recommandation est sourcée : documentation, retour d'expérience ou mesure faite ici.
8. **Le chiffrage est fait en sessions**, en tenant compte de l'existant (3.12) :

   | Cycle | Sessions |
   |---|---|
   | Cycle 0 bis | 29,5, détaillées en 33 tâches |
   | Cycle 1 | 35 à 45 |
   | Cycle 2 | 45 à 60 |
   | Cycle 3 | 25 à 35 |
   | Cycle 4 | 20 à 30 |
   | Cycle 5 | 25 à 35 |

   Le chemin critique compte 63,5 sessions, soit 21 à 32 jours de travail. Ces chiffres seront recalés après les cinq
   premières tâches.

## Ce que la mission a trouvé en route

Ces faits ont été vérifiés dans le code ou les données. Ils appellent une décision ou une correction :

- **La légende du calque des carreaux Filosofi est fausse.** L'INSEE impute les petits carreaux ; il ne les regroupe
  pas. Le carroyage 2021 est paru (V2-21).
- **Deux contradictions** entre `ATTENTES.md` et la version 1 :
  - les points signalés sont-ils publics ou réservés à l'atelier (V2-05) ?
  - faut-il un tableau de bord en cadrans (V2-06) ?
- **« Incertain » a deux sens** :
  - pour la version 1, c'est une hypothèse, jamais publiée ;
  - pour le registre du prototype, c'est une ambiguïté du registre, publiée avec ses deux possibilités (V2-27).
- **Les familles de codes se chevauchaient** : H12 désignait à la fois ProConnect et OpenStreetMap, et les codes D
  avaient deux sens. Le référentiel commun fixe maintenant un préfixe par série (« Familles de codes »).
- **La maquette avait des défauts graves**, trouvés par la spécification des éléments et corrigés :
  - les classes étaient décalées d'un rang, si bien que la première paraissait sans donnée ;
  - la fiche d'institution était fausse ;
  - des phrases de lecture étaient cassées ;
  - le tableau des comparés montrait un classement non demandé.

  Le détail est dans `maquettes/LISEZMOI.md`.

## Guide de lecture

| Fichier | Livrable | Ce qu'il contient |
|---|---|---|
| `00-synthese.md` | L1 | Ce fichier |
| `referentiel-commun.md` | L1 | Les codes communs : étages, espaces, dispositions, lentilles, capacités, utilisateurs U1 à U10, parcours P1 à P11, modules, zones, cycles, familles de codes |
| `01-fond.md` | L1 | Chantiers placés dans les cycles, positionnement, utilisateurs de l'État et porteur, plan de validation et protocole de séance, petites communes, modèle de contribution, calendrier des échéances, coût de la maintenance |
| `02-design.md` | L1 | Jetons d'`atlas.css`, trois niveaux de lecture, palettes, grammaire d'objets, décisions 43 à 61 sur la nouvelle carte, grammaire d'interaction vérifiée contre le site, quatre dispositions, première utilisation, étage public, exports, accessibilité, frontière du compte |
| `03-technique-et-cycles.md` | L1 | Mesures, migration de la carte, refonte de la chaîne, recherche, tâches asynchrones, observabilité, déploiement, cache, licence, sécurité, règles contre la dette, chiffrage, feuille de route en deux pistes |
| `carte-imbrication.md` | L1 | Matrices objets × questions et objets × capacités × espaces × cycles ; chaque fonction avec ses données, ses dépendances et ce qu'elle nourrit ; schémas ; chemin critique et orphelins |
| `inventaire-conservation.md` | L1 | Les 104 sources sous contrat, les 126 sources hors contrat (HC01 à HC126), les travaux construits ou en attente, les décisions 1 à 62 : place et état de chacun |
| `decisions-ordonnees.md` | L1 | Les 27 décisions V2-01 à V2-27, rangées en bloquantes maintenant, avant le cycle 1, avant le cycle 2, et différées |
| `matrice-couverture.md` | L1 (4 bis.1) | Chaque exigence d'`ELEMENTS_1`, d'`ELEMENTS_2`, du cahier, d'`ATTENTES.md` et de la version 1, avec où et comment elle est traitée |
| `specification-elements.md` | L1 (4 bis.2) | Les 21 zones et 8 fonctions de la salle, spécifiées jusqu'au bout : données, cinq états, gestes, liens, accessibilité, test |
| `matrice-interets.md` | L1 (4 bis.3) | Les intérêts directs de chaque élément, au moins dix ou une justification |
| `defendabilite.md` | L1 (4 bis.4) | Fonction par fonction : refaisable en deux jours, en semaines, ou actif difficile à reproduire |
| `maquettes/architecture.html` | L1 (4 bis.7) | Le schéma d'architecture navigable : 25 modules, flux, zones de l'écran qu'ils servent |
| `developpement-avec-claude.md` | L2 | La stratégie de développement avec Claude |
| `maquettes/salle.html`, `LISEZMOI.md`, `captures/` | L3 | La salle en Explorer, Diagnostiquer et Acteurs (fiche d'institution, lentille compétences), à 1 440, 1 000 et 375 px, sur données réelles ; ce qui est réel et ce qui est simulé ; les captures et leur bilan |
| `plan-essais.md` | L4 | 51 essais : chaque point « à vérifier », son essai, son critère, son coût |
| `cycle-0-bis.md` | L5 | Le cycle 0 bis en 33 tâches, avec leurs dépendances, leur ordre et le recalage après les cinq premières |
| `recherches/` | 4 bis.6 et faits | Positionnement (30 outils), orchestration de Claude Code (sources citées), vérifications géographiques, identité, hébergement et droit |

**Pour une première lecture** :

1. ce fichier ;
2. `decisions-ordonnees.md` ;
3. la maquette (`maquettes/salle.html`, servie en local, voir `LISEZMOI.md`) ;
4. `cycle-0-bis.md`.

## Les décisions qui t'attendent

| Groupe | Décisions | La plus urgente |
|---|---|---|
| Bloquantes maintenant | V2-01 dépôt distant ; V2-02 confiance au dépôt dans Claude Desktop ; V2-03 garde-fous ; V2-04 seuil de taille des fichiers ; V2-05 points signalés ; V2-06 tableau de bord ; V2-21 Filosofi | V2-01 : tout le travail repose sur un seul disque |
| Avant l'ouverture publique (cycle 1) | V2-07 porteur ; V2-08 presse locale (B4) ; V2-09 nuances politiques ; V2-10 libellés des thèmes ; V2-27 sens de « incertain » | V2-07 : le porteur décide du DSFR |
| Avant l'atelier (cycle 2) | V2-11 hébergement (D5, D5 bis) ; V2-12 entrée des élus ; V2-13 séances avec de vrais utilisateurs | V2-13 : sans séances, H7 et H8 restent des convictions |
| Différées | V2-14 à V2-20, V2-22 à V2-26 | — |

Pour chaque décision, `decisions-ordonnees.md` donne ce qu'elle bloque, ma proposition, les options écartées et ce que
je fais si tu ne réponds pas.

## Ce qui reste ouvert dans la conception

- **Trois fonctions n'ont pas encore de module** dans le schéma d'architecture : le contrat commun des objets, la
  fiche d'objet unique et le moteur d'analyse (`carte-imbrication.md`, section 6). Elles sont décrites dans
  `03-technique-et-cycles.md` (3.3) et dans `cycle-0-bis.md` (T0b-09 à T0b-12). Je les ajouterai au schéma au début du
  cycle 0 bis, avec la tâche T0b-10.
- **Des écarts de la maquette restent ouverts** (EM6 à EM8, EM11 à EM19, EM22 à EM24). Ils sont listés dans
  `specification-elements.md` (6.1) avec la correction attendue. Les trois plus importants sont les fonctions perdues
  sous 768 px, le focus perdu à chaque action et l'adresse incomplète. Ce sont des exigences du cycle 0 bis.
- **L'essai d'orchestration réel** (deux sessions parallèles, O15) n'a pas pu être lancé : l'application refuse de
  démarrer une session tant que tu n'as pas fait confiance au dépôt (V2-02). Les mesures faites ici portent sur les
  sous-agents (`developpement-avec-claude.md`, section 5).

## Ce que tu peux me donner

- Le bouton « Trust repository » de Claude Desktop pour ce dépôt (V2-02), pour lancer l'essai O15.
- L'adresse du dépôt distant (E1 bis, V2-01).
- Ta réponse sur la presse locale (B4, V2-08) et sur l'hébergement (D5, V2-11).
- La suite de ton cahier après la section 23, et celle d'`ELEMENTS_1` après la section 5.2, s'il y en a une.
- Le porteur envisagé, le calendrier, l'équipe et le budget, même approximatifs. Sans eux, le chiffrage reste en
  sessions de travail avec Claude, sans calendrier.
- Des agents ou des élus disponibles pour les séances (V2-13).
