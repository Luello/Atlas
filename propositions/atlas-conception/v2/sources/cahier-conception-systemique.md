<!-- Cahier envoyé par T le 26 novembre 2026, collé dans la conversation, copié ici tel quel pour la traçabilité (rien n'est retouché). Le texte reçu s'arrête au milieu de la section 23 : la suite manque. -->

ATLAS — Conception systémique, architecture produit et stratégie de développement
1. Ton rôle
Tu dois intervenir simultanément comme :

* Architecte logiciel senior.
* Architecte de systèmes d'information géographique.
* Architecte de données.
* Product designer spécialisé dans les applications professionnelles complexes.
* Expert UX/UI et visualisation de données.
* Data engineer et spécialiste des méthodes d'analyse territoriale.
* Expert en intelligence territoriale, administration publique et organisation institutionnelle française.
* Product strategist spécialisé dans les outils d'aide à la décision.
* Responsable technique chargé de garantir la maintenabilité, les performances et l'évolutivité du produit.

Tu dois mobiliser ces différentes perspectives de manière coordonnée, et non produire une juxtaposition de recommandations indépendantes.
Je souhaite que tu réalises un travail de conception particulièrement approfondi, critique, créatif et techniquement rigoureux.
Ne cherche pas simplement à répondre favorablement à mes propositions. Remets en question les choix existants lorsque de meilleures solutions sont envisageables.
2. Vision fondamentale du produit
Atlas doit devenir une plateforme d'intelligence territoriale de nouvelle génération destinée aux agents, cadres, élus et décideurs des collectivités territoriales.
Il ne s'agit pas de développer :

* Un SIG enrichi.
* Un observatoire territorial classique.
* Une plateforme de centralisation de données publiques.
* Une succession de dashboards thématiques.
* Un outil de reporting institutionnel.
* Une application reposant sur des recommandations spéculatives.

Il s'agit de construire un environnement de connaissance, d'analyse et de raisonnement territorial offrant un avantage concret dans la compréhension des situations et la préparation des décisions publiques.
La valeur ajoutée fondamentale d'Atlas doit résider dans sa capacité à mettre en relation des informations habituellement dispersées entre différents systèmes, institutions, documents et référentiels.
La centralisation des données constitue un prérequis, mais pas une finalité.
Atlas doit permettre de comprendre :

* Ce qui se passe sur un territoire.
* Où et à quelle échelle cela se produit.
* Quelles populations sont concernées.
* Quels facteurs peuvent expliquer une situation.
* Quels acteurs et institutions interviennent.
* Qui possède les compétences et prérogatives nécessaires.
* Quels dispositifs réglementaires s'appliquent.
* Quelles contraintes financières et administratives existent.
* Quels leviers d'action sont effectivement mobilisables.
* Quelles interdépendances peuvent affecter une décision.

La plateforme doit articuler trois grandes capacités :
COMPRENDRE → ANTICIPER → AGIR
À ce stade, aucune fonctionnalité du produit ne doit nécessiter l'utilisation d'une intelligence artificielle générative. Privilégie les méthodes déterministes, statistiques, géospatiales, relationnelles et documentaires explicables.
3. Analyse des ressources fournies
Analyse intégralement :

* Les documents ELEMENTS_1 et ELEMENTS_2.
* Les références visuelles fournies.
* L'architecture actuelle du projet Atlas.
* Le code source existant, si tu y as accès.
* Les fonctionnalités déjà implémentées.
* Les modèles de données existants.
* Les sources de données déjà intégrées.
* Les composants graphiques disponibles.
* Le système de design Atlas.
* Les technologies, dépendances et services utilisés.

Les documents fournis constituent une base de réflexion, et non une architecture définitive.
Identifie les convergences, contradictions, redondances, angles morts et possibilités d'amélioration.
Distingue systématiquement ce qui existe réellement, ce qui est partiellement implémenté, ce qui est proposé et ce qui reste à vérifier.
Ne prétends jamais avoir inspecté une ressource à laquelle tu n'as pas accès.
4. Repenser le modèle conceptuel d'Atlas
Avant de réfléchir aux écrans ou aux fonctionnalités, définis ce qu'Atlas doit fondamentalement représenter.
Étudie notamment les objets suivants :

* Territoire.
* Population.
* Acteur.
* Institution.
* Compétence.
* Responsabilité.
* Mandat.
* Équipement.
* Infrastructure.
* Service.
* Réglementation.
* Document stratégique.
* Indicateur.
* Enjeu.
* Contrainte.
* Opportunité.
* Projet.
* Politique publique.
* Financement.
* Décision.
* Événement.
* Scénario.

Pour chaque objet, détermine :

* Sa définition.
* Ses attributs.
* Ses identifiants.
* Ses relations avec les autres objets.
* Ses dimensions géographiques et temporelles.
* Ses sources de données potentielles.
* Ses usages analytiques.
* Ses limites de représentation.
* Ses modalités d'actualisation.

Réfléchis à une architecture dans laquelle ces objets constituent des briques de connaissance réutilisables dans toute l'application.
Étudie la pertinence d'un modèle de connaissances territorial relationnel, éventuellement hybride entre données relationnelles, géospatiales et graphes de connaissances.
Ne présuppose pas qu'une base de données graphe dédiée soit nécessaire.
Compare les architectures possibles selon leurs avantages réels, leur complexité et leur coût de maintenance.
5. Concevoir Atlas comme un système d'intrication des connaissances
Cette dimension est centrale.
Ne te limite pas à proposer des fiches d'informations indépendantes. Détermine comment les différentes connaissances peuvent être reliées et interrogées conjointement.
Par exemple, lorsqu'un utilisateur sélectionne une problématique territoriale, Atlas devrait progressivement permettre d'identifier :

* Les territoires concernés.
* Les populations affectées.
* Les équipements impliqués.
* Les collectivités compétentes.
* Les décideurs et responsables institutionnels.
* Les partenaires potentiels.
* Les documents réglementaires applicables.
* Les dispositifs financiers existants.
* Les projets connexes.
* Les dépendances avec d'autres problématiques.

Étudie comment construire des chaînes de relations vérifiables entre ces éléments.
Réfléchis notamment aux relations de type :

* Est compétent pour.
* Exerce une responsabilité sur.
* Finance.
* Cofinance.
* Administre.
* Réglemente.
* Délègue.
* Coopère avec.
* Est membre de.
* Intervient sur.
* Dépend de.
* Dessert.
* Est situé dans.
* Est soumis à.
* Est concerné par.
* Est associé à.

Distingue les relations explicitement documentées, les relations calculées selon des règles déterministes et les relations hypothétiques.
Chaque relation doit pouvoir être accompagnée d'une source, d'une période de validité, d'une justification et, lorsque cela est pertinent, d'une indication de qualité.
Ne déduis pas automatiquement des rapports d'influence, de proximité politique ou d'antagonisme à partir de simples relations institutionnelles.
6. Repenser l'architecture fonctionnelle
Les documents proposent sept espaces :

* Explorer.
* Analyser.
* Comprendre les compétences.
* Décider.
* Piloter.
* Mes travaux.
* Référentiels et données.

Évalue cette architecture sans considérer qu'elle est nécessairement optimale.
Étudie plusieurs modèles :

1. Une navigation par grandes fonctions professionnelles.
2. Une navigation centrée sur la carte et les objets territoriaux.
3. Une navigation centrée sur les problématiques et situations de travail.
4. Une architecture hybride associant ces différentes approches.

Pour chaque modèle, évalue :

* La facilité d'apprentissage.
* La fluidité des parcours.
* La charge cognitive.
* Le nombre d'interactions nécessaires.
* La conservation du contexte.
* La découvrabilité des fonctionnalités.
* La pertinence pour les différents métiers.
* La capacité à intégrer de nouvelles fonctionnalités.
* Les conséquences techniques.

Propose ensuite l'architecture fonctionnelle la plus cohérente.
Identifie les fonctionnalités qui doivent constituer des espaces autonomes et celles qui devraient plutôt être des capacités transversales accessibles depuis plusieurs contextes.
Évite de créer un module indépendant pour chaque famille de données.
7. Concevoir une architecture nativement géographique
La cartographie doit constituer le socle permanent de l'expérience utilisateur.
Elle ne doit pas être un module parmi d'autres.
Réfléchis à la carte comme :

* Interface de navigation.
* Interface d'interrogation des connaissances.
* Support d'analyse.
* Instrument de comparaison.
* Interface de sélection.
* Support de raisonnement.
* Environnement de simulation.
* Interface de suivi des décisions.

Détermine comment l'expérience doit évoluer entre les différentes échelles :

* France.
* Région.
* Département.
* Intercommunalité.
* Commune.
* Quartier.
* IRIS.
* Bassin de vie.
* Carreau statistique.
* Parcelle.
* Bâtiment.
* Équipement.

Ces échelles ne constituent pas nécessairement une hiérarchie administrative emboîtée. Prends en compte les périmètres qui se chevauchent, les zonages fonctionnels et les géographies personnalisées.
Définis un système de zoom sémantique : le changement d'échelle ne doit pas seulement agrandir ou réduire la carte, mais adapter les objets, informations, indicateurs et capacités analytiques présentés.
Étudie les modes de représentation les plus pertinents :

* Choroplèthes.
* Symboles proportionnels.
* Points et regroupements de points.
* Grilles et hexagones.
* Zones d'influence.
* Isochrones.
* Flux origine-destination.
* Réseaux.
* Densités.
* Cartographies bivariées.
* Représentations temporelles.
* Représentations 3D lorsque leur utilité est démontrée.

Pour chaque représentation, définis les conditions d'utilisation, les limites interprétatives et les règles de lisibilité.
8. Concevoir un moteur de contexte territorial partagé
Réfléchis à une architecture permettant de conserver un contexte de travail commun à toute l'application.
Ce contexte pourrait notamment contenir :

* Le territoire principal.
* Les territoires sélectionnés.
* L'emprise géographique.
* L'échelle d'analyse.
* La période.
* Les millésimes.
* Les filtres.
* Les couches actives.
* Les objets sélectionnés.
* Les indicateurs étudiés.
* Les territoires de comparaison.
* La problématique étudiée.
* Le dossier de travail.
* Les hypothèses d'analyse.

Détermine ce qui doit être global, local à une vue, sauvegardé, partageable ou réinitialisable.
Conçois un mécanisme de synchronisation bidirectionnelle entre :

* Carte.
* Graphiques.
* Tableaux.
* Indicateurs.
* Fiches d'acteurs.
* Fiches d'équipements.
* Diagnostics.
* Analyses financières.
* Documents.
* Projets.
* Scénarios.

Étudie les problèmes de propagation des événements, de dépendances circulaires, de requêtes redondantes, de conflits de filtres et d'états incohérents.
Propose une architecture technique et fonctionnelle permettant de gérer ces interactions de manière générique.
L'utilisateur doit pouvoir reprendre une analyse exactement dans son contexte précédent, sous réserve de la disponibilité des données et de leurs versions.
9. Concevoir un moteur analytique mutualisé
Je ne souhaite pas développer séparément des dizaines de fonctionnalités analytiques qui reposeraient sur des traitements similaires.
Étudie la possibilité de construire un moteur analytique transversal composé d'opérations réutilisables :

* Filtrage.
* Sélection.
* Agrégation.
* Normalisation.
* Comparaison.
* Croisement de variables.
* Analyse temporelle.
* Jointure spatiale.
* Intersection.
* Calcul de distance.
* Calcul de couverture.
* Calcul d'accessibilité.
* Calcul de population concernée.
* Analyse de concentration.
* Analyse de disparités.
* Analyse de flux.
* Analyse relationnelle.
* Analyse multicritère.
* Analyse de sensibilité.
* Simulation paramétrique.

Réfléchis à une représentation déclarative des analyses, permettant éventuellement de définir une analyse à partir de ses entrées, paramètres, opérations et sorties attendues.
Détermine comment une même capacité analytique pourrait alimenter plusieurs usages et représentations sans duplication de code.
Étudie la pertinence d'un registre central des indicateurs contenant notamment :

* Définition.
* Formule.
* Numérateur et dénominateur.
* Unité.
* Source.
* Millésime.
* Échelle géographique.
* Règles d'agrégation.
* Conditions de comparabilité.
* Méthode de normalisation.
* Limites.
* Représentations compatibles.

Identifie les indicateurs qui peuvent être calculés dynamiquement, ceux qui nécessitent des pré-calculs et ceux qui doivent rester directement issus des sources officielles.
10. Concevoir les capacités d'intelligence territoriale
Ne raisonne pas uniquement en termes d'indicateurs disponibles.
Pars des questions auxquelles les professionnels doivent réellement répondre.
Étudie notamment les capacités suivantes :
Diagnostic territorial
Identifier les caractéristiques, évolutions, disparités et déséquilibres d'un territoire.
Diagnostic croisé
Mettre en relation plusieurs dimensions démographiques, sociales, économiques, environnementales, institutionnelles et financières.
Analyse des besoins
Identifier des écarts documentés entre populations, besoins potentiels, services disponibles et accessibilité.
Analyse des interdépendances
Comprendre les relations entre territoires, équipements, bassins de vie, institutions et politiques publiques.
Analyse institutionnelle
Identifier les responsabilités, compétences, partenaires et cadres réglementaires associés à une situation.
Analyse des capacités d'action
Identifier les leviers institutionnels, financiers et opérationnels documentés.
Analyse comparative
Comparer des territoires selon des critères pertinents, en tenant compte de leurs différences structurelles.
Analyse prospective
Explorer des scénarios paramétriques explicites, sans présenter les simulations comme des prédictions certaines.
Suivi et évaluation
Relier les objectifs, moyens, réalisations et résultats des politiques publiques.
Pour chaque capacité, précise les données nécessaires, les méthodes, les résultats attendus, les usages professionnels, les limites et les possibilités de mutualisation technique.
11. Concevoir une cartographie des acteurs et des institutions
Développe particulièrement cette dimension.
Atlas doit permettre de comprendre l'organisation institutionnelle d'un territoire et les jeux de relations qui structurent l'action publique.
Réfléchis à plusieurs représentations complémentaires :

* Fiches d'acteurs.
* Fiches d'institutions.
* Graphes relationnels.
* Organigrammes dynamiques.
* Cartes des compétences.
* Matrices de responsabilités.
* Réseaux de coopération.
* Relations de financement.
* Périmètres d'intervention.
* Chronologies des mandats et responsabilités.
* Chaînes de décision documentées.

Une fiche acteur ne doit pas être une simple fiche biographique.
Elle doit permettre de comprendre son rôle, ses fonctions, ses responsabilités, ses périmètres d'action, ses relations institutionnelles et les situations dans lesquelles son intervention est pertinente.
Étudie les interactions permettant de passer naturellement d'un territoire à une institution, d'une institution à un acteur, d'un acteur à ses responsabilités et de ces responsabilités aux projets ou problématiques associés.
Détermine ce qui est réellement accessible depuis les données publiques françaises.
Distingue les informations exhaustives, partielles, difficiles à maintenir, non structurées et indisponibles.
Prends en compte les obligations de protection des données personnelles et les risques liés à la représentation d'acteurs individuels.
12. Repenser intégralement l'UX/UI
Le système de design Atlas doit être conservé.
En revanche, l'organisation des interfaces, les interactions, la hiérarchie visuelle et les parcours peuvent être profondément repensés.
Analyse les quatre références visuelles fournies pour en extraire les principes pertinents :

* Cartographie urbanistique et grammaire visuelle des objets territoriaux.
* Exploration statistique multi-échelle.
* Articulation entre cartographie et pilotage stratégique.
* Environnement géospatial multicouche et analytique.

Ne reproduis pas mécaniquement ces interfaces.
Je souhaite une interface professionnelle, dense lorsque nécessaire, mais jamais surchargée.
Évite :

* Les mosaïques de cartes statistiques génériques.
* Les dashboards uniformes.
* Les panneaux qui se multiplient sans logique.
* Les graphiques purement décoratifs.
* Les effets visuels artificiels.
* Les interactions nécessitant trop de clics.
* La multiplication de fenêtres modales.
* Les ruptures de contexte.
* Les interfaces ressemblant à des prototypes générés automatiquement.

Réfléchis à une expérience reposant sur :

* Une carte centrale dominante.
* Des panneaux contextuels adaptatifs.
* Une navigation persistante.
* Une recherche unifiée.
* Une exploration progressive des informations.
* Des vues synchronisées.
* Des outils analytiques accessibles au moment opportun.
* Des espaces de travail sauvegardables.
* Des modes de lecture adaptés aux différentes tâches.

Propose une véritable grammaire d'interaction.
Détermine précisément ce qui se produit lors d'un clic, d'un survol, d'une sélection multiple, d'un changement d'échelle, d'un changement de période, d'une activation de couche ou d'une sélection dans un graphique.
Étudie également les états vides, les chargements, les erreurs, les données indisponibles, les permissions et les situations de comparaison impossible.
13. Concevoir une interface adaptative selon la situation de travail
Étudie la pertinence d'une interface qui adapte sa composition en fonction de la tâche, sans devenir imprévisible.
Par exemple :

* Exploration libre : carte dominante et informations synthétiques.
* Diagnostic : carte et panneaux analytiques synchronisés.
* Comparaison : cartes ou graphiques comparatifs.
* Étude institutionnelle : carte, graphe relationnel et fiches contextuelles.
* Analyse financière : indicateurs financiers reliés aux territoires et projets.
* Préparation d'une décision : options, contraintes, acteurs et éléments justificatifs.
* Pilotage : carte des opérations, calendrier, budgets et réalisations.

Détermine si ces configurations doivent être des modes, des espaces, des dispositions personnalisables ou des compositions automatiques encadrées.
Préserve une structure suffisamment stable pour que l'utilisateur conserve ses repères.
14. Concevoir les parcours professionnels
Construis des parcours utilisateurs complets à partir de situations concrètes, notamment :

* Évaluer l'implantation d'un nouvel équipement public.
* Identifier les zones insuffisamment desservies par un service.
* Comprendre les conséquences du vieillissement démographique.
* Identifier les institutions compétentes pour une problématique.
* Préparer une réunion entre collectivités.
* Comparer les capacités financières de territoires similaires.
* Identifier les contraintes d'un projet d'aménagement.
* Étudier les possibilités de mutualisation entre communes.
* Préparer un arbitrage budgétaire.
* Suivre les effets territoriaux d'une politique publique.

Pour chaque parcours, précise :

1. La question initiale.
2. Le point d'entrée dans Atlas.
3. Les données mobilisées.
4. Les interactions réalisées.
5. Les analyses successives.
6. Les changements de représentation.
7. Les relations institutionnelles révélées.
8. Les résultats obtenus.
9. Les décisions que ces résultats peuvent éclairer.
10. Les limites et informations manquantes.

Utilise ces parcours pour tester la pertinence de l'architecture proposée.
Une fonctionnalité doit être justifiée par un besoin réel, et non par sa seule faisabilité technique.
15. Concevoir une architecture de données durable
Étudie les sources publiques françaises pertinentes, notamment :

* INSEE.
* IGN.
* BAN.
* BANATIC.
* SIRENE.
* Base permanente des équipements.
* DGCL.
* DGFiP.
* OFGL.
* Répertoire national des élus.
* data.gouv.fr.
* Géorisques.
* Géoportail de l'urbanisme.
* DVF.
* transport.data.gouv.fr.
* OpenStreetMap.
* Légifrance.
* Portails open data locaux.

Cette liste est indicative.
Ne suppose pas que toutes les données nécessaires existent, soient ouvertes, exhaustives ou facilement exploitables.
Pour chaque source, étudie :

* Les données effectivement disponibles.
* Les formats.
* Les modalités d'accès.
* Les licences.
* Les identifiants.
* Les granularités.
* Les millésimes.
* Les fréquences d'actualisation.
* Les problèmes de qualité.
* Les possibilités de jointure.
* Les coûts d'intégration et de maintenance.

Propose une architecture de données permettant de distinguer :

* Données sources.
* Données normalisées.
* Référentiels.
* Entités métier.
* Relations.
* Indicateurs dérivés.
* Résultats analytiques.
* Données utilisateurs.
* Métadonnées et provenance.

Traite particulièrement les changements de périmètres administratifs, les fusions de communes, les changements de codes, les géographies non emboîtées, les données manquantes et les différences de millésimes.
Étudie la pertinence d'un versionnement temporel des entités et relations.
Chaque résultat analytique doit être traçable jusqu'aux données et méthodes qui l'ont produit.
16. Concevoir l'architecture logicielle optimale
Analyse d'abord les technologies existantes avant de proposer de nouveaux outils.
Étudie notamment :

* Architecture frontend.
* Architecture backend.
* Architecture API.
* Stockage relationnel.
* Stockage géospatial.
* Gestion éventuelle des graphes.
* Pipelines ETL/ELT.
* Moteur analytique.
* Gestion des tâches asynchrones.
* Cache.
* Indexation.
* Recherche.
* Gestion des fichiers.
* Authentification.
* Autorisations.
* Observabilité.
* Déploiement.
* Tests.
* Documentation.

Compare les architectures possibles, notamment un monolithe modulaire, une architecture distribuée et une architecture hybride.
Ne recommande pas de microservices, de bases spécialisées ou de technologies supplémentaires sans bénéfice démontré.
Réfléchis à la séparation entre :

* Infrastructure.
* Domaine métier.
* Services analytiques.
* Accès aux données.
* API.
* Composants de présentation.
* Gestion du contexte utilisateur.

Définis les frontières des modules, leurs responsabilités, leurs interfaces et leurs dépendances autorisées.
L'objectif est de minimiser le coût marginal de développement d'une nouvelle fonctionnalité.
17. Optimiser les performances dès la conception
Atlas devra potentiellement manipuler des millions d'objets géographiques, des séries temporelles importantes et des analyses croisées complexes.
Étudie :

* Les tuiles vectorielles.
* La simplification des géométries.
* Les niveaux de détail.
* Les index spatiaux.
* Les agrégations multi-échelles.
* Les vues matérialisées.
* Les pré-calculs.
* Les requêtes limitées à l'emprise visible.
* Le chargement progressif.
* Le rendu WebGL.
* La virtualisation des tableaux.
* Le cache des résultats analytiques.
* La déduplication des requêtes.
* L'annulation des requêtes obsolètes.
* Les traitements asynchrones.
* Les stratégies d'invalidation du cache.

Détermine quels calculs doivent être exécutés :

* Dans le navigateur.
* Dans le backend.
* Dans la base de données.
* Dans des processus asynchrones.
* Lors de l'intégration des données.

Propose des budgets de performance mesurables, adaptés à des configurations matérielles réalistes.
Précise les hypothèses de volumétrie et les méthodes permettant de vérifier les performances.
Évite les optimisations prématurées, mais identifie les décisions structurelles difficiles à corriger ultérieurement.
18. Concevoir un système de composants réutilisables
Au-delà du design system graphique, étudie la création d'un système de composants métier et analytiques.
Par exemple :

* Sélecteur territorial.
* Gestionnaire de couches.
* Explorateur d'entités.
* Fiche d'objet territorial.
* Comparateur.
* Panneau d'indicateurs.
* Explorateur temporel.
* Graphe relationnel.
* Tableau analytique.
* Visualisation statistique.
* Inspecteur de données.
* Sélecteur de sources.
* Éditeur de filtres.
* Outil d'analyse spatiale.
* Panneau de diagnostic.
* Visualiseur de provenance.
* Gestionnaire de scénarios.

Étudie la possibilité de construire ces composants à partir de contrats de données communs.
Une nouvelle famille de données devrait pouvoir bénéficier des capacités existantes de recherche, cartographie, filtrage, comparaison, export et analyse sans réimplémentation complète.
Détermine les limites raisonnables de cette généricité afin de ne pas créer une architecture excessivement abstraite.
19. Garantir la rigueur analytique
Atlas doit produire des résultats interprétables et défendables dans un contexte professionnel.
Traite notamment :

* Les biais d'agrégation spatiale.
* Le problème des unités spatiales modifiables.
* Les erreurs écologiques.
* Les différences de granularité.
* Les données manquantes.
* Les petits effectifs.
* Les biais de sélection.
* Les comparaisons entre millésimes.
* Les différences structurelles entre territoires.
* Les incertitudes des estimations.
* Les limites des corrélations.
* Les risques d'interprétation causale abusive.
* Les effets des pondérations multicritères.

Distingue explicitement :

* Fait observé.
* Indicateur calculé.
* Relation documentée.
* Association statistique.
* Estimation.
* Hypothèse.
* Simulation.
* Jugement de valeur.

Ne crée pas de scores composites de risque, d'attractivité, de vulnérabilité ou de performance sans justification méthodologique.
Lorsque des scores sont pertinents, rends leurs paramètres, pondérations et limites accessibles.
20. Concevoir la sécurité et la gouvernance
Étudie les besoins propres aux collectivités territoriales :

* Gestion des organisations.
* Espaces de travail privés et partagés.
* Gestion des rôles.
* Permissions granulaires.
* Cloisonnement des données.
* Historique des modifications.
* Journalisation des opérations.
* Traçabilité des analyses.
* Protection des données personnelles.
* Gestion des documents internes.
* Sauvegardes.
* Réversibilité.
* Export des données.
* Hébergement.
* Accessibilité numérique.

Prends en compte le RGPD, le RGAA et les contraintes applicables au secteur public, sans prétendre garantir une conformité juridique sans vérification spécialisée.
Étudie comment permettre l'intégration future de données internes aux collectivités sans compromettre l'architecture des données publiques.
21. Identifier les véritables innovations possibles
Consacre une partie de la réflexion aux fonctionnalités qui pourraient différencier profondément Atlas des SIG, observatoires et plateformes de BI existants.
Explore notamment :

* Un explorateur de situations territoriales.
* Une navigation par relations entre objets.
* Des chaînes de responsabilités institutionnelles.
* Un moteur de diagnostic croisé.
* Une cartographie des capacités d'action publique.
* Des dossiers territoriaux dynamiques.
* Un moteur de composition d'analyses.
* Des analyses de dépendances entre politiques publiques.
* Des comparaisons de territoires structurellement similaires.
* Des scénarios spatialisés et paramétriques.
* Des cartes d'interdépendances territoriales.
* Des parcours de raisonnement reproductibles.

Ne considère pas ces propositions comme des fonctionnalités obligatoires.
Propose également tes propres concepts.
Pour chaque innovation, évalue sa valeur métier, sa faisabilité, la disponibilité des données, son originalité fonctionnelle, son coût de développement et ses risques méthodologiques.
Élimine les idées séduisantes visuellement mais dépourvues d'utilité opérationnelle.
22. Définir une stratégie de développement optimisée
Ne produis pas une simple roadmap organisée par pages ou fonctionnalités.
Construis une roadmap organisée autour des fondations techniques, des capacités mutualisées et des dépendances fonctionnelles.
Étudie une progression possible :
Cycle 0 — Fondations

* Audit de l'existant.
* Référentiels territoriaux.
* Modèle conceptuel.
* Architecture des données.
* Contexte territorial partagé.
* Socle cartographique.
* Contrats d'API.
* Composants fondamentaux.
* Provenance des données.
* Infrastructure de tests.

Cycle 1 — Exploration territoriale

* Navigation multi-échelle.
* Recherche.
* Couches.
* Sélections.
* Fiches territoriales.
* Indicateurs synchronisés.
* Comparaisons simples.

Cycle 2 — Intelligence analytique

* Moteur analytique.
* Analyses spatiales.
* Analyses temporelles.
* Diagnostics croisés.
* Comparaisons avancées.

Cycle 3 — Intelligence institutionnelle

* Acteurs.
* Institutions.
* Compétences.
* Relations.
* Réglementations.
* Financements.
* Chaînes de responsabilités.

Cycle 4 — Aide à la décision

* Qualification des enjeux.
* Analyses multicritères.
* Scénarios.
* Comparaison d'options.
* Préparation des arbitrages.

Cycle 5 — Pilotage et collaboration

* Projets.
* Budgets.
* Objectifs.
* Évaluation.
* Dossiers collaboratifs.
* Suivi des politiques publiques.

Cette progression est indicative. Remets-la en question si un autre séquencement permet de délivrer plus rapidement de la valeur ou de réduire les risques.
Identifie notamment les fonctionnalités institutionnelles ou analytiques différenciantes qui pourraient être intégrées plus tôt.
Pour chaque cycle, précise :

* Objectifs.
* Prérequis.
* Dépendances.
* Composants réutilisés.
* Composants à développer.
* Risques.
* Complexité.
* Critères d'acceptation.
* Tests.
* Valeur métier délivrée.

Identifie le chemin critique du développement.
23. Optimiser la méthode de développement elle-même
Réfléchis à la manière dont Atlas pourra être développé efficacement sur le long terme, notamment avec l'assistance d'agents de développement IA.
Propose une organisation du dépôt permettant à plusieurs développeurs ou agents de travailler sans provoquer d'incohérences structurelles.
Étudie :

* Conventions de nommage.
* Organisation des modules.
* Documentation des interfaces.
* Contrats de données.
* Schémas typés.
* Documentation des décisions d'architecture.
* Tests unitaires.
* Tests d'intégration.
* Tests end-to-end.
* Tests de non-régression cartographique.
* Tests de qualité des données.
* Jeux de données de référence.
* Environnements de développement reproductibles.
* Intégration continue.
* Gestion des migrations.
* Contrôle des dépendances.
* Détection des duplications.
* Règles de contribution.

Détermine les informations qui devraient être conservées dans des documents de référence permanents, par exemple :

* PRODUCT_VISION.md
* ARCHITECTURE.md
* DOMAIN_MODEL.md
* DATA_CONTRACTS.md
* UX_PRINCIPLES.md
* MAP_ARCHITECTURE.md
* ANALYTICS_ENGINE.md
* DATA_SOURCES.md
* ROADMAP.md
* DEVELOPMENT_RULES.md
* ADR/

Ces documents doivent constituer une source de vérité cohérente, et non multiplier les descriptions red
