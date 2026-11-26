# 2. Le modèle de connaissances

Avant les écrans : ce qu'Atlas représente, comment les connaissances se relient, et ce qui reste hors de portée.

## 2.1 Le principe : peu de familles, un contrat commun, une table des relations

- **Peu de familles d'objets.** Les 21 objets de ton cahier se ramènent à cinq familles : l'espace, la mesure, les
  institutions, le droit et l'action. Certains ne sont pas des objets mais des mesures ou des jugements (2.3).
- **Un contrat commun à tous les objets.** Chaque objet, quelle que soit sa famille, porte :
  - un identifiant stable, préfixé par son registre d'origine (`insee:21425` pour Montbard, `siren:<9 chiffres>`, `uai:<code>`,
    `atlas:…` quand aucun identifiant officiel n'existe) ;
  - son type et son libellé ;
  - une période de validité (début, fin) ;
  - une géométrie, ou un rattachement à un territoire, avec la précision de la localisation ;
  - sa provenance : source, version de publication, date d'acquisition ;
  - son degré de certitude.

  Grâce à ce contrat, une famille nouvelle hérite de la recherche, de la carte, de la fiche, du filtre, de l'export
  et de la provenance sans rien réécrire.
- **Une seule table des relations** (2.4) relie tous les objets entre eux. Les « chaînes » de ton cahier (section 5)
  sont des chemins dans cette table.

## 2.2 Les objets

La colonne « État » renvoie au prototype : **chargé** (avec le numéro de source), **en partie**, **à charger** ou
**hors données ouvertes**.

### Espace

| Objet | Définition et attributs | Identifiants | Géographie et temps | Sources et état | Usages | Limites et actualisation |
|---|---|---|---|---|---|---|
| **Territoire** | Unité de l'espace : administrative (commune, intercommunalité, département, région), statistique (IRIS, carreau de 200 m), fonctionnelle (bassin de vie, aire d'attraction, zone d'emploi), électorale (canton, circonscription), de gestion (syndicat, ressort) ou **à façon** (sélection de l'utilisateur). Attributs : nature, population de référence, rattachements. | Code officiel géographique (COG), SIREN du groupement, code IRIS, identifiant du carreau, `atlas:` pour une géographie à façon | Contour daté par millésime. Fusions et changements de code suivis par une table de passage. | COG, contours, BANATIC, IRIS, carreaux, aires d'attraction : chargés (S001, S002, S330, S351, S342, S312). Bassins de vie et zones d'emploi : à charger. | Tout se rattache à un territoire. | Les périmètres ne s'emboîtent pas tous : intercommunalités sur deux départements, syndicats, aires. Actualisation annuelle au 1er janvier. |
| **Équipement** | Lieu physique qui rend un service : école, établissement de santé, gymnase, mairie. Attributs : type (nomenclature BPE), capacité si connue, gestionnaire. | UAI (éducation), FINESS (sanitaire et social), identifiant BPE, SIRET de l'établissement | Point ; ouverture et fermeture datées | Écoles (S105, S106), monuments (S331), musées (S332) : chargés. BPE : en nombres par commune seulement (S085), géolocalisée à charger. FINESS : à charger. | Accessibilité, dimensionnement, implantation | La capacité réelle (places, lits) n'est connue que pour une partie des types. Mise à jour annuelle pour la BPE. |
| **Infrastructure** | Réseau ou ouvrage : route, voie ferrée, ligne de transport, réseau d'eau, fibre | Identifiants BD TOPO, identifiants GTFS des lignes et des arrêts | Lignes et surfaces ; date de mise en service rarement connue | BD TOPO (S356), horaires GTFS (S355), haut débit (S148) : chargés | Accessibilité, desserte, contraintes | Les réseaux d'eau et d'assainissement ne sont pas ouverts de façon homogène. |
| **Service** | Prestation rendue au public, distincte du bâtiment : guichet France services, permanence, transport à la demande | Identifiant de l'annuaire de l'administration, SIRET | Rattaché à un lieu ou à un territoire desservi | Annuaire de l'administration (S344), France services (S311) : chargés | « Qui me sert ici » | Horaires et ressorts souvent incomplets |
| **Zonage** | Surface où s'applique une règle : zone du PLU, plan de prévention des risques, périmètre de monument historique, espace protégé | Identifiants du Géoportail de l'urbanisme, de Géorisques, de l'INPN | Polygone daté par l'acte qui le crée | GASPAR (S116) et dossiers départementaux des risques (S117) : chargés à la commune. Zonages eux-mêmes : à charger (lot D). | Contraintes d'un projet | Couverture inégale : toutes les communes n'ont pas un document numérisé. |

