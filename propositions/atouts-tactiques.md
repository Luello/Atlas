# Atouts tactiques : ce que le service apporte de décisif

Note de conception pour T, rédigée par le prototype le 15 novembre 2026. Rien ici n'est développé, sauf les
tendances (hausse, baisse) dans les tableaux par année, livrées avec cette note.

Les sources marquées **à vérifier** n'ont pas été ouvertes : leur contenu, leur licence et leur couverture restent à
contrôler avant tout développement, comme pour les autres sources.

## Ce qu'est un atout décisif ici

Un agent ou un élu gagne un avantage quand il peut répondre, en moins d'une minute et avec des chiffres opposables, à
six questions :

1. **Où en sommes-nous ?** (tableau de bord)
2. **Qu'est-ce qui a changé ?** (tendances, nouveautés depuis une date)
3. **Qu'est-ce qui nous distingue ?** (écarts aux communes semblables)
4. **Qu'est-ce qui vient ?** (échéances, projections officielles, données attendues)
5. **Qui décide, et qui fait quoi ?** (élus, compétences, contexte politique)
6. **Comment le défendre ?** (document sourcé, prêt à présenter)

Chaque atout ci-dessous répond à l'une de ces questions. Tous gardent les règles du service : aucune valeur devinée,
aucun classement public, aucun texte inventé, rien de mémorisé chez le visiteur, la source et la date de chaque
chiffre.

