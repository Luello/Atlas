# 4. L'expérience : architecture fonctionnelle, carte, contexte, interactions

## 4.1 Quatre modèles de navigation comparés

Notation : ++ très bon, + bon, − faible, −− mauvais.

| Critère | 1. Par fonctions (les sept espaces) | 2. Carte et objets | 3. Problématiques et situations | 4. Hybride proposé |
|---|---|---|---|---|
| Facilité d'apprentissage | + (menus familiers) | − (il faut savoir quoi regarder) | ++ (on part de sa question) | + |
| Fluidité des parcours | −− (on change d'espace à chaque étape) | + | + | ++ |
| Charge cognitive | − (sept portes, où est quoi ?) | − (tout est possible, rien n'est guidé) | + | + |
| Interactions nécessaires | − | + | + | ++ |
| Conservation du contexte | −− (chaque espace a le sien) | ++ (la carte reste) | + | ++ |
| Découvrabilité | + | −− | + (pour les questions prévues) | + |
| Pertinence pour les métiers | + pour l'analyste, − pour la secrétaire de mairie | + pour l'analyste | ++ pour tous | ++ |
| Ajout de fonctions | − (un espace de plus à chaque fois) | + | − (une question de plus à chaque fois) | ++ (une capacité sert partout) |
| Conséquences techniques | Modules parallèles, duplication | Carte et objets génériques | Contenus à écrire question par question | Carte, objets et contexte génériques ; questions comme contenus |

**Ce que je retiens.** La carte et les objets forment la **charpente** : ils sont toujours là et ils gardent le
contexte. Les questions sont l'**entrée** et le guide : on part de « qui porte la mobilité ici ? ». Les fonctions
(comparer, analyser, garder, produire) sont des **outils transversaux**, disponibles partout, jamais des espaces.

## 4.2 L'architecture recommandée : trois espaces, des capacités transversales

| Espace | Ce qu'on y fait | Existe déjà comme |
|---|---|---|
| **La salle** | Tout le travail sur le territoire : la carte, les questions, les objets, l'analyse, la comparaison | Onglet Carte (salle des cartes) |
| **Mes dossiers** | Retrouver, partager et reprendre un travail ; produire un document | Kits « Produire » (sans compte) |
| **Sources et méthode** | Référentiels, sources, indicateurs, méthodes, qualité, mises à jour | Page « Sources et méthode » |

Plus tard, un quatrième espace : **Administration**, pour l'organisation, les membres, les droits et les pièces
internes.

**Les capacités transversales**, accessibles depuis n'importe quel contexte :

- une **recherche unifiée** (Ctrl K) : lieux, adresses, institutions, élus, équipements, questions, indicateurs ;
- **comparer** ;
- **épingler dans un dossier** ;
- **exporter avec la preuve** (source, millésime, calcul) ;
- le **temps** (frise) ;
- les **lentilles** : compétences, acteurs, finances, risques ;
- les **outils d'analyse spatiale** ;
- la **provenance** derrière chaque « ? ».

**Les sept espaces de tes documents, et où ils vont** :

| Espace proposé | Où il va | Pourquoi |
|---|---|---|
| Explorer | La salle, disposition « Explorer » | C'est l'état par défaut de la salle |
| Analyser | La salle, dispositions « Diagnostiquer » et « Comparer » | L'analyse doit rester sur la carte (tes documents le disent) |
| Comprendre les compétences | Une lentille de la salle et les fiches d'institution | Un espace séparé couperait le lien entre le problème et qui peut agir, alors que c'est la valeur même d'Atlas |
| Décider | La salle, disposition « Préparer », adossée à un dossier | Une décision se prépare sur un lieu, avec des options gardées |
| Piloter | Plus tard, un espace de suivi alimenté par des données internes | Sans données internes, l'espace serait vide (dossier 1) |
| Mes travaux | Mes dossiers, plus l'épingle partout | Garder doit être possible à tout moment, pas seulement dans un espace |
| Référentiels et données | Sources et méthode | Existe |

## 4.3 L'écran de la salle

Une structure fixe. Seul le contenu du panneau change selon la tâche (4.9).

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ ATLAS  Côte-d'Or › CC du Montbardois › Montbard ▾   [Ctrl K  Lieu, institution, question…]           │
│        Période 2023 ▾   Comparé à : 30 communes semblables ▾   Dossier : Vieillissement ▾   Exporter │ ← contexte
├──────────┬────────────────────────────────────────────────────────────┬──────────────────────────────┤
│ QUESTIONS│                                                            │ PANNEAU                      │
│ Démogr.  │                                                            │ ① Synthèse : la réponse en   │
│ › Qui    │                       CARTE                                │   une phrase, 3 chiffres     │
│   vieillit│        (une couche en aplat, au plus une couche          │   marqués selon leur nature  │
│ › …      │         de symboles, des calques de périmètre)            │ ② Explication : évolution,   │
│ LENTILLES│                                                            │   écarts, facteurs, acteurs  │
│ ○ Compét.│                                    ┌───────────────┐       │ ③ Exploration : données,     │
│ ○ Acteurs│                                    │ survol : nom, │       │   méthode, millésimes,       │
│ ○ Finances│                                   │ valeur, écart │       │   limites, provenance        │
│ ○ Risques│   ┌──────────┐                     └───────────────┘       │ ─────────────────────────    │
│ OUTILS   │   │ légende  │                                             │ OÙ ? POURQUOI ? QUELLES      │
│ ◻ Sélect.│   └──────────┘                                             │ DÉCISIONS ? (liens)          │
├──────────┴────────────────────────────────────────────────────────────┴──────────────────────────────┤
│ TEMPS  1968 ─────────────────────────────── 2023 ●───────── 2070 (projection, département)           │ ← frise
└──────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

- **Ordinateur (1 280 px et plus)** : trois colonnes. Le panneau fait 360 à 480 px, élargissable pour l'analyse.
- **Tablette (768 à 1 279 px)** : le rail des questions se replie en barre d'icônes ; le panneau passe par-dessus la
  carte.
- **Téléphone (moins de 768 px)** : la carte en haut ; le panneau en feuille qui se tire du bas (trois hauteurs) ;
  les questions en liste déroulante. C'est déjà le comportement de l'onglet Carte à 375 px, sans défilement de la
  page.

**Les trois niveaux de lecture** de tes documents correspondent aux trois blocs du panneau. Les trois questions (où,
pourquoi, quelles décisions) ferment le panneau. La troisième ne recommande rien : elle renvoie vers les
compétences, les obligations et les dispositifs concernés.

## 4.4 Le zoom sémantique

Changer d'échelle change ce qu'on voit, pas seulement la taille.

| Échelle | Objets montrés | Indicateurs | Capacités | Données (état) |
|---|---|---|---|---|
| **France, région** | Départements, régions | Agrégats, parts | Situer le département | Référentiel complet ; valeurs à publier |
| **Département** | Intercommunalités et communes en aplat ; grands équipements | Taux et densités par commune | Comparer, repérer les écarts | Côte-d'Or : complet |
| **Intercommunalité** | Communes ; syndicats et périmètres fonctionnels en calques | Idem ; comptes du groupement | Qui exerce quoi, mutualisation | Complet |
| **Commune** | IRIS (villes découpées) ou carreaux de 200 m ; équipements ; zonages | Valeurs communales ; IRIS ; carreaux | Diagnostic, populations concernées | IRIS et carreaux chargés ; zonages à charger |
| **Quartier, IRIS** | Carreaux, équipements, arrêts, plan | Valeurs IRIS | Desserte, accessibilité | IRIS chargés |
| **Rue, parcelle, bâtiment** | Plan BD TOPO, bâti, parcelles, zones du PLU | Aucun indicateur statistique (secret, sens) | Contraintes d'un projet | BD TOPO chargée ; cadastre et urbanisme à charger |
| **Équipement** | L'objet et sa zone de desserte | Population desservie (carreaux), distance | Implantation | À construire |

**Les périmètres qui ne s'emboîtent pas** (syndicats, aires d'attraction, bassins de vie, zones d'emploi,
circonscriptions, secteurs scolaires quand ils sont publiés) sont des **calques de périmètre**. Chacun peut devenir le
lieu de travail : « tous les indicateurs pour le syndicat des eaux X », calculés à partir des communes ou des
carreaux, avec sa règle d'agrégation.

**Les géographies à façon** : on dessine ou on sélectionne des communes ou des IRIS ; la sélection devient un lieu
nommé, gardé dans le dossier.

## 4.5 Les représentations : quand, et à quelles conditions

| Représentation | Quand l'utiliser | Limites | Règles de lisibilité |
|---|---|---|---|
| **Aplat (choroplèthe)** | Taux, parts, densités, écarts | **Jamais pour un effectif** : une grande commune paraît « forte » par sa taille. Le découpage change la lecture (effet du découpage spatial). | 5 à 7 classes ; seuils dits et stables quand on change de lieu ; palette divergente pour un écart à une référence ; « non diffusé » en hachures, pas en couleur |
| **Symboles proportionnels** | Effectifs : population, emplois, montants | Chevauchements | Surface proportionnelle ; contour fin ; au plus une couche de symboles. **Contraire à ta règle « jamais de ronds » : décision D5.** |
| **Points et regroupements** | Lieux : équipements, établissements, projets | Un regroupement cache la répartition | Grouper au-delà de 50 points visibles ; le nombre s'affiche sur le groupe |
| **Carreaux de 200 m** | Répartition fine de la population et des revenus | Secret des petits effectifs : l'INSEE regroupe les carreaux de moins de 11 ménages (à revérifier dans la documentation de S351) | Carreaux officiels plutôt qu'hexagones arbitraires : on n'invente pas un découpage |
| **Zones d'influence** | — | Les polygones de Voronoï supposent qu'on va au plus proche à vol d'oiseau. C'est faux, et trompeur. | À éviter. Préférer les isochrones ou les ressorts officiels. |
| **Isochrones** | Accessibilité à un équipement, en minutes, par mode | Dépend du réseau et du mode ; ignore la congestion | Trois seuils au plus ; mode et source dits |
| **Flux origine-destination** | Domicile-travail, migrations résidentielles | Illisible au-delà de quelques dizaines de flux ; secret sur les petits flux | Les 15 premiers flux, avec un seuil affiché ; épaisseur proportionnelle |
| **Réseaux** | Lignes de transport, routes | — | Hiérarchie de traits ; fréquence en épaisseur |
| **Densité lissée** | — | Fabrique un continu qui n'existe pas sur de petits effectifs | À éviter. Les carreaux font mieux. |
| **Bivariée** | Deux variables liées (part des 75 ans et accessibilité aux médecins) | Lecture difficile ; elle suggère une causalité | 3 × 3 classes au plus ; légende en matrice ; avertissement « association, pas cause » |
| **Temporelle** | Évolutions | Une animation se lit mal et ne s'imprime pas | Petits multiples (une carte par date) ou carte des écarts ; l'animation reste une aide, avec pause |
| **3D** | Forme urbaine au palier des rues : hauteur du bâti | Ne sert pas la statistique ; coûte cher à l'affichage | Uniquement le bâti, au plus fort zoom. **Jamais de statistique en relief.** |

## 4.6 Le contexte de travail partagé

| Élément | Portée | Dans l'adresse | Gardé dans un dossier | Remis à zéro par |
|---|---|---|---|---|
| Lieu principal | Global | Oui | Oui | Le fil d'Ariane |
| Lieux sélectionnés (multi) | Global | Oui (liste courte) | Oui | Échap |
| Emprise visible | Vue | Non | Oui (vue gardée) | Recadrer |
| Échelle d'analyse | Global | Oui | Oui | — |
| Période et millésimes | Global | Oui | Oui (avec la version des données) | « Dernière année » |
| Question | Global | Oui | Oui | — |
| Couches et calques actifs | Question | Oui | Oui | Choisir une autre question |
| Filtres | Vue | Oui | Oui | Effacer les filtres |
| Objet ouvert (fiche) | Global | Oui | Oui | Fermer |
| Indicateurs étudiés | Question | Oui | Oui | — |
| Territoires de comparaison | Global | Oui | Oui | « Semblables » par défaut |
| Disposition (tâche) | Global | Oui | Oui | « Explorer » |
| Dossier actif | Session | Non | — | Changer de dossier |
| Hypothèses d'analyse | Dossier | Non | Oui | — |
| Survol | Éphémère | Non | Non | — |

**Le mécanisme**, en sept règles :

1. **Un seul état de contexte**, tenu dans un magasin unique côté navigateur (les « runes » de Svelte 5).
2. **Les vues ne modifient pas l'état directement** : elles émettent des intentions (« sélectionner 21425 »,
   « période 2019 »). Le magasin les applique, puis toutes les vues se recalculent à partir de lui. Ce flux à sens
   unique supprime les dépendances circulaires : aucune vue n'écrit ce qu'une autre vue a dérivé.