### Mesure

| Objet | Définition et attributs | Identifiants | Géographie et temps | Sources et état | Usages | Limites et actualisation |
|---|---|---|---|---|---|---|
| **Population** | **Pas un objet mais une mesure** : un effectif ou une part, sur un territoire, à une date. Un « groupe de population » (« 75 ans ou plus vivant seuls ») est une définition par critères, mesurée sur des territoires. On ne représente jamais une personne. | Identifiant de l'indicateur | Territoire × période | Recensement, état civil, Filosofi, CAF, France Travail : chargés | Diagnostic, besoins | Recensement par enquêtes tournantes sur 5 ans ; secret statistique sous certains effectifs. |
| **Indicateur** | Définition d'une mesure : formule, numérateur, dénominateur, unité, règles d'agrégation et de comparabilité (dossier 5) | Identifiant du registre (`indicateurs_v1.yaml`) | Échelles où il est valide | Registre existant | Tout | Le registre est la décision de T. |
| **Valeur** | Une mesure d'un indicateur sur un territoire et une période, avec son état et sa fiabilité | (territoire, indicateur, période) | Géographie du millésime déclaré | Table `valeurs`, 1,56 million de lignes | Carte, séries, comparaisons | Sept états, dont « secret » et « pas encore disponible ». |

### Institutions

| Objet | Définition et attributs | Identifiants | Géographie et temps | Sources et état | Usages | Limites et actualisation |
|---|---|---|---|---|---|---|
| **Institution** (organisation) | Personne morale qui agit : collectivité, groupement, établissement public, service de l'État, association, entreprise. Attributs : catégorie juridique, activité, siège. | SIREN, identifiant de l'annuaire | Siège et territoire de compétence | SIRENE (S347), BANATIC (S342), annuaire (S344), associations (S348) : chargés | Qui agit, avec qui | L'activité déclarée ne dit pas pour qui l'organisation travaille. |
| **Acteur** | **Un rôle, pas un objet de plus** : une institution ou une personne vue dans une situation (« autorité organisatrice de la mobilité ici »). On ne crée pas de doublon d'objet. | Celui de l'institution ou de la personne | Celle de la situation | — | Fenêtre « Acteurs » | — |
| **Personne** | Personne physique dans un **rôle public** seulement : élu, parlementaire, représentant légal publié. Attributs minimaux : nom, fonction, mandat. | Identifiant du répertoire national des élus quand il existe | Mandat daté | Répertoire national des élus (S301 à S305, S343), élections (S333 à S338), HATVP (S346) : chargés | Qui décide | Données personnelles : minimisation (2.6). Photos pour les parlementaires seulement. |
| **Mandat** | Lien daté entre une personne, une institution et une fonction (maire, président, conseiller délégué) | (personne, institution, fonction, début) | Début, fin | Répertoire national des élus : chargé | Chronologie des responsabilités | Délégations des adjoints : hors données ouvertes, sauf arrêtés publiés. |
| **Compétence** | Domaine d'action défini par le droit, avec le libellé du référentiel BANATIC et l'article qui le fonde | Code de compétence BANATIC, article du code général des collectivités territoriales (CGCT) | — | BANATIC (S342) : chargé ; règles par défaut (décision du 18 novembre) | « Qui peut agir » | La déclaration au registre BANATIC est parfois incomplète. |
| **Responsabilité** | **Une relation, pas un objet** : « l'institution X exerce la compétence C sur le territoire T depuis telle date, de droit / par transfert / par délégation » | — | Territoire et période | Calculée d'après BANATIC et le droit | Lentille compétences | Voir 2.4 |