Inspiration ergonomique : les cartes multicouches des jeux de stratégie (un mode par dimension, des couches qui se
superposent, un détail qui s'enrichit au zoom, des infobulles emboîtées). Rien n'est repris de ces jeux : ni
graphisme, ni icônes, ni vocabulaire.

## A. Tableau de bord du territoire

**Pourquoi décisif.** Aujourd'hui l'information est rangée par thème ; un décideur la veut par enjeu, d'un coup
d'œil, avec ce qui bouge.

**Ce qu'il montre**, pour chaque collectivité (commune, intercommunalité, département) :

- **Sept cadrans**, un par famille, chacun avec trois à cinq indicateurs clés. Pour chaque indicateur :
  - la valeur, sa date et sa fiabilité ;
  - la **tendance** : flèche et écart sur la dernière période, et petite courbe sur la série disponible ;
  - la **position** parmi les communes semblables et dans le département (« dans la moitié centrale », « parmi le
    quart le plus haut »), jamais un rang ;
  - l'écart au département et à la France.
- **Ce qui a changé** depuis la dernière mise à jour : indicateurs dont la tendance s'inverse ou qui sortent de la
  moitié centrale.
- **Ce qui vient** : documents à produire et leur échéance, prochaines données attendues, projections officielles.
- **Mon suivi** : jusqu'à douze indicateurs choisis, gardés dans l'adresse de la page (à mettre en favori ou à
  partager), jamais chez le visiteur.

**Ce qu'il faut questionner.**

- **« Forces et faiblesses » suppose un sens souhaitable.** Pour beaucoup d'indicateurs, il n'y en a pas :
  - une part élevée de 75 ans ou plus est un fait, pas une faiblesse ;
  - un taux de vacance très bas signale un marché tendu, pas une réussite ;
  - des dépenses par habitant élevées peuvent traduire des services de centre-ville ;
  - plus de faits de délinquance enregistrés peut venir de plaintes plus nombreuses.

  **Proposition** : un champ « sens » au registre des indicateurs, avec trois valeurs : favorable s'il monte,
  favorable s'il baisse, sans sens. Seuls les deux premiers seraient colorés ; la plupart des indicateurs resteraient
  sans sens. C'est une modification du registre : **décision de T**.
- **Le vocabulaire.** « Faiblesse » stigmatise les habitants quand il s'agit de pauvreté. Proposition : garder
  « atouts » et « points de vigilance », déjà utilisés par les points signalés, dont l'affichage public attend aussi
  la décision de T.
- **Pas de note globale.** Un score composite cache les arbitrages et devient un classement de fait (règle de non-
  classement).
- **Les seuils de « ce qui a changé »** (taille minimale d'un écart, petits effectifs) relèvent des seuils
  statistiques : **décision de T**.

**Données** : toutes déjà publiées. **Effort** : moyen ; une page de plus par territoire, environ 20 ko.

## B. Carte multicouche à zoom progressif

**Pourquoi décisif.** Une seule carte qui passe du département au quartier, sans changer de page, montre où se
situent les enjeux et ce qu'il y a sur place.

**Niveaux de zoom.** Le détail s'ajoute à mesure qu'on s'approche :

| Zoom | Aplats | Cercles et points | Noms |
|---|---|---|---|
| Département | Intercommunalités | Villes de plus de 10 000 habitants | Intercommunalités |
| Intercommunalité | Communes | Bourgs-centres, grands équipements (hôpital, lycée, gare) | Communes principales |
| Commune | Quartiers (IRIS) pour les 16 communes découpées | Équipements, monuments protégés, écoles | Toutes les communes, quartiers |

- Les couches restent celles de la famille choisie ; le zoom ne change que leur maille et leur détail.
- Les fonds des quartiers et les points ne sont chargés qu'au zoom voulu, pour garder la carte légère.

**Ce qu'il faut questionner.**

- **Comparabilité des mailles.** Un aplat aux quartiers et un aplat aux communes n'ont pas les mêmes classes. La
  légende doit dire à quelle maille on lit, et les classes se recalculent à chaque niveau.
- **Densité des points.** Une ville peut compter des centaines d'équipements ou de monuments : regroupement en un
  cercle chiffré, qui s'ouvre au zoom.
- **Fausses précisions.** Les équipements de la base permanente des équipements sont géolocalisés avec une qualité
  variable selon l'équipement : afficher seulement ceux de bonne qualité, et le dire.
- **Poids** (règle de légèreté des pages) : mesurer avant et après, et viser moins de 150 ko au premier affichage.

**Données** : contours et couches déjà publiés ; équipements de la base permanente des équipements, déjà chargée
(coordonnées **à vérifier**) ; monuments, voir G. **Effort** : élevé.

## C. Qui décide, et qui fait quoi

**Pourquoi décisif.** Savoir à qui s'adresser et qui exerce quelle compétence, c'est la moitié d'une stratégie
territoriale.

**Ce que la page montre.**

- **Les élus**, en organigramme cliquable :
  - maire et adjoints, président et vice-présidents de l'intercommunalité ;
  - conseillers départementaux, députés et sénateurs.

  Au clic, une fiche par élu : ses fonctions et mandats en cours (répertoire national des élus), son territoire, les
  liens officiels (page de l'Assemblée, du Sénat, site de la collectivité).
- **Les compétences** de l'intercommunalité (base BANATIC de la DGCL, **à vérifier**) : qui exerce l'eau, les
  déchets, la voirie, l'urbanisme, l'action sociale.
- **La majorité et l'opposition** au conseil municipal : sièges par liste (résultats des municipales, déjà acquis
  mais non chargés).
- **Le contexte politique**, voir ci-dessous.

**Visages et réseaux sociaux.**

- **Photos.** Une photo n'est montrée que si sa licence permet la réutilisation, avec son auteur. Les photos du site
  de l'Assemblée et du Sénat ont des conditions **à vérifier** ; Wikimedia Commons a des photos libres pour une
  partie des parlementaires et des maires de grandes villes seulement.

  Le problème : une galerie où certains élus ont un visage et d'autres non crée une inégalité de traitement visible.
  **Proposition** : des initiales pour tous par défaut ; la photo seulement quand elle existe sous licence libre,
  avec le crédit.
- **Réseaux sociaux.** Seulement les comptes officiels déclarés aux assemblées (données ouvertes de l'Assemblée et
  du Sénat, **à vérifier**), en simple lien. Aucun fil intégré : cela déposerait des traceurs chez le visiteur et
  ferait entrer un contenu non vérifié.
- **Règle à revoir.** Les consignes du prototype disent « rien de personnel sur les pages publiques ». Les noms et
  fonctions des élus y figurent déjà, au titre de leur mandat ; des photos et des comptes vont plus loin. Il faut une
  **décision de T**, et une vérification du cadre RGPD (données publiques liées au mandat, minimisation : jamais la
  date de naissance ni la profession, que le prototype ne charge déjà pas).

**Couleurs politiques.**

**Pourquoi décisif.** La couleur politique d'un exécutif conditionne les alliances, les priorités et la façon de
présenter un dossier ; tout agent la connaît pour son territoire, rarement pour les voisins.

**Source.** La nuance attribuée par le ministère de l'Intérieur à chaque liste ou candidat : municipales,
départementales, législatives, sénatoriales. Elle figure dans les fichiers de résultats déjà téléchargés pour la
participation. Le contrat de la source dit aujourd'hui « ni liste, ni candidat, ni nuance ne sont chargés » : c'était
un choix délibéré, à rouvrir avec T.

**Ce qu'il faut questionner.**

- **Ce n'est pas une étiquette déclarée.** La nuance est un classement administratif, parfois contesté (« divers
  droite », « divers »). Il faut toujours dire « nuance attribuée par le ministère de l'Intérieur », avec la grille
  des nuances en légende.
- **Les petites communes.** Les listes n'y reçoivent pas toujours de nuance (règle de 2026 **à vérifier** dans le
  fichier). Il faut écrire « nuance non attribuée », jamais « sans étiquette », qui serait une valeur inventée.
