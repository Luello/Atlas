# Spécification des éléments de la salle (étage public)

Proposition à valider par T. Ce document spécifie, élément par élément, la salle de l'étage public (E-PUB, espace
ES-SALLE). Il utilise les codes de `referentiel-commun.md`. Il ne modifie ni le site, ni un registre, ni un seuil, ni
une règle.

## 1. Portée, conventions, degré de vérification

### 1.1 Portée

- **Dans la portée** : les 21 zones de la maquette (attribut `data-zone`) et huit fonctions sans zone propre (section
  4), dans les dispositions DI-EXP, DI-DIAG et DI-ACT.
- **Seulement pour leur état « permission »** : DI-PREP et la zone `garder` (arbitrage A1 : seul ce qui garde des
  données demande un compte).
- **Hors portée** : Mes dossiers (ES-DOSS), Sources et méthode (ES-SM) sauf les liens qui y mènent, le mode
  « Architecture » (réservé à la maquette, `salle.js:570-584`) et le bandeau jaune de la maquette.

### 1.2 Références lues

| Référence | Rôle ici | Lecture |
|---|---|---|
| `v2/maquettes/salle.html`, `salle.js` (716 lignes le 27 novembre ; 741 après les corrections du 28), `salle.css`, `architecture.js` | Référence de comportement | En entier |
| `v2/maquettes/donnees.js` et `construire_donnees.py` | Ce que la maquette embarque | Script en entier ; données contrôlées par lecture Python |
| `donnees/sorties/site/` (fichiers publiés par la chaîne) | Sources exactes des éléments | Contrôles ciblés (forme des valeurs, états, classes, lectures) |
| `proto/regles.py`, `proto/cartographie.py`, `proto/publication.py` | Sept états, classes, mots des états | Recherches ciblées |
| `site/src/lib/composants/SalleDesCartes.svelte` (5 841 lignes) | Comportement actuel du site | Recherches ciblées : clavier, pointeur, molette, survol, légende, adresse, onglets, téléphone |
| `site/src/lib/composants/Recherche.svelte`, `site/src/routes/+layout.svelte`, `site/src/lib/texte.js` | Recherche et CSV du site | Recherche en entier ; le reste par recherches |
| `04-experience.md` (version 1) | Contexte partagé, grammaire, états, dispositions | En entier |

**Date de la maquette décrite.** Le corps de ce document décrit la maquette du 27 novembre. Les renvois
`salle.js:NNN` suivent sa numérotation d'alors (716 lignes). Les écarts corrigés le 28 novembre (section 6.1)
sont marqués « corrigé (EMn) » là où le document disait « M échoue » ; les autres « M échoue » restent ouverts.
Les numéros de ligne n'ont pas été relevés à nouveau sur la version corrigée.

### 1.3 Degré de vérification

- **Lu dans le code** : toute affirmation suivie d'un renvoi `salle.js:NNN` ou `SalleDesCartes.svelte:NNN`.
- **Vérifié sur les données** : les cas de test de 1.8 et les écarts sur les classes, les lectures et les voisines
  ont été contrôlés dans `donnees.js` et `donnees/sorties/site/`.
- **Non vérifié** : aucun navigateur n'a été lancé pour ce document (consigne : aucun serveur). Le comportement interne
  de MapLibre GL 4.7.1 n'a pas été lu dans son code. Ces points portent la mention **« à vérifier »** et sont repris
  en section 7.

### 1.4 Gestes (arbitrage C4, accepté)

- **Clic** sur un territoire : il est **sélectionné**. Le lieu principal ne change pas.
- **Changer de lieu** : bouton « Entrer » du panneau, ou touche Entrée quand la carte a le focus. Le fil d'Ariane
  sert à remonter.
- **Téléphone** : toucher = sélectionner ; la feuille du bas montre la commune et propose « Entrer ».
- **Pas de double-clic** : la maquette le désactive (`salle.js:185-186` le 27 novembre, `200-201` après correction). Aucune fonction n'en dépend.
- **Maj + clic** : ajoute un territoire à la comparaison (CA-CMP). Au toucher et au clavier, le bouton « Comparer »
  du panneau fait la même chose : aucun geste n'est seul à porter une fonction.
- **Échap** : ferme ce qui est ouvert (dialogue, menu, liste de recherche, lieu ouvert), puis efface le filtre de
  classe, puis la sélection. Un seul niveau par appui.
- **Aucun raccourci d'un seul caractère actif sur toute la page** (critère WCAG 2.1.4) : les chiffres, `l` et `c` ne
  sont actifs qu'au focus de la carte ou de son panneau ; Ctrl K ouvre la recherche partout, « / » seulement au focus
  de l'en-tête. Proposé, à valider par T (V2-30) : le site actuel les active sur toute la page.

### 1.5 Textes d'état communs

Chaque fiche renvoie à ces codes, ou donne son propre texte quand il diffère.

| Code | Quand | Ce que voit l'utilisateur | Ce qu'entend un lecteur d'écran |
|---|---|---|---|
| CHG-1 | Premier affichage d'une zone | Squelette aux dimensions finales (blocs `--surface-sourde`, sans animation) | « Chargement de {objet}. » (zone d'annonce polie) |
| CHG-2 | Nouveau choix pendant qu'une zone est déjà remplie | La vue précédente reste, estompée (opacité 0,5) ; `aria-busy="true"` sur la zone ; après 1 s, ligne « Chargement de {objet}… » | Rien avant 1 s ; puis la ligne |
| ERR | Fichier introuvable, réseau coupé, JSON illisible | « {Objet} n'a pas pu être chargé. Le reste de la salle fonctionne. » et bouton « Réessayer » (même requête, même clé) | Le texte, en annonce polie |
| PERM | Fonction qui garde des données | « {Fonction} demande un compte : {raison}. L'atelier ouvre au cycle 2 (ProConnect). Sans compte, vous pouvez : {liste}. » | Le titre du dialogue |
| NA | État sans objet pour l'élément | Une ligne dans la fiche : « ne s'applique pas », et pourquoi | — |

Règles communes : pas d'indicateur de chargement global ; pas d'écran blanc ; une requête dépassée par un nouveau
choix est annulée (règle 4 du contexte, v1 4.6) ; une erreur n'efface jamais une valeur déjà affichée et juste.

### 1.6 Les sept états d'une valeur (RG17, `proto/regles.py:19-37`)

