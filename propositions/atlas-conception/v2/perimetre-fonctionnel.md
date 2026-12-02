# Atlas : ce que l'application produit et propose

Périmètre fonctionnel complet, rédigé le 2 décembre 2026 à ta demande. Il rassemble en un seul document ce que les
versions 1 et 2 de la conception, `ATTENTES.md` et le prototype disent de ce qu'Atlas doit faire. Il ne remplace
aucun de ces documents : il renvoie à chacun pour le détail. Sa dernière partie (section 12) dit ce qui n'est pas
encore bien pensé, avec dix décisions nouvelles (V2-40 à V2-49).

**Rien n'est construit ni modifié par ce document.** Aucun registre, seuil ou règle n'a changé. Tout ce qui n'existe
pas encore est une proposition, à valider par toi.

## 0. Comment lire ce document

**États d'une fonction**, dans tout le document :

| État | Sens |
|---|---|
| **existe** | Construit dans la chaîne ou le site du prototype, et vérifié |
| **maquetté** | Montré dans les maquettes de la version 2 (`v2/maquettes/salle.html`), sur données réelles |
| **proposé** | Décrit dans la conception, rien de construit |
| **à décider** | Attend une décision de toi (code V2 ou décision numérotée d'`ATTENTES.md`) |
| **écarté** | Refusé, avec sa raison |

**Cycles** (référentiel commun) : C0b fondations ; C1 lire et relier ; C2 analyser et garder ; C3 anticiper ; C4
préparer les arbitrages ; C5 suivre. Un cycle donné ici est celui où la fonction apparaît dans l'interface.

**Codes** : ceux de `v2/referentiel-commun.md` (U utilisateurs, P parcours, CA capacités, LE lentilles, DI
dispositions, ES espaces, CH, PU, AT modules), les décisions V2 de `v2/decisions-ordonnees.md`, les sources S et HC
de `v2/inventaire-conservation.md`, les règles RG du prototype (`proto/regles.py`). Un chiffre vient d'un fichier du
dépôt ; ce qui n'est pas vérifié est marqué « à vérifier ».

**Plan** :

1. La promesse
2. Les règles qui gouvernent chaque fonction
3. Le contenu : territoires, questions, objets, relations, données
4. L'interface : espaces, salle, dispositions, contexte
5. Les capacités transversales et les lentilles
6. Les analyses
7. Ce qu'Atlas produit : exports, documents, données ouvertes
8. Anticiper et suivre
9. L'atelier : garder, préparer, déclarer
10. Les parcours qui éprouvent l'ensemble
11. Le périmètre par cycle
12. Ce qui n'est pas encore bien pensé
13. Où trouver le détail

## 1. La promesse

### 1.1 Ce qu'Atlas est

Une **plateforme d'intelligence territoriale nativement géographique** (ta demande du 26 novembre). La carte est le
socle de la navigation, de l'analyse et de la préparation des décisions ; ce n'est pas un observatoire auquel on
ajoute une carte. Trois verbes : **comprendre, anticiper, agir**.

Elle centralise et relie l'information publique pour qu'un agent ou un élu comprenne vite **son** territoire : sa
situation, ses enjeux, **qui peut agir et avec quels moyens**. C'est un outil tactique et analytique, « pas un
dictionnaire qui range des informations » (15 et 16 novembre).

Elle **montre sans conseiller**. Elle donne les faits, leur source, leur certitude et qui est compétent ; elle ne
dit jamais quoi faire, ne classe pas les territoires et ne produit aucun jugement.

### 1.2 Les trois questions et les trois niveaux de lecture

Chaque écran répond à trois questions, dans cet ordre :

1. **Où est l'enjeu ?** La carte et la synthèse.
2. **Pourquoi compte-t-il ?** L'explication : évolution, position parmi les semblables, répartition.
3. **Quelles décisions éclaire-t-il ?** Qui tient la compétence, sur quel fondement, avec quels moyens et quelles
   échéances. Jamais une recommandation.

Chaque réponse se lit à trois niveaux : ① **synthèse** (une phrase, trois chiffres au plus), ② **explication**,
③ **exploration** (méthode, source, millésime, limites). Rien n'est caché au niveau ③ qui change le sens d'un
chiffre.

### 1.3 Pour qui

| Code | Utilisateur | Ce qu'il vient chercher | Étage | Cycle visé |
|---|---|---|---|---|
| U1 | Secrétaire de mairie d'une commune de moins de 3 500 habitants | Tout, seul, sans service d'études : l'essentiel de sa commune et qui tient quoi | Public | C1 |
| U2 | Maire ou adjoint | Le contexte avant une réunion ou un conseil ; se comparer sans être classé | Public, puis atelier | C1 |
| U3 | Directeur général des services | Une vue d'ensemble pour arbitrer et conseiller les élus | Atelier | C1 |
| U4 | Chargé de mission d'une intercommunalité | Diagnostics (habitat, mobilité, développement), dossiers de financement | Atelier | C1 |
| U5 | Analyste d'observatoire ou d'agence d'urbanisme | Des chiffres fiables, comparables, réutilisables, avec leur méthode | Atelier | C1 |
| U6 | Responsable des finances | Le rapport d'orientation budgétaire, la comparaison des comptes | Atelier | C1 |
| U7 | Sous-préfet d'arrondissement | Préparer un rendez-vous dans une commune en deux minutes (H11) | Atelier | C2 |
| U8 | Délégué territorial de l'ANCT et son équipe | Repérer sans classer, suivre les programmes et les projets | Atelier | C2 |
| U9 | Agent d'un service déconcentré (DDT, ARS, rectorat) | Les contraintes d'un lieu, à qui parler | Atelier | C2 |
| U10 | Habitant, association, journaliste, étudiant | Comprendre sa commune | Public | Servi sans être visé |

Le premier public à convaincre est **l'intercommunalité** (U3, U4) : elle touche toutes ses communes (`v2/01-fond.md`,
1.5). En Côte-d'Or, 680 communes sur 698 ont moins de 3 500 habitants, mais elles ne regroupent que 45 % de la
population.

Les cinq besoins clés tirés des dix postes (`propositions/postes-besoins-fonctions.md`) : lire vite son territoire ;
se situer (face aux semblables, dans le temps) ; savoir qui fait quoi et qui contacter ; produire sans repartir de
zéro ; anticiper et rester à jour.

### 1.4 Ce qu'Atlas apporte que personne d'autre n'apporte

D'après la revue de 30 outils (`v2/recherches/positionnement.md`) :

1. **« Qui tient la compétence ici »**, résolu commune par commune, avec le fondement en droit quand le registre ne
   déclare rien.
2. **Le réseau des acteurs**, avec des relations typées, sourcées et graduées par leur certitude.
3. **La comparaison aux semblables**, avec une méthode publiée et relue, sans classement.

Les actifs difficiles à reproduire sont le temps humain qualifié : contrats de sources, règles relues par un
juriste, graphe documenté, méthode de comparaison validée, versions archivées, confiance d'un porteur
(`v2/defendabilite.md`). L'interface, elle, se refait vite.

### 1.5 Ce qu'Atlas n'est pas : les refus

| Atlas ne fait pas | Pourquoi | Source |
|---|---|---|
| D'intelligence artificielle dans le produit (texte généré, classement appris, résumé automatique) | Les phrases viennent de modèles écrits (RG30) ; chaque méthode s'explique | INV1 ; ta demande du 26 novembre |
| De fonction étrangère à la compréhension du territoire (rendez-vous, messagerie, gestion de demandes, agenda) | Atlas n'est pas un outil de gestion | INV2 ; 14 novembre |
| De reporting institutionnel ni de document « prêt à voter » | Un kit rassemble des données sourcées ; la collectivité écrit son document | INV3 |
| De classement public des territoires, ni de palmarès | On situe sans classer | RG20 |
| De score composite (risque, attractivité, vulnérabilité, performance) | Un score cache ses poids ; seul l'utilisateur peut assembler des critères, poids visibles, dans un dossier | v1, 05 (5.4) |
| De recommandation ni de « partenaire potentiel » | Ce serait un conseil et une inférence | v2, réponses aux lacunes (3.2) |
| De projection climatique | Renvoi vers Climadiag Commune (Météo-France) | INV5 ; 15 novembre |
| De projection démographique communale | L'INSEE ne projette qu'au département ; aucune méthode locale validée | v1, 06 (6.3) |
| D'inférence sur les personnes (influence, proximité, réseau personnel, « dépend de ») | Deux élus d'un même conseil sont reliés par ce conseil, rien de plus | v1, 02 (2.4) ; v2, 3.1 |
| De données personnelles au-delà des rôles publics | Pour un élu : nom, fonction, mandat ; aucun entrepreneur individuel nommé | RG31 ; v1, 02 (2.6) |
| De mise en avant des communes voisines | Chaque lieu a ses spécificités | INV6 ; 15 et 17 novembre |
| De lieu placé sans coordonnées sûres | Un point douteux trompe | INV7 ; 15 novembre |
| De tableau de bord en tuiles d'indicateurs | Mosaïque générique, qui pousse au classement | v1, 05 (5.5) ; V2-06 |
| De SIG de production, de lecteur de PLU, de fond de carte propre | D'autres outils le font mieux ; Atlas consomme ceux de l'IGN | v2, 01-fond (1.2) |
| De catalogue d'indicateurs | Peu d'indicateurs, choisis par question, avec une lecture rédigée | v2, 01-fond (1.2) |
| De reprise de contenus sans droit (mon-maire.fr, photos d'élus locaux, logos déposés) | Droits d'auteur et des marques | Décisions 28 et 51 |

## 2. Les règles qui gouvernent chaque fonction

Une fonction qui enfreint l'une de ces règles n'est pas terminée (`v2/developpement-avec-claude.md`, section 2).

### 2.1 Sur les données

- **Aucune valeur devinée ni fictive.** Une mesure non vérifiée est « pas encore disponible », avec sa raison en clair.
- **Sept états d'une valeur** (RG17) : valeur, zéro, secret, non diffusé à cette échelle, hors du champ, pas encore
  disponible, sans objet. **Un zéro n'est jamais un secret** ; le secret du producteur est repris tel quel (RG42).
  Sur la carte : traits pour ce qui existe sans être publié, points pour l'absence de valeur ici (à valider par toi,
  `v2/specification-elements.md`, 1.6).
- **Petits effectifs** : dénominateur sous 20, non publié ; fiabilité en trois mots, « Fiable », « À interpréter avec
  prudence », « Indicatif » (RG16, RG22, RG41). Les seuils sont tes décisions.
- **Géographie du 1er janvier 2026** : les anciens codes sont rattachés par la table de passage (36 961 codes, dont
  1 992 anciens codes) ; une valeur n'est jamais « descendue » à une échelle plus fine que la sienne.
- **Une intercommunalité** est recalculée à partir de ses communes : somme, ou rapport des sommes pour un taux (RG10) ;
  on ne fait jamais la moyenne de taux.
- **Toutes les sources évoquées sont conservées** (26 novembre) : une source impossible à intégrer est dite, avec sa
  raison.

### 2.2 Sur ce qui est affiché

- **Les données et les personnes du niveau affiché** (INV4) : sur une commune, ses chiffres, ses élus, ses
  équipements ; les autres niveaux n'y apparaissent que par leurs liens, schématisés. Ainsi, une commune montre ses
  délégués au conseil communautaire, pas les élus de la métropole ; les sénateurs n'apparaissent que sur la page du
  département (17 novembre).
- **Aucune comparaison entre territoires peu comparables** : la comparaison par défaut est celle des semblables
  (groupes de 30, H4), jamais le premier venu.
- **La nature de chaque énoncé est marquée** (v1, 05, 5.4) : fait observé (sans marque), indicateur calculé (« ? »
  vers le calcul), relation documentée (● registre, § droit, ◐ déclaré), relation calculée (≈ déduit), association
  statistique (« va avec », jamais « explique »), estimation (fourchette), projection ou simulation (hypothèses
  dites), hypothèse (signée, dans un dossier seulement), jugement de valeur (jamais produit par Atlas).
- **La provenance se lit d'un coup d'œil** : six marques typographiques (statistique publique, donnée
  administrative, déclaration, document local, contribution libre, règle de droit ; `contenus/provenances.yaml`).
- **Transparence** : chaque chiffre a un « ? » qui donne la source, le millésime, la méthode et l'état.
- **Nuances politiques** : celle attribuée par le ministère de l'Intérieur, avec son libellé officiel, en couleur ;
  jamais croisées avec d'autres données ni utilisées pour comparer (V2-09 pour la suite).
- **Photos de personnes** : les parlementaires seulement, si la licence le permet (décision 13) ; des initiales pour
  les élus locaux. Blasons des communes sous licence libre, avec l'auteur (décision 51) ; ni logo ni bloc-marque.
  Les comptes officiels des élus sur les réseaux sociaux, que tu as demandés le 15 novembre, ne sont pas repris :
  à décider (décision 13, source HC119).

