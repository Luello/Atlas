# Maquettes de la conception v2 : ce qui est réel, ce qui est simulé

Proposition à valider par T. Ces pages ne sont pas branchées sur le site. Elles lisent les données publiées par la chaîne du prototype.
Elles ne modifient rien : ni le site, ni un registre, ni un seuil, ni une règle.

## Ouvrir les maquettes

Depuis le dossier `territoires-prototype`, lancer un serveur local :

```powershell
python -m http.server 4175 --bind 127.0.0.1
```

Ouvrir ensuite les deux pages :

- `http://localhost:4175/propositions/atlas-conception/v2/maquettes/salle.html` : la salle, avec quatre dispositions, une carte, un panneau et une frise ;
- `http://localhost:4175/propositions/atlas-conception/v2/maquettes/architecture.html` : le schéma navigable de l'architecture.

Dans Claude Code, la configuration « atlas-v2 » de `.claude/launch.json` fait la même chose. Les polices et `atlas.css` sont lus dans `site/`.
Il faut donc que `site/node_modules` soit installé (`python taches.py installer`). MapLibre GL 4.7.1 est chargé depuis unpkg.

Pour reconstruire les données après une nouvelle exécution de la chaîne :

```powershell
.venv\Scripts\python.exe propositions\atlas-conception\v2\maquettes\construire_donnees.py
```

Le script lit l'entrepôt en lecture seule (`donnees/entrepot.duckdb`) et les fichiers publiés (`donnees/sorties/site/`). Il écrit `donnees.js`, qui fait environ 4,4 Mo.

## Ce qui est réel

Les données viennent de la chaîne, sans aucune valeur ajoutée à la main.