### Droit

| Objet | Définition et attributs | Identifiants | Géographie et temps | Sources et état | Usages | Limites et actualisation |
|---|---|---|---|---|---|---|
| **Réglementation** (texte) | Article de loi ou de règlement, dans sa version datée | Identifiants Légifrance (LEGIARTI), ELI | Version en vigueur à une date | Légifrance (API PISTE) : à charger, liens seulement aujourd'hui | Fondement d'une compétence, d'une obligation | L'accès à l'API demande un compte PISTE. |
| **Dispositif** (obligation, aide) | Règle qui s'applique sous condition : « au-delà de 3 500 habitants, la commune doit… », « une commune peut demander la DETR si… » | `atlas:` + article | Territoires concernés par la condition ; date d'effet | `propositions/obligations.yaml` : brouillon (décision 5) | Calendrier des obligations, simulation de seuils | La base légale doit être relue (H10). |
| **Document stratégique** | PLU(i), SCoT, PLH, PCAET, contrat territorial, contrat de ville. Attributs : nature, porteur, état (prescrit, arrêté, approuvé), dates. | Identifiant du Géoportail de l'urbanisme (pour l'urbanisme) | Périmètre, dates des étapes | Géoportail de l'urbanisme : à charger. Autres documents : souvent hors données ouvertes. | Cadre d'un projet | Le contenu (orientations) n'est pas structuré. |

### Action

| Objet | Définition et attributs | Identifiants | Géographie et temps | Sources et état | Usages | Limites et actualisation |
|---|---|---|---|---|---|---|
| **Politique publique** | Catalogue fermé : mobilité, logement, autonomie… Chaque politique est reliée à ses compétences, ses fonctions comptables (M57), ses activités (NAF) et ses financements. | Identifiant de `contenus/politiques.yaml` | — | Catalogue du prototype (à valider par T) | Lecture « qui fait quoi » | Le découpage est une convention à documenter. |
| **Projet** (opération) | Opération identifiée : projet subventionné, marché, opération ANRU. Attributs : porteur, montant, financeurs, calendrier. | Identifiant de la source, identifiant du marché | Commune le plus souvent, rarement un point | DETR et DSIL (S209), marchés (S352) : chargés. Fonds vert, fonds européens : à charger (lot 11). | Projets connexes, pilotage | Localisation fine rare ; avancement réel inconnu. |
| **Financement** | **Un flux** : qui verse quoi à qui, à quel titre, sur quelle période (dotation, subvention, fiscalité, versement mobilité) | (de, vers, nature, période) | Période | Comptes OFGL (S151, S369, S370), balances (S353), fiscalité (S363), versement mobilité (S354) : chargés. Dotations : fiche bloquée. | Capacités financières | On connaît mieux les comptes que les décisions qui les expliquent. |
| **Décision** | Acte daté : délibération, arrêté, décision budgétaire | Identifiant de l'acte (format SCDL quand il est publié) | Date, territoire | Délibérations : rarement publiées en données ouvertes | Circuit réel à côté du circuit légal | Surtout des données internes (atelier). |
| **Événement** | Fait daté et sourcé : nouveau millésime, marché attribué, procédure collective, arrêté de catastrophe naturelle, élection, ouverture d'établissement | `atlas:` + source + identifiant d'origine | Date, territoire ou objet | Plusieurs sources déjà chargées en contiennent | « Ce qui a changé depuis » | Ce n'est pas une alerte, c'est un fait. |
| **Enjeu, contrainte, opportunité** | **Trois natures différentes** (2.3) | — | — | — | — | — |
| **Scénario** | Objet de l'utilisateur : hypothèses chiffrées, méthode, résultats, auteur, date, version des données | `atlas:` | Celle de l'analyse | Données utilisateur (atelier) | Préparer un arbitrage | Toujours présenté comme une simulation, jamais comme une prévision. |