### 2.3 Sur la carte et l'interface

- Les vrais découpages territoriaux ; des aplats, jamais de ronds pour un taux ; **une seule couche en aplat**, au
  plus une couche de symboles, des calques de périmètre (« dense mais ordonné », décision 43).
- La lecture du survol sur le côté, jamais sous la souris ; la molette zoome sans Ctrl ; la carte hiérarchique fait
  passer d'un niveau à l'autre ; pas de défilement de la page sur l'écran de la carte (décision 46).
- **La couleur n'est jamais seule** : hachures, symboles de certitude, bornes écrites. Une famille de lieux, une
  couleur et un pictogramme ; les couleurs de famille sont réservées aux lieux, celles des palettes aux données.
- **Pas de double-clic, pas de geste sans équivalent visible, le survol n'est jamais nécessaire** (v2, 02-design, 2.6).
- **Accessibilité** : RGAA 4.1 quel que soit le porteur ; chaque carte a son tableau équivalent ; audit externe avant
  l'ouverture.
- **Sobriété** (RGESN) : rien ne se charge avant d'être demandé. Budgets de performance du prototype : LCP 2,5 s au
  plus, INP 200 ms au plus, CLS 0,1 au plus sur mobile (H2).
- **Le système de design Atlas** (`site/src/lib/atlas.css`) reste la référence ; il ne se modifie qu'avec le projet
  de conception. Si le porteur est l'État ou l'un de ses opérateurs, le DSFR s'impose (V2-07).

### 2.4 Sur le compte

**Seul ce qui garde des données demande un compte** (arbitrage A1) : un dossier, une pièce, une déclaration, une
préférence enregistrée. Lire, chercher, comparer, analyser, exporter et signaler une erreur se font sans compte.
L'état « permission » ne mène jamais à un refus sec : il dit pourquoi et ce qu'on peut faire sans compte.

## 3. Le contenu : territoires, questions, objets, relations, données

### 3.1 Les territoires et les échelles

**Couverture aujourd'hui.** Le référentiel est national : 34 969 codes de communes (dont 94 dans les collectivités
d'outre-mer) et 1 255 groupements. Les valeurs, les contours et les fiches sont publiés pour la **Côte-d'Or** : 698
communes, 19 intercommunalités, 1 département, soit 718 territoires. La décision D9 de la version 1 dit « construire
national, publier département par département » ; le calendrier de l'échelle nationale n'est pas cohérent entre les
documents (section 12, V2-44).

**Le zoom sémantique** : changer d'échelle change ce qu'on voit, pas seulement la taille (v1, 04, 4.4).

| Échelle | Objets montrés | Ce qu'on y lit | Ce qu'on y fait | État |
|---|---|---|---|---|
| France, région | Régions, départements | Agrégats, parts | Situer le département | Région : « pas encore disponible » dans le fil d'Ariane ; valeurs régionales au C2 (v2, réponses, section 6) |
| Département | Intercommunalités et communes en aplat ; grands équipements | Taux et densités par commune | Comparer, repérer les écarts | existe (Côte-d'Or) |
| Intercommunalité | Communes ; syndicats et périmètres fonctionnels en calques | Valeurs ; comptes du groupement (S369) | Qui exerce quoi, mutualisation | existe |
| Commune | Valeurs ; IRIS (villes découpées) ou carreaux de 200 m ; équipements ; zonages | Valeurs communales ; infracommunal | Diagnostic, populations concernées | Valeurs : existe ; IRIS et carreaux : chargés (C1 dans la salle) ; zonages : à charger (C2) |
| Quartier, IRIS | Carreaux, équipements, arrêts, plan | Valeurs IRIS | Desserte, accessibilité | proposé (C1) |
| Rue, parcelle, bâtiment | Plan BD TOPO (routes numérotées, rues nommées, voies ferrées, rivières, zones d'activité), bâti, parcelles, zones du PLU | **Aucun indicateur statistique** (secret, sens) | Contraintes d'un projet (P7) | Plan : existe (sous la commune, décision 45) ; cadastre et urbanisme : à charger ; bâtiments en volume : plus tard |
| Équipement | L'objet et sa zone de desserte | Population desservie, distance | Implantation (P1) | proposé (C2) |

**Les périmètres qui ne s'emboîtent pas** (syndicats, aires d'attraction des villes, bassins de vie, zones d'emploi,
circonscriptions) sont des **calques de périmètre**. Chacun peut devenir le lieu de travail, avec sa règle
d'agrégation. **Les géographies à façon** (sélection de communes ou d'IRIS, ou tracé) deviennent des territoires
nommés, gardés dans un dossier (C2).

### 3.2 Les sept thèmes et les 27 questions

Une **question** est l'entrée de l'utilisateur. Elle choisit la couche de la carte, les lieux posés (rangés par
rôle), la politique publique lue et les phrases du panneau. C'est un contenu (`contenus/sous-themes.yaml`), pas du
code : en ajouter une ne demande pas de développement. Les 27 questions existent et sont publiées (décision 45).

| Question | Nom | Ce qu'elle demande | Politique lue | Lieux posés (rôles) |
|---|---|---|---|---|
| `population/evolution` | La population évolue-t-elle ? | Augmente-t-elle ou diminue-t-elle, par les naissances ou par les arrivées ? | Urbanisme, habitat | Mairie et intercommunalité (décident de l'urbanisme et de l'habitat) |
| `population/arrivees` | Qui arrive, et d'où ? | Combien vivaient ailleurs un an plus tôt, et d'où viennent-ils ? | Habitat, urbanisme | Mairie, intercommunalité ; CAF, CROUS, France services |
| `population/ages` | Quels âges, quels besoins ? | Combien d'enfants et de personnes âgées, et qui les accueille ? | Social | Crèches et hébergements pour personnes âgées (SIRENE) ; PMI, maison de l'autonomie |
| `population/menages` | Comment vivent les ménages ? | Seuls, en couple, en famille monoparentale ? | Social, habitat | CAF, CCAS, maisons départementales des solidarités |
| `cohesion/revenus` | Où sont les revenus modestes ? | Quels revenus, quelle pauvreté, qui aide les ménages en difficulté ? | Social | CAF, CCAS, CPAM, MSA ; Banque de France, points conseil budget, France services |
| `cohesion/formation` | Les habitants sont-ils formés ? | Quel diplôme, combien d'élèves, où se former ? | Éducation | Collèges, lycées, universités ; CIO, mission locale, GRETA, AFPA |
| `cohesion/droit` | Où trouver de l'aide, où s'engager ? | Le tissu associatif, l'accès au droit | aucune | Maisons de justice et du droit, points justice, aide aux victimes |
| `economie/emploi` | Qui fait l'emploi ? | Combien d'emplois, quels secteurs, quels grands employeurs ? | Économie | Établissements par tranche d'effectif (SIRENE) ; zones d'activité ; France Travail, DDETS |
| `economie/navettes` | Qui vient y travailler ? | Travaille-t-on sur place, combien viennent d'ailleurs ? | Mobilité | Gares ; grands établissements |
| `economie/entreprises` | Les entreprises se renouvellent-elles ? | Créations, et qui accompagne les entreprises | Économie | Chambres consulaires ; intercommunalité, région ; services fiscaux, Banque de France |
| `economie/agriculture` | Que produit la terre ? | Place de l'agriculture, productions, accompagnement | Économie | Exploitations et industries agroalimentaires ; chambre d'agriculture, SAFER, DRAAF |
| `environnement/foncier` | Combien d'espace consomme-t-on ? | Espaces naturels, agricoles et forestiers devenus bâtis | Urbanisme | Intercommunalité, SAFER, DREAL ; carrières |
| `environnement/risques` | À quels risques est-on exposé ? | Catastrophes naturelles reconnues, qui protège et secourt | Rivières (GEMAPI) | Casernes de pompiers ; services de l'État des risques |
| `environnement/eau` | D'où vient l'eau, où vont les déchets ? | Captage, potabilisation, épuration, déchets | Eau, déchets | Stations de pompage et d'épuration ; déchèteries |
| `environnement/energie` | Où en est la transition énergétique ? | Consommation des logements, production locale | Énergie | Producteurs d'énergie ; ADEME, France Rénov' |
| `environnement/patrimoine` | Quel patrimoine protéger ? | Monuments protégés, paysages, qui veille | aucune | Monuments, musées de France ; architecte des Bâtiments de France, CAUE |
| `logement/parc` | Le parc est-il occupé ? | Vacance, résidences secondaires | Habitat | ANAH, France Rénov' |
| `logement/acces` | Se loger selon ses moyens ? | Logements sociaux, prix, qui loge les ménages modestes | Habitat | Bailleurs sociaux ; CAF, CROUS |
| `logement/energie` | Les logements sont-ils économes ? | Passoires thermiques, chauffages, aides à rénover | Habitat, énergie | ADEME, CAUE, France Rénov', ANAH |
| `logement/construction` | Construit-on ? | Logements commencés, prix pour les sols naturels | Urbanisme, habitat | Intercommunalité, CAUE, DREAL |
| `services/soins` | Se soigner près de chez soi ? | Accès aux médecins, hôpitaux | Social | Hôpitaux ; ARS, CPAM |
| `services/deplacements` | Se déplacer sans voiture ? | Ménages sans voiture, transports publics | Mobilité | Gares ; transporteurs de voyageurs |
| `services/proximite` | Les services du quotidien sont-ils proches ? | Équipements, guichets publics, fibre | Numérique | France services, points d'accueil numérique ; bureaux de poste |
| `institutions/finances` | Quelles marges financières ? | Épargne, durée de désendettement | aucune | Comptables publics |
| `institutions/fiscalite` | Quels impôts locaux ? | Taux votés par la commune et l'intercommunalité | aucune | Mairie, intercommunalité (votent les taux) ; services fiscaux |
| `institutions/democratie` | Qui gouverne ? | Qui siège, quelle participation, quelles collectivités s'emboîtent | aucune | Mairie, intercommunalité, département, région |
| `institutions/etat` | Que fait l'État ici ? | Services de l'État, subventions d'investissement reçues | aucune | Préfecture, sous-préfecture ; juridictions |

Le détail (couches, indicateurs, sources de chaque question) est dans `v2/carte-imbrication.md`, 2.4.

**Ce que la carte peut montrer au-delà des questions.** La chaîne publie 158 couches et 24 séries. 70 couches et 18
séries servent une question ; **88 couches n'en servent aucune** (âges détaillés, familles, catégories sociales,
diplômes, logement, déplacements, équipements…). Elles servent aujourd'hui « Lire le territoire » ; leur entrée dans
la salle est à décider avant le retrait de l'ancienne carte (V2-32). Seules 12 des 70 couches des questions ont une
phrase de lecture propre ; les autres n'ont qu'une phrase générique (contenu à écrire, inventaire EA15).

**Où se trouvent tes demandes sur la société.** La sociologie neutre du territoire (« qui vit ici » : âges,
ménages, catégories sociales, diplômes, revenus) se lit dans les questions de la population et de la cohésion, et
dans les 88 couches de répartition. La délinquance enregistrée (S112) est dans `cohesion/droit`, avec des flèches
neutres de hausse ou de baisse et l'écart en nombre. Les passoires thermiques sont dans `logement/energie` ;
l'agriculture dans `economie/agriculture` ; le climat renvoie vers Climadiag Commune. Les nuances politiques sont
traitées par la règle de 2.2.

### 3.3 Les objets

Cinq familles, un **contrat commun** à tous les objets : identifiant stable préfixé par son registre (`insee:21425`,
`siren:…`, `atlas:…`), type, libellé, période de validité, géométrie ou rattachement avec sa précision, provenance,
degré de certitude (v1, 02, 2.1). Une famille qui respecte ce contrat hérite de la carte, de la fiche, de la
recherche, de l'export et de la provenance. Ce contrat n'est pas encore construit (T0b-09, T0b-10 ; V2-33).

