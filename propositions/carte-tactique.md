# Carte tactique : ce que devient l'onglet « Territoire »

Note de discussion pour T, version 2 du 18 novembre 2026. La version 1 du 17 novembre posait cinq registres et
sept gestes : elle reste dans l'historique du dépôt. Une maquette sur données réelles accompagne la note :
`propositions/maquette-carte-tactique.html`, produite par `propositions/maquette_carte_tactique.py`. Depuis les
réponses de T du 18 novembre, la carte est construite dans le site : voir la section 14.

## 1. Ce que T a demandé

Le 17 novembre :

> L'onglet principal (Territoire) doit être une base cartographique tactique, davantage orientée vers l'idée d'avoir
> un avantage décisif dans l'appréhension du territoire au-delà des données.

Le 18 novembre, avec un moodboard de quatre images :

- **Deux concepts clés** : un centre de commandement territorial, un atlas stratégique et opérationnel.
- **Le but** : repérer très vite tous les éléments liés à une problématique territoriale (acteurs, données,
  réglementations). Tout doit pouvoir être approfondi, avec une ergonomie très réfléchie.
- **La nature du produit** : un système d'intelligence territoriale et d'aide à la décision. Ni un SIG enrichi, ni
  une simple centralisation de données.
- **La limite** : ne pas prédire, ne pas identifier les problèmes à la place de l'agent, ne pas lui dire quoi faire.
  Ce choix est politique. Au plus, dire ce qui est à prendre en compte. Les territoires sont tous différents et les
  données se lisent avec précaution.
- **La carte comme infrastructure de navigation**, pas comme produit final. Chaque échelle pose sa propre question.
  La juxtaposition de couches reste le rôle de « Lire le territoire ».
- **Les dimensions politiques jusqu'aux échelles les plus fines.** Les institutions d'une thématique sont
  identifiables sur la carte, avec des visuels dédiés, élégants et harmonieux. Des fenêtres soignées permettent de
  creuser les prérogatives, les décisionnaires, les échéances, les services et la situation de chacune. Toujours un
  lien vers les sources, et si possible des photos des acteurs et des institutions.
- **Un moteur d'intrication** : croisements spatial, fonctionnel (un graphe du territoire) et stratégique.
- **La carte comme repère cognitif**, ancré dans le réel. On doit pouvoir y trouver tout ce qui compte pour
  intervenir « comme si c'était un jeu ».

## 2. Le principe : la plateforme rapproche, l'agent conclut

C'est la réponse à la mise en garde de T, et la règle qui tranche tous les cas douteux.

| La plateforme fait | La plateforme ne fait pas |
|---|---|
| **Montrer** : chaque objet à sa place, avec sa source et sa date | Noter un territoire (indice composite, « résilience 68/100 ») |
| **Relier** : les relations documentées entre acteurs, lieux, projets et règles | Classer (« top 5 des territoires », RG20) |
| **Rapprocher** : poser côte à côte ce qui se rencontre dans l'espace ou dans le temps | Prévoir l'effet d'une décision (« scénario S1 : +24 % ») |
| **Dire ce qu'elle ne sait pas** : source absente, couverture partielle | Recommander une action, qualifier une situation de « problème » |

Le moodboard sert donc de langage visuel, pas de cahier des charges.

- **Ce qu'on en garde** : le poste de commandement sombre et dense, la carte au centre, les institutions en médaillons
  lumineux, le panneau du réseau d'acteurs autour d'un sujet, le curseur des échelles, les couches que l'on allume,
  le sélecteur « étude en cours », la frise des dynamiques.
- **Ce qu'on écarte** : la jauge « Résilience territoriale 68/100 », les barres d'indicateurs notées sur 100, le
  « Top regions by performance index », les impacts chiffrés des scénarios, l'aplat « vulnérabilité territoriale » à
  cinq classes.
- **Ce qui les remplace** : des indicateurs sourcés, lus face à la valeur du département ; des critères choisis par
  l'agent ; des relations dont chacune porte sa source.

## 3. Deux concepts, une seule surface

- **Le centre de commandement est la surface.** Un cadre (problématique, périmètre, échelle, horizon) et, d'un seul
  regard, tout ce qui pèse sur ce cadre. Il répond à « que dois-je savoir pour agir ici, maintenant ? ».