**Deux objets que j'ajoute** :

- **Dossier** : le conteneur de travail de l'utilisateur. Il garde des sélections, des extraits sourcés, des notes,
  des scénarios et les documents produits. C'est le « Mes travaux » de tes documents (MOD08 dans le catalogue).
- **Géographie à façon** : une sélection de l'utilisateur (communes, IRIS ou tracé) qui devient un territoire à part
  entière pour toutes les analyses (MOD17).

## 2.3 Enjeu, contrainte, opportunité : ne pas faire « découvrir » à la machine ce qu'elle ne sait pas

| Nature | Ce que c'est | Qui l'établit | Où il apparaît | Exemple |
|---|---|---|---|---|
| **Contrainte** | Un fait réglementaire ou physique documenté | Une source (zonage, servitude, risque) | Partout, avec sa source | « La parcelle est en zone rouge du plan de prévention des risques d'inondation » |
| **Signal** | Le résultat d'une règle déterministe, publiée et validée par T | Une règle (points d'attention, anomalies) | Partout, avec sa règle derrière un « ? » | « La part des 75 ans ou plus a augmenté de plus de 3 points en 5 ans » |
| **Enjeu, opportunité** | Une qualification, donc un **jugement** | Une personne, nommée et datée, dans un dossier | Dans l'atelier seulement, jamais publié par Atlas | « Pour la commune, le vieillissement est l'enjeu n° 1 du mandat » |

Ce découpage tient « montrer sans conseiller » tout en permettant de travailler sur des enjeux. Il répond aussi à la
distinction que ton cahier demande entre fait observé et jugement de valeur (section 19).

## 2.4 Les relations

Chaque relation est une ligne de la même table :

```
de · type · vers · territoire · début · fin · source · preuve (article, acte, ligne de fichier) · règle · nature · certitude · version de publication
```

**La nature** (ton cahier, section 5) se combine avec les **degrés de certitude** déjà en place :

| Nature | Certitudes du prototype | Publiée ? |
|---|---|---|
| **Documentée** | registre (●), droit (§), déclaré (◐) | Oui, avec sa source |
| **Calculée par une règle** | déduit (≈), avec l'identifiant de la règle | Oui, avec la règle derrière un « ? » |
| **Hypothèse** | incertain (?) | Non. Seulement dans un dossier, signée par son auteur. |

**Tes types de relation, rangés dans les familles existantes** (`contenus/reseau.yaml`) :

| Famille | Types | Exemple de source |
|---|---|---|
| Gouvernance | est membre de, siège à, préside, représente | BANATIC, répertoire national des élus |
| Compétence | est compétent pour, exerce une responsabilité sur, délègue, transfère | BANATIC, CGCT |
| Hiérarchie | relève de (services de l'État seulement : entre collectivités, il n'y a pas de tutelle) | Annuaire |
| Contrôle | contrôle la légalité de, juge les comptes de, réglemente | Droit |
| Argent | finance, cofinance, verse, perçoit | Comptes, DETR et DSIL, dotations |
| Contrat | administre par délégation, titulaire d'un marché de, coopère avec (convention) | Marchés, délégations de service public |
| Présence | est situé dans, dessert, intervient sur, est soumis à, est concerné par | Géographie, annuaire, zonages |

**Ce qu'on ne déduit jamais** : influence, proximité politique, antagonisme, réseaux personnels. Deux personnes qui
siègent au même conseil sont reliées par ce conseil, rien de plus. C'est cohérent avec ta règle sur les nuances
politiques.

**« Est associé à »** est trop vague pour être une relation : je propose de le refuser. Toute relation doit dire ce
qu'elle affirme.

### Une chaîne vérifiable, sur un exemple

Pour « le vieillissement à Montbard », chaque flèche s'affiche avec sa source :

