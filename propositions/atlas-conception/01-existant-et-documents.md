# 1. L'existant, tes documents et les références visuelles

Ce dossier distingue ce qui **existe** (vérifié dans le code et les données le 26 novembre 2026), ce qui est
**partiel**, ce qui est **proposé sans être construit** et ce qui reste **à vérifier**. Les chiffres viennent du dépôt :
entrepôt, site publié, registres, contrats.

## 1.1 Ce que je n'ai pas pu lire

- **Le projet de conception sur claude.ai** : catalogue du 4 novembre, récits utilisateurs, maquettes. J'en connais
  seulement ce que reprennent les registres du dépôt (`registres/modules.yaml`, `fonctions.yaml`, `decisions.yaml`,
  `hypotheses.yaml`, `exigences.yaml`).
- **La fin de ton cahier des charges** : le texte collé s'arrête au milieu de la section 23.
- **La fin d'`ELEMENTS_1`** : le fichier s'arrête au début de la section 5.2, dans la liste du contexte persistant.

## 1.2 Ce qui existe réellement

| Domaine | Existe | Partiel | Proposé, pas construit |
|---|---|---|---|
| **Chaîne de données** | 104 sources sous contrat, 100 tables brutes. Entrepôt DuckDB de 2,3 Go, 15 Go de fichiers bruts. Chaîne reproductible (H1). | Mises à jour lancées à la main ; le registre des échéances légales n'est pas fait. | Actualisation planifiée (Dagster est prévu en option). |
| **Référentiel géographique** | France entière : 34 969 communes, 1 255 intercommunalités, 36 961 anciens codes dans la table de passage. Millésime 2026, populations recalculées (H3). | IRIS et carreaux de 200 m chargés pour la Côte-d'Or seulement. | Quartiers sous la commune sur la carte (ATTENTES, section 5, point 3). |
| **Valeurs** | Table `valeurs` de 1,56 million de lignes. Chaque ligne porte territoire, indicateur, période, valeur, numérateur, dénominateur, effectif, état (sept états), fiabilité, raisons et source. | Les vues par thème (`proto/vues/*.py`, dont 1 054 lignes pour l'économie) se calculent à la publication à partir des tables brutes, sans contrat commun. | — |
| **Registre des indicateurs** | `indicateurs_v1.yaml` (1 014 lignes, partagé avec la conception) et `indicateurs_prototype.yaml`. | Il manque les règles d'agrégation entre échelles, les conditions de comparabilité et les représentations compatibles. | — |
| **Site** | SvelteKit statique : 5 675 fichiers, 383 Mo, 698 communes, 19 intercommunalités, le département. Pas de serveur ni de compte. | Seul le site du département pilote est publié. | Atelier authentifié (MOD07 et MOD08, cycle 4 du catalogue). |
| **Carte** | Rendu SVG maison, fond projeté en Python, plan BD TOPO découpé en tuiles JSON maison. 158 couches, des lieux par thème, des calques, la lentille « compétences », le bandeau de situation et les infobulles. | **Quatre composants de carte** : `SalleDesCartes` (5 841 lignes), `CarteTactique` (2 588), `EspaceAnalyse` (703), `CarteExplorateur` (283). Ni tuiles vectorielles ni WebGL. | Tuiles vectorielles PMTiles (ADR-05 ouverte) ; fond IGN (ADR-14 ouverte). |
| **Contexte de travail** | Thème, question, couche, lieux et lecture des compétences sont écrits dans l'adresse de la page (`?m=…&q=…&c=…`). | Période, sélection multiple, territoires de comparaison et dossier ne sont pas dans le contexte. | « Salle unique, quatre coordonnées » (`navigation-salle.md`, décision 26). |
| **Questions** | Questions de chaque thème (`contenus/sous-themes.yaml`, décision 45), panneau « L'essentiel / Acteurs / Lieux ». | Des lectures manquent pour une partie des couches. | — |
| **Relations entre acteurs** | `contenus/reseau.yaml` : 7 familles de relations (gouvernance, compétence, hiérarchie, contrôle, argent, contrat, présence) et 5 degrés de certitude (registre, droit, déclaré, déduit, incertain). Chaînes d'acteurs par politique (`contenus/politiques.yaml`) et compétences BANATIC. | Les relations sont calculées à la publication et figées dans des JSON. On ne peut pas les interroger, ni passer d'objet en objet au-delà de la fenêtre « Acteurs ». | Marchés comme relations contractuelles, délégations de service public, délibérations, Légifrance. |
| **Comparaison** | Groupes de 30 territoires semblables (H4 : 99,8 à 100 % des communes), écarts. | Relecture experte des 20 communes pas encore faite. | Comparaison libre de plusieurs territoires sélectionnés sur la carte. |
| **Temps** | Séries et « Dans le temps », axe du temps, projections jusqu'en 2070 (département seulement), sélecteur d'année dans « Lire le territoire ». | Pas de curseur de temps commun à toutes les vues. | Frise sous la carte. |
| **Production** | Kits ABS, ROB, subvention et note de réunion, fiche A4, documents Word générés dans le navigateur. | 2 kits réglementaires sur 8. | Export « prêt à coller » avec source et millésime. |
| **Recherche** | Index statique des territoires. | Pas de recherche d'organisations, d'équipements ou de questions. | Adresses (géocodage, F-TRO-02). |
| **Analyse spatiale** | Rien à la demande. Données prêtes : carreaux de 200 m (S351), IRIS (S325 à S330), flux domicile-travail (S314), accessibilité aux soignants (S096, S315), BD TOPO (S356). | La BPE est chargée en nombres par commune (S085), sans coordonnées. | Distances, isochrones, populations concernées. |
| **Comptes, dossiers, partage** | Rien. | — | MOD07, MOD08 et MOD18 du catalogue. |
| **Données internes des collectivités** | Rien. | — | « Pièces locales » (ATTENTES, section 5, point 13). |

**Ce que les mesures disent déjà.** Le 6 novembre, avec 13 sources, l'explorateur de cartes avait déjà un LCP de
3,3 s sur mobile, contre 1,5 à 1,7 s pour les fiches. Le site a beaucoup grossi depuis. Le rendu SVG d'une carte
entière en un seul bloc est la limite technique la plus nette du prototype.

**Les dettes à solder avant d'ajouter des fonctions** :

- quatre cartes qui se recouvrent et un composant de près de 6 000 lignes ;
- des vues par thème sans contrat de données commun ;
- des relations tenues dans du YAML et du code, qu'on ne peut pas interroger ;
- aucune API, donc aucun calcul à la demande ;
- **huit jours de travail non committés** : le dépôt git existe (80 commits du 5 au 18 novembre), mais rien n'est
  committé depuis le 18 novembre à 10 h 44 (44 fichiers modifiés, 70 non suivis), et aucun dépôt distant ne sert de
  sauvegarde. *Corrigé le 26 novembre : la première version disait à tort qu'aucun dépôt n'existait.*

## 1.3 Tes documents : convergences, apports, contradictions, angles morts

### Ce qui converge avec tes demandes depuis le 7 novembre

La carte comme accueil et comme interface (15 et 16 novembre), le multi-échelle et le multicouche, les éléments
reliés plutôt qu'une centralisation, la question « qui est compétent, qui décide, qui finance, qui contrôle », la
transparence des calculs derrière un « ? », la densité ordonnée. `ELEMENTS_1` et `ELEMENTS_2` systématisent cette
direction. Ils ne la contredisent pas.

### Ce qui est nouveau

- Un **contexte de travail partagé** entre toutes les vues, et une **synchronisation dans les deux sens** :
  graphique → carte autant que carte → graphique.
- Une **analyse spatiale native** : intersections, zones tampons, isochrones, populations concernées.
- Des **fonctions d'action** : décider (options, multicritère, scénarios) et piloter (projets, budgets, objectifs).
- Un **espace personnel et collaboratif** (« Mes travaux »).
- **Trois niveaux de lecture et trois questions** pour chaque sujet : où est l'enjeu, pourquoi il compte, quelles
  décisions il éclaire.

### Redondances

`ELEMENTS_2` reprend en majeure partie `ELEMENTS_1` (sections 1, 2 et 4) et le cahier en 23 sections reprend les deux.
Les trois niveaux de lecture apparaissent trois fois, la synchronisation aussi. Je les traite une seule fois
(dossier 4).

### Contradictions à trancher

| Point | Ce que disent les documents | Ce qui existe ou ce que tu as décidé | Ma proposition |
|---|---|---|---|
| Navigation par thèmes | « Ne plus organiser la navigation autour de catégories thématiques » (`ELEMENTS_1`, section 3) | Questions rangées par thème (décision 45) | Garder les thèmes comme vocabulaire et index, entrer par le lieu et la question (dossier 4) |
| Sept espaces | Explorer, Analyser, Compétences, Décider, Piloter, Mes travaux, Référentiels | Une salle unique autour de la carte (décision 26) | Sept espaces recréent les « portes » que tu as critiquées le 16 novembre. Je propose trois espaces et des capacités transversales |
| Symboles proportionnels | Listés parmi les représentations souhaitées | « Des aplats, jamais de ronds » (15 novembre) | Un aplat d'effectifs bruts trompe : une grande commune paraît « forte » par sa seule taille. Je propose des symboles pour les seuls effectifs (décision D5) |
| Décider, hiérarchiser les priorités, multicritère | Au cœur de l'espace « Décider » | « Montrer sans conseiller », aucun classement public (RG20), pas de score composite sans justification (ton cahier, section 19) | Atlas outille l'arbitrage de l'utilisateur dans son dossier, sans jamais classer à sa place (décision D4) |
| Thème sombre | La référence n° 1 est sombre | « Atlas clair » (18 novembre), système de design inchangé | Rester en clair |
| Croiser vote et socio-économie | La référence n° 1 croise l'abstention et le niveau de vie par bureau de vote | Nuances jamais croisées dans « Lire le territoire » (15 novembre) | Ne pas croiser le vote avec la socio-économie : risque d'erreur écologique et de lecture politique |

### Angles morts

1. **Qui sont les utilisateurs.** Tes documents visent les élus, les directions générales, les financiers et les
   aménageurs. Le catalogue du 4 novembre fait de la secrétaire de mairie d'une commune de moins de 3 500 habitants
   la première utilisatrice (H7, poste 2). En Côte-d'Or, 680 communes sur 698 sont dans ce cas, dont 552 de moins
   de 500 habitants ; en France, 31 673 sur 34 969 (référentiel 2026 de l'entrepôt). Un « SIG
   professionnel » ne la sert pas. **Deux publics, deux étages** : une lecture publique pour elle, un atelier pour
   l'analyste.
2. **Le changement de nature.** Comptes, dossiers, partage, données internes et calculs à la demande font passer
   Atlas d'un site public pré-calculé à un service en ligne avec un serveur, une base, une exploitation et une
   homologation de sécurité (ENF08). C'est la décision la plus lourde, et aucun des documents ne la pose.
3. **D'où viennent les données de pilotage.** Projets, budgets votés et objectifs sont des données internes à
   chaque collectivité, pas des données ouvertes. Sans elles, « Piloter » reste vide.
4. **Qui tient le graphe institutionnel.** Les compétences réelles, les délégations, les circuits de décision
   demandent une relecture humaine : un juriste pour les circuits, T pour les règles. Il faut un rôle de
   « mainteneur des référentiels », pas seulement du code.
5. **L'échelle nationale.** Le référentiel couvre déjà la France, mais la publication porte sur la Côte-d'Or. La
   généralisation change la carte (tuiles), les coûts et la relecture.
6. **L'accessibilité de la carte** (RGAA, ENF05). Une carte WebGL n'est pas lisible au lecteur d'écran : il faut un
   équivalent en liste et en tableau.
7. **L'impression et l'export.** Le livrable réel d'un agent est souvent une note, un diaporama ou une délibération
   (pratiques 1 à 3 et 7).
8. **Le coût de maintenance.** Chaque source ajoutée doit être tenue à jour. Les 104 sources actuelles sont
   rafraîchies à la main.

## 1.4 Les quatre références visuelles

| Référence | À prendre | À laisser | Compatibilité avec tes règles |
|---|---|---|---|
| **1. Abstention et socio-économie** (carte de France par bureau de vote, panneau à droite) | Une carte dominante et un seul panneau synchronisé avec le survol. Onglets de période en tête. Légende compacte en bas à gauche. Barres horizontales fines pour les répartitions. Infobulle courte avec 4 à 6 valeurs. | Le thème sombre. Le dégradé rouge-vert, illisible pour les daltoniens. Le croisement vote × revenus. Des valeurs nationales sans comparaison structurelle. | Le croisement politique est contraire à ta règle du 15 novembre ; le reste est compatible. |
| **2. VITA** (tableau de bord de direction, carte intégrée) | Le territoire choisi toujours visible dans la barre latérale. Une liste d'événements datés. Des accès rapides par tâche (« Rapports », « Scénarios »). | La mosaïque de cartes KPI, les « risque moyen » et « licence sociale positive » sans méthode, les variations mensuelles appliquées à des données annuelles, le rouge et le vert de statut sur des scores inventés. | Les scores composites sont exclus par ton cahier (section 19) et par « montrer sans conseiller ». |
| **3. 2GIS PRO** (carte multicouche, widgets) | Un gestionnaire de couches avec ordre et visibilité. Des statistiques calculées sur l'emprise visible. Une légende qui donne aussi les totaux. Un « créer un widget » comme composition guidée. | Le donut, le mélange de 12 couleurs, l'extrusion 3D systématique, les agrégats en hexagones arbitraires. | La 3D a un sens au palier des rues (point 12 de la section 5 : bâtiments IGN en volume), pas pour la statistique. |
| **4. Carte d'urbanisme allemande** (pastilles numérotées par famille, pictogrammes) | **La plus utile.** Une grammaire d'objets : chaque lieu porte un numéro qui renvoie à une nomenclature et à une fiche. Trois familles de couleur seulement. Pictogrammes monochromes pour les services. Un fond clair qui montre le bâti, l'eau et les espaces verts. | La densité de pastilles sans hiérarchie selon le zoom. | Les pastilles représentent des lieux, pas des données. Ta règle « jamais de ronds » vise la statistique, pas les lieux. |

**Le principe commun que j'en tire** : une carte claire et dominante, une grammaire d'objets stable (une famille =
une couleur, un pictogramme, un numéro de nomenclature) et **un seul** panneau qui répond à ce qu'on touche. Aucune
mosaïque.
