# Vérifications géographiques pour la conception d'Atlas

Points techniques marqués « à vérifier » dans le dossier de conception (dossiers 03, 04 et 07). Ils ont été vérifiés
sur les sources officielles, ou sur les dépôts et registres des projets, du 26 au 28 novembre 2026.

**Méthode.** Chaque fait porte son adresse et sa date de consultation. Le texte paraphrase les sources. Quelques
appels anonymes ont été faits aux services publics, un à trois par service, sans boucle, pour vérifier qu'ils
répondent et mesurer leur temps de réponse. Les comptages nationaux ont été demandés aux services eux-mêmes
(`RESULTTYPE=hits`, pied des fichiers Parquet), sans rien télécharger en volume. Aucune API à compte n'a été
appelée. Le dépôt a été lu sans être modifié, et l'entrepôt DuckDB ouvert en lecture seule. Ce qui n'a pas pu être
confirmé reste **à vérifier**, avec l'essai qui le tranchera.

**Verdicts.** *Confirmé* : l'hypothèse du dossier tient. *Infirmé* : elle est fausse ou doit être corrigée.
*À vérifier* : une source manque, ou seul un essai sur la donnée peut répondre. Un même point peut combiner plusieurs
verdicts, un par sous-question.

**Coûts.** Les coûts des essais sont estimés en heures de travail d'une personne, sur ce poste. Ils supposent la
chaîne du prototype (Python, DuckDB 2.0) et ne comptent pas l'attente des téléchargements.

> Repère : l'entrepôt local ne contient que les 698 contours des communes de la Côte-d'Or (`brut_S002`). Toute
> mesure à l'échelle de la France (taille des tuiles, temps de génération) demande d'abord de télécharger le fichier
> national.

## Synthèse

| Point | Verdict | Ce qui change pour la conception |
|---|---|---|
| 1. MapLibre GL JS | Confirmé ; mobile et accessibilité à vérifier par essai | Version 6.19 : **WebGL 2 obligatoire** et modules ES seulement. Le tableau équivalent à la carte devient aussi le repli quand WebGL 2 manque. Le canevas reste muet pour les lecteurs d'écran. |
| 2. PMTiles | Confirmé ; tailles à mesurer | DuckDB 2.0 (`ST_AsMVT`) et le paquet Python `pmtiles` suffisent pour produire les archives, sans outil système. La politique CORS, les requêtes Range et le cache du CDN entrent dans le choix de l'hébergeur. |
| 3. Fonds IGN | Confirmé | Plan IGN et BD TOPO en tuiles vectorielles, **sans clé ni limite de débit**, sous Licence Ouverte, restylables. Les tuiles BD TOPO portent hauteur, étages et **ID-RNB** : bâtiments en 3D sans rien héberger. Il faut prévoir un repli si le service tombe. |
| 4. Itinéraires et isochrones | Confirmé | Moins de 0,3 s par isochrone, sans clé, mais **5 isochrones par seconde** et par adresse IP (itinéraires : 5 ou 10 selon la source) ; ni vélo ni transport en commun. Calculs en série hors ligne. |
| 5. RNB | Confirmé ; couverture à mesurer | **L'ID-RNB devient l'identifiant du bâtiment** dans le modèle de connaissances. |
| 6. BPE au point | Confirmé ; S085 sans coordonnées | Nouvelle source BPE 2025 au point, en Lambert 93, avec sa qualité de position, sur le **COG 2025** (et non 2026). |
| 7. Filosofi carroyé | **Infirmé** sur le millésime et sur la description du secret | Filosofi 2021 existe depuis février 2026 (le prototype charge 2019). L'INSEE impute, il ne regroupe pas. **Le nombre d'habitants n'est jamais imputé** : la légende du calque est à corriger, après accord de T. |
| 8. GPU | Confirmé ; couverture mesurée | Côte-d'Or : 40 % des communes avec un document publié, 55 % au RNU, 4 % sans l'un ni l'autre. Trois états à distinguer sur la carte. |
| 9. Géorisques, DVF, cadastre | Confirmé ; deux licences à préciser | **DVF : interdiction d'indexer et de réidentifier.** Pas de vente individuelle sur une page publique indexable ; une durée de conservation est à fixer. Licence de l'API Géorisques non lue ; cadastre Etalab sous LO 1.0, contre LO 2.0 pour le PCI. |
| 10. GTFS, OSM, BAN | Confirmé ; tuiles vectorielles d'OSM à faire valider | Une archive par source et par type d'objet ; tout objet OSM sous ODbL, à part. Un tiers des GTFS (dont la SNCF) sont sous ODbL. Le géocodage passe par `data.geopf.fr/geocodage`, et le score se lit toujours. |
| 11. Volumétrie | Confirmé avec corrections | 34 875 communes (métropole et DROM) ; 49 386 IRIS ; 2,3 millions de carreaux habités ; 51,5 millions de bâtiments ; 44,5 millions d'établissements SIRENE (les actifs restent à compter, probablement plus de 15 millions). |

Les essais proposés totalisent environ **70 heures**. Les plus utiles d'abord : la page de test MapLibre, PMTiles
et Plan IGN (points 1 à 3, environ 14 h), Filosofi 2021 (point 7, 2 h) et le comptage SIRENE (point 11, 0,5 h).

---

## 1. MapLibre GL JS

**Verdict : confirmé pour la licence, la prise en charge de PMTiles et la 3D. Deux points corrigent le dossier :
la version 6 ne publie plus que des modules ES et exige WebGL 2. Les performances sur mobile et l'accessibilité
restent à vérifier par un essai.**

### Faits

| Fait | Source (consultée le 26 novembre 2026) |
|---|---|
| Version stable : **6.19.0**, publiée le 17 novembre 2026. La branche 5 reçoit encore des correctifs (5.24.1, le 11 novembre 2026). La 6.0.0 est sortie le 22 juillet 2026. | Registre npm, <https://registry.npmjs.org/maplibre-gl> |
| Licence **BSD-3-Clause**, une licence libre et permissive : elle n'impose aucune contrainte de partage. | Idem |
| La 6.0 **supprime WebGL 1** : WebGL 2 devient obligatoire. | Journal des versions, <https://github.com/maplibre/maplibre-gl-js/blob/main/CHANGELOG.md> (section 6.0.0) |
| La 6.0 ne publie plus que des **modules ES** (`maplibre-gl.mjs`). Les paquets UMD et CSP disparaissent. Le processus de travail se charge par une adresse réelle, si bien que la politique de sécurité n'a plus besoin de `worker-src blob:`. | Idem |
| **PMTiles** : l'exemple officiel déclare le protocole `pmtiles://` avec `maplibregl.addProtocol('pmtiles', protocol.tile)`, en s'appuyant sur la bibliothèque `pmtiles`. Celle-ci est en version **4.5.0** (BSD-3-Clause, 10 août 2026). L'exemple charge encore la version 3.2.0. | <https://maplibre.org/maplibre-gl-js/docs/examples/pmtiles-source-and-protocol/> ; <https://registry.npmjs.org/pmtiles> |
| **Clavier** : avec `keyboard: true` (le réglage par défaut), les touches + et − règlent le zoom, les flèches déplacent la carte de 100 pixels, et Maj avec les flèches la fait pivoter ou l'incline. | <https://maplibre.org/maplibre-gl-js/docs/API/classes/KeyboardHandler/> |
| **Accessibilité, ce qui existe** : on peut nommer la carte, les marqueurs et les bulles (`aria-label`, depuis la 4.4.0). Un marqueur interactif reçoit le rôle `button`, un marqueur passif le rôle `img` (6.1.0). Les marqueurs déplaçables par défaut se manipulent au clavier (6.4.0). L'option `reduceMotion` supprime l'inertie et suit par défaut le réglage du système. | Journal des versions, idem ; <https://maplibre.org/maplibre-gl-js/docs/API/type-aliases/MapOptions/> |
| **Accessibilité, la limite** : tout ce qui est dessiné dans le canevas WebGL (contours, aplats, étiquettes) échappe à l'arbre d'accessibilité. Un lecteur d'écran ne perçoit que les éléments HTML : contrôles, marqueurs, bulles. Aucune version 6.x n'annonce de travail sur le contenu du canevas. Ce constat se déduit du journal et des tickets : aucune page de la documentation ne l'écrit en toutes lettres. | Journal des versions ; tickets « accessibility », <https://github.com/maplibre/maplibre-gl-js/issues?q=accessibility> |
| **3D** : les bâtiments s'extrudent avec une couche `fill-extrusion`, dont la hauteur vient d'un attribut (`fill-extrusion-height`, `fill-extrusion-base`). L'exemple officiel la fait apparaître à partir du zoom 15. La 6.2.0 ajoute les angles arrondis (`fill-extrusion-rounded-corner-distance`). | <https://maplibre.org/maplibre-gl-js/docs/examples/display-buildings-in-3d/> ; journal des versions |
| **Mobile** : la documentation ne donne aucune mesure. La seule limite documentée est la taille du canevas (`maxCanvasSize`, 4096 × 4096 par défaut) : au-delà, la densité de pixels baisse. Côté Safari pour iOS, un ticket ouvert depuis octobre 2025 décrit des onglets fermés puis rechargés en boucle quand une page WebGL manque de mémoire, sans que l'événement de perte de contexte ait eu le temps de se déclencher. | <https://maplibre.org/maplibre-gl-js/docs/API/type-aliases/MapOptions/> ; <https://bugs.webkit.org/show_bug.cgi?id=300782> |

### Conséquences pour la conception

- Le dossier 07 (section 7.3) a raison de retenir MapLibre. Il faut préciser **la version 6** : un client sans
  WebGL 2 n'affichera aucune carte, ce qui peut arriver sur un vieux poste administratif ou dans une machine
  virtuelle sans accélération graphique. **Il faut donc une liste ou un tableau de repli, déjà prévu pour
  l'accessibilité, qui s'affiche aussi quand WebGL 2 manque.**
