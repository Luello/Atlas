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

Les décisions V2-40 à V2-49 viennent du périmètre fonctionnel du 2 décembre (`perimetre-fonctionnel.md`, section
12). Elles sont placées à la fin de leur groupe.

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
- **État au 2 décembre.** À ta demande, une sauvegarde locale existe : dépôt nu
  `C:\Users\To\Documents\sauvegardes-git\territoires-prototype.git`, distant `sauvegarde`, avec `main` et
  `conception-v2` (vérifiées). J'y envoie `main` et les branches de chantier à la fin de chaque séance. Ce poste n'a
  qu'un disque : cette copie ne protège ni d'une panne ni d'un vol. Reste à choisir une copie hors du poste (dépôt
  privé en ligne ou disque externe) ; je ne pousse nulle part ailleurs sans ton accord.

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

### V2-24. La version de MapLibre

- **Ce qu'elle bloque.** L'essai G1 et le composant de carte (T0b-19, vague 6 du cycle 0 bis).
- **Proposition.** MapLibre 6 (BSD-3), qui exige WebGL 2. Le tableau équivalent (CA-TAB) sert de repli quand WebGL 2
  manque (essai R3). La maquette utilise la 4.7.1 : sans incidence sur ce qu'elle démontre.
- **Écartée.** Rester en version 4, qui accepte WebGL 1 : on garderait une version que le projet ne fait plus évoluer
  (à vérifier dans le journal des versions de MapLibre, avec G1).
- **Sans réponse.** G1 se fait avec MapLibre 6. Si G1 échoue sur le téléphone de référence, je te le soumets avant
  T0b-19.

### V2-19. La découpe d'`ATTENTES.md` (E5, accepté) et les lignes périmées de `CLAUDE.md`

- **Ce qu'elle bloque.** T0b-02 (vague 1 du cycle 0 bis).
- **Proposition.** La découpe d'`ATTENTES.md` est acceptée (E5) et se fait dans T0b-02. Pour `CLAUDE.md`, je te
  soumets le texte avant d'y toucher : « git init », « 13 sources » et « 17 indicateurs » sont périmés.
- **Sans réponse.** T0b-02 découpe `ATTENTES.md` ; `CLAUDE.md` reste tel quel, et ses lignes périmées sont listées
  dans le bilan de la tâche.

### V2-13. Les séances avec de vrais utilisateurs (H7, H8)

- **Ce qu'elle bloque.** La préparation des séances (T0b-33, vague 0 du cycle 0 bis : le recrutement a un délai
  extérieur) et la mesure de H7 et H8 avant la fin du cycle 1.
- **Le fait.** Le registre des hypothèses note : « Tests avec des utilisateurs non autorisés à ce jour (choix « écrit
  uniquement ») ».
