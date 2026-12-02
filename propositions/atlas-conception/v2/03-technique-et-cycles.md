# 3. La technique et les cycles

Ce dossier comble les lacunes « Développement » du prompt v2, sauf la méthode avec Claude, qui a son propre livrable
(`developpement-avec-claude.md`). Le schéma d'architecture navigable est `maquettes/architecture.html` : 25 modules
sur trois étages, chacun avec son état, son code dans le prototype, ce qui lui manque, et les zones de la salle qu'il
sert. La carte d'imbrication (`carte-imbrication.md`) en donne les dépendances, fonction par fonction.

## 3.1 Ce qui existe, mesuré le 28 novembre 2026

| Mesure | Valeur | Source |
|---|---|---|
| Chaîne | 55 modules Python (dont 9 dans `proto/vues/`), 17 977 lignes | `proto/` (relecture adverse, RA-01) |
| Site | 19 158 lignes Svelte et JavaScript, dont `SalleDesCartes.svelte` (5 841), `CarteTactique.svelte` (2 588, sans usage), `FenetreActeurs.svelte` (2 022) | `site/src/` |
| Tests | 516 tests collectés | `pytest --collect-only` |
| Boucle rapide (`taches.py tests-rapides`, sans le marqueur `chaine`) | 44 s | Mesure du 27 novembre |
| Tests de la chaîne (marqueur `chaine`) | 20 min 35 s, poste chargé ; 9 min selon ta mesure, poste libre | Mesure du 27 novembre ; prompt v2 |
| Publication complète | 5 min | Prompt v2 |
| Sortie publiée | 383 Mo, 5 675 fichiers | `donnees/sorties/site/` |
| Sources sous contrat | 104 | `contrats/sources.yaml` |
| Commits | 85 sur `main`, du 5 au 26 novembre ; la version 2 sur la branche `conception-v2` (`b7ab254`, 28 novembre), non fusionnée | `git log` |
| Résumés de contexte | 47 en 21 jours, soit plus de deux par jour de travail | Journaux des séances |

## 3.2 La migration progressive de la carte (D1)

On ne remplace pas la carte d'un coup. Chaque question passe sur MapLibre derrière un **interrupteur**, puis
l'ancienne carte disparaît quand toutes les questions sont passées.

1. **L'interrupteur.** Un paramètre de l'adresse (`?carte=maplibre`) et une liste de questions migrées dans un
   fichier de configuration lu par le site. Une question migrée s'ouvre sur la nouvelle carte. Les autres restent sur
   l'ancienne. Les deux lisent le même contexte (CA-CTX), donc on passe de l'une à l'autre sans perdre le lieu.
2. **Le critère de parité, question par question.** Ce critère est la définition de « terminé » de la tâche de
   migration :
   - mêmes classes, mêmes couleurs, mêmes états (secret hachuré, zéro coloré) ;
   - même phrase de synthèse ;
   - mêmes lieux de la question ;
   - pas de défilement à 1 440, 1 000 et 375 px ;
   - captures de référence comparées avec une tolérance ;
   - budgets de performance de la version 1 (7.4) tenus.
3. **L'ordre.** D'abord `population/ages`, la question déjà maquettée. Puis une question par thème, en commençant par
   celles qui ont des lieux (services, cohésion). Puis les autres. La lentille compétences passe avec la première
   question de chaque thème.
4. **La fin.**
   - Quand les 27 questions sont migrées, l'interrupteur s'inverse : la nouvelle carte devient la carte par défaut.
   - Un cycle plus tard, l'ancienne carte est retirée dans un commit à part (V2-20).
   - Les fonctions de `SalleDesCartes.svelte` qui ne sont pas reprises sont listées avant la suppression, et tu
     valides la liste.

## 3.3 La refonte de la chaîne : des vues par thème vers des objets et des spécifications

Aujourd'hui, `proto/approfondissement.py` produit des **vues par thème**, une par sous-thème, chacune avec sa logique
propre. La version 2 propose trois couches, construites dans cet ordre :

1. **Des objets à contrat commun.**
   - Chaque famille d'objets (territoire, équipement, institution, valeur, relation…) a un schéma JSON, généré depuis
     Python.
   - Les types TypeScript du site en sont générés aussi.
   - Un changement de contrat casse un test des deux côtés.
2. **Une table des relations** (CH-GRAPHE). Elle garde les douze champs de la version 1 (`02`, 2.4) : `de`, `type`,
   `vers`, `territoire`, `debut`, `fin`, `source`, `preuve`, `regle`, `nature`, `certitude`, `version`. Elle y ajoute
   `vu_le`, la date où Atlas a appris la relation.
   - Elle reprend `contenus/reseau.yaml` et les sept familles.
   - Elle est **bitemporelle** : la date de validité du fait, et la date où Atlas l'a appris. On peut ainsi dire « qui
     tenait la compétence en 2024 » et « ce qu'Atlas en savait le 1er mars ».
