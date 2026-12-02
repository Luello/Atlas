# Positionnement d'Atlas face aux outils existants

Recherche documentaire menée les 26 et 27 novembre 2026, à la demande de T (prompt v2, section 3). Elle décrit
l'existant tel que je l'ai lu ; elle ne décide rien. Les choix (porteur, design, priorités) restent à T.

## 0. Méthode et limites

- **Ce que j'ai fait** : recherches web et lecture des pages publiques des éditeurs (pages d'accueil, présentations,
  conditions d'utilisation, textes officiels). Chaque fiche donne l'URL consultée et la date de consultation.
- **Ce que je n'ai pas fait** : aucun compte créé, aucun formulaire rempli, aucune démonstration commerciale
  demandée. Les outils derrière un compte (tableau de bord financier de la DGFiP, Collectiv'Finances, offres
  payantes) sont décrits **d'après leur présentation publique**, pas d'après un usage réel.
- **Lecture indirecte** : les pages ont été lues par un outil de récupération qui les résume. Une date « non
  visible » veut dire que la page lue n'en affichait pas, pas qu'elle n'existe pas. Les points décisifs (DSFR, RGAA)
  sont recoupés sur au moins deux sources, dont une officielle.
- **Noms non confirmés** : les outils cités dans la commande que je n'ai pas pu rattacher à un éditeur réel sont
  listés à part (section 4.9). Je ne leur prête aucune fonction.
- **Paraphrase** : au plus une citation courte par source, entre guillemets.

## 1. Résumé

**Le paysage.** L'État publie beaucoup, gratuitement et sans compte : indicateurs (Observatoire des territoires,
INSEE), fonds de carte (IGN), urbanisme (GPU), risques (Géorisques), foncier (Cerema), finances (OFGL, DGFiP), aides
(Aides-territoires), intercommunalité (BANATIC). Chaque outil couvre **un domaine** et suit la même grammaire :
choisir un indicateur, puis le cartographier ou le tabuler. Le marché vend des **moteurs** (Géoclip, Articque, Esri,
Opendatasoft) et des **prestations** (Compas, bureaux d'études). Il ne vend pas une connaissance commune et toute
faite.

**Les trois concurrents les plus proches.**

1. **L'Observatoire des territoires de l'ANCT et sa cartographie GéOT** : l'institution en place, plus de 500 à
   700 indicateurs, portraits, zonages des programmes, données ouvertes. Atlas ne gagnera pas sur l'étendue.
2. **Les outils de l'INSEE** (Statistiques locales, Dossier complet, Comparateur de territoires) : la source première,
   avec le secret statistique, la comparaison libre et l'infracommunal.
3. **Les Fiches territoriales de l'ANCT** (Incubateur des territoires) : la plus proche par la forme (une fiche
   générée par territoire, sur le DSFR, en code libre), mais limitée aux programmes de l'agence.

À surveiller : **Open Collectivités** de la DGCL, annoncé avec des fiches de données clés par collectivité, que je
n'ai pas pu ouvrir. À l'étranger, **Explore Local Statistics** de l'ONS montre qu'un institut national publie des
« zones semblables » à méthode écrite.

**Ce qu'Atlas apporte en propre** (section 7) : la réponse à « qui tient la compétence ici », un réseau des acteurs
sourcé et gradué, une comparaison aux territoires semblables à méthode publiée et relue, le tout lu par questions avec
l'état de chaque valeur. Ces colonnes sont vides en France.

**Ce qui fait sa valeur** (section 8) : des actifs humains (relecture juridique, relecture experte, documentation du
graphe, contrats de sources, porteur public) plutôt que l'interface, qu'un développeur aidé d'une IA imite en deux
jours.

**DSFR et RGAA** (section 9) : le RGAA s'impose à Atlas quel que soit son porteur public, atelier compris ; la
dispense des cartes suppose un équivalent accessible. Le DSFR et le domaine `.gouv.fr` s'imposent si l'État ou un
opérateur comme l'ANCT le porte, avec un agrément préalable du SIG : il faut alors aligner `atlas.css` sur les
fondamentaux du DSFR. Une collectivité porteuse garde son propre design, mais ne doit pas utiliser la marque de
l'État.

## 2. Outils publics nationaux

### 2.1 Observatoire des territoires (ANCT) et sa cartographie GéOT

| | |
|---|---|
| Éditeur | Agence nationale de la cohésion des territoires (ANCT), pôle Analyse et diagnostics territoriaux, qui assure le secrétariat permanent de l'Observatoire. |
| Public | Ouvert à tous ; vitrine d'un réseau de partenaires de l'observation (État, collectivités, agences d'urbanisme, observatoires régionaux). |
| Prix | Gratuit. Un compte facultatif (« Mon compte ») ouvre un espace personnel. |
| Échelle | France entière, de la commune à l'Europe : plus de 30 échelons selon les présentations (communes, intercommunalités, départements, régions, zonages d'étude, quartiers de la politique de la ville, littoral, transfrontalier, outre-mer). |
| Ce qu'il fait | Cartographie interactive (GéOT) de plus de 500 à 700 indicateurs selon les pages (le chiffre grandit) ; zonages et périmètres des programmes de l'ANCT (Action cœur de ville, Petites villes de demain, Territoires d'industrie, etc.) ; « portraits et comparaisons de territoires » ; indicateurs en données ouvertes ; outils de diagnostic thématiques ; Kiosque de publications, rapport annuel, baromètre de la cohésion des territoires ; Visiothèque de cartes réutilisables ; annuaire et « Carrefour » des observatoires. Exports de cartes et de tableaux. |
| Technique | GéOT repose sur **Géoclip** (Ciril GROUP) : l'Observatoire publie lui-même des actualités sur les mises à jour « geoclip », et Ciril GROUP cite l'Observatoire comme client. |
| Forces | Référence nationale de l'État ; profondeur des indicateurs et des zonages ; données ouvertes ; méthodes et lexique publiés ; légitimité auprès des préfectures et des collectivités. |
| Limites | Outil de **statisticien** : on choisit un indicateur, puis on cartographie ; pas de question formulée en langage de métier ni de lecture rédigée par territoire. Pas de graphe des acteurs, pas de « qui tient la compétence » (sauf zonages de programmes). Comparaison visuelle ou par portraits, sans groupe de territoires semblables explicité. Affichage de l'état de chaque valeur (secret, absence, fiabilité) non vérifié. Déclaration d'accessibilité encore fondée sur le RGAA 3 de 2017 (section 9.2). |
| Mise à jour visible | Pas de date affichée sur la page d'accueil ; les fichiers publiés indiquent une mise à jour de GéOT en octobre 2026 et des publications en novembre 2026 (dates déduites des chemins de fichiers). |
| Consulté | https://www.observatoire-des-territoires.gouv.fr/ et https://www.observatoire-des-territoires.gouv.fr/lobservatoire-et-ses-missions, le 26 novembre 2026. |

### 2.2 INSEE : Statistiques locales, Dossier complet, Comparateur de territoires, cartographie infracommunale

| | |
|---|---|
| Éditeur | INSEE. |
| Public | Tous publics ; très utilisé par les agents des collectivités et les bureaux d'études. |
| Prix | Gratuit, sans compte pour la consultation. |
| Échelle | France entière ; zonages administratifs (commune à région), zonages d'étude (aires, unités urbaines, zones d'emploi, bassins de vie), infracommunal (IRIS, carreaux de 200 m et 1 km, quartiers de la politique de la ville). |
| Ce qu'il fait | **Statistiques locales** : cartes interactives, tableaux, graphiques et fiches de synthèse, zones personnalisées dessinées sur la carte, import de ses propres données (outil construit lui aussi sur Géoclip, d'après Ciril GROUP). **Dossier complet** : tableaux et graphiques par thème pour un territoire. **Comparateur de territoires** : une trentaine d'indicateurs synthétiques côte à côte pour plusieurs territoires. **Cartographie infracommunale** : IRIS, carreaux, export de la zone choisie. **Catalogue** de jeux de données téléchargeables et accès par API (Melodi). |
| Forces | Source première pour la démographie, le logement, les revenus, l'emploi, les établissements ; secret statistique appliqué par le producteur ; documentation et millésimes explicites ; gratuité totale. |
| Limites | Pas de lecture rédigée ni de questions de métier ; comparaison entre territoires choisis par l'utilisateur, sans méthode de « territoires semblables » ; rien sur les acteurs, les compétences, les finances locales détaillées (hors autres producteurs), les documents d'urbanisme, les risques. Chaque outil a sa logique d'écran. |
| Mise à jour visible | Page « Données locales » : dernière mise à jour le 31 mars 2026 ; mode d'emploi de Statistiques locales mis à jour en novembre 2025. |
| Consulté | https://www.insee.fr/fr/information/3544265 et https://statistiques-locales.insee.fr/ (via son mode d'emploi), les 26 et 27 novembre 2026. La page d'un dossier complet n'a pas été relue en détail. |

### 2.3 Géoportail et cartes.gouv.fr (IGN)

