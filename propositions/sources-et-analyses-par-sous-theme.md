# Sources et pistes d'analyse, sous-thème par sous-thème

Demande de T du 20 novembre 2026 : « proposer des sources de données et des pistes d'analyse qui aident réellement
les agents des collectivités dans leurs besoins et leurs pratiques, pour chaque thématique et sous-thématique ».

Cette note complète l'inventaire du 19 novembre (`propositions/donnees-par-theme.md`), qui recensait les sources
question par question. Elle part cette fois **du travail des agents** : pour chacune des 25 questions de la carte
(`contenus/sous-themes.yaml`), elle dit :

- **qui s'en sert, pour quoi faire** : le poste et l'acte concret (un document obligatoire, un dossier, une
  réponse à un élu) ;
- **les sources** : ce qui est déjà chargé (code `Sxxx` de `contrats/sources.yaml`) et ce qu'il faudrait ajouter,
  avec une priorité (**1** change la réponse ; **2** l'approfondit ; **3** utile mais coûteuse ou partielle) ;
- **les pistes d'analyse** : des lectures qui croisent les sources et répondent à la pratique, toujours en
  montrant sans conseiller (des faits rapprochés, jamais une note, un classement ni une recommandation) ;
- **les acteurs à relier** : la politique publique et le circuit de décision de la fenêtre « Acteurs » qui s'y
  rattachent.

Les postes sont ceux de `propositions/postes-besoins-fonctions.md` (16 novembre). Les pratiques et documents cités
sont ceux que les collectivités produisent d'ordinaire ; **aucune n'a encore été confrontée à des agents** : c'est la
première limite de cette note. Les noms exacts des jeux de données, leurs adresses, leurs colonnes et leurs licences
restent **à vérifier sur le fichier lui-même** au moment d'écrire le contrat, comme pour toute source du prototype.
Les règles de droit citées sans article sont à vérifier avant d'entrer dans un registre.

Règles qui valent partout : rien de personnel sur les pages publiques (RG31), aucun classement public (RG20), une
valeur non vérifiée est « pas encore disponible » avec sa raison, la provenance de chaque donnée se lit d'un coup
d'œil.

---

## Les acteurs : sources du schéma (toutes les questions)

T a proposé dix familles de sources pour la fonction « Acteurs ». Leur état, et ce que chacune apporte aux cinq
questions de la fenêtre (1 qui intervient, 2 qui décide de quoi, 3 comment ils sont liés, 4 comment se prend une
décision, 5 sur quoi s'appuyer) :

| Source | État dans le prototype | Ce qu'elle apporte | Questions |
|---|---|---|---|
| Répertoire national des élus | chargé : S301 à S305, S343 | qui siège et préside, depuis quand ; fonctions (maire, adjoints, présidents, vice-présidents) | 1, 2 |
| BANATIC (groupements, adhésions, compétences) | chargé : S342 | qui est membre de quoi, qui exerce quelle compétence, nombre de délégués | 1, 2, 3 |
| Annuaire de l'administration | chargé : S344 | services, guichets, coordonnées, ressort, lien vers l'organigramme publié | 1, 3 |
| SIRENE | chargé : S347 | organismes publics et établissements employeurs présents, catégorie juridique | 1, 3 |
| Légifrance | **pas chargé** : articles saisis à la main dans `contenus/politiques.yaml` et `contenus/reseau.yaml` | compétences légales, procédures, délais ; lien vers l'article en vigueur | 2, 4, 5 |
| Sites des collectivités (délibérations, arrêtés, délégations, organigrammes) | **mécanisme prêt, rien de versé** (`contenus/documents_locaux.yaml`) | délégations internes, désignations dans les syndicats, conventions | 2, 3, 4 |
| Commande publique (DECP) | chargé : S352 | marchés notifiés, titulaires : relations contractuelles | 3 |
| Budgets, comptes, subventions | chargé : S151 (comptes des communes), S353 (balances par fonction), S209 (DETR, DSIL), S354 (versement mobilité) | qui dépense pour quoi, qui finance qui | 2, 3 |
| Recueils d'actes (préfecture, collectivités) | **pas chargé** (PDF, lecture coûteuse) | arrêtés de transfert de compétence, de création de syndicat, nominations | 3, 4 |
| HATVP | chargé : S345 (représentants d'intérêts), S346 (déclarations) | qui cherche à peser, sur quels sujets ; déclarations des élus | 1 |

Sources à ajouter pour la fenêtre « Acteurs » :

| Source | Producteur | Ce qu'elle ajoute | Priorité |
|---|---|---|---|
| API Légifrance (articles en vigueur, versions) | DILA, via la plateforme PISTE (compte requis) | le lien vers chaque article cité et sa date de version : la question 5 dit alors si la règle a changé | 1 |
| Délibérations et actes au format SCDL publiés en données ouvertes | collectivités (data.gouv.fr, plateformes régionales) | ce qui a été décidé ici et quand : le circuit réel à côté du circuit légal | 1 |
| Comptes des groupements à fiscalité propre et des départements | OFGL | les moyens de chaque structure : **chargés le 26 novembre** (S369, S370) ; la fiche ancrée donne le budget de la structure avant la somme de ses communes | 1 |
| Avis de marchés et de concessions à venir | BOAMP (DILA) | ce que les acheteurs publics s'apprêtent à confier, et à quelle date | 2 |
| Contrats de concession (délégations de service public) | données essentielles des concessions | qui exploite l'eau, les déchets, les transports, jusqu'à quand | 1 |
| Données de l'eau et de l'assainissement par service (SISPEA) | OFB | qui gère chaque service, en régie ou délégué, et à quel prix | 1 |
| Journal officiel, nominations | DILA | préfets, sous-préfets, directeurs des services de l'État | 3 |
| Contrats signés avec l'État (CRTE, contrats de ville, Petites villes de demain) | ANCT, préfectures | qui s'est engagé à quoi avec l'État | 2 |

---

## 1. Population et âges

### La population évolue-t-elle ?

- **Qui, pour quoi** : le directeur général des services (DGS) et le chef de projet de territoire, pour le diagnostic
  d'un projet de mandat, d'un PLU ou d'un PLH ; le responsable des finances, parce que les dotations et de
  nombreuses obligations suivent la population.
- **Chargé** : S024 populations depuis 1968, S324 populations légales, S025 naissances et décès entre deux
  recensements, S028 naissances domiciliées, S322 et S323 projections Omphale (département).
- **Ajouté le 25 novembre** : S367, décès domiciliés par commune et par année (état civil, INSEE). Proposition du
  prototype, à valider par T. **Construit** : naissances et décès de chaque année sur une seule échelle, et solde naturel
  annuel (barres au-dessus ou au-dessous de zéro) sur la page du thème et dans « L'essentiel » de cette question.
- **Ajouté le 25 novembre (suite)** : S368, lieu de résidence un an avant (recensement, INSEE, principaux indicateurs).
  Proposition du prototype, à valider par T. **Construit** : part des habitants qui vivaient dans un autre logement un an
  plus tôt selon l'endroit, et âge de ceux qui vivaient dans une autre commune, sur la page du thème ; question « Qui
  arrive, et d'où ? » dans « L'essentiel ». Les départs demandent la base des flux (partie B de la fiche).
- **À ajouter** : population « DGF » de la fiche de dotation (DGCL, priorité 1, fiche S364).
- **Pistes d'analyse** :
  - *D'où vient la variation* : décomposer chaque période intercensitaire en solde naturel et solde migratoire, et
    dire lequel a changé de signe. Répond à « on perd des habitants parce qu'ils partent ou parce qu'ils
    vieillissent ? ».
  - *Les seuils légaux proches* : la population légale face aux seuils qui déclenchent une obligation (débat
    d'orientation budgétaire à 3 500 habitants, commission consultative des services publics locaux à 10 000…),
    avec la population retenue par chaque texte. Dépend du registre des obligations (décision 5).
  - *Qui arrive, qui part* : les communes d'origine des nouveaux habitants et de destination des partants, par
    âge (avec les migrations résidentielles).
- **Acteurs à relier** : urbanisme et foncier, habitat (qui porte le PLU et le PLH) ; circuit « Élaborer ou réviser
  le plan local d'urbanisme ».

### Quels âges, quels besoins ?

- **Qui, pour quoi** : le directeur du centre communal d'action sociale (CCAS) pour l'analyse des besoins sociaux
  (ABS), obligatoire ; le responsable petite enfance pour la convention territoriale globale signée avec la Caf ;
  le DGS pour dimensionner écoles et équipements.
- **Chargé** : S023 population par âge, S325 âge à l'IRIS, S323 projections par âge (département), S085 base des
  équipements, S034 allocataires des Caf.
- **À ajouter** : FINESS, établissements pour personnes âgées et handicapées avec leurs places (ministère de la
  Santé, priorité 1) ; taux de couverture en accueil du jeune enfant (Cnaf, priorité 1) ; prix des EHPAD (CNSA,
  priorité 2) ; bénéficiaires de l'APA et de la PCH (DREES, département, priorité 2).
- **Pistes d'analyse** :
  - *Places et besoins* : places d'accueil du jeune enfant pour 100 enfants de moins de 3 ans ; places en
    établissement pour 100 personnes de 75 ans ou plus, à la commune et au bassin, en nombre de places et non en
    jugement.
  - *Les âgés qui vivent seuls* : personnes de 80 ans ou plus vivant seules, à l'IRIS quand la ville est découpée :
    la population que l'ABS doit repérer.
  - *L'horizon des projections* : l'éventail des trois scénarios de l'INSEE pour les 75 ans ou plus, rapporté aux
    places existantes (département seulement, l'échelle des projections).
- **Acteurs à relier** : petite enfance, social et santé (CCAS, département, Caf, ARS) ; kit ABS existant.

### Comment vivent les ménages ?

- **Qui, pour quoi** : le chargé d'études du PLH et le CCAS : taille des ménages, familles monoparentales, besoins
  de logements adaptés.
- **Chargé** : S030 ménages et couples, S032 familles, S328 familles à l'IRIS, S065 logement.
- **À ajouter** : allocataires par configuration familiale (Cnaf, priorité 2).
- **Pistes d'analyse** :
  - *Taille des ménages et taille des logements* : ménages d'une ou deux personnes face aux logements de quatre
    pièces ou plus ; le décalage se lit, sans dire s'il faut construire.
  - *Familles monoparentales et revenus* : leur part, rapprochée du taux de pauvreté des familles
    monoparentales quand Filosofi le publie.
- **Acteurs à relier** : habitat et logement.

---

## 2. Cohésion sociale et solidarités

### Quels revenus, quelle pauvreté ?

- **Qui, pour quoi** : le CCAS (ABS), le chef de projet politique de la ville (contrat de ville), le département
  (insertion, RSA).
- **Chargé** : S033 Filosofi par commune, S329 à l'IRIS, S351 carroyé à 200 m, S210 impôt sur le revenu, S034
  allocataires des Caf.
- **Ajouté le 21 novembre** : S359, inscrits à France Travail en catégories A, B, C par commune, sexe et tranche
  d'âge, moyenne du 4e trimestre sur dix ans glissants (Dares et France Travail, nombres arrondis au multiple de 5).
  La première année du fichier (4e trimestre 2015) est écartée : environ 31 % sous 2016 dans toutes les communes,
  alors que la série de la Dares par zone d'emploi ne baisse pas. Proposition du prototype, à valider par T.
- **À ajouter** : quartiers prioritaires de la politique de la ville et leurs données (ANCT, INSEE, priorité 1).
- **Pistes d'analyse** :
  - *Où la pauvreté se concentre* : les carreaux de 200 m les plus modestes dans la commune, rapprochés des
    guichets d'aide (CCAS, France services, espaces solidarités) et des arrêts de transport.
  - *Ce qui a changé depuis le recensement* : allocataires du RSA et demandeurs d'emploi, chiffres trimestriels,
    à côté du taux de pauvreté de Filosofi, plus ancien. **Construit** (inscrits à France Travail) : petite courbe
    dans « L'essentiel » de cette question et de « Qui fait l'emploi ? », écarts par tranche d'âge depuis une année
    de repère choisie par le lecteur (barres divergentes), courbe et écarts sur la page du thème. Aucun taux (le
    fichier ne donne pas de population de référence) et pas d'évolution en pourcentage ni en aplat : l'arrondi au
    multiple de 5 fausse celle des petites communes (seuil à décider par T).
  - *Le quartier dans sa ville* : chaque quartier prioritaire face à sa ville, sur le revenu, l'emploi et les
    familles monoparentales.
- **Acteurs à relier** : petite enfance, social et santé ; contrats de ville (à ajouter).

### Quel niveau de formation ?

- **Qui, pour quoi** : le service éducation (carte scolaire, travaux d'écoles), la mission locale, le développeur
  économique (main-d'œuvre disponible).
- **Chargé** : S111 diplômes, S106 effectifs des écoles, S105 annuaire de l'éducation.
- **À ajouter** : indices de position sociale des écoles et des collèges (DEPP, priorité 1, sans classement) ;
  secteurs des collèges (département, priorité 2) ; jeunes ni en emploi, ni en études, ni en formation (INSEE,
  priorité 2) ; organismes de formation et centres d'apprentis (ministère du Travail, priorité 2).
- **Pistes d'analyse** :
  - *Élèves et naissances* : effectifs des écoles rapprochés des naissances domiciliées cinq et six ans plus tôt :
    l'agent voit venir une ouverture ou une fermeture de classe, sans prévision de l'application.
  - *Profil social des écoles* : l'IPS de chaque école face au repère départemental, jamais en palmarès.
- **Acteurs à relier** : écoles, culture et sport (commune pour le primaire, département pour les collèges, région
  pour les lycées).

### Où trouver de l'aide, où s'engager ?

- **Qui, pour quoi** : le CCAS, la vie associative, le cabinet (subventions aux associations).
- **Chargé** : S348 associations, S344 annuaire (points-justice, France services, CCAS), S311 France services, S112
  délinquance enregistrée.
- **À ajouter** : subventions versées aux associations, au format SCDL (collectivités, priorité 2).
- **Pistes d'analyse** :
  - *Le tissu associatif par domaine* : associations actives par objet (RNA), créations récentes, à la commune.
  - *Le temps d'accès aux guichets* : distance au plus proche France services, point-justice, CCAS, depuis chaque
    commune.
- **Acteurs à relier** : petite enfance, social et santé.

---

## 3. Économie, emploi et agriculture

### Qui fait l'emploi ?

- **Qui, pour quoi** : le développeur économique de l'intercommunalité, le DGS (dépendance à un employeur), le
  cabinet (visite d'entreprise).
- **Chargé** : S027 emploi au lieu de travail, S042 établissements et effectifs, S347 SIRENE, S313 catégories
  socioprofessionnelles, S352 marchés publics.
- **Ajouté le 20 novembre (suite)** : S358, établissements employeurs et effectifs salariés du secteur privé par
  commune et activité, chaque année depuis 2006 (Urssaf). Proposition du prototype, à valider par T.
- **À ajouter** : salaires (INSEE, priorité 2) ; emploi public par commune (SIASP, priorité 2).
- **Pistes d'analyse** :
  - *Dépendance aux grands employeurs* : nombre d'établissements de 250 salariés ou plus et leur tranche
    d'effectif, face à l'emploi total ; le répertoire ne donne que des tranches, la part est donc une fourchette.
  - *Les secteurs qui gagnent ou perdent* : effectifs salariés privés par secteur, année par année (Urssaf).
    **Construit** : écarts par secteur depuis une année de repère choisie par le lecteur (barres divergentes, dans
    l'ordre de la nomenclature), dans « L'essentiel » de la carte et sur la page du thème.
  - *Ce que la commande publique fait vivre ici* : marchés notifiés par les acheteurs du territoire dont le
    titulaire a un établissement dans le département, en nombre (jamais en montants additionnés).
- **Acteurs à relier** : économie et tourisme (intercommunalité, région, chambres consulaires).

### Qui vient y travailler ?

- **Qui, pour quoi** : le chargé de mission mobilités (plan de mobilité, versement mobilité), le développeur
  économique (bassin de recrutement).
- **Chargé** : S026 déplacements domicile-travail, S314 flux entre communes, S029 population active.
- **À ajouter** : zones d'emploi (INSEE, priorité 1) ; mode de transport par flux (recensement, priorité 2).
- **Pistes d'analyse** :
  - *Les principaux flux* : les cinq communes d'où viennent le plus d'actifs, et les cinq où partent le plus
    d'habitants, avec la part en voiture.
  - *Flux et offre de transport* : chaque grand flux face à l'existence d'une ligne de transport public qui relie
    les deux communes (horaires S355).
- **Acteurs à relier** : mobilité et transports ; circuit « Confier un service public à un opérateur ».

### Les entreprises se renouvellent-elles ?

- **Qui, pour quoi** : le développeur économique, le manager de commerce de centre-ville (Petites villes de demain,
  Action cœur de ville).
- **Chargé** : S049 créations d'entreprises, S347 SIRENE (établissements actifs et fermés, avec leurs dates de
  création et de fermeture : vérifié le 26 novembre, 196 332 établissements fermés), S309 et S310 programmes.
- **À ajouter** : rien pour les dates de création et de fermeture (SIRENE, priorité 1), déjà chargées ; procédures collectives (BODACC, priorité 1, en nombres : décision 23) ; inventaire des zones
  d'activité économique (EPCI, Cerema, priorité 1) ; avis de marchés (BOAMP, priorité 2).
- **Pistes d'analyse** :
  - *Créations et cessations* : établissements ouverts et fermés par année et par grand secteur, à la commune.
    **Construite le 26 novembre** (décision 60) : courbe des ouverts et des fermés, tableau par grand secteur sur cinq
    ans, graphique compact de la question.
  - *Le foncier économique disponible* : surface libre des zones d'activité, rapprochée de la consommation
    d'espaces pour l'activité.
- **Acteurs à relier** : économie et tourisme.

### Quelle place pour l'agriculture ?

- **Qui, pour quoi** : le chargé de mission projet alimentaire territorial, l'urbaniste (zones agricoles du PLU),
  l'élu à l'agriculture.
- **Chargé** : S317 à S320 recensement agricole 2020, S340 occupation du sol.
- **À ajouter** : registre parcellaire graphique (IGN, ASP, priorité 1) ; aires d'appellation (INAO, priorité 1) ;
  opérateurs en agriculture biologique (Agence Bio, priorité 2).
- **Pistes d'analyse** :
  - *Les reprises à venir* : part des chefs d'exploitation de 55 ans ou plus et surface qu'ils exploitent, quand le
    secret statistique le permet.
  - *Ce qui pousse, et où* : cultures déclarées par îlot, face aux zones du PLU (avec le Géoportail de
    l'urbanisme).
- **Acteurs à relier** : chambre d'agriculture, SAFER, intercommunalité (projet alimentaire).

---

## 4. Logement et habitat

### Le parc est-il occupé ?

- **Qui, pour quoi** : le chargé de l'habitat (PLH, opération programmée d'amélioration de l'habitat), le chef de
  projet Petites villes de demain (revitalisation du centre).
- **Chargé** : S065 logement, S326 à l'IRIS, S066 logements vacants du parc privé (LOVAC).
- **À ajouter** : registre des copropriétés (Anah, priorité 1) ; opérations programmées et opérations de
  revitalisation du territoire (Anah, ANCT, priorité 2).
- **Pistes d'analyse** :
  - *La vacance qui dure* : logements vacants depuis plus de deux ans, à la commune et à l'IRIS, à côté de la
    vacance totale.
  - *Les copropriétés à surveiller* : nombre de copropriétés immatriculées et leur taille ; les indicateurs de
    fragilité seulement s'ils sont publiés, en nombres.
- **Acteurs à relier** : habitat et logement (qui porte le PLH, qui reçoit les aides à la pierre).

### Se loger selon ses moyens ?

- **Qui, pour quoi** : le chargé de l'habitat, le CCAS, le service urbanisme (obligations de la loi SRU).
- **Chargé** : S075 inventaire SRU, S069 prix des ventes, S034 aides au logement.
- **Ajouté le 21 novembre** : S360, logements des bailleurs sociaux, logement par logement (répertoire RPLS, SDES),
  au 1er janvier du dernier millésime. Proposition du prototype, à valider par T. **Construit** : parc (nombre, en
  quartier prioritaire, conventionnés, maisons), répartitions par nombre de pièces, financement initial et étiquette
  énergie (comparées à la Côte-d'Or), entrées dans le parc sur dix ans selon leur origine ; dans « L'essentiel », les
  pièces pour cette question et les étiquettes énergie pour « Les logements sont-ils économes ? ». Le fichier ouvert
  ne publie ni les loyers ni l'occupation : le financement initial en donne seulement une idée.
- **À ajouter** : demandes et attributions de logement social (priorité 1) ; carte des loyers (priorité 1).
- **Pistes d'analyse** :
  - *Demandes et attributions* : nombre de demandes en cours pour une attribution, par taille de logement.
  - *Loyer et revenus* : loyer de marché d'un deux-pièces rapporté au revenu médian, sans seuil d'alerte.
  - *Les obligations SRU* : taux de logements sociaux, objectif légal et rattrapage, tels que l'inventaire les
    publie.
- **Acteurs à relier** : habitat et logement ; bailleurs sociaux (à rattacher à l'annuaire et à SIRENE).

### Les logements sont-ils économes ?

- **Qui, pour quoi** : le chargé de mission transition (PCAET), l'espace conseil France Rénov', le service
  habitat.
- **Chargé** : S071 diagnostics de performance énergétique, S133 consommations d'électricité et de gaz.
- **À ajouter** : dossiers MaPrimeRénov' par commune (Anah, priorité 1) ; base nationale des bâtiments (CSTB,
  priorité 2).
- **Pistes d'analyse** :
  - *Les passoires mises en location* : logements classés F et G parmi les diagnostics réalisés, avec le calendrier
    d'interdiction à la location que fixe la loi (à citer article par article avant publication).
  - *Rénover, combien le font* : dossiers MaPrimeRénov' rapportés au nombre de passoires connues.
- **Acteurs à relier** : énergie et climat, habitat et logement.

### Construit-on, et sur quels sols ?

- **Qui, pour quoi** : l'urbaniste (PLU, trajectoire de sobriété foncière), le service instructeur.
- **Chargé** : S068 logements autorisés et commencés, S077 consommation d'espaces.
- **À ajouter** : liste des permis (Sitadel, priorité 1) ; documents d'urbanisme (Géoportail de l'urbanisme,
  priorité 1).
- **Pistes d'analyse** :
  - *Logements commencés et espaces consommés* : hectares consommés pour l'habitat par logement commencé, sur la
    même période.
  - *Où l'on construit* : permis récents placés sur le plan, face aux zones du PLU.
- **Acteurs à relier** : urbanisme et foncier ; circuit « Élaborer ou réviser le plan local d'urbanisme ».

---

## 5. Services, santé et mobilités

### Se soigner près de chez soi ?

- **Qui, pour quoi** : l'élu et le DGS d'une petite commune (installation d'un médecin, maison de santé), le
  contrat local de santé.
- **Chargé** : S096 et S315 accessibilité potentielle localisée, S085 base des équipements.
- **À ajouter** : FINESS (priorité 1) ; zonage des agences régionales de santé (priorité 1) ; professionnels de
  santé libéraux par commune, en effectifs et tranches d'âge (Assurance maladie, priorité 1, jamais de noms).
- **Pistes d'analyse** :
  - *Les départs à venir* : médecins généralistes de 60 ans ou plus, en nombre, si la source les publie à la
    commune ; sinon au bassin de vie.
  - *Les aides à l'installation* : la commune est-elle en zone d'intervention prioritaire, et depuis quand.
- **Acteurs à relier** : petite enfance, social et santé (ARS, département, CPAM).

### Se déplacer sans voiture ?

- **Qui, pour quoi** : le chargé de mission mobilités, l'autorité organisatrice, l'élu face à une demande de ligne.
- **Chargé** : S026 navettes, S355 horaires des transports publics, S354 versement mobilité.
- **À ajouter** : aménagements cyclables (priorité 1) ; aires de covoiturage (priorité 2) ; accidents corporels
  (ONISR, priorité 2).
- **Pistes d'analyse** :
  - *L'offre réelle* : nombre de passages par jour ouvré aux arrêts de la commune, tiré des horaires déjà chargés,
    et l'heure du premier départ vers le pôle d'emploi : la desserte telle qu'un actif la vit.
  - *Ménages sans voiture et desserte* : ménages sans voiture face au nombre de passages quotidiens.
- **Acteurs à relier** : mobilité et transports (autorité organisatrice, transporteur nommé) ; circuit « Confier un
  service public à un opérateur ».

### Les services du quotidien sont-ils proches ?

- **Qui, pour quoi** : le DGS, le secrétaire de mairie, le chef de projet France services, le schéma départemental
  d'amélioration de l'accessibilité des services au public.
- **Chargé** : S085 base des équipements, S148 fibre, S311 France services, S105 écoles.
- **À ajouter** : base des équipements géolocalisée (INSEE, priorité 1) ; couverture mobile (Arcep, priorité 2) ;
  équipements sportifs et lieux culturels (priorité 2).
- **Pistes d'analyse** :
  - *Le panier de la vie courante* : présence ou distance au plus proche de dix équipements (école, médecin,
    pharmacie, boulangerie, poste, France services…), pour chaque commune.
  - *Ce qui a fermé* : équipements présents à une édition de la base et absents à la suivante (l'édition
    précédente est à ajouter : seule celle de 2025 est chargée).
- **Acteurs à relier** : numérique, écoles, culture et sport.

---

## 6. Environnement, foncier et énergie

### Combien d'espaces naturels deviennent bâtis ?

- **Qui, pour quoi** : l'urbaniste et le chargé du SCoT (sobriété foncière), le service instructeur.
- **Chargé** : S077 consommation d'espaces, S340 et S350 occupation du sol, S079 friches.
- **À ajouter** : occupation du sol à grande échelle (IGN, priorité 1) ; enveloppes territorialisées par le
  SRADDET et les SCoT (région, syndicats de SCoT, priorité 1).
- **Pistes d'analyse** :
  - *La période de référence et depuis* : hectares consommés sur la décennie de référence de la loi Climat et
    résilience, puis année par année depuis ; l'enveloppe du SCoT seulement quand elle est publiée.
  - *Les friches face aux besoins* : surface des friches recensées face aux hectares consommés pour l'activité.
- **Acteurs à relier** : urbanisme et foncier (SCoT, PLU).

### À quels risques est-on exposé ?

- **Qui, pour quoi** : le secrétaire de mairie et le DGS (plan communal de sauvegarde, document d'information
  communal sur les risques majeurs), le service urbanisme (constructibilité).
- **Chargé** : S116 catastrophes naturelles reconnues, S117 risques par commune.
- **À ajouter** : plans de prévention des risques, zones inondables, installations classées (Géorisques,
  priorité 1) ; retrait-gonflement des argiles (priorité 2) ; centres de secours (SDIS, priorité 2) ; arrêtés de
  restriction d'eau en période de sécheresse (priorité 1).
- **Pistes d'analyse** :
  - *Ce qui s'est déjà produit* : arrêtés de catastrophe naturelle par type de péril et par année.
  - *Ce que la règle impose* : plan de prévention approuvé ou prescrit, obligation de plan communal de sauvegarde
    qui en découle (registre des obligations).
  - *Les sécheresses* : jours de restriction d'eau par année, et niveau atteint.
- **Acteurs à relier** : rivières et inondations (GEMAPI) ; préfecture (prévention), SDIS.

### D'où vient l'eau, où vont les déchets ?

- **Qui, pour quoi** : le service de l'eau (rapport annuel sur le prix et la qualité du service), le service
  déchets (rapport annuel), l'élu qui renouvelle une délégation de service public.
- **Chargé** : S321 état des cours d'eau, S356 BD TOPO (cours et plans d'eau).
- **À ajouter** : prix et performance des services d'eau (SISPEA, priorité 1) ; qualité de l'eau du robinet (ARS,
  Hub'Eau, priorité 1) ; prélèvements (priorité 1) ; collecte et traitement des déchets (ADEME, SINOE, priorité 1) ;
  conformité des stations d'épuration (priorité 2).
- **Pistes d'analyse** :
  - *Prix et pertes* : prix au mètre cube et indice linéaire de pertes du réseau, à côté du mode de gestion (régie
    ou délégation) et de l'échéance du contrat.
  - *Qui fait quoi dans l'eau* : production, transport, distribution, assainissement, chacun avec sa structure,
    d'après BANATIC et SISPEA (la fenêtre « Acteurs » dit aujourd'hui « incertain » quand deux syndicats
    s'emboîtent : SISPEA permettrait de trancher).
  - *Déchets par habitant* : tonnages collectés par habitant et part triée, au périmètre de la structure.
- **Acteurs à relier** : eau et assainissement, déchets ménagers ; circuit « Confier un service public à un
  opérateur ».

### Combien d'énergie consomme-t-on, combien en produit-on ?

- **Qui, pour quoi** : le chargé de mission PCAET, l'élu face à un projet éolien ou photovoltaïque.
- **Chargé** : S133 consommations, S135 installations de production.
- **À ajouter** : émissions de gaz à effet de serre par secteur (observatoire régional, priorité 1) ; état des
  PCAET (ADEME, priorité 1) ; zones d'accélération des énergies renouvelables (priorité 2).
- **Pistes d'analyse** :
  - *Production et consommation* : production renouvelable locale rapportée à la consommation, par filière.
  - *Les projets en cours* : installations raccordées par année, et zones d'accélération délibérées.
- **Acteurs à relier** : énergie et climat (syndicat d'énergie, intercommunalité).

### Quel patrimoine protéger ?

- **Qui, pour quoi** : le service urbanisme (avis de l'architecte des Bâtiments de France), le service culture,
  l'office de tourisme.
- **Chargé** : S331 monuments historiques, S332 musées, S341 images.
- **À ajouter** : abords des monuments, sites patrimoniaux remarquables, sites classés (priorité 1) ; zones
  naturelles protégées ou inventoriées (INPN, priorité 1).
- **Pistes d'analyse** :
  - *Où l'avis de l'architecte des Bâtiments de France s'impose* : part de la surface bâtie de la commune dans les
    abords et sites protégés.
- **Acteurs à relier** : écoles, culture et sport ; services de l'État (unité départementale de l'architecture et du
  patrimoine).

---

## 7. Institutions, finances et démocratie

### Quelles marges financières ?

- **Qui, pour quoi** : le responsable des finances (rapport d'orientation budgétaire, prospective), le DGS.
- **Chargé** : S151 comptes des communes, S353 balances par fonction, S209 dotations d'investissement.
- **À ajouter** : ~~comptes des groupements et des départements (OFGL, priorité 1)~~ ; taux et bases d'imposition
  votés (DGFiP, priorité 1) ; dotations de l'État et leurs critères (DGCL, priorité 1).
- **Ajouté le 26 novembre (suite)** : S369 et S370, comptes des groupements à fiscalité propre et des départements
  (OFGL), proposition du prototype à valider par T. **Construit** : budget propre de l'intercommunalité et du
  département (courbes), somme de leurs communes à part, tableau « Les moyens de chaque structure », budget de la
  structure dans la fiche ancrée. Les indicateurs du registre restent calculés sur la somme des communes (décision 59).
- **Pistes d'analyse** :
  - *Les marges de fiscalité* : taux votés face aux taux plafonds que fixe la loi, et produit d'un point de taux :
    une marge mesurée, pas une recommandation. **Ajouté le 26 novembre** : S363, taux votés (DGFiP), proposition du
    prototype à valider par T. **Construit** : taux de foncier bâti de la commune et de l'intercommunalité (courbe,
    carte), « Qui vote quel taux », communes qui ont relevé, abaissé ou gardé leur taux ; question « Quels impôts
    locaux ? ». Plafonds et produit d'un point demandent les moyennes départementales et les bases.
  - *Ce que coûte chaque politique* : dépenses par fonction de la commune, de l'intercommunalité et du
    département pour la même politique, sur le même territoire (la fenêtre « Acteurs » les lit déjà chacune).
  - *La dotation et sa population* : évolution de la dotation forfaitaire face à celle de la population DGF.
- **Acteurs à relier** : comptable public, chambre régionale des comptes ; circuit « Le budget ».

### Qui gouverne ?

- **Qui, pour quoi** : le directeur de cabinet, le DGS (installation d'un conseil, désignations dans les
  syndicats).
- **Chargé** : S301 à S305 et S343 élus, S308 et S333 à S338 élections, S342 BANATIC, S345 et S346 HATVP.
- **À ajouter** : délibérations au format SCDL (priorité 1) ; élections antérieures (priorité 2).
- **Pistes d'analyse** :
  - *Le poids de la commune dans l'intercommunalité* : ses sièges au conseil communautaire face à sa part de la
    population (BANATIC et populations légales), sans classement des communes.
  - *Les mêmes personnes à plusieurs tables* : élus qui siègent dans plusieurs assemblées du territoire (commune,
    intercommunalité, département), d'après les répertoires ; le rapprochement par le nom est une déduction, à
    signaler comme telle.
- **Acteurs à relier** : la fenêtre « Acteurs » entière (organigramme, liens directs).

### Que fait l'État ici ?

- **Qui, pour quoi** : le chef de projet de territoire (Petites villes de demain, CRTE), le DGS qui monte un dossier
  de subvention.
- **Chargé** : S344 annuaire, S309 et S310 programmes, S311 France services, S209 dotations d'investissement.
- **À ajouter** : zonages de l'ANCT (priorité 1) ; CRTE (priorité 1) ; catalogue Aides-territoires (priorité 1) ;
  fonds vert (priorité 2).
- **Pistes d'analyse** :
  - *Les projets déjà aidés ailleurs* : projets du même type subventionnés dans le département (DETR, DSIL, fonds
    vert), avec leur taux d'aide quand il est publié : des exemples, pas une promesse.
  - *Les dispositifs dont le territoire relève* : zonages et programmes, avec leur date de fin.
- **Acteurs à relier** : préfecture ; circuit « Obtenir une subvention d'investissement de l'État (DETR) ».

---

## Où vont les nouvelles données : un visuel par usage

Chaque donnée nouvelle va là où elle sert une décision, sous la forme qui se lit le plus vite. Ce qui a été construit
avec les données de l'Urssaf sert de modèle pour les sources suivantes (proposition à valider par T).

| Panneau | Ce qu'il montre | Visuel | Exemple construit |
|---|---|---|---|
| Carte, « L'essentiel » d'une question | la question en quelques chiffres, ce qui change, ce qui bouge le plus | constat chiffré, petite courbe à côté de chaque évolution, un graphique compact au plus par question | salariés du secteur privé (petite courbe) ; écarts par secteur (barres divergentes) ; inscrits à France Travail (petite courbe, écarts par âge) ; logements sociaux par pièces et par étiquette énergie (barres comparées à la Côte-d'Or) ; solde naturel de chaque année (barres au-dessus ou au-dessous de zéro) ; habitants venus d'ailleurs, selon l'endroit (barres comparées à la Côte-d'Or et à la France) |
| Carte, couches | où, sur le territoire et autour | aplat par commune, évolution en aplat | salariés du secteur privé : évolution en aplat (série « carte ») |
| Fenêtre « Acteurs » | qui agit sur le thème et comment ils sont liés | vignettes (maquettes, initiales), organigramme par échelon | employeurs, médias, représentants d'intérêts, services clés |
| Page du thème | le détail, le tableau, la méthode | courbes, répartitions, écarts, tableaux | salariés et établissements employeurs (deux courbes, jamais un double axe) ; inscrits à France Travail (courbe, écarts par âge) ; naissances et décès (deux courbes, une échelle), solde naturel annuel |
| Analyse (espace d'analyse) | comparer et suivre dans le temps | séries de l'axe du temps | séries « salaries-prives », « etablissements-employeurs », « demandeurs-emploi », « deces » et « solde-naturel » |

Règles suivies pour chaque visuel : une seule échelle par graphique ; catégories dans l'ordre de leur nomenclature,
jamais triées par valeur ; sens écrit en toutes lettres à côté de la couleur ; tableau des valeurs sous chaque
graphique ; note du champ et des ruptures du producteur ; détail non publié sous le seuil de diffusion des
répartitions.

## Ordre proposé

1. **Pour la fenêtre « Acteurs »** : API Légifrance (liens et versions des articles), ~~comptes OFGL des groupements
   et des départements~~ (26 novembre), SISPEA et contrats de concession (qui exploite l'eau et les déchets), délibérations SCDL.
2. **Les pistes d'analyse qui n'exigent aucune source nouvelle**, ou seulement des colonnes de plus dans un fichier
   déjà chargé : l'offre réelle de transport (horaires déjà chargés), ~~créations et cessations d'établissements
   (SIRENE, colonnes déjà chargées)~~ (26 novembre), élèves et naissances, la vacance qui dure (LOVAC),
   les sièges de la commune dans l'intercommunalité, ce que coûte chaque politique.
3. **Les sources de priorité 1 par fichier communal** (~~Urssaf~~, ~~France Travail~~, ~~RPLS~~, ~~décès~~, ~~migrations
   résidentielles~~, ~~taux votés de la fiscalité locale~~, carte des loyers, dotations ; puis, faute de fichier communal
   ouvert, professionnels de santé, MaPrimeRénov' et demande de logement social). Une fiche de préparation par source
   et l'ordre proposé : `propositions/preparation-sources/LISEZ-MOI.md`. Le 26 novembre, toutes les fiches restantes
   attendent une décision de T ou la réponse d'un producteur.
4. **Les sources de priorité 1 qui posent des lieux ou des zones** (QPV, FINESS, base des équipements géolocalisée,
   Géorisques, Hub'Eau, documents d'urbanisme, BODACC, zones d'activité).

## État des sources de priorité 1 (26 novembre)

Vérification demandée par T le 26 novembre (décision 58 d'`ATTENTES.md`). La note compte 47 sources de priorité 1 ; six
sont chargées : Urssaf (S358), France Travail (S359), RPLS (S360), décès (S367), migrations résidentielles (S368, partie
A), taux votés (S363, forme A) ; le même jour, à la demande de T, les comptes des groupements et des départements
(S369, S370) ont été chargés à leur tour. Le palier renvoie à l'ordre proposé ci-dessus ; « aucun » : la source n'y est pas
rangée. « Sans fiche » : aucune fiche dans `propositions/preparation-sources/`, ni contrat, ni licence lue.

| Source | Question | Palier | État |
|---|---|---|---|
| Bases d'imposition votées (DGFiP, S363 formes B et C) | Quelles marges financières ? | 3 | fiche prête ; licence de l'OFGL ou code pour le REI : décision de T |
| Carte des loyers (S361) | Se loger selon ses moyens ? | 3 | fiche prête ; montrer ou non la valeur d'un groupe de communes : décision de T |
| Dotations de l'État et population DGF (S364) | Quelles marges financières ? ; La population évolue-t-elle ? | 3 | fiche prête ; aucune licence affichée : écrire à l'OFGL ? (T) |
| Professionnels de santé libéraux (S366) | Se soigner près de chez soi ? | 3 | fiche prête ; département seulement, ODbL : utile ? (T) |
| MaPrimeRénov' par commune (S365) | Les logements sont-ils économes ? | 3 | aucun fichier communal ouvert : le demander à l'Anah ? (T) |
| Demandes et attributions de logement social (S362) | Se loger selon ses moyens ? | 3 | aucun fichier ouvert : le demander à la DHUP ou au GIP SNE ? (T) |
| Dates de création et de fermeture des établissements (SIRENE) | Les entreprises se renouvellent-elles ? | 2 | **déjà chargées** avec S347 (196 332 établissements fermés) ; la piste est **construite le 26 novembre** (décision 60) |
| API Légifrance (DILA, plateforme PISTE) | fenêtre « Acteurs » | 1 | sans fiche ; compte requis : accord de T |
| Délibérations au format SCDL | Qui gouverne ? ; fenêtre « Acteurs » | 1 | sans fiche ; publications à recenser |
| Comptes des groupements et des départements (OFGL) | Quelles marges financières ? ; fenêtre « Acteurs » | 1 | **chargés le 26 novembre** (S369, S370, Licence Ouverte 2.0 affichée) ; indicateurs du registre sur le budget propre : décision de T |
| Contrats de concession (données essentielles) | fenêtre « Acteurs » | 1 | sans fiche |
| Services d'eau et d'assainissement (SISPEA) | D'où vient l'eau, où vont les déchets ? ; fenêtre « Acteurs » | 1 | sans fiche |
| Quartiers prioritaires et leurs données (ANCT, INSEE) | Quels revenus, quelle pauvreté ? | 4 | sans fiche |
| FINESS (établissements sanitaires, sociaux et médico-sociaux) | Quels âges, quels besoins ? ; Se soigner près de chez soi ? | 4 | sans fiche |
| Base des équipements géolocalisée (INSEE) | Les services du quotidien sont-ils proches ? | 4 | sans fiche (S085 donne des nombres par commune) |
| Prévention des risques, zones inondables, installations classées (Géorisques) | À quels risques est-on exposé ? | 4 | sans fiche (S116 et S117 viennent de GASPAR) |
| Qualité de l'eau du robinet (ARS, Hub'Eau) | D'où vient l'eau, où vont les déchets ? | 4 | sans fiche |
| Documents d'urbanisme (Géoportail de l'urbanisme) | Construit-on, et sur quels sols ? | 4 | sans fiche |
| Procédures collectives (BODACC) | Les entreprises se renouvellent-elles ? | 4 | **chargées le 26 novembre** (S372), en nombres seulement (décision 61 ; la décision 23 attend T) |
| Zones d'activité économique (Cerema) | Les entreprises se renouvellent-elles ? | 4 | sans fiche |
| Taux de couverture en accueil du jeune enfant (Cnaf) | Quels âges, quels besoins ? | aucun | sans fiche |
| Indices de position sociale des écoles et des collèges (DEPP) | Quel niveau de formation ? | aucun | sans fiche ; jamais en classement |
| Zones d'emploi (INSEE) | Qui vient y travailler ? | aucun | sans fiche |
| Registre parcellaire graphique (IGN, ASP) | Quelle place pour l'agriculture ? | aucun | sans fiche |
| Aires d'appellation (INAO) | Quelle place pour l'agriculture ? | aucun | sans fiche |
| Registre des copropriétés (Anah) | Le parc est-il occupé ? | aucun | sans fiche |
| Liste des permis (Sitadel) | Construit-on, et sur quels sols ? | aucun | sans fiche (S068 donne les séries communales) |
| Zonage des agences régionales de santé | Se soigner près de chez soi ? | aucun | sans fiche |
| Aménagements cyclables | Se déplacer sans voiture ? | aucun | sans fiche |
| Occupation du sol à grande échelle (IGN) | Combien d'espaces naturels deviennent bâtis ? | aucun | sans fiche |
| Enveloppes du SRADDET et des SCoT | Combien d'espaces naturels deviennent bâtis ? | aucun | sans fiche |
| Arrêtés de restriction d'eau en période de sécheresse | À quels risques est-on exposé ? | aucun | sans fiche |
| Prélèvements d'eau | D'où vient l'eau, où vont les déchets ? | aucun | sans fiche |
| Collecte et traitement des déchets (ADEME, SINOE) | D'où vient l'eau, où vont les déchets ? | aucun | sans fiche |
| Émissions de gaz à effet de serre par secteur (observatoire régional) | Combien d'énergie consomme-t-on, combien en produit-on ? | aucun | sans fiche |
| État des PCAET (ADEME) | Combien d'énergie consomme-t-on, combien en produit-on ? | aucun | sans fiche |
| Abords des monuments, sites patrimoniaux remarquables, sites classés | Quel patrimoine protéger ? | aucun | sans fiche |
| Zones naturelles protégées ou inventoriées (INPN) | Quel patrimoine protéger ? | aucun | sans fiche |
| Zonages de l'ANCT | Que fait l'État ici ? | aucun | sans fiche |
| Contrats de relance et de transition écologique (CRTE) | Que fait l'État ici ? | aucun | sans fiche |
| Catalogue Aides-territoires | Que fait l'État ici ? | aucun | sans fiche |

Ce qui en découle :

- **aucune fiche prête ne peut être intégrée aujourd'hui** : toutes attendent T ou un producteur ;
- **les paliers 1 et 2 ne sont pas commencés** : pour le palier 2, seule la vacance qui dure est construite (à la
  commune ; les créations et cessations d'établissements le sont depuis le 26 novembre, décision 60) ; les sièges de la commune et les dépenses par fonction se lisent dans la fenêtre « Acteurs », sans la mise
  en regard proposée (sièges face à la population, une même politique payée par la commune, l'intercommunalité et le
  département) ;
- **21 sources ne sont rangées dans aucun palier** : la plupart posent des lieux ou des zones (palier 4 par nature) ;
  quatre ont un fichier par commune ou par territoire et pourraient rejoindre le palier 3 (accueil du jeune enfant,
  indices de position sociale, zones d'emploi, émissions de gaz à effet de serre) ;
- **ordre proposé par Claude** (à valider par T) : ~~les comptes OFGL des groupements et des départements~~ (26
  novembre), puis les pistes du palier 2, puis SISPEA et les concessions, puis des fiches pour les quatre sources communales non rangées,
  puis le palier 4.

## À décider par T

- L'ordre ci-dessus, et les pistes à construire en premier.
- Les pistes qui rapprochent des personnes (« les mêmes personnes à plusieurs tables ») : elles reposent sur des
  répertoires publics, mais le rapprochement par le nom est une déduction ; les montrer, ou non.
- Les séances avec des agents, pour confronter ces pratiques au réel (aucune n'a eu lieu).