| Famille | Objet | Ce qu'Atlas en montre | Sources principales | Cycle, état |
|---|---|---|---|---|
| Espace | **Territoire** | Contour, rattachements, valeurs, fiche | COG, contours, BANATIC, IRIS, carreaux | existe (Côte-d'Or) |
| | **Équipement** | Lieu qui rend un service : école, établissement de santé, mairie, monument | Écoles, monuments, musées (points) ; BPE (comptes) ; BPE géolocalisée et FINESS à charger | en partie ; C2 pour les points |
| | **Infrastructure** | Routes, voies ferrées, lignes et arrêts de transport | BD TOPO, horaires GTFS, haut débit | existe |
| | **Service** | Prestation au public, distincte du bâtiment : France services, permanences | Annuaire de l'administration, France services | existe |
| | **Zonage** | Surface où s'applique une règle : PLU, plan de prévention, périmètre de monument | Géorisques, Géoportail de l'urbanisme (à charger) | C2 (à charger) |
| Mesure | **Indicateur** | Définition, formule, unité, échelles valides, règles | Registre des indicateurs | existe ; règles d'agrégation et de comparabilité à ajouter (V2-38) |
| | **Valeur** | Une mesure sur un territoire et une période, avec son état et sa fiabilité | Table `valeurs` (1,56 million de lignes) | existe |
| Institutions | **Institution** | Collectivité, groupement, service de l'État, établissement, association, entreprise | SIRENE, BANATIC, annuaire, associations | existe en partie |
| | **Personne** (rôle public seulement) | Élu, parlementaire : nom, fonction, mandat | Répertoire national des élus, élections, HATVP | existe |
| | **Mandat** | Lien daté personne, institution, fonction | Répertoire national des élus | début publié ; fin et validité à ajouter (C0b, table bitemporelle) |
| | **Compétence** | Domaine d'action, libellé BANATIC, article de loi | BANATIC, CGCT | existe (11 politiques, 146 porteurs) |
| Droit | **Réglementation** | Article de loi, version datée | Légifrance (accès à obtenir) | C3 |
| | **Dispositif** | Règle sous condition : obligation, aide, seuil | Brouillon du registre des obligations (43 obligations, 11 vérifiées) | C3, après ta décision 5 |
| | **Document stratégique** | PLU, SCoT, PLH, PCAET, contrats : porteur, état, dates | Géoportail de l'urbanisme (à charger) | C2 |
| Action | **Politique publique** | Catalogue fermé de 11 politiques, reliées à leurs compétences, fonctions comptables, activités | `contenus/politiques.yaml` | existe ; à valider par toi |
| | **Projet** | Opération identifiée : porteur, montant, financeurs, calendrier | DETR et DSIL, marchés publics ; Fonds vert, fonds européens, BOAMP à charger | relations au C1, fiche au C2 |
| | **Financement** | Un flux : qui verse quoi à qui, à quel titre | Comptes OFGL, balances DGFiP, fiscalité, versement mobilité ; dotations bloquées | données chargées ; lentille au C3 |
| | **Décision** | Acte daté : délibération, arrêté | Rarement publiées (format SCDL) ; pièces locales | C4 |
| | **Événement** | Fait daté et sourcé : millésime, marché attribué, procédure collective, arrêté, élection | Plusieurs sources chargées | C3 (journal) ; voir V2-43 |
| | **Scénario** | Hypothèses de l'utilisateur, méthode, résultats, auteur | Atelier | C4 |
| Ajoutés | **Dossier** | Conteneur de travail : sélections, extraits sourcés, notes, scénarios, documents | Atelier | C2 |
| | **Géographie à façon** | Sélection devenue territoire | Atelier | C2 |

**Trois natures de jugement, jamais confondues** (v1, 02, 2.3) : une **contrainte** est un fait documenté (une zone
rouge) ; un **signal** est le résultat d'une règle publiée et validée par toi ; un **enjeu** ou une **opportunité**
est un jugement, signé par une personne dans un dossier, jamais publié par Atlas.

### 3.4 Les relations

Une seule table relie tous les objets. Chaque relation dit : de, type, vers, territoire, début, fin, source, preuve
(article, acte, ligne de fichier), règle, nature, certitude, version de publication, et la date où Atlas l'a apprise
(`vu_le`). Elle a deux dates : quand le fait est vrai, et quand Atlas l'a su. Une compétence transférée clôt une
relation et en ouvre une autre ; on ne remplace jamais une relation, on la date.

**Cinq degrés de certitude**, montrés sur chaque relation : ● inscrite dans un registre public, § prévue par la loi,
◐ déclarée (par l'organisme lui-même ; « déclaré dans l'atelier » pour une contribution, V2-31), ≈ déduite par une
règle, ? incertaine (sens à trancher : V2-27). Une déclaration ne monte jamais au-dessus d'un registre ; si les deux
se contredisent, Atlas montre les deux, avec leurs sources.

**Les types permis** (table fermée, v2, réponses aux lacunes, 3.1) :

| Famille | Types existants | Types proposés |
|---|---|---|
| Gouvernance | est membre de ; préside ; rend compte à | — |
| Compétence | exerce une compétence pour ; exerce ses compétences propres sur | — |
| Hiérarchie | peut déléguer à | — |
| Contrôle | contrôle la légalité de ; contrôle les comptes de ; tient les comptes de | — |
| Argent | a subventionné des projets de ; perçoit une ressource sur | finance (un projet) |
| Contrat | exploite un réseau pour | — |
| Présence | a un service ou un établissement sur | — |
| Flux | — | va travailler à ; va étudier à ; est dans l'aire de |
| Projet | — | porte (un projet) |
| Document | — | s'applique à (un territoire) |

Les sept familles existantes sont celles de la fenêtre Acteurs (`contenus/reseau.yaml`) ; elles remplacent la
typologie en six rôles (« compétent, décide, met en œuvre, finance, contrôle, cherche à peser ») que tu as jugée
faible le 17 novembre (V2-17, différée).

**Refusés** : « dépend de », « est associé à », « partenaire potentiel », toute relation d'influence ou de proximité.
Une relation doit dire ce qu'elle affirme. **Il manque des types** pour des relations qu'Atlas montre déjà ou
prévoit (titulaire d'un marché, délégation de service public, zonage qui s'applique à un territoire, service de
l'État qui relève d'un autre) : section 12, V2-41.

**Les représentations du réseau** (v1, 02, 2.6) : fiche d'institution ; fiche de personne (mandats datés, aucune
biographie) ; carte des compétences (lentille) ; matrice des responsabilités (politique × qui exerce, délibère,
finance, contrôle) ; organigramme par échelon (État, région, département, intercommunalités, communes, services,
terrain ; sans tutelle entre collectivités) ; graphe de 25 nœuds visibles au plus ; chronologie ; circuits de
décision tirés des articles de loi (délibération, budget, transfert de compétence, PLU, délégation de service public,
DETR), à faire relire par un juriste avant publication.

### 3.5 Les politiques publiques et les compétences

Onze politiques, chacune avec sa compétence pivot, celle qui colore la carte des porteurs :

| Politique | Compétence pivot |
|---|---|
| Mobilité et transports | Autorité organisatrice de la mobilité |
| Eau et assainissement | Service public de l'eau potable |
| Déchets ménagers | Collecte des déchets ménagers |
| Rivières et inondations (GEMAPI) | Gestion des milieux aquatiques |
| Urbanisme et foncier | Plan local d'urbanisme |
| Habitat et logement | Programme local de l'habitat |
| Économie et tourisme | Développement économique |
| Petite enfance, social et santé | Action sociale intercommunale |
| Énergie et climat | Plan climat-air-énergie |
| Écoles, culture et sport | Écoles maternelles et élémentaires |
| Numérique | Réseau d'initiative publique |

**Qui tient la compétence** se résout commune par commune : le registre BANATIC quand un groupement la déclare, la
loi à défaut, « plusieurs structures » quand le registre en nomme plusieurs (cas de l'eau à Montbard), et « aucune
structure ne la déclare ici dans le registre » quand rien n'est déclaré (cas de l'habitat à Montbard).

Six questions ne renvoient à aucune politique : `cohesion/droit`, `environnement/patrimoine` et les quatre questions
des institutions. La fiscalité a pourtant un rôle « votent les taux » : à trancher (section 12).

### 3.6 Les données

- **104 sources sous contrat**, chargées et vérifiées : colonnes, secret, licence, millésime
  (`contrats/sources.yaml`). Elles couvrent :
  - le référentiel (code géographique, contours, groupements et compétences, IRIS, carreaux de 200 m, aires
    d'attraction) ;
  - la population (recensement, état civil, migrations, projections du département jusqu'en 2070) ;
  - les revenus et la cohésion (Filosofi, CAF, France Travail, associations) ;
  - l'économie (Urssaf, Flores, SIRENE avec ses dates d'ouverture et de fermeture, procédures collectives) ;
  - le logement (recensement, vacance, logement social, DPE, construction, prix) ;
  - l'environnement (consommation d'espaces, friches, occupation du sol, risques, énergie, agriculture, monuments) ;
  - les services (équipements comptés, accès aux médecins, France services, fibre, transports publics) ;
  - les institutions (élus, élections, annuaire de l'administration, HATVP, comptes des communes, des groupements et
    du département, balances par fonction, taux votés, versement mobilité, subventions de l'État, marchés publics).
- **126 sources hors contrat** (HC01 à HC126), à charger ou évoquées, chacune avec sa place et son cycle
  (`v2/inventaire-conservation.md`, section 2). Les premières attendues : adresses (BAN), bassins de vie et zones
  d'emploi (C1) ; équipements géolocalisés (BPE) et établissements sanitaires et sociaux (FINESS), zonages des
  risques et de l'urbanisme (C2) ; Légifrance (C3) ; pièces locales (C4).
- **Les 40 sources de priorité 1** de la note des sources : six fiches prêtes mais bloquées (carte des loyers,
  dotations, professionnels de santé, MaPrimeRénov', demande de logement social, bases d'imposition), et 33 sans
  fiche. Elles se chargent en parallèle du reste, une par tâche.
- **Tes trois chantiers du 15 novembre** :
  - la presse locale, « ce qui se dit » : rien de construit ; titres et liens au C1 si tu le décides (V2-08) ;
  - les projets et investissements : marchés notifiés et aides DETR et DSIL chargés ; avis de marché à venir (BOAMP),
    Fonds vert et fonds européens à charger ;
  - la vie des entreprises : créations et fermetures, sphères de l'économie, procédures collectives chargées
    (décisions 60 et 61).
- **Ce qui n'existe pas en données ouvertes**, et qu'Atlas dit au lieu de l'estimer : la part des micro-entreprises
  par commune ; la nuance politique des communes de moins de 3 500 habitants environ ; les délégations des adjoints ;
  la plupart des délibérations ; les circuits réels de décision ; la fréquentation des lignes ; la capacité réelle
  de nombreux équipements ; les déplacements tous motifs par commune (à vérifier).

## 4. L'interface : espaces, salle, dispositions, contexte

### 4.1 Deux étages, trois espaces

| Étage | Compte | Ce qu'on y fait |
|---|---|---|
| **Étage public** | Aucun | Toute la lecture et l'analyse à la demande ; tous les exports ; signaler une erreur |
| **Atelier** | Compte ProConnect (C2) | Garder, partager, préparer, déclarer pour sa collectivité ; plus tard, données internes (C4) |

| Espace | Ce qu'on y fait | Remplace |
|---|---|---|
| **La salle** | Tout le travail sur le territoire : carte, questions, objets, analyse, comparaison, acteurs | L'onglet Carte (salle des cartes), « Lire le territoire », « Comparer » |
| **Mes dossiers** | Retrouver, partager, reprendre un travail ; produire un document (compte) | L'espace « Produire » (voir V2-40) |
| **Sources et méthode** | Référentiels, sources, indicateurs, méthodes, contrôles, versions, glossaire | La page existante |

Plus tard, un quatrième espace : **Administration** (organisation, membres, droits, pièces internes), avec les données
internes (C4).

Les sept espaces de tes documents ne deviennent pas sept portes : Explorer, Analyser, Comprendre les compétences et
Décider deviennent des dispositions et une lentille de la salle ; Mes travaux devient Mes dossiers, avec l'épingle
partout ; Référentiels devient Sources et méthode ; Piloter attend des données internes (C5).

### 4.2 La salle

**La charpente ne bouge jamais** : le bandeau de contexte en haut, le rail des questions à gauche, la carte au
centre, le panneau à droite, le temps en bas. Seuls le panneau et ce qui est mis en avant changent selon la tâche.
Sur tablette, le rail se replie en icônes et le panneau passe par-dessus la carte ; sur téléphone, la carte en haut,
le panneau en feuille qui se tire du bas (trois hauteurs), les questions en liste. Aucune largeur ne fait défiler la
page (vérifié à 1 440, 1 000 et 375 px sur la maquette).

**Les 21 zones de l'écran** (`v2/specification-elements.md`, sections 2 et 3, avec données, cinq états, gestes,
liens, accessibilité et test pour chacune) :