- **Biais de surface.** Une carte des nuances par commune en Côte-d'Or serait surtout blanche (communes rurales non
  nuancées) et donnerait aux petites communes le poids visuel des villes. **Proposition** : montrer la nuance dans la
  page « Qui décide » et en cercles proportionnels à la population, pas en aplats.
- **Neutralité du service public.** Croiser la couleur politique avec des indicateurs (« les communes de telle
  nuance sont-elles plus endettées ? ») ferait du service un instrument partisan. **Proposition** : la nuance est
  un contexte, jamais une couche croisable, jamais un critère de groupe de comparaison ni un filtre du tableau de
  bord.
- **Palette.** Les couleurs d'usage dans la presse (rouge, rose, vert, bleu…) sont lisibles mais connotées.
  **Proposition** : regrouper par blocs (gauche, centre, droite, extrême droite, divers) avec la grille officielle,
  en couleurs sobres et une légende toujours visible. **Décision de T.**

**Données** : RNE et résultats déjà acquis ; nuances, sièges, BANATIC à charger. **Effort** : moyen.

## D. Ce qui change : les tendances partout

**Pourquoi décisif.** Un chiffre seul ne dit rien ; sa direction dit s'il faut agir.

- **Livré avec cette note.**
  - Dans les tableaux par année (faits de délinquance), chaque valeur porte une flèche et l'écart depuis l'année
    précédente.
  - Dans les tableaux des courbes (population, finances, logement, énergie…), chaque valeur porte une flèche depuis
    la valeur précédente, ainsi que dans l'infobulle.
  - Les flèches sont **neutres** : la forme dit le sens, aucune couleur ne dit si c'est bien ou mal (voir A). L'écart
    est donné en nombre, pas en pourcentage : sur de petits nombres, un pourcentage grossit les écarts. Une valeur
    non diffusée n'est jamais comparée.
- **À faire.**
  - **« Quoi de neuf depuis… »** : une date dans l'adresse ; la page signale les données publiées depuis.
  - Tendance sur la période dans le tableau de bord (A).

## E. Ce qui distingue le territoire

**Pourquoi décisif.** C'est l'argument d'un dossier : « notre commune se distingue de ses semblables par… ».

- Les cinq indicateurs où le territoire s'écarte le plus de sa médiane de groupe, dans un sens comme dans l'autre.
  Ils sont formulés par modèles et sans jugement, par exemple : « La part des ménages sans voiture est parmi les
  plus hautes des communes semblables. »
- **À questionner** :
  - l'écart doit être mesuré en position dans la distribution (quart, moitié), pas en valeur brute, pour comparer des
    indicateurs d'unités différentes ;
  - pas d'écart sur un indicateur peu fiable ;
  - les seuils sont une **décision de T**.

**Données** : comparaisons déjà calculées. **Effort** : faible.

## I. Ce qui se dit, ce qui se construit, ce qui se crée (demandes de T du 15 novembre)

**Pourquoi décisif.** Les chiffres disent l'état d'un territoire ; la presse, les marchés publics et la vie des
entreprises disent ce qui s'y passe. Un agent qui prépare une réunion cherche les trois au même endroit.

- **Ce qui se dit.** Les articles des médias locaux, rattachés au territoire et au thème par règles : titre, média,
  date et lien seulement (droits voisins). Une rubrique « Ce qui se dit » dans le portrait et dans chaque thème.
- **Ce qui se construit.** Les marchés publics notifiés (DECP) avec leurs entreprises titulaires, les avis de marché
  en cours (BOAMP), les aides à l'investissement reçues : quels travaux, pour quoi, avec qui, et ce qui vient.
- **Ce qui se crée.** Créations et fermetures d'entreprises, secteurs et types de marché, effectifs salariés,
  procédures collectives en nombres.

Détail, sources, risques et décisions : `suite-et-anticipation.md`, lots 10 à 12. **Effort** : élevé pour chacun.

## F. Ce qui vient

- **Échéances** des documents obligatoires de chaque collectivité (registre des obligations, en attente de
  validation par T) ; elles sont reliées aux kits (ABS, ROB, puis les suivants).
- **Calendrier des données** : date de la prochaine diffusion attendue de chaque source, quand le producteur la
  publie. Jamais une date supposée.