- Le site (SvelteKit) importe déjà ses modules en ES : la version 6 n'y change rien. Une politique de sécurité
  stricte devient plus simple à écrire, puisque `worker-src blob:` n'est plus nécessaire.
- Les parades d'accessibilité (RGAA) : le tableau équivalent synchronisé avec la carte, prévu au dossier 4,
  section 4.10, reste **la seule parade solide**. On peut y ajouter un panneau qui annonce, dans une région
  `aria-live`, le lieu survolé ou choisi. Les quelques objets ponctuels qu'on veut atteindre au clavier passent en
  marqueurs HTML. Il faut garder le zoom et le déplacement au clavier (réglage par défaut) et respecter
  `reduceMotion`.
- La 3D des bâtiments est possible avec la BD TOPO en tuiles (point 3 : attributs `hauteur` et `nombre_d_etages`),
  à partir du zoom 15.

### Essai à faire ici

| Essai | Critère de réussite | Coût |
|---|---|---|
| Page de test avec MapLibre 6.19 et `pmtiles` 4.5, servant un PMTiles des 698 communes de la Côte-d'Or et le fond Plan IGN, ouverte sur le poste de référence et sur un téléphone de milieu de gamme | Premier affichage utile en 2 s ou moins sur le poste ; aucune perte de contexte WebGL après 5 minutes de déplacements et de zooms sur le téléphone ; mémoire de l'onglet de 500 Mo ou moins (profil Chrome) | 4 h |
| Même page, parcours au clavier seul, puis avec NVDA, avec un tableau synchronisé et une région `aria-live` | Le zoom, le déplacement et le choix d'une commune se font au clavier ; le lecteur d'écran annonce la commune choisie et sa valeur ; la page se signale proprement quand WebGL 2 manque (essai dans Chrome, accélération graphique coupée) | 3 h |

---

## 2. PMTiles

**Verdict : confirmé pour le format, les outils et l'hébergement statique, avec une réserve sur les CDN. Les
tailles sont à mesurer : aucune source officielle n'en donne pour ces couches.**

### Faits