| | |
|---|---|
| Éditeur | Institut national de l'information géographique et forestière (IGN). |
| Public | Professionnels (collectivités, urbanistes, gestionnaires de réseaux) et, depuis juin 2026, le grand public. |
| Prix | Gratuit ; l'IGN propose aussi l'hébergement et la diffusion de données géographiques par les organismes publics (Géoplateforme). |
| Échelle | France entière, jusqu'à la parcelle et à l'image aérienne de 20 cm. |
| Ce qu'il fait | Point d'accès unique aux cartes et données publiques, qui regroupe l'ancien Géoportail, les Géoservices et « Ma carte » : environ 1 140 couches (cadastre, urbanisme, photographies aériennes, relief Lidar HD, forêts, énergies renouvelables, cartes anciennes), vues immersives Panoramax, services de diffusion (flux, tuiles) pour les applications tierces. |
| Calendrier | Ouvert aux professionnels en décembre 2025, inauguré pour le grand public le 25 juin 2026 ; le Géoportail devait fermer en septembre 2026. |
| Forces | Fonds de carte et référentiels de l'État, gratuits et réutilisables : c'est **la source naturelle du fond de carte d'Atlas** (ADR-14 ouverte). |
| Limites | Outil de **visualisation de couches**, pas d'analyse : aucun indicateur socio-économique rédigé, aucune comparaison, aucun acteur. |
| Mise à jour visible | Article de Localtis du 30 juin 2026. |
| Consulté | https://www.banquedesterritoires.fr/cartesgouvfr-veut-conquerir-le-grand-public-le-geoportail-ferme-en-septembre-2026 et résultats de recherche (vie-publique.fr), le 27 novembre 2026. Le site cartes.gouv.fr n'a pas été parcouru directement. |

### 2.4 Géoportail de l'urbanisme (GPU)

| | |
|---|---|
| Éditeur | Ministère de la Transition écologique et IGN. |
| Public | Particuliers (règlement applicable à une parcelle), professionnels, et autorités compétentes qui publient leurs documents. |
| Prix | Gratuit ; compte requis pour publier. |
| Échelle | France entière, à la parcelle. |
| Ce qu'il fait | Plans locaux d'urbanisme (PLU, PLUi), cartes communales, SCoT, plans de sauvegarde et de mise en valeur, servitudes d'utilité publique ; consultation par parcelle ou par commune, téléchargement des règlements, contrôle de conformité au standard du CNIG. Compteurs affichés le 27 novembre 2026 : 12 810 documents d'urbanisme (dont 322 SCoT) et 88 937 actes de servitudes. |
| Forces | Source de référence nationale des documents d'urbanisme, alimentée par les autorités compétentes elles-mêmes (la portée juridique exacte de cette publication n'a pas été relue ici) ; alimentation quotidienne (dernières publications du jour de la consultation). |
| Limites | Un document à la fois ; pas de lecture des enjeux, pas de calendrier des procédures en cours au-delà du dépôt ; un incident d'alimentation était signalé le jour de la consultation. |
| Consulté | https://www.geoportail-urbanisme.gouv.fr/, le 27 novembre 2026. |

### 2.5 Outils du Cerema : UrbanSIMUL, DV3F, Cartofriches, et l'outil voisin Mon diagnostic artificialisation

| | |
|---|---|
| Éditeur | Cerema (établissement public de l'État), avec l'INRAE et le ministère de la Transition écologique pour UrbanSIMUL. |
| Public | Collectivités et acteurs publics de l'aménagement. |
| Prix et accès | **UrbanSIMUL** : présenté comme « 100% en ligne, gratuit et collaboratif », sur demande de compte. **DV3F** (valeurs foncières enrichies) : réservé aux ayants droit publics (services de l'État, collectivités, agences d'urbanisme, établissements publics fonciers, SAFER, ADIL, SCoT…) après signature d'un acte d'engagement, avec le détail sur le seul périmètre de compétence. **Cartofriches** : carte publique et données ouvertes. |
| Échelle | Parcelle, France métropolitaine et outre-mer. |
| Ce qu'ils font | UrbanSIMUL : visualisation des données foncières, évaluation de l'offre foncière, repérage de gisements, scénarios, filtres et agrégats, exports en tableur ou en couches. DV3F : mutations immobilières et foncières qualifiées. Cartofriches : inventaire national des friches. **Mon diagnostic artificialisation** (startup d'État de la DGALN, qui s'appuie sur les données du Cerema) : rapport de consommation d'espaces de la commune à la région, utilisé pour le rapport local triennal. |
| Forces | Données fines et qualifiées, que personne d'autre ne produit ; méthodes documentées ; formation proposée. |
| Limites | Outils **experts et sectoriels** (foncier) ; accès restreint pour les données détaillées ; aucun lien avec les autres thèmes ni avec les acteurs. |
| Mise à jour visible | UrbanSIMUL : dernière actualité datée du 16 juillet 2026 (données sur les espaces naturels, agricoles et forestiers). |
| Consulté | https://urbansimul.cerema.fr/ le 27 novembre 2026 ; documentation de Datafoncier et pages data.gouv.fr de Mon diagnostic artificialisation via les résultats de recherche. |

### 2.6 data.gouv.fr et ses réutilisations

| | |
|---|---|
| Éditeur | Direction interministérielle du numérique (DINUM). |
| Public | Producteurs et réutilisateurs de données publiques. |
| Prix | Gratuit, y compris pour les collectivités qui y publient (plus de 1 000 selon la plateforme). |
| Ce qu'il fait | Catalogue national des données ouvertes, des API (« dataservices ») et des **réutilisations** déclarées par leurs auteurs : on y trouve la plupart des sources d'Atlas (BANATIC, Fonds vert, finances, INSEE…) et des outils tiers qui les exploitent (par exemple les Fiches territoriales de l'ANCT, Mon diagnostic artificialisation, des observatoires associatifs). |
| Forces | Point d'entrée unique, licences explicites (Etalab 2.0, ODbL), discussions publiques sur chaque jeu, signalement d'erreurs au producteur. |
| Limites | Un catalogue, pas une lecture : aucune mise en relation des jeux entre eux, qualité inégale selon les producteurs. |
| Positionnement | Atlas **en dépend** (acquisition) et peut **y contribuer** : publier ses tables dérivées (groupes de territoires semblables, relations sourcées entre acteurs) et se déclarer comme réutilisation. |
| Consulté | https://www.data.gouv.fr/producteurs et pages de jeux cités, via les résultats de recherche, les 26 et 27 novembre 2026. |

### 2.7 OFGL (data.ofgl.fr) et l'observatoire des finances locales

| | |
|---|---|
| Éditeur | Observatoire des finances et de la gestion publique locales (OFGL), créé par la loi NOTRe de 2015 à la place de l'ancien Observatoire des finances locales ; il remet chaque année un rapport sur les finances locales. |
| Public | Collectivités, État, chercheurs, journalistes. |
| Prix | Gratuit, sans compte. |
| Échelle | Communes, groupements à fiscalité propre, départements, régions, syndicats et établissements publics locaux ; comptes consolidés commune et groupement. |
| Ce qu'il fait | Portail de données (balances comptables de la DGFiP, critères de dotations de la DGCL), cartographie, « Filothèque », extractions sur mesure, logigrammes de la DGF, collection d'études « Cap sur ». Mise à jour chaque été ; données définitives 2024 publiées en décembre 2025. |
| Forces | Référence pour les comptes locaux, données nettoyées et consolidées. C'est déjà une source d'Atlas (comptes S369-S370). |
| Limites | Finances seulement, lecture d'analyste ; pas de comparaison par territoires semblables, pas de phrase rédigée par collectivité. |
| Mise à jour visible | Aucune date sur la page d'accueil ; actualités de collectivites-locales.gouv.fr sur les millésimes. |
| Consulté | https://data.ofgl.fr/ et https://www.collectivites-locales.gouv.fr/actualites/la-plateforme-dataofglfr-selargit (via les résultats de recherche), le 26 novembre 2026. |

### 2.8 collectivites-locales.gouv.fr (DGCL) et tableau de bord financier de l'élu (DGFiP)

| | |
|---|---|
| Éditeur | Le portail est celui de la Direction générale des collectivités locales (DGCL) ; le **tableau de bord financier** de l'élu est un service de la Direction générale des finances publiques (DGFiP). |
| Public | Élus, secrétaires de mairie, directeurs généraux des services, directions financières. |
| Prix | Gratuit (« Ce service en ligne sécurisé est gratuit »). |
| Accès | Habilitation donnée par le comptable public de la collectivité, puis connexion au portail de la DGFiP. |
| Échelle | La collectivité de l'utilisateur, comparée aux collectivités de même nature et de même strate démographique. |
| Ce qu'il fait | Écran de synthèse des indicateurs financiers du mois écoulé, détail graphique par indicateur (exercice précédent et mois connus de l'année), comparaison à la strate, export vers un tableur. |
| Forces | Données comptables fraîches (Hélios), comparaison officielle à la strate, gratuité. |
| Limites | Réservé à la collectivité elle-même (pas d'étage public) ; finances seulement ; comparaison par strate de population, pas par territoires semblables ; aucune carte. |
| Mise à jour visible | Aucune date affichée sur la page de présentation. |
| Consulté | https://www.collectivites-locales.gouv.fr/tableau-de-bord-de-lelu, le 26 novembre 2026. |

**Le reste du portail.** collectivites-locales.gouv.fr publie les études et statistiques de la DGCL, des pages
« budget » par type de collectivité, et diffuse les actualités de l'OFGL ; ses contenus sont sous licence Etalab 2.0.
La DGCL a aussi développé **Open Collectivités**, présenté par le ministère comme un accès unique et gratuit aux
données sur les collectivités, avec des **fiches synthétiques des données clés** pour chaque commune,
intercommunalité, département et région, et une bibliothèque de publications et d'outils (page publiée le 27 octobre
2022, mise à jour le 14 avril 2026). Je n'ai pas pu ouvrir le portail lui-même ni confirmer son adresse : son contenu
réel est **à vérifier**, car c'est par construction un concurrent direct des fiches d'Atlas.
Consulté : https://www.collectivites-locales.gouv.fr/etudes-et-statistiques/acces-par-type-de-collectivite/commune
et https://www.ecologie.gouv.fr/politiques-publiques/open-collectivites-chiffres-cles-statistiques-locales, le
27 novembre 2026.

### 2.9 BANATIC

| | |
|---|---|
| Éditeur | Base nationale sur l'intercommunalité de la DGCL (ministère de l'Intérieur), alimentée par les préfectures. |
| Public | Collectivités, services de l'État, chercheurs. |
| Prix | Gratuit, sans compte. |
| Échelle | Tous les groupements : le 27 novembre 2026, la page affichait 1 252 EPCI à fiscalité propre, 3 954 SIVU, 1 233 SIVOM, 1 899 syndicats mixtes fermés, 770 ouverts, 11 établissements publics territoriaux, 23 pôles métropolitains, 121 PETR. |
| Ce qu'il fait | Consultation par groupement, tableaux de synthèse, archives, fichiers essentiels à télécharger, export ; compétences exercées par chaque groupement (source déjà utilisée par la lentille « compétences » d'Atlas). Version de l'application affichée : 1.16.0. |
| Forces | Seule base nationale des compétences intercommunales et des adhésions aux syndicats. |
| Limites | **Ne dit pas qui exerce réellement une compétence sur une commune donnée** quand elle passe par plusieurs syndicats, ni ce que fait la commune elle-même ; aucune carte sur la page d'accueil ; qualité dépendante des saisies préfectorales ; aucune date de mise à jour visible. |
| Consulté | https://www.banatic.interieur.gouv.fr/, le 27 novembre 2026. |

