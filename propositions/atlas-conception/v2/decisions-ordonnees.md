# Les décisions, ordonnées

Ces décisions sont celles que la version 2 te soumet, à toi, T. Les arbitrages de la section 4 du prompt que tu n'as
pas modifiés valent accord : A1 à A7, B1 à B3, C1 à C6, D1 à D4, D6, E1 à E7. Ils ne reviennent pas ici, sauf quand un
fait nouveau les touche.

Chaque décision porte six éléments :

- ce qu'elle bloque ;
- ma proposition ;
- les options écartées, avec leurs conséquences ;
- ce que je fais si tu ne réponds pas ;
- la source du fait qui l'appelle ;
- un code (V2-xx), repris dans `ATTENTES.md`.

Les décisions sont rangées en quatre groupes :

1. Bloquantes maintenant : elles arrêtent une tâche du cycle 0 bis.
2. Bloquantes avant l'ouverture publique du cycle 1.
3. Bloquantes avant l'atelier (cycle 2).
4. Différées.

Dans chaque groupe, la plus coûteuse à retarder vient en premier.

## 1. Bloquantes maintenant

### V2-01. Le dépôt distant de sauvegarde (E1 bis)

- **Ce qu'elle bloque.** Toute sauvegarde hors de ce poste. Le dépôt compte 85 commits, plus la branche
  `conception-v2`. Une panne du disque perd tout. C'est le plus grand risque immédiat du projet.
- **Proposition.** Tu crées un dépôt privé (GitHub, GitLab ou la forge de l'État si un porteur public en ouvre une) et
  tu m'en donnes l'adresse. Je pousse `main` et les branches de chantier après chaque séance, rien d'autre.
- **Écartées.**
  - Pas de dépôt distant : le risque reste entier.
  - Une copie de fichiers sur un disque externe : pas d'historique, et elle dépend d'un geste manuel.
- **Sans réponse.** Je ne pousse rien (règle E2) et je te le redemande à chaque séance.
- **Source.** `git log` (85 commits), prompt v2 E1 bis.

### V2-02. Faire confiance au dépôt dans Claude Desktop (geste technique)

- **Ce qu'elle bloque.** L'essai d'orchestration réel (exigence 4 bis.5) : deux sessions parallèles, chacune dans son
  worktree. Les quatre tentatives des 27 et 28 novembre ont été refusées par l'application, qui attend que tu cliques
  « Trust repository » dans cette session.
- **Proposition.** Tu cliques sur « Trust repository ». Je relance alors les deux essais préparés :
  - PMTiles et MapLibre sur la Côte-d'Or ;
  - isochrones de la Géoplateforme.

  Je les mesure (durée, résumés de contexte, conflits à la fusion) et je reporte le résultat dans
  `developpement-avec-claude.md`, section 5.
- **Écartée.** Généraliser le travail en sessions parallèles sans essai : c'est contraire à ta demande, et la recherche
  dit que le parallélisme convient mal aux tâches liées (`recherches/orchestration-claude-code.md`, recommandation 9).
- **Sans réponse.** Le plan de développement garde une seule session à la fois, avec des sous-agents pour la lecture.

### V2-03. La liste des garde-fous automatiques (E4)

- **Ce qu'elle bloque.** L'installation des crochets, des compétences et de l'intégration continue locale. E4 demande
  ton accord sur la liste avant d'installer.
- **Proposition.** La liste de `developpement-avec-claude.md`, section 7 (codes GF1 à GF12) :
  - trois crochets de Claude Code (GF1 à GF3) ;
  - un crochet git avant commit (GF4) ;
  - une règle de permission contre la poussée (GF5) ;
  - cinq compétences (GF6 à GF10) ;
  - un sous-agent relecteur (GF11) ;
  - une passe d'intégration continue locale (GF12).

  Chaque élément dit sa source et son coût.
- **Écartées.**
  - Tout installer sans liste : contraire à E4.
  - Ne rien installer : la vérification reste à la discrétion de la session, et la recherche montre que c'est la
    première source d'erreurs (« c'est fini » alors que ce ne l'est pas).
- **Sans réponse.** Rien n'est installé. Les tâches du cycle 0 bis gardent leur vérification manuelle, écrite dans
  chaque fiche de tâche.

### V2-04. Le seuil de taille des fichiers (règle contre la dette)

- **Ce qu'elle bloque.** Le test structurel de taille, et le découpage de `SalleDesCartes.svelte` (5 841 lignes,
  environ 60 000 jetons à chaque lecture). Un seuil est une règle, et une règle se décide avec toi.