| Fait | Source (consultée le 26 novembre 2026) |
|---|---|
| PMTiles est une archive en **un seul fichier** pour une pyramide de tuiles adressées en z/x/y (spécification en version 3). Le lecteur ne demande que les octets utiles par **requêtes HTTP Range**. Les tuiles identiques ne sont stockées qu'une fois. L'archive est en **lecture seule** : toute mise à jour réécrit le fichier entier. | <https://docs.protomaps.com/pmtiles/> |
| Production : **tippecanoe** écrit directement du PMTiles depuis sa version 2.17. La dernière publiée est la 2.79.0 (24 juillet 2025, BSD-2-Clause), et `tile-join` fusionne les archives. L'outil `pmtiles convert` transforme un MBTiles en PMTiles (go-pmtiles 1.31.2, 22 juillet 2026). GDAL (`ogr2ogr`) écrit du PMTiles depuis la 3.8, conseillé seulement pour de petits jeux. Planetiler (0.10.2, Apache-2.0) sert à tuiler OpenStreetMap. Tilemaker produit des archives à réorganiser avec `pmtiles cluster`. | <https://docs.protomaps.com/pmtiles/create> ; <https://github.com/felt/tippecanoe/releases> ; <https://github.com/protomaps/go-pmtiles/releases> ; <https://github.com/onthegomap/planetiler/releases> |
| Python : le paquet `pmtiles` (3.8.1, BSD-3-Clause, 16 septembre 2026) lit et écrit les archives. La documentation le dit encore en version bêta. | <https://pypi.org/project/pmtiles/> ; <https://docs.protomaps.com/pmtiles/> |
| **DuckDB 2.0** (la version installée dans le prototype) fournit dans son extension `spatial` les fonctions `ST_AsMVT` (agrégat qui produit une tuile vectorielle), `ST_AsMVTGeom` (découpe une géométrie à la tuile) et `ST_TileEnvelope` (emprise d'une tuile z/x/y, en EPSG:3857). Il fournit aussi `ST_CoverageSimplify_Agg`, qui simplifie un pavage en gardant les frontières communes. DuckDB ne sait pas écrire d'archive PMTiles : il faut assembler les tuiles avec le paquet Python `pmtiles`. | <https://duckdb.org/docs/2.0/core_extensions/spatial/functions.html> |
| Hébergement : il faut un stockage qui accepte les requêtes Range. Si la carte est servie depuis un autre domaine, il faut une politique CORS qui autorise GET et HEAD, accepte les en-têtes `Range` et `If-Match`, et expose `ETag`. Amazon S3, Azure et Scaleway ne parlent que HTTP/1.1 ; Cloudflare R2 et Google Cloud parlent HTTP/2. Chaque requête Range est facturée comme une lecture. | <https://docs.protomaps.com/pmtiles/cloud-storage> |
| Protomaps recommande de placer une petite fonction devant le stockage, qui traduit les adresses z/x/y en lectures par plages et laisse le CDN mettre les tuiles en cache. Servi tel quel, le fichier n'est pas compatible avec les clients z/x/y et ne profite pas du cache périphérique. | <https://docs.protomaps.com/deploy/> |
| Tailles : la documentation n'en donne aucune pour les communes, les IRIS, les carreaux ou les bâtiments. Elle indique seulement que la déduplication réduit d'au moins 70 % un fond mondial. | <https://docs.protomaps.com/pmtiles/> |

### Conséquences pour la conception

- La décision du dossier 07, « un fichier par famille de géométries, servi par plages », tient. Il faut deux
  précisions. D'abord, **la politique CORS et la prise en charge des plages font partie du cahier des charges de
  l'hébergeur** : à mettre dans la grille de choix, qui demande aussi un hébergeur qualifié pour le secteur public.
  Ensuite, **le cache du CDN sur les requêtes Range n'est pas acquis** : il varie d'un fournisseur à l'autre. Soit
  on le vérifie chez l'hébergeur retenu, soit on ajoute une petite fonction z/x/y en périphérie.
- La chaîne peut rester en Python avec DuckDB, sans dépendance système : `ST_AsMVT` produit les tuiles et le paquet
  `pmtiles` écrit l'archive. Tippecanoe (C++, en pratique sous Linux ou WSL) reste la référence pour simplifier par
  zoom et pour les gros volumes, comme les bâtiments. **À trancher par l'essai ci-dessous.**
- La séparation entre géométries et valeurs du dossier 07 est cohérente avec la lecture seule du format : les
  tuiles ne changent qu'avec le millésime des contours.

### Essai à faire ici

| Essai | Critère de réussite | Coût |
|---|---|---|
| Avec DuckDB 2.0 (extension `spatial` à installer) et le paquet `pmtiles`, produire un PMTiles des 698 communes de la Côte-d'Or (`brut_S002`), zooms 5 à 12, avec le seul code INSEE comme attribut, puis le servir en local par un serveur qui accepte les requêtes Range | L'archive s'ouvre dans MapLibre et sur pmtiles.io ; deux communes voisines ne laissent aucun jour entre elles ; taille notée (ordre de grandeur attendu : moins de 2 Mo) | 4 h |
| Même chaîne sur le fichier national S002 (à télécharger), comparée à tippecanoe sous WSL | Durée et taille mesurées pour les deux outils ; on retient DuckDB si sa taille reste dans un facteur 1,5 de celle de tippecanoe | 4 h |
| Un hébergeur candidat (stockage objet et CDN) : servir une archive, vérifier le CORS et la mise en cache des plages | Deuxième lecture d'une même tuile servie par le cache (en-tête de cache du CDN) ; temps de 100 ms ou moins depuis Dijon | 2 h |

---

## 3. Fonds IGN : Plan IGN et BD TOPO en tuiles vectorielles

**Verdict : confirmé. Les deux fonds existent en tuiles vectorielles, sans clé, sous Licence Ouverte, et se
restylent. Le service de tuiles n'a pas de limite de débit. La BD TOPO en tuiles porte les attributs utiles à la 3D
et l'identifiant RNB, ce qui va au-delà de ce que le dossier supposait.**

### Faits

| Fait | Source |
|---|---|
| Le service TMS de la Géoplateforme liste **95 couches vectorielles** (format `pbf`). Parmi elles : `PLAN.IGN`, `BDTOPO` (« BD TOPO personnalisable »), `ADMIN_EXPRESS` (« Limites administratives personnalisables »), `PCI` (cadastre vectoriel), `ISOHYPSE` (courbes de niveau), les OCS GE, les RPG, et `PLAN.OSM`, dans son édition du 1er juillet 2026. | <https://data.geopf.fr/tms/1.0.0/> (consulté le 26 novembre 2026, 0,26 s) |
| Plan IGN : tuiles à l'adresse `https://data.geopf.fr/tms/1.0.0/PLAN.IGN/{z}/{x}/{y}.pbf`, zooms 0 à 18. **Neuf styles** officiels : `standard`, `classique`, `gris`, `epure`, `attenue`, `accentue`, `transparent`, `toponymes`, `sans_toponymes`, à l'adresse `https://data.geopf.fr/annexes/ressources/vectorTiles/styles/PLAN.IGN/<style>.json`. Le style `standard` pèse 287 Ko et compte 434 couches. Il utilise les polices et le jeu d'icônes servis par la Géoplateforme. | <https://data.geopf.fr/tms/1.0.0/PLAN.IGN> et <https://data.geopf.fr/annexes/ressources/vectorTiles/styles/PLAN.IGN/standard.json> (26 novembre 2026) |
| Plan IGN : **Licence Ouverte / Open Licence** d'Etalab, sans restriction d'accès public. Les flux sont mis à jour en continu (« édition septembre 2026 »). | Fiche de métadonnées, <https://data.geopf.fr/csw?REQUEST=GetRecordById&SERVICE=CSW&VERSION=2.0.2&OUTPUTSCHEMA=http://standards.iso.org/iso/19115/-3/mdb/2.0&elementSetName=full&ID=IGNF_PLAN-IGN> (26 novembre 2026) |
| BD TOPO en tuiles : `https://data.geopf.fr/tms/1.0.0/BDTOPO/{z}/{x}/{y}.pbf`, édition du 15 septembre 2026. La plupart des couches, dont `batiment`, existent du zoom 15 au zoom 19 ; les EPCI et les arrondissements dès le zoom 8, les départements et les régions dès le zoom 4. Huit styles officiels : `classique`, `classique_simplifiee`, `bati`, `bati_date`, `bati_etages`, `routier`, `hydrographie`, `delestage`. | <https://data.geopf.fr/tms/1.0.0/BDTOPO> et <https://data.geopf.fr/tms/1.0.0/BDTOPO/metadata.json> (26 novembre 2026) |
| La couche `batiment` des tuiles porte notamment `hauteur`, `nombre_d_etages`, `nombre_de_logements`, `usage_1`, `usage_2`, `materiaux_des_murs`, `identifiants_rnb`, `appariement_fichiers_fonciers` et `cleabs` (l'identifiant stable de la BD TOPO). | <https://data.geopf.fr/tms/1.0.0/BDTOPO/metadata.json> |
| BD TOPO : Licence Ouverte. Depuis la version 3.0, chaque objet a un identifiant unique et stable. Une édition hebdomadaire (BD TOPO Express) existe depuis mai 2025, et un différentiel entre éditions trimestrielles est publié. | Fiche de métadonnées IGNF_BD-TOPO, même service CSW (26 novembre 2026) |
| **Pas de clé.** Une tuile Plan IGN au zoom 14 sur Dijon s'obtient sans clé en 0,36 s (354 Ko, non compressés). Une tuile BD TOPO au zoom 15 s'obtient en 0,22 s (467 Ko). Le service autorise toutes les origines (`access-control-allow-origin: *`) et met les tuiles en cache privé pendant 21 jours (`max-age=1814400`). | Appels anonymes du 26 novembre 2026 |
| **Limites d'usage** : les tuiles WMTS et TMS ne sont soumises à **aucune limite de débit** ; elles font exception. Pour les autres services : WMS raster 40 requêtes par seconde, WMS vecteur 50, WFS 30. Une fois la limite dépassée, le service répond 429 pendant 5 secondes, pour cette API seulement, et l'en-tête `retry-after` dit combien de temps attendre. Page modifiée le 7 août 2026. | <https://cartes.gouv.fr/aide/fr/guides-utilisateur/utiliser-les-services-de-la-geoplateforme/limites-d-usage/> (26 novembre 2026) |
| Le guide des services de diffusion donne le même schéma d'adresses : capacités, `metadata.json`, tuiles, styles. Le contenu du site est sous licence Etalab 2.0, sauf mention contraire. | <https://cartes.gouv.fr/aide/fr/guides-utilisateur/utiliser-les-services-de-la-geoplateforme/diffusion/tms/> |

### Conséquences pour la conception

- **Le fond peut être le Plan IGN restylé** : un style JSON propre, aux couleurs du système de design Atlas, qui
  pointe sur les tuiles de la Géoplateforme. C'est permis par la licence et techniquement simple, puisque le style
  standard sert de base. Il faut seulement garder la mention de l'IGN dans l'attribution. Un style plus léger que
  les 434 couches du standard sera plus rapide : partir de `epure` ou de `gris`.
- **Le plan des rues peut venir directement des tuiles BD TOPO.** Le prototype n'aurait plus à charger les
  tronçons par WFS (S356) pour les afficher. Il les garderait seulement pour les calculs. Les bâtiments en 3D se
  lisent sur `hauteur`, ou sur `nombre_d_etages` à défaut. Les tuiles portent aussi `identifiants_rnb`, qui relie
  chaque bâtiment au RNB (point 5).
- **Dépendance** : sans limite de débit sur les tuiles, rien n'empêche de servir tous les usagers depuis la
  Géoplateforme. Mais le service n'a pas d'engagement de disponibilité publié pour le TMS. Les fiches data.gouv.fr
  annoncent 99,5 % pour d'autres API. Il faut donc **prévoir un repli** : un PMTiles du fond régional, ou l'aplat
  seul des communes.
- Les tuiles du Plan IGN sont lourdes en ville (354 Ko au zoom 14 sur Dijon, sans compression). C'est à mesurer
  dans l'essai du point 1, sur le réseau de référence à 10 Mbit/s.

### Essai à faire ici

| Essai | Critère de réussite | Coût |
|---|---|---|
| Style Atlas dérivé du style `epure` (palette du système de design, polices de la Géoplateforme), édité dans Maputnik, affiché dans la page de test du point 1 | Le fond se lit sous les aplats des communes ; contraste des étiquettes conforme au RGAA (4,5:1) ; premier affichage en 2 s ou moins à 10 Mbit/s (limitation de débit de Chrome) | 6 h |
| Bâtiments de Dijon en 3D depuis les tuiles BD TOPO (`fill-extrusion` sur `hauteur`) | Rendu fluide (pas de saccade visible) au zoom 16 sur le poste de référence ; part des bâtiments sans hauteur mesurée et notée | 2 h |

---

## 4. Géoplateforme : calcul d'itinéraires et d'isochrones

**Verdict : confirmé. Le service est ouvert, sans clé ni compte, rapide, et calcule sur la BD TOPO. Le débit est
limité par adresse IP, et les deux sources officielles ne donnent pas la même limite pour l'itinéraire. Pas de
transport en commun.**

### Faits

| Fait | Source |
|---|---|
| Service « Road2 » de la Géoplateforme : capacités à `https://data.geopf.fr/navigation/getcapabilities`, itinéraire à `/navigation/itineraire`, isochrone ou isodistance à `/navigation/isochrone`, point du réseau le plus proche à `/navigation/nearest`. Les requêtes passent en GET ou en POST. | Capacités, consultées le 26 novembre 2026 ; fiches data.gouv.fr <https://www.data.gouv.fr/dataservices/api-geoplateforme-calcul-ditineraire> et <https://www.data.gouv.fr/dataservices/api-geoplateforme-calcul-disochrone-isodistance> |
| Moteurs (ressources) : `bdtopo-osrm`, pour l'itinéraire seulement (profils voiture, piéton et transport exceptionnel) ; `bdtopo-valhalla` et `bdtopo-pgr`, pour l'itinéraire et l'isochrone ; plus des graphes routiers d'autres producteurs. Les profils sont **voiture** et **piéton** : ni vélo ni transport en commun. Le calcul se fait au plus rapide ou au plus court, de départ ou d'arrivée. On peut interdire les autoroutes, les tunnels ou les ponts. La valeur de coût va jusqu'à 50 000 (secondes ou mètres, selon l'unité). Les résultats s'obtiennent en GeoJSON, en polyligne ou en WKT, dans plusieurs projections dont Lambert-93 (EPSG:2154). | Capacités, idem |
| Le réseau vient de la BD TOPO : réseau routier et tables de non-communication. | Fiches data.gouv.fr, idem |
| Accès ouvert (`access_type: open`), sans demande d'autorisation ; disponibilité annoncée : 99,5 %. | API data.gouv.fr, <https://www.data.gouv.fr/api/1/dataservices/api-geoplateforme-calcul-ditineraire/> (26 novembre 2026) |
| **Limites de débit, par adresse IP** : isochrone **5 requêtes par seconde** selon les deux sources. Itinéraire : **10 par seconde** sur cartes.gouv.fr (page du 7 août 2026), **5** sur la fiche data.gouv.fr (modifiée le 30 mars 2026). Au-delà, le service répond 429 pendant 5 secondes. | <https://cartes.gouv.fr/aide/fr/guides-utilisateur/utiliser-les-services-de-la-geoplateforme/limites-d-usage/> ; fiches data.gouv.fr |
| Licence du service : les fiches data.gouv.fr ne renseignent aucune licence (`license: null`). Les données de la BD TOPO sont sous Licence Ouverte (point 3). | API data.gouv.fr, idem |
| **Essais anonymes** (27 novembre 2026) : un isochrone de 15 minutes en voiture depuis le centre de Dijon (Valhalla) est revenu en **0,16 s** (polygone de 13 Ko) ; un isochrone de 30 minutes en **0,23 s** (42 Ko) ; un itinéraire Dijon–Beaune (OSRM) en **0,12 s** : 45,7 km et 46 minutes. La demande adressée à `bdtopo-pgr` a reçu une réponse calculée par `bdtopo-valhalla` : le service redirige donc d'un moteur à l'autre sans prévenir. Chaque réponse porte la date du graphe (`resourceVersion` : 25 ou 26 novembre 2026). | Appels à `https://data.geopf.fr/navigation/isochrone` et `/navigation/itineraire` |

### Conséquences pour la conception

- **Les isochrones à la demande sont réalistes** pour l'atelier : moins de 0,3 s par calcul, soit bien sous le
  budget de 2 s du dossier 07.
- **Les calculs en série ne passent pas par ce service.** Par exemple, le temps d'accès de chaque carreau habité au
  médecin le plus proche, sur toute la France : à 5 requêtes par seconde et par adresse IP, il faudrait des jours,
  et ce serait un usage abusif. Ces calculs se font hors ligne avec un moteur local sur la BD TOPO ou
  OpenStreetMap (OSRM ou Valhalla), ou bien on reprend des indicateurs déjà publiés, comme les APL de la DREES (S096,
  S315). Le distancier de l'INSEE (Metric) n'a pas été vérifié ici.
- **Pas de transport en commun** : l'accessibilité en bus et en train demande un calculateur sur les GTFS (point
  10), par exemple OpenTripPlanner ou r5, hors ligne.
- **Traçabilité** : il faut garder `resource` et `resourceVersion` de chaque réponse dans la provenance du calcul,
  puisque le service peut changer de moteur (de `pgr` à `valhalla`) sans prévenir.
- Une appli publique qui appelle le service depuis le navigateur répartit la limite sur les adresses IP des
  usagers. Un serveur d'Atlas qui appelle pour tous les usagers la concentre sur une seule adresse : il faut une
  file d'attente et un cache.

### Essai à faire ici

| Essai | Critère de réussite | Coût |
|---|---|---|
| Isochrones de 10, 20 et 30 minutes depuis 10 France services de la Côte-d'Or (S311), espacés d'au moins 250 ms ; population couverte calculée sur les carreaux S351 | 30 réponses en moins de 30 s, sans erreur 429 ; population couverte cohérente, à 10 % près, avec la population des communes traversées | 3 h |
| Comparaison de Valhalla et OSRM sur 20 itinéraires de la Côte-d'Or | Écart de durée médian de 10 % ou moins ; sinon, documenter le moteur retenu | 2 h |

---

## 5. Référentiel national des bâtiments (RNB)

**Verdict : confirmé, et plus utile que le dossier ne le supposait. Le RNB existe, il est sous Licence Ouverte 2.0
et s'interroge par une API sans clé. Il porte un point et une forme par bâtiment, ses adresses BAN et les
identifiants de la BD TOPO et de la BDNB. Sa couverture de la Côte-d'Or reste à mesurer.**

### Faits

| Fait | Source |
|---|---|
| Le RNB est un service public numérique : il répertorie les bâtiments du territoire et donne à chacun un **identifiant unique et pérenne**, l'ID-RNB. Il est financé par l'ADEME, le CSTB, la DGALN et l'IGN. Ses bâtiments viennent surtout de la fusion de la BDNB (CSTB) et de la BD TOPO (IGN). Les mises à jour arrivent par les nouveaux millésimes de ces deux bases, par les flux d'autorisations d'urbanisme des collectivités et par les signalements. | <https://rnb.beta.gouv.fr/> ; <https://www.data.gouv.fr/datasets/referentiel-national-des-batiments/> (27 novembre 2026) |
| Licence : **Licence Ouverte 2.0** (`lov2`), mise à jour **hebdomadaire**. On trouve un fichier par département : celui de la Côte-d'Or, `RNB_21.csv.zip`, pèse 90 Mo (21 novembre 2026). Le fichier national pèse 11,7 Go compressé (23 novembre 2026). | API data.gouv.fr, <https://www.data.gouv.fr/api/1/datasets/referentiel-national-des-batiments/> (27 novembre 2026) |
| Plus de **40 millions** d'ID-RNB ont été créés à l'initialisation, en janvier 2024. Un identifiant ne change plus une fois attribué, même quand la forme ou les adresses du bâtiment changent, et n'est jamais réutilisé. Quand deux bâtiments fusionnent, les anciens identifiants sont désactivés et le lien avec le nouveau est gardé. | Blog du RNB, article du 10 février 2025, <https://rnb.beta.gouv.fr/blog/historisation-des-id-rnb-comment-a-ete-concu-le-rnb-pour-suivre-tracer-et-remonter-jusqua-la-creation-des-identifiants-batiments> (27 novembre 2026) |
| API : `https://rnb-api.beta.gouv.fr/api/alpha/buildings/`. Elle permet de consulter un bâtiment par son ID, de lister les bâtiments page par page (filtre par code INSEE ou par rectangle), de retrouver l'ID à partir d'un point, d'une adresse ou d'une parcelle, de suivre les changements entre deux dates, et d'éditer le RNB (l'édition demande un compte). Limite : 20 requêtes par seconde et par adresse IP, sauf pour les tuiles. | <https://rnb-fr.gitbook.io/documentation/api-et-outils/api-batiments> (27 novembre 2026) |
| **Essai anonyme** (27 novembre 2026, rectangle d'environ 150 × 110 m autour de la place de la Libération à Dijon) : réponse en **0,39 s**. Chaque bâtiment porte son `rnb_id`, son `status` (« constructed »), un `point`, une `shape` (multipolygone), des `addresses` (identifiant BAN, code INSEE) et des `ext_ids` (identifiant BDNB, identifiant BD TOPO `BATIMENT…` avec son édition). La réponse se lit par curseur (`next`). | Appel à `https://rnb-api.beta.gouv.fr/api/alpha/buildings/?bb=…` |
| Tuiles vectorielles du RNB : `…/api/alpha/tiles/{x}/{y}/{z}.pbf` pour les points et `…/tiles/shapes/{x}/{y}/{z}.pbf` pour les formes. Attention à l'ordre inhabituel x, y, z. Leur usage est libre **à partir du zoom 16**. La forme sert à identifier le bâtiment : ce n'est **pas une emprise de référence**. | <https://rnb-fr.gitbook.io/documentation/api-et-outils/tuiles-vectorielles> (27 novembre 2026) |
| Le site du RNB compte 38 bases qui portent déjà l'ID-RNB, dont les DPE (ADEME), les fichiers fonciers (Cerema), la BD TOPO (IGN), la BDNB, le registre des copropriétés (ANAH) et Acceslibre. | <https://rnb.beta.gouv.fr/> (27 novembre 2026) |
| La couche `batiment` de la BD TOPO en tuiles porte le champ `identifiants_rnb` et le champ `appariement_fichiers_fonciers` (point 3). | <https://data.geopf.fr/tms/1.0.0/BDTOPO/metadata.json> (26 novembre 2026) |

### Conséquences pour la conception

- **L'ID-RNB doit être l'identifiant du bâtiment dans le modèle de connaissances** (dossier 02). Une adresse ou un
  `cleabs` de la BD TOPO serait moins stable. C'est lui qui relie la BD TOPO (forme, hauteur, usage), le DPE (S071,
  déjà chargé), les fichiers fonciers et les copropriétés.
- La géométrie affichée reste celle de la BD TOPO (en tuiles, point 3). Le RNB donne l'identifiant et les liens,
  pas l'emprise de référence.
- Il faut un **contrôle de couverture** : les DPE de la Côte-d'Or (S071) portent-ils l'ID-RNB, et dans quelle
  proportion ? Le dossier 03 classe le coût « faible à moyen » ; sans la mesure de couverture, ce n'est pas
  vérifiable.
- **Les fichiers fonciers** (Cerema) sont réputés réservés aux ayants droit, sous convention, hors open data.
  **Ce point n'a pas été vérifié ici** (voir l'essai).