- **Proposition.** Tu autorises cinq séances de 45 minutes avant la fin du cycle 1, selon le protocole de
  `01-fond.md`, section 1.4 : trois secrétaires de mairie, un maire, un DGS d'intercommunalité. Personne n'est
  contacté sans ton accord. H11 (le rendez-vous préparé par un agent de l'État) se teste à part, au cycle 2, avec
  l'essai V3 et un autre accord.
- **Écartée.** Pas de séance : H7 (« comprendre l'essentiel en cinq minutes ») reste une conviction, pas une mesure.
- **Sans réponse.** Le protocole est prêt (T0b-33), et rien ne se passe.

### V2-27. Le sens de « incertain » pour une relation

- **Ce qu'elle bloque.** La table des relations (T0b-13, vague 5 du cycle 0 bis) et la publication du graphe au
  cycle 1.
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

### V2-23. Les données sous ODbL (OpenStreetMap et quatre sources déjà sous contrat)

- **Ce qu'elle bloque.** Les tuiles du cycle 0 bis (T0b-18) : les contours des communes (S002) sont sous ODbL 1.0,
  comme S354 (taux du versement mobilité), S355 (horaires de la SNCF) et S358 (établissements employeurs).
- **Proposition.** Une archive de tuiles par source et par type d'objet ; les objets sous ODbL à part, avec leur
  attribution et la mention de la licence ; une relecture d'un juriste pour les tuiles qui mêleraient des sources
  (essai J5).
- **Écartée.** Une seule archive pour tout : la licence ODbL pourrait s'étendre à la base produite entière (à
  vérifier par le juriste).
- **Sans réponse.** T0b-18 produit une archive des seuls contours S002, avec l'attribution ODbL ; aucun mélange.

### V2-32. L'entrée des 88 couches sans question, avant la bascule

- **Ce qu'elle bloque.** La bascule vers un seul composant de carte (T0b-30, vague 12 du cycle 0 bis).
- **Le fait.** 88 couches publiées sur 158 ne sont rattachées à aucune question. Elles servent aujourd'hui « Lire le
  territoire » et l'explorateur de cartes (`carte-imbrication.md`, 2.3 et 6.3). Avec l'ancienne carte, elles
  disparaîtraient.
- **Proposition.** Un gestionnaire de couches dans le rail (version 1, 07, 7.5), rangé par thème, qui ouvre toute
  couche publiée en Explorer. Les 88 couches gardent ainsi une entrée sans attendre une question pour chacune.
- **Écartée.** Une question pour chacune avant la bascule : il faudrait écrire des dizaines de questions, que tu dois
  relire, avant le cycle 1.
- **Sans réponse.** T0b-30 n'a pas lieu tant que les 88 couches n'ont pas d'entrée : l'ancienne carte reste en
  service.

### V2-33. Le contrat commun des objets : quel module, et les établissements

- **Ce qu'elle bloque.** Les types (T0b-11) et le premier pas du chemin critique de la version 1 : le contrat commun
  n'a aucun module dans le schéma d'architecture (`carte-imbrication.md`, 3 et 6.2).
- **Proposition.** Deux réponses :
  - un module de la chaîne, au nom à choisir par toi, publie les objets au contrat commun (identifiant préfixé, type,
    validité, géométrie ou rattachement) ; je l'ajoute au schéma avec T0b-10 ;
  - un établissement SIRENE (EHPAD, crèche) est un **équipement** (lieu physique qui rend un service, identifiant
    SIRET), rattaché à l'**institution** qui le gère (identifiant SIREN). L'inventaire le rangeait en « Institution,
    lieu » (S347).
- **Écartée.** L'établissement comme simple rôle d'une institution : la question `population/ages` ne pourrait plus
  poser une crèche sur la carte.
- **Sans réponse.** Je garde ces deux réponses, marquées « à valider par T », et T0b-11 les écrit dans les types.

### V2-31. Le sens de « déclaré » pour une relation

- **Ce qu'elle bloque.** La table des relations (T0b-13), avec V2-27.
- **Le fait.** Dans le registre du prototype (`contenus/reseau.yaml`), « déclaré » veut dire que l'organisme publie
  lui-même la relation dans son fichier ; une relation de la CC du Montbardois porte ce degré. Le modèle de
  contribution (`01-fond.md`, 1.6) emploie le même mot pour une déclaration faite dans l'atelier, avec une pièce et
  une modération.
- **Proposition.** Garder « déclaré » au sens du registre. Un degré nouveau, « déclaré dans l'atelier », sert aux
  contributions, avec la pièce et le nom du modérateur ; il n'est publié qu'après modération.
- **Écartée.** Un seul mot pour les deux : on ne saurait plus si l'organisme a publié la relation ou si quelqu'un l'a
  saisie.
- **Sans réponse.** T0b-13 garde le sens du registre ; le degré de l'atelier attend le cycle 2.

### V2-29. Les choix d'interface proposés par la spécification (PV16)

- **Ce qu'elle bloque.** La salle sur le contexte (T0b-16) et le composant de carte (T0b-19), qui appliquent
  `specification-elements.md`.
- **Proposition.** Les accepter en bloc, à revoir après les essais N1 et N2 et les séances : deux motifs d'état (un
  pour le secret ou la non-diffusion, un pour l'absence de source) ; un menu « Plus » au téléphone ; Maj + flèches
  pour comparer ; Maj + Entrée pour garder ; ↑ et ↓ sur la poignée ; Maj + glisser réservé au lasso ; une question
  par défaut à l'ouverture ; aucune présélection de territoire.
- **Sans réponse.** Je les applique, marqués « à valider par T » dans la spécification.

### V2-30. Les raccourcis d'un seul caractère

- **Ce qu'elle bloque.** Le clavier et le lecteur d'écran (T0b-29).
- **Le fait.** Le site a aujourd'hui des raccourcis d'un caractère actifs sur toute la page : les chiffres 1 à 7, `l`
  et `c` dans la salle (`SalleDesCartes.svelte`, lignes 927 à 940), « / » sur toutes les pages (`+layout.svelte`). Le
  critère WCAG 2.1.4 demande qu'on puisse les couper ou les remapper, ou qu'ils ne soient actifs qu'au focus.
  `specification-elements.md` (1.4) et `02-design.md` (2.6) se contredisaient.
- **Proposition.** Les raccourcis d'un caractère (chiffres, `l`, `c`) ne sont actifs que quand le focus est dans la
  carte ou dans son panneau. La recherche s'ouvre par Ctrl K partout, et par « / » seulement au focus de l'en-tête.
  Rien n'est mémorisé sans compte : pas d'interrupteur à retenir d'une visite à l'autre.
- **Écartée.** Un interrupteur pour couper les raccourcis : il serait à régler à chaque visite.
- **Sans réponse.** Je garde la proposition, marquée « à valider par T » ; le site actuel ne change pas avant T0b-29.

### V2-36. Un champ distinct pour les intentions dans le schéma d'architecture

- **Ce qu'elle bloque.** Le magasin du contexte (T0b-15) et le contrôle du schéma (`architecture.js`).
- **Le fait.** Le champ `nourrit` mêle deux flux : des données (CH-PUB → PU-HOTE) et des intentions (PU-RECH →
  PU-CTX), d'où une boucle apparente (`carte-imbrication.md`, 4.5).
- **Proposition.** Un second champ pour les intentions vers PU-CTX ; son nom est à choisir par toi (je n'en invente
  pas).
- **Sans réponse.** Le schéma garde `nourrit` seul, avec une note sur la boucle PU-CTX → PU-RECH → PU-CTX.

### V2-41. Quatre types de relations manquants (ajoutée le 2 décembre)

- **Ce qu'elle bloque.** La table des relations (T0b-13) : sa liste de types est fermée.
- **Le fait.** Atlas montre ou prévoit des relations qu'aucun type permis ne dit (`reponses-aux-lacunes.md`, 3.1) :
  - le titulaire d'un marché public (les marchés notifiés sont chargés, avec leurs titulaires) ;
  - le délégataire d'un service public : « exploite un réseau pour » ne couvre que les transports ;
  - un service de l'État qui relève d'un autre (une sous-préfecture et sa préfecture) : la famille « hiérarchie »
    n'a que « peut déléguer à » ;
  - un zonage qui s'applique à un territoire : « s'applique à » n'est proposé que pour un document.
- **Proposition.** Ajouter « est titulaire d'un marché de » et « est délégataire d'un service public pour » (famille
  Contrat), « relève de » (famille Hiérarchie, entre services de l'État) et étendre « s'applique à » aux zonages.
  Chacun avec sa source (données des marchés, annuaire de l'administration, Géoportail de l'urbanisme) et son degré
  de certitude.
- **Écartée.** Un type générique « est lié à » : refusé par la règle des relations, qui veut qu'une relation dise ce
  qu'elle affirme.
- **Sans réponse.** La table garde ses types ; les marchés restent des événements, pas des relations ; les zonages
  n'ont pas de lien au territoire avant le C2.
- **Source.** `perimetre-fonctionnel.md`, 3.4.

### V2-42. La place des jauges de situation (ajoutée le 2 décembre)

- **Ce qu'elle bloque.** La parité du cycle 0 bis : la bascule vers une seule carte (T0b-30) ferait disparaître le
  bandeau.
- **Le fait.** Le bandeau des sept jauges existe dans le site (décision 46). V2-06 place les jauges au niveau ① du
  panneau. La spécification des 21 zones (`specification-elements.md`) ne les prévoit dans aucune zone, et la
  maquette ne les montre pas.
- **Proposition.** Les jauges entrent dans la zone `synthese`, sous les trois chiffres : une par thème, chacune
  située parmi les communes semblables, sans rang ; un clic ouvre le thème ; l'infobulle imbriquée est gardée.
- **Écartée.** Un bandeau au-dessus de la carte : il prend de la hauteur à une carte qui doit tenir sans défilement
  (décision 46). Les retirer : on perd une lecture construite, vérifiée, et que tu as demandée.
- **Sans réponse.** Je les ajoute à la zone `synthese` dans la spécification, marquées « à valider par T ».
- **Source.** `perimetre-fonctionnel.md`, 4.2 et 4.9.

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

### V2-10. Les libellés des sept thèmes : ceux du registre, ou plus courts ?

- **Ce qu'elle bloque.** Le rail de la salle et la recherche.
- **Le fait.** Les libellés existent et sont publiés : `contenus/dimensions.yaml` donne le nom des sept dimensions,
  repris dans `analyse.json` et `meta.json`, avec les mêmes identifiants que les thèmes de `questions.json`. La
  première version de cette décision disait le contraire (relecture adverse, RA-04). La maquette, elle, affiche des
  libellés plus courts.

  | Thème | Registre (`dimensions.yaml`) | Maquette (`salle.js`) |
  |---|---|---|
  | `population` | Population et âges | Population |
  | `cohesion` | Cohésion sociale et solidarités | Cohésion sociale |
  | `economie` | Économie, emploi et agriculture | Économie et emploi |
  | `logement` | Logement et habitat | Logement |
  | `services` | Services, santé et mobilités | Services |
  | `environnement` | Environnement, foncier et énergie | Environnement |
  | `institutions` | Institutions, finances et gouvernance | Institutions |

- **Proposition.** Garder les libellés du registre partout où il y a la place (titres, recherche, fiches), et les
  formes courtes seulement dans le rail étroit de la carte, avec le libellé complet en infobulle et pour les lecteurs
  d'écran.
- **Écartée.** Remplacer les libellés du registre par les formes courtes : « Économie et emploi » perdrait
  l'agriculture, « Environnement » le foncier et l'énergie. Les libellés du registre sont partagés avec le dossier de
  conception et ne se décident pas ici (`CLAUDE.md`).
- **Sans réponse.** Je garde la proposition, marquée « à valider par T ». La maquette affiche aujourd'hui les formes
  courtes partout ; T0b-16 reprendra les libellés du registre hors du rail.
### V2-28. Le nom d'un élu sur la fiche d'institution (PV15)

- **Ce qu'elle bloque.** La fiche d'institution publique (PU-COMP, cycle 1).
- **Le fait.** La maquette écrit « Élu (voir la fiche du conseil) », sans nom. Le site montre déjà les élus du
  répertoire national des élus, avec leurs fonctions, des initiales et un lien vers leurs déclarations à la HATVP
  (`ATTENTES.md`, 15 novembre). RG31 interdit tout ce qui est personnel sur les pages publiques.
- **Proposition.** Sur la fiche d'institution, la fonction seule (« présidence de la CC ») et un lien vers la fiche du
  conseil, où le site montre déjà les élus en fonction. Le nom n'est pas répété ailleurs.
- **Écartée.** Le nom partout où l'élu agit : chaque relation porterait une donnée nominative de plus, à tenir à jour à
  chaque changement d'élu.
- **Sans réponse.** La fiche reste sans nom, comme dans la maquette.

### V2-34. La frise et les séries : cycle 1 ou cycle 2

- **Ce qu'elle bloque.** Le contenu du cycle 1 (CA-TEMPS, PU-TEMPS).
- **Le fait.** La version 1 plaçait la frise au cycle 2 (inventaire TR40, EA06, EA42). La version 2 la propose au
  cycle 1, parce que la période fait déjà partie du contexte (T0b-15) et que 24 séries sont publiées.
- **Proposition.** La frise et les séries au cycle 1 ; « ce qui a changé » au cycle 3.
- **Écartée.** Garder le cycle 2 : la période resterait dans le contexte sans geste pour la choisir.
- **Sans réponse.** Le cycle 1 se prépare avec la frise, marquée « proposé, à valider par T ».

### V2-35. L'entrée des finances (P6) avant le cycle 3

- **Ce qu'elle bloque.** Le parcours P6 (le financier, U6) au cycle 1.
- **Le fait.** La lentille Finances (LE-FIN) est au cycle 3, alors que les données sont chargées (comptes de l'OFGL) et
  que U6 est servi dès le cycle 1 (`carte-imbrication.md`, 7).
- **Proposition.** Ouvrir P6 au cycle 1 par la disposition Diagnostiquer et les couches financières déjà publiées ;
  la lentille garde le cycle 3.
- **Écartée.** Avancer la lentille au cycle 1 : un module de plus sur le chemin critique.
- **Sans réponse.** P6 entre par Diagnostiquer au cycle 1.

### V2-37. La lentille « Compétences » : colorer la carte, ou ouvrir Acteurs

- **Ce qu'elle bloque.** La disposition Acteurs (DI-ACT) et la lentille LE-COMP au cycle 1.
- **Le fait.** Dans la maquette, activer la lentille fait passer en Acteurs (`salle.js`, intention `lentille`) : la
  lentille et la disposition sont la même chose. La version 1 range les lentilles parmi les capacités accessibles
  depuis n'importe quel contexte (04, 4.2).
- **Proposition.** Une lentille qui colore la carte selon le porteur de la compétence, dans la disposition en cours ;
  Acteurs garde le détail (relations, sources, degrés).
- **Écartée.** Un simple raccourci vers Acteurs : une lentille qui ne serait pas une lentille.
- **Sans réponse.** La maquette garde son comportement ; le cycle 1 construit la lentille qui colore.

### V2-40. « Produire » sans compte (ajoutée le 2 décembre)

- **Ce qu'elle bloque.** Le contenu du cycle 1 et le critère d'acceptation de P5 ; le sort d'une fonction construite
  et vérifiée.
- **Le fait.** L'inventaire (TR47) range la note avant une réunion, le dossier de subvention et les kits dans « Mes
  dossiers » et « Préparer », avec compte, au cycle 2. Aujourd'hui, ils marchent sans compte. Le critère du cycle 1
  (« P5 sans quitter la salle ») s'appuie justement sur la note avant une réunion. Un kit ne garde rien : il n'a pas
  besoin d'un compte.
- **Proposition.** Les kits et les notes restent sans compte, ouverts depuis la salle (zone `exporter`), avec les
  indicateurs regardés déjà cochés. Seul le fait de garder le document produit dans un dossier demande un compte.
- **Écartée.** Tout dans « Mes dossiers » au cycle 2 : une fonction qui marche disparaîtrait pendant au moins un
  cycle, et P5 manquerait son critère.
- **Sans réponse.** Les pages « Produire » restent telles quelles jusqu'au cycle 2 ; rien n'est retiré.
- **Source.** `perimetre-fonctionnel.md`, 4.8 et 7.2.

### V2-44. Le calendrier de l'échelle nationale (ajoutée le 2 décembre)

- **Ce qu'elle bloque.** Le périmètre des cycles 1 et 2 : tuiles, tableaux, coût d'hébergement.
- **Le fait.** Quatre dates se contredisent :
  - « construire national, publier département par département » (D9 de la version 1) ;
  - « extension nationale » au cycle 5 (version 1, 07, 7.8) ;
  - « la région au cycle 2, avec l'échelle nationale » (`reponses-aux-lacunes.md`, 6) ;
  - « C1 (échelle nationale) » pour la virtualisation des tableaux (même document, 7).
- **Proposition.** Séparer trois choses :
  - le référentiel national, qui existe (34 969 communes, 1 255 groupements) ;
  - les valeurs calculées sur toute la France quand la source est nationale, au cycle 2, après les essais G4 et G14 ;
  - l'ouverture département par département, décidée par toi, à partir du cycle 2. Le cycle 5 garde « ouverture à
    tous les départements ».
- **Écartée.** Tout publier en France entière dès le cycle 1 : la relecture experte (H4) et les séances ne portent
  que sur la Côte-d'Or.
- **Sans réponse.** La Côte-d'Or seule jusqu'au cycle 2 ; les tableaux sont quand même prévus pour 35 000 lignes.
- **Source.** `perimetre-fonctionnel.md`, 3.1.

### V2-49. Les données ouvertes : éditeur, licence, personnes (ajoutée le 2 décembre)

- **Ce qu'elle bloque.** Un critère du cycle 1 (les tables de référence publiées) et l'actif « table de référence »
  (`defendabilite.md`).
- **Le fait.** Les compétences résolues, le graphe et les groupes de semblables doivent être publiés en données
  ouvertes au cycle 1. Rien ne dit :
  - qui les publie : sans porteur, personne ne peut le faire au nom d'une organisation, et un compte sur
    data.gouv.fr ne se crée pas sans toi ;
  - sous quelle licence : une partie des sources est sous ODbL (V2-23), qui impose le partage à l'identique ;
  - ce que deviennent les personnes : le graphe contient des élus et leurs mandats ;
  - à quelle cadence.
- **Proposition.** Publier au cycle 1 les trois tables sans aucune personne, à chaque version des données, en
  téléchargement depuis « Sources et méthode » ; Licence ouverte, sauf les tables tirées d'une source sous ODbL ;
  sur data.gouv.fr seulement au nom du porteur.
- **Écartée.** Publier avec les élus : un fichier de personnes se réutilise hors de tout contexte. Publier sous ton
  nom : la table de référence d'un service public n'a pas à dépendre d'une personne.
- **Sans réponse.** Les tables sont produites à chaque version, mais pas publiées.
- **Source.** `perimetre-fonctionnel.md`, 7.3.

### V2-43. « Ce qui a changé » : trois fonctions, trois cycles (ajoutée le 2 décembre)

- **Ce qu'elle bloque.** Le cycle où P10 aboutit : aucun critère d'acceptation ne le dit.
- **Le fait.** « Ce qui a changé » recouvre trois choses : comparer deux dates sur une série ; le journal des
  événements ; « depuis votre dernière visite ». V2-06 et V2-34 mettent le tout au cycle 3. Or P10 entre par « ce qui
  a changé depuis » la date d'entrée dans le programme (06, 6.10), et la frise est proposée au cycle 1.
- **Proposition.** La comparaison entre deux dates au cycle 1, avec la frise ; le journal au cycle 3 ; la dernière
  visite au cycle 3, avec compte. P10 aboutit au cycle 3 ; le cycle 5 y ajoute les objectifs.
- **Écartée.** Avancer le journal au cycle 1 : il demande des sources d'événements datées qui ne sont pas toutes
  chargées.
- **Sans réponse.** Tout reste au cycle 3 (V2-34) ; P10 aboutit au cycle 3.
- **Source.** `perimetre-fonctionnel.md`, 8.4 et 10.1.

### V2-47. Ce qu'on ne sait pas, au-delà des valeurs (ajoutée le 2 décembre)

- **Ce qu'elle bloque.** La justesse de la lecture dès le cycle 1, et la confiance dans la lentille Compétences.
- **Le fait.** Une valeur absente est hachurée, avec sa raison (piste 12, sept états). Une absence d'objet ou de
  relation ne se voit pas : un lieu non posé faute de coordonnées sûres (INV7), un registre couvert en partie (11
  obligations vérifiées sur 43), une source pas encore chargée pour une question. Sur la carte, « rien » se lit « il
  n'y a rien ». La version 1 promet une « carte de ce qu'on ne sait pas » (05, 5.5), l'inventaire une capacité
  transversale au cycle 1 (EA07) ; aucune capacité du référentiel ni aucune zone ne la porte.
- **Proposition.** Une ligne « Ce qu'Atlas ne sait pas encore ici », écrite par modèle de phrase, au niveau ③ de
  chaque question et dans la légende de chaque lentille : lieux non posés, couverture d'un registre, sources à
  charger.
- **Écartée.** Une carte à part de ce qu'on ne sait pas : une vue de plus, loin de la lecture qu'elle corrige.
- **Sans réponse.** La ligne s'ajoute au niveau ③, marquée « à valider par T ».
- **Source.** `perimetre-fonctionnel.md`, 12.1.

### V2-45. Les contacts des institutions (ajoutée le 2 décembre)

- **Ce qu'elle bloque.** La fiche d'institution du cycle 1 et le besoin « savoir qui contacter ».
- **Le fait.** Le site montre la mairie, son adresse, son téléphone et ses horaires (annuaire de l'administration).
  L'inventaire les garde dans la fiche d'objet (TR33), mais la zone `institution` de la spécification ne les prévoit
  pas. L'annuaire donne aussi des noms de responsables, ce que RG31 interdit sur une page publique.
- **Proposition.** Un bloc « Contacter » dans la zone `institution` : adresse, téléphone, site, horaires, avec la
  source et sa date ; aucun nom d'agent ; aucun formulaire ni prise de rendez-vous (INV2).
- **Écartée.** Les noms des responsables de service : ce sont des personnes, pas des rôles électifs.
- **Sans réponse.** Le bloc est ajouté sans aucun nom de personne ; les élus suivent V2-28.
- **Source.** `perimetre-fonctionnel.md`, 4.2.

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

### V2-46. Une liste de suivi sans compte (ajoutée le 2 décembre)

- **Ce qu'elle bloque.** Le suivi avant le cycle 2, et la règle de ce que le navigateur garde.
- **Le fait.** La piste 5 du 19 novembre garde la liste de suivi dans le navigateur de l'agent, sans rien envoyer.
  La version 2 dit « rien n'est mémorisé sans compte » (V2-30) et met « mon suivi » dans Mes dossiers, avec compte
  (V2-06).
- **Proposition.** Permettre une liste locale, créée par un geste explicite, jamais envoyée, effaçable d'un clic, et
  présentée comme telle. Que ce cas se passe de bandeau de consentement est à vérifier auprès de la doctrine de la
  CNIL.
- **Écartée.** Une liste locale sans le dire : l'agent croirait la retrouver sur un autre poste.
- **Sans réponse.** Pas de suivi avant le compte (cycle 2) ; la règle reste entière.
- **Source.** `perimetre-fonctionnel.md`, 8.6.

## 4. Différées (à trancher plus tard, sans bloquer)

| Code | Décision | Quand | Proposition | Écartée | Sans réponse |
|---|---|---|---|---|---|
| V2-14 | Légifrance : fichiers LEGI sans compte, ou API PISTE (compte à créer par toi) | Avant le cycle 3 | Fichiers LEGI : calcul hors ligne, sans quota ni compte | L'API PISTE : un compte et un quota, pour des textes qui changent peu | Les échéances restent « à vérifier » et ne sont pas publiées (H10) |
| V2-15 | Le territoire volontaire pour les données internes (A5) | Avant le cycle 4 | Une intercommunalité de Côte-d'Or, à trouver avec le porteur | Une commune seule : trop peu de données internes pour juger le cycle 4 | Le cycle 4 ne commence pas |
| V2-16 | Symboles proportionnels pour les effectifs (arbitrage C3) | Accepté ; à revoir après les séances | Effectifs seulement, surface proportionnelle | Des aplats pour les effectifs : ils donnent plus de poids aux grandes communes peu peuplées | Les symboles restent tels qu'acceptés |
| V2-17 | La typologie des acteurs en six rôles, jugée faible par toi | Cycle 1 | La remplacer par les sept familles de relations sourcées (`contenus/reseau.yaml`), déjà dans la fenêtre Acteurs | Garder les six rôles : une typologie que tu as jugée faible | Les six rôles restent dans les documents de la version 1, les sept familles dans le site |
| V2-18 | Le nombre de questions dans la décision 45 (25) et dans le registre (27) | Prochaine relecture d'ATTENTES | Corriger la décision 45 d'après le registre (27) | Revenir à 25 questions : il faudrait retirer deux questions publiées | La décision 45 garde son chiffre, avec une note qui renvoie au registre |
| V2-20 | Le code sans usage : `CarteTactique.svelte`, `SchemaLiens`, la route tactique, S306 non lue | Pendant la migration de la carte | Retirer après la parité, dans un commit à part, avec ton accord | Retirer tout de suite : on perdrait une référence avant la parité | Le code reste, sans usage |
| V2-22 | Les ventes immobilières (DVF) sur l'étage public | Avant tout calque DVF | Aucune vente individuelle sur une page publique indexable (conditions de réutilisation de DVF : ni indexation, ni réidentification) ; des agrégats seulement ; durée de conservation à fixer (`recherches/verifications-geographiques.md`) | Les ventes au point sur l'étage public : contraire aux conditions de DVF | Aucun calque DVF |
| V2-25 | Les sources bloquées faute de licence affichée : dotations (S364), bases fiscales (S363, forme B) | Cycle 1 | Selon la CNIL, une information publique se réutilise même sans licence affichée, en citant la source et la date (`recherches/verifications-identite-hebergement-droit.md`). À faire confirmer par un juriste, puis lever le blocage source par source | Attendre une licence affichée par le producteur : délai inconnu | Les deux sources restent bloquées |
| V2-38 | Deux champs nouveaux dans le registre des indicateurs : `representations` et `calcul` (`reponses-aux-lacunes.md`, 7) | Avant le moteur d'analyse (C2) ; T0b-10 peut les prévoir dans les schémas | Les ajouter, au vocabulaire fermé, contrôlés par les schémas | Les déduire du type de l'indicateur à chaque usage : la règle serait éparpillée dans le code | Le registre ne change pas ; les schémas n'ont pas ces champs |
| V2-39 | Deux réglages des méthodes d'analyse : le seuil de corrélation des « facteurs associés », et le nom des communes dans la concentration (`reponses-aux-lacunes.md`, 2) | Avant le moteur d'analyse (C2) | Seuil fixé par toi (seuil statistique) ; communes non nommées sur l'étage public, nommées dans l'atelier | Nommer les communes partout : la phrase deviendrait un classement (RG20) | Les facteurs associés ne s'affichent pas ; la concentration s'affiche sans noms |
| V2-26 | La licence du code (D6) | Accepté (EUPL 1.2) | La recherche confirme que l'EUPL 1.2 et la MIT sont toutes deux autorisées pour un code public ; l'EUPL reste proposée | La MIT : plus courte, mais sans réciprocité | L'EUPL 1.2 s'applique |
| V2-48 | Les leviers : place et cycle (ajoutée le 2 décembre ; piste 10, inventaire EA05, registre `propositions/leviers-brouillon.yaml`) | Avant le cycle 3 | Un levier est un fait de droit : au cycle 3, relu par le juriste avec les obligations (H10), dans la fiche d'institution ; Préparer le reprend au cycle 4. Pour chacun : fondement, décision nécessaire, conditions ; jamais « vous devriez » | Les leviers dans Préparer seulement, au cycle 4 (EA05) : un fait de droit resterait caché derrière un compte | Rien n'est publié ; Atlas dit qui peut agir, pas comment |

## Ce que tu peux me donner, et qui accélère tout

Ces éléments ne sont pas des décisions. Ce sont des pièces que toi seul peux fournir (prompt, section 6) :

- la suite de ton cahier après la section 23, et celle d'`ELEMENTS_1` après la section 5.2 ;
- les pièces du projet de conception sur claude.ai : catalogue du 4 novembre, récits utilisateurs, maquettes ;
- le porteur envisagé, le calendrier, l'équipe et le budget, même approximatifs. Sans eux, le chiffrage reste en jours
  de travail avec Claude, sans calendrier ;
- des agents ou des élus disponibles pour les séances (V2-13).