```
Montbard ──(valeur, recensement 2023)──▶ part des 75 ans ou plus
   │                                         └─(projection, Omphale)─▶ Côte-d'Or en 2070 (département seulement)
   ├─(compétence, CGCT)───▶ Département de la Côte-d'Or : allocation personnalisée d'autonomie, schéma de l'autonomie
   ├─(compétence, droit)──▶ CCAS de Montbard : action sociale de la commune
   ├─(présence, FINESS)───▶ établissements pour personnes âgées (à charger)
   ├─(argent, comptes)────▶ dépenses d'action sociale de la commune (balances, fonction M57)
   └─(projet, DETR)───────▶ projets subventionnés dont l'intitulé relève de l'autonomie (lecture par mots, à valider)
```

Les chemins utiles font au plus quatre pas. C'est ce qui rend une base « graphe » inutile (2.7).

## 2.5 Le temps des objets et des relations

- **Deux dates, toujours** :
  - la **validité** : quand le fait est vrai dans le monde (mandat de 2026 à 2032) ;
  - la **version de publication** : quand Atlas l'a su (acquisition du 26 novembre).

  On peut ainsi reprendre une analyse « telle qu'elle était » et dire ce qui a changé depuis.
- **La géographie suit un millésime déclaré.** Toute valeur est exprimée dans la géographie d'un millésime du COG.
  Les valeurs plus anciennes sont recalculées dans ce millésime, ou bien leur millésime est dit (H3 l'a déjà
  vérifié pour les populations).
- **Fusions et changements de code.** La table de passage (36 961 anciens codes) rattache l'ancien au nouveau. Les
  communes déléguées et les arrondissements municipaux sont des territoires de rang inférieur, pas des communes.
- **Les relations ont des fins.** Une compétence transférée au 1er janvier clôt la relation de la commune et ouvre
  celle de l'intercommunalité. On ne remplace pas une relation, on la date.

## 2.6 Acteurs et institutions : ce qui est accessible, et ce qui ne doit pas l'être

### Ce que disent les données publiques françaises

| Information | Accès | Exhaustivité | Maintenance | Dans le prototype |
|---|---|---|---|---|
| Collectivités, groupements, adhésions, compétences | BANATIC | Exhaustive pour les groupements ; compétences parfois incomplètes | Trimestrielle | Chargée (S342) |
| Élus : nom, fonction, début de mandat | Répertoire national des élus | Exhaustive pour les mandats électifs | Trimestrielle | Chargée |
| Adjoints et leurs délégations | Arrêtés municipaux | Non structurée, rarement publiée | Difficile | Absente |
| Directions et services (DGS, directeurs) | Annuaire de l'administration (partiel), organigrammes locaux | Partielle, non structurée | Difficile | En partie (annuaire, S344) |
| Services de l'État, opérateurs | Annuaire de l'administration | Bonne pour les guichets | Continue | Chargée |
| Organisations privées et associatives | SIRENE, associations (RNA) | Exhaustive pour l'existence, pauvre sur le rôle | Mensuelle | Chargée |
| Représentants d'intérêts | Répertoire de la HATVP | Celle des déclarants | Continue | Chargée (S345) |
| Déclarations d'intérêts des élus | HATVP (liste publiée) | Seulement pour les élus concernés par la loi | Continue | Chargée (S346, liste) |
| Marchés et titulaires | Données essentielles de la commande publique | Inégale selon l'acheteur | Continue | Chargée (S352) |
| Délégations de service public | En partie (SISPEA pour l'eau) | Partielle | Annuelle | Absente |
| Délibérations | Format SCDL, quand la collectivité publie | Très faible | — | Absente |
| Circuits réels de décision | Documents internes | Indisponible en données ouvertes | — | Absente (pièces locales) |

### Les représentations, et quand chacune sert

| Représentation | Question servie | Ce qu'il faut pour la faire juste |
|---|---|---|
| **Fiche d'institution** | Que fait-elle ici, sur quoi, avec qui, avec quel argent | Compétences datées, membres, budget agrégé, présences sur la carte |
| **Fiche d'acteur** (personne) | Quel rôle, quels mandats, dans quelles situations son intervention compte | Mandats datés ; aucune biographie ; aucun lien personnel |
| **Carte des compétences** | Qui exerce la compétence X sur chaque commune | Existe : lentille « Qui tient la compétence » |
| **Matrice de responsabilités** | Pour une politique, qui est compétent, décide, met en œuvre, finance, contrôle | La chaîne d'acteurs existe ; la mettre en tableau lignes × colonnes |
| **Graphe relationnel** | Comment ces institutions sont liées | Familles et certitudes existantes. Au plus 25 nœuds visibles, pour rester lisible. |
| **Organigramme par échelon** | Qui est au-dessus de quoi, sans tutelle entre collectivités | Existe (décision 50) |
| **Chronologie** | Depuis quand, jusqu'à quand | Dates des mandats et des transferts |
| **Chaîne de décision documentée** | Comment une décision se prend en droit | Circuits à faire relire par un juriste avant publication |

**Le passage d'un objet à l'autre** : depuis un territoire → les institutions compétentes (lentille) → une institution
(fiche) → ses responsabilités (onglet) → les projets et questions concernés (liens) → retour au territoire. On ne
change jamais de page : la carte reste là et met en évidence le périmètre de l'objet ouvert (dossier 4).

### Données personnelles et risques

- **Minimisation.** Pour un élu : nom, fonction, mandat, et rien d'autre. Ni date de naissance ni profession
  individuelle, même quand le répertoire les publie ; elles ne servent qu'en agrégats (âge moyen d'un conseil, par
  exemple, si T le décide).