### Essai à faire ici

| Essai | Critère de réussite | Coût |
|---|---|---|
| Télécharger `RNB_21.csv.zip` (90 Mo) ; compter les bâtiments actifs par commune ; comparer au nombre de bâtiments de la BD TOPO en Côte-d'Or (WFS, comptage seul) et à la part des DPE de S071 qui portent un ID-RNB | Écart RNB–BD TOPO sous 10 % pour 95 % des communes ; part des DPE reliés notée ; liste des communes qui s'écartent | 4 h |
| Vérifier les conditions d'accès aux fichiers fonciers (Cerema, site Datafoncier) pour une collectivité et pour un service de l'État | Conditions écrites et sourcées ; décision sur leur place dans Atlas (atelier réservé ou rien) | 1 h |

---

## 6. BPE géolocalisée de l'INSEE

**Verdict : confirmé, avec une correction. La BPE existe au point, en Lambert 93 pour la métropole, avec un
indicateur de qualité. Mais le fichier au point est du millésime 2025 sur la géographie de 2025. La BPE chargée
dans le prototype (S085) ne contient aucune coordonnée.**

### Ce que contient le prototype

Le contrat S085 lit le jeu Melodi `DS_BPE` (fichier `DS_BPE_2025_CSV_FR`, 14,4 Mo, acquis le 5 novembre 2026) :
ce sont des **nombres d'équipements par commune** et par type (`FACILITY_TYPE`), sans coordonnées. Le catalogue
Melodi le décrit comme un « dénombrement des équipements » par niveau géographique : commune, EPCI, département.
Le dossier 01 l'avait déjà relevé (« sans coordonnées »).

- Contrat : `contrats/sources.yaml`, entrée S085 ; verrou : `contrats/sources.lock.yaml`, entrée S085.
- Catalogue Melodi : <https://api.insee.fr/melodi/catalog/DS_BPE> (27 novembre 2026). Couverture : 1er janvier 2025 ;
  modifié le 12 novembre 2026.

### Faits

| Fait | Source (consultée le 27 novembre 2026) |
|---|---|
| Fichier détail « Équipements géolocalisés (commerce, services, sport, santé…) en 2025 » : millésime **BPE 2025**, toutes les données sur la **géographie au 1er janvier 2025**. Formats : CSV (archive `BPE25.zip`, 130 Mo) et Parquet (`BPE25.parquet`, 164 Mo). Version du fichier : novembre 2026. | <https://www.insee.fr/fr/statistiques/8217525> |
| Le fichier est **actualisé chaque mois**, pour tenir compte des chefs d'entreprise qui s'opposent à la diffusion de leurs données sur sirene.fr. Les données nominatives, l'adresse et la position des entrepreneurs individuels sont anonymisées. Depuis la BPE 2024 (arrêté du 3 janvier 2024), les noms, raisons sociales et adresses des équipements sont diffusés. | Idem |
| Variables de position : `LAMBERT_X` et `LAMBERT_Y`, avec `EPSG`, qui vaut **2154 (Lambert 93) en métropole** et l'UTM local outre-mer. S'y ajoutent `LONGITUDE` et `LATITUDE` (degrés décimaux), `QUALITE_XY` (B bonne, A acceptable, M mauvaise, _U indéterminée, _Z sans objet), `QUALITE_GEOLOC`, `DCIRIS` (code IRIS) et `QUALI_IRIS`, `NOMRS` (nom). | Dessin du fichier et modalités, <https://www.insee.fr/fr/metadonnees/source/fichier/BPE25_anonymisee_dessin_fichier.csv> et <https://www.insee.fr/fr/metadonnees/source/fichier/BPE25_anonymisee_varmod.csv> (27 novembre 2026) |
| Qualité de la BPE 2025 : **bonne** (écart de moins de 100 m) pour 82,7 % des équipements ; **acceptable** (100 à 500 m) pour 3,2 % ; **mauvaise** (plus de 500 m, avec parfois une position tirée au hasard) pour 6,4 % ; **indéterminée** pour 7,3 % (gares, aéroports, équipements sportifs, bornes de recharge, dont la position vient du producteur) ; **non géolocalisé** pour 0,4 % (Mayotte et 1,8 % des équipements sportifs). L'INSEE ne garantit pas ces seuils. | <https://www.insee.fr/fr/metadonnees/source/operation/s2278/gestion-qualite> (27 novembre 2026) |
| Licence : sauf mention contraire, les données publiques d'insee.fr sont sous **Licence Ouverte 2.0**, à condition de citer la source (« Source : Insee ») et la date de dernière mise à jour. | Mentions légales, <https://www.insee.fr/fr/information/2008466> (d'après le moteur de recherche, 27 novembre 2026 ; page non ouverte) |