3. **Le survol est hors de l'état partagé** : il met en évidence, sans rien recalculer.
4. **Les requêtes ont une clé** (jeu de données, paramètres). Deux vues qui demandent la même chose partagent la
   réponse. Une requête dépassée par un nouveau choix est annulée.
5. **Les conflits de filtres ont un ordre de priorité** : la question pose des filtres par défaut, l'utilisateur les
   remplace, la comparaison s'y ajoute. Le bandeau de contexte montre toujours les filtres en vigueur.
6. **Les états incompatibles sont dits, jamais masqués.** Exemple : « cet indicateur n'existe pas à l'IRIS » → la
   vue l'explique et propose l'échelle la plus proche.
7. **Reprendre une analyse.** Un dossier garde le contexte **et la version des données**. En le rouvrant, Atlas
   propose de rester sur la version d'origine ou de passer à la dernière, en montrant ce qui a changé entre les deux.

L'adresse de la page porte déjà une partie de ce contexte (`?m=…&q=…&c=…`). On l'étend, et une analyse se partage
par un lien.

## 4.7 La grammaire d'interaction

| Geste | Sur | Effet immédiat | Effet sur le contexte | Historique du navigateur |
|---|---|---|---|---|
| Survol | Territoire, lieu, barre d'un graphique | Mise en évidence partout ; valeur dans le bandeau de côté (ta règle du 15 novembre) | Aucun | Non |
| Clic | Territoire | Le territoire est sélectionné ; le panneau montre sa réponse à la question | Sélection | Remplace |
| Double-clic ou « Entrer » | Territoire | On zoome et le territoire devient le lieu principal | Lieu, échelle | **Ajoute** (le retour arrière fonctionne) |
| Maj + clic, ou lasso | Territoires | Sélection multiple | Sélection | Remplace |
| Clic | Lieu ou objet (équipement, institution) | Fiche de l'objet dans le panneau ; son périmètre en évidence sur la carte | Objet ouvert | Ajoute |
| Clic sur une catégorie | Graphique ou tableau | Les territoires concernés s'allument sur la carte, le reste s'estompe | Filtre | Remplace |
| Brossage | Frise du temps | Période choisie ; toutes les vues compatibles suivent | Période | Remplace |
| Molette, pincement | Carte | Zoom sémantique (4.4), sans Ctrl (ta règle) | Échelle seulement si un seuil est franchi | Non |
| Activation | Couche ou calque | La légende et la lecture de la couche s'ouvrent dans le panneau | Couches | Remplace |
| Épingle | Tout élément | Ajouté au dossier, avec sa preuve | Dossier | Non |
| Échap | — | Ferme ce qui est ouvert, puis vide la sélection | — | Non |
| Clavier | Carte | Tabulation entre les territoires dans l'ordre de la liste ; Entrée pour entrer | Idem clic | Idem |

