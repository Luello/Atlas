# 7. Architecture logicielle, performances, méthode et feuille de route

## 7.1 Trois architectures comparées

| Architecture | Pour | Contre | Verdict |
|---|---|---|---|
| **Monolithe modulaire** (un service, des modules aux frontières strictes) | Une seule base de code et un seul déploiement. Le coût marginal d'une fonction est faible. Adapté à une petite équipe et à des agents de développement. | Il faut tenir la discipline des frontières | **Recommandé pour le service** |
| **Distribuée** (microservices) | Mise à l'échelle séparée par service | Exploitation lourde, cohérence difficile, aucun besoin démontré à cette volumétrie | Non |
| **Hybride sobre** | Chaque étage a le bon outil | Trois choses à déployer | **Recommandé pour l'ensemble** |

L'hybride sobre se compose de trois pièces :

1. **La chaîne de données** : Python et DuckDB, par lots, reproductible. Elle existe.
2. **Le site public statique** : SvelteKit et fichiers pré-calculés, servis par un CDN. Il existe ; il garde les
   performances (H2) et ne dépend d'aucun serveur.
3. **L'atelier** : un monolithe modulaire. Une API en Python, qui réutilise les modules de la chaîne et le moteur
   analytique. PostgreSQL avec PostGIS pour les objets, les relations, les comptes, les dossiers et les requêtes
   spatiales. Les mêmes composants SvelteKit, rendus par un serveur.

**Pourquoi l'API en Python** plutôt que des points d'entrée SvelteKit en Node : les calculs, les contrats, les vues et
les tests existent déjà en Python. Les dupliquer en JavaScript créerait deux vérités. **À trancher par T** : un seul
langage côté serveur, Python.

## 7.2 Les modules et leurs frontières

| Module | Responsabilité | Interface | Peut dépendre de |
|---|---|---|---|
| `referentiel` | Géographie par millésime, passages de codes, nomenclatures | Fonctions et tables | — |
| `sources` | Contrats, acquisition, verrou, contrôles | `acquerir`, `verifier` | `referentiel` |
| `entites` | Objets par famille, contrat commun | Tables et schémas | `referentiel` |
| `relations` | Table des relations, règles de calcul, certitudes | Tables, `chemin`, `voisinage` | `entites` |
| `indicateurs` | Registre, valeurs, règles d'agrégation et de comparabilité | Tables, schéma du registre | `referentiel` |
| `analyses` | Opérations et spécifications (dossier 5) | `executer(spec, contexte)` | `indicateurs`, `entites`, `relations` |
| `cartographie` | Tuiles, styles, légendes, aperçus | Fichiers PMTiles, styles JSON | `referentiel`, `indicateurs` |
| `publication` | Site public statique | Fichiers JSON | Tout ce qui précède |
| `service` | API de l'atelier | OpenAPI (ENF11) | `analyses`, `dossiers`, `identite` |
| `dossiers` | Données utilisateur cloisonnées | Tables | `identite` |
| `identite` | ProConnect, organisations, rôles | Jetons, droits | — |
| `site/contexte` | État partagé du navigateur (dossier 4, section 4.6) | Magasin, intentions | — |
| `site/composants` | Composants métier (7.5) | Contrats de données | `site/contexte` |

**La règle** : les dépendances vont dans un seul sens, de l'infrastructure vers le domaine, puis vers l'analyse,
l'API et la présentation. Un test vérifie qu'aucun module n'importe un module situé plus haut que lui.

**L'API** : des ressources en lecture (territoires, objets, relations, valeurs) et un point `analyses` qui reçoit une
spécification. Chaque réponse porte la version des données. Une API REST décrite en OpenAPI suffit, sans GraphQL.

## 7.3 La carte, la décision la plus difficile à corriger plus tard

- **Abandonner le rendu SVG maison pour MapLibre GL JS.** C'est une bibliothèque libre, en WebGL ; elle tranche
  l'ADR-05 et l'ADR-14. Les quatre composants de carte actuels deviennent **un seul**.
- **Des tuiles vectorielles PMTiles statiques** : un fichier par famille de géométries, servi par plages depuis le
  CDN, sans serveur de tuiles. Elles sont produites par la chaîne et simplifiées à chaque niveau de zoom.
- **Les géométries d'un côté, les valeurs de l'autre.** Les tuiles portent seulement les contours et les
  identifiants. Les valeurs d'un indicateur arrivent dans un petit fichier (code → valeur, état) et s'appliquent
  par état d'objet (feature-state). On ne régénère pas les tuiles pour chaque indicateur. Pour la France entière,
  un indicateur communal tient en quelques centaines de Ko compressés (ordre de grandeur, à mesurer).