- **Proposition.**
  - 400 lignes par composant Svelte ou module Python ;
  - 800 lignes pour un fichier de tests ;
  - une liste d'exceptions datée, qui ne peut que décroître.

  Aujourd'hui, `SalleDesCartes.svelte` (5 841), `CarteTactique.svelte` (2 588) et `FenetreActeurs.svelte` (2 022)
  seraient en exception.
- **Écartées.**
  - Pas de seuil : les gros fichiers regrossissent, et chaque lecture coûte cher en contexte.
  - Un seuil à 250 lignes : il découperait des modules cohérents de la chaîne (`proto/publication.py`) sans gain de
    lecture.
- **Sans réponse.** Le test est écrit mais désactivé, avec le seuil marqué « à fixer par T ».

### V2-05. Les points signalés : public ou atelier ? (contradiction entre la décision 3 et B1)

- **Ce qu'elle bloque.** Le contenu du niveau ② du panneau public, que la tâche de parité du cycle 0 bis doit
  reproduire.
- **Le fait.**
  - La décision 3 (`ATTENTES.md`) veut les points d'attention en public.
  - L'arbitrage B1 met les « enjeux signés » dans l'atelier seulement.
  - L'inventaire (`inventaire-conservation.md`, section 5) relève la contradiction.
- **Proposition.** Ce sont deux choses différentes, et les deux règles tiennent :
  - un **signal** est le résultat d'une règle publiée et validée par toi (« la part des 75 ans ou plus a augmenté de
    plus de 3 points en 5 ans »). Il reste public, avec sa règle derrière un « ? » ;
  - un **enjeu** est un jugement signé par une personne. Il reste dans l'atelier.

  La maquette montre les signaux au niveau ② (« Par rapport aux communes semblables »).
- **Écartée.** Tout retirer du public en attendant : on perd la lecture « au-dessus de la moitié centrale des
  semblables », qui existe et qui est vérifiée (H4 en cours).
- **Sans réponse.** J'applique la proposition, marquée « à valider par T ».

### V2-06. Le tableau de bord en cadrans (contradiction entre ATTENTES et la version 1)

- **Ce qu'elle bloque.** Le placement du chantier « tableau de bord complet, cadrans par famille, ce qui a changé, mon
  suivi » (inventaire EA27).
- **Proposition.** Pas de mur de cadrans. Ses trois usages vont chacun ailleurs :
  - les **jauges par famille**, au niveau ① du panneau, sur le lieu choisi : elles existent dans `questions.json`
    (`jauges`) ;
  - **« ce qui a changé depuis votre dernière visite »**, au cycle 3 : c'est le journal d'événements ;
  - **« mon suivi »**, dans Mes dossiers, au cycle 2 : il demande un compte.
- **Écartée.** Un tableau de bord en tuiles d'indicateurs (KPI) : il recrée les « portes » que tu as critiquées et
  pousse au classement (RG20).
- **Sans réponse.** J'applique la proposition, marquée « à valider par T ».

### V2-21. La légende du calque des carreaux Filosofi est fausse

- **Ce qu'elle bloque.** La justesse d'une page publique du prototype, et la tâche de parité du cycle 0 bis, qui ne
  doit pas recopier l'erreur.
- **Le fait** (`recherches/verifications-geographiques.md`, section 7) :
  - pour les petits carreaux, l'INSEE ne regroupe pas : il **impute** une valeur aux variables de revenus ;
  - le nombre d'habitants, lui, n'est jamais imputé ;
  - la légende du prototype dit le contraire ;
  - S351 charge le carroyage 2019, alors que le carroyage 2021 est paru en février 2026.