- **Prochaines élections** : seulement quand leur date est fixée par un texte.
- **Projections officielles** : déjà livrées (vieillissement jusqu'en 2070, en éventail).

## G. Patrimoine et histoire

**Pourquoi décisif.** Le patrimoine fait l'attractivité et le tourisme, mais il impose aussi des contraintes :
autour d'un monument protégé, les travaux sont soumis à l'avis de l'architecte des Bâtiments de France. C'est une
information d'urbanisme autant que de culture.

**Ce qu'on peut montrer** :

- **Monuments historiques** protégés, sur la carte, avec leur date de protection (base Mérimée du ministère de la
  Culture, géolocalisée, **à vérifier**).
- **Labels** : musées de France, maisons des illustres, villes et pays d'art et d'histoire, jardins remarquables
  (ministère de la Culture, **à vérifier**).
- **Périmètres de protection** autour des monuments (Atlas des patrimoines, couverture **à vérifier**). Faute de
  données, seulement un lien.
- **Histoire administrative**, déjà présente dans l'entrepôt :
  - fusions et anciennes communes (table de passage du code géographique) ;
  - population depuis les premiers recensements ;
  - catastrophes naturelles depuis 1982.

**Ce qu'il faut questionner.**

- **Illustrations.** Une photo de monument n'est montrée que sous licence libre, avec son crédit (Wikimedia
  Commons, médiathèque du patrimoine selon les fichiers) ; sinon un pictogramme dessiné pour le service.
- **Faits historiques.** Aucun récit rédigé : seulement des faits datés et sourcés (protection, fusion,
  recensement). Un récit sans auteur ni source serait un texte inventé.

## H. Du constat au document

- Depuis le tableau de bord ou la carte, ouvrir directement le kit utile (ABS, ROB, subvention), avec les
  indicateurs regardés pré-cochés.
- **Dossier partagé** : l'adresse d'une analyse (famille, couches, communes épinglées, période) jointe au document,
  pour qu'un élu retrouve exactement ce qu'on lui a présenté.

## Principes visuels : tout questionner

| Élément | Règle proposée | Pourquoi |
|---|---|---|
| Couleur | Jamais seule porteuse du sens ; palettes lisibles par les daltoniens | Accessibilité, impression en noir et blanc |
| Palette divergente | Seulement s'il existe un centre qui a du sens (médiane, zéro) | Sinon elle suggère un bien et un mal |
| Aplat | Taux et parts uniquement ; effectifs en cercles | Une grande commune vide paraîtrait plus importante qu'une petite ville |
| Classes | Recalculées par maille et dites dans la légende | Un aplat aux quartiers n'a pas les classes des communes |
| Flèches | Neutres, écart en nombre, jamais sur une valeur non diffusée | Une hausse n'est pas un jugement |
| Visages | Initiales par défaut, photo sous licence libre seulement | Égalité de traitement entre élus |
| Pictogrammes | Dessinés pour le service, jeu court et constant | Lisibilité, pas d'emprunt |
| Infobulles | Emboîtées : chiffre, puis définition, puis méthode | Comprendre sans quitter la carte |
| Petits effectifs | Mention « indicatif » et pas de tendance colorée | Le bruit statistique n'est pas un signal |
| Données absentes | Hachures et raison écrite | Un vide n'est jamais un zéro |

## Décisions pour T

1. Champ « sens » au registre des indicateurs, et vocabulaire « atouts » et « points de vigilance » (A).
2. Affichage public des points signalés, nécessaire au tableau de bord (A).
3. Seuils de « ce qui a changé » et de « ce qui distingue » (A, E).
4. Photos et comptes officiels des élus sur les pages publiques, au regard de la consigne « rien de personnel » (C).
5. Chargement des nuances politiques et des sièges ; nuance comme simple contexte, jamais croisée ; palette par
   blocs (C).
6. Ordre de développement ci-dessous.
7. Presse locale, investissements publics, vie des entreprises (I) : médias retenus, entreprises nommées ou non.

## Ordre proposé

| Ordre | Atout | Dépend d'une décision | Effort |
|---|---|---|---|
| 1 | Tableau de bord, sans coloration des atouts et vigilances (tendances, positions, échéances) | Non pour cette version | Moyen |
| 2 | Ce qui distingue le territoire | Seuils (3) | Faible |
| 3 | Qui décide : organigramme, compétences, majorité et opposition | Nuances (5) pour la couleur | Moyen |
| 4 | Carte à zoom progressif, avec équipements et monuments | Non | Élevé |
| 5 | Coloration des atouts et vigilances dans le tableau de bord | Sens et affichage (1, 2) | Faible |
| 6 | Visages et liens officiels des élus | Personnel (4) | Faible |
| 7 | Quoi de neuf depuis une date, dossier partagé | Non | Faible |
| 8 | Ce qui se construit : marchés publics, entreprises titulaires, travaux à venir, aides reçues | Entreprises nommées (7) | Élevé |
| 9 | Ce qui se crée : vie économique des entreprises | Procédures collectives (7) | Moyen |
| 10 | Ce qui se dit : presse locale par territoire et par thème | Médias et rubriques (7) | Élevé |