### Conséquences pour la conception

- La BPE au point se charge en **nouvelle source**, en Parquet, filtrée sur le département par `DEPCOM`. Il ne
  faut pas modifier S085 : ses nombres par commune servent aux indicateurs.
- **Deux géographies coexistent** : la BPE au point est sur le COG 2025, le reste du prototype sur le COG 2026. Le
  rattachement à la commune doit passer par la table de passage du COG, ou par la position (contours S002).
- **La qualité de position doit apparaître** : un équipement de qualité M ou _U ne peut pas servir à un calcul de
  distance au mètre. La légende doit le dire (règle des sept états), et le calcul d'accessibilité doit écarter ou
  signaler ces points.
- La mise à jour mensuelle (oppositions) oblige à **figer l'empreinte du fichier** dans le verrou, comme pour les
  autres sources, et à relire le fichier à chaque acquisition.

### Essai à faire ici

| Essai | Critère de réussite | Coût |
|---|---|---|
| Contrat et acquisition de `BPE25.parquet`, lu à distance avec DuckDB et filtré sur la Côte-d'Or ; nombres par commune et par type comparés à S085 ; répartition de `QUALITE_XY` | Nombres identiques à S085 pour au moins 99 % des couples commune et type (l'écart tient aux changements de COG et aux oppositions) ; part de B et A en Côte-d'Or notée ; points hors de leur commune comptés | 3 h |

---

## 7. Carroyage Filosofi à 200 m et à 1 km

**Verdict : infirmé sur le millésime. Le carroyage Filosofi 2021 est paru en février 2026, alors que le prototype
charge Filosofi 2019 (S351). La règle de secret est confirmée : au moins 11 ménages fiscaux. Le dossier 04 la
décrit mal : l'INSEE ne publie pas de carreaux regroupés, il publie chaque carreau avec une valeur imputée à partir
d'un groupe qu'il ne diffuse pas. Enfin, le nombre d'habitants n'est jamais imputé, ce qui contredit la légende
actuelle du calque.**

### Ce que contient le prototype

- Contrat S351 (`contrats/sources.yaml`) : fichier `Filosofi2019_carreaux_200m_csv.zip`, carreaux qui touchent une
  commune de la Côte-d'Or, colonnes `idcar_200m`, `ind`, `i_est_200`. Le contrat note : « valeurs approchées par
  l'INSEE sous 11 ménages ». Le verrou compte **16 304 carreaux** (acquis le 17 novembre 2026).
- Lecture du fichier local (`donnees/brutes/S351/carreaux_200m_21.csv`, le 27 novembre 2026) : **11 942 carreaux
  sur 16 304 (73 %) ont `i_est_200 = 1`**. Ils regroupent 102 369 individus sur 500 569 (20 %). Le nombre
  d'individus prend des valeurs en demi-unités (par exemple 8,5), que le carreau soit imputé ou non : ce n'est donc
  pas un effet de l'imputation.
- La légende du calque (`proto/calques.py`, fonction `publier_calques`) dit : « Sous 11 ménages, l'INSEE publie
  des valeurs approchées pour protéger le secret statistique (N % des carreaux ici) ». Le calque montre pourtant le
  **nombre d'habitants** (`ind`), que l'INSEE ne rend jamais approché (voir plus bas).
- Le dossier 04 (`propositions/atlas-conception/04-experience.md`, tableau des géographies) écrit : « l'INSEE regroupe
  les carreaux de moins de 11 ménages (à revérifier dans la documentation de S351) ».

### Faits

| Fait | Source |
|---|---|
| « Revenus, pauvreté et niveau de vie en 2021 – Données carroyées » : **millésime Filosofi 2021**, paru en **février 2026** (pages datées des 12 et 16 février 2026). Trois fichiers : niveau naturel, carreaux de 1 km, carreaux de 200 m. Chacun existe en CSV, en GeoPackage et en Shapefile (`Filosofi2021_carreaux_200m_csv.zip`, etc.). | <https://www.insee.fr/fr/statistiques/8735162?sommaire=8735243> ; <https://www.insee.fr/fr/statistiques/8735171?sommaire=8735243> ; <https://www.insee.fr/fr/statistiques/8735108?sommaire=8735243> (27 novembre 2026) |
| Le millésime précédent, Filosofi 2019, est paru le 12 octobre 2023 : c'est celui que charge S351. | <https://www.insee.fr/fr/statistiques/7655475> (27 novembre 2026) |
| **Règle de secret** : la source étant fiscale, il faut au moins **11 ménages fiscaux** par unité géographique diffusée. En dessous, l'information n'est pas diffusée telle quelle. | Documentation Filosofi 2021, partie I.5, <https://www.insee.fr/fr/statistiques/fichier/8735106/documentation_donnees-carroyees_filosofi2021.pdf> (27 novembre 2026) |
| **Imputation, pas regroupement** : l'INSEE forme des groupes de carreaux voisins qui totalisent au moins 11 ménages, en descendant du niveau naturel vers le carreau de 200 m. Il affecte ensuite à chaque carreau la valeur du groupe, répartie au prorata de ses individus. Le carreau reste publié seul, avec l'indicateur `i_est_200 = 1`. Depuis le millésime 2019, **le groupe d'imputation n'est plus diffusé**. On compte 214 451 groupes d'au moins deux carreaux ; le plus grand en compte 40. | Idem, partie III.2 |
| **Le nombre de personnes par carreau est la seule variable diffusée sans restriction**, quel que soit le nombre de ménages. Le nombre de ménages et les autres variables sont imputés. La même phrase figure dans la documentation de Filosofi 2019. | Idem, note 7 ; <https://www.insee.fr/fr/statistiques/fichier/7655513/documentation_donnees-carroyees_filosofi2019.pdf> (27 novembre 2026) |
| Le **niveau naturel** est un pavage de carreaux de 200 m à 64 km, découpés tant que chaque carreau garde 11 ménages ou plus. Il donne des valeurs exactes, sans imputation. Il compte 146 641 carreaux, dont 17 % de 200 m et 41 % de 1 km. | Idem, parties II.1 et III.4 |
| Volumes 2021 (France métropolitaine, Martinique et La Réunion) : **2 324 577 carreaux de 200 m habités**, dont 78 % imputés ; 376 800 carreaux de 1 km, dont 64 % imputés. Dans le fichier métropolitain, 79 % des carreaux de 200 m sont imputés et ils regroupent 20 % de la population. On compte 28,8 millions de ménages fiscaux et 63,8 millions d'individus. Pour comparaison, Filosofi 2019 comptait 2 313 783 carreaux de 200 m. | Idem, parties I et III.4 ; documentation 2019 |
| **Précautions de l'INSEE** : en zone rurale, ne pas travailler sous la taille d'un canton, et lisser les données. Ne pas comparer deux millésimes carroyés, parce que les écarts mêlent l'évolution réelle et les progrès de la géolocalisation. Ne jamais comparer la somme des carreaux d'une commune à sa population du recensement. | Idem, partie III.7 |
| **Grille** : elle est construite en LAEA (EPSG:3035), et l'identifiant INSPIRE (`CRS3035RES200mN…E…`) donne le coin sud-ouest dans cette projection. Les contours fournis sont reprojetés en Lambert 93 (EPSG:2154) pour la métropole. La variable `lcog_geo` donne les communes du carreau dans le **COG du 1er janvier 2021**. | Idem, partie IV.3 et dictionnaire des variables |
| Licence : la documentation ne cite aucune licence. Par défaut, ce sont les conditions d'insee.fr qui s'appliquent : Licence Ouverte 2.0, avec mention de la source (point 6). | Idem ; mentions légales d'insee.fr |

### Conséquences pour la conception

- **Passer S351 à Filosofi 2021.** Ce changement de contrat ne touche ni un seuil ni une règle : c'est un nouveau
  millésime de la même source, à proposer à T. Le calque change de millésime : on ne montre ni n'interprète d'écart
  avec la carte de 2019.
- **Corriger la légende du calque des habitants** : le nombre d'habitants n'est pas approché. Seules les autres
  variables le sont (ménages, revenus, pauvreté). La part des carreaux imputés ne se mentionne que pour un calque de
  ces variables. Correction à proposer à T, puisqu'elle touche un libellé public.
- **Corriger le dossier 04** : remplacer « l'INSEE regroupe les carreaux » par « l'INSEE impute aux carreaux de
  moins de 11 ménages une valeur calculée sur un groupe de carreaux voisins, qu'il ne publie pas ».
- Pour un indicateur de revenu ou de pauvreté sous la commune, le **niveau naturel** est la seule maille exacte :
  c'est elle qu'il faut afficher, avec ses carreaux de taille variable. L'agrégation à façon (atelier) doit suivre
  la règle de l'INSEE (pas sous le canton en zone rurale) et le dire à l'utilisateur.
- Volumétrie : environ 2,3 millions de carreaux habités de 200 m pour la France, ce qui confirme l'ordre de
  grandeur du dossier 07 (« quelques millions »).

### Essai à faire ici