- **L'atlas est la profondeur.** Chaque objet (institution, lieu, projet, règle, échéance, donnée) a sa fiche. Les
  fiches s'ouvrent les unes sur les autres et sur leurs sources. L'atlas est rangé en planches : une planche pour
  chaque problématique à chaque échelle. Il répond à « jusqu'où puis-je creuser ? ».
- **La carte est commune aux deux.** C'est le repère cognitif : on part d'elle, on y revient, elle ne disparaît
  jamais.

Chaque objet a trois profondeurs, avec la même grammaire pour tous les types d'objets.

| Profondeur | Geste | Où | Contenu |
|---|---|---|---|
| Aperçu | Survol | Bandeau latéral (jamais sous la souris, demande du 15 novembre) | Nom, nature, rôle dans la problématique, source |
| Fiche | Clic | Panneau de droite ; la carte reste visible et trace les liens de l'objet | Toutes les rubriques, sources ligne à ligne |
| Dossier | « Ouvrir dans l'atlas » | Page dédiée | La fiche complète, l'historique, les pièces, l'export |

## 4. Le cadre : quatre réglages toujours visibles

En haut de l'écran : **problématique · périmètre · échelle · horizon**. L'adresse de la page les garde : on la partage,
et rien n'est mémorisé chez le visiteur (RG31). Changer un réglage recompose tout l'écran.

### 4.1 La problématique

Un registre, `contenus/problematiques.yaml`, déclare chaque problématique :

- les compétences en jeu (codes du registre des groupements et articles de loi) ;
- les familles d'acteurs, les règles et les zonages, les types d'objets ;
- les indicateurs (avec un renvoi vers « Lire le territoire ») ;
- les échéances ;
- la question posée à chaque échelle.

Chaque problématique part d'une des onze politiques de `contenus/politiques.yaml`, dont les chaînes d'acteurs
existent déjà. Elle y ajoute le terrain, les règles, les projets, les échéances et les leviers. Premières planches
proposées :

1. Accueillir une activité économique (zone d'activité) ;
2. Mobilité et desserte ;
3. Eau et assainissement ;
4. Écoles et petite enfance ;
5. Vieillir et se soigner ;
6. Revitaliser un centre-bourg ;
7. Habiter (logement, vacance) ;
8. Rivières, inondations et risques ;
9. Énergie et climat ;
10. Déchets ;
11. Numérique.

**Exemple de T : créer une zone d'activité.** Les dix éléments cités, rangés par registre, avec leur état.

| Élément | Registre | Ce que le prototype a déjà | À charger |
|---|---|---|---|
| Disponibilité foncière | Terrain | Friches potentielles par commune (Cartofriches) ; espaces consommés depuis 2011, par usage | Position et contour des friches ; cadastre |
| Documents d'urbanisme | Règles | Nom du SCoT ; collectivité qui élabore le PLU | Zonage des PLU et servitudes (Géoportail de l'urbanisme) |
| Infrastructures routières | Terrain | Département gestionnaire de la voirie départementale (la loi) | Réseau routier (IGN), échangeurs, temps d'accès |
| Réseaux énergétiques | Acteurs | Gestionnaires présents (Enedis, GRDF) ; groupement compétent pour l'énergie | Capacités d'accueil des réseaux électriques |
| Disponibilité en eau | Acteurs | Syndicats compétents pour l'eau potable | Ressource et tensions (non choisi) |
| Entreprises présentes | Acteurs | Établissements et employeurs (SIRENE) | Position des établissements |
| Besoins en emploi | Repères | Emplois sur place et actifs occupés ; premier secteur employeur | Offres d'emploi (non choisi) |
| Mobilités domicile-travail | Repères | Part des actifs qui travaillent sur place ; gare et lignes de car | Flux domicile-travail entre communes (INSEE) |
| Contraintes environnementales | Règles | Risques majeurs recensés ; catastrophes naturelles reconnues ; monuments protégés | Zones inondables (Géorisques) ; Natura 2000 et ZNIEFF ; abords des monuments |
| Projets publics voisins | Projets | Marchés publics notifiés ; projets aidés par l'État (DETR, DSIL) | Avis de marché à venir (BOAMP) ; permis de construire |

### 4.2 L'échelle : chaque échelle pose sa question

L'échelle est un choix explicite, affiché par un curseur. Elle suit le zoom, mais ne change qu'à des seuils, et le
panneau annonce le changement. La dimension politique est présente à chaque échelle : on voit qui délibère à ce
niveau.

