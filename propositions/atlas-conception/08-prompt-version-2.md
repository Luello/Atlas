# Prompt pour la version 2 : conception d'ensemble et stratégie de développement avec Claude

**Mode d'emploi pour T.**

1. Relis la section 4 (« Arbitrages »). Chaque ligne porte ma recommandation cochée `[x]`. Coche autre chose, ou
   écris ta réponse après « Ton choix : ». Une ligne laissée telle quelle vaut accord.
2. Remplis la section 6 (« Ce que T fournit ») autant que tu le peux. Une case vide n'empêche pas d'avancer :
   je ferai l'hypothèse indiquée et la signalerai.
3. Dis-moi « Lance le prompt de la version 2 ». Le fichier suffit : tu n'as pas besoin de le recoller. Il est écrit
   pour qu'une session nouvelle puisse aussi le reprendre sans l'historique de la conversation.

---

## 1. Mission

Tu interviens comme architecte logiciel et SIG, architecte de données, designer produit d'applications
professionnelles, spécialiste de l'analyse territoriale et de l'action publique française, et responsable technique.
Tu mobilises ces regards ensemble, pas les uns après les autres. Tu critiques mes choix quand une meilleure solution
existe.

Produis la **version 2 de la conception d'Atlas**. Elle pense l'application entière, **sur le fond et sur la forme,
dans l'imbrication de ses éléments et de ses fonctions**, et elle est indissociable d'une **stratégie de
développement optimisée pour un travail mené avec Claude**. Elle intègre :

- la version 1 (`propositions/atlas-conception/00` à `07`) ;
- l'évaluation que tu en as faite le 26 novembre (section 3 ci-dessous) ;
- mes arbitrages (section 4) ;
- tout ce qui a été demandé depuis le 5 novembre.

Rien n'est développé avant que j'aie validé la version 2. Seules exceptions : les actions que j'autorise
explicitement en section 4.E (git, essais techniques).

## 2. Sources de vérité et invariants

### À lire avant tout

- `CLAUDE.md` (règles du prototype) ;
- `ATTENTES.md` : section 1 (ce que l'application doit être), section 2 (toutes mes demandes), section 3 (mes
  règles), section 4 (décisions 1 à 62), section 5 (ce qui reste à construire) ;
- `propositions/atlas-conception/` (version 1) ;
- `C:\Users\To\Downloads\éléments d'upgrade\ELEMENTS_1.md.txt` et `ELEMENTS_2.md.txt` ;
- mon cahier « Conception systémique… », en sections 1 à 23, dans la conversation du 26 novembre (sa suite, si je
  la fournis, est en section 6) ;