3. **Des spécifications d'analyse.**
   - Une vue détaillée devient une spécification déclarative : indicateurs, territoires, comparaison, période,
     représentation.
   - Un moteur unique l'exécute. Les vues des décisions 52 à 61 sont réécrites ainsi au cycle 2.

**Ce qui ne change pas** : DuckDB, les contrats de sources, les sept états, la reproductibilité (H1), `proto/fichiers.py`.

**L'archivage des versions commence tout de suite.** Chaque publication reçoit un numéro de version des données et
est gardée, compressée, hors du dépôt. L'historique ne se rattrape pas : ce qui n'est pas archivé aujourd'hui sera
perdu. C'est un actif difficile à reproduire (`defendabilite.md`).

## 3.4 La recherche à l'échelle des millions d'objets (D4)

Volumes à servir (`recherches/verifications-geographiques.md`) :

- 34 875 communes en métropole et dans les DROM (le référentiel en compte 34 969, dont 94 dans les collectivités
  d'outre-mer) ;
- 49 386 IRIS ;
- 51,5 millions de bâtiments ;
- 44,5 millions d'établissements SIRENE, ouverts et fermés.

| Ce qu'on cherche | Étage public | Atelier |
|---|---|---|
| Communes, intercommunalités, départements, régions, IRIS | Index statique, découpé par les deux premières lettres normalisées (accents retirés, « st » vaut « saint »), chargé à la demande. Taille : à mesurer (essai R1), estimée à quelques mégaoctets pour la France. | Idem |
| Institutions, syndicats, élus en fonction | Même index, par département | Recherche plein texte de PostgreSQL |
| Questions, indicateurs | Index du registre, quelques kilooctets | Idem |
| Adresses | Le service de géocodage de la Géoplateforme (BAN), à la demande. Aucune adresse dans l'index. | Idem |
| Équipements, établissements, bâtiments | Pas dans l'index : on les trouve par le lieu (carte, liste du panneau) | Plein texte de PostgreSQL, filtré par territoire |

Aucun moteur de recherche en plus, tant qu'une mesure ne le justifie pas (D4).

## 3.5 Les tâches asynchrones

| Tâche | Où | Mécanisme |
|---|---|---|
| Acquisition et publication | Chaîne | Planification hors ligne (tâche planifiée du poste, puis de l'intégration continue). Une exécution à la fois, un verrou sur l'entrepôt. |
| Exports lourds (Word, diaporama) dans l'atelier | Atelier | Une table de tâches dans PostgreSQL. Un processus de travail la lit. L'utilisateur voit l'état (« en cours », « prêt », « échec, réessayer »). Pas de courtier de messages. |
| Isochrones en série (P1, P2) | Atelier | La même table. Les appels respectent la limite de la Géoplateforme (5 par seconde) ; les résultats sont mis en cache par paramètres. |

## 3.6 L'observabilité

| Étage | Ce qu'on mesure | Comment | Ce qu'on refuse |
|---|---|---|---|
| Chaîne | Sources acquises ou en erreur, vérifications, contrôles H3 et H4, empreintes (H1) | `rapport_acquisition.yaml`, `verification.yaml`, `controles.yaml`, manifeste (existent) | — |
| Étage public | LCP, INP, CLS sur quatre pages de référence ; erreurs de script | Lighthouse en intégration continue (existe pour H2) ; journal des erreurs anonyme | Traceurs publicitaires ; identifiants de visiteur |
| Atelier | Temps de réponse de l'API, erreurs, tâches en échec, accès aux pièces internes | Journaux structurés ; journal des accès aux données internes (exigé par 7.6) | Le contenu des dossiers dans les journaux |

## 3.7 Le déploiement, en recette et en production

- **L'étage public est statique.** La chaîne publie dans un dossier versionné (`/v/<version>/`). Un fichier
  `version.json` dit quelle version est en ligne. Passer en production, c'est changer ce fichier. Revenir en arrière,
  c'est le remettre.
- **La recette** est une copie complète, sur une autre adresse, avec la version candidate. Tu la relis avant chaque
  ouverture d'une question ou d'une source.
- **L'atelier** se déploie en conteneur. Les migrations de la base sont versionnées et testées sur une copie avant la
  production.
- **L'hébergement** attend V2-11.

## 3.8 L'invalidation du cache par version des données

Les fichiers publiés ne changent jamais à une adresse donnée. Une nouvelle version écrit à une nouvelle adresse, et
les fichiers sont servis avec un cache d'un an (immuable). Seul `version.json` a un cache court (une minute). Un
dossier de l'atelier garde la version des données avec laquelle il a été fait. En le rouvrant, Atlas propose de rester
sur cette version ou de passer à la dernière, et montre ce qui a changé (règle 7 du contexte partagé de la version 1).

## 3.9 La licence du code (ADR-10, D6)

EUPL 1.2 (accepté). Les deux licences, EUPL 1.2 et MIT, sont autorisées pour un code public
(`recherches/verifications-identite-hebergement-droit.md`).

Les licences des données restent celles des producteurs. Chaque source a la sienne dans son contrat :

- Licence Ouverte 2.0 pour la plupart ;
- ODbL pour OpenStreetMap et pour quatre sources déjà sous contrat : S002 (les contours des communes, qui feront
  les tuiles du cycle 0 bis, T0b-18), S354 (taux du versement mobilité), S355 (horaires de la SNCF) et S358
  (établissements employeurs). La question de V2-23 se pose donc dès T0b-18 ;
- conditions propres à DVF (V2-22).

## 3.10 La sécurité dès la conception

Une analyse de risques se fait **avant l'atelier** (avant le cycle 2), sur le modèle d'EBIOS Risk Manager en version
légère, avec le porteur.

| Ce qu'on protège | Menace | Parade prévue |
|---|---|---|
| L'exactitude publique (« qui tient la compétence ») | Erreur ou déclaration malveillante publiée | Modération de toute déclaration ; certitude affichée ; une déclaration ne monte jamais la certitude (01-fond, 1.6) |
| Les dossiers d'une collectivité | Lecture par une autre organisation | Sécurité par ligne dans PostgreSQL ; tests qui tentent de lire chez le voisin (7.6 de la version 1) |
| Les comptes | Usurpation | ProConnect ; habilitations validées par un référent (V2-12) ; niveau `eidas1` au moins pour les données internes |
| Les pièces internes (cycle 4) | Fuite | Stockage chiffré, séparé des données publiques ; refus des données sensibles (V2-11) ; journal des accès |
| La chaîne | Fichier source piégé | Fichiers téléchargés dans un dossier à part, lus comme des données ; empreintes verrouillées (existe) |
| L'étage public | Défiguration | Fichiers statiques, signés par empreinte ; déploiement par changement de version |

## 3.11 Les règles contre la dette, vérifiées automatiquement

| Règle | Vérification | État |
|---|---|---|
| Taille des fichiers | Test structurel : seuil et liste d'exceptions décroissante | Seuil à fixer par toi (V2-04) |
| Frontières des modules | Test d'importations : la chaîne n'importe rien du site ; un composant d'affichage n'appelle pas le réseau ; un module de chaîne n'écrit qu'à travers `proto/fichiers.py` | Le dernier point existe (test d'encodage) ; les autres sont à écrire |
| Pas de date en dur | `scripts/verifier_registres.py` | Existe |
| Registres cohérents | Contrôle des registres | Existe |
| Duplication | Détection des blocs copiés, en intégration continue | À installer, avec ton accord (V2-03) |
| Définition de « terminé » | Gabarit de tâche : contrat, tests, vérification, preuve, commit (`developpement-avec-claude.md`, section 2) | Proposée |

## 3.12 Le chiffrage

### L'unité

Le chiffrage se compte en **sessions** : une tâche qui tient dans une session de Claude Code, avec son contrat, ses
tests et sa vérification (`developpement-avec-claude.md`, section 2).

- **Mesuré.** Les 85 commits du prototype se sont faits en douze jours actifs, plus huit jours de travail committé en
  une fois. La taille des tâches était très inégale, et rien n'a été chronométré séparément.
- **Estimé.** Une session dure de deux à quatre heures, ta relecture comprise. Une journée de travail compte deux ou
  trois sessions.
- **Estimé.** La durée calendaire compte deux ou trois sessions par jour ouvré, cinq jours par semaine, plus un tiers
  pour ta relecture, l'attente de tes décisions et les essais. Elle vaut donc sessions ÷ (10 à 15) × 4/3, en
  semaines.

Les chiffres ci-dessous sont des **estimations** (raisonnement), comptées en tenant compte de l'existant. Ils seront
recalés après les cinq premières tâches du cycle 0 bis, sur les durées mesurées (`cycle-0-bis.md`).

### Par cycle

| Cycle | Ce qui existe déjà | Sessions de développement | Travail humain hors développement | Durée calendaire si une seule session à la fois |
|---|---|---|---|---|
| C0b Fondations | Chaîne, contrats, contexte maquetté, 516 tests | 29,5 (33 tâches, détail dans `cycle-0-bis.md` ; la première estimation disait 26) | Juriste : 3 à 5 jours (circuits) ; expert H4 : 1 jour ; ta relecture des 20 communes | 3 à 4 semaines |
| C1 Lire et relier | Questions, lectures, relations, groupes de semblables, fiches | 35 à 45 | Séances H7 et H8 (5 × 45 min) ; relecture de la lentille par le juriste | 3 à 6 semaines |
| C2 Analyser et garder | Kits ABS et ROB, export Word, carreaux, IRIS | 45 à 60 | Raccordement ProConnect (délai extérieur inconnu, H12) ; analyse de risques ; dossier d'homologation | 4 à 8 semaines, plus le délai de ProConnect |
| C3 Anticiper | Points d'attention, anomalies, 11 obligations vérifiées | 25 à 35 | Juriste : 32 obligations (H10) ; toi : les règles des signaux | 2 à 5 semaines |
| C4 Préparer les arbitrages | Dossiers (C2) | 20 à 30 | Le territoire volontaire ; l'hébergement qualifié | 2 à 4 semaines, après les accords |
| C5 Suivre | Tout | 25 à 35 | Le porteur (H13) | Conditionné |

**Le parallélisme.** Il peut réduire ces durées d'un quart à un tiers, mais seulement sur les tâches aux fichiers
disjoints. C'est une estimation, que l'essai O15 mesurera (il attend V2-02). La recherche met en garde contre le parallélisme sur des
tâches liées (`recherches/orchestration-claude-code.md`, recommandation 9).

### Par essai

Le coût de chaque essai est dans `plan-essais.md` (section 9). Il y a 57 essais :

- environ 89 heures de travail de Claude (carte et géographie, recherche, méthode, maquette, faits à vérifier,
  identité) ;
- 10 à 12 jours de juriste (six relectures) ;
- environ 6,5 jours de séances, d'expertise et de préparation.

Les coûts des essais géographiques viennent de `recherches/verifications-geographiques.md` ; les autres sont des
estimations.

## 3.13 La feuille de route revue : les actifs difficiles à reproduire d'abord

L'exigence 4 bis.4 veut que les actifs difficiles à reproduire passent en tête. `defendabilite.md` les classe. La
feuille de route en tire deux pistes qui avancent ensemble dès le cycle 0 bis.

| Piste | C0b | C1 | C2 | C3 | C4 | C5 |
|---|---|---|---|---|---|---|
| **Actifs** (humains, non reproductibles) | Archivage des versions ; dossier pour le juriste (circuits de compétences) ; relecture experte H4 ; protocole de séances ; démarche vers le porteur | Relecture juridique des compétences publiée ; séances H7 et H8 ; questions relues par métier ; tables de référence publiées en données ouvertes | Déclarations des collectivités (B2) ; graphe complet sur la CC du Montbardois | Obligations relues (H10) ; signaux validés | Territoire volontaire | Porteur |
| **Produit** (code) | Contrats, table des relations, contexte, carte MapLibre à parité, captures cartographiques | Lentille compétences, fiche d'objet, recherche, exports avec preuve, Word | Atelier : API, base, ProConnect, dossiers, contributions, analyse spatiale | Calendrier des échéances, journal « ce qui a changé », lentilles Finances et Risques | Préparer : options, critères, scénarios ; données internes | Suivi |

### Le chemin critique, avec des durées estimées

| Étape | Sessions | Ce qu'elle débloque |
|---|---|---|
| 1. Identifiants et contrats d'objets | 3,5 | Tout le reste |
| 2. Table des relations et contexte partagé | 5 | La lentille, la fiche, la synchronisation |
| 3. Carte MapLibre et PMTiles à parité, question par question | 12 | L'ouverture du cycle 1 |
| 4. Fiche d'objet et recherche | 8 | Les parcours 3, 4 et 5 sans quitter la salle |
| 5. API et base de l'atelier | 10 | Tout l'atelier |
| 6. Identité ProConnect | 5, plus le délai extérieur | Les comptes |
| 7. Dossiers | 8 | Garder, Préparer, les kits |
| 8. Moteur d'analyse | 12 | Les spécifications, les décisions 52 à 61 |

Cela fait 65,5 sessions sur le chemin critique, dont 22,5 au cycle 0 bis : les étapes 1 à 3 (20,5), plus les
captures de référence (T0b-06) et l'archivage des versions (T0b-07), dont dépendent les étapes 2 et 3. S'y ajoutent
13 heures d'essais (G1, G2, R2, R3), soit environ quatre sessions. Le total, environ 69,5 sessions, fait 23 à 35
jours de travail à deux ou trois sessions par jour. Il compte une seule session à la fois et exclut le délai de
ProConnect. La première version de ce calcul (63,5 sessions) oubliait T0b-06, T0b-07 et les essais (relecture
adverse, RA-32).

**Les dépendances extérieures** de la version 1 restent :

- ProConnect (H12) ;
- le porteur (H13) ;
- un juriste ;
- l'expert de la Côte-d'Or (H4).

S'y ajoutent :

- les séances avec des utilisateurs (V2-13) ;
- le dépôt distant (V2-01), sans lequel tout le chemin repose sur un seul disque.
