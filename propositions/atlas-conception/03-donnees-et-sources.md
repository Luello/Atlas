# 3. L'architecture des données et les sources

## 3.1 Neuf étages de données

Chaque étage a un seul rédacteur et une seule façon d'être versionné. Ainsi on sait toujours d'où vient un chiffre
et ce qui le produit.

| Étage | Contenu | Où il vit | Qui l'écrit | Versionnement |
|---|---|---|---|---|
| 1. **Sources brutes** | Fichiers tels que livrés par le producteur | Dossier `brutes/` (15 Go aujourd'hui) | Acquisition, sous contrat | Empreinte de chaque fichier dans le verrou (`sources.lock.yaml`, existe) |
| 2. **Données normalisées** | Tables typées, en géographie du millésime, codes passés | Entrepôt DuckDB, Parquet | Chargement | Version de la chaîne et du verrou |
| 3. **Référentiels** | COG, IRIS, carreaux, BANATIC, nomenclatures (NAF, M57, BPE), compétences, politiques | Entrepôt, puis base de l'atelier | Chargement, avec relecture humaine pour les règles | Millésime |
| 4. **Entités** | Institutions, équipements, zonages, projets, documents (dossier 2) | Entrepôt, puis base de l'atelier | Chaîne | Validité et version de publication |
| 5. **Relations** | Une table (dossier 2, section 2.4) | Idem | Chaîne (documentées, calculées) ; utilisateur (hypothèses, dans un dossier) | Idem |
| 6. **Indicateurs** | Registre et valeurs | Registre YAML et table `valeurs` (existent) | Chaîne | Registre versionné, valeurs par version |
| 7. **Résultats d'analyse** | Pré-calculés (couches, séries, comparaisons) ou calculés à la demande (sélections, distances) | Fichiers statiques, cache de l'atelier | Chaîne ou service | Spécification de l'analyse et version des données |
| 8. **Données utilisateur** | Dossiers, sélections, notes, scénarios, pièces internes | Base de l'atelier, cloisonnée par organisation | Utilisateurs | Historique des modifications |
| 9. **Métadonnées et provenance** | Contrats, licences, méthodes, contrôles, journal des acquisitions | Contrats YAML, registres, rapport de vérification | Chaîne et mainteneurs | Avec le code |

**Une règle d'étanchéité** : l'étage 8 ne remonte jamais dans les étages 1 à 7. Une donnée interne d'une
collectivité n'entre pas dans une publication publique, ni dans le calcul d'un autre territoire.

## 3.2 Les sources, une par une

Pour les sources du prototype, **chargé** veut dire vérifié dans le contrat et dans l'entrepôt. Ailleurs, je dis
ce que je sais ; **à vérifier** marque ce que je n'ai pas contrôlé ici.

| Source | Ce qui sert à Atlas | Accès, format, licence | Identifiants, granularité | Millésime, fréquence | Qualité, jointure | État | Coût d'intégration |
|---|---|---|---|---|---|---|---|
| **INSEE** (recensement, Filosofi, état civil, Flores, flux, projections) | Population, ménages, logement, emploi, revenus, mobilités | API Melodi et fichiers CSV, Licence Ouverte 2.0 | COG ; commune, IRIS, carreau de 200 m (Filosofi) | Annuelle ; recensement en enquêtes tournantes sur 5 ans | Secret statistique ; ne pas comparer deux recensements à moins de 5 ans d'écart | Chargé (une trentaine de jeux) | Faible, outillé |
| **INSEE, SIRENE** | Établissements, activité, effectifs, ouvertures et fermetures | Fichiers stock et API, Licence Ouverte | SIREN, SIRET ; établissement géolocalisé | Mensuelle | Statut de diffusion des personnes physiques ; effectifs en tranches | Chargé (S347) | Moyen (volume) |
| **INSEE, BPE** | Équipements et services | Fichiers, Licence Ouverte | Commune ; coordonnées pour une partie des types (à vérifier) | Annuelle | Pas de capacité pour la plupart des types | En nombres par commune (S085) ; géolocalisée à charger | Faible |
| **IGN** | Contours, IRIS, BD TOPO, relief ; services de la Géoplateforme (géocodage, isochrones, tuiles vectorielles du Plan IGN) | Fichiers et services, Licence Ouverte 2.0 | Identifiants BD TOPO ; bâtiments | Continue à annuelle | Excellente | Contours, IRIS, BD TOPO, relief chargés ; services non utilisés | Faible pour les fichiers ; quotas des services à vérifier |
| **BAN** | Adresses, géocodage, clé d'interopérabilité | API et fichiers, Licence Ouverte | Identifiant BAN | Continue | Bonne | Non chargé | Faible |
| **Référentiel national des bâtiments** | Identifiant unique de bâtiment, pour relier BD TOPO, DPE et cadastre | API et fichiers (existence et licence à vérifier) | Identifiant RNB | Continue | Récent | Non chargé | Faible à moyen |
| **BANATIC** | Groupements, adhésions, compétences | Fichiers, Licence Ouverte | SIREN des groupements, codes de compétence | Trimestrielle | Compétences obligatoires parfois non déclarées (décision du 18 novembre) | Chargé (S342) | Fait |
| **DGCL** | Dotations (DGF), DETR et DSIL | data.gouv.fr | Commune, projet | Annuelle | DETR et DSIL : intitulés libres, localisation à la commune | DETR et DSIL chargés (S209) ; dotations bloquées par une décision | Faible |
| **DGFiP** | Balances comptables, fiscalité, revenus, ventes immobilières | data.gouv.fr, Licence Ouverte | SIREN de la collectivité, commune | Annuelle | Budgets annexes ; classement fonctionnel propre à chaque collectivité | Balances (S353), taux (S363), IRCOM (S210), DVF en statistiques (S069) chargés | Fait |
| **OFGL** | Agrégats comptables des communes, groupements, départements | API Opendatasoft, Licence Ouverte | SIREN, COG | Annuelle | Agrégats harmonisés : la meilleure base de comparaison financière | Chargé (S151, S369, S370) | Fait |
| **Répertoire national des élus** | Élus, fonctions, mandats | data.gouv.fr | Identifiant d'élu (stabilité à vérifier) ; mandat | Trimestrielle | Données personnelles : minimisation | Chargé (S301 à S305, S343) | Fait |
| **data.gouv.fr** | Plateforme, pas une source | API du catalogue | Identifiants de jeux et de ressources | — | Les adresses des ressources changent : contrat et verrou nécessaires | Utilisé | — |
| **Géorisques** | Risques par commune, zonages (PPR, inondation, argiles, installations classées) | API Géorisques, Licence Ouverte | Commune, polygones, points | Continue | Bonne pour les risques connus | GASPAR (S116), dossiers des risques (S117) chargés ; zonages à charger | Moyen |
| **Géoportail de l'urbanisme** | Zones des PLU, servitudes d'utilité publique, SCoT | API et flux WFS, standard CNIG | Identifiant du document, partition | Continue | Couverture incomplète : communes sans document numérisé ou au règlement national d'urbanisme | Non chargé (lot D) | Moyen à élevé |
| **DVF** | Mutations immobilières | Fichiers géolocalisés (Etalab, Cerema) | Mutation, parcelle | Semestrielle | Données personnelles indirectes : agrégats seulement | Statistiques communales chargées (S069) | Faible |
| **transport.data.gouv.fr** | Horaires (GTFS), bornes de recharge, covoiturage, zones à faibles émissions | Fichiers, licences variables par jeu | Identifiants GTFS | Continue | Hétérogène selon les réseaux | Horaires chargés (S355) | Moyen |
| **OpenStreetMap** | Commerces, chemins, équipements absents ailleurs | Extraits, licence ODbL | Identifiants OSM | Continue | Inégale ; **la licence ODbL impose de partager à l'identique une base dérivée** | Non chargé | Faible techniquement ; à arbitrer juridiquement |
| **Légifrance** | Articles qui fondent compétences, obligations et circuits, dans leur version datée | API PISTE (compte requis) | LEGIARTI, ELI | Continue | Excellente | Liens seulement | Moyen |
| **Portails open data locaux** | Budgets, subventions, délibérations, équipements locaux | Opendatasoft, data.gouv.fr ; formats SCDL quand ils sont suivis | Variables | Variables | Très hétérogènes | Non chargés | Élevé : un connecteur par portail |
| **À ajouter à ta liste** | FINESS (sanitaire et médico-social), RPLS, CAF, APL de la DREES, Cerema (friches, consommation d'espaces), ADEME (DPE), éducation (UAI), Mérimée, BODACC, marchés publics | — | — | — | — | Tous chargés sauf FINESS | FINESS : faible |

## 3.3 Les difficultés structurelles et leur traitement

| Difficulté | Traitement |
|---|---|
| **Changements de périmètre** (fusions, défusions, communes nouvelles) | Millésime du COG déclaré pour chaque valeur. Table de passage. Recalcul dans le millésime courant quand le producteur le permet ; sinon, le millésime d'origine est dit. |
| **Changements de code** | Identifiants d'Atlas stables, rattachés aux codes officiels par période. Un ancien code envoie vers la commune nouvelle (F-TRO-01). |
| **Géographies non emboîtées** | Pas de hiérarchie unique. Chaque périmètre est un territoire. Les passages entre périmètres utilisent les communes ou les carreaux, avec une **règle d'agrégation déclarée par indicateur** (somme, moyenne pondérée, non agrégeable). |
| **Données manquantes** | Les sept états existants. Une absence est dite et expliquée, jamais remplacée par une estimation silencieuse. |
| **Millésimes différents** | Le millésime est toujours affiché. Un ratio qui combine deux millésimes le dit (« population 2023, logements 2022 »). Comparaison dans le temps réservée aux millésimes comparables (recensement : 5 ans d'écart). |
| **Secret statistique** | Celui du producteur est repris tel quel. Seuil propre de non-diffusion (20) pour les répartitions, à valider par T (RG16, ADR-16). |
| **Données personnelles** | Minimisation à l'acquisition (exemple : le BODACC réduit sans nom, décision 61). Aucune donnée individuelle publiée. |
| **Traçabilité** | Chaque résultat publié pointe vers la spécification de l'analyse, la version des données (empreintes) et la version du code. Le manifeste H1 le fait déjà pour la publication entière ; il faut le faire **par résultat**. |