| Zone | Ce qu'elle produit pour l'utilisateur | Cycle, état |
|---|---|---|
| `contexte` | Le bandeau : lieu, période, « comparé à », disposition ; tout ce qui est en vigueur se voit | C0b ; maquetté |
| `ariane` | Le fil du lieu principal (Côte-d'Or › intercommunalité › commune) pour remonter d'un niveau | existe ; maquetté |
| `recherche` | Lieux, institutions, questions, indicateurs ; plus tard adresses, équipements, élus (Ctrl K) | C1 ; en partie |
| `dispositions` | La tâche en cours : Explorer, Diagnostiquer et comparer, Acteurs, Préparer | C0b à C2 ; maquetté |
| `garder` | Épingler la vue dans un dossier, avec la version des données | C2 (compte) ; maquetté en permission |
| `exporter` | Carte PNG, tableau CSV, lien ; puis Word et diaporama | C1 ; maquetté (PNG, CSV, lien) |
| `questions` | Le rail : 7 thèmes, 27 questions, couches de la question | existe ; maquetté |
| `lentilles` | Compétences (C1), Finances (C3), Risques (C3) | C1 à C3 ; Compétences maquettée |
| `carte` | Une couche en aplat, au plus une couche de symboles, des calques de périmètre ; les lieux de la question | C0b (MapLibre à parité) ; maquetté |
| `legende` | Classes et bornes, motifs des états, source et période toujours visibles ; une classe s'allume d'un clic | C0b ; maquetté |
| `survol` | La lecture du territoire visé, sur le côté : nom, valeur, état, fiabilité | existe ; maquetté |
| `synthese` | Niveau ① : en-tête du lieu, la réponse en une phrase, trois chiffres (lieu, intercommunalité, département), nature et source | existe ; maquetté |
| `explication` | Niveau ② : position parmi les semblables, évolution, répartition, graphique compact | existe ; maquetté |
| `exploration` | Niveau ③ : méthode, source, millésime, limites, autres couches (le « ? ») | existe ; maquetté |
| `decisions` | « Où ? Pourquoi ? Quelles décisions ? » et « qui tient quoi » pour la politique de la question | existe ; maquetté |
| `repartition` | Où se situe la commune dans la distribution ; cliquer une barre allume ses communes | C1 ; maquetté |
| `tableau` | Les territoires comparés, dans l'ordre choisi par l'utilisateur, sans rang | C1 ; maquetté |
| `serie` | La série dans le temps du lieu, avec ses repères | existe ; maquetté |
| `institution` | La fiche d'institution : ce qu'elle exerce, ses relations, chacune avec source et certitude | C1 ; maquettée (CC du Montbardois, 81 relations) |
| `frise` | Le temps : millésimes, séries, plus tard projets et échéances | C1 ou C2 (V2-34) ; maquetté |
| `feuille` | Le panneau au téléphone | existe ; maquetté |

**Les fonctions sans zone propre** : le moteur de contexte et l'adresse ; « Voir en tableau » ; la comparaison ; la
sélection multiple ; les lieux de la question ; les dialogues ; les annonces aux lecteurs d'écran ; la première
utilisation (`v2/specification-elements.md`, section 4).

**Ce qui existe dans le site et n'a pas de zone dans la salle** : le bandeau des sept jauges de situation (décision
46) et les contacts des institutions (mairie, adresse, téléphone, horaires de l'annuaire). Section 12, V2-42 et V2-45.

### 4.3 Les quatre dispositions

| Disposition | Compte | La carte montre | Le panneau montre | Sortie |
|---|---|---|---|---|
| **Explorer** (par défaut) | Non | La couche de la question, dominante | Synthèse, explication courte, trois questions | Carte PNG, lien |
| **Diagnostiquer et comparer** | Non | La couche ; classes allumables | Répartition reliée aux classes, tableau des comparés sans rang, série | Tableau CSV ; extrait Word (C1 fin) |
| **Acteurs** | Non | Qui tient la politique choisie (porteurs colorés) | Fiche d'institution ou « qui tient quoi » dans la commune ; plus tard les liens et les circuits | Matrice des responsabilités (C1) |
| **Préparer** | Oui | Le lieu et ses contraintes | Options, critères et poids de l'utilisateur, pièces | Note de décision (C2, puis C4) |

Avant le C2, Préparer montre l'état « permission » : ce que garder permet, pourquoi il faut un compte, ce qu'on fait
sans (copier le lien, exporter). La version 1 proposait sept dispositions : Comparer rejoint Diagnostiquer, Finances
devient une lentille, Suivre attend des données internes.

### 4.4 Le contexte partagé

Un seul état, lu par toutes les vues ; aucune vue ne l'écrit directement : elle émet une intention (« sélectionner
21425 », « période 2019 »), le contexte l'applique, puis tout se recalcule (v1, 04, 4.6). Le survol est hors de cet
état. Une requête dépassée par un nouveau choix est annulée. Les états incompatibles sont dits, jamais masqués (« cet
indicateur n'existe pas à l'IRIS »).

| Élément | Dans l'adresse | Gardé dans un dossier |
|---|---|---|
| Lieu principal ; lieux sélectionnés ; échelle | Oui | Oui |
| Période et millésimes | Oui | Oui, avec la version des données |
| Question, couche, calques, indicateurs | Oui | Oui |
| Filtres ; objet ouvert ; territoires de comparaison ; disposition | Oui | Oui |
| Emprise visible | Non | Oui (vue gardée) |
| Dossier actif ; hypothèses d'analyse | Non | Oui |
| Survol | Non | Non |

**Une analyse se partage par un lien** : l'adresse reproduit exactement la vue. En rouvrant un dossier, Atlas
propose de rester sur la version des données d'origine ou de passer à la dernière, en montrant ce qui a changé.

### 4.5 Les gestes

| Intention | Souris | Clavier | Toucher |
|---|---|---|---|
| Sélectionner un territoire (le panneau répond, rien ne bouge) | Clic | Flèches vers la voisine, la carte ayant le focus | Toucher |
| Changer de lieu (y entrer) | Bouton « Entrer » | Entrée | Bouton « Entrer » de la feuille |
| Ajouter à la comparaison | Maj + clic, ou bouton « Comparer » | Maj + Entrée | Bouton « Comparer » |
| Allumer une classe | Clic sur la légende ou la barre | Tab, Entrée | Toucher |
| Ouvrir un lieu ou une institution | Clic | Liste du panneau, Entrée | Toucher |
| Zoomer, déplacer | Molette sans Ctrl, glisser | + et −, Maj + flèches, 0 pour recadrer | Pincer, glisser |
| Rechercher | Champ | Ctrl K ; « / » au focus de l'en-tête | Champ |
| Fermer, effacer | Bouton | Échap, un niveau par appui | Bouton |

Aucun raccourci d'un seul caractère n'agit sur toute la page (WCAG 2.1.4, V2-30). Le détail est dans
`v2/02-design.md`, 2.6, et `v2/specification-elements.md`, section 5.

### 4.6 Les états d'écran

| État | Ce que voit l'utilisateur |
|---|---|
| Chargement | La vue précédente reste, estompée ; un squelette au premier affichage ; jamais d'écran blanc |
| Vide | Une phrase et une suite : « Aucun équipement de ce type dans la commune. Le plus proche : … » |
| Erreur | Ce qui n'a pas marché, ce qui reste juste, « Réessayer » ; le reste de la salle fonctionne |
| Donnée indisponible | L'un des sept états, avec sa raison en clair |
| Comparaison impossible | Pourquoi, et ce qui est comparable à la place |
| Permission | Ce qui est réservé, pourquoi, ce qu'on fait sans compte ; jamais un bouton qui mène à un refus |
| Données mises à jour | « Nouveau millésime depuis votre dernière visite », avec ce qui a changé (avec compte : sans compte, rien n'est mémorisé) |

### 4.7 Première utilisation, téléphone, accessibilité

- **Arrivée sans contexte** : la Côte-d'Or en aplat sur la question par défaut, le champ de recherche (« Votre
  commune, une institution, une question… ») et trois exemples cliquables. Ni visite guidée, ni fenêtre d'accueil,
  ni demande de compte, ni bandeau de cookies (rien n'est mémorisé).
- **Arrivée par un lien** : exactement la vue partagée, que le bandeau de contexte décrit.
- **Arrivée par un moteur de recherche** : la fiche statique de la commune, avec « Ouvrir dans la salle ».
- **Une ligne d'aide fixe** : « Clic : choisir. « Entrer » : y aller. Maj + clic : comparer. », et l'aide au clavier.
- **Sans WebGL 2 ou sur un écran trop petit** : le tableau équivalent, sur la même question et le même lieu.
- **Accessibilité** : focus visible, lien d'évitement, carte au clavier, annonces des changements aux lecteurs
  d'écran, zoom à 200 % sans défilement horizontal, mouvement réduit, cibles tactiles de 44 px. Trois écarts de la
  maquette restent graves : des fonctions perdues sous 768 px, le focus perdu à chaque action, l'adresse incomplète
  (EM6 à EM8, repris dans les tests de T0b-15 et T0b-29).

### 4.8 Ce que deviennent les pages actuelles du site

| Aujourd'hui | Devient | Cycle |
|---|---|---|
| Onglet Carte (salle des cartes, 27 questions, « L'essentiel », « Acteurs », « Lieux ») | La salle, sur MapLibre, à parité d'abord | C0b |
| Fenêtre « Acteurs » (cinq questions ; acteurs clés avec leurs vignettes : maquette du lieu, initiales des élus, blason ; organigramme par échelon ; liens ; circuits ; sources ; médias, représentants d'intérêts, associations) | Disposition Acteurs et fiche d'institution | C0b (parité), C1 |
| « Lire le territoire » (couches par origine, 101 couches de répartition, axe du temps) | Diagnostiquer et comparer ; l'entrée des 88 couches sans question est à décider (V2-32) | C0b, C1 |
| « Comparer » | La capacité Comparer, dans Diagnostiquer | C1 |
| « Produire » (note avant une réunion, dossier de subvention, kits ABS et ROB, Word) | Mes dossiers et Préparer, avec compte : à revoir (V2-40) | C2 |
| Fiche A4 | Export avec sa preuve | C1 ou C2 (section 12) |
| Pages des thèmes (vues détaillées par thème) | Vues réécrites en spécifications d'analyse | C2 |
| Onglets « Situation », « Profil », « Semblables », « Enjeux » | Les trois niveaux du panneau ; semblables vers Comparer ; enjeux vers les signaux (C3, V2-05) | C1, C3 |
| Sources et méthode ; fiches des indicateurs ; glossaire | Inchangés, troisième espace | existe |
| Fiches statiques des communes et intercommunalités (indexables) | Gardées, avec « Ouvrir dans la salle » | existe |
| Carte tactique (composant importé nulle part), schéma des liens | Archivés après la parité, avec ton accord (V2-20) | C0b |

### 4.9 Ce que deviennent les douze pistes de lecture tactique (19 novembre)

| Piste | Aujourd'hui | Devient | Cycle |
|---|---|---|---|
| 1. Bandeau de situation | Construit (décision 46) | Les jauges dans la zone `synthese` (V2-42) | C0b (parité) |
| 2. Modes de lecture de la carte | En attente | Les quatre dispositions et les lentilles | C1 |
| 3. Fiche ancrée | Construite (décision 48) | La fiche d'objet unique (zone `institution`) | C1 |
| 4. Infobulles imbriquées | Construites (décision 46) | Le même langage, sur la nouvelle carte et derrière chaque « ? » | C0b (parité) |
| 5. Suivis | En attente | Mon suivi (V2-46) | C2 |
| 6. Journal | En attente | Le journal d'événements (V2-43) | C3 |
| 7. Qui tient la compétence | Construite (décision 47) | La lentille Compétences | C1 |
| 8. Chaîne d'acteurs selon le mode | Construite (décision 47) | La disposition Acteurs, la matrice des responsabilités | C1 |
| 9. Liens tracés sur la carte | En attente | Les chaînes vérifiables : une relation choisie se trace du lieu à l'acteur, avec sa source | C1 |
| 10. Leviers | Brouillon non publié | V2-48 | C3 ou C4 |
| 11. Dans le temps | En attente | La frise (V2-34) | C1 ou C2 |
| 12. Ce qu'on ne sait pas | En attente | V2-47 | C1 |

## 5. Les capacités transversales et les lentilles

Une capacité sert toutes les questions sans rien savoir d'elles. Elle est disponible dans toute disposition.

### 5.1 Contexte partagé (CA-CTX) — C0b

- **L'utilisateur obtient** : une vue qui ne se perd jamais, partageable par un lien, et le retour arrière du
  navigateur qui fonctionne.
- **Comment** : section 4.4.
- **État** : en partie. Le site garde le lieu et la question dans l'adresse ; la maquette ajoute la disposition, le
  thème, la couche, la sélection, la lentille, la politique et les comparés. La période et le choix de comparaison
  n'y sont pas encore (T0b-15).

### 5.2 Recherche unifiée (CA-RECH) — C1

- **L'utilisateur obtient** : en tapant quelques lettres, une commune, une intercommunalité, une institution, une
  question (« inondation » mène à la question des risques), un indicateur ; plus tard une adresse (BAN), un
  équipement, un élu. Ctrl K partout.
- **Règles** : les anciennes communes mènent à la commune actuelle ; une question trouvée ouvre la salle sur elle.
- **État** : en partie. L'index publié a 808 entrées (communes, intercommunalités, indicateurs, thèmes, anciennes
  communes, département), mais ni les questions ni les institutions hors groupements.

### 5.3 Comparer (CA-CMP) — C1

- **L'utilisateur obtient** : sa commune située parmi des communes qui lui ressemblent, ses voisines, les membres de
  son intercommunalité, ou un choix libre (Maj + clic), sur la couche de la question.
- **Règles** : jamais de rang ; les semblables par défaut (groupes de 30, méthode publiée, H4) ; les voisines
  seulement si l'utilisateur les choisit (INV6) ; la colonne du lieu choisi est marquée, pas son rang ; comparaison
  impossible dite avec sa raison.
- **État** : en partie (semblables calculés ; tableau maquetté).

### 5.4 Temps (CA-TEMPS) — C1 proposé (V2-34)

- **L'utilisateur obtient** : une frise sous la carte ; les séries du lieu depuis la première année connue
  (population depuis 1968, comptes, logements commencés, emploi salarié, naissances et décès…) ; le choix du
  millésime ; plus tard les projets à leur année et les échéances à venir.
- **Règles** : ruptures de série signalées ; recensement comparé à cinq ans d'écart au moins ; projections en
  éventail jusqu'en 2070, au département seulement ; flèches de tendance neutres, écart en nombre.
- **État** : 24 séries publiées ; la frise de la salle est maquettée.

### 5.5 Provenance (CA-PROV) — C0b

- **L'utilisateur obtient** : derrière chaque « ? », la source (producteur, code, licence, date d'acquisition), le
  millésime, la méthode de calcul, l'état et la fiabilité ; derrière chaque relation, sa source, sa preuve et sa
  certitude ; chaque terme de la méthode s'explique à son tour (infobulles imbriquées).
- **État** : existe (fiches des 104 sources, glossaire, contrôles) ; à relier au panneau et à l'export (T0b-17).

### 5.6 Exporter avec la preuve (CA-EXPO) — C1

- **L'utilisateur obtient** : de quoi coller dans son document, avec sa preuve (section 7).
- **État** : PNG, CSV et lien réels dans la maquette ; Word existe dans le site (kits) ; la preuve est incomplète
  (ni calcul ni version des données).

### 5.7 Voir en tableau (CA-TAB) — C0b

- **L'utilisateur obtient** : l'équivalent de chaque carte en tableau triable, lisible au clavier ; plus tard, les
  collections d'objets (lieux, institutions, projets) avec des filtres (atelier).
- **Règles** : l'ordre est celui que choisit l'utilisateur, jamais un classement ; au-delà de 1 000 lignes, seules
  les lignes visibles sont dessinées (seuil à confirmer).
- **État** : composants existants ; bouton maquetté.

### 5.8 Analyse spatiale (CA-SPAT) — C2

- **L'utilisateur obtient** : la distance au plus proche équipement, la population concernée dans une zone, les
  isochrones (en minutes, par mode), l'intersection d'un lieu avec des zonages, le test de deux ou trois sites
  candidats.
- **Règles** : trois seuils au plus ; mode et source dits ; « sans congestion » dit ; pas de zones de Voronoï ni de
  densité lissée ; carreaux officiels plutôt qu'hexagones.
- **État** : proposé ; attend les équipements géolocalisés, le moteur d'analyse et les quotas de la Géoplateforme (à
  vérifier, essai R ou G).