- **Le fond** : le Plan IGN en tuiles vectorielles de la Géoplateforme, avec un style refait aux couleurs du système
  de design Atlas, ou le plan BD TOPO actuel converti en tuiles. On garde les règles de T : vrais découpages,
  aplats, molette sans Ctrl, survol lu sur le côté.
- **L'accessibilité** : la carte WebGL a son équivalent en liste et en tableau (RGAA, dossier 4, section 4.10).

## 7.4 Volumétrie et budgets de performance

**Ordres de grandeur pour la France**, à vérifier avant le dimensionnement :

| Famille | Volume | Où |
|---|---|---|
| Communes | 34 969 (référentiel 2026, vérifié) | Tuiles |
| IRIS | environ 50 000 | Tuiles |
| Carreaux de 200 m | quelques millions | Tuiles, haut zoom seulement |
| Établissements SIRENE actifs | de l'ordre de 10 à 15 millions | Base de l'atelier, tuiles regroupées |
| Bâtiments BD TOPO | plusieurs dizaines de millions | Tuiles, palier des rues seulement |
| Adresses BAN | environ 25 millions | Service de géocodage, pas en base |
| Relations | quelques centaines de milliers au plus | Base de l'atelier |

**Le poste de référence** : un PC administratif à 4 cœurs, 8 Go de mémoire, Edge ou Chrome récent, réseau à
10 Mbit/s ; un téléphone de milieu de gamme pour la lecture publique.

| Mesure | Budget | Comment le vérifier |
|---|---|---|
| Fiche publique, mobile | LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1 (ENF01) | Lighthouse et vraie fenêtre (existe) |
| Salle, premier affichage utile, poste de référence | ≤ 2 s | Trace de performance automatisée |
| Changer de couche ou de période | ≤ 300 ms | Idem |
| Changer de lieu | ≤ 500 ms | Idem |
| Analyse à la demande | ≤ 2 s ; au-delà, tâche asynchrone avec progression | Mesure côté serveur |
| Mémoire de l'onglet | ≤ 500 Mo à l'échelle de la rue | Profil mémoire |

**Les décisions structurelles à prendre tôt**, parce qu'elles coûtent cher à défaire :

- les identifiants ;
- la séparation géométries et valeurs ;
- la version des données dans chaque réponse ;
- le modèle de contexte ;
- la table des relations ;
- la bibliothèque de carte ;
- le modèle d'identité et de cloisonnement par organisation.

Le reste (cache, vues matérialisées, virtualisation des tableaux) s'optimise quand une mesure le montre.

## 7.5 Les composants métier

Ils sont construits sur les trois contrats de données du dossier 5 : table territoriale, collection d'objets,
graphe. Une famille de données nouvelle qui respecte un contrat obtient sans réécriture la carte, la fiche, le
filtre, la comparaison, l'export et la provenance.

| Composant | Contrat | Existe aujourd'hui comme |
|---|---|---|
| Sélecteur territorial et fil d'Ariane | Territoires | `FilAriane`, `Recherche` |
| Gestionnaire de couches | Table, objets | Dispersé dans `SalleDesCartes` |
| Fiche d'objet (une seule, par famille) | Objets, graphe | Fiche ancrée, fenêtres |
| Panneau à trois niveaux | Table | « L'essentiel » |
| Comparateur | Table | `PageComparaison`, `Ecarts` |
| Explorateur du temps (frise) | Table | `Courbe`, `Tendance` |
| Graphe relationnel et matrice | Graphe | `FenetreActeurs`, `ChaineActeurs` |
| Tableau analytique | Table | `Tableau`, `Grille` |
| Inspecteur de provenance | Toutes | `Provenance`, `BadgeFiabilite`, `Methode` |
| Éditeur de filtres | Table, objets | — |
| Outil d'analyse spatiale | Objets | — |
| Gestionnaire de scénarios | Table | — |

**La limite de la généricité** : pas de « composant universel » configuré par un fichier. Chaque composant connaît un
seul contrat. Les questions et leurs lectures restent des **contenus** écrits (`sous-themes.yaml`), pas du code.

## 7.6 Sécurité et gouvernance