| Échelle | Question (T) | Zone d'activité : ce que montre la carte | Qui délibère à ce niveau |
|---|---|---|---|
| Région, bassin de vie | Quels grands équilibres ? | Schéma régional de développement économique, aides de la région, pôles d'emploi | Conseil régional, préfet de région |
| Département | (même question, à cette échelle) | Intercommunalités compétentes, espaces consommés pour l'activité, grands axes | Conseil départemental, préfet, DDT |
| Intercommunalité | Quelles dynamiques et complémentarités ? | Pôles d'emploi et communes résidentielles, friches, gare, SCoT | Conseil communautaire, syndicats, établissement du SCoT |
| Commune | Quels enjeux locaux, quelles marges de manœuvre ? | PLU, risques, friches, marchés, projets aidés, employeurs | Conseil municipal, maire et adjoints |
| Secteur | Où se concentrent les phénomènes ? | Carreaux d'habitants, zonage du PLU, zones inondables | Commune et syndicats compétents sur ce secteur |
| Parcelle, équipement | Quelle réalité opérationnelle ? | Propriétaire public, servitudes, accès, réseaux | Autorité qui délivre le permis, avis obligatoires (architecte des Bâtiments de France) |

L'exemple scolaire de T se lit de la même façon : la répartition de l'offre à l'échelle régionale ; l'accessibilité et
la complémentarité dans l'intercommunalité ; la capacité, les effectifs (répertoire des écoles) et les projections
dans la commune ; la desserte et les cheminements autour de l'école.

### 4.3 Le périmètre et l'horizon

- **Le périmètre** se choisit par le fil d'Ariane (département, intercommunalité, commune) ou en cliquant la carte. Les
  territoires voisins restent en retrait, comme aujourd'hui.
- **L'horizon** a deux bornes : « depuis » (ce qui a bougé) et « jusqu'à » (ce qui arrive). On n'y met que des dates
  publiées, et les projections officielles signalées comme telles.

## 5. Six registres, comme les pièces d'un jeu

« Comme si c'était un jeu », au sens d'un jeu de plateau : on voit le plateau, les pièces, les règles, les coups déjà
joués, l'horloge et les ressources. Le coup à jouer appartient au joueur. Ce cadre sert la mise en garde de T : il
donne une lisibilité complète sans jamais souffler le coup.

| Registre | Dans le jeu | Ce que voit l'agent | Déjà dans le prototype | À charger |
|---|---|---|---|---|
| **Terrain** | Le plateau | Relief, occupation du sol, habitants au carreau, coupures, gares, friches | Calques, lieux, transports, friches par commune | Réseau routier, temps de trajet, positions |
| **Acteurs** | Les pièces | Qui est compétent, délibère, finance, met en œuvre, contrôle | Chaînes d'acteurs des onze politiques, élus, services, établissements | Géocodage des sièges, photos |
| **Règles** | Les règles du jeu | Documents d'urbanisme, zonages, servitudes, obligations par seuil, protections | SCoT, risques par commune, monuments, registre des obligations (brouillon) | Géoportail de l'urbanisme, Géorisques, zonages de l'ANCT, INPN |
| **Projets** | Les coups joués | Marchés, projets aidés, créations d'entreprises, permis | Marchés (DECP), DETR et DSIL, créations d'entreprises | BOAMP, BODACC, Sitadel |
| **Échéances** | L'horloge | Fins de marchés, renouvellements, documents à réviser, appels à projets | Dates des marchés et des conventions | Registre des échéances légales, calendrier électoral |
| **Leviers** | Les ressources | Programmes, zonages qui ouvrent des droits, financements obtenus ailleurs | Petites villes de demain, versement mobilité, aides de l'État | Zonages de l'ANCT, appels à projets |

S'y ajoutent les **repères** : quelques indicateurs sourcés, lus face au département, avec un renvoi vers « Lire le
territoire ». Ce ne sont pas des scores.

Du jeu, l'ergonomie garde quatre qualités :

- la réponse immédiate : survoler un objet l'allume partout ;
- le dénombrement : chaque registre affiche le nombre d'objets du cadre ;
- la progression : un fil d'enquête garde ce qu'on a ouvert ;
- la maîtrise au clavier.