### 5.9 Garder (CA-GARD) — C2, compte

- **L'utilisateur obtient** : l'épingle partout ; la vue gardée avec la version des données ; des dossiers à
  reprendre et à partager.
- **État** : proposé ; l'état « permission » est maquetté.

### 5.10 Signaler et déclarer (CA-SIGN) — C2

- **L'utilisateur obtient** : signaler une erreur sans compte (avec compte pour suivre la réponse) ; déclarer pour
  sa collectivité une relation, un équipement ou un projet, avec la pièce qui le fonde (section 9.3).
- **État** : proposé.

### 5.11 La lentille Compétences (LE-COMP) — C1

- **L'utilisateur obtient** : pour une politique, la carte colorée par la structure qui exerce sa compétence pivot,
  commune par commune ; la légende par structure ; le fondement (registre ou loi) ; « plusieurs structures » ou
  « non déclaré » écrits en clair ; un clic sur une structure allume son périmètre et ouvre sa fiche.
- **Règles** : quatre teintes attribuées pour distinguer des voisins (elles ne disent rien d'autre), un gris pour
  « la commune elle-même », trois gris pour « plusieurs structures » (couleurs à valider par toi, décision 47).
- **État** : existe (« qui tient la compétence », décision 47) ; maquettée. À trancher : une lentille qui colore la
  carte dans toute disposition, ou un raccourci vers Acteurs (V2-37).

### 5.12 La lentille Finances (LE-FIN) — C3

- **L'utilisateur obtient** : les ratios des comptes (épargne brute, capacité de désendettement, dépenses par
  habitant) en aplat, la comparaison aux semblables, la série sur dix ans, le détail par fonction, les projets
  financés, les taux votés ; l'annexe du ROB prête à coller.
- **État** : données chargées (comptes des communes, des groupements, du département ; balances par fonction ; taux
  votés ; versement mobilité ; subventions de l'État) ; interface non faite. Le parcours P6 (responsable des
  finances, U6, visé au C1) n'a pas d'entrée avant le C3 : V2-35.

### 5.13 La lentille Risques (LE-RISQ) — C3

- **L'utilisateur obtient** : arrêtés de catastrophe naturelle, plans de prévention, zonages ; pour un lieu, les
  contraintes documentées avec leur acte ; le renvoi vers Climadiag Commune pour le climat futur.
- **État** : arrêtés et risques à la commune chargés ; zonages à charger au C2, qu'aucune ligne « données à charger »
  de la feuille de route ne prévoit encore (`v2/carte-imbrication.md`, 6.3).

## 6. Les analyses

### 6.1 Le moteur : une analyse s'écrit, elle ne se code pas

Toutes les analyses s'écrivent avec une vingtaine d'opérations, qui prennent et rendent l'un de **trois contrats de
données** : la table territoriale (territoire, période, mesure, valeur, numérateur, dénominateur, état, source), la
collection d'objets localisés, le graphe des relations (v1, 05, 5.1).

| Famille d'opérations | Exemples |
|---|---|
| Choisir | Filtrer, sélectionner, restreindre à une emprise ou à une période |
| Agréger | Selon la règle de l'indicateur ; normaliser (par habitant, pour 1 000) ; passer d'un découpage à un autre |
| Comparer | Écart à une référence, position dans un groupe de semblables, indice base 100 |
| Temps | Évolution, taux annuel moyen, ruptures de série, comparabilité des millésimes |
| Espace | Jointure spatiale, intersection, zone tampon, distance au plus proche, isochrone, couverture |
| Population | Population concernée par une zone (carreaux ou IRIS) |
| Concentration | Part des n premiers, indices de concentration et de disparité |
| Flux | Soldes, principaux flux, dépendances entre territoires |
| Relations | Voisinage, chemin, parcours par famille, matrice des responsabilités |
| Arbitrage | Multicritère avec les poids de l'utilisateur, sensibilité, simulation paramétrique |

Une analyse est une **spécification** versionnée : entrées, paramètres, opérations, sorties, règles de diffusion,
limites. **La même spécification nourrit** la couche, le tableau, la phrase, l'export et le dossier : un seul calcul.
Ce qui est officiel ou stable se précalcule dans la chaîne ; ce qui dépend d'une sélection libre se calcule à la
demande ; ce qui reclasse des valeurs déjà affichées se fait dans le navigateur. Le moteur arrive au C2 ; il n'a pas
encore de module dans le schéma d'architecture.

### 6.2 Les méthodes d'analyse (C2)

Elles calculent sur les valeurs publiées. Une valeur secrète, non diffusée ou hors du champ est exclue, et le
résultat dit combien de communes le sont. Aucune ne classe.

| Méthode | Ce qu'elle dit à l'utilisateur |
|---|---|
| AN1 Disparités | « Entre les communes de {périmètre}, {indicateur} va de {min} à {max} ; le rapport entre les plus hautes et les plus basses est de {r}. » |
| AN2 Concentration | « La moitié des {effectif} de {périmètre} se trouve dans {n} communes sur {N}. » Communes nommées dans l'atelier seulement (V2-39) |
| AN3 Densité | Un effectif par km², en aplat ; la densité lissée reste écartée (elle devine entre les points) |
| AN4 Croisement | Un tableau de trois classes sur trois et un nuage de points ; une case cliquée allume ses communes ; pas de carte à neuf teintes |
| AN5 Sensibilité | « Avec {autre choix}, {territoire} serait dans la classe {c} au lieu de {c'}. » ou « Ce résultat ne dépend pas de ce choix. » |
| AN6 Facteurs associés | « Dans le département, les communes où {X} est élevé ont aussi souvent {Y} élevé. Cela ne veut pas dire que l'un cause l'autre. » Seuil statistique à fixer par toi (V2-39) |

### 6.3 Les capacités d'intelligence territoriale

| Capacité | Ce qu'elle donne | Cycle |
|---|---|---|
| Diagnostic territorial | Un portrait ordonné par question : valeurs, évolutions, écarts aux semblables | existe ; C1 |
| Diagnostic croisé | « Où se cumulent… », avec la phrase « association, pas cause » | C2 |
| Analyse des besoins | L'écart documenté entre une population et un service (distance, isochrone, capacité si connue) | C2 |
| Interdépendances | Navettes, aires d'attraction, appartenances : qui va où, qui est dans l'aire de qui | Aires au C1 ; flux au C2 |
| Analyse institutionnelle | Qui exerce, délibère, finance, contrôle ; la matrice des responsabilités | C1 |
| Capacités d'action | Qui peut agir, avec quels moyens et quelles aides ; les leviers que le droit donne, sans recommandation | C1 (qui) ; leviers au C3 ou au C4 (V2-48) ; aides mobilisables avec P1 (C2), puis dans Préparer (C4) |
| Analyse comparative | Situer sans classer parmi les semblables | existe ; C1 |
| Prospective | Projections officielles en fourchette ; simulation paramétrique des hypothèses de l'utilisateur | Projections : existe ; simulation : C4 |
| Suivi et évaluation | Avant et après, cible et réalisé, sans attribuer un effet à une politique | C5 |

### 6.4 Les représentations : laquelle, quand

| Représentation | Quand | Règle |
|---|---|---|
| Aplat par classes | Taux, parts, densités, écarts | Jamais pour un effectif ; 5 à 7 classes, bornes écrites, stables d'un lieu à l'autre ; divergente pour un écart à une référence |
| Symboles proportionnels | Effectifs : population, emplois, montants | Arbitrage C3 (accepté), qui déroge à ta règle « des aplats, plus de ronds » du 16 novembre pour les seuls effectifs ; au plus une couche |
| Points | Lieux : équipements, établissements, projets localisés | Seulement les coordonnées sûres (INV7) ; numérotés quand ils sont peu nombreux |
| Carreaux de 200 m | Répartition fine de la population et des revenus | Carreaux officiels ; la légende Filosofi actuelle est fausse (V2-21) |
| Isochrones | Accessibilité en minutes | Trois seuils au plus, mode et source dits |
| Flux | Navettes, migrations | Les principaux seulement (dix à quinze), avec un seuil affiché |
| Réseaux | Lignes de transport, routes | Hiérarchie de traits |
| Tableau croisé | Deux variables | À la place d'une carte bivariée |
| Séries, petits multiples | Évolutions | L'animation reste une aide, avec pause |
| Volume | Le bâti au plus fort zoom ; les lieux en maquettes isométriques | Jamais de statistique en relief |
| **Écartées** | Zones de Voronoï, densité lissée, tuiles d'indicateurs | Elles inventent ou elles classent |

### 6.5 La rigueur

Chaque risque connu de l'analyse territoriale a sa parade dans Atlas (v1, 05, 5.4) : effet du découpage (même
indicateur à deux échelles, découpages officiels seulement) ; erreur écologique (« cela ne dit rien des personnes »,
aucun croisement vote et socio-économie) ; granularité (jamais de valeur descendue) ; petits effectifs (seuils,
intervalles du producteur) ; biais de champ (le champ dit dans chaque titre : « salariés du privé ») ; millésimes
(cinq ans d'écart au moins pour le recensement, ruptures signalées) ; différences structurelles (semblables par
défaut) ; incertitude (fourchettes, pas de décimale de trop) ; corrélation et causalité (« va avec », jamais
« explique ») ; pondérations (fixées et visibles par l'utilisateur, avec la sensibilité, jamais publiées comme un
classement).

### 6.6 Les signaux et les anomalies

Les **points d'attention** et les **détecteurs d'anomalies** existent (7 novembre, seuils provisoires). Ce sont des
signaux : le résultat d'une règle déterministe, publiée derrière un « ? », validée par toi. Aucun signal n'est publié
sans règle écrite. Ta décision 3 les veut en public ; l'arbitrage B1 met les « enjeux signés » dans l'atelier : cette
contradiction est V2-05, bloquante pour la parité du panneau. Le registre des signaux validés est au C3.

## 7. Ce qu'Atlas produit

### 7.1 Les exports, chacun avec sa preuve

Chaque export porte : la source et son code, le millésime, la méthode (lien vers Sources et méthode), la date de
l'export, la version des données et l'adresse de la vue, qui la reproduit.