## 4.8 Les états

| État | Ce que voit l'utilisateur |
|---|---|
| **Chargement** | La vue précédente reste affichée, estompée, jusqu'à la nouvelle. Pas d'indicateur de chargement global, pas d'écran blanc. Squelettes pour un premier affichage. |
| **Vide** | Une phrase et une suite : « Aucun équipement de ce type dans la commune. Le plus proche : … à 12 km. » |
| **Erreur** | Ce qui n'a pas marché, ce qui reste juste, et un bouton pour réessayer. Le reste de la salle continue de fonctionner. |
| **Donnée indisponible** | Les sept états, avec leur raison en clair (existe). |
| **Comparaison impossible** | Pourquoi (« les communes de moins de 2 000 habitants n'ont pas cette donnée »), et ce qui est comparable à la place. |
| **Permission** | Dans l'atelier : ce qui est réservé, et à qui demander. Jamais de bouton qui mène à un refus. |
| **Données mises à jour** | Bandeau discret : « Nouveau millésime depuis votre dernière visite » ; on peut voir ce qui a changé. |

## 4.9 Une interface qui s'adapte à la tâche, sans devenir imprévisible

Je recommande des **dispositions choisies par l'utilisateur** dans le bandeau de contexte, plutôt que des
compositions automatiques ou des tableaux de bord personnalisables. La charpente ne bouge pas : contexte en haut,
carte au centre, panneau à droite, temps en bas. Seul le panneau change.

| Disposition | Carte | Panneau | Outils mis en avant | Sortie |
|---|---|---|---|---|
| **Explorer** (par défaut) | Dominante | Synthèse | Recherche, questions | — |
| **Diagnostiquer** | Moitié | Synthèse et explication, graphiques synchronisés | Temps, comparaison | Extrait de diagnostic |
| **Comparer** | Deux cartes côte à côte, ou une carte des écarts | Tableau des territoires choisis | Sélection multiple | Tableau sourcé |
| **Acteurs** | Périmètres de compétence | Graphe ou matrice, fiche d'institution | Lentille compétences | Matrice de responsabilités |
| **Finances** | Aplat d'un ratio financier | Comptes, comparaison, projets financés | Période | Annexe du ROB |
| **Préparer** | Le lieu et ses contraintes | Options, critères posés par l'utilisateur, pièces | Dossier, scénario | Note de décision |
| **Suivre** (plus tard) | Opérations localisées | Calendrier, budgets, réalisations | Temps | Tableau de suivi |

## 4.10 Les règles de densité, d'accessibilité et de sobriété

- **Une couche en aplat, au plus une couche de symboles, des calques de périmètre** : c'est la traduction de
  « dense mais ordonné ».
- Au plus un graphique compact par question dans la synthèse (règle en place). Les étiquettes sont discrètes ; le
  survol se lit sur le côté.
- **Une famille, une couleur, un pictogramme** (grammaire de la référence n° 4) : les couleurs de famille sont
  réservées aux lieux, celles des palettes aux données. La provenance se lit d'un coup d'œil (officielle ou non).
- **Pour l'accessibilité (RGAA)**, chaque carte a sa liste équivalente (« voir en tableau »), triable et lisible au
  clavier. La couleur n'est jamais seule à porter une information (les traits des familles de relations le font
  déjà).
- **Écoconception (RGESN)** : rien ne se charge avant d'être demandé ; les tuiles et les valeurs sont mises en cache.