La couche publiée ne porte pas le code de l'état. Elle porte soit `{k, t, v}` (valeur, avec parfois `o`), soit
`{m}` (le mot de l'état). Mots publiés : `proto/cartographie.py:30-31` et `proto/publication.py:956-964`.

| État | Dans `cartes/couches/<id>.json` | Carte | Chiffre du panneau | Phrase (modèle `PHRASES_ETAT`) | CSV, colonne `etat` |
|---|---|---|---|---|---|
| valeur | `{k, t, v}` | Teinte de la classe `k` | `t` et l'unité | Lecture de la couche (1.7) | `valeur` |
| zéro | `{k, t, v}` avec `v = 0` (`t` vaut « 0 » ou « 0,0 ») | Teinte de la classe `k`, **jamais** hachuré ni gris | « 0 » et l'unité | « Aucun cas recensé. » ajouté à la lecture | `zero` |
| secret | `{m: "Secret statistique"}` | Hachures en traits | « — » et le mot | « Non diffusé pour protéger la vie privée : trop peu de ménages ou de logements. » | `secret` |
| non diffusé à cette maille | `{m: "Non diffusé"}`, `{m: "Moins de 20 cas"}`, `{m: "Moins de 20 salariés"}` | Hachures en traits | « — » et le mot | « Trop peu de cas pour publier une valeur sûre à cette échelle. » | `non_diffuse_maille` |
| hors couverture | `{m: "Hors du champ"}` | Pointillés sur fond `--donnees-sans` | « — » et le mot | « Cette source ne couvre pas ce territoire. » | `hors_couverture` |
| pas encore disponible | `{m: "Pas encore disponible"}`, ou couche absente | Pointillés | « — » et « Pas encore disponible » | « Pas encore disponible. » et la raison en clair | `pas_encore_disponible` |
| sans objet | `{m: "Sans objet"}` | Pointillés | « — » et le mot | « Sans objet pour ce territoire. » | `sans_objet` |

- **Un zéro n'est jamais un secret** : il est classé et coloré comme toute valeur. Contrôle sur les données : la
  couche `vacance-de-plus-de-deux-ans-dans-le-parc-prive` publie Charmes (21146) à `{k: 0, t: "0,0"}` et Agencourt
  (21001) à « Secret statistique ».
- **Le secret du producteur est repris tel quel** (RG42) : le mot publié est affiché sans reformulation.
- **Deux motifs, pas un** (choix de cette spécification, à valider par T) : traits pour une valeur qui existe mais
  n'est pas publiée (secret, non diffusé) ; points pour l'absence de valeur ici (hors couverture, pas encore
  disponible, sans objet). La méthode publiée dans chaque couche dit déjà « Secret ou valeur non diffusée :
  hachures ». Le site, lui, réserve les traits au seul « Secret statistique » (`SalleDesCartes.svelte:577`).
- **Mot non rattaché** : « Aucune exploitation » (`proto/publication.py:695`, 34 valeurs) n'appartient à aucun des
  sept états. À vérifier avec T : catégorie ou état « zéro ».
- **Fiabilité** (RG22) : le champ `o` (par exemple « 153 personnes · indicatif ») se montre au survol et sous le
  chiffre de la synthèse. Les trois mots sont « Fiable », « À interpréter avec prudence », « Indicatif »
  (`proto/regles.py:29`).

### 1.7 Classes et lectures

- **Les classes commencent à 0.** `k` est l'indice dans `classes` : `classer()` compte les seuils franchis
  (`proto/cartographie.py:272-273`) ; le site lit `classes.classes[v.k]` (`SalleDesCartes.svelte:576`). Dans les
  données embarquées, `indice-de-vieillissement` a des `k` de 0 à 4 (103 communes en 0).
- **Lecture d'une couche** : `cartes/questions.json` → `lectures[<couche>] = {seuil, dessus, dessous}`. Le texte
  contient `{nom}`, à remplacer par le nom du territoire. Au-dessus du seuil : `dessus` ; au-dessous : `dessous` ;
  égal au seuil : aucune lecture (comportement du site, `site/src/lib/server/territoire.js:149`). Douze couches ont
  une lecture ; sept contiennent `{nom}` ; cinq n'ont qu'un côté (`dessus` seul pour
  `part-des-forets-et-milieux-semi-naturels`, `part-des-menages-d-une-personne`, `part-des-terres-agricoles`,
  `part-des-territoires-artificialises` ; `dessous` seul pour `taux-d-epargne-brute`) : de l'autre côté, aucune
  lecture. M écrivait alors « undefined » à la fin de la phrase (`salle.js:103`) : corrigé (EM3).

### 1.8 Tests : types et jeu de référence

Types : **U** (unitaire, fonction pure du moteur ou des phrases), **C** (composant : DOM rendu depuis un état donné),
**E** (bout en bout dans un navigateur), **A** (accessibilité : axe-core, puis passage manuel au lecteur d'écran
NVDA avec Firefox et VoiceOver avec Safari sur iOS). Toutes les entrées viennent des fichiers publiés : aucune valeur
inventée.

| Cas | Territoire | Couche | Valeur publiée | Attendu |
|---|---|---|---|---|
| CT1 | Montbard (21425) | `indice-de-vieillissement` | `{k: 4, t: "193"}` | Classe « 153 ou plus » |
| CT2 | CC du Montbardois (242101491) et Côte-d'Or | même couche | 174 et 100 | Deux chiffres de la synthèse |
| CT3 | Ancey (21013) | même couche | `{k: 0, t: "51"}` | Classe « Moins de 70 », teinte de la première classe |
| CT4 | Aloxe-Corton (21010) | même couche | `{m: "Non diffusé"}` | Traits ; « Non diffusé » |
| CT5 | Charmes (21146) | `vacance-de-plus-de-deux-ans-dans-le-parc-prive` | `{k: 0, t: "0,0"}` | Teinte de la classe 0 ; « 0,0 » |
| CT6 | Agencourt (21001) | même couche | `{m: "Secret statistique"}` | Traits ; mot repris tel quel |
| CT7 | Montigny-sur-Aube (21432) | `capacite-de-desendettement` | `{m: "Hors du champ"}` | Points ; « Hors du champ » |
| CT8 | Montbard | compétence `habitat` | `null` dans `par_commune` | « Aucune structure ne la déclare ici dans le registre » |
| CT9 | Montbard | compétence `eau` | deux porteurs (liste) | « Plusieurs structures », les deux nommées |

### 1.9 Forme des fiches

Chaque élément a la même liste de rubriques, dans le même ordre. « M » signale ce que fait la maquette, lu dans son
code. Quand la spécification reprend la maquette sans changement, la rubrique le dit.

## 2. Le bandeau de contexte

### 2.1 `contexte` : le bandeau

| Rubrique | Spécification |
|---|---|
| Rôle | Montrer en permanence le contexte en vigueur (règle 5 de v1 4.6) : lieu, recherche, disposition, période, comparaison, et les sorties (garder, exporter). |
| Données et source | État de contexte (4.1). Période : champ `periode` de `cartes/couches/<couche>.json` (par exemple « 2023 » pour `indice-de-vieillissement`). En DI-ACT : « Registre des groupements : BANATIC » (S342). Aucune date écrite en dur. |
| Module | PU-CTX |
| Chargement | La structure s'affiche sans attendre. Seule la période attend la couche : « Période : … » (CHG-2). |
| Vide | Ne s'applique pas : il y a toujours un contexte (valeurs par défaut en 4.1). |
| Erreur | Couche illisible : « Période : non disponible ». Le reste du bandeau fonctionne. |
| Indisponible | Couche sans `periode` : « Période : non publiée ». |
| Permission | Ne s'applique pas au bandeau ; voir `garder` (2.5) et DI-PREP (2.4). |
| Souris | Le bandeau n'a pas de geste propre. La marque « Atlas » est un lien vers `?` : retour à l'état par défaut, page rechargée (fonctionne sans script). |
| Clavier | Ordre de tabulation : lien d'évitement « Aller à la carte », marque, fil d'Ariane, recherche, onglets des dispositions (un seul arrêt), « Comparé à », Garder, Exporter, puis le rail. La période n'est pas un arrêt (texte). |
| Toucher | Sous 768 px : ligne 1 = marque et recherche ; ligne 2 = deux listes (disposition, question). **Spéc. :** rien ne disparaît. Le fil devient un bouton « ‹ {parent} » ; période et comparaison passent dans l'en-tête de la feuille ; Garder, « Voir en tableau » et les calques passent dans un menu « Plus » (à valider par T). M : ariane, période, « Comparé à » et Garder sont masqués (`salle.css:181`). |
| Contexte et historique | Le bandeau lit l'état ; il n'en écrit aucune partie lui-même. |
| Liens | Tous les éléments lisent le même état ; chaque item renvoie à sa fiche (2.2 à 2.6, 4.3). |
| Accessibilité | `<header>` (repère « bannière »). La période ne doit pas dépendre de l'attribut `title` (M : `salle.html:48`), illisible au clavier : le texte visible suffit. Zoom 200 % sur un écran de 1 440 px : la page passe sous 768 px CSS ; chaque fonction doit rester atteignable (critères WCAG 1.4.4 et 1.4.10). |
| Test | E : ouvrir `?d=explorer&t=population&q=ages&c=indice-de-vieillissement&l=d:21` à 1 440 × 900 → « Période : 2023 », « Comparé à : communes semblables », Garder, Exporter visibles. E : même adresse à 375 × 812 → période, comparaison, Garder et « Voir en tableau » atteignables en deux gestes au plus. A : axe-core sans violation. |
| Écart avec le site | `SalleDesCartes.svelte` n'a pas de bandeau de contexte. Il a un bandeau de jauges par thème et la recherche est dans l'en-tête de la page. |
| Cycle | C0b (CA-CTX). |

### 2.2 `ariane` : le fil du lieu principal

| Rubrique | Spécification |
|---|---|
| Rôle | Dire où l'on est (le lieu principal) et permettre de remonter d'un ou plusieurs niveaux. |
| Données et source | **Spéc. :** champ `fil` de la fiche publiée (`communes/<code>-<slug>.json`, `intercommunalites/<siren>-<slug>.json`). Vérifié pour Montbard : France, Bourgogne-Franche-Comté, Côte-d'Or, CC du Montbardois, Montbard. M : fil reconstruit à partir de `l` ; noms de la France et de la région écrits dans le script (`salle.js:288-294`). |
| Module | PU-CTX |
| Chargement | La fiche n'est pas encore là : le fil se construit depuis l'index des communes (commune → intercommunalité, champ `epci` des contours). Jamais de fil vide. |
| Vide | Ne s'applique pas : le fil contient au moins « Côte-d'Or ». |
| Erreur | Fiche illisible : même repli que le chargement, sans message (le fil reste juste). |
| Indisponible | France et région : texte simple, pas un bouton, avec un texte pour les lecteurs d'écran « (pas encore disponible : un seul département chargé) ». La France entière dépend de la décision D9 de la version 1. |
| Permission | Ne s'applique pas (public). |
| Souris | Clic sur un parent : intention `lieu` ; le lieu principal change ; la carte se recadre en 600 ms (0 ms si mouvement réduit). Le dernier élément n'est pas cliquable. |
| Clavier | Tab sur chaque parent ; Entrée ou Espace l'active. |
| Toucher | Toucher = clic. Sous 768 px : bouton « ‹ {parent le plus proche} » (M : fil masqué, `salle.css:181` ; seul le retour du navigateur permet de remonter). |
| Contexte et historique | Écrit `l`. **Ajoute** une entrée d'historique (`salle.js:71`). La sélection `s` reste. |
| Liens | Carte (trait `principal` de 3,2 px en `--action`, `salle.js:157-158`, et recadrage) ; panneau (« Entrer » disparaît quand `l` est la commune choisie) ; lieux de la question (filtre par zone, 4.5) ; recherche (qui écrit aussi `l`). |
| Accessibilité | `<nav aria-label="Lieu principal">` et `<ol>` ; `aria-current="location"` sur le dernier. Après un changement : annonce « Lieu principal : {nom}. » (M : annoncé seulement depuis « Entrer » et Entrée, `salle.js:281` et `654`). Zoom 200 % : M coupe le fil sans points de suspension (`salle.css:24`) ; **spéc. :** retour à la ligne, ou points de suspension avec le nom complet dans le nom accessible. |
| Test | U : fil de `c:21425` = [France, Bourgogne-Franche-Comté, Côte-d'Or, CC du Montbardois, Montbard]. E : depuis `l=c:21425`, clic sur « CC du Montbardois » → `l=e:242101491` dans l'adresse, `history.length` + 1 ; retour arrière → `l=c:21425` et carte recadrée sur Montbard. |
| Écart avec le site | Le site change de page pour changer de niveau (`goto`, `SalleDesCartes.svelte:747`) ; le fil est dans la fiche ancrée. |
| Cycle | C0b. |

### 2.3 `recherche` : la recherche unifiée (CA-RECH)

| Rubrique | Spécification |
|---|---|
| Rôle | Trouver un lieu, une institution ou une question ; plus tard des adresses, des équipements, des élus. |
| Données et source | **Spéc. :** `recherche.json` publié (champs `n` nom, `c` code, `t` type : commune, ancienne, epci, departement, theme, indicateur ; `s` slug, `e` intercommunalité, `p` population, `cp` codes postaux, `a` commune actuelle d'une ancienne commune), plus les 27 questions de `cartes/questions.json` (à ajouter à l'index par CH-PUB). M : index embarqué de 698 communes, 19 intercommunalités et 27 questions (`salle.js:550-554`), sans anciennes communes ni codes postaux. |
| Module | PU-RECH |
| Chargement | L'index se charge au premier focus du champ, pas avant (H2, comme `Recherche.svelte:17-30`). Saisie avant l'arrivée : une option inerte « Recherche en cours… » ; la saisie est gardée et cherchée à l'arrivée. |
| Vide | Moins de 2 caractères : pas de liste. Aucun résultat : option inerte « Aucun lieu, aucune institution ni question pour « {saisie} » », puis « Essayez le nom de la commune, son code postal ou son code officiel. » M : « Aucun lieu ni question » (`salle.js:564`). |
| Erreur | Index illisible : « La recherche n'a pas pu être chargée. » et « Réessayer ». La carte reste utilisable. |
| Indisponible | Types pas encore indexés (adresses BAN, équipements, élus) : le message « aucun résultat » dit ce que l'index contient. |
| Permission | Ne s'applique pas (public). |
| Souris | Clic sur une option : l'action du type (ligne « Contexte ») ; champ vidé ; liste fermée. M : choix au `mousedown` pour devancer la perte du focus (`salle.js:711`). Clic hors de la recherche : liste fermée (`salle.js:646`). |
| Clavier | Ctrl K ou Cmd K (`salle.js:694`) et « / » hors d'un champ (`site/src/routes/+layout.svelte:23`) donnent le focus au champ. ↓ et ↑ parcourent les options en boucle (`aria-activedescendant`). Entrée choisit l'option active, sinon la première. Échap : 1er appui ferme la liste, 2e vide le champ (comme `Recherche.svelte:117-121` ; M ferme seulement). |
| Toucher | Toucher le champ ouvre le clavier ; toucher une option la choisit. **Spéc. :** choix au `pointerdown`, pas au `mousedown` (M : au toucher, l'ordre des événements de compatibilité est à vérifier). |
| Contexte et historique | Commune : `s` = code et `l` = `c:<code>` (remplace puis ajoute). Intercommunalité : `s` = `e:<siren>` et `l` = `e:<siren>` (ajoute) ; M ne change `s` que pour la CC du Montbardois (`salle.js:552`). Ancienne commune : sa commune actuelle, avec une ligne dans le panneau « {ancienne} fait aujourd'hui partie de {actuelle}. » (RG06, comme `Recherche.svelte:35`). Question : `t`, `q`, `c` (remplace) ; `l` et `s` restent. |
| Liens | Carte (recadrage), fil d'Ariane, panneau, rail des questions. |
| Accessibilité | Motif ARIA « combobox » : `role="combobox"`, `aria-expanded`, `aria-controls`, `aria-autocomplete="list"`, `aria-activedescendant` ; `role="listbox"` et `role="option"` avec `aria-selected`. Zone de statut polie : « {n} résultats, {m} affichés : précisez la saisie. Flèches haut et bas pour parcourir. » (comme `Recherche.svelte:80-86` ; M n'en a pas). Après un choix : « {type} : {nom}. » (`salle.js:567`) et focus sur le titre du panneau (`tabindex="-1"`). Liste limitée à 60 % de la hauteur, défilante (`salle.css:32`). |
| Test | U : `normaliser("St-Apollinaire")` = « saint apollinaire » ; `normaliser("Ste-Colombe")` = « sainte colombe » (M ignore « ste » et l'apostrophe typographique, `salle.js:555`). U : « 21500 » renvoie toutes les communes de ce code postal, sans plafond. E : saisir « montb », Entrée → `s=21425`, `l=c:21425`, carte cadrée sur Montbard, annonce « Commune : Montbard. » |
| Écart avec le site | Le site cherche communes, anciennes communes, codes postaux, thèmes et indicateurs, puis change de page. Il classe par pertinence, type, puis population (`Recherche.svelte:55-77`). M classe par position du texte trouvé seulement (`salle.js:559`). L'ordre des suggestions n'est pas un classement des territoires (RG20). |
| Cycle | C1. |

### 2.4 `dispositions` : la tâche (arbitrage C2)

| Rubrique | Spécification |
|---|---|
| Rôle | Choisir la tâche : DI-EXP, DI-DIAG, DI-ACT, DI-PREP. Seul le panneau change (v1 4.9). Largeur du panneau : 420 px (Explorer), min(640 px, 46 % de la fenêtre) (Diagnostiquer), 480 px (Acteurs) ; sous 1 180 px : 360 et 440 px (`salle.css:6`, `51-52`, `169-170`). |
| Données et source | État `d` ; libellés de `salle.js:19`. Aucune donnée publiée. |
| Module | PU-CTX |
| Chargement | Ne s'applique pas : aucune donnée. Le contenu du panneau suit ses propres états. |
| Vide | Ne s'applique pas : une disposition est toujours choisie (« Explorer » par défaut). |
| Erreur | Ne s'applique pas : aucune requête. |
| Indisponible | Ne s'applique pas : les quatre dispositions existent ; Préparer relève de la permission. |
| Permission | L'onglet « Préparer · avec un compte » reste visible. Il ouvre l'état PERM dans le panneau : « Préparer garde des options, des critères et des pièces dans un dossier. Garder des données demande un compte… » et le bouton « Revenir à Explorer » (`salle.js:509-515`). **Spéc. :** « avec un compte » reste dans le nom accessible à toute largeur (M le masque sous 1 180 px, `salle.css:172`). |
| Souris | Clic sur un onglet : intention `disposition`. |
| Clavier | Motif ARIA des onglets : un seul arrêt de tabulation (`tabindex` itinérant, `salle.js:299`) ; ← et → changent d'onglet et le choisissent (`salle.js:706-709`). **Spéc. :** ajouter Début et Fin, `aria-controls="panneau"`, et `role="tabpanel"` avec `aria-labelledby` sur le panneau (absents de M). |
| Toucher | Sous 768 px : liste native « Disposition » (`salle.html:41-45`). |
| Contexte et historique | Écrit `d` dans l'adresse ; **remplace** l'entrée. `l`, `s`, `q`, `c` et `cmp` restent. En DI-ACT, `pol` entre dans l'adresse (`salle.js:55`). |
| Liens | Panneau (contenu et largeur), carte (teintes des porteurs en DI-ACT), légende, note de la frise, rail (liste des compétences en DI-ACT), lentille Compétences (`aria-pressed` reflète `d=acteurs`), item période du bandeau. |
| Accessibilité | La largeur change sans transition. **Spéc. :** la carte se redimensionne avec son conteneur (observateur de taille, puis `resize()` de MapLibre) ; que MapLibre 4.7.1 le fasse seul est à vérifier. |
| Test | E : focus sur l'onglet Explorer, → deux fois → `d=acteurs` dans l'adresse, `history.length` inchangé ; avec `s=21425`, le panneau titre « Qui tient quoi à Montbard ». C : `d=preparer` → le panneau contient « demande un compte » ; « Revenir à Explorer » écrit `d=explorer`. |
| Écart avec le site | Le site n'a pas de dispositions de tâche : il a sept « modes » thématiques (touches 1 à 7, `SalleDesCartes.svelte:931-932`) et une bascule question ou compétence (touche C, ligne 940). |
| Cycle | C0b (structure) ; DI-ACT au C1 (LE-COMP) ; DI-PREP au C2. |

### 2.5 `garder` : garder la vue (CA-GARD)

| Rubrique | Spécification |
|---|---|
| Rôle | Épingler la vue et la version des données dans un dossier. Demande un compte (A1) ; atelier au cycle 2. |
| Données et source | Avant le C2 : aucune. À partir du C2 : le contexte (4.1) et la version des données, lue dans `meta.json` (`mise_a_jour`, par exemple « 2026-11-26 » ; `geographie`, « COG au 1er janvier 2026 »), envoyés à AT-DOSS. |
| Module | AT-DOSS (`architecture.js:100`) |
| Chargement | Avant le C2 : ne s'applique pas. C2 : le bouton du dialogue devient « Enregistrement… » (`aria-busy`). |
| Vide | Ne s'applique pas : il y a toujours une vue à garder. |
| Erreur | C2 : « La vue n'a pas pu être gardée. Rien n'est perdu : le lien de la vue la garde. » ; « Réessayer » et « Copier le lien de la vue ». |
| Indisponible | Ne s'applique pas. |
| Permission | Avant le C2, dialogue (`salle.js:671`) : « Garder dans un dossier demande un compte : un dossier garde la vue et la version des données, pour reprendre l'analyse plus tard. L'atelier ouvre au cycle 2 (ProConnect). Sans compte : le lien de la vue garde déjà le lieu, la question, la couche, la sélection et la comparaison. » et « Copier le lien de la vue ». Ce texte n'est vrai que si l'adresse porte aussi le type de comparaison et la période (4.1) : M ne les y met pas. C2 sans session : même dialogue avec « Se connecter avec ProConnect ». |
| Souris | Clic : ouvre le dialogue. |
| Clavier | Entrée ou Espace ; dans le dialogue, le focus va au premier bouton ; Échap ferme ; le focus revient sur « Garder ». |
| Toucher | Toucher = clic. Sous 768 px : dans le menu « Plus » (M : masqué, `salle.css:181`). |
| Contexte et historique | N'écrit rien dans l'état ; pas d'entrée d'historique (v1 4.7, « Épingle »). |
| Liens | Exporter (lien de la vue) ; dialogues (4.6). |
| Accessibilité | `aria-haspopup="dialog"` ; dialogue nommé par son titre (`aria-labelledby`, absent de M). |
| Test | E : clic sur Garder → dialogue ouvert ; « Copier le lien de la vue » → presse-papiers = adresse courante ; annonce « Lien de la vue copié. » ; Échap → focus sur Garder. E : coller ce lien dans un nouvel onglet → même `l`, `q`, `c`, `s`, `cmp`, type de comparaison et période. |
| Écart avec le site | Pas d'équivalent dans la salle ; le site a des kits « Produire » sans compte. |
| Cycle | État « permission » : C1. Fonction : C2. |

### 2.6 `exporter` : exporter avec la preuve (CA-EXPO)

| Rubrique | Spécification |
|---|---|
| Rôle | Sortir la vue avec sa preuve : carte en image avec légende et source, tableau de la couche, lien ; plus tard extrait Word et diaporama. |
| Données et source | **Image (PNG)** : la carte telle qu'affichée (sélection et comparaison comprises), le titre de la couche, son unité, sa période, le lieu principal, chaque classe et chaque état avec son effectif et son motif, la source avec son code Sxxx (registre `registres/indicateurs_prototype.yaml`, par la `fiche` de la couche), la version des données (`meta.json`), « Contours : IGN (S002) », l'adresse de la vue. En DI-ACT : la carte des porteurs, sa légende et « BANATIC (S342) ». **Tableau (CSV)** : une ligne par territoire (698 communes, 19 intercommunalités, la Côte-d'Or) ; colonnes `code`, `territoire`, `niveau`, `valeur` (virgule décimale), `valeur_affichee` (`t`), `etat` (code de 1.6), `fiabilite` (`o`), `classe` (libellé), `unite`, `periode`, `source`, `version_des_donnees`. En DI-ACT : commune, compétence, porteurs, fondement, source. Format de `telechargerCsv` (`site/src/lib/texte.js:58`) : « ; », BOM, cellules entre guillemets. **Lien** : l'adresse courante. |
| Module | PU-EXPORT |
| Chargement | Image : l'item affiche « Préparation de l'image… » jusqu'au téléchargement. Tableau et lien : immédiats. |
| Vide | Question sans couche publiée : items Image et Tableau inertes (`aria-disabled`), avec « Aucune couche publiée pour cette question ». |
| Erreur | Image impossible (contexte WebGL perdu, `toBlob` vide) : « L'image n'a pas pu être produite. Le tableau et le lien restent disponibles. » Copie refusée : « Copie impossible : le lien est dans la barre d'adresse. » (`salle.js:605`), et le lien s'affiche, sélectionné, dans un champ en lecture seule. |
| Indisponible | « Extrait de diagnostic (Word) · à construire, cycle 1 » (`salle.html:58`). **Spéc. :** l'activer annonce « Pas encore disponible : à construire au cycle 1. » (M ferme le menu sans rien dire, `salle.js:664`). |
| Permission | Ne s'applique pas : les exports sont publics (A1). |
| Souris | Clic sur « Exporter » : ouvre ou ferme le menu (`salle.js:670`) ; clic sur un item : l'export ; clic ailleurs : fermeture (`salle.js:645`). |
| Clavier | Entrée, Espace ou ↓ ouvrent le menu et donnent le focus au premier item (M : premier item, `salle.js:670`). ↑ et ↓ parcourent, Début et Fin, Échap ferme et rend le focus au bouton, Tab ferme. M : ni flèches ni Échap dans le menu (Échap y efface la sélection, `salle.js:701`). |
| Toucher | Toucher = clic. Sous 768 px : menu fixé en bas, pleine largeur (`salle.css:208`). |
| Contexte et historique | N'écrit rien ; pas d'entrée d'historique. |
| Liens | Carte (image du canevas, `preserveDrawingBuffer`, `salle.js:137`), légende, couche courante, tableau, moteur de contexte (lien). |
| Accessibilité | `aria-haspopup="menu"`, `aria-expanded`, `role="menu"` et `menuitem`, `aria-disabled`. Annonces : « Image téléchargée : {fichier}. », « Tableau téléchargé : {fichier}. », « Lien de la vue copié. ». Noms de fichiers : `{couche}-{lieu}.png` et `.csv`, sans date. |
| Test | E (cas CT1) : Tableau → fichier de 719 lignes (en-tête compris) ; ligne 21425 : `etat` = `valeur`, `valeur` = « 192,58 », `classe` = « 153 ou plus » ; ligne 21010 : `etat` = `non_diffuse_maille`, `valeur` vide. E (cas CT5) : ligne 21146 : `etat` = `zero`, `valeur` = « 0 ». E : Image → la bande de légende contient les cinq classes et « Non diffusé (169) ». A : menu parcouru au clavier seul. |
| Écart avec le site | Pas d'export dans `SalleDesCartes.svelte`. Le site exporte ailleurs l'image d'un graphique (`site/src/lib/image.js:80-150`), des CSV (pages comparer, indicateur, sources) et un document Word (`site/src/lib/docx.js`, kits « Produire » ; contenu exact à vérifier). |
| Cycle | C1 (image, tableau, lien) ; fin du C1 (Word) ; C2 (diaporama). |

## 3. Le rail, la carte, le panneau et la frise

### 3.1 `questions` : thèmes, questions, couches

| Rubrique | Spécification |
|---|---|
| Rôle | Entrer par une question (CH-QUEST) : choisir un thème (7), une question (27), puis la couche de la carte (1 à 4 par question). |
| Données et source | `cartes/questions.json` → `themes.<thème>[]` : `id`, `nom`, `question`, `couches[]`, `lieux[]`, `politiques[]`, `series[]`, `vues[]` (registre `contenus/sous-themes.yaml`). Titre de chaque couche : `cartes/couches/<id>.json` → `titre`. Libellés des thèmes : `contenus/dimensions.yaml` (`nom` des sept dimensions, publiés dans `analyse.json` et `meta.json`) ; la maquette (`salle.js:17-18`) en affiche des formes courtes, à trancher par T (V2-10). Pastille de couleur du thème : teinte de la 4e classe de la première couche de la première question (`salle.js:313-314`). |
| Module | CH-QUEST (contenu), PU-CTX (état) |
| Chargement | CHG-1 : sept pastilles et quatre lignes en squelette. Changement de couche : CHG-2 sur la carte et la légende. |
| Vide | Question sans aucune couche publiée : « Aucune couche publiée pour cette question pour l'instant. » La carte garde ses contours. |
| Erreur | `questions.json` illisible : ERR dans le rail ; carte et recherche des lieux restent utilisables. |
| Indisponible | Couche prévue mais pas publiée : bouton radio inerte suivi de « (pas encore disponible) ». M la cache (`salle.js:321`). Contrôle : aucune couche manquante dans les données embarquées (`provenance.couches_manquantes` vide). |
| Permission | Ne s'applique pas (public). |
| Souris | Clic sur un thème : intention `theme` (première question, première couche publiée, filtre de classe effacé, `salle.js:66`). Clic sur une question : intention `question` (`salle.js:67`). Clic sur une couche : intention `couche` (`salle.js:68`). |
| Clavier | Thèmes : groupe radio (`role="radiogroup"`) ; **spéc. :** un seul arrêt de tabulation, flèches pour changer (M : chaque pastille est un arrêt, pas de flèches). Questions : boutons `role="radio"` ; **spéc. :** les placer dans un `role="radiogroup"` nommé « Questions du thème {thème} » (M : la liste n'a pas de rôle, `salle.html:70`), avec flèches. Couches : vrais boutons radio (flèches natives). |
| Toucher | Sous 768 px, le rail est masqué ; une liste native « Question » donne les 27 questions sous la forme « Thème · Question » (`salle.html:47`, `salle.js:307`). **Spéc. :** une liste « Couche » dans l'en-tête de la feuille quand la question a plus d'une couche (M : impossible de changer de couche au téléphone). |
| Contexte et historique | Écrit `t`, `q`, `c` ; efface le filtre de classe ; **remplace** l'entrée. |
| Liens | Carte (aplat), légende, synthèse (phrase), lieux de la question (4.5), « Quelles décisions ? » (compétences de la question), série et frise (séries de la question), exporter. |
| Accessibilité | Titres « Thème » et « Questions » (`h2`). Le texte de la question choisie s'affiche sous elle (`salle.js:320`). Le rail défile seul (`salle.css:53`). |
| Test | C : intention `theme` = `logement` → `q` = `parc`, `c` = première couche publiée de `parc`, adresse `t=logement&q=parc`, `history.length` inchangé. E : Tab jusqu'aux thèmes, → → le thème suivant est choisi et annoncé comme radio cochée. |
| Écart avec le site | Même registre. Le site a sept « modes » (touches 1 à 7), une liste de questions et de couches, et, sous 1 100 px, une liste « choix mobile » (`SalleDesCartes.svelte:5708-5712`). |
| Cycle | C0b. |

### 3.2 `lentilles` : compétences, finances, risques

| Rubrique | Spécification |
|---|---|
| Rôle | Changer la lecture de la carte : LE-COMP (qui tient quoi, commune par commune, avec le fondement) ; LE-FIN et LE-RISQ plus tard. En DI-ACT, choisir une des 11 compétences suivies. |
| Données et source | `cartes/competences.json` : `communes[698]`, `politiques[11]` (`id`, `titre`, `pivot`, `par_commune[698]`, `couleurs`, `loi[]`, `fondements`), `porteurs[146]` (`id`, `nature`, `nom`, `page`), `teintes` (4), `methode[5]`, `source`. Source : BANATIC (S342), et l'article de loi quand aucun groupement ne déclare la compétence (exemple : « articles L. 1231-1 et L. 1231-1-1 du code des transports » pour la mobilité). Dans `par_commune` : un nombre = un porteur ; 0 = la commune elle-même ; une liste = plusieurs structures ; `null` = aucune structure déclarée. |
| Module | PU-COMP |
| Chargement | `competences.json` se charge à la première activation, pas avant (H2). Pendant ce temps : CHG-2 sur la carte et la légende. |
| Vide | Ne s'applique pas : chacune des 11 compétences a une entrée pour chacune des 698 communes, `null` compris (contrôlé). |
| Erreur | « Les compétences n'ont pas pu être chargées. » et « Réessayer », dans la légende et le panneau ; la carte garde ses contours. |
| Indisponible | Finances et Risques : boutons inertes « Finances · cycle 3 », « Risques · cycle 3 ». La raison est en `title` dans M (`salle.js:327-328`) : « À construire : comptes des collectivités (S369, S370 chargées) », « À construire : Géorisques, arrêtés de catastrophe naturelle ». **Spéc. :** la raison en texte visible ou relié (`aria-describedby`), et l'activation annonce « Pas encore disponible : lentille Finances, cycle 3. » Commune sans structure déclarée : « Aucune structure ne la déclare ici dans le registre » (`salle.js:398`), jamais devinée. |
| Permission | Ne s'applique pas (public). |
| Souris | Clic sur « Compétences » : bascule DI-ACT ↔ Explorer (`salle.js:653`). **Spéc. :** revenir à la disposition d'avant (M revient toujours à Explorer). Clic sur une compétence : intention `politique`. M écrit `etat.d` directement avant l'intention (`salle.js:652`), contre la règle 2 ; **spéc. :** une seule intention, qui choisit aussi la disposition. |
| Clavier | Boutons ; la liste des compétences est faite de `role="radio"` sans groupe parent ; **spéc. :** `role="radiogroup"` nommé « Compétence », flèches. |
| Toucher | Sous 768 px : la lentille passe par la liste « Disposition » (Acteurs). **Spéc. :** une liste « Compétence » dans l'en-tête de la feuille (M : on ne change de compétence qu'avec les liens du panneau). |
| Contexte et historique | Écrit `d` et `pol` (dans l'adresse en DI-ACT, `salle.js:55`) ; remplace. |
| Liens | Carte (teintes des porteurs, `salle.js:194-209`), légende des porteurs, survol, panneau (« Qui tient quoi » et fiche d'institution), note de la frise, item période. |
| Accessibilité | `aria-pressed` sur « Compétences », `aria-disabled` sur les deux autres. Les couleurs des porteurs (quatre teintes, coloriage des voisins) ne disent rien d'autre que « structures voisines » : le nom est toujours écrit dans le survol, la légende et le panneau. |
| Test | C : `d=explorer`, clic sur « Compétences » → `d=acteurs`, `pol=mobilite`, légende titrée « Mobilité et transports ». C (cas CT8) : `pol=habitat`, survol de Montbard → « Aucune structure ne la déclare ici dans le registre » (M écrit « non renseigné », `salle.js:249` : texte à unifier). C (cas CT9) : `pol=eau` → Montbard en teinte « plusieurs structures », deux noms au panneau. |
| Écart avec le site | Le site a une « lecture » compétence (touche C ; adresse `l=competence&p=<politique>`, `SalleDesCartes.svelte:799-802`) ; la première compétence vient du thème (ligne 821). |
| Cycle | LE-COMP : C1. LE-FIN et LE-RISQ : C3. |

### 3.3 `carte` : la carte

| Rubrique | Spécification |
|---|---|
| Rôle | Montrer une couche en aplat, le secret en motif, les calques de périmètre, les lieux de la question (au plus une couche de symboles), la sélection, la comparaison, le lieu principal ; en DI-ACT, qui tient la compétence. |
| Données et source | **Contours** : M lit `brut_S002` (IGN) dans l'entrepôt, 698 communes, coordonnées à 4 décimales ; limites des intercommunalités et du département calculées (segment non partagé = limite, `construire_donnees.py:83-89`) ; centre de chaque commune (barycentre du plus grand polygone). **Spéc. :** tuiles PMTiles des contours publiées par CH-PUB (France entière : décision D9 de la version 1), séparées des valeurs. **Valeurs** : `cartes/couches/<couche>.json`. Pas de fond de plan (plan BD TOPO prévu au C1, `LISEZMOI.md`). **Ordre des calques** (`salle.js:151-166`) : fond ; aplat ; motif du secret ; contours (0,25 à 0,9 px) ; ressort d'un lieu ouvert (`--terre`, 2,2 px) ; intercommunalités (`--encre-2`, 1 à 2,2 px) ; département (`--encre`, 1,6 px) ; lieu principal (`--action`, 3,2 px) ; comparaison (tirets 2 / 1,2) ; survol (1,4 px) ; sélection (3,4 px) ; lieux (cercles de la couleur de la famille) ; lieu ouvert (anneau de 9 px). |
| Module | PU-CARTE |
| Chargement | Premier affichage : contours en `--donnees-sans`, puis les classes à l'arrivée des valeurs. Changement de couche : l'aplat précédent reste, à 50 % d'opacité, jusqu'aux nouvelles valeurs ; aucun indicateur tournant. M : tout est embarqué ; cadrage sur le lieu au chargement (`salle.js:168`). |
| Vide | Couche sans aucune valeur : toutes les communes en motif d'état ; la légende le dit (3.4). Aucun lieu de la question dans la zone : une ligne dans la légende « Aucun lieu de ce type dans {zone}. » (le « plus proche, à N km » de v1 4.8 demande un calcul que la chaîne ne publie pas : à vérifier). |
| Erreur | WebGL absent ou contexte perdu : la carte cède la place à « La carte ne peut pas s'afficher sur ce navigateur. La carte en tableau donne les mêmes valeurs. » et au bouton « Voir la carte en tableau » (4.2). Valeurs illisibles : ERR dans la légende ; les contours restent. |
| Indisponible | Chaque commune suit les sept états (1.6). **Spéc. :** deux motifs (traits, points) ; un zéro est coloré. Hors de la Côte-d'Or : pas de contours ; une ligne au bord de la carte « Seule la Côte-d'Or est chargée. » |
| Permission | Ne s'applique pas (public). |
| Souris | Survol : 3.5. Clic sur une commune : sélection et annonce (`salle.js:182-183`). Clic sur un lieu : lieu ouvert (`salle.js:177`). Maj + clic : ajoute ou retire de la comparaison (`salle.js:181`). Clic hors des communes : rien. Molette : zoom, sans touche à tenir (zoom à la molette de MapLibre, laissé actif). Glisser : déplacer. Double-clic : rien (`salle.js:185-186`). Rotation et inclinaison désactivées (`salle.js:136`, `141`). Zoom de 6 à 14 ; un cadrage s'arrête à 12,5. **Spéc. :** désactiver le zoom sur rectangle de MapLibre (Maj + glisser), laissé actif dans M, pour réserver ce geste au lasso futur (v1 4.7, à valider par T). |
| Clavier | Tab donne le focus à la carte (contour de 3 px `--terre`, `salle.css:78`). Flèches : la commune voisine la plus proche dans cette direction (écart d'angle d'au plus 60°, score distance × (2 − cosinus), latitude corrigée par 1,48 ; `salle.js:260-273`) ; départ de la sélection, ou de Dijon (21231) sans sélection ; la carte suit si la commune sort du cadre. Entrée : entrer dans la commune choisie. + ou = : zoom avant ; − : zoom arrière. Échap : 1.4. Clavier de MapLibre désactivé (`salle.js:140`). **Spéc. :** Maj + flèches déplacent la carte d'un huitième ; 0 recadre sur le lieu principal (comme `SalleDesCartes.svelte:950`) ; Maj + Entrée ajoute ou retire la commune choisie de la comparaison (à valider par T). Un seul arrêt de tabulation : si MapLibre rend aussi son canevas focalisable, le retirer (à vérifier). |
| Toucher | Toucher une commune : sélection ; la feuille montre la commune avec « Entrer » et « Comparer ». Un doigt : déplacer. Pincer : zoom (sans rotation). Double toucher : désactivé avec le double-clic (à vérifier dans MapLibre 4.7.1). Toucher puis glisser (zoom à un doigt) : reste actif (à vérifier). Pas de geste caché : la comparaison passe par le bouton « Comparer ». |
| Contexte et historique | Clic : `s`, remplace. Maj + clic : `cmp`, remplace. Lieu : `o` (**spéc.**, ajoute ; M : hors de l'adresse, remplace). Entrée : `l`, ajoute. Le cadre visible n'est pas dans l'état (v1 4.6). **Calques** : « Limites des intercommunalités » et « Lieux de la question », cochés par défaut ; M les applique hors du moteur (`salle.js:680`) et hors de l'adresse ; **spéc. :** intention `calque`, adresse `sans=epci,lieux`, remplace. |
| Liens | Survol ; légende (classe allumée : les autres communes à 16 % d'opacité, `salle.js:151` et `216`) ; tableau du panneau (ligne allumée au survol) ; répartition (barre ↔ classe) ; panneau ; exporter ; lieux de la question (4.5) ; fil d'Ariane (recadrage). |
| Accessibilité | Équivalent complet : « Voir la carte en tableau » (4.2). **Spéc. :** `role="region"`, `aria-roledescription="carte"`, nom « Carte : {couche}, par commune, Côte-d'Or » (comme `SalleDesCartes.svelte:1944` ; M n'a que `aria-describedby`, `salle.html:89-90`). Texte d'aide relié : « Flèches : passer à la commune voisine dans cette direction. Entrée : entrer dans la commune choisie. Échap : effacer la sélection. Maj et clic : ajouter à la comparaison. » La couleur n'est jamais seule : sélection = trait épais, comparaison = tirets, lieu principal = trait de couleur et épais, secret = motif. Contraste des traits sur les aplats foncés : à vérifier. Boutons de zoom de 36 px (`salle.css:89`). Mouvement réduit : cadrages et déplacements sans animation (`salle.js:122`, `280`) ; les boutons de zoom de MapLibre : à vérifier. |
| Test | C (cas CT3) : Ancey a la teinte de « Moins de 70 ». M échouait : elle était en `--donnees-sans` (1.7 ; `salle.js:211`) ; corrigé (EM1). C (cas CT5) : Charmes coloré, hors du filtre `secret`. C (cas CT6) : Agencourt en traits. E : clic sur Montbard → `s=21425`, `history.length` inchangé, annonce « Montbard choisie. 193 pour 100 jeunes. Entrée pour y entrer. » ; Entrée (focus sur la carte) → `l=c:21425`, `history.length` + 1. E : double-clic sur Montbard → ni zoom ni changement de `l`. E : Maj + clic sur Semur-en-Auxois (21603) → `cmp=21603`, contour en tirets. U : `voisinDans("21425", 1, 0)` renvoie une commune dont le centre est à l'est de celui de Montbard. |
| Écart avec le site | Carte en SVG (`SalleDesCartes.svelte:1939-1950`), déplacement et pincement maison (lignes 698-749), molette vers le pointeur (754-768). Un clic sur une commune **change de page** (`goto`, ligne 747) : clic = changer de lieu, contraire à C4. Flèches = déplacer (943-946) ; 0 = recadrer ; L = lieux (939). Niveaux « Intercommunalités / Communes » (2125-2128), quartiers IRIS, calques (relief, sol, carreaux), plan BD TOPO (868-869) : absents de M. Deux motifs pour les états (1953-1958, 577). |
| Cycle | C0b (essai MapLibre et PMTiles, G1) ; C1 (mise en service, plan BD TOPO). |

### 3.4 `legende` : la légende

| Rubrique | Spécification |
|---|---|
| Rôle | Lire la couche : titre, unité, période, classes (teinte et effectif), états (motif et effectif), source ; allumer une classe. En DI-ACT : les porteurs. |
| Données et source | Couche : `classes[]` (`libelle`, `n`, `teinte`), `etats[]` (`mot`, `n`), `unite`, `periode`, `source`. DI-ACT : effectifs par porteur calculés sur `par_commune` (`salle.js:339-342`) : six premiers porteurs, « Plusieurs structures », « La commune elle-même », « Aucune structure déclarée », la phrase « Les couleurs distinguent des structures voisines et ne disent rien d'autre. » et « Source : BANATIC (S342) ; d'après la loi quand aucun groupement ne la déclare. » |
| Module | PU-CARTE |
| Chargement | Premier affichage : titre seul et « Chargement de la légende… ». Changement de couche : CHG-2. |
| Vide | Couche sans valeur : « Aucune valeur publiée pour cette couche. », puis les lignes d'état. |
| Erreur | « La légende n'a pas pu être chargée. » et « Réessayer » (même requête que la couche). |
| Indisponible | Couche absente : « Pas encore disponible : cette couche n'est pas encore publiée. » (M : « Couche non publiée. », `salle.js:352`). |
| Permission | Ne s'applique pas (public). |
| Souris | Clic sur une classe : l'allume, les autres communes s'estompent ; second clic : éteint (`salle.js:72`). **Spéc. :** en DI-ACT, clic sur un porteur : souligne ses communes (comme `SalleDesCartes.svelte:2299`) ; M : lignes inertes. |
| Clavier | Lignes de classe : `role="button"`, `tabindex="0"`, `aria-pressed` ; Entrée ou Espace (`salle.js:703`). **Spéc. :** le titre devient un vrai bouton « Replier la légende » avec `aria-expanded` (comme le site, ligne 2290) ; M : simple bloc, non focalisable. |
| Toucher | Sous 768 px : en haut à gauche, 200 px de large, repliée sur son titre ; toucher le titre la déplie (`salle.css:189-195`, `salle.js:643`). M masque aussi la source au téléphone (`.legende-carte p`, `salle.css:195`). **Spéc. :** source et période toujours visibles, légende repliée ou non (comme le site, lignes 2332-2333). |
| Contexte et historique | Écrit la classe allumée. **Spéc. :** dans l'adresse (`k=<indice>`), remplace (M : hors de l'adresse). |
| Liens | Carte (estompage), répartition (même classe, `aria-pressed` synchronisé), « Où ? » (3.9), image exportée (légende dessinée), tableau de la carte (colonne Classe). |
| Accessibilité | Nom « Légende : {titre} ». Annonce au filtre : « {libellé} : {n} communes allumées. » Chaque ligne a un libellé et un effectif : la teinte n'est pas seule. Défile au-delà de la hauteur de la carte moins 120 px (`salle.css:82`). |
| Test | C (cas CT1) : cinq lignes « Moins de 70 » (103), « De 70 à moins de 92 » (106), « De 92 à moins de 115 » (107), « De 115 à moins de 153 » (108), « 153 ou plus » (105), puis « Non diffusé » (169) en traits. C : clic sur « Moins de 70 » → classe 0 ; Ancey pleine, Montbard à 16 %. M échouait : la ligne portait `data-classe="1"` et allumait les communes de « De 70 à moins de 92 » ; corrigé (EM1). E (375 px) : source visible légende repliée. |
| Écart avec le site | Légende repliable (bouton), non filtrable par classe ; deux motifs ; porteurs cliquables ; « Chargement… » ; pastille de provenance ; source toujours visible (`SalleDesCartes.svelte:2288-2334`). |
| Cycle | C1. |

### 3.5 `survol` : la lecture au survol

| Rubrique | Spécification |
|---|---|
| Rôle | Lire le territoire visé sans rien changer : hors de l'état partagé (règle 3). |
| Données et source | Nom de la commune, nom de l'intercommunalité, titre de la couche, valeur `t` et unité, ou le mot de l'état sans unité (`salle.js:252`). **Spéc. :** ajouter la fiabilité `o` et la ligne d'action « Clic : choisir. Entrée ou « Entrer » : y aller. » DI-ACT : titre de la compétence et noms des porteurs ; `null` → « Aucune structure ne la déclare ici dans le registre » ; d'après la loi → « D'après la loi, aucun groupement ne la déclarant : {fondement}. » ; plusieurs → « Le registre dit que ces {n} structures couvrent la commune, pas laquelle y agit. » (comme le site, lignes 2172-2173). Lieu survolé (**spéc.**) : famille, nom, commune, ressort (comme le site, lignes 2134-2142 ; M : seul le curseur change). |
| Module | PU-CARTE |
| Chargement | Valeur pas encore arrivée : « … » (comme le site, ligne 2178). |
| Vide | Rien de survolé : boîte cachée (`.survol:empty`, `salle.css:80`). |
| Erreur | Valeurs non chargées : « non disponible ». |
| Indisponible | Mot de l'état (1.6), sans unité. |
| Permission | Ne s'applique pas (public). |
| Souris | Déplacement sur une commune : mise à jour (`salle.js:171`) ; sortie : effacement (`salle.js:172`). Boîte fixe en haut à gauche de la carte, sans capter le pointeur (`salle.css:79`) : la lecture se fait sur le côté. **Spéc. :** si le pointeur entre dans le coin de la boîte, elle passe au coin opposé (comme le site, ligne 716). |
| Clavier | Pas de survol au clavier. **Spéc. :** la boîte montre la commune atteinte par les flèches (même contenu) ; l'annonce et le panneau en sont l'équivalent pour les lecteurs d'écran. |
| Toucher | Ne s'applique pas : pas de survol au toucher ; boîte masquée sous 768 px (`salle.css:196`) ; la feuille donne la lecture. |
| Contexte et historique | Aucun effet, aucune entrée d'historique. |
| Liens | Trait de survol sur la commune ; ligne du tableau du panneau allumée (`[data-code]`, `salle.js:255`). Le commentaire de M dit que la barre de la répartition s'allume aussi : c'est faux (les barres portent `data-classe`). **Spéc. :** la barre de la classe de la commune survolée prend un contour. |
| Accessibilité | `aria-hidden="true"` (`salle.html:91`) : contenu redondant avec le panneau et les annonces. |
| Test | C : survol d'Aloxe-Corton (cas CT4) → « Aloxe-Corton », « Indice de vieillissement : Non diffusé », sans unité. C (cas CT8) → texte du non déclaré. E (DI-DIAG, Montbard choisie) : survol de Montbard → la ligne 21425 du tableau porte la classe `allume`. |
| Écart avec le site | Fiche de survol plus riche (`SalleDesCartes.svelte:2131-2182`) : rang, nom, couche, valeur, unité, `o`, phrase d'action ; lieux, zones, quartiers ; passe à gauche quand le pointeur vise le coin droit. |
| Cycle | C1. |

### 3.6 `synthese` : en-tête du panneau et niveau ① (DI-EXP, DI-DIAG)

| Rubrique | Spécification |
|---|---|
| Rôle | Répondre en une phrase et trois chiffres (commune, intercommunalité, Côte-d'Or), avec la nature de la valeur. L'en-tête porte le nom et les deux boutons du geste C4 : « Entrer » et « Comparer ». |
| Données et source | En-tête : « Commune · {intercommunalité} », nom (`h2`), « Entrer » (absent quand la commune est déjà le lieu principal, `salle.js:367`), « Comparer » ou « Comparé » (`aria-pressed`). Population : **spéc. :** `cartouche.population_texte` et `cartouche.population_millesime` de la fiche (Montbard : « 4 639 », « 2023 ») ; M écrit « (2023) » dans le script (`salle.js:369`), contre la règle « pas de date écrite en dur ». Chiffres : `valeurs[<code>]`, `epci.valeurs[<siren>]`, `departement` de la couche. Nature : **spéc. :** d'après `famille` de la couche (« statistique », « administratif ») et la fiabilité `o` ; M affiche toujours « Statistique publique » et « nature de la valeur : mesurée par le producteur » (`salle.js:376`). Phrase : modèles ci-dessous, sans modèle de langue (RG30). |
| Modèles de phrase | Valeur : « {Titre} {à/au/aux} {nom} : {t} {unité} ({période}). » puis la lecture (1.7), `{nom}` remplacé ; sans lecture : « Classe « {libellé} », parmi {n} classes établies sur les {N} communes de la Côte-d'Or. » (N calculé, pas écrit). Zéro : la même phrase, puis « Aucun cas recensé. » État : « {Nom}, {titre} ({période}) : « {mot} ». {phrase de l'état, 1.6} » (le mot entre guillemets, tel que publié, RG42) ; M dit toujours « Le producteur ne diffuse pas cette valeur ; la carte la hachure. » (`salle.js:100`), faux pour « Hors du champ » ou « Moins de 20 cas ». Couche absente : « {Titre} : pas encore disponible. » Préposition : « au » devant « Le », « aux » devant « Les », « à » sinon. |
| Module | PU-PANNEAU |
| Chargement | L'en-tête et la synthèse n'attendent que la couche et les contours : affichage immédiat. La fiche (population, groupe) arrive ensuite : CHG-2 sur la ligne de population. |
| Vide | Aucune sélection : surtitre du thème, nom de la question, texte de la question, puis « Choisir une commune sur la carte (clic, ou flèches du clavier), ou la chercher (Ctrl K). » (`salle.js:532-533`). |
| Erreur | Couche illisible : « La valeur n'a pas pu être chargée. » et « Réessayer » ; chiffres « — » et « non disponible ». |
| Indisponible | Chiffre « — » et le mot de l'état ; aucune entrée : « — » et « pas encore disponible » (`salle.js:360-361`). |
| Permission | Ne s'applique pas (public). |
| Souris | « Entrer » : intention `entrer` ; annonce « Lieu principal : {nom}. » (`salle.js:654`). « Comparer » : ajoute ou retire de la comparaison ; au-delà de 8, la plus ancienne sort (`salle.js:73`). |
| Clavier | Boutons ; ordre : Entrer, Comparer, puis les sections. |
| Toucher | Mêmes boutons ; visibles à la hauteur basse de la feuille (132 px) : à vérifier par capture. |
| Contexte et historique | Entrer : `l`, **ajoute**. Comparer : `cmp`, remplace. |
| Liens | Carte (sélection, lieu principal), fil d'Ariane, tableau des comparés, dialogue de comparaison, exporter. |
| Accessibilité | Panneau nommé « Panneau : {nom} » (M : « Panneau du territoire »). Grille de trois chiffres : une colonne sous 360 px de largeur de panneau (zoom 200 %). |
| Test | U (cas CT1) : « Indice de vieillissement à Montbard : 193 pour 100 jeunes (2023). On y compte plus de personnes de 65 ans ou plus que de jeunes de moins de 20 ans. » U (cas CT4) : « Aloxe-Corton, indice de vieillissement (2023) : « Non diffusé ». Trop peu de cas pour publier une valeur sûre à cette échelle. » (M met le mot en minuscules, `salle.js:100`) U : lecture d'une couche à `{nom}` (`evolution-annuelle-moyenne-de-la-population`) → aucun « {nom} » dans la phrase (**M échoue**, `salle.js:103`) ; valeur égale au seuil → pas de lecture (M dit « augmente »). U : Le Val-Larrey (21272) → « au Val-Larrey ». C (cas CT2) : chiffres 193, 174, 100. C : `l=c:21425` → pas de bouton « Entrer ». |
| Écart avec le site | Onglet « L'essentiel » (`SalleDesCartes.svelte:2375-2389`) ; phrase calculée côté serveur (`site/src/lib/server/territoire.js:147-149`). |
| Cycle | C0b (provenance, phrase) ; C1. |

### 3.7 `explication` : niveau ② en Explorer

| Rubrique | Spécification |
|---|---|
| Rôle | Expliquer : écarts aux communes semblables, évolution. |
| Données et source | Fiche `communes/<code>-<slug>.json` : `enjeux[].lignes[]` (`id`, `texte`, `connue`, `ecart`, `theme`), `groupe`, `groupe_taille`. Les textes sont déjà des phrases par modèles de la chaîne (exemple : « Part des 75 ans ou plus : 17,2 %, au-dessus de la moitié centrale des communes semblables. »). Série : 3.12, en petit (360 × 92). **Spéc. :** le thème des lignes vient de `vues[].theme` de la question ; M le devine par les cinq premières lettres d'un thème de correspondance (`salle.js:382-383`). |
| Module | PU-PANNEAU |
| Chargement | CHG-2 : la vue précédente reste, estompée, jusqu'à la fiche (ce que dit le texte de M, `salle.js:381`). |
| Vide | Aucune ligne pour ce thème : « Pour ce thème, aucun repère publié par rapport aux communes semblables. » puis, sous le titre « Autres repères de {nom} », les lignes d'autres thèmes. M montre ces lignes sous le même titre, sans le dire (`salle.js:384`). |
| Erreur | « La fiche de {nom} n'a pas pu être chargée. » et « Réessayer » ; la synthèse reste. |
| Indisponible | Fiche sans `semblables` : « Pas de groupe de communes semblables publié pour {nom}. » Lignes `connue: false` : non listées. M, hors de ses 37 fiches : texte d'indisponibilité de la maquette (`salle.js:381`) ; sur le site, chaque commune a sa fiche. |
| Permission | Ne s'applique pas (public). |
| Souris | Ne s'applique pas : texte, sans commande (la série a sa fiche, 3.12). |
| Clavier | Ne s'applique pas : rien de focalisable ; lu dans l'ordre du panneau. |
| Toucher | Ne s'applique pas. |
| Contexte et historique | Aucun effet. |
| Liens | « Pourquoi ? » (3.9) y mène ; série (3.12) ; dialogue de comparaison (nom du groupe). |
| Accessibilité | Titre `h3` « Par rapport aux communes semblables » ; liste. La puce colorée des écarts (`--terre`, `salle.css:113`) est décorative : le texte dit déjà « au-dessus » ou « au-dessous ». |
| Test | C : Montbard, thème Population → lignes D04, D05, D07 (thème « demographie »), cinq au plus ; groupe « Communes de 3 500 à 9 999 habitants, bourgs ruraux (693 communes) ». |
| Écart avec le site | Les enjeux sont dans « L'essentiel » du site ; M en montre un extrait. |
| Cycle | C1. |

### 3.8 `exploration` : niveau ③, méthode et provenance (CA-PROV)

| Rubrique | Spécification |
|---|---|
| Rôle | Donner la provenance derrière la valeur : méthode, source, millésime, fiche de l'indicateur, classes ; mener à Sources et méthode. |
| Données et source | Couche : `methode[]`, `source`, `periode`, `fiche` (exemple : `d05-indice-de-vieillissement`), nombre de classes. Lien : **spéc. :** page de l'indicateur (`/indicateurs/<fiche>`) et page de la source (code Sxxx) du site ; M pointe vers un dossier du code source, `../../../../site/src/routes/sources-et-methode/` (`salle.js:396`). |
| Module | PU-SM |
| Chargement | Avec la couche (CHG-2). |
| Vide | Couche sans `methode` : « Méthode non publiée pour cette couche. » (M : liste vide). |
| Erreur | Avec la couche. |
| Indisponible | Couche sans fiche : « Pas encore de fiche d'indicateur : couche hors du registre des indicateurs, à valider. » (phrase de la chaîne, `proto/publication.py:918`) ; M écrit « sans fiche ». |
| Permission | Ne s'applique pas (public). |
| Souris | Clic sur le résumé : ouvre ou ferme (`<details>` natif). |
| Clavier | Résumé focalisable ; Entrée ou Espace (natif). |
| Toucher | Toucher le résumé. |
| Contexte et historique | Aucun effet ; l'ouverture n'est pas dans l'adresse. |
| Liens | Légende (même source), exporter (méthode reprise dans le CSV, colonne `source`), pages de Sources et méthode (ES-SM). |
| Accessibilité | `<details>` et `<summary>` natifs : « ③ Exploration : méthode, sources, limites ». |
| Test | C (cas CT1) : contient « Cinq classes à effectifs voisins, établies sur les communes du département » et « Source : INSEE · millésime 2023 · fiche de l'indicateur : d05-indice-de-vieillissement ». E : le lien mène à une page qui répond (statut 200). |
| Écart avec le site | Le site a la pastille de provenance (`Provenance`, `SalleDesCartes.svelte:2314`) et les pages de sources ; détail du panneau à vérifier. |
| Cycle | C0b. |

### 3.9 `decisions` : « Où ? Pourquoi ? Quelles décisions ? » et « Qui tient quoi »

| Rubrique | Spécification |
|---|---|
| Rôle | Fermer le panneau d'Explorer par trois questions (v1 4.3). La troisième dit qui peut agir, sans rien recommander (« montrer sans conseiller »). En DI-ACT, la même zone (`data-zone="decisions"`, deux fois dans M : `salle.js:409` et `503`) liste les 11 compétences de la commune. |
| Données et source | `politiques[]` de la question → porteurs de la commune dans `competences.json` (`salle.js:399-405`), `pivot`, fondement ; `lieux[]` de la question → `role` et `pourquoi` (`questions.json`). Phrase fixe : « {pivot} ; montré sans recommandation : Atlas dit qui peut agir, pas ce qu'il faut faire. » (`salle.js:416`). DI-ACT : les 11 compétences, leurs porteurs, « (d'après la loi) », un bouton « (fiche) » pour un porteur qui a une page d'intercommunalité. |
| Module | PU-COMP |
| Chargement | `competences.json` à la première demande : « Chargement des compétences… » (CHG-1). |
| Vide | Question sans compétence (6 sur 27) : « Cette question ne renvoie pas encore à une compétence du registre. » (`salle.js:413`). |
| Erreur | ERR ; les deux premiers boutons restent utilisables. |
| Indisponible | Aucune structure déclarée : « Aucune structure ne la déclare ici dans le registre » (`salle.js:398`). D'après la loi : « (d'après la loi) » et le fondement. |
| Permission | Ne s'applique pas (public). |
| Souris | « Où ? » : allume la classe de la commune choisie (`salle.js:665`) ; M ne fait rien pour la classe 0 (`if (k)`). « Pourquoi ? » : fait défiler jusqu'à l'explication (`salle.js:666`). « Quelles décisions ? » : jusqu'à la réponse (`salle.js:667`). DI-ACT : clic sur une compétence : `pol` ; « (fiche) » : fiche d'institution (3.13). |
| Clavier | Boutons. **Spéc. :** après le défilement, le focus passe au titre de la cible (`tabindex="-1"`) ; M fait seulement défiler. |
| Toucher | Mêmes boutons ; le défilement se fait dans la feuille. |
| Contexte et historique | « Où ? » : classe, remplace. Les deux autres : aucun effet. DI-ACT : `pol`, remplace. |
| Liens | Légende et répartition (classe), explication, carte, fiche d'institution, lieux de la question (rôles). |
| Accessibilité | Nom accessible complet : « Où ? Les communes de la même classe ». Défilement doux, ou immédiat si mouvement réduit (`salle.js:666-667`). |
| Test | C (cas CT1, question `population/ages`) : la réponse liste « Petite enfance, social et santé » ; pour Montbard, `social` vaut `null` → « Aucune structure ne la déclare ici dans le registre » ; puis trois rôles, dont « Accompagnent les familles et l'autonomie : Protection maternelle et infantile, maison départementale de l'autonomie. » C (cas CT3) : « Où ? » à Ancey → classe 0 allumée (M échouait ; corrigé, EM1). |
| Écart avec le site | Le site a l'onglet « Acteurs » et la fenêtre « Acteurs » (`FenetreActeurs.svelte`) ; la fermeture par trois questions est nouvelle. |
| Cycle | C1. |

### 3.10 `repartition` : où se situe la commune (DI-DIAG)

| Rubrique | Spécification |
|---|---|
| Rôle | Montrer la commune parmi les 698 de la Côte-d'Or, classe par classe, en lien avec la carte. |
| Données et source | `classes[].n` et `etats[].n` de la couche ; classe `k` de la commune (trait de repère `--terre`). Graphique SVG 560 × 120 (`salle.js:422-437`). |
| Module | PU-DIAG |
| Chargement | Avec la couche. |
| Vide | Couche sans classe : « Pas de répartition : aucune valeur publiée. » (M : rien). |
| Erreur | Avec la couche. |
| Indisponible | Commune dans un état : pas de trait ; ligne « {nom} : {mot} ; elle n'est dans aucune classe. » **Spéc. :** une barre de plus par état, avec son motif et son effectif. M n'a que les classes : 529 communes dessinées sous le titre « Répartition des 698 communes ». |
| Permission | Ne s'applique pas (public). |
| Souris | Clic sur une barre : allume ou éteint la classe, comme la légende. |
| Clavier | Barres `role="button"`, `tabindex="0"`, `aria-pressed`, nom « {libellé} : {n} communes » ; Entrée ou Espace (`salle.js:703`). |
| Toucher | Toucher = clic. |
| Contexte et historique | Classe ; remplace (**spéc. :** dans l'adresse). |
| Liens | Légende, carte, survol (contour de la barre, 3.5), « Où ? ». |
| Accessibilité | Le repère est un trait (une forme). **Spéc. :** la note dit « le trait sous la barre » ; M dit « le trait orange » (`salle.js:436`), couleur seule. Libellés raccourcis (« 70–92 »). |
| Test | C (cas CT1) : cinq barres 103, 106, 107, 108, 105 et une barre « Non diffusé » 169 ; trait sous « 153 ou plus » (M le mettait sous « De 115 à moins de 153 » ; corrigé, EM1). E : clic sur la première barre → la première ligne de la légende passe à `aria-pressed="true"`, adresse `k=0`. |
| Écart avec le site | `EspaceAnalyse.svelte` (`architecture.js:65`) non lu : à vérifier. |
| Cycle | C1. |

### 3.11 `tableau` : les territoires comparés (DI-DIAG)

| Rubrique | Spécification |
|---|---|
| Rôle | Mettre côte à côte la commune et les territoires de comparaison, pour la couche affichée, sans classement. |
| Données et source | La commune, les communes ajoutées (`cmp`), puis le groupe choisi (`salle.js:438-442`) : semblables (`semblables.communes` de la fiche : pour Montbard, les 3 communes de la Côte-d'Or nommées dans un groupe de 693), voisines (`voisines` de la fiche), ou membres de l'intercommunalité ; puis une ligne pour l'intercommunalité et une pour la Côte-d'Or. M n'embarque pas `voisines` (`construire_donnees.py:31`) : « Les communes voisines » ne donne que la commune elle-même. |
| Module | PU-DIAG |
| Chargement | Lignes de la commune et de `cmp` d'abord ; les autres à l'arrivée de la fiche (CHG-2). |
| Vide | Personne d'autre que la commune : « Ajoutez des communes avec « Comparer » ou Maj + clic. » |
| Erreur | ERR pour la fiche ; les lignes de `cmp` restent. |
| Indisponible | Cellule : le mot de l'état ; aucune entrée : « Pas encore disponible ». |
| Permission | Ne s'applique pas (public). |
| Souris | Clic sur un en-tête : tri sur cette colonne ; second clic : sens inverse (`salle.js:658`). Clic sur une ligne : sélection (`salle.js:659`). **Spéc. :** survol d'une ligne → commune soulignée sur la carte (M : seulement carte → ligne). |
| Clavier | Boutons d'en-tête. M : lignes non focalisables. **Spéc. :** la première cellule est un bouton « {nom} » qui sélectionne ; `aria-sort` sur l'en-tête trié. |
| Toucher | Toucher le bouton du nom. |
| Contexte et historique | Sélection : remplace. Le tri reste dans la vue, hors de l'adresse. |
| Liens | Carte (survol dans les deux sens), dialogue de comparaison (groupe), Maj + clic (4.4). |
| Accessibilité | `<caption>` « Territoires comparés : {couche} » (M : un `h3`). **Ordre par défaut (spéc.) :** la commune, puis les autres par ordre alphabétique ; M triait d'emblée par valeur décroissante (`salle.js:443`), ce qui affichait un classement sans que l'utilisateur l'ait demandé (RG20) ; corrigé (EM5). Les états vont en fin de liste dans les deux sens (M les met en tête en tri croissant). |
| Test | C (cas CT1, semblables) : Montbard, Châtillon-sur-Seine, Nuits-Saint-Georges, Semur-en-Auxois, puis CC du Montbardois (174) et Côte-d'Or (100). C (voisines) : la liste contient Arrans, Crépand et Marmagne (M échouait ; corrigé, EM9). U : tri croissant → « Non diffusé » en dernier. |
| Écart avec le site | Page « Comparer » du site, avec export CSV (`site/src/routes/comparer/+page.svelte:87`) : comportement à vérifier. |
| Cycle | C1. |

### 3.12 `serie` : la série dans le temps

| Rubrique | Spécification |
|---|---|
| Rôle | Montrer l'évolution pour la commune choisie, sur la période de la frise. |
| Données et source | M : `series/population.json` seulement (23 années de 1968 à 2023, 718 territoires, « Population depuis les premiers recensements », INSEE, habitants), quelle que soit la question (`salle.js:455-472`). **Spéc. :** les séries de la question (`series[]` de `questions.json`, 18 séries distinctes, par exemple `naissances`, `demandeurs-emploi`, `apl-medecins`), lues dans `series/<id>.json` ; une petite courbe par série. |
| Module | PU-TEMPS |
| Chargement | À la première demande ; CHG-1 aux dimensions du graphique. |
| Vide | Question sans série : rien en Explorer ; « Pas de série publiée pour cette question. » en Diagnostiquer. |
| Erreur | ERR. |
| Indisponible | Commune sans valeur : « Pas de série publiée pour {nom}. » (M : rien). Année sans valeur : un trou dans la courbe, jamais une ligne tirée par-dessus (M relie les points de part et d'autre, `salle.js:459`). Moins de deux points : « Trop peu d'années dans la période choisie. » (`salle.js:460`). |
| Permission | Ne s'applique pas (public). |
| Souris | Survol d'un point : infobulle native « {année} : {valeur} habitants » (`salle.js:468`). |
| Clavier | Les infobulles natives ne s'ouvrent pas au clavier. **Spéc. :** « Voir les données en tableau » sous la courbe (comme `site/src/lib/composants/graphiques/Tableau.svelte:9`). |
| Toucher | Infobulles absentes au toucher : même tableau. |
| Contexte et historique | Lit la période ; n'écrit rien. |
| Liens | Frise ; explication (petite version) ; Diagnostiquer (560 × 130). |
| Accessibilité | `role="img"`, nom « {titre} : {année de début} {valeur}, {année de fin} {valeur} » (`salle.js:465`) ; légende de figure avec la source. L'axe ne part pas de zéro : le dire dans la légende de figure. |
| Test | C : Montbard, 1968 à 2023 → nom « Population depuis les premiers recensements : 1968 7 050, 2023 4 639 ». C : période 2020 à 2023 → 4 points. |
| Écart avec le site | Composants `graphiques/` du site, avec leur tableau. |
| Cycle | C1. |

### 3.13 `institution` : fiche d'institution (DI-ACT)

| Rubrique | Spécification |
|---|---|
| Rôle | Dire ce qu'exerce une institution et ses relations, chacune avec sa source et son degré de certitude. |
| Données et source | M : la seule CC du Montbardois. `intercommunalites/242101491-cc-du-montbardois.json` (`resume`, `communes`, `competences`) et `acteurs/intercommunalites/242101491-cc-du-montbardois.json` : 81 relations (types : présent 36, exerce pour 28, membre 6, préside 2, compétences propres 2, subventionne 2, puis 1 chacun pour contrôle de légalité, contrôle des comptes, comptable, perçoit, exploite ; certitude : registre 58, loi 14, incertaine 8, déclarée 1 ; sources : S347 27, S342 25, loi 14, S344 7, S355 3, S209 2, S303, S343, S354 1 chacune). Noms : `acteurs/commun.json`. Une personne (`p:`) s'affiche « Élu (voir la fiche du conseil) », sans nom (`salle.js:486`, RG31) : afficher ou non le nom d'un élu dans son rôle public reste à valider par T. **Spéc. :** « Elle exerce {n} des 11 compétences » se calcule sur les compétences de l'institution elle-même ; M le calcule sur celles de Montbard (`salle.js:481`). |
| Module | PU-COMP |
| Chargement | Deux fichiers : CHG-1. |
| Vide | Aucune compétence déclarée : « Aucune compétence du registre n'est déclarée. » (`salle.js:492`). Type sans relation : non listé. |
| Erreur | ERR. |
| Indisponible | Fiche non publiée : « La fiche de {nom} n'est pas encore publiée. » M montrait la CC du Montbardois pour toute institution (`salle.js:530`) ; corrigé (EM2) : le panneau dit que la fiche n'est pas embarquée. |
| Permission | Ne s'applique pas (public). |
| Souris | « Entrer » : `l=e:242101491`, ajoute. Clic sur une compétence : `pol`. Clic sur une structure : M choisit la première compétence qu'elle porte (`salle.js:662`), sans rien dire si aucune ; la note dit pourtant « Cliquer une structure allume son périmètre ». **Spéc. :** le clic souligne son périmètre sur la carte ; sans périmètre connu : « Périmètre non publié pour {nom}. » Groupes repliables ; « Exerce pour les communes » ouvert ; 14 lignes, puis **spéc. :** un bouton « Voir les {n} autres » (M : texte « et {n} autres »). |
| Clavier | Boutons et résumés. |
| Toucher | Toucher = clic. |
| Contexte et historique | `l` (ajoute), `pol` (remplace) ; le périmètre souligné reste dans la vue. |
| Liens | Carte, lentille, « (fiche) » de 3.9, fil d'Ariane. |
| Accessibilité | Symboles de certitude ● § ◐ ≈ ? : M donne le sens en `title` seulement (`salle.js:496`). **Spéc. :** symbole masqué aux lecteurs d'écran et mot en texte caché (« inscrite dans un registre public », « prévue par la loi », « déclarée », « déduite », « incertaine »). |
| Test | C : `d=acteurs`, `l=e:242101491`, sans sélection → « CC du Montbardois », « 9 981 habitants », « 33 communes membres », « SIREN 242101491 » ; groupe « Exerce pour les communes (28) » ouvert. E : Dijon (21231) en DI-ACT, « (fiche) » de Dijon Métropole → le panneau ne montre pas la CC du Montbardois (M échouait ; corrigé, EM2). |
| Écart avec le site | `FenetreActeurs.svelte`, `ChaineActeurs.svelte` (`architecture.js:68`) : non relus ici. |
| Cycle | C1. |

### 3.14 `frise` : le temps (CA-TEMPS)

| Rubrique | Spécification |
|---|---|
| Rôle | Choisir la période une fois ; les vues compatibles suivent ; une vue incompatible le dit (règle 6). |
| Données et source | Années de la série (`series/<id>.json` → `annees`) ; M : celles de la population, 1968 à 2023. Note (`salle.js:545-546`) : « La carte montre {période}, seul millésime publié pour cette couche ; la frise règle les séries (recensements, 1968-2023). » En DI-ACT : « Les compétences sont celles du registre en vigueur ; leur historique n'est pas encore gardé (modèle bitemporel, cycle 1). » **Spéc. :** les bornes de la note viennent des données (M les lit déjà dans `annees`). |
| Module | PU-TEMPS |
| Chargement | CHG-1. |
| Vide | Aucune série : un seul point, le millésime de la couche, et « Une seule période publiée pour cette question : {période}. » |
| Erreur | ERR ; la carte n'est pas touchée. |
| Indisponible | Historique des compétences : la note de DI-ACT. |
| Permission | Ne s'applique pas (public). |
| Souris | Glisser l'un des deux curseurs. M : la série suit (`salle.js:690`), mais les années écrites à côté ne bougent pas (la frise n'est pas redessinée), l'adresse ne change pas et l'intention `periode` n'est jamais appelée. **Spéc. :** années mises à jour pendant le geste ; intention `periode` au relâchement ; deux curseurs croisés s'échangent (`salle.js:689`). |
| Clavier | Curseurs natifs : ← et →, Page précédente et suivante, Début et Fin. **Spéc. :** `aria-valuetext` = l'année (M : la valeur est un rang de 0 à 22, lu « 5 » au lieu de « 1999 »). |
| Toucher | M : frise masquée sous 768 px (`salle.css:188`). **Spéc. :** « Période » dans la feuille, par deux listes (début, fin). |
| Contexte et historique | **Spéc. :** `per=<début>-<fin>` dans l'adresse ; remplace. |
| Liens | Série (Explorer et Diagnostiquer), carte (quand une couche aura plusieurs millésimes), item période du bandeau. |
| Accessibilité | `<footer aria-label="Temps">` ; noms « Début de la période », « Fin de la période ». |
| Test | C : début sur 1990 → la série commence en 1990 et l'année affichée vaut 1990 (**M échoue** sur l'année affichée : EM13, ouvert) ; adresse `per=1990-2023`. A : NVDA lit « Début de la période, 1990 ». |
| Écart avec le site | `SalleDesCartes.svelte` n'a ni frise ni curseur (aucune occurrence). |
| Cycle | C1 (proposé, à valider par T : V2-34 ; la version 1 disait C2). |

### 3.15 `feuille` : le panneau au téléphone

| Rubrique | Spécification |
|---|---|
| Rôle | Porter le panneau en feuille du bas, à trois hauteurs, sous 768 px. |
| Données et source | Le contenu du panneau (aiguillage en 4.1). La zone `feuille` est décrite par `architecture.js:116`, mais aucun élément de M ne porte `data-zone="feuille"` (`salle.html:96`). |
| Module | PU-PANNEAU |
| Chargement, vide, erreur, indisponible | Ceux du contenu affiché ; la feuille n'a pas d'état propre. |
| Permission | Ne s'applique pas (public). |
| Souris | Clic sur la poignée : basse → moyenne → haute → basse (`salle.js:623`). |
| Clavier | Poignée = bouton : Entrée ou Espace font le même cycle. **Spéc. :** nom « Panneau, hauteur {basse, moyenne, haute} : agrandir », annonce de la nouvelle hauteur ; ↑ et ↓ sur la poignée changent la hauteur (à valider par T). |
| Toucher | Glisser la poignée : au relâchement, si le doigt a bougé de plus de 12 px, hauteur choisie par la part de l'écran (moins de 30 % : basse ; moins de 68 % : moyenne ; sinon haute ; `salle.js:624-630`). Hauteurs : 132 px, 48 %, 88 % (`salle.css:199-201`), transition de 0,2 s, supprimée si mouvement réduit (`salle.css:210`). **Spéc. :** la feuille suit le doigt pendant le geste (M : seulement au relâchement) ; le clic qui suit un glisser est ignoré (M le compte sans doute comme un clic de plus : à vérifier). Toucher une commune ne change pas la hauteur ; à la hauteur basse, nom, « Entrer » et « Comparer » restent visibles. |
| Contexte et historique | La hauteur reste dans la vue, hors de l'adresse. |
| Liens | Carte : la marge de cadrage du bas vaut 45 % de la hauteur de l'écran (`salle.js:119`) ; **spéc. :** la hauteur réelle de la feuille. Toutes les zones du panneau. |
| Accessibilité | Poignée de 24 px de haut sur toute la largeur (`salle.css:202`) ; **spéc. :** 44 px. |
| Test | E (375 × 812) : toucher Montbard → la feuille montre « Montbard » et « Entrer » aux trois hauteurs ; « Entrer » → `l=c:21425`, `history.length` + 1. E : glisser la poignée de la hauteur moyenne jusqu'à 80 % de l'écran → haute, et elle y reste. |
| Écart avec le site | Sous 760 px : la carte, puis le panneau (42 %) qui défile à part ; pas de feuille à tirer (`SalleDesCartes.svelte:5787-5795`). |
| Cycle | C1. |

## 4. Les fonctions sans zone propre

### 4.1 Moteur de contexte et adresse (CA-CTX)

**Principe** (v1 4.6, règles 1 à 3) : un seul état ; les vues émettent des intentions (`agir`, `salle.js:62-83`) ;
l'état les applique, écrit l'adresse, puis tout se redessine (`rendre`, `salle.js:634`) ; le survol reste dehors.

**Les clés de l'état**

| Clé | Sens | Défaut | Adresse dans M | Adresse (spéc.) | Historique | Remise à zéro |
|---|---|---|---|---|---|---|
| `d` | Disposition | `explorer` | oui | oui | remplace | onglet « Explorer » |
| `t` | Thème | `population` | oui | oui | remplace | — |
| `q` | Question | `ages` (choix de M, à valider par T) | oui | oui | remplace | — |
| `c` | Couche | `indice-de-vieillissement` (première couche publiée de la question) | oui | oui | remplace | changer de question |
| `s` | Sélection (commune `21425`, institution `e:<siren>`) | M : `21425` ; **spéc. :** aucune (4.8) | oui | oui | remplace | Échap |
| `l` | Lieu principal (`d:21`, `e:<siren>`, `c:<code>`) | `d:21` | oui | oui | **ajoute** | fil d'Ariane |
| `pol` | Compétence | `mobilite` | en DI-ACT | en DI-ACT | remplace | — |
| `cmp` | Communes ajoutées (8 au plus) | aucune | oui | oui | remplace | « Effacer la comparaison » (**spéc.** ; M : un par un) |
| `cf` | Type de comparaison | `semblables` | **non** | oui | remplace | dialogue « Comparer à » |
| `per` | Période | toute la série | **non** | oui | remplace | « Toute la période » |
| `k` | Classe allumée (indice à partir de 0) | aucune | **non** | oui | remplace | Échap, second clic |
| `o` | Lieu ouvert | aucun | **non** | oui | **ajoute** | Échap, « Fermer » |
| `sans` | Calques désactivés (`epci`, `lieux`) | aucun | **non** | oui | remplace | case à cocher |
| — | Survol, tri du tableau, hauteur de la feuille, cadre visible | — | non | non | aucun | — |

`archi` (mode Architecture) appartient à la maquette seule.

**Intentions** de M : `disposition`, `theme`, `question`, `couche`, `selection`, `entrer`, `lieu`, `classe`,
`comparer`, `politique`, `lieu-ouvert`, `archi`, `compare`, `periode`, `effacer`. **Spéc. :** ajouter `calque` ;
`periode` doit être appelée par la frise (M ne l'appelle jamais).

| Rubrique | Spécification |
|---|---|
| Rôle | Tenir le contexte partagé ; le rendre partageable par un lien ; faire marcher le retour arrière. |
| Données et source | L'adresse de la page ; aucun serveur. Requêtes à clé (règle 4) : une requête par fichier publié, partagée entre les vues, oubliée en cas d'échec pour pouvoir réessayer (comme `demander`, `SalleDesCartes.svelte:7-19`) ; **spéc. :** une requête dépassée par un nouveau choix est annulée (le site ne le fait pas). |
| Module | PU-CTX |
| Chargement | Ne s'applique pas au moteur : chaque vue porte ses états. |
| Vide | Adresse vide : valeurs par défaut (tableau ci-dessus). |
| Erreur | Valeur inconnue dans l'adresse : valeur par défaut, et une ligne dans le panneau « Le lien contenait une valeur inconnue ({clé}) : valeur par défaut appliquée. » (règle 6). M valide le thème, la couche et `cmp` (`salle.js:47-50`), pas `d`, `q`, `s` ni `l`. |
| Indisponible | Ne s'applique pas. |
| Permission | Ne s'applique pas : aucune clé ne demande de compte. Un dossier (C2) garde ces clés et la version des données (règle 7). |
| Souris, clavier, toucher | Ne s'appliquent pas : le moteur n'a pas de geste. |
| Contexte et historique | `pushState` pour `l` et `o`, `replaceState` pour le reste (`salle.js:58`). Retour arrière : relire l'adresse, recadrer sans animation, redessiner (`salle.js:84`). **Spéc. :** une clé absente de l'adresse reprend sa valeur par défaut ; M garde la valeur courante (`salle.js:46-47`) : revenir à une entrée sans `s` ni `cmp` ne les efface pas. |
| Liens | Toutes les zones. |
| Accessibilité | **Le focus ne se perd pas.** M réécrit le panneau entier à chaque intention (`innerHTML`, `salle.js:534`) : le bouton qui vient d'être activé (« Comparer », un tri, une compétence) disparaît et le focus tombe sur la page. **Spéc. :** ne redessiner que ce qui change, ou rendre le focus à l'élément de même clé (`data-*`). |
| Règle 2 | M écrit l'état hors des intentions à trois endroits : `etat.d` (`salle.js:652`), `etat.an` (`salle.js:690`), les calques (`salle.js:680`). **Spéc. :** tout passe par une intention. |
| Test | U : depuis l'adresse par défaut, `selection("21154")` → `s=21154` et `history.length` inchangé ; puis `entrer("c:21154")` → `history.length` + 1. U : `?d=xyz&q=zzz` → `d=explorer`, `q` = première question du thème, ligne d'avertissement. U : entrée A `s=21425`, entrée B sans `s` ; retour de A à B → `s` vide (**M échoue**). C : activer « Comparer » au clavier → le focus reste sur ce bouton, devenu « Comparé » (**M échoue**). |
| Écart avec le site | Le site n'écrit que `m`, `q`, `c`, `lieux`, `l`, `p`, toujours en remplaçant (`SalleDesCartes.svelte:793-810`) ; changer de lieu change de page. |
| Cycle | C0b. |

**Aiguillage du panneau** (`salle.js:524-536`), dans cet ordre :

1. un lieu ouvert → fiche du lieu (4.5) ;
2. DI-PREP → état PERM (2.4) ;
3. DI-ACT → fiche de l'institution sélectionnée ou du lieu principal (3.13) ; sinon, une commune sélectionnée →
   « Qui tient quoi » (3.9) ; sinon **spéc. :** « Choisir une commune ou une institution » et la liste des 19
   intercommunalités (M montre toujours la CC du Montbardois) ;
4. une commune sélectionnée → DI-DIAG (en-tête, synthèse, répartition, tableau, série, exploration) ou DI-EXP
   (en-tête, synthèse, explication, exploration, trois questions) ;
5. sinon → la question et l'invitation à choisir (3.6, « Vide »).

### 4.2 Voir en tableau (CA-TAB)

| Rubrique | Spécification |
|---|---|
| Rôle | Donner l'équivalent complet de la carte (RGAA) : chaque commune, sa valeur, son état. |
| Données et source | Couche courante. M : colonnes Commune, Intercommunalité, unité, Classe ; tri par nom (`salle.js:611-617`). **Spéc. :** ajouter État et Fiabilité ; en tête, les lignes Côte-d'Or et intercommunalités (références) ; tri sur chaque colonne, par nom d'abord ; un champ « Filtrer les communes ». En DI-ACT : commune, porteurs, fondement (M montre la couche, même en DI-ACT). |
| Module | PU-CARTE |
| Chargement | Avec la couche. |
| Vide | Ne s'applique pas : 698 lignes ; couche absente : « Pas encore disponible : cette couche n'est pas encore publiée. » |
| Erreur | ERR dans le dialogue. |
| Indisponible | Cellule : le mot de l'état. Colonne Classe : M donne « — » pour la classe 0 et décale les autres (1.7). |
| Permission | Ne s'applique pas (public). |
| Souris | « Voir la carte en tableau » (rail) ouvre le dialogue ; clic sur une ligne : ferme et sélectionne (`salle.js:660`). |
| Clavier | M : lignes focalisables (`tabindex="0"`), Entrée ferme et sélectionne (`salle.js:704`). **Spéc. :** un bouton dans la première cellule (une ligne focalisable n'est pas annoncée comme une commande) ; Échap ferme (natif). |
| Toucher | M : bouton masqué au téléphone (rail masqué). **Spéc. :** dans le menu « Plus ». |
| Contexte et historique | Sélection : remplace. Après le choix, le focus va au titre du panneau. |
| Liens | Carte, panneau, légende (classes), tableau CSV (mêmes colonnes). |
| Accessibilité | Dialogue nommé ; `<caption>` ; `<th scope="col">` ; tableau défilant (60 % de la hauteur, `salle.css:155`). |
| Test | C (cas CT3) : la ligne d'Ancey indique « Moins de 70 » (M affichait « — » ; corrigé, EM1). E : ouvrir, aller à Montbard au clavier, Entrée → dialogue fermé, `s=21425`. A : axe-core sans violation dans le dialogue. |
| Écart avec le site | Rien dans la salle du site ; les graphiques du site ont « Voir les données en tableau » (`graphiques/Tableau.svelte`). |
| Cycle | C0b. |

### 4.3 Comparaison : « Comparé à » (CA-CMP)

| Rubrique | Spécification |
|---|---|
| Rôle | Choisir le groupe de référence : communes semblables (défaut), voisines, intercommunalité ; plus le choix libre (4.4). Jamais de classement. |
| Données et source | Fiche : `groupe`, `groupe_taille`, `semblables`, `voisines` ; membres de l'intercommunalité. Dialogue (`salle.js:672-675`) : « Comparer {nom} à… », description du groupe, trois choix, et « Maj + clic sur la carte ajoute une commune à la comparaison. La comparaison se lit en disposition « Diagnostiquer et comparer ». » |
| Module | PU-DIAG |
| Chargement | Le dialogue s'ouvre tout de suite ; la description du groupe suit la fiche (CHG-2). |
| Vide | Aucune sélection : M titre « Comparer  à… » (nom vide). **Spéc. :** « Le choix s'applique à la commune que vous choisirez. » |
| Erreur | Fiche illisible : choix « semblables » et « voisines » inertes, « Groupe non chargé », « Réessayer ». |
| Indisponible | Groupe absent : choix inerte et sa raison. Comparaison impossible (v1 4.8) : sous le tableau, « {n} des {m} communes comparées n'ont pas de valeur publiée pour cette couche. » |
| Permission | Ne s'applique pas (public). |
| Souris | Clic sur « Comparé à » : dialogue ; changer de choix : intention `compare` (`salle.js:679`), le libellé du bandeau suit. |
| Clavier | Boutons radio natifs ; Échap ferme. |
| Toucher | M : bouton masqué au téléphone. **Spéc. :** dans l'en-tête de la feuille. |
| Contexte et historique | `cf` (**spéc.**), remplace. |
| Liens | Tableau (3.11), libellé du bandeau, explication (nom du groupe), Garder (le lien doit garder `cf`). |
| Accessibilité | `<fieldset>` et `<legend>` « Comparer à » (M : des paragraphes). |
| Test | C : choisir « voisines » → libellé « communes voisines », adresse `cf=voisines`, lignes du tableau tirées de `voisines`. |
| Écart avec le site | Groupe des semblables dans la fiche ; page « Comparer ». |
| Cycle | C1. |

### 4.4 Sélection multiple (Maj + clic)

| Rubrique | Spécification |
|---|---|
| Rôle | Composer une comparaison libre de 8 communes au plus. |
| Données et source | Codes des communes ; contour en tirets sur la carte (`salle.js:159`, `223`). |
| Module | PU-DIAG |
| Chargement, erreur | Ne s'appliquent pas : aucune requête propre (les valeurs viennent de la couche). |
| Vide | Liste vide : rien n'est dessiné ; le tableau propose d'ajouter (3.11). |
| Indisponible | Neuvième commune : M retire la plus ancienne sans rien dire (`salle.js:73`). **Spéc. :** annonce « Comparaison limitée à 8 communes : {nom} retirée. » |
| Permission | Ne s'applique pas (public). |
| Souris | Maj + clic sur la carte, ou « Comparer » dans l'en-tête : ajoute ou retire. |
| Clavier | « Comparer » ; Maj + Entrée sur la carte (**spéc.**, 3.3). |
| Toucher | « Comparer » dans la feuille. |
| Contexte et historique | `cmp`, remplace. Échap ne vide pas la comparaison ; « Effacer la comparaison » le fait (**spéc.**). |
| Liens | Carte, tableau des comparés (titre « … et {n} ajoutée(s) par Maj + clic », `salle.js:448`), lien de la vue. |
| Accessibilité | Annonces « {nom} ajoutée à la comparaison ({n} sur 8). » et « {nom} retirée de la comparaison. » (M : aucune). Le contour en tirets est une forme, pas une couleur. |
| Test | U : neuf ajouts distincts → 8 codes, le premier retiré. E : Maj + clic sur Semur-en-Auxois puis Châtillon-sur-Seine → `cmp=21603,21154`. |
| Écart avec le site | Aucune sélection multiple dans `SalleDesCartes.svelte` (aucune occurrence de `shiftKey`). Le lasso de v1 4.7 n'est pas maquetté : à planifier. |
| Cycle | C1. |

### 4.5 Lieux de la question

| Rubrique | Spécification |
|---|---|
| Rôle | Montrer les organismes que nomme la question (au plus une couche de symboles) ; ouvrir la fiche d'un lieu et son ressort. |
| Données et source | `cartes/acteurs.json` : `lieux` (`id`, `n`, `k`, `x`, `y`, `c`, `r` ; 1 069 lieux dans M), `types` (famille, forme, ressort, thèmes, mission ; registre `contenus/acteurs-carte.yaml`), `familles`. M ramène `x`, `y` (unités du fond SVG) en longitude et latitude (`construire_donnees.py:139-143`) ; **spéc. :** la chaîne publie longitude et latitude. Question : `lieux[]` (`organismes[]`, `employeurs` avec codes d'activité, `zones[]`, `role`, `pourquoi`). M n'utilise que `organismes` (`salle.js:227`) : pour `population/ages`, crèches (88.91) et établissements pour personnes âgées (87.10, 87.30) n'apparaissent pas. Mairies seulement à l'échelle d'une intercommunalité ou d'une commune (`salle.js:229`). Couleur par famille : palette catégorielle d'Atlas (`salle.js:21-22`), à valider par T. |
| Module | PU-CARTE (carte), PU-PANNEAU (fiche du lieu) |
| Chargement | `acteurs.json` à la première demande ; la carte s'affiche sans les lieux en attendant. |
| Vide | Ligne de légende « Aucun lieu de ce type dans {zone}. » |
| Erreur | ERR dans la légende ; l'aplat n'est pas touché. |
| Indisponible | Type sans position publiée : « {type} : positions pas encore publiées ». Employeurs et zones : C1. |
| Permission | Ne s'applique pas (public). |
| Souris | Survol : curseur main (`salle.js:173`) ; **spéc. :** lecture au survol (3.5). Clic : fiche du lieu (famille, nom, commune, ressort, mission, provenance, « Fermer », `salle.js:516-523`) et ressort souligné (`--terre`). **Spéc. :** la carte se centre sur le lieu (comme `choisirLieu`, `SalleDesCartes.svelte:1545-1555`). |
| Clavier | M : lieux inaccessibles au clavier. **Spéc. :** liste « Lieux de la question dans {zone} » dans le panneau d'Explorer, un bouton par lieu ; Entrée ouvre la fiche ; Échap la ferme. |
| Toucher | Cercles de 3,5 à 7 px de rayon (`salle.js:163`) : **spéc. :** zone de toucher d'au moins 24 px (requête sur une boîte autour du doigt). |
| Contexte et historique | `o` (**spéc.**), ajoute ; « Fermer » et Échap l'effacent (`salle.js:79`). Case « Lieux de la question » : `sans` (**spéc.**). |
| Liens | Carte (ressort), panneau, légende (familles), calques. |
| Accessibilité | **Spéc. :** un pictogramme par famille en plus de la couleur (v1 4.10) ; M : cercles de couleur seuls. La fiche dit « souligné en orange » (`salle.js:521`) : **spéc. :** « souligné d'un trait épais ». |
| Test | C : `q=ages`, `l=d:21` → types `pmi` et `mda`, sans mairies. C : `l=e:242101491` → seuls les lieux des 33 communes. E : clic sur un lieu → titre du panneau = son nom ; « Fermer » → panneau d'avant ; retour arrière → lieu fermé (**spéc.**). |
| Écart avec le site | Lieux du thème par palier (loin, communes, rues), employeurs selon leur nombre de salariés, zones BD TOPO, patrimoine, liste dans l'onglet « Lieux » (`SalleDesCartes.svelte:2354-2369`). |
| Cycle | C1. |

### 4.6 Dialogues

| Rubrique | Spécification |
|---|---|
| Rôle | Un seul dialogue modal (`#dialogue`, `salle.html:108`) pour : la carte en tableau, « Comparer à », « Garder ». |
| Données et source | Celles de chaque contenu (4.2, 4.3, 2.5). |
| Module | PU-HOTE (structure de page) ; contenu selon l'appelant. |
| États | Ceux du contenu. |
| Souris | Bouton « Fermer » en bas (`form method="dialog"`). Clic sur le fond : ne ferme pas (comme M). |
| Clavier | `showModal()` : le fond devient inerte ; Échap ferme (natif) ; M n'efface pas la sélection quand un dialogue est ouvert (`salle.js:701`). **Spéc. :** à l'ouverture, focus sur la première commande ; à la fermeture, focus rendu au bouton d'origine, explicitement (le comportement du navigateur est à vérifier). |
| Toucher | Largeur min(880 px, 94 %), hauteur 86 % au plus (`salle.css:152`). |
| Contexte et historique | Ouvrir un dialogue n'écrit rien dans l'état. |
| Accessibilité | `aria-labelledby` vers le titre `h2` (absent de M). |
| Test | E : ouvrir « Voir la carte en tableau », Échap → dialogue fermé, focus sur « Voir la carte en tableau ». A : nom du dialogue lu à l'ouverture. |
| Écart avec le site | Le site ouvre des fenêtres (« Acteurs ») et des bulles. |
| Cycle | C0b. |

### 4.7 Annonces aux lecteurs d'écran

Une seule zone d'annonce polie (`#annonce`, `salle.html:110`). Règles : polie, jamais « assertive » ; un message à la
fois ; vider la zone avant de répéter un même texte (sinon il n'est pas relu).

| Événement | Texte | Dans M |
|---|---|---|
| Clic sur une commune | « {Nom} choisie. {valeur} {unité}. » puis, si le focus est sur la carte, « Entrée pour y entrer. », sinon « Bouton Entrer dans le panneau. » | Oui, toujours « Entrée pour y entrer » (`salle.js:183`) |
| Flèche sur la carte | « {Nom} : {valeur} {unité}. » | Oui (`salle.js:280`) |
| Entrée, « Entrer », fil d'Ariane | « Lieu principal : {nom}. » | Entrée et « Entrer » seulement (`salle.js:281`, `654`) |
| Choix dans la recherche | « {Type} : {nom}. » | Oui (`salle.js:567`) |
| Nombre de résultats | « {n} résultats, {m} affichés : précisez la saisie. » | Non |
| Thème, question, couche | « Question : {nom}. Couche : {titre}. » | Non |
| Classe allumée ou éteinte | « {Libellé} : {n} communes allumées. » ; « Filtre effacé. » | Non |
| Comparaison | « {Nom} ajoutée à la comparaison ({n} sur 8). » ; « … retirée … » | Non |
| Échap | « Sélection effacée. », « Filtre effacé. », « Fiche du lieu fermée. » | Non |
| Lieu ouvert | « {Nom} : fiche ouverte. » | Non |
| Période | « Période : {début} à {fin}. » | Non |
| Exports | « Image téléchargée : {fichier}. », « Tableau téléchargé : {fichier}. », « Lien de la vue copié. » | Lien seulement (`salle.js:605`) |
| Chargement de plus de 1 s, erreur | Textes CHG-2 et ERR (1.5) | Non |

Test : A (NVDA et Firefox) : clic sur Montbard → le texte est lu une fois ; Maj + clic sur Semur-en-Auxois → « Semur-en-Auxois
ajoutée à la comparaison (1 sur 8). ». Cycle : C0b.

### 4.8 Première utilisation

| Rubrique | Spécification |
|---|---|
| Rôle | Ce que voit quelqu'un qui arrive sans paramètre dans l'adresse. Pas de visite guidée en surimpression. |
| Données et source | Valeurs par défaut (4.1). M présélectionne Montbard (`salle.js:41`) pour montrer un panneau rempli. **Spéc. :** aucune sélection ; carte cadrée sur la Côte-d'Or ; légende ouverte (repliée au téléphone). |
| Module | PU-CTX |
| Chargement | CHG-1 sur chaque zone. |
| Vide | Panneau : « Quels âges, quels besoins ? », « Combien d'enfants et de personnes âgées, et qui les accueille et les accompagne ? », puis « Choisir une commune sur la carte (clic, ou flèches du clavier), ou la chercher (Ctrl K). » et une ligne d'aide fixe : « Clic : choisir. « Entrer » : y aller. Maj + clic : comparer. » avec le lien « Aide au clavier » (dialogue reprenant la section 5). |
| Erreur | Celles des zones ; la recherche et la carte en tableau restent accessibles. |
| Indisponible | Ne s'applique pas. |
| Permission | Rien n'est mémorisé d'une visite à l'autre : une préférence enregistrée demande un compte (A1). Donc pas de « ne plus afficher », pas de bandeau de cookies (rien n'est déposé). |
| Gestes | Ceux des zones. |
| Contexte et historique | L'adresse par défaut n'ajoute pas d'entrée d'historique. Arrivée par un lien : l'adresse s'applique telle quelle ; une valeur inconnue suit 4.1 (« Erreur »). |
| Liens | Toutes les zones. |
| Accessibilité | Premier arrêt de tabulation : « Aller à la carte » (`salle.html:16`). |
| Test | E : ouvrir la salle sans paramètre → pas de `s` dans l'adresse ; le panneau titre « Quels âges, quels besoins ? » ; `history.length` = 1. E : ouvrir un lien `?…&s=21425&cmp=21603&cf=voisines&per=1990-2023` → les cinq valeurs sont appliquées. |
| Écart avec le site | Le site s'ouvre sur une page de territoire, avec sa carte. |
| Cycle | C1. |

## 5. Tableau des gestes

« Hist. » : effet sur l'historique du navigateur (A = ajoute, R = remplace, — = aucun). « M » : ce que fait la
maquette quand elle diffère de la spécification.

### 5.1 Souris

| Geste | Élément | Effet | Contexte | Hist. | M |
|---|---|---|---|---|---|
| Survol | Commune (carte) | Boîte de lecture, trait de survol, ligne du tableau allumée | — | — | Pas de contour de la barre |
| Survol | Lieu (carte) | Boîte de lecture du lieu | — | — | Curseur seul |
| Clic | Commune | Sélection ; panneau ; annonce | `s` | R | — |
| Clic | Lieu | Fiche du lieu ; ressort souligné ; carte centrée | `o` | A | Hors de l'adresse, R, pas de centrage |
| Clic | Fond hors des communes | Rien | — | — | — |
| Maj + clic | Commune | Ajoute ou retire de la comparaison ; annonce | `cmp` | R | Sans annonce |
| Double-clic | Carte | Rien | — | — | — |
| Molette | Carte | Zoom, sans touche à tenir | — | — | — |
| Glisser | Carte | Déplacer | — | — | — |
| Maj + glisser | Carte | Rien (réservé au lasso) | — | — | Zoom sur rectangle de MapLibre (à vérifier) |
| Clic | « Entrer » | Lieu principal ; recadrage ; annonce | `l` | A | — |
| Clic | « Comparer » | Ajoute ou retire | `cmp` | R | Focus perdu |
| Clic | Parent du fil d'Ariane | Lieu principal | `l` | A | Sans annonce |
| Clic | Thème, question, couche | Change la carte, la légende, la phrase | `t`, `q`, `c` | R | — |
| Clic | Classe (légende, barre de répartition) | Allume ou éteint | `k` | R | Classe décalée ; hors de l'adresse |
| Clic | « Où ? » | Allume la classe de la commune | `k` | R | Rien pour la classe 0 |
| Clic | « Pourquoi ? », « Quelles décisions ? » | Défilement, focus sur le titre visé | — | — | Défilement seul |
| Clic | Onglet de disposition | Disposition | `d` | R | — |
| Clic | « Compétences » | DI-ACT, ou retour à la disposition d'avant | `d` | R | Retour à Explorer |
| Clic | Compétence (rail, panneau) | Teintes des porteurs | `pol` | R | — |
| Clic | Structure (fiche d'institution) | Souligne son périmètre | — | — | Change de compétence |
| Clic | « (fiche) » d'un porteur | Fiche de cette institution | `s` | R | Fiche de la CC du Montbardois |
| Clic | Ligne du tableau des comparés | Sélection | `s` | R | — |
| Clic | En-tête du tableau | Tri ; second clic : sens inverse | — | — | Tri par valeur d'emblée |
| Clic | « Comparé à » | Dialogue ; un choix change le groupe | `cf` | R | Hors de l'adresse |
| Clic | « Voir la carte en tableau » | Dialogue | — | — | — |
| Clic | Ligne du tableau de la carte | Ferme et sélectionne | `s` | R | — |
| Clic | « Exporter », puis un item | Menu, puis export | — | — | — |
| Clic | « Garder » | Dialogue de permission | — | — | — |
| Clic | Option de recherche | Action du type (2.3) | selon le type | R ou A | — |
| Glisser | Curseur de la frise | Période ; séries suivies | `per` | R | Années figées, hors de l'adresse |
| Clic | Résumé « ③ Exploration », groupe de relations | Ouvre ou ferme | — | — | — |

### 5.2 Clavier

| Touche | Élément | Effet | Contexte | Hist. | M |
|---|---|---|---|---|---|
| Ctrl K, Cmd K | Partout | Focus dans la recherche | — | — | — |
| / | Au focus de l'en-tête (proposé, V2-30 ; le site l'active partout hors d'un champ) | Focus dans la recherche | — | — | Absent |
| ↓, ↑ | Recherche | Option active | — | — | — |
| Entrée | Recherche | Choisit l'option active, sinon la première | selon le type | R ou A | — |
| Échap | Recherche | Ferme la liste, puis vide le champ | — | — | Ferme seulement |
| Tab, Maj + Tab | Partout | Ordre de 2.1 | — | — | — |
| ←, →, ↑, ↓ | Carte | Commune voisine dans la direction ; annonce | `s` | R | — |
| Maj + flèches | Carte | Déplace la carte d'un huitième | — | — | Absent |
| Entrée | Carte | Entrer dans la commune choisie | `l` | A | — |
| Maj + Entrée | Carte | Ajoute ou retire de la comparaison | `cmp` | R | Absent |
| +, =, − | Carte | Zoom | — | — | — |
| 0 | Carte | Recadre sur le lieu principal | — | — | Absent |
| Échap | Partout, hors dialogue | Ferme le menu ou le lieu ouvert, puis éteint la classe, puis efface la sélection | `o`, `k`, `s` | R | Menu Exporter non fermé |
| Échap | Dialogue | Ferme ; focus rendu au bouton d'origine | — | — | Retour du focus à vérifier |
| ←, →, Début, Fin | Onglets des dispositions | Disposition | `d` | R | Début et Fin absents |
| Flèches | Groupes radio (thème, question, compétence) | Choix suivant ou précédent | `t`, `q`, `pol` | R | Seules les couches (radios natifs) |
| Entrée, Espace | Classe (légende, barre) | Allume ou éteint | `k` | R | — |
| ↓, ↑, Début, Fin, Échap | Menu Exporter | Parcourir, fermer | — | — | Absents |
| ←, →, Page, Début, Fin | Curseurs de la frise | Période (valeur lue : l'année) | `per` | R | Valeur lue : un rang |
| Entrée, Espace | Poignée de la feuille | Hauteur suivante | — | — | — |
| ↑, ↓ | Poignée de la feuille | Plus haute, plus basse | — | — | Absent |
| Entrée | Ligne (bouton) du tableau de la carte | Ferme et sélectionne | `s` | R | — |

### 5.3 Toucher

| Geste | Élément | Effet | Contexte | Hist. | M |
|---|---|---|---|---|---|
| Toucher | Commune | Sélection ; la feuille montre « Entrer » et « Comparer » | `s` | R | — |
| Toucher | « Entrer » | Lieu principal | `l` | A | — |
| Toucher | « Comparer » | Ajoute ou retire | `cmp` | R | — |
| Toucher | Lieu | Fiche du lieu (zone de toucher de 24 px au moins) | `o` | A | Cible de 7 à 14 px |
| Un doigt, glisser | Carte | Déplacer | — | — | — |
| Deux doigts, pincer | Carte | Zoom, sans rotation | — | — | — |
| Double toucher | Carte | Rien | — | — | À vérifier |
| Toucher puis glisser | Carte | Zoom à un doigt | — | — | À vérifier |
| Toucher | Poignée | Hauteur suivante | — | — | — |
| Glisser | Poignée | La feuille suit le doigt ; hauteur la plus proche au relâchement | — | — | Change au relâchement seulement |
| Toucher | Titre de la légende | Déplie ou replie | — | — | — |
| Toucher | Listes « Disposition », « Question » (et, spéc., « Couche », « Compétence », « Période ») | Choix | `d`, `t`, `q`, `c`, `pol`, `per` | R | Disposition et question seulement |
| Toucher | Bouton « ‹ {parent} » | Remonte d'un niveau | `l` | A | Absent (fil masqué) |
| Toucher | Menu « Plus » | Garder, voir en tableau, calques, comparaison | — | — | Absent |

## 6. Écarts entre la maquette et la spécification

### 6.1 Défauts de la maquette, vérifiés dans le code et les données

Les plus graves d'abord. Aucun n'enfreint une règle de la chaîne : ils sont dans la maquette seule.

| N° | Écart | Où | Pourquoi c'est grave | Correction attendue |
|---|---|---|---|---|
| EM1 | Les classes sont lues à partir de 1 ; la chaîne les numérote à partir de 0 | `salle.js:105`, `211`, `216`, `355`, `433`, `616`, `665` | La première classe est peinte dans la couleur « sans donnée » (103 communes pour l'indice de vieillissement) ; **tout zéro classé en première classe paraît sans donnée**, contre la règle « un zéro n'est jamais un secret » ; les autres teintes, la phrase de classe, le filtre, le repère et la colonne Classe sont décalés d'un rang | Indice à partir de 0 partout (1.7) |
| EM2 | Une fiche d'institution fausse : toute institution autre que la CC du Montbardois affiche la CC du Montbardois | `salle.js:530`, `661` | Information fausse affichée comme vraie ; `LISEZMOI.md` dit que les autres boutons « sélectionnent leur périmètre sans ouvrir de fiche » : ni l'un ni l'autre (la couche `selection` ne dessine que des communes, `salle.js:222`) | « La fiche de {nom} n'est pas encore publiée. » et périmètre souligné |
| EM3 | Lectures : `{nom}` laissé tel quel (7 lectures sur 12) ; « undefined » quand la lecture n'a qu'un côté (5 sur 12) ; valeur égale au seuil lue « au-dessus » | `salle.js:103` | Phrase publique fausse ou cassée | Modèle de 1.7, comme `territoire.js:149` |
| EM4 | Une seule phrase pour tous les états : « Le producteur ne diffuse pas cette valeur ; la carte la hachure » | `salle.js:100` | Faux pour « Hors du champ », « Moins de 20 cas » (seuil du service, RG16), « Pas encore disponible » | Phrase de l'état (1.6) |
| EM5 | Tableau des comparés trié d'emblée par valeur décroissante | `salle.js:443` | Montre un classement sans que l'utilisateur l'ait demandé (RG20) | Ordre alphabétique par défaut |
| EM6 | Perte de fonctions sous 768 px, donc au zoom 200 % d'un écran de 1 440 px : fil d'Ariane, période, comparaison, Garder, rail (couches, lentilles, calques, « Voir en tableau »), frise ; source cachée dans la légende | `salle.css:181`, `187-188`, `195` | WCAG 1.4.4 et 1.4.10 ; au téléphone, on ne peut ni remonter, ni changer de couche, ni voir la carte en tableau | 2.1 (« Toucher ») et menu « Plus » |
| EM7 | Focus perdu à chaque intention (panneau réécrit en entier) | `salle.js:534` | Le clavier et le lecteur d'écran repartent du début de la page | 4.1 (« Accessibilité ») |
| EM8 | Adresse incomplète (`cf`, `per`, `k`, `o`, `sans` absents) ; une clé absente garde sa valeur au retour arrière | `salle.js:46-58` | Le lien partagé ne redonne pas la vue ; le texte du dialogue « Garder » promet plus que ce que garde le lien | 4.1 |
| EM9 | « Les communes voisines » ne compare à personne | `construire_donnees.py:31` (champ `voisines` non embarqué) | Comparaison vide sans explication | Embarquer `voisines` |
| EM10 | Date et effectif écrits en dur : « (2023) » pour la population, « 698 communes » | `salle.js:369`, `105`, `395`, `435` | Règle « pas de date écrite en dur » | `cartouche.population_millesime` ; effectifs calculés |
| EM11 | Nature de la valeur figée (« Statistique publique », « mesurée par le producteur ») ; fiabilité `o` jamais montrée | `salle.js:376`, `252` | La provenance affichée peut être fausse (couches « administratif ») ; RG22 non appliquée | `famille` et `o` |
| EM12 | Un seul motif pour tous les états | `salle.js:126-133`, `218` | On ne distingue pas le secret de l'absence de source | Deux motifs (1.6), à valider par T |
| EM13 | Frise : années affichées figées ; intention `periode` jamais appelée ; valeur lue = un rang | `salle.js:543-544`, `690` | Lecture fausse pendant le geste ; période hors du lien | 3.14 |
| EM14 | Série : population seule, quelle que soit la question ; points reliés par-dessus les années manquantes | `salle.js:455-459` | 15 questions sur 27 n'ont aucune série, les autres en ont d'autres que la population | 3.12 |
| EM15 | Lieux de la question : `employeurs` et `zones` ignorés ; lieux inaccessibles au clavier ; couleur seule | `salle.js:227`, `162-165` | Réponse partielle ; RGAA | 4.5 |
| EM16 | « Exerce {n} des 11 compétences » calculé sur les porteurs de Montbard | `salle.js:481` | Chiffre faux dès qu'une commune membre diffère | 3.13 |
| EM17 | Exports : zéro écrit « valeur » ; point décimal ; communes seules ; en DI-ACT, la couche au lieu des compétences ; image sans états ni version des données | `salle.js:588-603` | La preuve jointe est incomplète | 2.6 |
| EM18 | Règle 2 enfreinte à trois endroits | `salle.js:652`, `680`, `690` | Vues qui écrivent l'état : source de désaccords entre vues | 4.1 |
| EM19 | Menu Exporter sans flèches ni Échap ; Échap efface la sélection pendant que le menu reste ouvert | `salle.js:670`, `701` | Motif ARIA du menu non respecté | 2.6 |
| EM20 | Textes différents pour le même état : « non renseigné » (survol) et « Aucune structure ne la déclare ici dans le registre » (panneau) | `salle.js:249`, `398` | Deux lectures d'un même fait | Texte unique |
| EM21 | Lien « Sources et méthode » vers un dossier du code source | `salle.js:396` | Lien mort pour un utilisateur | Pages du site (3.8) |
| EM22 | Zone `feuille` absente du DOM ; zone `decisions` posée deux fois | `salle.html:96`, `salle.js:409`, `503` | Le mode Architecture ne montre pas la feuille | Poser `data-zone="feuille"` sur le panneau au téléphone |
| EM23 | Recherche : pas de zone de statut ; « ste » et l'apostrophe typographique ignorés ; ordre par position seulement ; une intercommunalité autre que la CC du Montbardois ne change pas la sélection | `salle.js:552-566` | Annonces et pertinence en retrait du site | 2.3 |
| EM24 | Commentaire faux : la barre de la répartition ne s'allume pas au survol | `salle.js:254-255` | Lien carte → graphique annoncé mais absent | 3.5 |
| EM25 | Dialogue « Comparer à » sans sélection : titre « Comparer  à… » | `salle.js:672` | Texte cassé | 4.3 |
| EM26 | `LISEZMOI.md` renvoie au bilan des captures dans `../essais/`, dossier absent | `LISEZMOI.md`, fin | Vérification annoncée non retrouvée | Ajouter le dossier ou corriger le renvoi |

**État au 28 novembre, après correction** : EM1 à EM5, EM9, EM10, EM20, EM21, EM25 et EM26 sont corrigés dans la maquette et
vérifiés (`maquettes/LISEZMOI.md`, « Défauts trouvés par la relecture, et corrigés »). Pour EM2, le panneau dit que la
fiche n'est pas embarquée, mais le périmètre n'est pas encore souligné. Les autres écarts restent ouverts.

### 6.2 Ce que la maquette simule ou restreint (déclaré dans `LISEZMOI.md`)

- Un seul département (les contours de la Côte-d'Or) ; la France entière dépend de la décision D9 de la version 1.
- Aucun fond de plan ; plan BD TOPO au C1.
- Index de recherche embarqué, sans anciennes communes ni codes postaux.
- Une seule fiche d'institution (CC du Montbardois) ; 37 fiches de communes (CC du Montbardois, Dijon, trois
  semblables de Montbard) ; ailleurs, pas d'enjeux ni de semblables.
- Garder et Préparer : permission expliquée, rien n'est enregistré.
- Export Word, lentilles Finances et Risques : visibles et inertes, avec leur cycle.
- Frise : elle règle les séries ; la carte n'a qu'un millésime.
- Historique des compétences : registre en vigueur seul (modèle bitemporel proposé au cycle 0 bis, T0b-13).

### 6.3 Ce que la maquette ne fait pas encore (demandé par cette spécification)

- **Aucun état de chargement ni d'erreur n'est exercé** : tout est embarqué dans `donnees.js` (4,4 Mo). Les textes
  CHG-1, CHG-2 et ERR sont à construire et à tester avec des fichiers servis séparément.
- Requêtes à clé et annulation des requêtes dépassées (règle 4).
- Zoom sémantique (v1 4.4) : M n'a qu'un niveau, les communes ; le site a deux niveaux et les quartiers IRIS.
- Raccourcis « / », Maj + flèches, 0, Maj + Entrée ; aide au clavier ; flèches dans les groupes radio et le menu.
- Liste des lieux au clavier ; pictogrammes de famille ; lecture des lieux au survol.
- Lasso et géographie à façon (v1 4.4 et 4.7).
- Menu « Plus », bouton « ‹ parent » et listes « Couche », « Compétence », « Période » au téléphone.
- Lignes « références » (intercommunalités, département) et colonnes État et Fiabilité dans la carte en tableau.

## 7. Points à vérifier

| N° | Point | Comment le vérifier |
|---|---|---|
| PV1 | MapLibre 4.7.1 : `doubleClickZoom.disable()` coupe-t-il aussi le double toucher ? Le zoom « toucher puis glisser » reste-t-il actif ? | Essai sur téléphone réel ou émulé, et lecture des gestionnaires de MapLibre |
| PV2 | Le zoom sur rectangle (Maj + glisser) est-il actif dans M ? | Essai à la souris ; il n'est pas désactivé dans `salle.js` |
| PV3 | MapLibre rend-il son canevas focalisable (double arrêt de tabulation avec `#carte`) ? | Parcours au clavier, inspecteur |
| PV4 | MapLibre suit-il le redimensionnement du conteneur quand le panneau change de largeur ? | Passer d'Explorer à Diagnostiquer sans redimensionner la fenêtre |
| PV5 | MapLibre respecte-t-il « mouvement réduit » pour ses boutons de zoom ? | Préférence système activée |
| PV6 | Après un glisser de la poignée, un clic s'ajoute-t-il (hauteur changée deux fois) ? | Essai au toucher et à la souris |
| PV7 | Au toucher, le choix dans la recherche au `mousedown` marche-t-il partout ? | Safari iOS et Chrome Android |
| PV8 | Le navigateur rend-il le focus au bouton d'origine à la fermeture du dialogue ? | Chrome, Firefox, Safari |
| PV9 | À la hauteur basse (132 px), le nom et « Entrer » restent-ils visibles ? | Capture à 375 × 812 |
| PV10 | Contraste des traits (sélection, comparaison) sur les teintes les plus foncées | Mesure sur captures |
| PV11 | État de « Aucune exploitation » (34 valeurs) : catégorie ou zéro ? | Avec T et `proto/publication.py:695` |
| PV12 | Fichier qui donne le code Sxxx d'une couche (la couche ne porte que « INSEE ») | `registres/indicateurs_prototype.yaml`, par la `fiche` |
| PV13 | « Le plus proche, à N km » quand un lieu manque : la chaîne publie-t-elle cette donnée ? | `cartes/acteurs.json`, `bilan` |
| PV14 | Comportement du site pour la répartition, la page « Comparer », la fiche d'institution et l'extrait Word | `EspaceAnalyse.svelte`, `routes/comparer`, `FenetreActeurs.svelte`, `docx.js` |
| PV15 | Affichage du nom d'un élu dans son rôle public sur la fiche d'institution (RG31) | Décision de T (V2-28) |
| PV16 | Choix proposés par ce document : deux motifs d'état, menu « Plus », Maj + flèches, Maj + Entrée, ↑ et ↓ sur la poignée, Maj + glisser réservé au lasso, question par défaut, aucune présélection | Décision de T (V2-29) |

## 8. Bilan

- **Éléments spécifiés : 29.** Les 21 zones (sections 2 et 3) et 8 fonctions sans zone (section 4) : moteur de
  contexte et adresse (avec l'aiguillage du panneau), voir en tableau, comparaison, sélection multiple, lieux de la
  question, dialogues, annonces, première utilisation. Plus trois tableaux de gestes (souris, clavier, toucher).
- **Écarts de la maquette : 26** (6.1), dont cinq graves : classes décalées d'un rang (un zéro y paraît sans donnée),
  fiche d'institution fausse, lectures cassées, phrase d'état unique, tableau trié par valeur d'emblée.
- **Points à vérifier : 16** (section 7), dont 9 sur MapLibre et le toucher, à régler par un essai dans un navigateur,
  et 2 décisions de T (PV15, PV16). Les essais sont N1 à N3 de `plan-essais.md` (section 7) ; les décisions, V2-28 et
  V2-29.
- Rien n'a été exécuté dans un navigateur pour ce document.