| Export | Format | Contenu | Compte | Cycle, état |
|---|---|---|---|---|
| Carte | PNG | La carte, sa légende, son titre, sa source, l'échelle | Non | C1 ; réel dans la maquette |
| Tableau | CSV (UTF-8, point-virgule) | La couche sur toutes les communes, l'état de chaque valeur en clair | Non | C1 ; réel dans la maquette |
| Lien | Adresse | Le contexte complet | Non | C1 ; réel dans la maquette |
| Extrait de diagnostic | Word | La synthèse, les trois chiffres, le graphique, le tableau comparé et les sources, en paragraphes modifiables | Non | C1 fin |
| Fiche A4 | Page imprimable | L'essentiel d'un territoire | Non | existe ; sa place (export du C1 ou fiche de preuve du C2) est à aligner (section 12) |
| Matrice des responsabilités | Tableau | Pour une politique : qui exerce, délibère, finance, contrôle, avec les sources | Non | C1 |
| Annexe du ROB | Tableau et graphiques | Ratios, série, position parmi les semblables | Non | C3 avec LE-FIN, ou plus tôt (V2-35) |
| Fiche « rendez-vous » | Word et PDF, une page | La commune en une phrase, trois chiffres, qui tient quoi, projets aidés, échéances, élus | Contenu public au C1 ; compte État au C2 | C2 |
| Diaporama | PowerPoint, une diapositive par carte | Pour le conseil municipal ou communautaire | Non | C2 |
| Note de décision | Word | Options, critères et poids de l'auteur, sensibilité, pièces, hypothèses signées | Oui | C2, puis C4 |

### 7.2 Les documents de travail

**La note avant une réunion** et **le dossier de subvention** (avec les projets déjà financés ailleurs) existent
dans l'espace « Produire » du site (14 novembre). **Les huit kits de documents réglementaires** rassemblent les
données publiques sourcées dont une collectivité a besoin pour écrire un document qu'elle doit produire. Un kit ne
rédige ni le texte, ni les conclusions (INV3).

| Kit | Pour qui | Fondement | État |
|---|---|---|---|
| 1. Analyse des besoins sociaux (ABS) | CCAS, CIAS | Code de l'action sociale et des familles, R123-1 (à vérifier) | existe |
| 2. Rapport d'orientation budgétaire (ROB) | Finances, DGS | CGCT, L2312-1 et L1612-26 (vérifié) | en partie |
| 3. Socle du diagnostic de PLU ou PLUi | Urbanisme | Code de l'urbanisme, L151-4 (à vérifier) | planifié |
| 4. Rapport triennal d'artificialisation | Urbanisme | CGCT, L2231-1 (à vérifier) | planifié |
| 5. Socle du programme local de l'habitat | Habitat | Code de la construction, L302-1 (à vérifier) | planifié |
| 6. Socle du plan climat (PCAET) | Intercommunalités de plus de 20 000 habitants | Code de l'environnement, L229-26 (vérifié) | planifié |
| 7. Convention territoriale globale avec la CAF | Petite enfance, action sociale | Convention (pas d'obligation de forme) | planifié |
| 8. Information sur les risques (DICRIM, PCS) | Risques, élus | Code de l'environnement R125-11 ; code de la sécurité intérieure L731-3 (à vérifier) | planifié |

L'ordre des kits est ta décision 6. Leur place proposée est « Mes dossiers », au C2 ; or un kit ne garde rien : il
devrait rester sans compte, comme aujourd'hui (section 12, V2-40). Depuis la carte ou une question, on ouvre le kit
utile avec les indicateurs regardés déjà cochés.

### 7.3 Les données ouvertes

Les tables de référence d'Atlas sont publiées en données ouvertes au C1 : les compétences résolues, le graphe des
relations et les groupes de semblables, avec leur méthode (`v2/defendabilite.md`). D'autres les réutilisent et
signalent les erreurs ; une table publiée et tenue devient la référence. Ni l'éditeur (sans porteur, qui publie ?),
ni la licence, ni le sort des personnes présentes dans le graphe (les élus et leurs mandats), ni la cadence ne sont
fixés : section 12, V2-49.

## 8. Anticiper et suivre

### 8.1 Les projections officielles — existe

Le vieillissement jusqu'en 2070, en éventail sur les trois scénarios de l'INSEE, au département seulement, avec la
mention de l'incertitude (14 et 15 novembre). Aucune projection communale, aucune projection climatique.

La pratique « dimensionner une école ou un équipement pour le grand âge d'après les projections » n'est donc servie
qu'en partie : à la commune, Atlas donne la structure par âge actuelle, son évolution passée et les naissances, et
renvoie à la projection du département. Il ne fabrique pas de projection communale.

### 8.2 Le calendrier des échéances — C3

Une frise des 24 prochains mois sur le lieu choisi (disposition Préparer) et une ligne « prochaines échéances » au
niveau ②. Chaque échéance vient d'une règle (article, seuil appliqué, date de vérification) ; une échéance non
vérifiée sur Légifrance reste « à vérifier » et n'est pas publiée.

| Famille | Exemples | État |
|---|---|---|
| Budgétaires | Débat d'orientation budgétaire, vote du budget, compte de l'exercice | L2312-1 vérifié ; les autres à vérifier |
| Électorales | Présidentielle de 2027 ; départementales et régionales (date à vérifier) | À vérifier |
| Contrats | CRTE, contrat de plan État-région, conventions territoriales globales | Sources à identifier |
| Documents d'urbanisme et de planification | Bilans du PLU et du SCoT, PLH, PCAET | Articles à vérifier ; dates d'approbation à charger |
| Appels et marchés | Avis de marché à venir, dates limites (BOAMP) | À charger |
| Obligations calculables | Les 43 obligations du brouillon | 11 vérifiées sur 43 |

Avec lui, le **calendrier des données** : la date de la prochaine diffusion de chaque source quand le producteur la
publie, jamais une date supposée.

### 8.3 Les obligations et les seuils — C3

Un registre des obligations liées aux seuils de population (« au-delà de 3 500 habitants, la commune doit… »), avec
leur article, publié après ta validation (décision 5) et la relecture d'un juriste (H10). Puis la **simulation de
seuils** : ce que changerait le passage d'un seuil de population (obligations, strates de dotation), avec sa base
légale.

### 8.4 Ce qui a changé — C3 proposé, C1 possible (V2-43)

- **Le journal** : les faits datés et sourcés d'un territoire, le plus récent d'abord : marchés notifiés, débuts de
  mandat, taux de versement mobilité, subventions de l'État aux projets, arrêtés de catastrophe naturelle,
  logements commencés, ouvertures et fermetures d'établissements, procédures collectives. Un clic pose l'événement
  sur la carte et ouvre la fiche de l'acteur. Ce n'est pas une alerte : c'est un fait.
- **« Quoi de neuf depuis une date »** : une date dans l'adresse, et la page signale ce qui a été publié depuis.
- **« Nouveau millésime depuis votre dernière visite »** : avec un compte seulement.

### 8.5 La veille

| Volet | Ce qu'Atlas montre | État |
|---|---|---|
| Ce qui se dit (presse locale) | Titre, média, date et lien seulement (droits voisins), rattachés au territoire et au thème par des règles, jamais par une analyse de sentiment | Rien de construit ; attend V2-08 (B4) |
| Ce qui se construit | Marchés notifiés et leurs titulaires ; avis de marché en cours ; aides à l'investissement reçues | Marchés et aides chargés ; avis à charger |
| Ce qui se crée | Créations et fermetures d'établissements, secteurs, sphères de l'économie, procédures collectives en nombres, sans aucun nom | existe (décisions 60 et 61, à valider) |

### 8.6 Mon suivi — C2, compte

Les territoires, institutions et lieux que l'agent suit, avec un chiffre de rappel, dans Mes dossiers. La version
sans compte, gardée dans le navigateur (piste 5 du 19 novembre), contredit la règle « rien n'est mémorisé sans
compte » : V2-46.

### 8.7 Préparer les arbitrages — C4

Les options d'un choix (investissements, sites), les critères et les poids posés par l'utilisateur, la sensibilité
au poids de chaque critère, les aides mobilisables pour chaque option, les scénarios paramétriques. Toujours
présenté comme une simulation, jamais comme une prévision ni une recommandation ; les poids et les hypothèses sont
toujours visibles ; rien n'est publié comme un classement. Les données internes d'un territoire volontaire (budget,
plan pluriannuel) éclairent la partie que les données publiques ne disent pas.

### 8.8 Suivre — C5, conditionné à un porteur public

Projets, budgets, objectifs et réalisations d'une collectivité. Un objectif est un indicateur choisi par la
collectivité, avec une valeur visée et une date ; Atlas affiche l'écart à la série publiée, sans jugement. Une
évolution n'est pas un effet : attribuer un changement à une politique demande une méthode d'évaluation, qu'Atlas
n'automatise pas.

## 9. L'atelier : garder, préparer, déclarer

### 9.1 Le compte

- **ProConnect**, l'identité des agents publics (C2). Le raccordement est demandé par le porteur ; son délai est
  inconnu (H12). La version 2 propose de le demander dès le C1.
- **L'entrée des élus** (qui n'ont pas tous ProConnect) : V2-12.
- **L'hébergement de l'atelier** : V2-11 (D5). Sans hébergeur, pas d'atelier ; l'étage public, lui, se construit.

### 9.2 Mes dossiers — C2

Un dossier garde des vues (avec la version des données), des extraits sourcés, des notes, des sélections, des
géographies à façon, des filtres enregistrés (une « situation » : « communes de moins de 1 000 habitants sans médecin
à moins de 20 minutes », dont la liste sort par ordre alphabétique, jamais classée), des scénarios et les documents
produits. Il se partage. Il peut se mettre à jour avec les nouveaux millésimes, en montrant ce qui a changé, ou rester
sur sa version d'origine. Plus tard, il rejoue ses étapes (parcours de raisonnement reproductible). Seul un dossier
porte des **enjeux** : des jugements signés par leur auteur, datés, jamais publiés par Atlas.

### 9.3 Signaler et déclarer — C2

| | Signaler une erreur | Déclarer |
|---|---|---|
| Qui | Tout le monde ; sans compte pour signaler, avec un compte pour suivre la réponse | Un agent habilité de la collectivité concernée |
| Sur quoi | Une valeur, un lien, un nom, une compétence, un lieu | Une relation (« nous exerçons telle compétence »), un équipement, un projet |
| Ce qui est demandé | Ce qui est faux, ce qui serait juste, la source si on l'a | La relation, sa date d'effet, la pièce qui la fonde |
| Qui modère | L'équipe du porteur, ou le producteur si l'erreur vient de lui | L'équipe du porteur, qui vérifie la pièce |
| Ce qui est publié | La correction si l'erreur est à Atlas ; sinon un renvoi vers le producteur | La relation, « déclaré par {collectivité}, le {date}, pièce : {lien} » |
| Délai visé | 10 jours ouvrés (estimation) | 20 jours ouvrés (estimation) |
| Refusé | Une opinion, un jugement, une donnée personnelle | Une relation sans pièce ; une donnée sur un tiers |

Aucun des deux gestes ne modifie une donnée publiée sans relecture ; une contribution entre dans la version publiée
suivante, pas directement dans l'étage public.

### 9.4 Les données internes — C4

Les pièces locales d'un territoire volontaire : arrêtés de délégation, organigramme, budget et plan pluriannuel,
délibérations. Elles montrent le circuit réel à côté du circuit légal. Elles demandent un hébergement qualifié, un
cloisonnement par organisation, un journal des accès et une analyse d'impact sur la protection des données faite par
un spécialiste. Le mécanisme de versement existe (`contenus/documents_locaux.yaml`) ; aucune pièce n'est versée.

### 9.5 Habilitations, modération, protection des données — C2

- **Les habilitations.** Un compte ProConnect ouvre l'atelier ; ProConnect donne l'organisation (SIRET), mais ni la
  fonction ni la qualité d'élu. Atlas tient donc son propre registre d'habilitations, validé par un référent de
  chaque collectivité : qui voit quels dossiers, qui peut déclarer pour sa collectivité
  (`v2/recherches/verifications-identite-hebergement-droit.md`).
- **La modération.** L'équipe du porteur relit les signalements et les déclarations ; rien n'entre dans l'étage
  public sans relecture (9.3).
- **La protection des données.** Cloisonnement par organisation, journal des accès, niveau d'identité renforcé pour
  les données internes, analyse d'impact faite par un spécialiste avant la première pièce interne.
- **Ce qui manque.** Les écrans de l'atelier (Mes dossiers, la modération, les habilitations) ne sont pas
  spécifiés zone par zone, contrairement aux 21 zones de la salle : section 12.

### 9.6 La fiche « rendez-vous » (U7, P11)

Pour un sous-préfet qui prépare une visite en deux minutes (H11) : la commune en une phrase, ses trois chiffres, qui
tient quelles compétences, les projets aidés par l'État (DETR, DSIL), les prochaines échéances et les élus en
fonction, sur une page Word ou PDF. Tout son contenu est public : il peut sortir de la salle dès le C1. Le compte
« État » (C2) ne sert qu'à la garder et à la retrouver. L'hypothèse H11 (deux minutes suffisent) n'a jamais été
éprouvée avec un sous-préfet.