- les quatre références visuelles (dossier 1, section 1.4, de la version 1) ;
- `propositions/sources-et-analyses-par-sous-theme.md` (note des sources, avec l'« État des sources de priorité 1 ») ;
- `propositions/preparation-sources/` ;
- `propositions/navigation-salle.md`, `postes-besoins-fonctions.md`, `salle-des-cartes-v3.md`,
  `salle-des-cartes-lecture-tactique.md`, `carte-tactique.md`, `suite-et-anticipation.md` ;
- les registres de conception (`registres/*.yaml`), `contrats/sources.yaml`, `contenus/*.yaml` ;
- `site/src/lib/atlas.css`, les jetons du système de design.

### Invariants, non négociables

1. **Toutes les sources de données évoquées sont conservées**, chargées ou à charger :
   - les 104 sources sous contrat (`contrats/sources.yaml`) ;
   - celles de mon cahier (INSEE, IGN, BAN, BANATIC, SIRENE, BPE, DGCL, DGFiP, OFGL, répertoire national des élus,
     data.gouv.fr, Géorisques, Géoportail de l'urbanisme, DVF, transport.data.gouv.fr, OpenStreetMap, Légifrance,
     portails locaux) ;
   - celles que tu as ajoutées (FINESS, BPE géolocalisée, référentiel national des bâtiments, cadastre, bassins de
     vie, zones d'emploi, SISPEA, délibérations SCDL, contrats de concession, quartiers prioritaires, qualité de
     l'eau) ;
   - toutes celles de la note des sources ;
   - celles de mes chantiers :
     - presse locale ;
     - BOAMP, Fonds vert, fonds européens ;
     - défaillances de la Banque de France ;
     - les six fiches bloquées : carte des loyers, dotations, professionnels de santé, MaPrimeRénov', demande de
       logement social, bases d'imposition.

   Aucune n'est retirée. Chacune reçoit une place (objet, question, couche, cycle) et un état. Une source
   impossible à intégrer est dite, avec la raison (licence, accès, personnel), jamais supprimée en silence.
2. **Tous les travaux en cours sont conservés** :
   - ce qui est construit (onglet Carte, questions, fenêtre Acteurs, lentille compétences, kits, comparaison, séries,
     101 couches de répartition et le reste) ;
   - ce qui est en attente (section 5 d'`ATTENTES.md`, points 2 à 14 : presse locale, travaux à venir, vie des
     entreprises, kits 3 à 8, obligations, tableau de bord, « quoi de neuf », visages des parlementaires, bâtiments
     en volume, pièces locales, salle unique) ;
   - les décisions 1 à 62.

   La version 2 dit pour chacun : gardé tel quel, transformé (comment), ou déplacé (vers quel cycle).
3. Mes règles de la section 3 d'`ATTENTES.md` et celles de `CLAUDE.md`. Elles changent seulement par mon arbitrage
   explicite (section 4). Entre autres :
   - aucune valeur devinée ;
   - sept états ;
   - un zéro n'est jamais un secret ;
   - aucun classement public ;
   - phrases générées par modèles ;
   - rien de personnel sur les pages publiques ;
   - les registres, les seuils et les règles sont décidés par T.
4. Le système de design Atlas est inchangé : jetons d'`atlas.css`, thème clair. Aucune IA générative dans le
   produit. Tout en français.
5. Tu distingues toujours ce qui existe, ce qui est partiel, ce qui est proposé et ce qui est à vérifier. Tu ne
   prétends jamais avoir lu ce que tu n'as pas lu.

## 3. Les lacunes de la version 1 à combler

### Fond

- Placer **mes chantiers en cours** dans les cycles : presse locale, travaux à venir, kits 3 à 8, tableau de bord, les
  40 sources de priorité 1.
- **Positionner Atlas face aux outils existants** : Observatoire des territoires, statistiques locales de l'INSEE,
  Géoportail, outils du Cerema, observatoires régionaux, offres commerciales. Dire ce qu'Atlas fait mieux,
  autrement ou pas du tout.
- **Les utilisateurs de l'État** : sous-préfet, délégué de l'ANCT, services déconcentrés (fiche « rendez-vous »,
  H11). Le rôle du **porteur** (H13).
- Un **plan de validation avec de vrais utilisateurs** (séances, hypothèses H4 à H14) et des **mesures de succès**.
- **Nuancer** l'argument du nombre de petites communes.
- Un **modèle de contribution** : déclarations vérifiées des collectivités et signalement d'erreurs, avec leur
  certitude et leur modération.
- « Anticiper » : le **calendrier des échéances** (budgétaires, électorales, contrats, documents d'urbanisme).
- **L'organisation et le coût de la maintenance** : sources, règles de droit, contenus des questions.

### Design applicatif

- **Les maquettes** (section 5, livrable L3).
- Le **lien avec les jetons d'`atlas.css`** : typographie, hiérarchie des trois niveaux de lecture, palettes par
  thème, grammaire d'objets (famille, couleur, pictogramme, numéro).
- Le passage du **langage visuel validé** (maquettes isométriques, socles, bandeau, infobulles, fiche ancrée) et des
  **décisions 43 à 61** dans la nouvelle carte.
- Une **grammaire d'interaction** sans double-clic caché, **tactile** comprise, vérifiée contre le comportement
  actuel.
- Le **nombre de dispositions** (section 4.C).
- La **première utilisation**, l'**étage public**, les **exports** (carte avec légende et source, tableau, Word,
  diaporama).
- L'**accessibilité** : focus, annonces des changements de contexte, zoom à 200 %, mouvement réduit.
- La **frontière du compte** : seul ce qui garde des données l'exige.

### Développement

- **Chiffrage** de chaque cycle et de chaque essai.
- **Migration progressive** de la carte (question par question, derrière un interrupteur).
- **Refonte de la chaîne** : des vues par thème vers des objets et des spécifications.
- **Recherche** à l'échelle des millions d'objets, **tâches asynchrones**, **observabilité**, **déploiement**
  (recette et production), **invalidation du cache** par version des données, **licence du code** (ADR-10).
- Un **plan d'essais** : chaque point « à vérifier » devient un essai avec son critère de réussite.
- La **sécurité dès la conception** : analyse de risques avant l'atelier.
- Des **règles contre la dette**, vérifiées automatiquement : taille des fichiers, frontières des modules,
  définition de « terminé ».
- **Les décisions ordonnées** : bloquantes maintenant, ou plus tard, chacune avec ses options rejetées et leurs
  conséquences.

## 4. Arbitrages

Ma recommandation est cochée `[x]`. Une ligne non modifiée vaut accord.

### A. Cadre

- **A1. Nature d'Atlas.** `[x]` Deux étages : public sans compte, atelier avec compte. Le compte n'est exigé que pour
  garder des données (dossiers, pièces internes) ; l'analyse à la demande reste publique.
  `[ ]` Tout derrière un compte. `[ ]` Tout public. Ton choix :
- **A2. Publics prioritaires.** `[x]` Collectivités d'abord (secrétaire de mairie et cadres), État (sous-préfet,
  ANCT) à partir du cycle 2. `[ ]` État d'abord. `[ ]` Les deux dès le cycle 1. Ton choix :
- **A3. Positionnement.** `[x]` Tu fais une recherche documentaire sur le web (outils publics et commerciaux),
  sources citées. Ton choix :
- **A4. Échelle.** `[x]` Construire pour la France (référentiel, tuiles), publier département par département, la
  Côte-d'Or d'abord. Ton choix :
- **A5. Données internes des collectivités.** `[x]` À partir du cycle 4, avec un premier territoire volontaire ;
  hébergement à faire qualifier avant. `[ ]` Plus tôt. Ton choix (territoire volontaire, si tu en as un) :
- **A6. Ordre des cycles.** `[x]` Celui de la version 1 (fondations, lire et relier, analyser et garder, anticiper,
  arbitrer, suivre), revu dans la version 2 d'après le chiffrage et l'analyse de ce qui est difficile à reproduire
  (section 4 bis). Ton choix :
- **A7. Noms.** « Atlas » nomme aujourd'hui le système de design et désormais le produit.
  `[x]` Le produit s'appelle Atlas ; le système de design devient « système de design Atlas » dans les documents.
  `[ ]` Renommer l'un des deux. Documents de référence en français : `[x]` oui. Ton choix :

### B. Fond

- **B1. Posture « agir ».** `[x]` Outiller l'arbitrage sans classer ; enjeux signés, dans l'atelier seulement ;
  aucun score composite. Ton choix :
- **B2. Contribution.** `[x]` Déclarations des collectivités (certitude « déclaré ») et signalement d'erreurs, au
  cycle 2, avec modération. `[ ]` Plus tard. Ton choix :
- **B3. Chantiers en cours pendant la refonte.** `[x]` L'acquisition des données continue en parallèle : presse,
  BOAMP, sources de priorité 1. Ces données servent quelle que soit l'interface. Aucune fonction d'interface
  nouvelle sur l'ancienne carte ; elles attendent le nouveau socle. `[ ]` Tout continue sur l'ancienne carte.
  `[ ]` Tout s'arrête jusqu'au socle. Ton choix :
- **B4. Presse locale (décision 21).** Ce que tu veux en faire : `[ ]` titres et liens par territoire, sans analyse
  `[ ]` autre. Ton choix :

### C. Design

- **C1. Trois espaces** (la salle, mes dossiers, sources et méthode) et des capacités transversales.
  `[x]` Oui. Ton choix :
- **C2. Dispositions.** `[x]` Quatre : Explorer, Diagnostiquer et comparer, Acteurs, Préparer. Les finances sont
  une lentille. `[ ]` Sept (version 1). Ton choix :
- **C3. Symboles proportionnels pour les effectifs**, en exception à « jamais de ronds ». `[x]` Oui, effectifs
  seulement. `[ ]` Non. Ton choix :
- **C4. Gestes.** `[x]` Clic = sélectionner ; bouton « Entrer » ou touche Entrée pour changer de lieu ; sur téléphone,
  toucher = sélectionner, et la feuille du bas propose « Entrer ». Pas de double-clic. Ton choix :
- **C5. Langage visuel validé** (maquettes isométriques, socles, bandeau, fiche ancrée). `[x]` Conservé et porté sur
  la nouvelle carte. Ton choix :
- **C6. Format des maquettes.** `[x]` Pages HTML cliquables dans `propositions/`, sur données réelles (Montbard,
  Dijon, CC du Montbardois), publiées aussi comme page partageable si tu le souhaites. Ton choix :

### D. Technique

- **D1. Carte.** `[x]` MapLibre GL et PMTiles, migration progressive derrière un interrupteur. Ton choix :
- **D2. Stockage et serveur.** `[x]` DuckDB pour la chaîne ; PostgreSQL et PostGIS pour l'atelier ; API en Python.
  Ton choix :
- **D3. Identité.** `[x]` ProConnect et habilitations ; tu vérifies si les élus y ont une identité. Ton choix :
- **D4. Recherche.** `[x]` Index statique pour l'étage public ; recherche plein texte de PostgreSQL pour l'atelier
  (pas de moteur de recherche en plus sans mesure qui le justifie). Ton choix :
- **D5. Hébergement.** Ton choix (ou « à instruire ») :
- **D6. Licence du code (ADR-10).** `[x]` EUPL 1.2. `[ ]` MIT. Ton choix :

### E. Méthode avec Claude, et autorisations

- **E1. Travail non committé.** Le dépôt existe, mais rien n'est committé depuis le 18 novembre à 10 h 44
  (décisions 42 à 62, 114 fichiers). `[x]` Je t'autorise à committer ce travail maintenant, en commits par
  chantier, une fois les tests passés. Ton choix :
- **E1 bis. Sauvegarde distante.** `[x]` Un dépôt privé que je crée moi-même et que je te donne. Tu y pousses après
  chaque séance. `[ ]` Pas de dépôt distant. Ton choix (adresse du dépôt) :
- **E2. Commits.** `[x]` Je t'autorise à committer chaque tâche terminée et vérifiée, sur une branche par chantier,
  sans me demander à chaque fois. Rien n'est poussé vers un dépôt distant sans mon accord.
  `[ ]` Tu me demandes avant chaque commit. Ton choix :
- **E3. Travail en parallèle.** `[x]` Je t'autorise les sous-agents pour la lecture et la relecture larges, et des
  sessions parallèles (chacune dans son propre worktree git) pour des tâches indépendantes, une fois git en place.
  `[ ]` Une seule session, pas de sous-agents. Ton choix :
- **E4. Garde-fous automatiques.** `[x]` Tu proposes puis installes, après mon accord sur la liste :
  - les crochets (hooks) de Claude Code et de git : contrôles, tests rapides, taille des fichiers ;
  - les compétences (skills) du projet pour les gestes répétés : ajouter une source, ajouter une question,
    publier et vérifier ;
  - l'intégration continue en local.

  Ton choix :
- **E5. Mémoire du projet.** `[x]` `ATTENTES.md` (près de 1 000 lignes) est scindé en `docs/vision.md`, un registre
  des décisions et une feuille de route. Ce qui reste dans `ATTENTES.md` : le journal de mes demandes. Ton choix :
- **E6. Rythme des arbitrages.** `[x]` Tu tranches les choix d'interface (« à valider par T ») et tu me soumets les
  décisions par lots, au plus une fois par séance, ordonnées : bloquantes d'abord. Ton choix :
- **E7. Essais techniques avant validation.** `[x]` Je t'autorise des essais jetables, hors du site, pour vérifier
  les points « à vérifier » (MapLibre et PMTiles sur la Côte-d'Or, isochrones de la Géoplateforme, référentiel
  national des bâtiments, coordonnées de la BPE). Aucun compte n'est créé sans mon accord. Ton choix :

## 4 bis. Exigences de qualité (questions de T du 26 novembre au soir)

Ces exigences s'appliquent à tous les livrables. Une exigence non tenue se dit, elle ne se contourne pas.

1. **Couverture des attentes, sans omission.** Une **matrice de couverture** reprend chaque exigence :
   - d'`ELEMENTS_1` et d'`ELEMENTS_2` ;
   - de chaque section de mon cahier (1 à 23) ;
   - de la section 1 d'`ATTENTES.md` ;
   - de chaque position et décision de `00-synthese.md` (D1 à D12).

   Pour chacune : où elle est traitée, comment, et à quel niveau (complète, partielle, reportée avec la raison).
2. **Aucune paresse.** Chaque élément d'interface ou de fonction est spécifié jusqu'au bout :
   - les données qu'il montre et leur source ;
   - ses états : chargement, vide, erreur, indisponible, permission ;
   - ses gestes, à la souris, au clavier et au toucher ;
   - ses liens avec les autres éléments ;
   - son test.

   Aucune formule générique (« intuitive », « fluide », « moderne ») sans sa traduction concrète. Avant chaque
   livraison, une **relecture adverse** par un sous-agent chasse les passages vagues, les affirmations non sourcées
   et les incohérences ; tu corriges ce qu'il trouve et tu me montres la liste.
3. **Au moins dix intérêts directs par élément.** Une **matrice des intérêts** couvre chaque objet, fonction,
   composant d'écran, question et source. Elle liste ses intérêts directs : utilisateurs servis, parcours, questions,
   fonctions qu'il nourrit, décisions qu'il éclaire, documents qu'il alimente, risques qu'il réduit, données qu'il
   valorise. Le seuil visé est de dix. Chaque intérêt renvoie à un parcours, une question, une fonction ou un
   utilisateur nommé, sans remplissage. Un élément sous le seuil est fusionné, enrichi ou justifié en une phrase.
4. **Décisif et difficile à reproduire.** Une section analyse ce qu'un développeur seul, aidé d'une IA, pourrait
   refaire en deux jours (une carte et des graphiques sur données ouvertes) et ce qu'il ne pourrait pas refaire, par
   exemple :
   - le graphe institutionnel vérifié, avec ses sources et ses dates ;
   - les règles relues par un juriste et par T ;
   - plus de cent contrats de sources tenus à jour et contrôlés ;
   - la méthode de comparaison validée par un expert ;
   - les questions écrites par métier ;
   - les déclarations des collectivités ;
   - la profondeur historique des versions ;
   - la confiance (provenance, homologation) ;
   - l'adoption par un porteur public ;
   - l'insertion dans les documents de travail des agents.

   Pour chaque fonction, dire si elle est reproductible en deux jours et pourquoi. **Les actifs difficiles à
   reproduire passent en tête de la feuille de route.**
5. **Un plan de développement optimisé et mesuré** :
   - une mesure de départ de la boucle de développement actuelle (tests : 9 minutes ; publication : 5 minutes ;
     nombre de résumés de contexte par séance) et des cibles chiffrées ;
   - le chemin critique, avec des durées estimées ;
   - ce qui se fait en parallèle, et dans quelles sessions ;
   - un essai d'orchestration réel (deux sessions parallèles sur deux tâches indépendantes, mesurées) avant de
     généraliser.
6. **Une recherche approfondie sur l'orchestration de Claude**, sources citées :
   - la documentation d'Anthropic sur Claude Code : mémoire et `CLAUDE.md`, sous-agents, compétences, crochets,
     sessions parallèles en worktrees, mode sans interface pour l'intégration continue, gestion du contexte, modes
     de permission ;
   - les retours d'expérience publiés sur le développement de grandes applications avec des agents.

   Chaque recommandation de la stratégie (L2) dit d'où elle vient : documentation, retour d'expérience ou mesure
   faite ici.
7. **Une architecture globale maquettée, pas seulement décrite.**
   - Un schéma d'architecture navigable : chaîne, stockages, API, étage public, atelier, modules, flux de données et
     de contexte.
   - Les maquettes d'écrans de L3 reliées à ce schéma : chaque zone d'écran renvoie au module et aux données qui la
     servent.

## 5. Livrables attendus, dans l'ordre

- **L1. Conception, version 2** (`propositions/atlas-conception/v2/`). Elle reprend la version 1 et comble tout le
  point 3. Elle contient en plus :
  - **la carte d'imbrication** : une matrice objets × questions × capacités × espaces × cycles, et un schéma.
    Pour chaque fonction, d'où viennent ses données, de quelles autres fonctions elle dépend, lesquelles elle
    nourrit. C'est la pièce qui montre que l'application est pensée comme un tout.
  - **l'inventaire de conservation** : chaque source et chaque travail en cours, avec sa place et son état
    (invariants 1 et 2).
  - **les décisions ordonnées** : bloquantes ou différées, avec leurs options et conséquences ;
  - **la matrice de couverture des attentes**, **la matrice des intérêts** et **l'analyse de ce qui est difficile à
    reproduire** (section 4 bis) ;
  - **le schéma d'architecture globale**, navigable.
- **L2. Stratégie de développement avec Claude** (`v2/developpement-avec-claude.md`). Elle couvre au moins :
  - **l'unité de travail** : une tâche tient dans une session, avec un contrat, des tests et une vérification ;
    gabarit de tâche ; définition de « terminé » ;
  - **la mémoire du projet** : ce que Claude lit à chaque session et dans quel ordre ; des `CLAUDE.md` par
    module ; des documents courts et à jour ; l'état écrit dans des fichiers plutôt que dans la conversation, pour
    survivre aux résumés de contexte ;
  - **l'économie de contexte** : des fichiers courts (un composant de 6 000 lignes coûte cher à chaque lecture),
    des index, des contrats lisibles ;
  - **le parallélisme** : sessions en worktrees par module, contrats d'abord pour éviter les conflits, ordre de
    fusion, rôle des sous-agents (lecture, relecture, revue de code) ;
  - **la vérification autonome** : tests rapides par marqueurs, chaîne de test accélérée (aujourd'hui 9 minutes),
    publication partielle par thème (aujourd'hui 5 minutes en entier), captures cartographiques automatiques
    aux trois largeurs, vérification dans le navigateur ;
  - **les garde-fous** : crochets, compétences du projet, tests d'architecture, contrôles des registres ;
  - **les rôles** : ce que tranche Claude, ce que tranche T, ce que valident un juriste ou un expert ; comment les
    décisions circulent ;
  - **le choix du niveau d'effort et du modèle** selon la tâche : conception, code mécanique, relecture ;
  - **les risques propres** au développement par agent (dérive, duplication, confiance excessive) et leurs
    parades.
- **L3. Maquettes cliquables** sur données réelles, dans les jetons d'Atlas :
  1. la salle, en disposition « Explorer » puis « Diagnostiquer », à 1 440 px ;
  2. la fiche d'une institution avec la lentille compétences ;
  3. la salle sur téléphone (375 px).

  Elles ne branchent rien sur le site.
- **L4. Plan d'essais** : chaque point « à vérifier », son essai, son critère de réussite, son coût.
- **L5. Cycle 0 bis découpé** en tâches de la taille d'une session, avec leurs dépendances et leur ordre de passage.

**Critères d'acceptation de l'ensemble** :

- chaque source et chaque travail en cours apparaît dans l'inventaire ;
- chaque lacune du point 3 est traitée ou explicitement reportée ;
- chaque affirmation non vérifiée est marquée ;
- les maquettes tiennent sans défilement de page aux trois largeurs ;
- le chiffrage tient compte de ce qui existe déjà ;
- aucune exigence de la matrice de couverture n'est sans réponse ;
- aucun élément n'est sous le seuil des intérêts sans justification ;
- la relecture adverse a été faite, et ses trouvailles sont corrigées ou expliquées ;
- chaque recommandation sur l'orchestration de Claude est sourcée ;
- tout ce qui est livré est committé.

## 6. Ce que T fournit

- [ ] La suite de mon cahier après la section 23 (et la fin d'`ELEMENTS_1` après la section 5.2), s'il y en a une.
- [ ] Les pièces du projet de conception sur claude.ai utiles ici (catalogue du 4 novembre, récits utilisateurs,
  maquettes), en fichiers dans le dépôt. Sinon : tu t'en tiens aux registres du dépôt.
- [ ] Le porteur envisagé (ANCT, autre, inconnu), le calendrier, l'équipe et le budget, même approximatifs.
  Sinon : chiffrage en jours de travail avec Claude, sans calendrier.
- [ ] Des agents ou des élus disponibles pour des séances de test. Sinon : un protocole prêt à l'emploi.
- [ ] Les contraintes d'hébergement connues. Sinon : à instruire.
- [ ] Ta réponse sur la presse locale (B4) et les décisions de la section 4 d'`ATTENTES.md` que tu veux trancher
  maintenant.

## 7. Façon de travailler pendant la mission

- **Lire avant d'écrire.** Vérifier les faits dans le code, les données et, pour les sources extérieures, sur le
  web (sources citées). Marquer « à vérifier » ce qui ne l'est pas.
- **Tenir `ATTENTES.md` à jour** à chaque étape ; consigner mes arbitrages dans la section 3 (règles) ou 4
  (décisions).
- **Questions.** Ne me poser que les questions bloquantes ; pour le reste, trancher, le signaler « à valider par
  T » et avancer.
- **Ordre de livraison.** Livrer L1 et L2 d'abord, puis L3, puis L4 et L5, en me montrant chaque livrable dès qu'il
  est prêt.
- **Ce qui ne se fait pas pendant la mission** : modifier le site, un registre, un seuil ou une règle ; créer un
  compte ; contacter quelqu'un ; pousser vers un dépôt distant autre que celui que j'aurai donné en E1 bis.