## 6. Les institutions sur la carte

### 6.1 Un système d'emblèmes

- **La forme dit la famille** : État et ses services, région, département, intercommunalité, commune, syndicat,
  établissement public ou opérateur, chambre consulaire, entreprise, association.
- **Le monogramme dit qui** : RÉG, DÉP, CCM, SESAM, CCI…
- **L'anneau dit le rôle** dans la problématique en cours : compétent, délibère, finance, met en œuvre, contrôle. Ce
  sont les cinq rôles des chaînes d'acteurs existantes.
- **Lisible sans la couleur** : forme et monogramme suffisent ; la couleur ne fait que doubler l'information.

### 6.2 Le placement

- **Au siège.** L'adresse vient de l'annuaire de l'administration, puis un géocodage par la Base adresse nationale
  (à faire). Dans la maquette, l'emblème est posé au centre de la commune du siège, et c'est signalé.
- **Avec le territoire.** Une collectivité ou un syndicat montre aussi son périmètre quand on le sélectionne. La
  mosaïque des syndicats devient visible.
- **Hors du cadre.** Les acteurs dont le siège est hors de la carte se rangent au bord, du côté de leur siège, avec la
  ville : la région à Besançon, la préfecture et le département à Dijon.

### 6.3 La fenêtre d'une institution

Une seule fenêtre, la même pour toutes les institutions, en huit rubriques. Chaque ligne porte sa source, sa date et
son lien.

1. **Identité** : nom, nature juridique, photo du siège, emblème.
2. **Prérogatives pour la problématique** : compétence, fondement juridique avec lien vers Légifrance, déclaration au
   registre.
3. **Décisionnaires** : assemblée et exécutif ; fonction, nom, lien vers la Haute Autorité pour la transparence
   (déjà publiés pour les présidents) ; délégations quand une pièce les donne.
4. **Services et contacts** : adresse, téléphone, site, fiche de l'annuaire.
5. **Échéances** : renouvellement de l'assemblée, documents en révision, fins de contrats.
6. **Situation** : dépenses par fonction, marchés passés, projets aidés.
7. **Relations** : membre de, adhère à, contrôle, finance. Un mini-graphe, cliquable.
8. **Sources** : toutes les sources de la fenêtre, avec producteur et date.

### 6.4 Les photos

La décision du 15 novembre limite les photos de personnes aux parlementaires. T demande maintenant des photos des
acteurs et des institutions. Proposition :