| Élément | Provenance |
|---|---|
| Contours des 698 communes de la Côte-d'Or | entrepôt, table `brut_S002` (IGN) ; coordonnées arrondies à 4 décimales |
| Limites des intercommunalités et du département | calculées par le script à partir de ces contours (segment non partagé = limite) |
| 70 couches, leurs classes, teintes, états et secrets | `cartes/couches/*.json` ; un « non diffusé » reste hachuré, jamais remplacé par zéro |
| 7 thèmes, 27 questions, lectures en modèles de phrases | `cartes/questions.json` (registre `contenus/sous-themes.yaml`) |
| Qui exerce chaque compétence, commune par commune | `cartes/competences.json` (BANATIC, S342, et articles de loi quand aucun groupement ne la déclare) |
| Fiche et relations de la CC du Montbardois | `intercommunalites/…` et `acteurs/intercommunalites/…` ; noms des structures lus dans `acteurs/commun.json` |
| Lieux de chaque question (PMI, maisons de l'autonomie, etc.) | `cartes/acteurs.json`, ramenés en longitude et latitude par le cadre de la chaîne (`proto.cartographie.cadre`) |
| Fiches complètes de 37 communes | les 33 communes de la CC du Montbardois, plus Dijon et les trois semblables nommées de Montbard |
| Série de population, 1968 à 2023 | `series/population.json` |
| Exports PNG (carte, légende, source) et CSV (tableau de la couche) | calculés dans le navigateur à partir de la vue courante |

## Ce qui est simulé ou restreint

- **Un seul département.** L'entrepôt n'a que les contours de la Côte-d'Or. La France entière demande la décision D9 de la version 1 (tuiles nationales).
- **Aucun fond de plan.** Il n'y a pas de routes, de rivières ni de toponymes sous les communes. Le plan BD TOPO est prévu au cycle 1.
- **Recherche.** L'index est statique et embarqué : 698 communes, 19 intercommunalités et 27 questions. Les accents sont ignorés et « st » vaut « saint ». Sur le site, ce serait un index publié par la chaîne.
- **Fiches d'institution.** Seule celle de la CC du Montbardois est embarquée. Pour une autre intercommunalité, le panneau le dit et propose d'y entrer ; il ne montre jamais la fiche d'une autre institution.
- **Fiches de commune.** Hors des 37 fiches embarquées, le panneau montre la valeur de la couche et les comparaisons départementales, mais pas les enjeux ni les semblables.
- **Garder et Préparer.** Ces deux fonctions demandent un compte (arbitrage A1, atelier au cycle 2). La maquette explique la permission, sans rien enregistrer.
- **Export Word et lentilles Finances et Risques.** Ils sont visibles mais désactivés, avec leur cycle de construction.
- **Frise.** Elle règle la période des séries. Une couche à un seul millésime ne change pas quand on déplace la frise, et la note de la frise le dit.
- **Historique des compétences.** Seul le registre en vigueur est montré. Le modèle bitemporel (dates de validité de chaque relation) est proposé pour le cycle 0 bis (T0b-13).

## Choix de la maquette, à valider par T

- **Libellés des thèmes.** Le registre les donne (`contenus/dimensions.yaml`, par exemple « Économie, emploi et agriculture »). La maquette en affiche des formes courtes (« Économie et emploi »…) ; le choix est à T (V2-10).
- **Couleurs des familles de lieux.** Elles viennent de la palette catégorielle d'Atlas : cinq teintes pour onze familles. Justice et sécurité partagent une teinte, comme emploi et professions ; le pictogramme les distingue. Les trois familles d'employeurs n'ont pas de teinte propre (encre neutre).
- **Couleurs des porteurs de compétence.** Ce sont les quatre teintes choisies par Claude le 20 novembre et contrôlées pour la vision des couleurs, à valider par T (décision 47), attribuées par coloriage des voisins. Elles distinguent des structures voisines et ne disent rien d'autre. La légende le rappelle.
- **Mode « Architecture ».** Il est réservé à la maquette. Il montre, sur chaque zone de l'écran, le module et les données qui la servent (description commune : `architecture.js`).

## Fichiers

| Fichier | Rôle |
|---|---|
| `construire_donnees.py` | lit l'entrepôt et les fichiers publiés, écrit `donnees.js` |
| `donnees.js` | données embarquées (`window.ATLAS`) ; généré, à ne pas modifier à la main |
| `architecture.js` | description des modules, des étages et des zones (`window.ARCHI`), lue par les deux pages |
| `salle.html`, `salle.css`, `salle.js` | la salle : moteur de contexte unique, carte MapLibre, panneau à trois niveaux, frise, exports |
| `architecture.html` | schéma navigable ; une ancre par module (`architecture.html#CH-GRAPHE`) |
| `outils/` | scripts de vérification (puppeteer-core 23.11.1, Chrome installé) : `capturer.mjs <dossier> [filtre]` (captures et `bilan.json`), `cas.mjs` (contrôles du DOM sur des cas choisis), `debord1000.mjs` et `mesure_ligne.mjs` (débordements à 1 000 px). `npm install` dans ce dossier, puis la maquette servie sur le port 4175 |

## Vérifications faites

Les captures sont faites avec Chrome sans fenêtre (puppeteer-core, rendu WebGL logiciel), après le chargement de la
carte. Elles sont dans `captures/`, avec leur bilan (`captures/bilan.json` : durée, défilement, erreurs de script).
Dernière série : 28 novembre, après les corrections ci-dessous (14 vues, 2,6 à 11,7 s chacune, 78 s en tout ; la
série committée plus tôt le même jour donnait 2,3 à 4,4 s par vue et 39 s). Le script est `outils/capturer.mjs`.

| Vue | 1 440 px | 1 000 px | 375 px |
|---|---|---|---|
| Explorer | sans défilement, sans erreur | sans défilement, sans erreur | sans défilement, sans erreur |
| Diagnostiquer et comparer | sans défilement, sans erreur | sans défilement, sans erreur | sans défilement, sans erreur |
| Acteurs, fiche d'institution | sans défilement, sans erreur | sans défilement, sans erreur | sans défilement, sans erreur |
| Acteurs, compétences d'une commune | sans défilement, sans erreur | — | — |
| Mode Architecture | sans défilement, sans erreur | — | — |

Le schéma `architecture.html` est un document : il défile en hauteur (1 564 px à 1 440 px de large), sans défilement
horizontal.

## Défauts trouvés par la relecture, et corrigés

La spécification des éléments (`../specification-elements.md`, section 6.1) a relevé 26 écarts, en lisant le code et
les données. Ceux-ci sont corrigés et vérifiés dans le navigateur le 28 novembre :

| Écart | Correction | Vérification |
|---|---|---|
| EM1. Classes lues à partir de 1 (la chaîne les numérote à partir de 0) : la première classe paraissait sans donnée | Indice à partir de 0 partout | Ancey (classe « Moins de 70 ») est coloré ; Marcilly-Ogny (zéro) est coloré et classé ; Montbard est dans « 153 ou plus » |
| EM2. Toute institution affichait la fiche du Montbardois | Le panneau dit que la fiche n'est pas embarquée | Dijon Métropole |
| EM3. Lectures : `{nom}` non remplacé, « undefined », égalité lue « au-dessus » | Même règle que le site (`site/src/lib/server/territoire.js`) | Montbard (évolution de la population), Grignon (indice égal au seuil) |
| EM4. Une seule phrase pour tous les états | Une phrase par état, reprise de `proto/regles.py`, avec le mot du producteur | Lecture du code |
| EM5. Tableau des comparés trié par valeur d'emblée (classement non demandé) | Trié par nom à l'ouverture | Montbard, Diagnostiquer |
| EM9. « Les communes voisines » ne comparait à personne | Voisines embarquées | 11 voisines pour Montbard |
| EM10. Année et nombre de communes écrits en dur | Lus dans les données | Lecture du code |
| EM20. Deux textes pour « aucune structure déclarée » | Un seul texte | Lecture du code |
| EM21. Lien vers un dossier du code source | Texte qui dit ce que fera le site | Lecture du code |
| EM25. Titre « Comparer  à… » sans sélection | Titre sans nom | Lecture du code |
| EM26. Renvoi vers un dossier `essais/` absent | Captures et bilan dans `captures/` | Ce fichier |
| Débordement de 25 px à 1 000 px en disposition Acteurs | Les éléments du bandeau se réduisent, avec points de suspension | Capture `salle-1000-acteurs-institution` |

Les écarts EM6 à EM8, EM11 à EM19 et EM22 à EM24 restent ouverts. Ils sont décrits dans la spécification, avec la correction
attendue. Les plus importants pour la construction sont :

- EM6 : des fonctions disparaissent sous 768 px, donc au zoom de 200 % ;
- EM7 : le focus se perd à chaque action ;
- EM8 : l'adresse ne garde pas tout le contexte.

La maquette sert à juger la conception. Ces trois points sont repris dans les tests du cycle 0 bis : EM8 dans T0b-15,
EM6 et EM7 dans T0b-29.