| Essai | Critère de réussite | Coût |
|---|---|---|
| Contrat S351 sur `Filosofi2021_carreaux_200m_csv.zip` (et un nouveau contrat pour le niveau naturel), sur la Côte-d'Or | Somme de `ind` des carreaux de la Côte-d'Or notée et comparée à 2019 (pour information, sans l'afficher) ; part des carreaux imputés notée ; `ind` jamais imputé (même distribution pour `i_est_200` à 0 et à 1, en demi-unités) | 2 h |
| PMTiles des carreaux de 200 m de la France entière (2,3 millions de polygones, attribut `ind` seul), zooms 10 à 14 | Taille et durée de génération notées ; aucune tuile de plus de 500 Ko | 3 h |

---

## 8. Géoportail de l'urbanisme (GPU)

**Verdict : confirmé. Les documents d'urbanisme et les servitudes sont accessibles sans clé, sous Licence Ouverte,
par l'API Carto et par le WFS de la Géoplateforme. La couverture de la Côte-d'Or a pu être mesurée : 40 % des
communes ont un document publié, 55 % sont au RNU, et 4 % n'ont ni l'un ni l'autre.**

### Faits

| Fait | Source |
|---|---|
| **API Carto, module GPU** (`https://apicarto.ign.fr/api/gpu`) : pour une géométrie (point ou surface), elle renvoie la commune (au RNU ou non, supprimée ou non), le document d'urbanisme (PLU, PLUi, POS, carte communale, PSMV) et son emprise, les zonages, les secteurs de carte communale, les prescriptions et les informations, ainsi que les actes et les assiettes des **servitudes d'utilité publique**. La fiche data.gouv.fr indique : « données en licence ouverte », API en usage libre ; disponibilité annoncée de 99,5 %. | Fiche data.gouv.fr, <https://www.data.gouv.fr/dataservices/api-carto-module-geoportail-de-lurbanisme-gpu> et son API (27 novembre 2026) |
| **WFS de la Géoplateforme** : couches `wfs_du:` (`municipality`, `document`, `doc_urba`, `doc_urba_com`, `zone_urba`, `secteur_cc`, `prescription_*`, `info_*`, `habillage_*`) et `wfs_sup:` (`servitude`, `acte_sup`, `assiette_sup_*`, `generateur_sup_*`, `gestionnaire_sup`, `municipality_sup`). Limite : 30 requêtes par seconde. | Capacités, <https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetCapabilities> (27 novembre 2026, 0,58 s, 5,4 Mo) ; limites d'usage (point 3) |
| **Essais anonymes** (27 novembre 2026) : l'API Carto renvoie Dijon (21231) « hors RNU » en 0,36 s. Elle trouve au centre de Dijon le document `242100410_PLUi_20260602` (PLUi de Dijon Métropole, en production depuis le 22 juin 2026). L'API du GPU (`https://www.geoportail-urbanisme.gouv.fr/api/document?grid=242100410`) liste les 8 versions de ce document, archives comprises, en 0,55 s. | Appels à `apicarto.ign.fr/api/gpu/municipality`, `/api/gpu/document` et `geoportail-urbanisme.gouv.fr/api/document` |
| **Couverture de la Côte-d'Or**, mesurée par trois requêtes WFS le 27 novembre 2026 : 698 communes actives (706 avec les communes supprimées). **387 sont au RNU (55 %).** **281 ont au moins un document en production (40 %).** Les documents publiés couvrent 285 codes de commune, dont 4 qui ne sont plus actifs : 136 ont un PLU, 51 un PLUi, 17 une carte communale, et 81 un document dont l'identifiant, à l'ancien format, ne dit pas le type. **30 communes (4 %) ne sont ni au RNU ni couvertes par un document publié.** | `wfs_du:municipality` (filtres `insee LIKE '21%'`, `is_rnu`, `is_deleted`) et `wfs_du:doc_urba_com` (filtre `insee LIKE '21%'`) |
| La publication des nouvelles versions des documents d'urbanisme sur le GPU est **obligatoire depuis le 1er janvier 2020**. Depuis **janvier 2023**, la publication sur le GPU, avec la transmission au préfet, rend le document exécutoire. Le GPU est aussi la plateforme nationale de centralisation des servitudes d'utilité publique. Page mise à jour le 2 septembre 2024. | <https://www.ecologie.gouv.fr/politiques-publiques/geoportail-lurbanisme-mode-demploi> (27 novembre 2026) |

### Conséquences pour la conception

- La couche « urbanisme » d'Atlas peut se construire sur le GPU, avec **trois états à distinguer** sur la carte :
  « document publié » (avec son type et sa date), « au RNU » et « aucun document publié dans le GPU ». Le
  troisième état ne veut pas dire qu'il n'existe aucun document. C'est la règle des sept états : on ne transforme
  pas une absence en zéro.
- Le zonage (`zone_urba`) se télécharge par le WFS, qui tolère 30 requêtes par seconde : il peut alimenter un
  PMTiles du département, régénéré à chaque nouvelle version d'un document. Une seule page de résultats a suffi
  ici pour les 288 lignes de la Côte-d'Or.
- Les servitudes (SUP) sont dans le même service : PPR, monuments historiques, sites. Leur exhaustivité dépend des
  gestionnaires. **À vérifier par catégorie** avant d'en tirer une conclusion.
- Le GPU donne le droit en vigueur, pas son interprétation. Toute lecture automatique doit renvoyer au document et
  au certificat d'urbanisme.

### Essai à faire ici

| Essai | Critère de réussite | Coût |
|---|---|---|
| Contrat « documents d'urbanisme de la Côte-d'Or » (`wfs_du:doc_urba_com` et `wfs_du:municipality`), puis carte des trois états sur les 698 communes | 698 communes classées ; les 30 « ni RNU ni document » listées et soumises à la DDT pour avis ; empreinte stable sur deux acquisitions du même jour | 3 h |
| Zonage `zone_urba` du PLUi de Dijon Métropole en PMTiles, affiché sous les aplats | Zones lisibles au zoom 14 ; libellé et type de zone au survol (noms des champs à relever dans le service, non vérifiés ici) ; taille de l'archive notée | 3 h |
| SUP de la Côte-d'Or par catégorie (`wfs_sup:assiette_sup_s`), comparées aux monuments historiques (S331) et aux risques GASPAR (S117) | Part des monuments S331 qui ont une servitude AC1 dans le GPU notée | 3 h |

---

## 9. Géorisques, DVF et cadastre Etalab

### 9.1 Géorisques

**Verdict : confirmé pour l'API (ouverte, sans clé, 1 000 requêtes par minute et par adresse IP). La licence de
l'API reste à vérifier sur Géorisques même ; les fichiers GASPAR déjà chargés sont sous Licence Ouverte 2.0.**

| Fait | Source |
|---|---|
| API Géorisques, `https://georisques.gouv.fr/api/v1/` : accès ouvert, **1 000 requêtes par minute et par adresse IP**. Elle interroge un territoire par code INSEE ou par position. Contenu : AZI, arrêtés CatNat, cavités, DICRIM, PPR (documents, états, familles de risques), installations classées (aussi en CSV), mouvements de terrain, obligations légales de débroussaillement, PAPI, radon, sismicité, retrait-gonflement des argiles, sites et sols pollués, registre des émissions polluantes, rapports de risques. La fiche ne renseigne aucune licence. | Fiche data.gouv.fr, <https://www.data.gouv.fr/dataservices/api-georisques> et son API (27 novembre 2026) |
| **Essai anonyme** (27 novembre 2026) : `GET /api/v1/gaspar/risques?code_insee=21231` a répondu en **0,23 s** avec la liste des risques de Dijon (inondation, crue lente, ruissellement, mouvement de terrain, effondrements, chutes de blocs, etc.). | Appel à l'API |
| La documentation `https://www.georisques.gouv.fr/doc-api` a refusé la lecture automatique (HTTP 406). Le chemin `/api/v1/api-docs` n'existe pas (404). **La licence de l'API et ses conditions n'ont donc pas pu être lues.** | Essais du 27 novembre 2026 |
| Le prototype charge déjà la base GASPAR en fichier (`gaspar.zip`) : arrêtés CatNat (S116) et risques du dossier départemental (S117), sous Licence Ouverte 2.0 d'après les contrats. | `contrats/sources.yaml`, entrées S116 et S117 |

**Conséquences.** Pour l'atelier, l'API sert aux questions sur un point (« quels risques à cette adresse ? »). Pour
la carte, il vaut mieux charger les fichiers (GASPAR, PPR, ICPE), sous contrat et avec leur empreinte. Les zonages
réglementaires (PPR) existent aussi comme servitudes dans le GPU (point 8).

| Essai | Critère de réussite | Coût |
|---|---|---|
| Lire la page de licence et de conditions de Géorisques dans un navigateur ; relever la licence de l'API et des téléchargements (PPR, ICPE) | Licence écrite, avec son adresse, dans le contrat de la future source | 0,5 h |

### 9.2 DVF (Demandes de valeurs foncières), brut et géolocalisé

**Verdict : confirmé, avec deux contraintes fortes qui touchent les fiches publiques. La licence est la Licence
Ouverte 2.0, mais les conditions d'utilisation de la DGFiP interdisent la réidentification et l'indexation par les
moteurs de recherche. Ces conditions ne fixent pas de durée de conservation : c'est au réutilisateur de la définir.**

| Fait | Source |
|---|---|
| DVF (DGFiP) : Licence Ouverte 2.0, mise à jour chaque semestre (avril et octobre ; dernière le 12 octobre 2026). Chaque mise à jour remplace tous les fichiers. Le jeu couvre les **cinq dernières années**, sauf l'Alsace, la Moselle et Mayotte. | <https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres/> et son API (27 novembre 2026) |
| Les conditions d'utilisation de la DGFiP (16 octobre 2020) s'appuient sur les articles L. 112 A et R.* 112 A-3 du Livre des procédures fiscales. (1) La réutilisation ne peut avoir **ni pour objet ni pour effet de réidentifier** les personnes ; aucun traitement ne doit aboutir à une identification plus poussée que celle du fichier publié. (2) Elle n'est autorisée **que pour concourir à la transparence des marchés fonciers et immobiliers**. (3) Les informations **ne peuvent pas être indexées par les moteurs de recherche** ; le réutilisateur doit l'empêcher (fichier `robots.txt`, contrôle qu'un humain consulte). (4) Les règles du RGPD s'appliquent : information des personnes, droits d'accès et d'opposition, **durée de conservation à définir par le responsable du traitement**. | Conditions générales d'utilisation, <https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres/20201026-172435/conditions-generales-dutilisation-20201016.pdf> (27 novembre 2026) |
| DVF géolocalisé (data.gouv.fr) : jeu dérivé, Licence Ouverte 2.0, CSV en UTF-8. On y trouve un identifiant de parcelle compatible avec le cadastre Etalab, la **position à la parcelle en WGS 84** et les codes du COG 2026. Il est fourni par année, avec un fichier unique sur cinq ans glissants (juillet 2021 à juin 2026). Les cinq années sont retraitées à chaque livraison, et `id_mutation` n'est pas stable d'une livraison à l'autre. Depuis le 20 octobre 2026, le géocodage suit les millésimes successifs du cadastre. | <https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres-geolocalisees/> et son API (27 novembre 2026) |
| Le prototype ne charge que les **statistiques DVF par commune** (S069 : prix médian au m² et nombre de ventes). Aucune mutation n'y est chargée. | `contrats/sources.yaml`, entrée S069 |

**Conséquences.**

- **Pas de mutation individuelle sur les pages publiques indexées** : les près de 8 000 fiches statiques sont des
  pages publiques que les moteurs de recherche peuvent indexer (aucune règle d'exclusion n'a été vérifiée ici). Une carte des ventes, point par point, ne peut aller que dans
  l'atelier, réservé aux agents et non indexé, ou dans une page exclue de l'indexation et protégée contre les
  robots. Les fiches publiques gardent les agrégats (S069), qui restent conformes.
- Le registre des traitements d'Atlas doit fixer une **durée de conservation** pour DVF au point. Proposition, à
  valider par T et par le délégué à la protection des données : ne garder que les cinq années de la dernière
  livraison, et remplacer le tout à chaque livraison, comme le fait la DGFiP.
- Comme `id_mutation` n'est pas stable, la clé de la mutation se reconstruit dans la chaîne. L'identifiant de
  parcelle sert au lien avec le cadastre.

| Essai | Critère de réussite | Coût |
|---|---|---|
| Contrat DVF géolocalisé de la Côte-d'Or, chargé dans l'atelier seulement ; vérifier qu'aucune page publique n'en reçoit une ligne (test de publication) | Le test échoue si une mutation apparaît dans `site/` ; médianes par commune recalculées et comparées à S069 (écart noté) | 3 h |

### 9.3 Cadastre Etalab

**Verdict : confirmé pour les formats. Licence à préciser : la fiche data.gouv.fr du jeu « Cadastre » d'Etalab
indique la Licence Ouverte 1.0, alors que le PCI de la DGFiP, dont il dérive, est sous Licence Ouverte 2.0.**

| Fait | Source |
|---|---|
| Le cadastre Etalab redistribue le PCI Vecteur (EDIGÉO), avec les données de l'Eurométropole de Strasbourg. Couches : communes, sections, préfixes de sections, feuilles, parcelles, subdivisions fiscales, lieux-dits, bâtiments. Formats : GeoJSON (par commune, EPCI, département ou France) et Shapefile (par département ou France) ; GeoParquet et MBTiles pour la France entière, sur les derniers millésimes. Le millésime en cours est le **1er septembre 2026** ; on peut écrire `latest` dans l'adresse. | <https://cadastre.data.gouv.fr/datasets/cadastre-etalab> (27 novembre 2026) |
| Côte-d'Or, millésime du 1er septembre 2026 : parcelles en GeoJSON compressé, **138 Mo** ; bâtiments, **27 Mo** (tailles lues dans les en-têtes HTTP, sans téléchargement). | En-têtes de `https://cadastre.data.gouv.fr/data/etalab-cadastre/latest/geojson/departements/21/cadastre-21-parcelles.json.gz` (redirection vers le stockage OVH) |
| Licences : le jeu « Cadastre » publié par data.gouv.fr porte la licence `fr-lo` (Licence Ouverte 1.0). Le « Plan cadastral informatisé » de la DGFiP porte la Licence Ouverte 2.0 (`lov2`), avec une mise à jour trimestrielle. Le PCI Vecteur couvre 34 700 communes ; Strasbourg et quelques communes voisines n'y sont pas. | API data.gouv.fr, <https://www.data.gouv.fr/api/1/datasets/cadastre/> et <https://www.data.gouv.fr/api/1/datasets/plan-cadastral-informatise/> (27 novembre 2026) |
| La Géoplateforme sert aussi le cadastre en tuiles vectorielles (couche TMS `PCI`) et le Plan IGN contient des couches `parcellaire_parcelle` et `parcellaire_section`. | Point 3 |

**Conséquences.** Pour l'affichage, les tuiles `PCI` de la Géoplateforme suffisent, sans rien héberger. Pour les
calculs (rattacher une mutation DVF, un DPE ou une friche à sa parcelle), on charge le GeoJSON départemental.
Les deux sont des licences ouvertes d'Etalab qui demandent surtout de citer la source : le contrat cite les deux
producteurs (DGFiP et Etalab) et les deux licences, jusqu'à ce que l'écart de version soit éclairci.

| Essai | Critère de réussite | Coût |
|---|---|---|
| Contrat « parcelles de la Côte-d'Or » (cadastre Etalab, GeoJSON) ; jointure avec les identifiants de parcelle de DVF géolocalisé | Plus de 99 % des parcelles de DVF retrouvées ; parcelles introuvables listées | 2 h |

---

## 10. transport.data.gouv.fr, OpenStreetMap et BAN

### 10.1 transport.data.gouv.fr (GTFS)

**Verdict : confirmé. Le point d'accès national est lisible sans clé. Un tiers des jeux GTFS sont sous ODbL, ce
qui oblige à séparer les licences dans les tuiles et les tableaux qui en dérivent.**

| Fait | Source |
|---|---|
| Le catalogue complet (`https://transport.data.gouv.fr/api/datasets`) se lit sans clé : 818 jeux, réponse en 0,37 s (2,6 Mo), dont 499 de transport public régulier. **493 jeux contiennent au moins une ressource GTFS** : 315 sont sous Licence Ouverte 2.0, **162 sous ODbL**, 11 sans licence précisée, 3 sous Licence Ouverte 1.0 et 2 sous « licence Mobilités ». | API du point d'accès national (27 novembre 2026) |
| Les quatre jeux de S355 : Divia (Dijon), Côte&Bus (Beaune) et Mobigo (Bourgogne-Franche-Comté) sont sous Licence Ouverte 2.0 ; SNCF (TGV, Intercités, TER) est sous **ODbL**. Cela confirme le contrat. | Idem ; `contrats/sources.yaml`, entrée S355 |
| Une adresse par jeu (`/api/datasets/<slug>`) répond 404 : le prototype lit donc le catalogue entier, ce qui est un bon choix. | Essai du 27 novembre 2026 ; `proto/transports.py` |

**Conséquences.** Les arrêts et les fréquences tirés du GTFS de la SNCF forment une base dérivée sous ODbL (point
10.2) : on les publie dans une couche à part, sous ODbL, avec leur attribution. Un calcul d'accessibilité en
transport en commun (point 4 : le service de l'IGN n'en fait pas) se fait hors ligne sur ces GTFS.

| Essai | Critère de réussite | Coût |
|---|---|---|
| Temps d'accès en transport en commun depuis 20 communes de la Côte-d'Or vers Dijon (gare), un mardi à 8 h, avec un calculateur libre (r5 ou OpenTripPlanner) sur les GTFS de S355 | Temps calculés et contrôlés à la main sur 3 trajets avec les fiches horaires ; licence de chaque résultat notée (ODbL dès que le GTFS de la SNCF intervient) | 6 h |

### 10.2 OpenStreetMap (ODbL)

**Verdict : confirmé dans les grandes lignes, à faire valider par un juriste pour les tuiles vectorielles.
L'ODbL n'impose le partage à l'identique qu'aux types d'objets qui mêlent des données d'OSM. Aucune ligne
directrice de la Fondation OSM ne tranche explicitement le cas des tuiles vectorielles.**

| Fait | Source |
|---|---|
| **Couches horizontales** (ligne directrice approuvée par le conseil de la Fondation OSM le 6 juin 2014) : on raisonne par **type d'objet**, pas par couche. Un type d'objet dont toutes les données viennent d'autres sources que OSM échappe au partage à l'identique, même si OSM fournit d'autres types sur la même carte. Si un même type mêle des données OSM et des données d'autres sources, le partage à l'identique s'applique, même quand elles sont rangées dans des couches différentes. Compléter OSM en n'ajoutant que ce qui lui manque, ou le corriger, oblige aussi à partager. | <https://osmfoundation.org/wiki/Licence/Community_Guidelines/Horizontal_Map_Layers_-_Guideline> (27 novembre 2026) |
| **Œuvre produite** (même date) : une image (PNG, JPG, SVG, PDF, carte imprimée) est une œuvre produite ; un produit fait pour qu'on en extraie les données est une base de données. La ligne directrice **ne dit rien des tuiles vectorielles**. | <https://osmfoundation.org/wiki/Licence/Community_Guidelines/Produced_Work_-_Guideline> (27 novembre 2026) |
| **Attribution** (ligne directrice adoptée le 25 juin 2021, page modifiée le 10 septembre 2026) : sur une carte interactive, une mention dans un coin, qui nomme OpenStreetMap et dit que les données sont sous ODbL (par exemple un lien vers openstreetmap.org/copyright). Elle peut se replier après une interaction ou au bout de 5 secondes, si elle reste facile à retrouver. Elle doit être lisible ; la ligne directrice renvoie aux WCAG. | <https://osmfoundation.org/wiki/Licence/Attribution_Guidelines> (27 novembre 2026) |
| Le prototype a déjà une source sous ODbL : les contours des communes S002, à cause des collectivités d'outre-mer tirées d'OSM (la Côte-d'Or vient d'Admin Express), et le GTFS de la SNCF. | `contrats/sources.yaml`, entrées S002 et S355 |

**Conséquences pour des tuiles qui mêlent OSM et données ouvertes.**

- Une tuile vectorielle contient des données qu'on peut extraire. Par prudence, **une archive PMTiles qui contient
  des objets OSM se traite comme une base de données dérivée sous ODbL**, et on doit pouvoir la fournir sous ODbL.
- **Un fichier par source, et par type d'objet** : communes (IGN), carreaux (INSEE), équipements (BPE), arrêts
  (GTFS sous LO) restent dans des archives à eux, sous Licence Ouverte. Une éventuelle archive OSM (pistes
  cyclables, chemins) reste à part. Il ne faut jamais compléter un type d'objet de l'IGN avec OSM, ni l'inverse.
- **Le fond Plan IGN ne cite que des sources de l'IGN** : Base cartographique France 1000, 250 et 100, BD TOPO et
  Parcellaire Express, pour les niveaux 8 à 19, en métropole et dans les DROM. Ses métadonnées ne parlent ni d'OSM
  ni des niveaux 0 à 7 (fiche CSW IGNF_PLAN-IGN, point 3, lue le 28 novembre 2026). Le retenir évite la question
  pour le fond, sous réserve de ces petits niveaux. La Géoplateforme sert aussi un `PLAN.OSM`, qu'il vaut mieux
  écarter pour cette raison.
- Le contrat de chaque source garde sa licence ; la carte affiche l'attribution de chaque couche visible.

| Essai | Critère de réussite | Coût |
|---|---|---|
| Faire relire par un juriste (ou par le délégué à la protection des données et le référent open data) la règle « une archive par source et par type d'objet ; archive OSM sous ODbL » | Avis écrit ; règle reportée dans les contrats et dans l'ADR de la carte | 1 h de préparation |

### 10.3 BAN (Base adresse nationale) et géocodage

**Verdict : confirmé. La BAN est sous Licence Ouverte et compte 26,1 millions d'adresses. Le géocodage passe par
la Géoplateforme, sans clé, à 50 requêtes par seconde. L'ancienne adresse de l'API devait disparaître fin
janvier 2026, mais elle répondait encore le 28 novembre 2026.**

| Fait | Source |
|---|---|
| La BAN fait partie du service public des données de référence ; c'est le référentiel d'adresses reconnu par l'administration, piloté par l'IGN, publié sous **Licence Ouverte Etalab**. Mise à jour quotidienne. | <https://www.data.gouv.fr/datasets/base-adresse-nationale/> et son API (28 novembre 2026) |
| Statistiques de la BAN : **26 126 488 adresses**, dont 19 667 651 certifiées. 25 536 310 adresses portent un identifiant BAN. Elles couvrent 35 011 communes. | <https://plateforme.adresse.data.gouv.fr/ban/stats> (28 novembre 2026, 0,33 s) |
| Fichier national `adresses-france.csv.gz` : **947 Mo** (taille lue dans l'en-tête). | <https://adresse.data.gouv.fr/data/ban/adresses/latest/csv/adresses-france.csv.gz> (28 novembre 2026) |
| L'API Adresse de la BAN est dépréciée et intégrée au service de géocodage de la Géoplateforme. L'adresse `api-adresse.data.gouv.fr` « sera décommissionnée fin janvier 2026 ». Limite : 50 appels par seconde et par adresse IP (au-delà, erreur 429 et 5 secondes de blocage) ; la page conseille de rester à 40 ou 45. Un géocodeur de fichiers CSV existe pour les traitements par lots. | <https://adresse.data.gouv.fr/outils/api-doc/adresse> (28 novembre 2026) |
| **Essais anonymes** (28 novembre 2026) : le géocodage de la Géoplateforme (`https://data.geopf.fr/geocodage/search`) a répondu en **0,19 s**. Mais pour « place de la Libération 21000 Dijon », il a proposé « Place de la France Libre » avec un **score de 0,54**. L'ancienne adresse `api-adresse.data.gouv.fr` répondait encore (HTTP 200, 0,22 s). | Appels anonymes |

**Conséquences.** Les adresses ne vont pas en base nationale. On les géocode à la demande, ou par lots avec le
géocodeur CSV, en lisant toujours le score : un résultat sous un seuil (à fixer par T, puisque c'est un seuil)
est rendu « à vérifier », jamais placé sans prévenir. La chaîne appelle `data.geopf.fr/geocodage`, pas l'ancienne
adresse, qui peut s'éteindre sans préavis.

| Essai | Critère de réussite | Coût |
|---|---|---|
| Géocoder par lots les adresses des établissements de l'annuaire de l'administration (S344) en Côte-d'Or, puis comparer aux positions connues | Distribution des scores notée ; part des adresses à moins de 50 m de la position de référence notée ; seuil de score proposé à T | 2 h |

---

## 11. Volumétrie nationale

**Verdict : les ordres de grandeur du dossier 07 tiennent, avec quatre corrections. Les communes sont 34 875 en
France métropolitaine et dans les DROM ; les 34 969 du référentiel comptent en plus 94 communes des collectivités
d'outre-mer. Les IRIS sont 49 386. Les bâtiments de la BD TOPO sont 51,5 millions. Le répertoire SIRENE compte
44,5 millions d'établissements, ouverts et fermés : le nombre d'établissements actifs reste à mesurer.**

| Famille | Volume vérifié | Source et date | Le dossier 07 disait |
|---|---|---|---|
| Communes | **34 969** dans le référentiel du prototype (`ref_communes`), dont **34 746 en métropole**, 129 dans les DROM et **94 dans les collectivités d'outre-mer** (975, 977, 978, 984, 986 à 989). France métropolitaine et DROM : **34 875**. Le COG 2026 ne compte aucune commune nouvelle depuis le 2 janvier 2025. | Entrepôt local, lecture seule (28 novembre 2026) ; contrat S001 ; <https://www.data.gouv.fr/datasets/code-officiel-geographique-cog> (d'après le moteur de recherche) | 34 969 |
| IRIS | **49 386** contours, dont **16 409** dans des communes découpées. Les autres sont des communes non découpées, codées « 0000 ». En Côte-d'Or : 814 (S330). Le millésime du service WFS n'est pas documenté (même réserve que pour les carreaux dans S351). | WFS `STATISTICALUNITS.IRIS:contours_iris`, comptage seul (28 novembre 2026) | environ 50 000 |
| Carreaux de 200 m habités | **2 324 577** (Filosofi 2021, France métropolitaine, Martinique et La Réunion) ; 376 800 carreaux de 1 km ; 146 641 carreaux au niveau naturel. En Côte-d'Or : 16 304 (Filosofi 2019, S351). | Documentation Filosofi 2021 (point 7) | quelques millions |
| Bâtiments | BD TOPO : **51 484 368** bâtiments, dont 51 417 554 en service. Dans le rectangle qui englobe la Côte-d'Or : 632 680, un majorant puisque le rectangle déborde sur les départements voisins. RNB : plus de 40 millions d'identifiants à l'initialisation, en janvier 2024 ; fichier national de 11,7 Go compressé. | WFS `BDTOPO_V3:batiment`, comptage seul (28 novembre 2026, 2 s et 7 s) ; point 5 | plusieurs dizaines de millions |
| Établissements SIRENE | Fichier stock de novembre 2026 : **44 503 711 établissements**, ouverts et fermés (pied du fichier Parquet, lu sans téléchargement en 2,3 s). En Côte-d'Or (S347) : 326 116 établissements, dont **129 784 actifs (40 %)**, dont 60 565 avec une position publiée et gardée par le prototype. Appliquer cette part de 40 % à la France donnerait environ 18 millions d'établissements actifs : **c'est une extrapolation, pas une mesure**. | `parquet_file_metadata` sur le fichier de data.gouv.fr (28 novembre 2026) ; `donnees/brutes/S347/etablissements.csv` | de 10 à 15 millions (actifs) |
| Adresses BAN | **26 126 488** | Point 10.3 | environ 25 millions |
| Ménages fiscaux | 28,8 millions de ménages et 63,8 millions d'individus (Filosofi 2021, champ des carreaux) | Point 7 | (non chiffré) |

**Conséquences.**

- Les tuiles des communes peuvent se limiter à la France métropolitaine et aux DROM (34 875 communes) : la plupart
  des sources statistiques ne couvrent pas les collectivités d'outre-mer. Les 94 autres restent dans le
  référentiel, avec l'état « pas encore disponible » pour les indicateurs qui ne les couvrent pas.
- **SIRENE actif, en ordre de grandeur, dépasse probablement la fourchette du dossier 07** (10 à 15 millions) :
  la part des actifs en Côte-d'Or suggère un ordre de 18 millions. Le chiffre se mesure en lisant une seule
  colonne du fichier (voir l'essai) ; dans l'attente, il faut dimensionner sur 20 millions.
- Les bâtiments (51,5 millions) ne s'hébergent pas : ils s'affichent depuis les tuiles BD TOPO de la Géoplateforme
  (point 3). Seuls ceux d'une zone d'étude entrent dans l'atelier.

| Essai | Critère de réussite | Coût |
|---|---|---|
| Compter les établissements actifs en lisant la seule colonne `etatAdministratifEtablissement` du fichier Parquet national, à distance avec DuckDB (environ 360 groupes de lignes : quelques dizaines de Mo à lire, à mesurer) | Nombre exact d'actifs noté avec la date du fichier ; dossier 07 corrigé | 0,5 h |
| Taille des PMTiles nationaux : communes (34 875), IRIS (49 386), carreaux de 200 m (2,3 millions), produits par la chaîne retenue au point 2 | Tailles et durées notées ; total de moins de 1 Go ; aucune tuile de plus de 500 Ko | 4 h (avec l'essai du point 2) |