## 10. Les parcours qui éprouvent l'ensemble

Un parcours est une vraie tâche, jouée de bout en bout. Il sert à vérifier que les fonctions s'emboîtent ; c'est lui
qui dit si une fonction est utile. Dix viennent de la version 1 (`06-parcours.md`), le onzième de la version 2.

### 10.1 Les onze parcours

| Parcours | Question de l'utilisateur | Entrée | Ce qu'il sollicite | Ce qu'il obtient | Aboutit au |
|---|---|---|---|---|---|
| P1 Maison de santé (CC du Montbardois), U4 | Où implanter une maison de santé pour servir le plus d'habitants mal desservis ? | Recherche « CC du Montbardois », question des soins | Carreaux, accessibilité aux soins, isochrones depuis 2 ou 3 sites, équipements de santé géolocalisés (à charger), zonages, aides, lentille Compétences | Pour chaque site : habitants couverts, écart à l'offre actuelle, contraintes, aides mobilisables, avec preuves | C2 |
| P2 France services, U4, U8 | Quels habitants sont à plus de 20 minutes d'une France services ? | Département, question des services du quotidien | Isochrones, carreaux, porteurs de chaque France services | Le nombre d'habitants hors zone, où, et qui pourrait porter une antenne | C2 |
| P3 Vieillissement (Montbard), U2, U3 | Que va changer le vieillissement pour la commune et ses partenaires ? | Montbard, question des âges (existe) | Diagnostic, semblables, séries, projection départementale, qui tient l'action sociale | Un diagnostic sourcé, et qui fait quoi ; aucune projection communale | C1 |
| P4 Inondations, U1, U9 | Qui est responsable de la prévention des inondations ici ? | Recherche « inondation » | Lentille Compétences (GEMAPI), fiche d'institution, certitudes | Qui est compétent, qui finance (taxe GEMAPI si votée), qui contrôle | C1 ; enrichi au C3 (LE-RISQ) |
| P5 Réunion commune et intercommunalité, U2, U3 | Que faut-il savoir avant la réunion de lundi sur la mobilité ? | Mes dossiers (C2) ou la note avant une réunion (existe, sans compte) | Synthèse, qui tient quoi, comparaison, export | Une note de deux pages, sourcée | C1 sans compte, si la note reste accessible sans compte (V2-40) |
| P6 Capacités financières, U3, U6 | Notre épargne et notre dette sont-elles dans la norme de communes comparables ? | Commune ; question des finances | Semblables, séries, tableau, export | Une annexe du ROB, prête à coller | C2 (export sourcé) ; lentille Finances au C3 (V2-35) |
| P7 Contraintes d'une parcelle, U4, U9 | Que peut-on construire ici, et sous quelles contraintes ? | Recherche d'adresse (BAN, à charger), palier de la parcelle | Zonages et cadastre (à charger), intersections, lentille Risques, actes | La liste des contraintes documentées, avec l'acte et la date ; ce n'est pas un certificat d'urbanisme | C3 (zonages au C2, LE-RISQ au C3) ; la fiche « contraintes » n'est pas spécifiée |
| P8 Mutualisation, U3, U4 | Quelles communes voisines pourraient partager un équipement ou un service ? | Intercommunalité, disposition Acteurs | Lentille Compétences, distances, sélection multiple | Les rapprochements possibles, sans recommandation | C2 |
| P9 Arbitrage budgétaire, U2, U3, U6 | Quels investissements prioriser l'an prochain ? | Mes dossiers, disposition Préparer | Options, critères et poids de l'auteur, sensibilité, aides, données internes | Une note d'arbitrage avec les hypothèses de l'auteur ; sans données internes, seule la partie publique est éclairée | C4 |
| P10 Effets d'une politique (Petites villes de demain), U4, U8 | Qu'est-ce qui a changé depuis l'entrée dans le programme ? | Commune, « ce qui a changé depuis » la date d'entrée (S309) | Séries, semblables hors du programme, journal | Un état sourcé des évolutions ; une évolution n'est pas un effet | C3 (journal) ou C5 (suivi) : V2-43 |
| P11 Rendez-vous du sous-préfet, U7 | Que dois-je savoir avant de rencontrer ce maire ? | Recherche de la commune | Synthèse, Compétences, projets aidés, échéances, élus | La fiche « rendez-vous » | C1 (contenu public) ; C2 (compte État) |

### 10.2 Le nombre de gestes

Le critère proposé : **la première réponse d'un parcours en sept gestes au plus, sans compte** (un geste est un
clic, un toucher, une touche ou une saisie). Comptés sur la spécification, pas mesurés :

