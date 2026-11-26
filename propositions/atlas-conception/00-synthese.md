# Atlas : proposition de conception (26 novembre 2026)

Réponse à ta demande du 26 novembre : `ELEMENTS_1`, `ELEMENTS_2`, le cahier « Conception systémique, architecture
produit et stratégie de développement » et quatre références visuelles. **Rien n'est construit ni modifié dans
l'application** : tu as demandé la proposition avant tout développement. Tout ce qui suit est à valider par toi.

## Ce que j'ai lu, et ce qui m'a manqué

- **Lu** :
  - tes deux documents et le cahier ;
  - les quatre images ;
  - le code de la chaîne et du site ;
  - l'entrepôt, les contrats des 104 sources ;
  - les registres de conception (modules, fonctions, décisions, hypothèses, exigences) ;
  - `ATTENTES.md` et les propositions précédentes (`navigation-salle.md`, `postes-besoins-fonctions.md`,
    `salle-des-cartes-v3.md`).
- **Pas lu** : le projet de conception sur claude.ai, auquel je n'ai pas accès.
- **Incomplets** : ton cahier s'arrête au milieu de la section 23, `ELEMENTS_1` au début de la section 5.2. S'il y a
  une suite (format attendu, sections 24 et plus), envoie-la-moi.

## Ma lecture, en huit positions

1. **La vision prolonge le prototype, mais elle en change la nature.** Carte d'accueil, questions, relations
   sourcées, comparaison aux semblables et transparence des calculs existent déjà. En revanche, comptes, dossiers,
   partage, données internes et calculs à la demande font passer Atlas d'un **site public pré-calculé** à un
   **service en ligne** : serveur, base, exploitation, homologation. C'est la décision la plus lourde, et tes
   documents ne la posent pas (D1).
2. **Deux étages, pour deux publics.**
   - Une **lecture publique**, rapide et sans compte, pour la secrétaire de mairie. 680 des 698 communes de la
     Côte-d'Or ont moins de 3 500 habitants.
   - Un **atelier authentifié** pour l'analyste, le DGS, le financier. On ne sacrifie pas le premier public au
     second.
3. **La carte doit changer de moteur avant tout le reste.** Le rendu SVG actuel tient en quatre composants, dont un
   de 5 841 lignes. Il ne passera ni l'échelle nationale, ni les carreaux, ni les bâtiments ; dès le 6 novembre,
   l'explorateur mettait 3,3 s à s'afficher sur mobile. Je propose MapLibre GL et des tuiles vectorielles PMTiles
   statiques, avec les valeurs séparées des géométries (D2). C'est le chemin critique.
4. **Trois espaces, pas sept.** La salle (carte, questions, objets, analyse), Mes dossiers, Sources et méthode.
   Compétences, comparaison, temps, analyse spatiale et export deviennent des **capacités disponibles partout**.
   Sept espaces recréeraient les « portes » que tu as critiquées le 16 novembre (D3).
5. **« Agir » ne veut pas dire « conseiller ».** Atlas qualifie des faits, montre qui peut agir et avec quels
   moyens, et outille l'arbitrage. Les options, les critères et les poids viennent de l'utilisateur et restent dans
   son dossier. Atlas ne classe jamais les territoires ni les priorités à sa place, ce qui respecte « montrer sans
   conseiller » et l'interdiction des classements publics. Les **enjeux** sont des jugements signés par une personne
   ; les **contraintes** sont des faits documentés ; les **signaux** sont des règles validées par toi (D4).
6. **Le cœur différenciant est le graphe vérifiable** : situation → territoires → populations → institutions
   compétentes → dispositifs et financements → projets, avec une source et une certitude sur chaque lien. Il existe
   en germe (7 familles de relations, 5 degrés de certitude). Je l'avance au **cycle 1** ; ton plan le mettait au
   cycle 3.
7. **Pas de base graphe ni de microservices.**
   - La chaîne garde DuckDB.
   - L'atelier repose sur PostgreSQL avec PostGIS et une seule table des relations, interrogée par des chemins d'au
     plus quatre pas.
   - Une API en Python, dans un monolithe modulaire (D6).
