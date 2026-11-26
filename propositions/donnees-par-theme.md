# Données à intégrer à la lecture, thème par thème

Demande de T du 19 novembre 2026 : « depuis l'ensemble des données extérieures repérées, faire une liste exhaustive
et étendue (quelles autres ?) des données à intégrer à la lecture pour chaque thématique ».

Cette note recense, pour chacune des 25 questions de la carte (`contenus/sous-themes.yaml`) :

- **chargé** : les sources déjà sous contrat (`contrats/sources.yaml`, 86 sources de S001 à S356), et ce qu'elles
  permettent déjà de lire ;
- **repéré** : les sources citées dans les notes du projet (ATTENTES, propositions) mais pas encore chargées ;
- **à ajouter** : d'autres jeux publics qui répondent à la question, proposés ici.

Pour chaque source à ajouter : le producteur, l'échelle la plus fine publiée, ce qu'elle ajoute à la lecture, et une
priorité (**1** : change la lecture de la question ; **2** : l'approfondit ; **3** : utile, mais coûteuse ou partielle).
Les noms exacts des jeux, leurs adresses et leurs colonnes sont **à vérifier sur le fichier lui-même** au moment
d'écrire le contrat, comme pour les sources déjà chargées : rien ici n'est encore vérifié contre un fichier.

Trois limites valent pour toute la liste :

- **Rien de personnel sur les pages publiques** : les fichiers nominatifs (professionnels de santé, transactions
  immobilières à l'adresse, dirigeants d'entreprise) ne servent qu'à des comptes ou à des lieux, jamais à des noms de
  personnes, sauf pour les élus et les fonctions publiques que la loi publie déjà.
- **Licences** : la plupart des jeux sont sous Licence Ouverte. OpenStreetMap (ODbL) impose le partage à l'identique
  des données dérivées : à éviter tant que le projet n'a pas tranché.
- **Hors périmètre par décision de T** : les projections climatiques (DRIAS).

---

## Fond de carte et repères (toutes les questions)

| Source | État | Ce qu'elle apporte |
|---|---|---|
| S001, S306, S307 référentiel géographique, cantons, circonscriptions | chargé | communes, EPCI, cantons, circonscriptions |
| S002 contours des communes, S330 contours des IRIS | chargé | aplats par commune et par quartier |
| S015 grille de densité, S312 aires d'attraction des villes | chargé | type d'espace, communes semblables |
| S349 relief, S350 et S340 occupation du sol (CORINE) | chargé | calques du fond |
| S356 BD TOPO : routes, voies ferrées, eau, zones d'activité ou d'intérêt, quartiers et lieux-dits | chargé | plan sous la commune (19 novembre) |

À ajouter :

| Source | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| BD TOPO, bâtiments (usage, hauteur, date) | IGN | bâtiment | la trame bâtie au palier des rues ; les grands bâtiments publics | 2 (volume lourd : par carreau) |
| Plan cadastral (Etalab) | DGFiP, Etalab | parcelle | la parcelle, unité de l'urbanisme et du foncier | 2 |
| Base adresse nationale (BAN) | IGN, Etalab | adresse | géocoder les lieux sans coordonnées (organismes, permis) | 1 |
| OCS GE (occupation du sol à grande échelle) | IGN | polygone fin | l'artificialisation lisible à la parcelle, bien plus fine que CORINE | 2 |
| Photographies aériennes (BD ORTHO), en calque | IGN | image | voir le terrain sous la carte | 3 |

---

## 1. Population et âges

### La population évolue-t-elle ?

Chargé : S024 populations depuis 1968, S324 populations légales, S025 naissances et décès entre deux recensements,
S028 naissances domiciliées, S322 et S323 projections Omphale (département).

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Décès domiciliés par commune (état civil) | INSEE | commune, année | le solde naturel année par année, pas seulement entre deux recensements | 1 |
| Migrations résidentielles (lieu de résidence un an avant) | INSEE, recensement | flux entre communes | d'où viennent les nouveaux habitants et où partent ceux qui s'en vont | 1 |
| Population par nationalité et immigration (exploitation principale) | INSEE, recensement | commune, IRIS | la part des habitants nés à l'étranger, en comptes agrégés | 3 |

### Quels âges, quels besoins ?

Chargé : S023 population par âge, S325 âge à l'IRIS, S323 projections par âge (département), S085 base des équipements
(crèches, établissements pour personnes âgées), S034 allocataires des Caf.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| FINESS, établissements sanitaires et sociaux (EHPAD, résidences autonomie, services à domicile) | ministère de la Santé (DREES) | établissement, avec capacité | où sont les places pour personnes âgées et handicapées, et combien | 1 |
| Prix et capacités des EHPAD | CNSA | établissement | le prix de journée, à lire avec les revenus | 2 |
| Taux de couverture en modes d'accueil du jeune enfant | Cnaf (ONAPE) | commune | combien de places d'accueil pour 100 enfants de moins de 3 ans | 1 |
| Allocation personnalisée d'autonomie, prestation de compensation du handicap | DREES | département | le poids de la dépendance dans les dépenses du département | 2 |

### Comment vivent les ménages ?

Chargé : S030 ménages et couples, S032 familles, S328 familles à l'IRIS, S065 logement.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Allocataires par configuration familiale (familles monoparentales, couples avec enfants) | Cnaf | commune | les familles fragiles vues par les prestations, plus frais que le recensement | 2 |

---

## 2. Cohésion sociale et solidarités

### Où sont les revenus modestes ?

Chargé : S033 Filosofi par commune, S329 à l'IRIS, S351 carroyé à 200 m, S210 impôt sur le revenu (IRCOM), S034
allocataires des Caf (RSA, prime d'activité, aides au logement).

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Quartiers prioritaires de la politique de la ville (contours 2024) | ANCT | quartier | les quartiers où l'État et les collectivités concentrent leurs moyens (à Dijon, Chenôve, Talant, Quetigny…) | 1 |
| Données des quartiers prioritaires (revenus, emploi, scolarité) | ANCT, INSEE | quartier | le quartier comparé à sa ville | 1 |
| Demandeurs d'emploi inscrits à France Travail | France Travail, DARES | commune, trimestre | le chômage d'aujourd'hui, pas celui du dernier recensement | 1 |
| Contrats de ville et leurs signataires | ANCT, préfectures | contrat | qui s'est engagé à quoi, dans quel quartier | 2 |

### Les habitants sont-ils formés ?

Chargé : S111 diplômes, S106 effectifs des écoles, S105 annuaire de l'éducation.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Indices de position sociale des écoles et des collèges (IPS) | Éducation nationale (DEPP) | établissement | le profil social de chaque école, sans classement publié (RG20 : comparaison au repère seulement) | 1 |
| Effectifs des collèges et lycées, par formation | Éducation nationale | établissement | l'offre de formation du second degré et professionnelle | 2 |
| Secteurs de recrutement des collèges | conseil départemental | secteur | qui va dans quel collège : une compétence du département sur la carte | 2 |
| Centres de formation d'apprentis, organismes de formation (Qualiopi) | ministère du Travail | organisme | où se forment les adultes et les apprentis | 2 |
| Jeunes ni en emploi, ni en études, ni en formation (NEET) | INSEE, recensement | commune | les jeunes décrochés | 2 |

### Où trouver de l'aide, où s'engager ?

Chargé : S348 associations (RNA), S344 annuaire de l'administration (points-justice, maisons de justice, France services,
centres communaux d'action sociale), S311 France services, S112 délinquance enregistrée.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Subventions versées aux associations (données essentielles) | collectivités, État (portail « Le Compte Asso » et jeux locaux) | subvention | qui finance quelle association, pour combien | 2 |
| Associations reconnues d'utilité publique, agréments jeunesse et sport | ministère de l'Intérieur, des Sports | association | les associations qui portent une mission publique | 3 |
| Conseils citoyens, maisons de quartier | collectivités | lieu | les lieux de participation (données locales, souvent absentes) | 3 |

---

## 3. Économie, emploi et agriculture

### Qui fait l'emploi ?

Chargé : S027 emploi au lieu de travail, S042 établissements et effectifs (Flores), S347 SIRENE, S313 catégories
socioprofessionnelles, S352 marchés publics.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Effectifs salariés et masse salariale du secteur privé, par activité | Urssaf (open.urssaf.fr) | commune, activité, année | l'emploi privé année par année et ses secteurs qui gagnent ou perdent | 1 |
| Salaire net horaire moyen par catégorie | INSEE (base Tous salariés) | commune | le niveau des salaires versés sur place | 2 |
| Emploi public par versant (État, territorial, hospitalier) | INSEE (SIASP) | zone d'emploi, département | le poids de l'emploi public | 3 |
| Offres d'emploi déposées | France Travail (API, clé requise) | commune | les métiers qui recrutent | 3 |

### Qui vient y travailler ?

Chargé : S026 déplacements domicile-travail, S314 flux entre communes, S029 population active.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Zones d'emploi 2020 (composition communale) | INSEE | zone d'emploi | le bassin d'emploi, maille des politiques de l'emploi | 1 |
| Mode de transport des navettes, par flux | INSEE, recensement | flux | en voiture ou en transports, de quelle commune à quelle commune | 2 |

### Les entreprises se renouvellent-elles ?

Chargé : S049 créations d'entreprises, S347 SIRENE (dates de création et de cessation des établissements), S352 marchés
publics.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Procédures collectives (sauvegarde, redressement, liquidation) | BODACC (DILA) | entreprise, date | les défaillances, commune par commune | 1 |
| Inventaire des zones d'activité économique (loi Climat et résilience) | EPCI, consolidé par le Cerema | zone | les zones d'activité, leur surface libre et leur gestionnaire | 1 |
| Avis de marchés publics à venir | BOAMP (DILA) | avis | ce que les acheteurs publics s'apprêtent à commander | 2 |
| Programmes Territoires d'industrie, aides France 2030 | ANCT, Bpifrance, État | territoire, lauréat | les entreprises et projets aidés | 2 |
| Économie sociale et solidaire (entreprises agréées ESUS) | ministère de l'Économie | entreprise | les structures de l'ESS qui portent l'emploi local | 3 |

### Que produit la terre ?

Chargé : S317 à S320 recensement agricole 2020 (orientation, âge des chefs, irrigation, surfaces), S340 occupation du
sol.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Registre parcellaire graphique (cultures déclarées à la PAC) | IGN, ASP | îlot | ce qui pousse, champ par champ, chaque année | 1 |
| Aires des appellations d'origine et indications géographiques (AOC, AOP, IGP) | INAO | commune, parcelle pour les vins | les vignobles de Bourgogne et les produits sous signe de qualité | 1 |
| Opérateurs et surfaces en agriculture biologique | Agence Bio | commune, opérateur | la part du bio et ses producteurs | 2 |
| Recensement agricole 2020, tableaux communaux complets | Agreste | commune (secret statistique fréquent) | exploitations, main-d'œuvre, cheptel | 2 |
| Forêts publiques et leurs aménagements | ONF | forêt | la forêt gérée par l'ONF, ressource et paysage | 3 |

---

## 4. Logement et habitat

### Le parc est-il occupé ?

Chargé : S065 logement (recensement), S326 logement à l'IRIS, S066 logements vacants du parc privé (LOVAC).

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Registre des copropriétés (immatriculation, indicateurs de fragilité) | Anah | copropriété | les copropriétés, leur taille, leurs impayés déclarés | 1 |
| Base de données nationale des bâtiments (BDNB) | CSTB | bâtiment | âge, matériaux, usage et étiquette énergie de chaque bâtiment | 2 |
| Opérations programmées d'amélioration de l'habitat (OPAH), opérations de revitalisation du territoire (ORT) | Anah, ANCT | opération | où l'habitat ancien est traité, avec quels moyens | 2 |

### Se loger selon ses moyens ?

Chargé : S075 inventaire SRU, S069 prix des ventes (DVF), S034 aides au logement des Caf.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Répertoire des logements locatifs des bailleurs sociaux (RPLS) | SDES | commune, et à l'adresse | le parc social : nombre, âge, loyers, bailleurs | 1 |
| Demande de logement social (système national d'enregistrement) | ministère du Logement | commune, EPCI | combien de demandes, pour combien d'attributions | 1 |
| Carte des loyers (loyers d'annonce) | ministère du Logement, ANIL | commune | le loyer de marché, à lire avec les revenus | 1 |
| Zonage A/B/C et zones tendues | ministère du Logement | commune | les dispositifs auxquels la commune a droit | 2 |

### Les logements sont-ils économes ?

Chargé : S071 diagnostics de performance énergétique, S133 consommations d'électricité et de gaz.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| MaPrimeRénov' : dossiers et montants | Anah | commune | combien de ménages rénovent, avec quelle aide | 1 |
| BDNB (étiquette estimée de chaque bâtiment) | CSTB | bâtiment | les passoires là où il n'y a pas de diagnostic | 2 |
| Espaces conseil France Rénov' | Anah | lieu | où un ménage se fait conseiller | 2 |

### Construit-on ?

Chargé : S068 logements autorisés et commencés (Sitadel), S077 consommation d'espaces.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Liste des permis de construire et d'aménager | SDES (Sitadel) | autorisation, à l'adresse | où l'on construit, quoi, et pour combien de logements | 1 |
| Documents d'urbanisme (PLU, PLUi, cartes communales, SCoT) : zonages et règlements | Géoportail de l'urbanisme | parcelle | ce que la règle permet à chaque endroit | 1 |
| OCS GE | IGN | polygone fin | le sol bâti ou aménagé, mesuré finement | 2 |

---

## 5. Services, santé et mobilités

### Se soigner près de chez soi ?

Chargé : S096 et S315 accessibilité potentielle localisée (APL), S085 base des équipements.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| FINESS (hôpitaux, centres de santé, maisons de santé, pharmacies) | ministère de la Santé | établissement | les lieux de soins, avec leur statut | 1 |
| Professionnels de santé libéraux par commune (effectifs, âge, secteur) | Assurance maladie (Ameli) | commune | combien de médecins, et combien partiront bientôt (comptes, jamais de noms) | 1 |
| Temps d'accès aux urgences et aux maternités | DREES | commune | la distance aux soins urgents | 2 |
| Zonages des agences régionales de santé (zones d'intervention prioritaire) | ARS | commune | où les aides à l'installation des médecins s'appliquent | 1 |

### Se déplacer sans voiture ?

Chargé : S026 navettes, S355 horaires des transports publics, S354 versement mobilité.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Aménagements cyclables (base nationale) | Vélo et Territoires, transport.data.gouv.fr | tronçon | les pistes et bandes cyclables | 1 |
| Bornes de recharge pour véhicules électriques | transport.data.gouv.fr | borne | la recharge électrique | 2 |
| Aires de covoiturage, parkings relais | transport.data.gouv.fr | lieu | les relais entre voiture et transports | 2 |
| Accidents corporels de la circulation | ONISR | accident, lieu | les points dangereux du réseau | 2 |
| Comptages routiers | conseil départemental, DIR Centre-Est | point | le trafic sur les grands axes | 3 |
| Zones à faibles émissions | transport.data.gouv.fr | zone | les restrictions de circulation | 3 |

### Les services du quotidien sont-ils proches ?

Chargé : S085 base des équipements, S148 fibre (Arcep), S311 France services, S105 écoles.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Base permanente des équipements, géolocalisée | INSEE | équipement | chaque équipement à sa place sur la carte (prévu pour cette question) | 1 |
| Équipements sportifs (recensement des équipements sportifs) | ministère des Sports | équipement | gymnases, piscines, stades | 2 |
| Lieux culturels (base Basilic) | ministère de la Culture | lieu | bibliothèques, cinémas, salles | 2 |
| Couverture mobile | Arcep | carreau | la qualité du réseau mobile | 2 |
| Raccordement fibre à l'immeuble | Arcep | immeuble | où la fibre manque encore | 3 |

---

## 6. Environnement, foncier et énergie

### Combien d'espace consomme-t-on ?

Chargé : S077 consommation d'espaces (2011 à 2025), S340 et S350 CORINE, S079 friches (Cartofriches).

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| OCS GE | IGN | polygone fin | l'artificialisation au sens de la loi Climat et résilience | 1 |
| Trajectoire de sobriété foncière du SRADDET et des SCoT | région, syndicats de SCoT | territoire | l'enveloppe d'hectares que le territoire peut encore consommer | 1 |
| Documents d'urbanisme | Géoportail de l'urbanisme | parcelle | zones à urbaniser restantes | 2 |

### À quels risques est-on exposé ?

Chargé : S116 arrêtés de catastrophe naturelle, S117 risques par commune (GASPAR).

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Plans de prévention des risques (naturels, technologiques, miniers) : zonages | Géorisques | zone | où la règle interdit ou encadre la construction | 1 |
| Installations classées (ICPE), dont Seveso | Géorisques | installation | les sites industriels à risque | 1 |
| Zones inondables (atlas, territoires à risque important) | Géorisques | zone | les zones inondables | 1 |
| Retrait-gonflement des argiles, cavités | BRGM, Géorisques | zone | les sols qui fissurent les maisons | 2 |
| Secteurs d'information sur les sols, anciens sites industriels (CASIAS) | Géorisques | site | les sols pollués | 2 |
| Potentiel radon | IRSN | commune | le radon | 3 |
| Centres de secours | SDIS | lieu | qui porte secours, et d'où | 2 |

### D'où vient l'eau, où vont les déchets ?

Chargé : S321 état écologique des cours d'eau, S356 stations d'épuration et de traitement (zones de la BD TOPO).

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Qualité de l'eau du robinet (contrôle sanitaire) | ARS, via Hub'Eau | réseau, commune | conformité de l'eau distribuée | 1 |
| Prélèvements d'eau (BNPE) | agences de l'eau, via Hub'Eau | ouvrage | qui prélève, combien, pour quel usage | 1 |
| Prix de l'eau et performance des services (SISPEA) | OFB | service, commune | le prix au mètre cube, les fuites du réseau, qui gère | 1 |
| Stations de traitement des eaux usées (conformité) | ministère de la Transition écologique | station | les stations conformes ou non | 2 |
| Niveaux des nappes (piézométrie), débits des rivières | BRGM, via Hub'Eau | station | la sécheresse, mesurée | 2 |
| Collecte et traitement des déchets (SINOE), déchèteries | ADEME | EPCI, installation | tonnages, taux de tri, équipements | 1 |
| Captages et leurs périmètres de protection | ARS | captage | d'où vient l'eau, et ce qu'on y protège | 2 |

### Où en est la transition énergétique ?

Chargé : S133 consommations d'électricité et de gaz, S135 installations de production.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Inventaire des émissions de gaz à effet de serre et de polluants | observatoire régional (OREC Bourgogne-Franche-Comté), Atmo | commune, EPCI | qui émet, par secteur | 1 |
| Plans climat (PCAET) : état d'avancement et objectifs | ADEME (territoires et climat) | EPCI | qui s'est engagé à quoi | 1 |
| Indices de qualité de l'air | Atmo Bourgogne-Franche-Comté | commune, jour | l'air respiré | 2 |
| Zones d'accélération des énergies renouvelables | communes, préfecture | zone | où les projets sont attendus | 2 |
| Réseaux de chaleur | SDES, FEDENE | réseau | les réseaux de chaleur et leur taux d'énergies renouvelables | 3 |

### Quel patrimoine protéger ?

Chargé : S331 monuments historiques, S332 musées de France, S341 images (Wikimedia Commons).

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Abords des monuments, sites patrimoniaux remarquables, sites classés et inscrits | ministère de la Culture (Atlas des patrimoines), DREAL | zone | où l'architecte des Bâtiments de France donne son avis | 1 |
| Zones naturelles (ZNIEFF, Natura 2000, réserves, arrêtés de biotope) | INPN (OFB, Muséum) | zone | la biodiversité protégée ou inventoriée | 1 |
| Trame verte et bleue | région (SRCE intégré au SRADDET) | corridor | les continuités écologiques | 2 |
| Climats du vignoble de Bourgogne (patrimoine mondial) | UNESCO, ministère de la Culture | zone | le bien inscrit et sa zone tampon | 2 |
| Haies | IGN | linéaire | le bocage | 3 |

---

## 7. Institutions, finances et démocratie

### Quelles marges financières ?

Chargé : S151 comptes des communes (OFGL), S353 balances comptables avec la présentation par fonction, S209 dotations
de soutien à l'investissement.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Comptes des groupements à fiscalité propre et des départements | OFGL | EPCI, département | les marges de l'intercommunalité et du département, pas seulement de la commune | 1 |
| Taux et bases d'imposition votés (recensement des éléments d'imposition, REI) | DGFiP | commune, EPCI | la pression fiscale et ce qui reste à voter : une marge de manœuvre | 1 |
| Dotations de l'État (DGF et ses parts, critères de répartition) | DGCL | collectivité | ce que l'État verse, et pourquoi | 1 |
| Fonds vert : projets financés | ministère de la Transition écologique | projet | les projets aidés et leurs montants | 2 |
| Budgets primitifs et comptes administratifs en données ouvertes | collectivités | collectivité | le budget voté, avant l'exécution | 3 |

### Qui gouverne ?

Chargé : S301 à S305 et S343 répertoire national des élus, S308 et S333 à S338 élections, S342 BANATIC (groupements et
compétences), S345 et S346 HATVP.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Compétences légales de chaque niveau (code général des collectivités territoriales) | Légifrance (API) | article | les prérogatives de chacun, citées à l'article | 1 |
| Délibérations et actes des collectivités | collectivités (données ouvertes locales, format SCDL) | acte | ce qui a été décidé, et quand | 2 |
| Élections antérieures (européennes 2024, présidentielle 2022, départementales et régionales 2021) | ministère de l'Intérieur | bureau de vote, commune | l'histoire électorale du territoire | 2 |
| Bureaux de vote et leurs périmètres | INSEE, communes | bureau | la carte électorale fine | 3 |

### Que fait l'État ici ?

Chargé : S344 annuaire de l'administration, S309 Petites villes de demain, S310 Action cœur de ville, S311 France
services, S209 dotations d'investissement.

| À ajouter | Producteur | Échelle | Ce qu'elle ajoute | Priorité |
|---|---|---|---|---|
| Zonages de l'ANCT (France Ruralités Revitalisation, Territoires d'industrie, villages d'avenir) | ANCT | commune | les dispositifs dont le territoire bénéficie | 1 |
| Contrats pour la réussite de la transition écologique (CRTE) | ANCT | contrat | ce que l'État et les collectivités ont signé ensemble | 1 |
| Catalogue des aides publiques aux collectivités | Aides-territoires | dispositif | les aides auxquelles le territoire peut prétendre | 1 |
| Recueil des actes administratifs de la préfecture | préfecture de la Côte-d'Or | acte | les arrêtés préfectoraux (documents PDF, lecture coûteuse) | 3 |

---

## Ce qui sert à toutes les questions : les acteurs et leurs moyens

Les fiches d'acteurs (« prérogatives, marges de manœuvre ») croisent des sources de plusieurs thèmes :

- **qui il est** : annuaire de l'administration (S344), SIRENE (S347), BANATIC (S342) ;
- **ce qu'il peut faire** : compétences de BANATIC (S342), registre des politiques (`contenus/politiques.yaml`),
  à compléter par les articles du code général des collectivités territoriales (Légifrance) ;
- **avec quels moyens** : balances (S353), comptes OFGL (S151 et groupements), taux d'imposition (REI), dotations
  (DGCL), marchés (S352), effectifs salariés (SIRENE) ;
- **qui décide** : élus (S301 à S305, S343), nuances (S333 à S338), représentants d'intérêts (S345) ;
- **avec qui** : adhésions (S342), programmes et contrats (S309, S310, CRTE), marchés (S352) ;
- **quand** : élections (S308, S333 à S337), échéances légales (registre à écrire), délibérations.

## Ordre proposé

1. Les sources de priorité 1 qui se chargent comme les autres (fichiers communaux) : Urssaf, France Travail, RPLS,
   demande de logement social, carte des loyers, zonages de l'ANCT, REI, OFGL groupements, DGF, MaPrimeRénov',
   professionnels de santé, décès domiciliés, migrations résidentielles, zones d'emploi.
2. Les sources de priorité 1 qui posent des lieux ou des zones sur la carte : quartiers prioritaires, FINESS, BPE
   géolocalisée, Géorisques (PPR, ICPE, zones inondables), Hub'Eau, SISPEA, INAO, RPG, documents d'urbanisme,
   procédures collectives (BODACC), inventaire des zones d'activité, aménagements cyclables.
3. Les priorités 2, puis 3.

Chaque source ajoutée suit la règle du prototype : contrat écrit d'après le fichier réel, vérification, test, et
« pas encore disponible » avec sa raison tant qu'elle n'est pas chargée.