| Parcours | Gestes | Chemin |
|---|---|---|
| P3 | 7 (5 si la question par défaut d'une commune est celle des âges, V2-29) | Ctrl K, « montbard », Entrée ; thème Population ; question des âges ; Diagnostiquer ; Acteurs |
| P4 | 6 | Ctrl K, « inondation », Entrée ; Acteurs ; compétence Rivières ; clic sur une commune |
| P6 | 7 | Ctrl K, nom de la commune, Entrée ; thème Institutions ; question des finances ; Diagnostiquer ; changer de couche |

L'essai N1 les joue sur la maquette ; les séances avec de vrais utilisateurs (V2-13) les mesureront. Les huit autres
parcours ne sont pas comptés.

### 10.3 Ce que les parcours disent de l'ensemble

| Capacité | Parcours qui la demandent | Conséquence |
|---|---|---|
| Contexte partagé, carte multi-échelle, relations et lentille Compétences | Les onze | Fondations : C0b et C1 |
| Garder, exporter avec la preuve | Huit sur dix en version 1, plus P11 | Les comptes tôt : C2 |
| Analyse spatiale (isochrones, populations concernées) | P1, P2, P7, P8 | C2, après le chargement des données |
| Comparaison aux semblables ; temps | P3, P6, P10 | Existe ; frise au C1 ou au C2 (V2-34) |
| Données à charger (équipements géolocalisés, risques, urbanisme, adresses) | P1, P3, P4, P7, P8 | Lignes « données à charger » de la feuille de route |
| Arbitrage multicritère, scénarios | P1, P9 | Tard : C4 |
| Données internes | P9, P10 en partie | Tard : C4 |

**Ce que les parcours ne couvrent pas** :

- U5 (l'analyste) et U10 (l'habitant) n'ont aucun parcours. Le besoin de U5 passe par les tableaux, la méthode et les
  données ouvertes (V2-49) ; celui de U10 par l'étage public tel qu'il est.
- Aucun parcours ne joue la veille (presse, marchés, vie des entreprises), les kits autres que le ROB, ni le
  signalement d'une erreur.
- P7, P8, P10 et P11 n'ont aucun critère d'acceptation dans la feuille de route : section 11 en propose.

## 11. Le périmètre par cycle

Chaque cycle livre quelque chose qu'un utilisateur peut faire, et pas seulement du code. Les durées sont des
estimations, comptées en sessions de Claude Code de deux à quatre heures, ta relecture comprise
(`v2/03-technique-et-cycles.md`, 3.12) ; elles seront recalées après les cinq premières tâches du cycle 0 bis.

| Cycle | Ce que l'utilisateur peut faire à la fin | Critères d'acceptation | Sessions (estimation) | Dépend de l'extérieur |
|---|---|---|---|---|
| **C0b Fondations** | Rien de neuf : la même salle, sur une carte qui tient la suite | Montbard et Dijon identiques à l'onglet Carte actuel ; budgets de temps tenus ; un seul composant de carte ; **v2** : chaque version des données archivée ; relectures humaines lancées (juriste, expert, séances) | 29,5 (33 tâches) | Expert H4 (1 jour) ; juriste (3 à 5 jours) ; V2-01 |
| **C1 Lire et relier** | Comprendre un lieu à toutes les échelles, savoir qui tient quoi et avec quelle preuve, se comparer, exporter avec la preuve | P3, P4 et P5 sans quitter la salle ; chaque lien affiche sa source ; **proposé** : sept gestes au plus pour P3, P4 et P6 ; P11 en contenu public ; tables de référence publiées en données ouvertes | 35 à 45 | Séances H7 et H8 ; relecture de la lentille par le juriste |
| **C2 Analyser et garder** | Mesurer une distance, une population concernée ; garder, partager, déclarer, signaler ; produire Word, PDF, diaporama | P1, P2 et P6 aboutissent à un export sourcé ; **proposé** : P8 aboutit ; P11 avec un compte État ; une contribution traitée de bout en bout | 45 à 60 | ProConnect (H12, délai inconnu) ; hébergement (V2-11) ; homologation |
| **C3 Anticiper** | Voir les échéances, les obligations, ce qui a changé ; lire les finances et les risques | Aucun signal sans règle publiée ; relecture du juriste faite ; **proposé** : P7 aboutit à la liste des contraintes ; P10 aboutit à un état des évolutions (si V2-43 le place ici) | 25 à 35 | Juriste : 32 obligations (H10) ; tes règles de signaux |
| **C4 Préparer les arbitrages** | Comparer des options avec ses propres critères et poids, éprouver leur sensibilité | Poids et hypothèses toujours visibles ; aucun classement public ; **proposé** : P9 aboutit à une note d'arbitrage | 20 à 30 | Un territoire volontaire ; un hébergement qualifié |
| **C5 Suivre** | Suivre projets, budgets, objectifs et réalisations | Un premier territoire pilote avec ses données | 25 à 35 | Le porteur (H13) |

**Le chemin critique** : identifiants et contrats (3,5 sessions) → table des relations et contexte (5) → carte
MapLibre à parité (12) → fiche d'objet et recherche (8) → API et base de l'atelier (10) → ProConnect (5, plus le délai
extérieur) → dossiers (8) → moteur d'analyse (12). Avec les captures de référence, l'archivage et 13 heures d'essais,
environ 69,5 sessions, soit 23 à 35 jours de travail à une session à la fois, hors délai de ProConnect.

**Deux pistes avancent ensemble dès le C0b** (`v2/defendabilite.md`) : les actifs humains, longs et non
reproductibles (archivage, juriste, expert, séances, porteur), et le produit. L'interface ne va pas au-delà de la
parité tant que le porteur n'est pas connu (V2-07).

**Avant la première tâche du C0b**, il faut tes réponses sur V2-01 (dépôt hors de ce poste), V2-03 (garde-fous) et
V2-04 (seuil de taille).

## 12. Ce qui n'est pas encore bien pensé

Tu veux être sûr que tout est pensé, articulé et conçu. Ce n'est pas encore le cas partout. En rassemblant les
documents, j'ai trouvé dix points que personne n'a encore tranchés, et qui ne figurent dans aucune liste de
décisions. Ils deviennent V2-40 à V2-49, rangés dans `v2/decisions-ordonnees.md` avec le même gabarit que les autres.
S'y ajoutent des décisions déjà ouvertes, du travail de conception qui me revient, et ce qui n'a jamais été éprouvé.

### 12.1 Dix décisions nouvelles

| Code | Le point | Ce qu'il bloque | Ma proposition | Si tu ne réponds pas |
|---|---|---|---|---|
| **V2-40** | **« Produire » perd l'accès sans compte.** L'inventaire (TR47) range la note avant une réunion, le dossier de subvention et les kits dans Mes dossiers et Préparer, avec compte, au C2. Aujourd'hui, ils marchent sans compte. Le critère du C1 (« P5 sans quitter la salle ») s'appuie justement sur la note sans compte | Le C1 ; le critère de P5 ; une fonction construite et vérifiée | Les kits et les notes restent sans compte, ouverts depuis la salle (zone `exporter`, avec les indicateurs regardés déjà cochés). Seul le fait de garder le document produit demande un compte | Les pages « Produire » restent telles quelles jusqu'au C2 ; rien n'est retiré |
| **V2-41** | **Des relations sans type.** La table des types est fermée, mais il manque « titulaire d'un marché », « délégataire d'un service public » (« exploite un réseau » ne couvre que les transports), « relève de » entre services de l'État, et « s'applique à » pour un zonage | La table des relations (T0b-13), au C0b | Ajouter ces quatre types, chacun avec sa source (données des marchés, annuaire de l'administration, Géoportail de l'urbanisme) et son degré de certitude | Les marchés restent des événements, pas des relations ; les zonages n'ont pas de lien au territoire avant le C2 |
| **V2-42** | **Les jauges n'ont pas de place.** Le bandeau des sept jauges existe (décision 46) ; V2-06 les met au niveau ① du panneau ; la spécification des 21 zones les oublie, et la maquette aussi | La parité du C0b : la bascule (T0b-30) ferait disparaître le bandeau | Les jauges entrent dans la zone `synthese`, sous les trois chiffres : une par thème, chacune située parmi les semblables, sans rang, un clic ouvre le thème | Je les ajoute à `synthese`, marquées « à valider par T » |
| **V2-43** | **« Ce qui a changé » recouvre trois choses.** Comparer deux dates sur une série ; le journal des événements ; « depuis votre dernière visite ». V2-06 et V2-34 mettent le tout au C3, mais P10 entre par « ce qui a changé depuis » la date d'entrée dans le programme, et la frise est proposée au C1 | Le cycle où P10 aboutit (aucun critère ne le dit) | La comparaison entre deux dates au C1, avec la frise ; le journal au C3 ; la dernière visite au C3, avec compte. P10 aboutit au C3 ; le C5 ajoute les objectifs | Tout reste au C3 (V2-34) ; P10 aboutit au C3 |
| **V2-44** | **L'échelle nationale a trois dates.** « Construire national, publier département par département » (D9) ; « extension nationale » au C5 (v1, 7.8) ; « la région au cycle 2, avec l'échelle nationale » (réponses aux lacunes, 6) ; « C1 (échelle nationale) » pour la virtualisation des tableaux (même document) | Le contenu du C1 et du C2 : tuiles, tableaux, coûts d'hébergement | Séparer trois choses : le référentiel national (existe) ; les valeurs calculées sur toute la France quand la source est nationale (C2, après les essais G4 et G14) ; l'ouverture département par département, décidée par toi, à partir du C2 | La Côte-d'Or seule jusqu'au C2 ; les tableaux sont quand même prévus pour 35 000 lignes |
| **V2-45** | **Les contacts des institutions n'ont pas de zone.** Le site les montre (mairie, adresse, téléphone, horaires) ; l'inventaire les garde dans la fiche d'objet (TR33) ; la zone `institution` ne les prévoit pas. L'annuaire de l'administration donne aussi des noms de responsables, ce que RG31 interdit sur une page publique | La fiche d'institution du C1 ; le besoin « savoir qui contacter » | Un bloc « Contacter » dans la zone `institution` : adresse, téléphone, site, horaires, avec la source et sa date ; aucun nom d'agent ; aucun formulaire (INV2) | Le bloc est ajouté sans aucun nom de personne ; les élus suivent V2-28 |
| **V2-46** | **« Mes suivis » sans compte contredit une règle.** La piste 5 du 19 novembre garde la liste de suivi dans le navigateur, sans rien envoyer ; la version 2 dit « sans compte, rien n'est mémorisé » et met le suivi dans Mes dossiers (V2-06) | Le suivi avant le C2 ; la règle sur ce que le navigateur garde | Permettre une liste locale, créée par un geste explicite, jamais envoyée, effaçable d'un clic, présentée comme telle. L'absence de bandeau de consentement pour ce cas est à vérifier auprès de la doctrine de la CNIL | Pas de suivi avant le compte (C2) ; la règle reste entière |
| **V2-47** | **Ce qu'on ne sait pas ne se voit que pour les valeurs.** Une valeur absente est hachurée, avec sa raison (piste 12, sept états). Mais une absence d'objet ou de relation ne se voit pas : un lieu non posé faute de coordonnées sûres (INV7), un registre couvert en partie (11 obligations vérifiées sur 43), une source pas encore chargée pour une question. Sur la carte, « rien » se lit « il n'y a rien ». La version 1 promet une « carte de ce qu'on ne sait pas » (05, 5.5) et l'inventaire une capacité transversale au C1 (EA07), mais aucune capacité du référentiel ni aucune zone ne la porte | La justesse de la lecture dès le C1 ; la confiance dans la lentille | Une ligne « Ce qu'Atlas ne sait pas encore ici », par modèle de phrase, au niveau ③ de chaque question et dans la légende de chaque lentille : lieux non posés, couverture d'un registre, sources à charger | La ligne s'ajoute au niveau ③, marquée « à valider par T » |
| **V2-48** | **Les leviers n'ont ni place ni cycle sûrs.** La « capacité d'action » promet les leviers que le droit donne à un acteur. La piste 10 les mettait dans la fiche (« Pour agir ») ; l'inventaire les déplace dans Préparer, au C4 (EA05). Le registre `propositions/leviers-brouillon.yaml` n'est pas publié et n'a été relu ni par toi ni par un juriste | Le volet « capacités d'action » de l'intelligence territoriale | Différée. Un levier est un fait de droit, pas un arbitrage : au C3, avec la relecture du juriste (la même que pour les obligations, H10), dans la fiche d'institution ; Préparer les reprend au C4. Pour chacun : le fondement, la décision nécessaire, les conditions ; jamais « vous devriez » | Rien n'est publié ; Atlas dit qui peut agir, pas comment |
| **V2-49** | **Les données ouvertes n'ont ni éditeur, ni licence, ni règle pour les personnes.** Les compétences résolues, le graphe et les groupes de semblables doivent être publiés au C1 (`defendabilite.md`). Sans porteur, personne ne peut publier au nom d'une organisation ; une partie des sources est sous ODbL (V2-23) ; le graphe contient des élus et leurs mandats | Un critère du C1 ; l'actif « table de référence » | Publier au C1 les trois tables sans aucune personne, à chaque version des données, en téléchargement depuis Sources et méthode ; Licence ouverte, sauf les tables tirées d'une source sous ODbL ; sur data.gouv.fr seulement au nom du porteur | Les tables sont produites à chaque version, mais pas publiées |

**Où elles se rangent** :

| Groupe | Codes |
|---|---|
| Bloquantes maintenant (cycle 0 bis) | V2-41, V2-42 |
| Bloquantes avant l'ouverture publique (cycle 1) | V2-40, V2-43, V2-44, V2-45, V2-47, V2-49 |
| Bloquantes avant l'atelier (cycle 2) | V2-46 |
| Différées | V2-48 |

### 12.2 Les décisions déjà ouvertes qui touchent le périmètre

| Code | Ce qui reste à trancher | Effet sur ce qu'Atlas produit |
|---|---|---|
| V2-05 | Les points signalés : public ou atelier | Le niveau ② du panneau |
| V2-07 | Le porteur (H13) | Le design (DSFR ou non), l'éditeur des données ouvertes, le C5 |
| V2-08 | La presse locale | Le volet « ce qui se dit » de la veille |
| V2-09, V2-28 | Les nuances politiques, le nom d'un élu sur la fiche | Ce que l'étage public dit des élus |
| V2-11, V2-12 | L'hébergement ; l'entrée des élus | Tout l'atelier ; l'étage public dépend d'un hébergement encore « proposé » (PU-HOTE) |
| V2-13 | Les séances avec de vrais utilisateurs | La mesure des gestes et de la compréhension |
| V2-27, V2-31 | Le sens de « incertain » et de « déclaré » | La table des relations |
| V2-32 | L'entrée des 88 couches sans question | La bascule vers une seule carte |
| V2-33 | Le contrat commun des objets | Le premier pas du chemin critique |
| V2-34, V2-35, V2-37 | La frise au C1 ; P6 avant la lentille Finances ; la lentille qui colore | Le contenu du C1 |
| V2-39 | Les réglages des méthodes d'analyse | AN2 et AN6 |

### 12.3 Ce qui me revient : du travail de conception, pas une décision

- **Trois fonctions sans module** dans le schéma d'architecture : le contrat commun des objets, la fiche d'objet
  unique, le moteur d'analyse. Je les ajoute avec la tâche T0b-10.
- **La version des données** : chaque export, dossier et lien la cite, mais aucun module ne l'écrit encore (CH-PUB).
- **Les écrans de l'atelier** (Mes dossiers, modération, habilitations) ne sont pas spécifiés zone par zone. À faire
  avant le C2, sur le modèle des 21 zones de la salle.
- **La fiche « contraintes »** de P7 n'est pas spécifiée, et les zonages qu'elle demande (HC14 à HC16) ne figurent
  dans aucune ligne « données à charger » de la feuille de route.
- **La fiche A4** : export au C1 dans ce document, fiche de preuve au C2 dans l'inventaire (TR46). À aligner sur un
  seul cycle.
- **La fiscalité** a un rôle (« votent les taux ») mais aucune politique ; six questions n'en ont aucune.
- **Les écarts ouverts de la maquette** (EM6 à EM8, EM11 à EM19, EM22 à EM24), dont les trois plus importants : les
  fonctions perdues sous 768 px, le focus perdu à chaque action, l'adresse incomplète.
- **Les parcours sans critère** (P7, P8, P10, P11) : la section 11 en propose ; ils restent à valider par toi.
- **Les exigences encore partielles.** Sur les 831 exigences de la matrice de couverture, 103 ne sont traitées
  qu'en partie et 41 sont reportées à un cycle sans être spécifiées (`v2/matrice-couverture.md`, 12.1). Ce document
  reprend les principales (la fiche « contraintes », le suivi avant et après, la façon dont l'utilisateur ordonne ses
  priorités dans Préparer) ; la matrice les liste toutes, ligne par ligne.

### 12.4 Ce qui n'a jamais été confronté au réel

Tout ce document repose sur des documents et sur un prototype. Rien n'a encore été éprouvé par :

- **des utilisateurs** : les séances H7 et H8 (V2-13) n'ont pas eu lieu ; les gestes sont comptés, pas mesurés ;
- **un sous-préfet** : l'hypothèse des deux minutes (H11) ;
- **un juriste** : aucun circuit de compétences, aucune obligation au-delà des 11 vérifiées, aucun levier n'est relu ;
- **l'expert de la Côte-d'Or** : la relecture des 20 communes (H4) est préparée, pas faite ;
- **un porteur** : ni son nom, ni ses exigences (V2-07, H13) ;
- **ProConnect** : le raccordement n'est pas demandé, son délai est inconnu (H12) ;
- **l'usage** : qu'un export d'Atlas soit repris dans un vrai dossier (H14).

### 12.5 Dans quel ordre

1. **Maintenant**, avant la première tâche du C0b : V2-01, V2-03, V2-04, puis V2-41 et V2-42. Ce sont les seules
   réponses qui arrêtent le travail.
2. **En même temps**, lancer les actifs humains, dont le délai est extérieur : le dossier du juriste, la relecture de
   l'expert, le protocole des séances, la démarche vers un porteur.
3. **Pendant le C0b**, trancher le groupe du C1 : d'abord V2-40 (sinon une fonction qui marche disparaît), V2-44
   (sinon le C1 n'a pas de périmètre clair) et V2-49 (un critère du C1 en dépend), puis V2-43, V2-47, V2-45.
4. **Avant le C2** : V2-11, V2-12 et V2-46 ; je spécifie les écrans de l'atelier.
5. **Plus tard** : V2-48 et les décisions différées.

## 13. Où trouver le détail

| Sujet | Document |
|---|---|
| Ce que tu as demandé, décidé, et ce qui reste | `ATTENTES.md` |
| La synthèse de la version 2 et le guide de lecture | `v2/00-synthese.md` |
| Les utilisateurs, les refus, le contenu de chaque fonction | `v2/01-fond.md` |
| Le design, les dispositions, les exports | `v2/02-design.md` |
| La spécification des 21 zones de l'écran | `v2/specification-elements.md` |
| La maquette et son mode d'emploi | `v2/maquettes/salle.html`, `v2/maquettes/LISEZMOI.md` |
| Comment les modules s'emboîtent, ce qui manque entre eux | `v2/carte-imbrication.md` |
| Qui a besoin de quoi, objet par objet | `v2/matrice-interets.md` |
| Ce que chaque exigence est devenue | `v2/matrice-couverture.md` |
| Les réponses aux lacunes (méthodes, relations, gestes, échelle régionale) | `v2/reponses-aux-lacunes.md` |
| Les sources, les pages et les décisions passées, une par une | `v2/inventaire-conservation.md` |
| Les codes communs (U, P, CA, LE, DI, ES, modules, cycles) | `v2/referentiel-commun.md` |
| Toutes les décisions en attente, avec leur gabarit | `v2/decisions-ordonnees.md` |
| La technique, le chiffrage, la feuille de route | `v2/03-technique-et-cycles.md`, `v2/cycle-0-bis.md` |
| Les essais à faire | `v2/plan-essais.md` |
| Ce qui est difficile à reproduire | `v2/defendabilite.md` |
| Les autres outils et la place d'Atlas | `v2/recherches/positionnement.md` |
| L'identité, l'hébergement, le droit | `v2/recherches/verifications-identite-hebergement-droit.md` |
| La géographie (carreaux, IRIS, tuiles) | `v2/recherches/verifications-geographiques.md` |
| La relecture adverse de la version 2 | `v2/relecture-adverse.md` |
| La version 1, sujet par sujet | `00-synthese.md` à `08-prompt-version-2.md` (modèle de connaissances 02, données 03, expérience 04, analyse et rigueur 05, parcours 06, technique 07) |
| Les postes, besoins et fonctions | `propositions/postes-besoins-fonctions.md` |
| La lecture tactique (pistes 1 à 12) | `propositions/salle-des-cartes-lecture-tactique.md` |
| Les kits de documents | `propositions/kits-documents.md` |