8. **Huit jours de travail ne sont pas committés.** Le dépôt git du prototype existe (80 commits, du 5 au
   18 novembre). En revanche, rien n'est committé depuis le 18 novembre à 10 h 44 : décisions 42 à 62, 44 fichiers
   modifiés et 70 non suivis. Aucun dépôt distant n'existe, donc aucune sauvegarde hors de ce poste. La première
   tâche est de committer ce travail par chantier, ce qui attend ton accord (D12). *Corrigé le 26 novembre : la
   première version disait à tort qu'aucun dépôt n'existait.*

## Les décisions qui t'attendent

| N° | Décision | Ma proposition | Dossier |
|---|---|---|---|
| D1 | La nature d'Atlas | Deux étages : public statique et atelier authentifié | 1, 7 |
| D2 | Le moteur de carte (ADR-05, ADR-14) | MapLibre GL, tuiles PMTiles statiques, fond IGN restylé aux couleurs d'Atlas | 7.3 |
| D3 | L'architecture fonctionnelle | Trois espaces, capacités transversales, dispositions choisies par l'utilisateur | 4.1, 4.2, 4.9 |
| D4 | La posture « Agir » | Outiller l'arbitrage sans classer ; enjeux signés, dans l'atelier seulement | 2.3, 5.4 |
| D5 | Les symboles proportionnels | Une exception à « jamais de ronds » pour les seuls effectifs, car un aplat d'effectifs trompe | 4.5 |
| D6 | Stockage et langage serveur (ADR-02) | DuckDB pour la chaîne, PostgreSQL et PostGIS pour l'atelier, API en Python | 2.7, 7.1 |
| D7 | Identité (ADR-08) | ProConnect et habilitations, au cycle 2 | 7.6 |
| D8 | Données internes | À partir du cycle 4, avec un premier territoire volontaire ; hébergement à faire qualifier | 3.1, 7.6 |
| D9 | Échelle nationale | Construire national (tuiles, référentiel), publier département par département | 4.4, 7.4 |
| D10 | L'ordre des cycles | Fondations, lire et relier, analyser et garder, anticiper, arbitrer, suivre | 7.8 |
| D11 | Les noms | Documents de référence en français (`docs/vision.md`…). « Atlas » nomme aujourd'hui le système de design et désormais le produit : garder les deux, ou renommer l'un ? | 7.7 |
| D12 | Le travail non committé et la sauvegarde | Committer les huit jours de travail en commits par chantier, tests passés ; choisir un dépôt distant privé pour la sauvegarde | 7.7 |

## Ce que je propose de faire une fois la proposition validée

1. Les commits du travail en cours, par chantier, et une sauvegarde distante (D12).
2. **Une maquette de la salle sur MapLibre**, sur Montbard et Dijon avec les vraies données : la même lecture que
   l'onglet Carte actuel, dans un seul composant. Elle prouverait le chemin critique (parité, performances) avant
   tout le reste, selon ta règle « maquette avant site ».
3. Puis les fondations du cycle 0 bis, dans l'ordre du dossier 7.

## Le dossier

| Fichier | Contenu |
|---|---|
| `01-existant-et-documents.md` | Ce qui existe, est partiel, proposé ou à vérifier ; tes documents (convergences, contradictions, angles morts) ; les quatre références |
| `02-modele-de-connaissances.md` | Les objets et leur contrat commun ; enjeu, contrainte, signal ; les relations et leur preuve ; le temps ; acteurs et institutions ; le choix du stockage |
| `03-donnees-et-sources.md` | Neuf étages de données ; les sources une par une ; changements de périmètre, millésimes, secret, traçabilité |
| `04-experience.md` | Quatre modèles de navigation ; l'architecture recommandée ; l'écran ; le zoom sémantique ; les représentations ; le contexte partagé ; la grammaire d'interaction ; les états ; les dispositions |
| `05-analyse-et-rigueur.md` | Le moteur d'opérations et les spécifications d'analyse ; le registre des indicateurs ; neuf capacités ; la rigueur ; les innovations triées |
| `06-parcours.md` | Dix parcours en dix points, et ce qu'ils disent des priorités |
| `07-technique-et-feuille-de-route.md` | Architecture, modules, carte, volumétrie et budgets, composants, sécurité, méthode, documents de référence, cycles et chemin critique |
| `08-prompt-version-2.md` | Le prompt de la version 2 : invariants, lacunes à combler, arbitrages pré-remplis à cocher par T, livrables, ce que T fournit |
