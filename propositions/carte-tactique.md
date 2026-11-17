# Carte tactique : ce que devient l'onglet « Territoire »

Note de discussion pour T, rédigée par le prototype le 17 novembre 2026. Rien n'y est construit. Elle prépare la
discussion que T a demandée sur la base cartographique de l'onglet principal.

## 1. Ce que T a dit

> L'onglet « Analyser » doit s'appeler « Lire le territoire ». Il doit être dédié à cartographier les indicateurs
> aux différentes échelles des collectivités, et rassembler le plus possible de données et d'indicateurs, à
> différencier selon leurs origines.
>
> L'onglet principal (Territoire) doit être une base cartographique tactique, davantage orientée vers l'idée d'avoir
> un avantage décisif dans l'appréhension du territoire au-delà des données. C'est un point à discuter, au croisement
> des besoins des acteurs de terrain des collectivités.

## 2. Ce que cela change

La note sur la navigation (`navigation-salle.md`, question 1) proposait de tout fondre en une seule salle. T
choisit l'inverse : deux espaces, avec deux rôles.

| | « Lire le territoire » | « Territoire » |
|---|---|---|
| Question | Que disent les données ? | Que dois-je savoir pour agir ici ? |
| Ce que montre la carte | Toutes les couches, de toutes les origines, à chaque échelle | Peu de couches, choisies ; surtout des objets : acteurs, lieux, projets, échéances |
| Geste principal | Explorer, superposer, comparer, exporter | Se repérer, anticiper, préparer une action |
| Postes les plus concernés | Chargé d'études, finances, urbanisme | DGS, secrétaire de mairie, cabinet, chef de projet, développeur économique |
| Règle de lecture | Exhaustivité, origine de chaque donnée | Pertinence pour l'action, la source toujours accessible |

« Lire le territoire » a une première version : couches regroupées par origine, valeur du département en repère,
couches tirées des registres. « Territoire » attend la discussion.

## 3. « Au-delà des données » : une hypothèse

Un avantage est décisif quand l'agent sait **avant les autres**, et sait **où agir**. Les tableaux de chiffres disent
l'état du territoire. Ils ne disent pas qui tient quoi, ce qui bouge, ce qui arrive, ni ce qui ouvre ou ferme une
porte. Cinq registres de connaissance tactique, au sens d'un état-major :

1. **Le terrain.** Le relief, l'occupation du sol, où vivent les gens (carreaux de 200 m), les coupures (rivières,
   autoroutes, voies ferrées), les distances en temps.
2. **Les forces en présence.** Qui exerce quelle compétence, sur quel périmètre (communes, intercommunalité,
   syndicats, département, État). Qui décide, les grands employeurs, les associations qui comptent.
3. **Les mouvements.** Ce qui se construit (marchés publics, projets aidés, permis de construire), ce qui s'installe
   ou ferme (entreprises), ce qui se vend (transactions immobilières), ce qui se dit (presse locale).
4. **Les échéances.** L'horloge du territoire : scrutins, documents obligatoires, fins de contrats et de marchés,
   appels à projets, programmes de l'État (Petites villes de demain, Action cœur de ville).
5. **Les leviers et les verrous.** Les zonages qui ouvrent des droits (France Ruralités Revitalisation, quartiers
   prioritaires, opérations de revitalisation), les financements mobilisables et ceux obtenus par les voisins. Ce qui
   bloque : risques, servitudes, périmètres protégés.

## 4. Ce que la carte tactique pourrait faire

| N° | Geste | Ce que voit l'agent | Pratique servie (`postes-besoins-fonctions.md`) |
|---|---|---|---|
| 1 | **La situation en une minute** | À l'ouverture : cinq choses à savoir ici, maintenant | 1 (note avant une réunion) |
| 2 | **Préparer un déplacement** | « Je vais à Montbard demain » : qui je vois, ce qui s'y passe, les marchés et projets en cours, les aides déjà obtenues | 1, 5 |
| 3 | **Les périmètres superposés** | Pour un sujet (mobilité, eau, déchets, urbanisme), qui agit sur chaque commune : la mosaïque des syndicats devient visible | 5 (qui appeler) |
| 4 | **Ce qui a bougé depuis une date** | Nouveaux marchés, projets aidés, entreprises créées ou fermées, sur la carte | 6, 10 (veille) |
| 5 | **Les leviers** | Zonages, financements déjà obtenus ailleurs pour des projets semblables | 2 (dossier de subvention) |
| 6 | **Le rayon d'action** | Ce qui est à moins de 15 ou 30 minutes : services, équipements, emplois | 9 (dimensionner un équipement) |
| 7 | **La mémoire de terrain** (en option) | Les notes d'une équipe posées sur la carte | toutes |

Les gestes 1 et 4 dépendent de l'affichage public des points d'attention (décision 3). Le geste 7 suppose des
comptes et un stockage : il remet en cause « rien de mémorisé chez le visiteur » pour un espace d'équipe privé.

## 5. Ce qui existe déjà, ce qui manque

**Existe dans le prototype :**

- calques du terrain (relief, occupation du sol, carreaux d'habitants) ;
- lieux et patrimoine ;
- acteurs (liens et gouvernance, politiques publiques, élus) ;
- marchés publics ;
- aides DETR et DSIL ;
- établissements et associations ;
- onglets Situation et Profil.

**Manque** (sources à ouvrir et à vérifier) :

- zonages (France Ruralités Revitalisation, quartiers prioritaires, opérations de revitalisation, programmes Petites
  villes de demain et Action cœur de ville) ;
- permis de construire (Sitadel) ;
- transactions immobilières (DVF) ;
- annonces légales des entreprises (BODACC, décision 23) ;
- avis de marché à venir (BOAMP) ;
- risques (Géorisques) ;
- documents d'urbanisme (Géoportail de l'urbanisme) ;
- temps de trajet ;
- presse locale (décision 21).

## 6. Questions pour la discussion

1. **Le partage des rôles.** Les aplats d'indicateurs quittent-ils la carte « Territoire » pour « Lire le
   territoire », ou en reste-t-il trois ou quatre comme toile de fond ?
2. **Le premier usage à servir.** Préparer un déplacement ou une réunion, monter un dossier de financement, faire la
   veille, ou réagir à un événement (crue, fermeture d'usine) ?
3. **La mémoire de terrain.** Faut-il un espace d'équipe, avec des comptes, où les agents posent ce qu'ils savent ?
   C'est un autre produit, et une autre règle que celle d'aujourd'hui.
4. **« Où agir ».** Croiser fragilités et leviers sans classer (des listes alphabétiques, jamais un palmarès) : est-ce
   acceptable au regard de la neutralité du service ?
5. **Les sources à charger d'abord** pour les mouvements et les leviers (section 5).
6. **Le terrain.** Deux ou trois entretiens avant de construire : un secrétaire de mairie, un DGS d'intercommunalité,
   un développeur économique ? Puis une maquette sur données réelles (Montbard et la CC du Montbardois).
