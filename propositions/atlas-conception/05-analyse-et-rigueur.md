# 5. Le moteur analytique, les capacités, la rigueur et les innovations

## 5.1 Un moteur fait d'opérations réutilisables

Toutes les analyses de ton cahier s'écrivent avec une vingtaine d'opérations. Chacune prend et rend l'un de
**trois contrats de données** seulement :

- **Table territoriale** : territoire, période, mesure, valeur, numérateur, dénominateur, état, source. C'est la
  forme de la table `valeurs` actuelle.
- **Collection d'objets localisés** : identifiant, type, géométrie, attributs, validité, source.
- **Graphe** : les lignes de la table des relations.

| Famille | Opérations | Entrée → sortie |
|---|---|---|
| Choisir | filtrer, sélectionner, restreindre à une emprise ou à une période | tout → même contrat |
| Agréger | agréger selon la règle de l'indicateur, normaliser (par habitant, pour 1 000…), passer d'un découpage à un autre | table → table ; objets → table |
| Comparer | écart à une référence, position dans un groupe de semblables, indice base 100 | table → table |
| Temps | évolution, taux annuel moyen, ruptures de série, comparabilité des millésimes | table → table |
| Espace | jointure spatiale, intersection, zone tampon, distance au plus proche, isochrone, couverture | objets → objets ou table |
| Population | population concernée (carreaux ou IRIS dans une zone) | objets + table → table |
| Concentration | part des n premiers, indices de concentration et de disparité | table → table |
| Flux | soldes, principaux flux, dépendances entre territoires | table origine-destination → table |
| Relations | voisinage, chemin, parcours par famille, matrice des responsabilités | graphe → graphe ou table |
| Arbitrage | multicritère (pondérations de l'utilisateur), sensibilité, simulation paramétrique | table → table |

### Une analyse s'écrit, elle ne se code pas

Une analyse est une **spécification** : entrées, paramètres, opérations, sorties, règles de diffusion. Elle est
versionnée, rejouable et citée dans la provenance de chaque résultat. Exemple :

```yaml
id: population-eloignee-d-un-generaliste
question: "Combien d'habitants vivent à plus de 15 minutes en voiture d'un médecin généraliste ?"
entrees:
  population: carreaux_200m (S351)
  lieux: equipements[type = medecin_generaliste] (BPE géolocalisée, à charger)
parametres: {mode: voiture, seuil_minutes: [10, 15, 20]}
operations:
  - isochrone: {depuis: lieux, mode: $mode, seuils: $seuil_minutes}
  - population_concernee: {zones: hors(isochrone), population: population}
  - agreger: {par: commune, regle: somme}
sorties: [couche, table, phrase: "modele.population_eloignee"]
diffusion: {seuil: 20, secret: producteur}
limites: ["Distance par la route, sans congestion", "Les cabinets ne disent pas s'ils prennent de nouveaux patients"]
```

**La même spécification nourrit** la couche de la carte, le tableau, la phrase de synthèse, l'export et le dossier.
Il n'y a qu'un seul calcul.

### Où calculer

| Calcul | Chaîne (pré-calcul) | Service (à la demande) | Navigateur |
|---|---|---|---|
| Indicateurs officiels, couches, séries, groupes de semblables | **Oui** | — | — |
| Agrégation vers un périmètre connu (intercommunalité, syndicat) | Oui | — | — |
| Agrégation vers une géographie à façon | — | **Oui** | Si les valeurs sont déjà chargées |
| Normaliser, reclasser, filtrer des valeurs déjà affichées | — | — | **Oui** |
| Distance au plus proche, zone tampon | Pour les équipements connus | Pour un point nouveau | — |
| Isochrones | Pour les équipements connus, à seuils fixes | Pour un projet (service de la Géoplateforme, quotas à vérifier) | — |
| Population concernée | Pour les zones connues | Pour une zone dessinée | — |
| Chemins dans le graphe | Chaînes des politiques | Navigation libre | Voisinage déjà chargé |
| Multicritère, sensibilité, scénarios | — | Oui | Oui, si le jeu est petit |

## 5.2 Le registre des indicateurs

Le registre existe : `indicateurs_v1.yaml`, partagé avec la conception, et `indicateurs_prototype.yaml`. C'est une
décision de T. Ce qui manque pour que le moteur s'en serve :

| Champ | Existe | Rôle |
|---|---|---|
| Définition, formule, numérateur, dénominateur, unité, source, millésime, échelles | Oui, en grande partie | — |
| **Règle d'agrégation** (somme, moyenne pondérée par…, non agrégeable) | Non | Passer d'un découpage à un autre sans erreur |
| **Conditions de comparabilité** (dans le temps, entre territoires, effectif minimal) | En partie (seuils) | Refuser une comparaison fausse en disant pourquoi |
| **Normalisation par défaut** | Non | Éviter l'aplat d'effectifs |
| **Représentations compatibles** | Non | Le choix de la représentation devient automatique et juste |
| **Limites** | En partie (méthodes) | Les dire dans le troisième niveau de lecture |
| **Nature** (fait observé, calculé, estimation, projection) | Non | Le marquage de 5.4 |

**Trois catégories d'indicateurs** :

- **directement repris** d'une source officielle, sans recalcul (populations légales, taux votés) ;
- **pré-calculés** par la chaîne (parts, évolutions, écarts) ;
- **calculables à la demande** (agrégats sur une géographie à façon). Seuls ceux dont la règle d'agrégation est
  déclarée peuvent l'être.

## 5.3 Les capacités d'intelligence territoriale

| Capacité | Données | Méthode | Résultat | Usages | Limites | Mutualisation |
|---|---|---|---|---|---|---|
| **Diagnostic territorial** | Recensement, Filosofi, état civil, emploi, logement | Valeurs, évolutions, écarts aux semblables | Portrait ordonné par question | ABS, PLU, PLH, note d'élu | Millésimes en retard de 2 à 3 ans | Table territoriale, comparer, temps |
| **Diagnostic croisé** | Plusieurs thèmes à la même échelle | Mise en regard, bivariée, tableau croisé | « Où se cumulent… » | Contrat de ville, CTG | Association, pas cause ; erreur écologique | Mêmes opérations + bivariée |
| **Analyse des besoins** | Populations (carreaux, IRIS), équipements géolocalisés, réseaux | Population concernée, distance, isochrone, capacité si connue | Écart documenté entre une population et un service | Implantation, ABS | La capacité réelle est souvent inconnue | Espace, population |
| **Interdépendances** | Flux domicile-travail, migrations, aires d'attraction, adhésions | Flux, dépendances, graphe | Qui dépend de qui | Mutualisation, mobilité | Le recensement ne donne que le lieu de travail principal | Flux, relations |
| **Analyse institutionnelle** | BANATIC, droit, annuaire, élus | Graphe documenté, règles de droit | Matrice des responsabilités | « Qui appeler », préparation de réunion | Délégations internes inconnues | Relations |
| **Capacités d'action** | Compétences, comptes, dispositifs, appels à projets | Graphe et règles d'éligibilité | Leviers documentés : qui peut agir, avec quels moyens, quelles aides | Dossier de subvention | Éligibilité réelle à confirmer auprès du financeur | Relations, dispositifs |
| **Analyse comparative** | Groupes de 30 semblables, comptes OFGL | Position dans le groupe, écarts, sans rang | Situer sans classer | ROB, élus | Peu de semblables pour les cas atypiques (dit) | Comparer (existe, H4) |
| **Prospective** | Projections officielles (Omphale), hypothèses de l'utilisateur | Simulation paramétrique, sensibilité | Fourchettes, jamais une valeur unique | Dimensionner une école, un EHPAD | Omphale au département seulement : pas de projection communale | Arbitrage |
| **Suivi et évaluation** | Projets, budgets, objectifs (internes), indicateurs | Avant / après, cible / réalisé | Tableau de suivi daté | Pilotage | Données internes ; l'attribution d'un effet à une politique demande une méthode d'évaluation, pas une courbe | Temps, comparer |

## 5.4 La rigueur

### Les risques et leur parade dans Atlas

| Risque | Parade |
|---|---|
| **Effet du découpage spatial** (MAUP) | Montrer le même indicateur à deux échelles quand c'est possible ; découpages officiels seulement ; dire l'échelle de la donnée |
| **Erreur écologique** | Phrase type sous toute mise en regard : « Ces communes ont à la fois… ; cela ne dit rien des personnes. » Pas de croisement vote × socio-économie |
| **Différences de granularité** | Une valeur n'est jamais « descendue » à une échelle plus fine qu'elle |
| **Petits effectifs** | Seuils de diffusion et de fiabilité (RG16, RG41, RG42, RG45, à valider par T) ; intervalles quand le producteur les donne |
| **Biais de sélection** | Dire le champ (« salariés du privé », « foyers allocataires ») dans chaque titre |
| **Comparaisons entre millésimes** | Recensement : 5 ans d'écart au moins ; ruptures de série signalées |
| **Différences structurelles** | Comparaison aux semblables par défaut, jamais au premier venu |
| **Incertitude des estimations** | Fourchette ou intervalle, jamais une décimale de trop |
| **Corrélation et causalité** | Pas de régression publiée ; une association se dit « va avec », jamais « explique » |
| **Pondérations multicritères** | Fixées par l'utilisateur, visibles, avec la sensibilité au poids de chaque critère ; jamais publiées comme un classement |

### La nature de chaque énoncé, marquée partout

| Nature | Marque | Exemple |
|---|---|---|
| Fait observé | aucune (cas par défaut) | « N habitants en 2023 » |
| Indicateur calculé | « ? » vers le calcul | « x % de 75 ans ou plus » |
| Relation documentée | ● registre, § droit, ◐ déclaré (existe) | « L'intercommunalité exerce la compétence mobilité » |
| Relation calculée | ≈ déduit (existe) | « Compétence portée de plein droit (BANATIC ne la déclare pas) » |
| Association statistique | « association » | « Les communes les plus âgées sont aussi les plus éloignées d'un généraliste » |
| Estimation | « estimé » et sa fourchette | « Entre 120 et 160 ménages » |
| Projection, simulation | « projection » ou « simulation » et ses hypothèses | « En 2040, selon le scénario central de l'INSEE » |
| Hypothèse | « hypothèse », signée, dans un dossier seulement | « Si la maison de santé ouvre en 2028… » |
| Jugement de valeur | Jamais produit par Atlas ; signé par son auteur dans un dossier | « L'enjeu prioritaire est… » |

### Les scores

Je ne propose **aucun score composite** : ni de risque, ni d'attractivité, ni de vulnérabilité, ni de performance.
Le seul assemblage admis est celui que l'utilisateur fait lui-même dans un dossier (multicritère), avec ses poids
visibles et la sensibilité affichée. S'il est partagé, son auteur et ses hypothèses l'accompagnent.

## 5.5 Les innovations possibles, triées

Valeur métier, faisabilité et disponibilité des données sont notées de 1 à 3. Verdict : **tôt** (cycles 1 et 2),
**plus tard**, ou **écarter**.

| Idée | Valeur | Faisabilité | Données | Originalité | Coût | Risques | Verdict |
|---|---|---|---|---|---|---|---|
| Chaînes de responsabilités institutionnelles (« qui peut agir ici ») | 3 | 3 | 2 | 3 | Moyen | Erreurs de droit (relecture d'un juriste) | **Tôt** : en germe dans le prototype |
| Navigation par relations entre objets | 3 | 3 | 2 | 2 | Moyen | Surcharge si le graphe n'est pas filtré | **Tôt** |
| **Fiche de preuve** (à moi) : tout chiffre exporté avec sa source, son millésime et son calcul, prêt pour une délibération ou un dossier de subvention | 3 | 3 | 3 | 2 | Faible | Aucun | **Tôt** |
| **Ce qui a changé depuis** (à moi) : journal d'événements datés et sourcés par territoire | 3 | 3 | 2 | 2 | Faible | Bruit si non filtré | **Tôt** |
| **Simulation de seuils** (à moi) : ce que changerait le passage d'un seuil de population (obligations, strates de dotation) | 3 | 2 | 2 | 3 | Moyen | Base légale à relire (H10) | **Plus tard** (cycle 3), après le registre des obligations |
| Comparaison de territoires structurellement semblables | 3 | 3 | 3 | 2 | Fait | Peu de semblables pour les cas atypiques | **Tôt** (existe, H4) |
| Moteur de diagnostic croisé | 2 | 2 | 3 | 1 | Moyen | Erreur écologique | Plus tard, avec garde-fous |
| Cartographie des capacités d'action publique | 3 | 2 | 1 | 3 | Élevé | Données internes manquantes | Plus tard |
| Dossiers territoriaux dynamiques (qui se mettent à jour avec les millésimes) | 3 | 2 | 3 | 2 | Moyen | Versions à expliquer | Cycle 2 |
| Moteur de composition d'analyses (spécifications à la main de l'utilisateur) | 2 | 1 | 3 | 2 | Élevé | Analyses fausses par mauvais usage | Plus tard, réservé aux analystes |
| Dépendances entre politiques publiques | 2 | 1 | 1 | 3 | Élevé | Spéculatif | **Écarter** pour l'instant |
| Scénarios spatialisés paramétriques | 2 | 2 | 2 | 2 | Élevé | Pris pour des prévisions | Cycle 4 |
| Cartes d'interdépendances (flux, adhésions, aires) | 3 | 3 | 3 | 2 | Faible | Illisibilité | **Tôt** |
| Parcours de raisonnement reproductibles (le dossier rejoue ses étapes) | 2 | 2 | 3 | 3 | Moyen | — | Cycle 2 |
| **Carte de ce qu'on ne sait pas** (à moi) : par territoire, les données manquantes, secrètes ou anciennes | 2 | 3 | 3 | 3 | Faible | — | **Tôt** (MOD05, complétude) |
| Bâtiments en volume | 1 | 2 | 3 | 1 | Moyen | Décoratif | Plus tard (point 12 de la section 5) |
| Scores de risque ou de « licence sociale », analyse de sentiment de la presse | 1 | — | — | — | — | Spéculatif ; demande de l'IA | **Écarter** |
| Tableau de bord en tuiles KPI | 1 | 3 | 3 | 0 | Faible | Mosaïque générique | **Écarter** (ton cahier, section 12) |