| Besoin | Proposition |
|---|---|
| Organisations | Une collectivité ou un service = une organisation. Ses membres viennent de ProConnect (ADR-08, H12). |
| Rôles | Lecteur, contributeur, administrateur d'organisation ; mainteneur des référentiels (pour l'équipe Atlas) |
| Espaces | Dossiers privés, partagés dans l'organisation, partagés entre organisations (MOD18) |
| Cloisonnement | Sécurité par ligne dans PostgreSQL, sur l'organisation ; tests qui tentent de lire chez le voisin |
| Historique et journalisation | Toute modification datée et attribuée ; journal des accès aux pièces internes |
| Traçabilité des analyses | Spécification, versions des données et du code gardées avec chaque résultat |
| Données personnelles | Minimisation (dossier 2, section 2.6), registre des traitements, analyse d'impact dès les pièces internes |
| Documents internes | Stockage chiffré, jamais mêlé aux données publiques (dossier 3) |
| Sauvegarde et continuité | Perte maximale 24 h, reprise en 4 h (ENF09) ; l'étage public est reconstructible depuis la chaîne |
| Réversibilité | Export complet d'un dossier et des données d'une organisation en formats ouverts (ENF11) |
| Hébergement | Un hébergeur qualifié pour le secteur public. Le niveau exigé (homologation, éventuelle qualification SecNumCloud) dépend des pièces internes reçues : **à faire vérifier par un spécialiste** |
| Accessibilité | RGAA 4.1 visé, audit externe avant ouverture (ENF05) |

Je ne garantis aucune conformité juridique (RGPD, RGAA, homologation) sans l'avis d'un spécialiste.

## 7.7 La méthode de développement

- **Avant tout : committer le travail en cours.** Le dépôt existe (80 commits), mais rien n'est committé depuis le
  18 novembre à 10 h 44, et aucun dépôt distant ne sert de sauvegarde. C'est la première tâche du cycle 0 bis, et
  elle attend ton accord. *Corrigé le 26 novembre : la première version disait à tort qu'aucun dépôt n'existait.*