- **Proposition.**
  - Corriger la légende d'après la documentation de l'INSEE, citée mot pour mot, en signalant les valeurs imputées
    comme « estimées par le producteur ».
  - Passer S351 au millésime 2021, dans un commit par source, avec un test.
  - Ces deux gestes touchent le site et un contrat. Ils attendent donc ton accord : la mission v2 ne modifie ni l'un
    ni l'autre.
- **Écartée.** Laisser la légende en l'état jusqu'à la nouvelle carte : une affirmation fausse resterait publiée
  pendant des semaines.
- **Sans réponse.** Rien n'est modifié, et la page reste fausse.

## 2. Bloquantes avant l'ouverture publique (cycle 1)

### V2-07. Le porteur envisagé (H13), et ce qu'il impose au design

- **Ce qu'elle bloque.** Le nom de domaine, la marque et le système de design de l'étage public.
- **Le fait** (`recherches/positionnement.md`, section 9) :
  - le RGAA s'impose quel que soit le porteur public ;
  - si l'État ou l'ANCT porte Atlas, le DSFR et un domaine en `.gouv.fr` s'imposent aussi, avec l'agrément préalable
    du SIG, et `atlas.css` devrait s'aligner sur les fondamentaux du DSFR ;
  - une collectivité porteuse garde son design, sans la marque de l'État.
- **Proposition.** Tant que le porteur est inconnu :
  - garder le système de design Atlas ;
  - n'investir que dans ce qui survit à un passage au DSFR : la grammaire des données, les cartes, les états, les
    phrases ;
  - ne pas peaufiner l'identité visuelle propre (marque, typographie de titre).
- **Écartées.**
  - Passer au DSFR tout de suite : on perdrait les jetons validés et la cohérence avec les maquettes, pour un porteur
    non décidé.
  - Ignorer la question : elle coûterait une refonte au moment de l'ouverture.
- **Sans réponse.** J'applique la proposition. Le cycle 1 ne s'ouvre pas au public avant ta réponse.

### V2-08. La presse locale (B4, décision 21)

- **Ce qu'elle bloque.** La collecte en parallèle (lot 10) et la rubrique « Ce qui se dit » par territoire.
- **Proposition.** Titres, média, date et lien seulement, par territoire et par thème. Pas d'extrait, pas d'analyse,
  pas de résumé par un modèle de langue (RG30). Les conditions de réutilisation de chaque flux sont vérifiées une à
  une avant la collecte. Les droits voisins de la presse rendent l'extrait risqué (inventaire HC125).
- **Écartées.**
  - Des extraits ou des résumés : risque juridique, et contraire à RG30.
  - Rien : on perd un signal de terrain que tu as demandé (lot 10).
- **Sans réponse.** Rien n'est collecté.

### V2-09. Les nuances politiques sur l'étage public