- pour les institutions, une photo du siège sous licence libre (Wikimedia Commons, avec l'auteur), par la même chaîne
  que les 779 photos de lieux ;
- pour les personnes, les exécutifs (présidents de région, de département et d'intercommunalité, maires), seulement
  quand un portrait sous licence libre existe ; sinon les initiales.

À trancher (section 12).

## 7. Le moteur d'intrication : quatre croisements, chacun avec sa règle

L'extrait collé par T donne les croisements A, C et D. Je propose B, le croisement temporel.

### A. Le croisement spatial

Les objets d'une problématique qui se rencontrent ou se touchent : une friche en zone inondable, un site à moins de
dix minutes d'un échangeur, un projet dans les abords d'un monument.

- **Règle** : on énonce le fait, avec ses deux sources et la précision des contours.
- **Sans score.**
- **Prérequis** : les géométries (zonages, zones inondables, friches).

### B. Le croisement temporel

Les horloges qui s'alignent : un marché qui arrive à terme l'année où le PLU se révise, un appel à projets ouvert, une
assemblée renouvelée. Aussi les séquences : ce qui doit précéder quoi.

- **Règle** : seulement des dates publiées.

### C. Le croisement fonctionnel : le graphe du territoire

- **Les nœuds** : acteurs, lieux, projets, règles, documents.
- **Les liens** : typés, chacun avec sa source.

| Lien | Source |
|---|---|
| exerce la compétence | registre des groupements (BANATIC) ou la loi |
| est membre de | registre des groupements |
| délibère pour | répertoire des élus |
| finance | aides de l'État, balances comptables, versement mobilité |
| attribue un marché à | données de la commande publique |
| dessert | transports publics |
| contrôle | la loi |
| s'applique à | SCoT, zonages |
| est implanté à | annuaire, SIRENE |

Chaque lien dit sa nature : **déclaré** (un registre), **légal** (la loi), **calculé** (une proximité). Les dépendances
que rien ne documente (« cette entreprise dépend de cette route ») ne sont pas inventées.

« Quelles conséquences ailleurs ? » devient « qui d'autre est concerné ? » : ce sont les voisins dans le graphe. Cela
répond à la question sans prédire d'effet.

### D. Le croisement stratégique devient « à prendre en compte »

Les exemples de l'extrait sont des jugements : contradiction, opportunité de mutualisation, déficit à venir. Chacun
devient une juxtaposition factuelle, écrite par une phrase-modèle (RG30). Le mot qui qualifie reste à l'agent.

| L'extrait de T | Ce que la plateforme écrit |
|---|---|
| Une contradiction entre politiques publiques | « Deux documents s'appliquent ici : le SCoT du Pays de l'Auxois Morvan et le PLU de Montbard. » |
| Une opportunité de mutualisation | « Trois communes voisines ont un marché de restauration scolaire qui arrive à terme la même année. » |
| Un déficit d'équipement à venir | « Effectifs projetés : … Capacité actuelle : … » côte à côte |
| Un cumul de vulnérabilités | « Sur ce secteur se rencontrent : une zone inondable, une friche, les abords d'un monument. » Une liste, pas un indice. |
| Un investissement qui en conditionne d'autres | Les séquences documentées (B) et les liens du graphe (C) |

Chaque rapprochement est une règle d'un registre validé par T, comme les obligations.

- **« Où agir en priorité ? »** L'agent combine lui-même des critères. La carte entoure les territoires qui y
  répondent, en liste alphabétique (version 1).
- **« Avec quels partenaires ? »** C'est le graphe qui répond.

## 8. L'ergonomie, écran par écran

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ Problématique ▾ │ Périmètre : Côte-d'Or › CC du Montbardois │ Échelle ●─●─◉─●─○─○ │ Horizon │
├───────────────┬──────────────────────────────────────────────────┬─────────────────────┤
│ Registres     │  Intercommunalité : quelles dynamiques           │ Situation│Réseau│Fiche│
│ ▣ Terrain  12 │  et complémentarités ?                           │                     │
│ ▣ Acteurs  18 │                                                  │ À prendre en compte │
│ ▣ Règles    6 │        (carte : emblèmes, périmètres, fils)  ◀ Dijon│ par registre,     │
│ ▣ Projets  14 │                                                  │ chaque ligne sourcée│
│ ▣ Échéances 5 │                                                  │                     │
│ ▣ Leviers   4 │                                                  │                     │
│ Légende       │  Fil d'enquête : CC du Montbardois › Région ›…   │                     │
├───────────────┴──────────────────────────────────────────────────┴─────────────────────┤
│ Horloge : 2018 ── projets aidés, marchés, conventions ── aujourd'hui ── échéances ── 2031│
└────────────────────────────────────────────────────────────────────────────────────────┘
```

Dix règles :

1. **Un cadre toujours visible**, en haut, et dans l'adresse.
2. **La carte ne disparaît jamais** : les fiches s'ouvrent à côté, pas par-dessus.
3. **Trois profondeurs**, même grammaire pour tous les objets.
4. **Tout se répond** : survoler une ligne, un objet de la carte ou un nœud du réseau allume les deux autres.
5. **Source et date sur chaque élément** ; un clic mène à la source.
6. **Le fil d'enquête** garde les objets ouverts, permet de revenir en arrière, et s'exporte en note.
7. **Compter avant de montrer.** Chaque registre affiche son nombre d'objets. Zéro se dit « rien de connu dans les
   sources chargées », jamais « rien ».
8. **Dire ce qu'on ne sait pas** : source à charger, couverture partielle d'un registre.
9. **Le clavier** : 1 à 6 pour les registres, E pour l'échelle, Échap pour fermer, L pour les lieux.
10. **La sobriété** : un seul aplat au plus, en toile de fond ; les couleurs vives sont réservées aux rôles des
    acteurs.

Le thème sombre du moodboard s'écarte du système de design « Atlas » (clair, couleur papier). La maquette propose
les deux, avec un bouton de bascule. Le choix revient au projet de conception (section 12).

## 9. Ce que montre la maquette

Une planche : « Accueillir une activité économique », sur la CC du Montbardois. Trois échelles sont actives :
département, intercommunalité et commune (Montbard).

- **Réel** : contours, chaînes d'acteurs, élus, services, employeurs, marchés, projets aidés, friches, risques,
  consommation d'espaces, transports, versement mobilité, Petites villes de demain. Tout est lu dans les fiches
  publiées le 18 novembre, avec leurs sources.
- **Signalé comme à charger** : zonages du PLU, zones inondables, positions des friches et des sièges, photos, échelles
  du secteur et de la parcelle.
- **Pas fait** : le calcul des croisements spatiaux, l'export de la note, la recherche.

La page est générée à partir des fiches publiées et de l'entrepôt : `.venv\Scripts\python
propositions/maquette_carte_tactique.py` (le DuckDB de l'environnement du projet, l'entrepôt étant écrit en
version 2.0). Elle s'ouvre seule, sans serveur.

## 10. Ce qu'il faut charger, par priorité

1. **Géocodage des sièges et des établissements** (Base adresse nationale), et positions de SIRENE, des équipements,
   des écoles et des services. Ce sont les pièces sur le plateau.
2. **Géoportail de l'urbanisme** : zonages des PLU, servitudes d'utilité publique.
3. **Géorisques** : zones inondables et plans de prévention, en géométries.
4. **Zonages de l'ANCT** : France Ruralités Revitalisation, quartiers prioritaires, opérations de revitalisation,
   Petites villes de demain, Action cœur de ville.
5. **Cartofriches** : position et contour des sites.
6. **Registre des échéances légales** : renouvellements, révisions obligatoires. Plus les avis de marché à venir
   (BOAMP).
7. **INPN** : Natura 2000, ZNIEFF. **Atlas des patrimoines** : abords des monuments.
8. **Flux domicile-travail** entre communes (INSEE), **temps de trajet**.
9. **Photos des sièges** (Wikimedia Commons).
10. **Cadastre** (Etalab), pour l'échelle de la parcelle.

## 11. Un défaut trouvé en préparant la maquette

Le registre des groupements (BANATIC) ne déclare pour la CC du Montbardois ni le développement économique ni les zones
d'activité. Dans toute la Côte-d'Or, trois groupements seulement déclarent les zones d'activité. Or la loi confie ces
compétences à toute communauté de communes (article L. 5214-16 du CGCT) et à toute communauté d'agglomération
(article L. 5216-5).

Résultat : la chaîne « Économie et tourisme » de Montbard affiche « aucun groupement ne la déclare ». Pour cette
politique, c'est inexact.

Correction proposée : pour les compétences obligatoires des intercommunalités à fiscalité propre, la chaîne s'appuie
sur la loi quand le registre se tait, comme elle le fait déjà pour la région et la commune. Cette correction est à
faire à part, avec son test.

Corrigé le 18 novembre (`contenus/politiques.yaml`, clé `obligatoire_epci` ; test
`test_competence_obligatoire_non_declaree_portee_de_plein_droit_par_l_intercommunalite`).

## 12. Décisions pour T

1. **Le principe** « la plateforme rapproche, l'agent conclut », et la réécriture des croisements stratégiques en
   juxtapositions factuelles (section 7, D).
2. **Les six registres** comme ossature de la carte, et leurs noms.
3. **La première planche complète** : « Accueillir une activité économique » (ton exemple ; elle traverse tous les
   registres, mais demande le Géoportail de l'urbanisme et Géorisques) ou « Mobilité et desserte » (données presque
   toutes chargées).
4. **Les photos** : sièges des institutions et portraits des exécutifs sous licence libre (section 6.4).
5. **Le thème** : sombre comme le moodboard, ou le système « Atlas » clair, à voir avec le projet de conception.
6. **Le géocodage des sièges** et des établissements : c'est une modification des contrats de quatre sources.
7. **La correction de la chaîne « Économie »** pour les compétences obligatoires (section 11).
8. **La maquette devant des agents** : deux ou trois séances avec une tâche réelle, par exemple préparer une réunion
   sur un projet de zone d'activité à Montbard.

## 13. Ordre de construction proposé

| Lot | Contenu | Prérequis |
|---|---|---|
| A | Registre des problématiques, modèle des objets et des liens, cadre dans l'adresse | Décisions 1 et 2 |
| B | Acteurs sur la carte : emblèmes, périmètres, fenêtre d'institution, réseau | Les chaînes existantes ; géocodage (décision 6) |
| C | L'horloge : échéances et mouvements sur une frise | Registre des échéances |
| D | Les règles : zonages, zones inondables, servitudes | Géoportail de l'urbanisme, Géorisques, ANCT |
| E | Les rapprochements « à prendre en compte » | Un registre de règles validé par T |
| F | Les échelles du secteur et de la parcelle | Carreaux (faits), cadastre, géométries des lots D |

Chaque lot a ses tests et une mesure de réactivité (INP de moins de 200 ms, comme le 15 novembre).

## 14. Ce qui est construit (18 novembre, après les réponses de T)

La carte tactique remplace l'onglet « Carte » des 718 territoires de la Côte-d'Or : 698 communes, 19
intercommunalités et le département. Le portrait reste dessous.

**Les données.** `proto/tactique.py` écrit un fichier par territoire (`tactique/<dossier>/<slug>.json`) à la
publication, d'après `contenus/planches.yaml`. Rien n'est calculé de nouveau : tout est relu dans les fiches, les
chaînes d'acteurs, le fond de carte et l'entrepôt.

**Les registres**, choisis d'après les besoins des agents (`propositions/postes-besoins-fonctions.md`) :

| Registre | Question | Besoin |
|---|---|---|
| Le territoire | Qu'y a-t-il ici ? | Lire vite son territoire |
| Les acteurs | Qui fait quoi ? | Savoir qui est compétent, délibère, finance, contrôle, et qui appeler |
| Les règles | Qu'est-ce qui s'impose ? | Connaître le droit, les documents et les risques |
| Les moyens | Avec quel argent, quels dispositifs ? | Trouver les ressources |
| Les projets | Qu'est-ce qui est engagé ? | Voir les projets aidés et les marchés |
| Le calendrier | Quand ? | Anticiper : mandats, conventions, fins de marchés |

« Terrain », « Leviers » et « Échéances » (section 5) deviennent des mots d'agent plutôt que de jeu. Les repères
chiffrés restent dans les lignes du territoire.

**Les champs reliés.** Chaque élément porte la liste de ce qu'il relie : acteurs, lieux, autres éléments. Les liens
entre éléments, et entre éléments et lieux, sont réciproques. Désigner une pièce, un lieu, une ligne ou une date
allume tout ce qui y est relié, à trois endroits : la carte, le panneau et la frise.

**Les positions** :

- sièges : à l'adresse de l'annuaire de l'administration (S344) ;
- établissements : ceux des personnes morales diffusibles (S347 ; coordonnées ajoutées au contrat, masquées pour
  les entrepreneurs individuels) ;
- groupements : à la mairie de leur commune siège (BANATIC) ;
- gares et arrêts : d'après les horaires publiés (S355) ;
- friches et risques : au centre de la commune, dits « approchés ».

**À l'échelle du département**, les politiques voisines (eau, énergie, urbanisme) ne posent pas leurs pièces : il y
aurait des dizaines de syndicats. Une ligne dit combien d'acteurs y tiennent un rôle ; leurs pièces se posent sur la
carte de chaque intercommunalité.

**L'interface** (`site/src/lib/composants/CarteTactique.svelte`, thème Atlas clair) :

- en tête : la planche et l'échelle (fil département › intercommunalité › commune ; la planche suit d'une échelle à
  l'autre) ;
- à gauche : les registres activables (touches 1 à 6) et la légende ;
- au centre : la carte, avec les pièces (la forme dit la famille, l'anneau le rôle) ;
- à droite : le panneau en trois onglets (Situation, Réseau, Fiche) ;
- en bas : le calendrier.

Une pièce dont le siège sort du cadre se range au bord, avec la ville et la distance. La lecture du survol
s'affiche sur le côté. La molette zoome sans Ctrl, et le zoom règle ce qu'un clic ouvre : l'intercommunalité ou la
commune.

**Les photos de sièges.** Seuls deux sièges ont une photo : un bâtiment protégé photographié se trouve à moins de 60 m
de leur adresse. Les parlementaires attendent toujours la décision 13 ; on montre leurs initiales.

**Reste à faire** :

- le cadre dans l'adresse ;
- les règles cartographiées (lot D) ;
- le registre des échéances légales ;
- le secteur et la parcelle (lot F) ;
- d'autres planches ;
- les séances avec des agents ;
- la mesure de l'INP sur le site construit.