- **Un dépôt unique, découpé** : `chaine/` (l'actuel `proto/`), `service/`, `site/`, `contrats/`, `registres/`,
  `contenus/`, `docs/`.
- **Les contrats d'abord.** Schémas des objets et des réponses en JSON Schema, générés depuis Python, d'où l'on
  produit les types du site. Un changement de contrat casse un test des deux côtés.
- **Des décisions écrites.** Toute décision de structure passe par une ADR, dans le registre `decisions.yaml` qui
  existe (ADR-12).
- **Des tests à cinq étages** :
  - unitaires (il y en a 516) ;
  - intégration de la chaîne sur données synthétiques (existe) ;
  - parcours de bout en bout dans un navigateur (Playwright) ;
  - **non-régression cartographique** : capture de la carte sur des vues de référence, comparée avec une tolérance ;
  - qualité des données (contrôles H3 et H4, anomalies : existent).
- **Un environnement reproductible** : versions de Python, de Node et des dépendances verrouillées ; une commande
  pour tout installer (`taches.py installer` existe).
- **Une intégration continue** à chaque modification : contrôles, tests, construction du site, mesure de
  performance, détection des duplications.
- **Pour plusieurs agents ou développeurs** :
  - un module a un propriétaire ;
  - on change un contrat avant le code qui l'utilise ;
  - pas de modification d'un registre, d'un seuil ou d'une règle sans T (règle en place) ;
  - `ATTENTES.md` reste le journal des demandes.

### Les documents de référence, sans redondance

Ton cahier propose onze documents. Plusieurs existent déjà sous un autre nom. Une seule vérité par sujet, et les vues
sont générées plutôt que recopiées. Je propose des noms en français, comme le veut `CLAUDE.md` (décision D11).

| Proposé | Ce qui existe | Proposition |
|---|---|---|
| PRODUCT_VISION | `ATTENTES.md`, section 1 | `docs/vision.md`, tiré de la synthèse de ce dossier ; ATTENTES garde le journal |
| ARCHITECTURE | README, « Organisation du dépôt » | `docs/architecture.md` (dossier 7) |
| DOMAIN_MODEL | — | `docs/modele.md` (dossier 2) |
| DATA_CONTRACTS | `contrats/sources.yaml` | Le YAML reste la vérité ; la documentation en est générée |
| UX_PRINCIPLES | `ATTENTES.md`, section 3 | `docs/experience.md` (dossier 4) ; les règles de T restent dans ATTENTES |
| MAP_ARCHITECTURE | — | Dans `docs/experience.md` et `docs/architecture.md`, pas un document de plus |
| ANALYTICS_ENGINE | — | `docs/analyses.md` (dossier 5) |
| DATA_SOURCES | `contrats/`, note des sources par sous-thème | Générée depuis les contrats |
| ROADMAP | `ATTENTES.md`, section 5 | **Une seule** feuille de route : ATTENTES section 5, réécrite d'après 7.8 |
| DEVELOPMENT_RULES | `CLAUDE.md` | `CLAUDE.md` reste la référence |
| ADR/ | `registres/decisions.yaml` | Le registre existe (ADR-12) |

## 7.8 La feuille de route : fondations, capacités, dépendances

**Ma critique du séquencement proposé.**

- L'**intelligence institutionnelle** (ton cycle 3) est ce qui distingue Atlas d'un SIG ou d'un observatoire. Elle
  est déjà à moitié construite et sert les dix parcours : je la place au **cycle 1**.
- **Mes travaux** (ton cycle 5) sert huit parcours sur dix et demande les comptes : je place les **comptes et les
  dossiers au cycle 2**.
- **Piloter** dépend de données internes et d'un partenaire porteur (H13) : il reste en dernier, conditionnel.

| | **Cycle 0 bis : fondations** | **Cycle 1 : lire et relier** | **Cycle 2 : analyser et garder** | **Cycle 3 : anticiper** | **Cycle 4 : préparer les arbitrages** | **Cycle 5 : suivre** |
|---|---|---|---|---|---|---|
| **Objectifs** | Dépôt git ; modèle et contrats ; table des relations ; contexte partagé ; carte MapLibre et PMTiles **à parité** avec la salle actuelle ; tests cartographiques | Zoom sémantique jusqu'à l'IRIS et aux carreaux ; recherche unifiée ; fiche d'objet unique ; lentille compétences et chaînes vérifiables ; synchronisation carte, panneau et graphique ; comparaison simple | Moteur analytique (spécifications) ; populations concernées, distances, isochrones ; frise ; comptes ProConnect ; dossiers ; fiche de preuve | Signaux validés ; registre des obligations ; « ce qui a changé » ; projections ; simulation de seuils | Options, critères et poids de l'utilisateur ; sensibilité ; scénarios ; pièces internes | Projets, budgets, objectifs, réalisations ; dossiers entre organisations ; extension nationale |
| **Prérequis** | Ton accord sur ce dossier | Cycle 0 bis | Cycle 1 ; raccordement ProConnect | Décision 5 (obligations) ; règles validées par T | Cycle 2 ; décision D4 | Données internes ; porteur public (H13) |
| **Réutilise** | Chaîne, registres, contenus, composants | Questions, lectures, relations, groupes de semblables | Carreaux, IRIS, flux, kits | Points d'attention, anomalies, projections | Moteur, dossiers | Tout |
| **À développer** | Tuiles, magasin de contexte, schémas | Recherche, fiche, synchronisation | API, base de l'atelier, identité | Journal d'événements, moteur de règles | Éditeur d'options | Suivi, collaboration |
| **Données à charger** | — | BAN, bassins de vie, zones d'emploi | BPE géolocalisée, FINESS | Légifrance, dotations | Pièces locales | Données internes |
| **Risques** | Perdre la parité visuelle ; sous-estimer le travail de style | Surcharge du graphe | Homologation, coût d'exploitation | Erreurs de droit | Pris pour une recommandation | Données internes absentes |
| **Complexité** | Élevée | Moyenne | Élevée | Moyenne | Moyenne | Élevée |
| **Critères d'acceptation** | Montbard et Dijon identiques à l'onglet Carte actuel ; budgets de 7.4 tenus ; un seul composant de carte | Les parcours 3, 4 et 5 se font sans quitter la salle ; chaque lien affiche sa source | Les parcours 1, 2 et 6 aboutissent à un export sourcé | Aucun signal sans règle publiée ; relecture d'un juriste faite | Poids et hypothèses toujours visibles ; aucun classement public | Un premier territoire pilote avec ses données |
| **Tests** | Captures cartographiques, contrats, performance | Bout en bout sur les parcours | Cloisonnement, charge, reprise d'un dossier | Jeux de règles de référence | Sensibilité, reproductibilité | Réversibilité |
| **Valeur métier** | Aucune visible, mais tout en dépend | « Qui peut agir ici, sur quoi, avec quelles preuves » | Des documents de travail prêts | Ne rien rater | Des arbitrages argumentés | Le suivi |

**Le chemin critique** : identifiants et contrats → table des relations et contexte → carte MapLibre et PMTiles →
fiche d'objet et recherche → API et base de l'atelier → identité ProConnect → dossiers → moteur analytique.

Quatre **dépendances extérieures** peuvent le bloquer :

- le raccordement à ProConnect (H12) ;
- un porteur public (H13) ;
- un juriste pour les circuits et les obligations ;
- l'expert de la Côte-d'Or (H4).