- **Ce qu'elle bloque.** Le maintien de la couleur des nuances sur la carte publique (décisions du 15 novembre).
- **Le fait** (`recherches/verifications-identite-hebergement-droit.md`, section 4) : une nuance politique est une
  information sur une opinion politique, au sens de l'article 9 du RGPD. Sa republication peut relever d'une
  exception (données publiées par l'État dans les résultats électoraux), mais c'est **à faire examiner par un
  juriste**.
- **Le fait, dans le prototype.** Les couches publiées colorent les nuances en quatre familles (`--nuance-gauche`,
  `--nuance-droite`, `--nuance-divers`, `--nuance-non-attribuee`). Ce regroupement suit ta décision du 15 novembre
  (« familles à valider »). Le libellé exact du ministère reste dans l'infobulle et la fiche.
- **Proposition.**
  - Garder la nuance telle que le ministère de l'Intérieur la publie, avec son libellé exact et sa source, partout où
    elle s'affiche.
  - Ne jamais déduire une nuance.
  - Garder les familles de couleur comme un regroupement **dit sur la légende**, à valider par toi.
  - Faire examiner les deux points (republication et regroupement) par un juriste avant l'ouverture publique.
- **Écartée.** Retirer les nuances tout de suite : on perd une information officielle que tu as voulue, sans avis qui
  l'impose.
- **Sans réponse.** L'affichage reste dans le prototype. Le point est inscrit au plan d'essais (`plan-essais.md`,
  essai J2).

### V2-10. Les libellés des sept thèmes

- **Ce qu'elle bloque.** Le rail de la salle et la recherche. Le registre publié ne donne pas de libellé de thème ; la
  maquette en propose sept.
- **Proposition.** Population ; Cohésion sociale ; Économie et emploi ; Logement ; Services ; Environnement ;
  Institutions.
- **Sans réponse.** Je garde ces libellés, marqués « à valider par T ». Les thèmes et libellés du registre
  `indicateurs_v1.yaml` ne se décident pas ici (`CLAUDE.md`).

### V2-27. Le sens de « incertain » pour une relation

- **Ce qu'elle bloque.** La table des relations (T0b-13) et la publication du graphe au cycle 1.
- **Le fait.** Deux sens coexistent :
  - pour la version 1 (`02`, 2.4), « incertain » est une **hypothèse**, jamais publiée, gardée dans un dossier et
    signée ;
  - dans le registre du prototype (`contenus/reseau.yaml`), « incertain » veut dire que **le registre ne permet pas de
    trancher** (syndicat à la carte, syndicats emboîtés). Les deux possibilités sont montrées, et 8 des 81 relations de
    la CC du Montbardois sont publiées avec ce degré (`carte-imbrication.md`).
- **Proposition.** Garder le sens du prototype : c'est un fait documenté, celui d'une ambiguïté du registre, et le
  cacher ferait croire à une seule possibilité. Créer à part une nature « hypothèse », réservée aux dossiers de
  l'atelier, jamais publiée.
- **Écartée.** Appliquer la règle de la version 1 telle quelle. Les 8 relations disparaîtraient de l'étage public,
  et la carte des compétences montrerait une seule structure là où le registre en laisse deux possibles.
- **Sans réponse.** La table des relations garde le sens du prototype, et rien de ce qui est publié ne change.

## 3. Bloquantes avant l'atelier (cycle 2)

### V2-11. L'hébergement (D5) et le refus des données sensibles (D5 bis)

- **Ce qu'elle bloque.** L'atelier : comptes, dossiers, déclarations.
- **Proposition.** Deux réponses :
  - **D5** : à instruire avec le porteur. On retient d'emblée un hébergeur qualifiable SecNumCloud pour l'atelier, pour
    ne pas migrer si l'ANCT porte Atlas. L'étage public, statique, reste sur un hébergement ordinaire en France ou dans
    l'Union.
  - **D5 bis** : l'atelier refuse, par une règle écrite et contrôlée au dépôt, toute donnée personnelle d'usagers et
    toute donnée de santé. On écarte ainsi l'hébergement de données de santé et l'obligation SecNumCloud stricte.
- **Écartées.**
  - Un hébergement ordinaire pour tout : il faudrait migrer si le porteur est l'État.
  - Attendre le porteur sans rien instruire : le cycle 2 glisserait d'autant.
- **Sans réponse.** L'étage public se construit. L'atelier ne s'ouvre pas.
- **Source.** `recherches/verifications-identite-hebergement-droit.md`, section 2.

### V2-12. L'entrée des élus dans l'atelier (D3 bis)

- **Proposition.** ProConnect avec une adresse de la mairie, et une qualité d'élu **déclarée puis validée** par un
  référent de la collectivité, rapprochée du répertoire national des élus. Elle n'est jamais déduite de la seule
  identité.
- **Écartée.** Un compte local d'Atlas : un mot de passe de plus à gérer, et une sécurité à porter seul.
- **Sans réponse.** Les élus n'entrent pas dans l'atelier au cycle 2. Ils gardent tout l'étage public.

### V2-13. Les séances avec de vrais utilisateurs (H7, H8, H11)

- **Le fait.** Le registre des hypothèses note : « Tests avec des utilisateurs non autorisés à ce jour (choix « écrit
  uniquement ») ».
- **Proposition.** Tu autorises cinq séances de 45 minutes avant la fin du cycle 1, selon le protocole de
  `01-fond.md`, section 1.4 : deux secrétaires de mairie, un maire, un DGS d'intercommunalité, un agent de l'État.
  Personne n'est contacté sans ton accord.
- **Écartée.** Pas de séance : H7 (« comprendre l'essentiel en cinq minutes ») reste une conviction, pas une mesure.
- **Sans réponse.** Le protocole est prêt, et rien ne se passe.

## 4. Différées (à trancher plus tard, sans bloquer)

| Code | Décision | Quand | Proposition |
|---|---|---|---|
| V2-14 | Légifrance : fichiers LEGI sans compte, ou API PISTE (compte à créer par toi) | Avant le cycle 3 | Fichiers LEGI : calcul hors ligne, sans quota ni compte |
| V2-15 | Le territoire volontaire pour les données internes (A5) | Avant le cycle 4 | Une intercommunalité de Côte-d'Or, à trouver avec le porteur |
| V2-16 | Symboles proportionnels pour les effectifs (C3) | Accepté ; à revoir après les séances | Effectifs seulement, surface proportionnelle |
| V2-17 | La typologie des acteurs en six rôles, jugée faible par toi | Cycle 1 | La remplacer par les sept familles de relations sourcées (`contenus/reseau.yaml`), déjà dans la fenêtre Acteurs |
| V2-18 | Le nombre de questions dans la décision 45 (25) et dans le registre (27) | Prochaine relecture d'ATTENTES | Corriger la décision 45 d'après le registre (27) |
| V2-19 | La découpe d'`ATTENTES.md` (E5, accepté) et les lignes périmées de `CLAUDE.md` | Première tâche de méthode | Te soumettre le texte avant de toucher à `CLAUDE.md` (« git init », « 13 sources », « 17 indicateurs ») |
| V2-20 | Le code sans usage : `CarteTactique.svelte`, `SchemaLiens`, la route tactique, S306 non lue | Pendant la migration de la carte | Retirer après la parité, dans un commit à part, avec ton accord |
| V2-22 | Les ventes immobilières (DVF) sur l'étage public | Avant tout calque DVF | Aucune vente individuelle sur une page publique indexable (conditions de réutilisation de DVF : ni indexation, ni réidentification) ; des agrégats seulement ; durée de conservation à fixer (`recherches/verifications-geographiques.md`) |
| V2-23 | Les données OpenStreetMap (ODbL) | Avant tout objet OSM | Une archive par source et par type d'objet ; les objets OSM à part, sous ODbL ; relecture d'un juriste pour les tuiles mêlant des sources |
| V2-25 | Les sources bloquées faute de licence affichée : dotations (S364), bases fiscales (S363, forme B) | Cycle 1 | Selon la CNIL, une information publique se réutilise même sans licence affichée, en citant la source et la date (`recherches/verifications-identite-hebergement-droit.md`). À faire confirmer par un juriste, puis lever le blocage source par source |
| V2-26 | La licence du code (D6) | Accepté (EUPL 1.2) | La recherche confirme que l'EUPL 1.2 et la MIT sont toutes deux autorisées pour un code public ; l'EUPL reste proposée |
| V2-24 | La version de MapLibre | Cycle 0 bis | MapLibre 6 (BSD-3), qui exige WebGL 2 ; le tableau équivalent (CA-TAB) sert de repli quand WebGL 2 manque. La maquette utilise la 4.7.1 : sans incidence sur ce qu'elle démontre |

## Ce que tu peux me donner, et qui accélère tout

Ces éléments ne sont pas des décisions. Ce sont des pièces que toi seul peux fournir (prompt, section 6) :

- la suite de ton cahier après la section 23, et celle d'`ELEMENTS_1` après la section 5.2 ;
- les pièces du projet de conception sur claude.ai : catalogue du 4 novembre, récits utilisateurs, maquettes ;
- le porteur envisagé, le calendrier, l'équipe et le budget, même approximatifs. Sans eux, le chiffrage reste en jours
  de travail avec Claude, sans calendrier ;
- des agents ou des élus disponibles pour les séances (V2-13).