### 2.10 Aides-territoires

| | |
|---|---|
| Éditeur | ANCT et beta.gouv.fr (startup d'État), avec le soutien de la DGALN. |
| Public | Depuis mars 2026, recentré sur les collectivités et établissements publics. |
| Prix | Gratuit ; compte facultatif (alertes, favoris, profils porteur d'aides, porteur de projet, accompagnateur). |
| Ce qu'il fait | 3 134 aides de 1 170 porteurs et 65 programmes nationaux le jour de la consultation ; filtres par territoire, thème, nature d'aide, bénéficiaire, date limite ; portail de projets publics ; données et API. |
| Forces | Référence nationale des aides, tenue par ceux qui les portent. |
| Limites | Ne relie pas les aides aux indicateurs du territoire ni aux acteurs. |
| Positionnement | À **lier**, pas à refaire : une question d'Atlas (« quelles aides pour ce sujet ? ») peut renvoyer vers une recherche Aides-territoires préremplie, ou lire son API. |
| Consulté | https://aides-territoires.beta.gouv.fr/, le 27 novembre 2026. |

### 2.11 ANCT : Fiches territoriales, « Mon espace collectivité », Territoires en commun, France Services

- **Fiches territoriales** (mission « Données et territoires » de l'Incubateur des territoires, ANCT) : pour une
  commune, une intercommunalité, un département ou une région, les indicateurs clés des **programmes de l'ANCT**
  (Petites villes de demain, Territoires d'industrie, Villages d'avenir, renouvellement urbain, France Services,
  couverture mobile…), générés automatiquement, avec export PDF selon data.gouv.fr. Construit sur le DSFR, code
  source libre, accès apparemment sans compte ; le site se déclare « non conforme » en accessibilité ; dernière
  construction affichée le 24 novembre 2026. C'est **l'outil public le plus proche d'Atlas par sa forme** (fiche par
  territoire, générée), mais limité aux programmes de l'agence. Consulté : https://fiches.incubateur.anct.gouv.fr/ et
  https://www.data.gouv.fr/reuses/fiches-territoriales-de-lanct, le 27 novembre 2026.
- **Mon espace collectivité** (Incubateur des territoires) : présenté dans des diaporamas de 2025 comme un espace
  commun aux collectivités et à l'État local pour faire avancer les projets, dans l'ensemble « Suite territoriale »
  (outils numériques sécurisés pour les petites collectivités, identité ProConnect). **Partiellement confirmé** : je
  n'ai trouvé aucune page de produit publique. S'il se généralise, ce serait le lieu naturel de l'**atelier
  authentifié** d'Atlas (dossiers partagés entre collectivité et préfecture) plutôt qu'un concurrent à bâtir à côté.
- **Territoires en commun** (ANCT et Banque des Territoires, lancé en janvier 2021) : plateforme de participation
  citoyenne et de coopération. Sans rapport direct avec Atlas.
- **France Services** : réseau de guichets d'accueil ; ce n'est pas un outil de connaissance du territoire, mais ses
  implantations sont une donnée d'Atlas (lieux du thème « services »).
- Le site de l'ANCT (anct.gouv.fr) met aussi en avant l'Observatoire national de la politique de la ville, une
  cartothèque et des « Fabriques prospectives ».

### 2.12 Fonds vert et outils de la transition écologique

| | |
|---|---|
| Fonds vert | Le ministère publie une **carte des projets lauréats** depuis 2024 sur uMap, dont les points marquent le **siège du porteur** et non le lieu du projet, et la liste des dossiers financés en 2023, 2024 et 2025 en données ouvertes (CSV, tableur ; sources CHORUS, Ademe, agences de l'eau). Un projet financé deux années peut figurer deux fois. Consulté : https://www.data.gouv.fr/datasets/fonds-vert-liste-des-projets-subventionnes/ et https://www.ecologie.gouv.fr/politiques-publiques/fonds-vert, le 27 novembre 2026. |
| Territoires en transitions | Plateforme de l'Ademe et de beta.gouv pour piloter les plans d'action des collectivités, d'abord les plans climat-air-énergie (PCAET) ; le dépôt des PCAET devait y migrer à l'été 2026, le suivi y restant facultatif. |
| Autres | **TerriSTORY** (indicateurs et trajectoires énergie-climat, partenaire de l'Observatoire des territoires) ; **Territoires au Futur** (section 4.6). |
| Positionnement | Ces outils tiennent le **suivi des plans** et des financements. Atlas peut montrer où va l'argent (Fonds vert localisé par commune du porteur, avec l'avertissement du producteur) sans rien piloter. |

### 2.13 Géorisques

| | |
|---|---|
| Éditeur | Ministère chargé de la transition écologique (le BRGM apparaît dans les liens techniques ; l'éditeur exact n'est pas nommé sur la page lue). |
| Public | Surtout les particuliers (état des risques pour une vente ou une location), aussi les professionnels. |
| Prix | Gratuit, sans compte. |
| Ce qu'il fait | Risques naturels et technologiques par adresse, commune, code postal, parcelle ou carte ; état des risques (ERRIAL) gratuit. |
| Forces | Référence réglementaire pour l'information des acquéreurs et des locataires. |
| Limites | Lecture par adresse, pas par politique publique ; pas de comparaison entre territoires. |
| Mise à jour visible | Actualités des 12 juin, 3 septembre et 22 septembre 2026. |
| Consulté | https://www.georisques.gouv.fr/, le 27 novembre 2026. |

### 2.14 Banque des Territoires (Caisse des dépôts)

| | |
|---|---|
| Éditeur | Banque des Territoires, groupe Caisse des dépôts. |
| Public | Collectivités, et pour certains outils les acteurs d'un programme (Petites villes de demain, Action cœur de ville, Territoires d'industrie). |
| Prix | Gratuit pour les outils décrits ci-dessous ; certains demandent une inscription. |
| Ce qu'elle propose | **Dataviz Petites villes de demain** : plus de 70 jeux de données en huit thèmes (environnement, fréquentation, habitat, économie, mobilités, équipements et services, santé et vieillissement, finances locales), à trois échelles (commune, infracommunal, intercommunalité), graphiques et cartes téléchargeables, pour les 1 642 villes du programme. Tableaux de bord analogues pour **Action cœur de ville** (lancé en 2019, avec un accès privé plus complet) et **Territoires d'industrie** (coconstruit avec l'ANCT). **Collectiv'Finances** : prospective financière, modélisation d'un projet et plan pluriannuel d'investissement, après inscription, présenté comme « 100 % gratuit ». Outils thématiques (consommation énergétique des bâtiments communaux, eau, écoles). |
| Forces | Proximité avec les programmes nationaux et les chefs de projet ; outils financiers concrets ; diffusion large par le réseau de directions régionales. |
| Limites | Tableaux de bord par programme, pas une plateforme générale ; producteurs des données rarement nommés sur la page de présentation ; pas d'acteurs ni de compétences ; une partie des outils datent de 2019 à 2023 et leur entretien n'est pas daté. Je n'ai pas trouvé d'outil intitulé « Diagnostic territorial » à la Banque des Territoires : le nom de la commande n'est **pas confirmé** sous cette forme. |
| Mise à jour visible | Aucune date sur les pages Dataviz PVD et Collectiv'Finances (seul le pied de page porte l'année 2026). |
| Consulté | https://www.banquedesterritoires.fr/produits-services/services-digitaux/dataviz-pvd et https://www.banquedesterritoires.fr/produits-services/services-digitaux/collectivfinances-outils-analyse-financiere-collectivite, le 26 novembre 2026. |

## 3. Outils régionaux et locaux (Bourgogne-Franche-Comté)

| Outil | Porteur | Ce qu'il fait | Ce qu'il apporte à Atlas | Consulté |
|---|---|---|---|---|
| **IDéO BFC** | État (SGAR, DREAL), Région, GIP Territoires numériques BFC ; mission régionale de la donnée depuis 2007 | Portail de la donnée et de la connaissance : catalogue de données géographiques (héritier de GéoBourgogne), visualiseur, cartothèque, publications ; thèmes zonages, démographie, économie, emploi, revenus, mobilités, logement, équipements, environnement. | Source de couches régionales et **réseau d'acteurs de l'observation** à associer au pilote ; risque de doublon si Atlas refait une cartothèque régionale. | Fiche partenaire de l'Observatoire des territoires (https://www.observatoire-des-territoires.gouv.fr/partenaires/ideobfc), portail https://ideo.ternum-bfc.fr/ non parcouru, le 27 novembre 2026. |
| **ORS Bourgogne-Franche-Comté** | Observatoire régional de la santé, né en 2015 de la fusion des observatoires de Bourgogne (1984) et de Franche-Comté (1982) | Études et indicateurs de santé ; l'ARS publie aussi un recueil statistique annuel et Santé publique France des indicateurs déclinés jusqu'à l'intercommunalité (outil Géodes, sur Géoclip). | Interprétation experte de la santé ; Atlas reprend les indicateurs publics et renvoie aux études. | Fiche partenaire sur l'Observatoire des territoires et pages de Santé publique France, via les résultats de recherche, le 27 novembre 2026. Le site de l'ORS n'a pas été lu. |
| **OPTEER** | Observatoire régional climat-air-énergie (ORECA), animé par Atmo Bourgogne-Franche-Comté | Données territorialisées fines sur l'énergie, les émissions et l'air ; cartes et graphiques dynamiques, téléchargement, import de données, suivi des objectifs régionaux. Encore cité comme source dans une étude de la DREAL en 2026. | Source à contractualiser pour le thème énergie-climat, plutôt qu'à concurrencer. | Fiche partenaire de l'Observatoire des territoires et présentation d'Atmo BFC (2022), via les résultats de recherche, le 27 novembre 2026. |
| **Agences d'urbanisme** | Quatre agences ont un périmètre en Bourgogne-Franche-Comté d'après la DREAL : Besançon centre Franche-Comté (AudaB), Pays de Montbéliard (ADU), Territoire de Belfort (AUTB), Sud Bourgogne (AUSB) | Observatoires locaux (habitat, foncier, économie), tableaux de bord, études pour les SCoT et PLUi ; outils SIG souvent commerciaux. | **Aucune agence d'urbanisme couvrant la Côte-d'Or n'a été confirmée** : un document de la DREAL de 2016 cite une « agence d'urbanisme Côte d'Or », sans confirmation récente. Si elle n'existe plus, le pilote n'a pas de concurrent local de ce type, et la Fédération nationale des agences d'urbanisme (FNAU) reste un partenaire de méthode. | Documents de la DREAL BFC (2016, 2017, 2018, 2024) via les résultats de recherche, le 27 novembre 2026. |

Autres observatoires régionaux recensés par l'Observatoire des territoires : biodiversité, agriculture (OPABFC),
tourisme, transports, risque d'inondation et karst. Chacun est une **source** possible, aucun ne propose de lecture
transversale d'un territoire.

## 4. Offres commerciales et associatives

### 4.1 Géoclip (Ciril GROUP)

| | |
|---|---|
| Éditeur | Ciril GROUP (Lyon), qui a racheté EMC3, la société de statisticiens à l'origine de Géoclip. |
| Public | Producteurs de statistiques publiques et observatoires : INSEE (Statistiques locales), ANCT (Observatoire des territoires), agences régionales de santé, Santé publique France (Géodes), IGN espagnol. |
| Prix | Non public (logiciel sous licence ou service hébergé). |
| Ce qu'il fait | Moteur d'observatoire géostatistique en ligne : cartes d'indicateurs, tableaux, portraits, rapports, import de données. |
| Forces | C'est **le moteur des deux outils publics les plus proches d'Atlas** : qui achète Géoclip obtient en peu de temps un observatoire du niveau de GéOT. |
| Limites | Même grammaire que GéOT et Statistiques locales (indicateur puis carte) ; la valeur dépend de l'organisme qui le remplit. |
| Consulté | https://cirilgroup.com/en/logiciels-et-donnees/decisionnel/geoclip/ (via les résultats de recherche), le 26 novembre 2026. |

### 4.2 Business Geografic, plateforme GEO (Ciril GROUP)

Éditeur de SIG du même groupe que Géoclip. Sa plateforme GEO, brevetée selon l'éditeur, associe cartographie et
informatique décisionnelle ; un générateur permet de construire des applications cartographiques sans programmer ;
des déclinaisons métier existent (eau et assainissement, environnement pour les PCAET). Clients : collectivités et
intercommunalités (par exemple Grand Paris Sud, qui en a fait son SIG unique). Prix non public. C'est l'**outil
interne** d'un service SIG, pas un service public de connaissance du territoire. Consulté : pages de cirilgroup.com
via les résultats de recherche, le 26 novembre 2026.

### 4.3 Articque, Cartes & Données et Articque Platform

| | |
|---|---|
| Éditeur | Articque (Tours), rattachée au groupe ChapsVision d'après l'hébergement de son catalogue de formations 2026. |
| Public | Collectivités, administrations et entreprises (géomarketing). |
| Prix | Sur devis, non public. |
| Ce qu'il fait | Studio de cartographie statistique (Cartes & Données) et diffusion de cartes interactives (Atlas Web) ; observatoires statistiques ; formations encadrées par des géographes. |
| Forces | Outil de production cartographique éprouvé, autonomie des services d'études. |
| Limites | Outil de fabrication, pas de contenu : la collectivité apporte ses données, ses questions et sa méthode. Note : l'outil de diffusion s'appelle **« Atlas Web »**, ce qui crée un risque de confusion de nom pour Atlas. |
| Consulté | Résultats de recherche pointant vers articque.com et le catalogue 2026, le 26 novembre 2026. |

### 4.4 Le Compas (bureau d'études)

| | |
|---|---|
| Éditeur | Le Compas, bureau d'études implanté à Nantes, Paris et Strasbourg, partenaire de l'UNCCAS depuis 2005. |
| Public | Communes, CCAS et CIAS, intercommunalités, départements. |
| Prix | Prestations sur devis ; non public. |
| Ce qu'il fait | Portraits de territoire, analyses des besoins sociaux (ABS), observation sociale ; une base présentée par des clients comme riche de 1 500 indicateurs mis à jour régulièrement, avec lettres d'information ; offre de diagnostic local des inégalités avec l'Observatoire des inégalités. |
| Forces | Savoir-faire d'**interprétation** et de rédaction, reconnu dans le champ social ; livrables directement utilisables par les élus. |
| Limites | Prestation humaine, territoire par territoire, rarement publique ; pas de plateforme ouverte comparable. |
| Consulté | Documents de collectivités clientes (Haut-Béarn, Talence, Charente-Limousine) et page de l'Observatoire des inégalités, le 26 novembre 2026. Le site de l'éditeur n'a pas été lu. |

### 4.5 Nova7

| | |
|---|---|
| Éditeur | Nova7, cabinet d'études installé à Lyon. |
| Ce qu'il fait | Études d'attractivité, de positionnement et de visibilité des territoires (enquêtes, parangonnages), d'après un avis de marché public de 2024 et des publications de la Métropole de Lyon. |
| Positionnement | Prestataire d'études, **pas un outil** : sans rapport direct avec Atlas, sinon comme utilisateur possible. |
| Consulté | Résultats de recherche (BOAMP 2024, Millénaire 3), le 26 novembre 2026. |

### 4.6 Territoires au Futur (The Shift Project)

| | |
|---|---|
| Éditeur | The Shift Project (association). |
| Public | Élus d'abord, citoyens ensuite. |
| Prix | Gratuit. |
| Échelle | Commune, intercommunalité, département, région. |
| Ce qu'il fait | Après saisie d'un nom ou d'un code postal, une sélection d'indicateurs de vulnérabilité et de résilience (énergie, climat, alimentation…), tirés de bases nationales (INSEE, ministère de la Transition écologique, CRATer, observatoire de la précarité énergétique, Ademe). Lancé en mai 2023. |
| Forces | Entrée par **enjeu** plutôt que par indicateur ; pédagogie. |
| Limites | Un seul angle (transition) ; pas d'acteurs ni de compétences ; peu de comparaison. |
| Consulté | Article de la Banque des Territoires sur son lancement et résultats de recherche, le 26 novembre 2026. Le site lui-même n'a pas été lu. |

### 4.7 DataFrance

| | |
|---|---|
| Éditeur | Plateforme de visualisation de données ouvertes, présentée comme cas d'usage sur le portail européen data.europa.eu. |
| Ce qu'il fait | Carte interactive et plus de 36 000 fiches communales, une soixantaine d'indicateurs par commune (population, immobilier, éducation, transports, environnement), comparaison. |
| Limites | Je n'ai pas lu le site lui-même ; la description date de sa présentation européenne. À vérifier avant toute citation publique. |
| Consulté | https://data.europa.eu/en/publications/use-cases/datafrance (résultats de recherche), le 26 novembre 2026. |

### 4.8 Solutions SIG, portails de données et tableaux de bord

| Offre | Éditeur | Ce qu'elle fait | Prix | Position face à Atlas |
|---|---|---|---|---|
| **ArcGIS Online, Hub, Dashboards** | Esri (Esri France pour la distribution, programme ArcOpole pour les collectivités) | Portails et tableaux de bord cartographiques publics ou internes ; Hub Basic inclus dans ArcGIS Online, Hub Premium pour la participation. | Licences sur devis. | Boîte à outils très répandue dans les services SIG ; chaque collectivité construit **son** observatoire, sans comparaison nationale ni contenu commun. |
| **Opendatasoft** (renommée Human + Wise d'après data.gouv.fr) | Société française | Portails de données ouvertes avec visualisations, cartes et tableaux de bord ; 120 des 147 collectivités dotées d'un portail propre l'utilisent (Observatoire Data Publica, avril 2024). | Non public. | Très présent dans le secteur public local (data.ofgl.fr semble construit dessus, sans preuve) ; c'est un **outil de publication**, pas une lecture. |
| **CARTO** | Société (Espagne, États-Unis) | Analyse spatiale et cartographie dans le nuage. | Non public. | Cité par la commande ; je n'ai pas trouvé d'offre propre aux collectivités françaises. Non approfondi. |
| **Collectiv'Finances**, **Sofi e-analyse financière** (Mgdis), outils de prospective des syndicats informatiques (par exemple Sictiam) | Banque des Territoires, éditeurs, mutualisations publiques | Prospective financière, plan pluriannuel d'investissement, analyse rétrospective (Sofi vise les collectivités de moins de 50 000 habitants). | Collectiv'Finances gratuit ; les autres sur devis ou par adhésion. | Outils de **gestion** internes. Atlas ne doit pas faire de prospective financière ; il peut montrer les comptes publiés et renvoyer vers ces outils. |
| **Tableau de bord financier de la DGFiP** | DGFiP | Voir section 2.8. | Gratuit. | Idem. |

Je n'ai pas trouvé d'offre commerciale qui combine, pour tout le territoire national, des fiches publiques, une
comparaison par territoires semblables, un graphe d'acteurs et la répartition des compétences. Le marché vend des
**outils** (SIG, portails, observatoires à remplir) et des **prestations** (bureaux d'études), pas une connaissance
toute faite et commune.

### 4.9 Noms de la commande non confirmés

Je n'ai trouvé aucune trace fiable des noms suivants comme outils d'intelligence territoriale : **Cartolis**,
**Sirius** (rattaché par la commande à Data Publica : l'Observatoire Data Publica publie des baromètres, mais aucun
outil « Sirius » n'apparaît), **Ma Commune en chiffres**, **Datagora**, **Sémaphore**. Je ne leur prête aucune
fonction. Pour **Kantar et Ipsos**, je n'ai pas trouvé d'offre d'outil territorial : Ipsos réalise des
**baromètres d'opinion** (regard des Français sur les petites villes pour l'ANCT, l'APVF et la Banque des
Territoires ; service public local pour l'AATF), Kantar Public une étude sur les villes moyennes pour La Fabrique de
la Cité (2022). Ce sont des enquêtes, pas des concurrents.

### 4.10 Outils voisins pour les acteurs : Annuaire des entreprises, Pappers

- **Annuaire des entreprises** (État, sur data.gouv.fr) : informations légales publiques des entreprises,
  associations et **services publics** (SIRENE, registre national des entreprises). Gratuit. C'est une source
  d'Atlas pour les établissements et les organismes ; il ne montre pas les relations entre acteurs publics. Consulté
  via les résultats de recherche (justice.fr, service-public.gouv.fr), le 27 novembre 2026.
- **Pappers** (société privée) : fiches d'entreprises et **cartographie des liens** entre sociétés, dirigeants et
  actionnaires, pour les entreprises inscrites au registre du commerce ; une partie est gratuite, les outils
  d'investigation sont sur abonnement (prix non relevé). C'est la **référence visuelle la plus proche du « réseau des
  acteurs »** d'Atlas, mais limitée au droit des sociétés : rien sur les compétences, les syndicats, les conventions,
  les financements publics. Consulté via un article du Monde du droit et les pages de pappers.fr, le
  27 novembre 2026.

## 5. À l'étranger

| Outil | Éditeur | Ce qu'il fait | Leçon pour Atlas | Consulté |
|---|---|---|---|---|
| **Explore Local Statistics** (Royaume-Uni) | Office for National Statistics (ONS) | 116 indicateurs locaux recherchables par code postal ou par collectivité ; comparaison à la collectivité médiane et à trois autres collectivités ; **« zones semblables »** fondées sur une méthode publiée de regroupement statistique et de **20 plus proches voisins** par collectivité ; téléchargements en XLSX, CSV, CSVW et JSON-Stat ; rapport qualité et méthode. Bêta en mars 2024, service définitif en avril 2025. | La preuve qu'un **institut statistique national** juge légitime de publier des territoires semblables, avec une méthode écrite : c'est le modèle de la comparaison d'Atlas (H4), à citer devant l'INSEE et l'ANCT. | https://www.ons.gov.uk/explore-local-statistics/ et pages de méthode de l'ONS (2025-2026), le 27 novembre 2026. |
| **LG Inform** (Angleterre) | Local Government Association (association des collectivités) | Service de comparaison des performances des collectivités et des services d'incendie ; groupes de comparaison dont les **15 plus proches voisins** au sens du CIPFA ; partie publique, partie réservée aux collectivités connectées ; club de comparaison gratuit pour les collectivités. | Modèle d'un **étage public et d'un étage réservé** sur les mêmes données, porté par les collectivités elles-mêmes ; montre aussi le glissement vers le classement de performances, qu'Atlas refuse. | Pages d'aide de lginform.local.gov.uk via les résultats de recherche (le site de la LGA a refusé la lecture directe), le 27 novembre 2026. |
| **Wegweiser Kommune et INKAR** (Allemagne) | Fondation Bertelsmann (Wegweiser) ; Institut fédéral de recherche sur la construction, la ville et l'espace, BBSR (INKAR) | Wegweiser : démographie, finances (dette, impôts, investissement, dépenses sociales), indicateurs de développement durable, pour toutes les communes de plus de 5 000 habitants et tous les arrondissements, à partir de la statistique officielle ; le portail ne tire pas de conclusions politiques. INKAR : atlas interactif fédéral d'indicateurs d'aménagement. | Un portail **porté par une fondation** peut devenir une référence nationale ; la règle de ne pas conclure rejoint « montrer sans conseiller ». | Pages de la fondation Bertelsmann et KommunalWiki, via les résultats de recherche, le 27 novembre 2026. |

## 6. Grille comparative

Légende : **oui** = fonction présente et centrale ; **part.** = présente mais limitée (un thème, un programme, une
seule échelle) ; **non** = absente d'après ce que j'ai lu ; **?** = non vérifié. La ligne Atlas distingue ce qui
**existe** dans le prototype (E), ce qui est **partiel** (P) et ce qui est **proposé** (Pr), d'après le dossier 1 de
la conception.

### 6.1 Ce que l'outil donne à lire

| Outil | Carte | Fiche par territoire | Entrée par question | Phrases rédigées | Territoires semblables | Qui tient la compétence | Réseau des acteurs | Finances locales | Documents |
|---|---|---|---|---|---|---|---|---|---|
| Observatoire des territoires (GéOT) | oui | oui (portraits) | part. (outils thématiques) | non | non (comparaison libre) | non (zonages de programmes) | non | part. | oui (publications) |
| INSEE (Statistiques locales, Dossier complet, Comparateur) | oui | oui | non | non | non (comparaison libre) | non | non | non | part. (études) |
| cartes.gouv.fr (IGN) | oui | non | non | non | non | non | non | non | non |
| Géoportail de l'urbanisme | oui | part. (par commune) | non | non | non | non | non | non | oui (urbanisme) |
| Cerema (UrbanSIMUL, Cartofriches) | oui | part. | non | non | non | non | non | non | non |
| data.gouv.fr | non | non | non | non | non | non | non | ? | non |
| OFGL (data.ofgl.fr) | oui | part. | non | non | non | non | non | oui | oui (études) |
| Tableau de bord DGFiP | non | oui (sa collectivité) | non | non | part. (strate) | non | non | oui | non |
| Open Collectivités (DGCL) | ? | oui (annoncé) | ? | ? | ? | ? | non | ? | oui (bibliothèque) |
| BANATIC | non | oui (groupement) | non | non | non | part. (compétences des groupements) | part. (adhésions) | non | non |
| Aides-territoires | non | non | part. (par thème) | non | non | non | part. (porteurs d'aides) | non | non |
| Fiches territoriales (ANCT) | ? | oui | non | ? | non | non | non | non | non |
| Banque des Territoires (Dataviz PVD) | oui | oui (villes du programme) | non | non | non | non | non | part. | non |
| Géorisques | oui | part. (adresse, commune) | non | ? | non | non | non | non | part. (état des risques) |
| Territoires au Futur | ? | oui | oui (enjeux de transition) | ? | non | non | non | non | non |
| Géoclip, Articque, Esri, Opendatasoft | oui (outils) | à construire | à construire | non | à construire | non | non | à construire | non |
| Le Compas (prestation) | part. | oui (sur commande) | oui (sur commande) | oui (rédigé à la main) | ? | non | non | part. | oui |
| Pappers | non | oui (entreprise) | non | non | non | non | oui (sociétés seulement) | non | part. (actes) |
| ONS Explore Local Statistics | ? | oui | non | ? | oui (méthode publiée) | non | non | non | non |
| LG Inform | ? | oui (comparaison par collectivité) | ? | ? | oui (voisins CIPFA) | non | non | ? | ? |
| **Atlas** | **E** | **E** (698 communes, 19 intercommunalités, département) | **E** (questions par sous-thème) | **E** (modèles de phrases) | **E** (groupes de 30 ; relecture experte à faire) | **E/P** (lentille BANATIC ; règles à relire par un juriste) | **P** (7 familles, 5 degrés, figé à la publication) | **E** (OFGL) | **Pr** (délibérations, marchés, presse) |

### 6.2 Rigueur, accès et usages

| Outil | État de chaque valeur visible (secret, absence…) | Calcul et source par valeur | Exports | Données ou API | Compte / espace de travail | Gratuit | Couverture |
|---|---|---|---|---|---|---|---|
| Observatoire des territoires (GéOT) | ? | part. (fiches méthode) | oui | oui | facultatif | oui | France |
| INSEE | oui (secret du producteur) | oui (documentation) | oui | oui (Melodi) | non | oui | France |
| cartes.gouv.fr | sans objet | part. | oui | oui (services) | oui (hébergement) | oui | France |
| Géoportail de l'urbanisme | sans objet | oui (actes) | oui | ? | pour publier | oui | France |
| Cerema | ? (secrétisation hors périmètre de compétence) | oui | oui | part. (accès restreint) | oui | oui (public) | France |
| data.gouv.fr | non | non | oui | oui | facultatif | oui | France |
| OFGL | non | part. | oui | oui | non | oui | France |
| Tableau de bord DGFiP | ? | ? | oui (tableur) | non | habilitation | oui | sa collectivité |
| BANATIC | non | non | oui | oui (fichiers) | non | oui | France |
| Aides-territoires | sans objet | oui (porteur) | ? | oui (API) | facultatif | oui | France |
| Fiches territoriales (ANCT) | ? | ? | oui (PDF) | code source libre | non | oui | France |
| Banque des Territoires (Dataviz PVD) | ? | part. | oui | ? | non | oui | 1 642 villes |
| Géorisques | sans objet | oui | oui (état des risques) | ? | non | oui | France |
| Le Compas, Nova7 (prestations) | ? | ? | oui (rapports) | non | non | non | sur commande |
| Pappers | non | oui (registres) | oui | oui (API payante) | oui | part. | France (sociétés) |
| ONS Explore Local Statistics | ? | oui (rapport qualité) | oui | oui | non | oui | Royaume-Uni |
| LG Inform | ? | oui | oui | oui | oui (collectivités) | part. | Angleterre |
| **Atlas** | **E** (sept états, raisons en clair) | **E** (numérateur, dénominateur, effectif, fiabilité, source) | **P** (fiche A4, kits Word ; export « prêt à coller » proposé) | **Pr** (aucune API, tables à publier) | **Pr** (atelier authentifié) | **E** (étage public) | **P** (référentiel France, site Côte-d'Or) |

**Lecture de la grille.** Les colonnes « territoires semblables », « qui tient la compétence » et « réseau des acteurs »
sont vides en France, hors outils sectoriels (strate de la DGFiP, groupements de BANATIC, sociétés de Pappers). Les
colonnes « carte », « fiche » et « exports » sont pleines : Atlas n'y apporte rien de neuf par la fonction, seulement
par la manière (tout se lit ensemble, à toutes les échelles, avec l'état de chaque valeur).

## 7. Ce qu'Atlas apporte en propre, ce qu'il ne doit pas refaire, ce qu'il peut réutiliser ou lier

### 7.1 Ce qu'Atlas apporte en propre

Classés du plus défendable au moins défendable.

1. **« Qui tient la compétence ici »**, résolu commune par commune et politique par politique. BANATIC dit ce que
   déclare chaque groupement ; personne ne publie la réponse à la question de l'agent : pour l'eau, les déchets, la
   petite enfance ou le développement économique à tel endroit, qui décide, qui exécute, qui paie, et avec quel degré
   de certitude. C'est la colonne vide de la grille, et une question que se posent tous les nouveaux élus, agents et
   sous-préfets.
2. **Le réseau des acteurs avec des relations typées, sourcées et graduées** (gouvernance, compétence, hiérarchie,
   contrôle, argent, contrat, présence ; certitude « registre », « droit », « déclaré », « déduit », « incertain »).
   Pappers le fait pour les sociétés ; aucun outil public ne le fait pour les acteurs publics, parapublics et
   associatifs d'un territoire.
3. **La comparaison aux territoires semblables avec une méthode publiée et relue.** En France, on compare à la strate
   (DGFiP) ou à des territoires choisis à la main (INSEE, GéOT). L'ONS britannique publie depuis 2024-2025 des zones
   semblables à méthode écrite : c'est un précédent à citer. La valeur tient à la validation (H4, avis d'expert),
   pas au calcul.
4. **Une lecture par questions de métier, rédigée par modèles de phrases**, avec l'état de chaque valeur (sept états,
   raison en clair, effectif, fiabilité, source). Les producteurs gèrent leur propre secret ; dans les outils lus, aucun ne
   rend lisible l'état des valeurs **à travers les sources** sur une même page.
5. **Tout se lit ensemble, sur la carte, à toutes les échelles** : démographie, finances, acteurs, compétences, lieux
   du thème. Chaque outil public couvre un domaine ; Atlas est le seul à vouloir les croiser pour un même territoire.
6. **La posture** : aucun classement public, aucune IA générative, « montrer sans conseiller ». Elle rend Atlas
   acceptable pour l'État comme pour les élus de tous bords, à l'opposé des palmarès d'attractivité et des tableaux de
   performance à l'anglaise.

### 7.2 Ce qu'Atlas ne doit pas refaire

| Ne pas refaire | Parce que | À la place |
|---|---|---|
| Un observatoire généraliste de 700 indicateurs | L'Observatoire des territoires et l'INSEE le font, gratuitement, avec la légitimité de l'État. | Peu d'indicateurs, choisis par question, et un lien vers GéOT ou le dossier complet pour aller plus loin. |
| Un fond de carte, des orthophotographies, un cadastre | cartes.gouv.fr les diffuse gratuitement. | Consommer les services de l'IGN (ADR-14). |
| Un lecteur de PLU ou de servitudes | Le Géoportail de l'urbanisme est la référence. | Afficher le document en vigueur et sa date, renvoyer au GPU. |
| Un moteur de recherche d'aides | Aides-territoires est tenu par les porteurs d'aides. | Lien préfiltré ou lecture de son API. |
| Un état des risques par adresse | Géorisques le produit réglementairement. | Lien depuis la commune ; indicateurs agrégés seulement. |
| Un outil d'analyse foncière à la parcelle | UrbanSIMUL et DV3F existent, avec des droits d'accès restreints qu'Atlas ne pourrait pas publier. | Indicateurs agrégés publics ; lien vers les outils du Cerema dans l'atelier. |
| Une prospective financière, un plan pluriannuel d'investissement | Collectiv'Finances, la DGFiP et les éditeurs le font ; ce serait conseiller. | Comptes publiés et comparaison, sans projection. |
| Le suivi des plans climat | Territoires en transitions va recevoir les PCAET. | Montrer l'existence et la date du plan, renvoyer. |
| Un catalogue de données | data.gouv.fr. | Y publier les tables dérivées d'Atlas. |
| Un SIG de production (dessin, édition, analyses libres) | Esri, Business Geografic, QGIS dans les services. | Exports propres (carte avec légende et source, tableau) vers ces outils. |

### 7.3 Ce qu'Atlas peut réutiliser ou lier

- **Données et services** : INSEE (Melodi), OFGL, BANATIC, data.gouv.fr, Fonds vert, Aides-territoires (API),
  cartes.gouv.fr (services de tuiles et de flux), Géoportail de l'urbanisme, Annuaire des entreprises et SIRENE,
  données ouvertes de l'Observatoire des territoires (zonages et programmes).
- **Code et design** : les Fiches territoriales de l'ANCT sont en code source libre et construites sur le DSFR ; si
  l'ANCT porte Atlas, leurs composants et leurs données de programmes sont à reprendre plutôt qu'à refaire.
- **Méthodes** : la méthode de regroupement et de plus proches voisins de l'ONS, à comparer à celle d'Atlas avant la
  relecture experte ; les fiches méthode des indicateurs de l'Observatoire des territoires.
- **Liens contextuels** (« aller plus loin ») depuis chaque fiche : dossier complet INSEE, indicateur dans GéOT,
  documents d'urbanisme au GPU, risques dans Géorisques, aides dans Aides-territoires, comptes dans data.ofgl.fr.
- **Réseaux** : IDéO BFC, OPTEER, ORS pour le pilote ; la FNAU et le Carrefour des observatoires pour la diffusion.
- **Lieux d'accueil possibles** : l'Observatoire des territoires (étage public), « Mon espace collectivité » ou la
  Suite territoriale (atelier authentifié), si ces offres se confirment.

## 8. Ce qu'un développeur seul, aidé d'une IA, referait en deux jours, et ce qui demande des actifs difficiles à reproduire

### 8.1 Ce qui se refait en deux jours

Avec les données ouvertes citées plus haut, une bibliothèque de carte libre et un assistant de programmation, un
développeur expérimenté obtient en deux jours une **démonstration qui ressemble à Atlas** :

- une carte des communes et intercommunalités de la Côte-d'Or sur un fond de l'IGN, colorée par une dizaine
  d'indicateurs (base du comparateur de territoires de l'INSEE, comptes de l'OFGL) ;
- une fiche par commune avec chiffres clés, graphiques et quelques phrases à trous (« la population a augmenté de
  X % ») ;
- une comparaison à des communes choisies à la main, ou à la strate de population ;
- la liste des groupements d'une commune tirée de BANATIC, et un graphe d'adhésions dessiné automatiquement ;
- un export PDF et une recherche par nom.

C'est à peu près le niveau des Fiches territoriales de l'ANCT ou de DataFrance. L'**interface** n'est donc pas un
avantage durable : elle se copie, et l'ANCT dispose déjà d'une équipe qui construit ce genre de fiches sur le DSFR.

### 8.2 Ce qui demande des actifs difficiles à reproduire

| Actif | Pourquoi deux jours ne suffisent pas | Où en est Atlas |
|---|---|---|
| **Données vérifiées sous contrat** | Chaque source demande un contrat (colonnes, secret, licence, millésime), une vérification contre les valeurs réelles, et une géographie versionnée (communes fusionnées, anciens codes). Les erreurs se voient des mois plus tard, sur une commune précise, devant un élu. | 104 sources sous contrat, table de passage de 36 961 codes (dont 1 992 anciens codes), populations recalculées identiques à l'INSEE (H3), chaîne reproductible (H1). |
| **Sept états d'une donnée, appliqués partout** | Distinguer un zéro, un secret, une absence, une valeur fragile et une valeur non comparable demande une règle par source et des tests. Une démonstration rapide affiche un zéro là où le producteur a mis un secret. | Table de 1,56 million de valeurs portant état, fiabilité et raison. |
| **Graphe institutionnel sourcé** | La part utile (syndicats, conventions, délégations de service public, financements croisés, présences) n'est dans aucune base unique : il faut lire statuts, délibérations et registres, attribuer une source et un degré de certitude à chaque lien, et le tenir à jour. C'est du **travail de documentaliste**, pas du code. | 7 familles et 5 degrés définis, relations figées à la publication ; marchés, délégations et délibérations proposés. |
| **Règles de compétence relues par un juriste** | Compétences obligatoires, transférées, partagées, intérêt communautaire, exceptions : une erreur publique sur « qui tient la compétence » engage le porteur. Seule une relecture juridique rend la publication défendable. | Circuits « à relire par un juriste » (décision 49) ; pas encore fait. |
| **Méthode de comparaison validée** | Le choix des variables et des poids se discute ; sans avis d'experts et sans méthode publiée, un élu conteste ses « semblables ». | Groupes de 30 pour 99,8 à 100 % des communes (H4) ; relecture des 20 communes par un expert de la Côte-d'Or à faire. |
| **Questions de métier et lectures validées avec des utilisateurs** | Les bonnes questions viennent d'entretiens avec des agents, des secrétaires de mairie, des sous-préfets ; elles ne s'inventent pas. | Questions par sous-thème (décision 45) ; plan de validation avec de vrais utilisateurs à écrire (prompt v2). |
| **Confiance et adoption par un porteur public** | Publier « qui fait quoi » et des comparaisons sur 35 000 communes suppose un porteur légitime, une homologation, un audit d'accessibilité, un support, un budget de maintenance (millésimes annuels, règles de droit, questions). | Porteur non choisi (H13). |

### 8.3 Mon avis

L'avantage d'Atlas n'est **pas** dans le code ni dans la carte, qui se reproduisent vite et que l'État produit déjà.
Il est dans trois actifs : le **référentiel « qui fait quoi »** (compétences résolues et graphe des acteurs, chaque
lien sourcé et gradué), la **méthode de comparaison validée** et la **discipline de la donnée** (contrats, sept
états, reproductibilité). Ces actifs demandent du temps humain qualifié : un juriste, un expert de terrain, un
documentaliste, des séances avec des utilisateurs.

J'en tire trois conséquences :

1. **Investir d'abord dans ces actifs**, pas dans de nouvelles fenêtres de carte : relecture juridique des
   compétences, relecture experte des groupes, extension du graphe sur un échantillon de communes complètement
   documentées.
2. **Les publier en données ouvertes**, avec leur méthode. Pour un acteur public, devenir **la table de référence**
   que les autres réutilisent (GéOT, Fiches territoriales, agences d'urbanisme, éditeurs) vaut mieux que d'avoir le
   plus bel écran. Une table bien tenue ne se copie pas en deux jours : il faut la maintenir.
3. **Garder l'interface légère et compatible avec un hébergement par l'ANCT** : si l'Observatoire des territoires ou
   l'Incubateur des territoires peut l'intégrer, l'adoption est plus probable qu'avec un nouveau site isolé. La
   circulaire de 2023 cherche d'ailleurs à limiter les nouveaux sites de l'État (section 9).

Le risque principal n'est pas un concurrent commercial : le marché vend des outils et des prestations, pas une
connaissance commune. Le risque est qu'une **équipe publique** (ANCT, DGCL avec Open Collectivités) étende ses fiches
sans les actifs ci-dessus, et occupe la place avec une version plus pauvre mais officielle. La meilleure réponse
est de lui proposer ces actifs.

## 9. DSFR et RGAA : obligations selon le porteur

Je ne donne pas d'avis juridique : ce qui suit résume les textes et pages officielles lus, à faire confirmer par le
service juridique du porteur.

### 9.1 Le Système de design de l'État (DSFR)

**Ce que disent les textes.**

- La **circulaire du Premier ministre n° 6411/SG du 7 juillet 2023**, sur la lisibilité des sites de l'État et la
  qualité des démarches en ligne, rend obligatoires pour les sites de l'État le **domaine `.gouv.fr`** et le
  **DSFR**, partie numérique de la marque de l'État. Une note d'application du Service d'information du Gouvernement
  (SIG) du 13 juillet 2023 précise le périmètre. Je n'ai pas pu lire cette note en texte intégral (PDF illisible par
  mon outil) ; je m'appuie sur les pages qui la résument.
- Les **conditions d'utilisation** du DSFR (version du 20 juillet 2026, documentation 1.15) visent les **services de
  l'État** : administrations centrales, préfectures, services déconcentrés, ambassades, ainsi que les agences et
  prestataires qui travaillent pour eux. Les **opérateurs de l'État** peuvent l'utiliser pour leur mission de service
  public, après une procédure d'agrément auprès de leur ministère de tutelle, sur un domaine `.gouv.fr`. Les règles
  peuvent leur être appliquées plus souplement. Les fondamentaux (couleurs, typographie, bloc-marque) ne se modifient
  pas ; on peut créer des composants nouveaux à partir de ces fondamentaux, en cohérence avec les composants
  existants. Il est interdit de créer une confusion avec un site officiel. Je n'ai lu ces conditions que sur un miroir
  de la documentation, le site officiel refusant les lectures automatiques : **à revérifier sur
  systeme-de-design.gouv.fr**.
- Le **dépôt officiel** du DSFR (GitHub, organisation GouvernementFR) indique que son usage par les administrations
  passe par une demande d'agrément et que le DSFR « ne doit pas être utilisé par des entités extérieures à
  l'administration ». Le code y est sous licence Etalab 2.0, avec des exceptions (polices Marianne). Certaines pages
  parlent d'une licence MIT : les sources divergent sur ce point.
- Toute **création ou refonte** d'un site, d'un service numérique ou d'une application de l'État demande l'**aval
  préalable du SIG**, qui vérifie le respect des règles ; la circulaire demande aussi d'**éviter de multiplier les
  points de contact** et d'étudier, à chaque projet, la suppression de sites existants (Acteurs publics,
  18 juillet 2023). Les démarches d'**agrément de principe** puis d'**agrément définitif** sont en ligne sur
  démarches-simplifiees.fr. La circulaire visait 75 sites prioritaires à migrer avant le 1er juillet 2025 et
  remplaçait la charte internet de l'État de 2012.

**Les collectivités territoriales** ne figurent pas parmi les services de l'État. Aucun texte lu ne les oblige à
utiliser le DSFR. La lecture prudente est qu'elles **ne doivent pas** l'utiliser avec le bloc-marque « République
française », qui signale un site de l'État ; je n'ai pas trouvé de texte qui le leur interdise en toutes lettres.

### 9.2 Le référentiel général d'amélioration de l'accessibilité (RGAA)

- **Base légale** : article 47 de la loi n° 2005-102 du 11 février 2005, décret n° 2019-768 du 24 juillet 2019,
  arrêté du 20 septembre 2019 (RGAA 4). Version en vigueur : **RGAA 4.1.2**. La **version 5** est en rédaction, avec
  une publication annoncée pour fin 2026 ; le site officiel précise que cela ne justifie aucun report des travaux.
- **Qui est soumis** : toutes les personnes morales de droit public (**État, collectivités, établissements
  publics**), les organismes privés délégataires d'une mission de service public ou créés pour un besoin d'intérêt
  général, et les entreprises dont le chiffre d'affaires dépasse 250 millions d'euros.
- **Quels services** : sites, **intranets et extranets**, progiciels utilisés par navigateur, applications mobiles.
  L'atelier authentifié d'Atlas est donc concerné au même titre que l'étage public.
- **Les cartes** : les cartes en ligne sont **exemptées, à condition que les informations essentielles soient
  accessibles**. C'est exactement le principe déjà retenu pour Atlas (dossier 4, section 4.10 : chaque carte a son
  équivalent en liste et en tableau).
- **Obligations concrètes** : déclaration d'accessibilité conforme au modèle, mention de l'état de conformité sur la
  page d'accueil, schéma pluriannuel et plan d'action de l'année, moyen de signaler un défaut.
- **Sanctions** : depuis l'ordonnance n° 2023-859 du 6 septembre 2023, l'**Arcom** contrôle et sanctionne : jusqu'à
  50 000 euros pour la non-conformité, jusqu'à 25 000 euros pour les obligations déclaratives (d'après Localtis ; le
  texte consolidé de l'article 47-1 n'a pas pu être lu sur Légifrance). Le contrôle est réel : l'Arcom a mis en
  demeure le service en ligne impots.gouv.fr le 24 juin 2026 (décision publiée le 6 juillet 2026), avec neuf mois pour
  corriger les défauts et deux mois pour les déclarations.
- **Constat utile au positionnement** : la déclaration d'accessibilité de l'Observatoire des territoires que j'ai lue
  renvoie encore au RGAA 3 de 2017 (75 % de critères respectés, audit non daté). Le site de l'ANCT se déclare
  « partiellement conforme ». Un Atlas audité sur le RGAA 4.1.2 dès son ouverture serait un vrai différenciateur.

### 9.3 Ce que cela implique pour Atlas selon son porteur

| Porteur | DSFR | Domaine | RGAA | Conséquence pour Atlas |
|---|---|---|---|---|
| **ANCT** (établissement public de l'État créé par la loi n° 2019-753 du 22 juillet 2019 ; son site anct.gouv.fr utilise déjà un thème construit sur le DSFR) | Attendu : statut d'opérateur à confirmer, agrément du ministère de tutelle, puis agrément du site par le SIG. | `.gouv.fr` | Obligatoire | Le système de design `atlas.css` devrait **se fondre dans les fondamentaux du DSFR** : police Marianne, palette, en-tête et pied de page, bloc-marque. La carte, les fenêtres et les socles resteraient des **composants nouveaux** construits sur ces fondamentaux. C'est une reprise de design, pas un détail. Il faudrait aussi justifier un nouveau site alors que la circulaire cherche à en réduire le nombre : l'argument le plus solide serait d'intégrer Atlas à l'Observatoire des territoires, ou de le présenter comme son prolongement. |
| **Préfecture ou service déconcentré** (par exemple la préfecture de la Côte-d'Or, ou le SGAR) | Obligatoire, sans la souplesse des opérateurs | `.gouv.fr` | Obligatoire | Mêmes contraintes, plus fortes ; porteur peu probable pour un outil national. |
| **Startup d'État ou de territoire** (Incubateur des territoires de l'ANCT, beta.gouv.fr) | Usage habituel du DSFR dans ce réseau | `.gouv.fr` le plus souvent | Obligatoire | Cadre d'essai et de financement connu, mais le produit adopte le DSFR. |
| **Collectivité** (Département de la Côte-d'Or, Région Bourgogne-Franche-Comté), syndicat mixte, GIP | Non obligatoire ; usage du bloc-marque de l'État à éviter | Domaine de la collectivité | Obligatoire | `atlas.css` peut rester tel quel. Toutes les obligations d'accessibilité s'appliquent, atelier compris. |
| **Association ou entreprise** sans délégation de service public | Non applicable ; ne pas créer de confusion avec un site de l'État | Libre | Pas obligatoire en droit sous le seuil de 250 millions d'euros ; à vérifier en cas de délégation ou de financement public majoritaire | Les acheteurs publics demanderont presque toujours l'accessibilité ; mieux vaut la tenir comme si elle était due. |

**Mon avis** : choisir le porteur **avant** de figer le système de design. Si l'ANCT est la cible principale,
mieux vaut aligner les jetons d'`atlas.css` (couleurs, typographie, espacements) sur les fondamentaux du DSFR dès
maintenant. La carte et ses fenêtres resteraient des composants propres. Une reprise complète après coup coûterait
bien plus cher. Dans tous les cas, l'équivalent textuel de chaque carte n'est pas une option : c'est la condition de
l'exemption des cartes.

## 10. Sources consultées

Toutes consultées les 26 et 27 novembre 2026. « Via la recherche » : lu dans les extraits d'un moteur de recherche,
pas sur la page elle-même.

**Outils publics**

- Observatoire des territoires : https://www.observatoire-des-territoires.gouv.fr/ ;
  https://www.observatoire-des-territoires.gouv.fr/lobservatoire-et-ses-missions ;
  https://www.observatoire-des-territoires.gouv.fr/accessibilite ;
  https://www.observatoire-des-territoires.gouv.fr/actualites/2023-geoclip-maj-geo2022-actualite (via la recherche).
- INSEE : https://www.insee.fr/fr/information/3544265 ; mode d'emploi de Statistiques locales (via la recherche).
- IGN, cartes.gouv.fr : https://www.banquedesterritoires.fr/cartesgouvfr-veut-conquerir-le-grand-public-le-geoportail-ferme-en-septembre-2026 ;
  https://www.vie-publique.fr/en-bref/303882-un-nouveau-service-public-de-la-cartographie-cartesgouvfr (via la recherche).
- Géoportail de l'urbanisme : https://www.geoportail-urbanisme.gouv.fr/
- Cerema : https://urbansimul.cerema.fr/ ; documentation Datafoncier et présentations de Cartofriches (via la recherche).
- Mon diagnostic artificialisation : https://www.data.gouv.fr/organizations/mon-diagnostic-artificialisation (via la recherche).
- data.gouv.fr : https://www.data.gouv.fr/producteurs (via la recherche).
- OFGL : https://data.ofgl.fr/ ; https://www.collectivites-locales.gouv.fr/actualites/la-plateforme-dataofglfr-selargit (via la recherche).
- DGCL et DGFiP : https://www.collectivites-locales.gouv.fr/tableau-de-bord-de-lelu ;
  https://www.collectivites-locales.gouv.fr/etudes-et-statistiques/acces-par-type-de-collectivite/commune ;
  https://www.ecologie.gouv.fr/politiques-publiques/open-collectivites-chiffres-cles-statistiques-locales
- BANATIC : https://www.banatic.interieur.gouv.fr/
- Aides-territoires : https://aides-territoires.beta.gouv.fr/
- ANCT : https://anct.gouv.fr/ ; https://fiches.incubateur.anct.gouv.fr/ ;
  https://www.data.gouv.fr/reuses/fiches-territoriales-de-lanct ; présentations de l'Incubateur des territoires
  (Aisne, octobre 2025 ; Sud-Ouest, juin 2025) et Maire-info sur la Suite territoriale (via la recherche) ;
  https://www.banquedesterritoires.fr/lancement-de-la-plateforme-territoires-en-commun-nouvel-outil-en-faveur-de-la-participation (via la recherche).
- Fonds vert : https://www.data.gouv.fr/datasets/fonds-vert-liste-des-projets-subventionnes/ ;
  https://www.ecologie.gouv.fr/politiques-publiques/fonds-vert (via la recherche).
- Territoires en transitions : https://www.data.gouv.fr/organizations/territoires-en-transitions/information et
  document d'Intercommunalités de France sur les PCAET, 2026 (via la recherche).
- Géorisques : https://www.georisques.gouv.fr/
- Banque des Territoires : https://www.banquedesterritoires.fr/produits-services/services-digitaux/dataviz-pvd ;
  https://www.banquedesterritoires.fr/produits-services/services-digitaux/collectivfinances-outils-analyse-financiere-collectivite ;
  https://www.banquedesterritoires.fr/digital-transformation-collectivite

**Bourgogne-Franche-Comté**

- https://www.observatoire-des-territoires.gouv.fr/partenaires/ideobfc ; portail https://ideo.ternum-bfc.fr/ (non parcouru).
- Fiches partenaires de l'Observatoire des territoires pour l'ORS BFC et la plateforme climat-air-énergie (OPTEER),
  présentation d'Atmo BFC (2022) et documents de la DREAL BFC (2016 à 2026) (via la recherche).

**Offres commerciales et associatives**

- Ciril GROUP, Géoclip et GEO : https://cirilgroup.com/en/logiciels-et-donnees/decisionnel/geoclip/ et pages SIG
  (via la recherche) ; Le Monde informatique sur le rachat d'EMC3 (via la recherche).
- Articque : catalogue de formations 2026 et pages d'articque.com (via la recherche).
- Le Compas : documents de collectivités clientes (Haut-Béarn, Talence, Charente-Limousine) et
  https://www.inegalites.fr/Nouveau-le-diagnostic-local-des-inegalites (via la recherche).
- Nova7 : avis de marché du BOAMP (2024) et publications de Millénaire 3 (via la recherche).
- Territoires au Futur : https://www.banquedesterritoires.fr/climat-le-shift-project-lance-une-plateforme-daide-la-decision (via la recherche).
- DataFrance : https://data.europa.eu/en/publications/use-cases/datafrance (via la recherche).
- Esri : pages ArcGIS Hub et Dashboards d'esri.com/fr-fr (via la recherche).
- Opendatasoft : étude de l'Observatoire Data Publica, avril 2024, publiée par La Gazette des communes (via la recherche).
- Pappers : article du Monde du droit et pages de pappers.fr (via la recherche).
- Ipsos et Kantar : baromètres pour l'ANCT, l'APVF et la Banque des Territoires, pour l'AATF, et pour La Fabrique de
  la Cité (via la recherche).

**Étranger**

- ONS : https://www.ons.gov.uk/explore-local-statistics/ ; méthode de regroupement et de plus proches voisins de
  l'ONS (via la recherche).
- LG Inform : pages d'aide de lginform.local.gov.uk (via la recherche ; local.gov.uk a refusé la lecture).
- Wegweiser Kommune et INKAR : pages de la fondation Bertelsmann et KommunalWiki (via la recherche).

**DSFR et RGAA**

- Conditions d'utilisation du DSFR, version du 20 juillet 2026, lues sur le miroir
  https://main--ds-gouv.netlify.app/version-courante/fr/composants (le site officiel a refusé la lecture).
- Dépôt officiel : https://github.com/GouvernementFR/dsfr
- Note d'application du SIG du 13 juillet 2023 :
  https://www.systeme-de-design.gouv.fr/static/file/Note_SIG_d_application_du_DSFR_et_gouv_fr_13_07_2023.pdf
  (téléchargée, texte non lisible par mon outil).
- Circulaire du 7 juillet 2023 : https://acteurspublics.fr/articles/lexecutif-fixe-de-nouvelles-regles-du-jeu-pour-les-sites-web-et-applis-de-letat
- RGAA : https://accessibilite.numerique.gouv.fr/obligations/ ;
  https://accessibilite.numerique.gouv.fr/obligations/champ-application/
- Sanctions : https://www.banquedesterritoires.fr/accessibilite-web-larcom-pourra-imposer-des-sanctions-allant-jusqua-50000-euros
- Arcom : https://www.arcom.fr/en/find-out-more/legal-area/decisions/decision-24-june-2026-giving-formal-notice-ministry-public-action-and-accounts
- Statut de l'ANCT : loi n° 2019-753 du 22 juillet 2019, https://www.legifrance.gouv.fr/jorf/id/JORFSCTA000038799830
  (via la recherche).

## 11. Ce qui reste à vérifier

- Le contenu réel d'**Open Collectivités** (DGCL) et son adresse.
- Le texte intégral de la note d'application du SIG et des conditions d'utilisation du DSFR sur le site officiel.
- Le statut d'**opérateur de l'État** de l'ANCT au sens de la liste budgétaire, qui conditionne la procédure d'agrément.
- Le texte consolidé de l'article 47-1 de la loi de 2005 (montants des sanctions).
- L'existence actuelle d'une **agence d'urbanisme** couvrant la Côte-d'Or.
- Les pages propres de Territoires au Futur, DataFrance, du Compas et de l'ORS, lues ici seulement de seconde main.
- Les noms non confirmés de la commande (section 4.9), si T sait d'où ils viennent.