- **Aucune personne au-delà des rôles publics.** Pas d'agents nommés sans publication officielle de leur fonction ;
  pas de dirigeants d'entreprise. Les entrepreneurs individuels de SIRENE ne sont jamais nommés : on s'en tient au
  statut de diffusion et à la décision 61.
- **Pas d'inférence.** Ni réseau d'influence, ni « proche de », ni score de pouvoir.
- **Analyse d'impact.** Dès que l'atelier reçoit des pièces internes (organigrammes, arrêtés de délégation), une
  analyse d'impact sur la protection des données s'impose. Elle doit être faite par un spécialiste ; je ne garantis
  pas la conformité.

## 2.7 Où stocker ce modèle : quatre architectures comparées

| Architecture | Avantages | Complexité et coût | Verdict |
|---|---|---|---|
| **Relationnel et géospatial** (PostgreSQL avec PostGIS) : tables d'objets par famille, une table des relations, requêtes récursives pour les chemins | Un seul système pour les objets, la géographie, les relations, les comptes et les droits. Requêtes spatiales natives. Outils, compétences et hébergeurs courants dans le public. | Faible à moyenne | **Recommandé** pour le service en ligne |
| **Base graphe dédiée** (Neo4j par exemple) | Parcours de graphes longs et requêtes de motifs | Une base de plus à exploiter. Licences et hébergement à vérifier. Compétences rares. Données spatiales et comptes ailleurs. | Non : quelques dizaines de milliers de relations et des chemins de quatre pas au plus ne le justifient pas |
| **Graphe de connaissances en RDF** (triplestore, ontologies) | Interopérabilité avec le web de données et les vocabulaires publics | Coût élevé de modélisation et d'exploitation, performances spatiales faibles | Non pour le stockage. Plus tard, un export JSON-LD si un partenaire le demande. |
| **Fichiers pré-calculés** (l'actuel : JSON par page) | Rapide, sobre, sans serveur, reproductible | Impossible d'interroger, de croiser ou de sélectionner à la demande | **À garder pour l'étage public**, pas pour l'atelier |

**La chaîne de données garde DuckDB** et des fichiers Parquet : calcul par lots, reproductible (H1). Elle **publie**
deux choses : les fichiers statiques de l'étage public et un chargement versionné de la base de l'atelier. C'est
l'option « les deux » de l'ADR-02 (dossier 7).
