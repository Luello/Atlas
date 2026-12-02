# Réponses aux exigences restées sans réponse

Le 28 novembre, la matrice de couverture (`matrice-couverture.md`, 12.2) comptait 56 exigences auxquelles aucun
document de la version 2 ne répondait. Ce document répond à chacune, le 2 décembre 2026. Pour chaque exigence, il dit :

- ce qu'Atlas fait, ou ce qu'il refuse de faire, et pourquoi ;
- où cela vit (module, disposition, document) et à quel cycle ;
- ce qui reste à décider par toi (code V2) ou à vérifier (essai).

Tout est une **proposition, à valider par toi**. Rien n'est construit, et aucun registre, seuil ou règle n'a changé.
Les codes (U, P, CA-, LE-, DI-, PU-, CH-, AT-) sont ceux de `referentiel-commun.md`.

## 1. Tes règles, reprises comme invariants

Ces règles viennent d'`ATTENTES.md` (sections 1 et 3) ou du cahier. La version 2 les appliquait sans les écrire. Elles
deviennent des **invariants** : une tâche qui en enfreint un n'est pas « terminée » (`developpement-avec-claude.md`,
section 2). Chacune a son contrôle.

| N° | Invariant | Exigences | Ce qu'il veut dire dans Atlas | Contrôle |
|---|---|---|---|---|
| INV1 | **Aucune intelligence artificielle dans le produit** | E1-1-09, C-2-22, A1-29 | Aucune fonction ne repose sur un modèle d'IA : ni texte généré, ni classement appris, ni résumé automatique. Les phrases viennent de modèles de phrases (RG30). Les méthodes sont déterministes, statistiques, géospatiales, relationnelles ou documentaires, et chacune s'explique derrière un « ? ». Claude sert à développer Atlas, jamais dans Atlas. | L'audit des dépendances (section 7, C-23-18) refuse toute bibliothèque de modèle de langue ou d'apprentissage dans `pyproject.toml` et `site/package.json` |
| INV2 | **Pas de fonction étrangère à la compréhension du territoire** | A1-02, A3-03 | Atlas ne prend ni rendez-vous, ni messagerie, ni gestion de demandes, ni agenda. Une fonction entre dans Atlas si elle sert l'une des trois questions (où est l'enjeu, pourquoi il compte, quelles décisions il éclaire) ou l'un des parcours P1 à P11. | Chaque fiche de tâche nomme le parcours ou la question qu'elle sert (gabarit de `cycle-0-bis.md`) ; une fiche qui n'en nomme aucun t'est soumise |
| INV3 | **Pas d'outil de reporting institutionnel** | C-2-06 | Les kits (ABS, ROB, diagnostic de PLU) rassemblent des données publiques sourcées pour un document que la collectivité écrit. Ils n'en produisent ni le texte, ni les conclusions, ni le suivi d'exécution. Atlas ne remplit aucune obligation de compte rendu à la place d'une collectivité. | Un kit livre un tableau sourcé et des cartes, jamais un document « prêt à voter » ; la relecture de chaque kit le vérifie |
| INV4 | **Les données et les personnes du niveau affiché** | A1-21, A3-16 | Sur une commune : ses chiffres, ses élus, ses équipements. Les niveaux au-dessus (intercommunalité, syndicats, département) n'y apparaissent que par leurs liens : « membre de », « exerce une compétence pour », délégués au conseil communautaire. C'est déjà la règle du site depuis le 17 novembre (`ATTENTES.md`, section 2). | Cas de test CT1 et CT8 (`specification-elements.md`, 1.8) : sur Montbard, aucun élu de la CC n'est listé comme élu de Montbard ; la CC apparaît dans Acteurs, avec la relation et sa source |
| INV5 | **Pas de prédiction du climat** : un renvoi vers Climadiag Commune | A3-01 | Aucune projection climatique n'est calculée ni affichée. Les questions de l'environnement et la lentille Risques (LE-RISQ, C3) portent un lien « Le climat futur de cette commune : Climadiag Commune (Météo-France) ». Le renvoi existe déjà dans le site (inventaire HC95). | La lentille Risques est relue contre cet invariant avant sa mise en service |
| INV6 | **Aucune voisine mise en avant** | A3-06 | La carte ne surligne pas les communes voisines de la sélection. Les voisines ne sont comparées que si l'utilisateur choisit « Les communes voisines » dans Diagnostiquer ; elles ne sont jamais proposées par défaut (V2-29). | Un test de composant vérifie qu'aucune commune n'est allumée après une sélection, hors de la sélection elle-même |
| INV7 | **Un lieu sans coordonnées sûres n'est pas placé** | A3-10 | Le contrat des objets localisés (V2-33) donne à chaque lieu une précision : point contrôlé, adresse, commune seulement, inconnue. Seuls les points contrôlés sont posés sur la carte. Les autres sont listés dans le panneau avec « position non vérifiée », et comptés dans le bilan de la chaîne, comme le fait déjà `proto/carte_acteurs.py`. | La chaîne refuse de publier un point sans précision ; le bilan compte les lieux non posés |

### La référence au jeu de stratégie (A1-05)

Tu as demandé le modèle ergonomique d'une carte de jeu de stratégie (Crusader Kings III, `ATTENTES.md`, section 1).
Voici ce qu'Atlas en reprend, et ce qu'il n'en reprend pas. La description du jeu vient de la connaissance générale
du jeu ; elle n'a pas été revérifiée sur le jeu lui-même (à vérifier).

| Dans le jeu | Dans Atlas | Où |
|---|---|---|
| La carte est le plateau permanent ; tout part d'elle et y revient | La salle : la carte ne quitte jamais l'écran ; le panneau change, pas la carte | 02-design (2.7), CA-CTX |
| Une hiérarchie de territoires emboîtés, lisible au zoom | Commune, intercommunalité, département, région ; le zoom et le fil d'Ariane passent d'un niveau à l'autre (ta carte hiérarchique du 15 novembre) | PU-CARTE, zone `ariane` |
| Des « modes de carte » : la même carte colorée selon une seule dimension | Les lentilles et les couches : une seule couche en aplat à la fois, choisie dans le rail | LE-COMP, LE-FIN, LE-RISQ ; 02-design (2.3) |
| Des infobulles emboîtées : un terme d'une infobulle ouvre sa propre explication | Le « ? » : chaque chiffre ouvre sa source, sa méthode et son état, et chaque terme de la méthode s'explique | CA-PROV, niveau 3 du panneau |
| Le panneau du territoire choisi, avec ses titulaires et ses liens | Le panneau de la sélection : synthèse, explication, exploration ; Acteurs pour les liens | PU-PANNEAU, DI-ACT |
| Des alertes au bord de l'écran | Les points d'attention, signalés sans conseiller (V2-05) | C3 |

**Ce qu'Atlas ne reprend pas** : le score, le classement des joueurs, les conseils d'action et l'avantage d'un camp.
Atlas montre sans conseiller (RG20 : aucun classement public). Rien du jeu (nom, image, icône) n'est repris : seulement
des principes d'ergonomie.

## 2. Les méthodes d'analyse

Ces méthodes sont des opérations du moteur d'analyse (étape 8 du chemin critique, `03-technique-et-cycles.md`, 3.12),
**au cycle 2**. Elles calculent sur les valeurs publiées, sans rien deviner. Une valeur à l'état « secret », « non
diffusé » ou « hors du champ » est exclue du calcul, et le résultat dit combien de communes en sont exclues. Aucune ne
classe les territoires (RG20).

| N° | Méthode | Exigences | Ce que le moteur calcule | Ce qui s'affiche | Où |
|---|---|---|---|---|---|
| AN1 | **Disparités** | E1-3.2-07, E1-4.3-11, E2-2-05, C-9-16 | Sur un périmètre (les communes d'une intercommunalité, d'un département) : le rapport entre le neuvième et le premier décile des valeurs communales, et l'écart entre la valeur la plus haute et la plus basse. Pour un effectif, la part de la population qui vit dans les communes de la première et de la dernière classe | Une phrase-modèle sous la répartition : « Entre les communes de {périmètre}, {indicateur} va de {min} à {max} ; le rapport entre les plus hautes et les plus basses est de {r}. » La répartition, déjà prévue (PU-DIAG), montre la même chose en barres | DI-DIAG, niveau 2 |
| AN2 | **Concentration** | E1-4.3-10 | Pour un effectif (emplois, établissements, logements vacants) : le nombre de communes qui en réunissent la moitié, et l'indice de Gini | « La moitié des {effectif} de {périmètre} se trouve dans {n} communes sur {N}. » Les communes ne sont pas nommées sur l'étage public, pour ne pas en faire un classement ; elles le sont dans l'atelier (V2-39) | DI-DIAG ; atelier |
| AN3 | **Densité** | E1-4.3-03 | La densité surfacique : un effectif divisé par la surface (km²), calculée sur les contours de la chaîne (S002). La densité lissée (par noyau) reste écartée, comme en version 1 (04, 4.5) : elle attribue des valeurs aux lieux entre les points, ce qui revient à deviner | Une couche ordinaire, en aplat par classes, avec la surface utilisée dans la méthode | Couches, CH-CALC |
| AN4 | **Croisement de deux variables** | E1-4.3-12, C-9-07 | Les communes réparties dans un tableau de trois classes sur trois (terciles de chaque variable), avec l'effectif de chaque case | Un tableau croisé de neuf cases et un nuage de points. Cliquer une case allume ses communes sur la carte, comme une classe. La carte garde **une seule couche en aplat** (02-design, 2.3) : pas de carte bivariée à neuf teintes | DI-DIAG |
| AN5 | **Sensibilité** | E1-3.4-06, C-9-20 | Comment un résultat change quand on change un choix de méthode : la discrétisation (classes à effectifs voisins, ou seuils fixes), le groupe de comparaison (semblables par taille seule, ou par taille et densité), un seuil simulé (S324) | Au niveau 3 : « Avec {autre choix}, {territoire} serait dans la classe {c} au lieu de {c'}. » Si rien ne change : « Ce résultat ne dépend pas de ce choix. » | Niveau 3 du panneau, C3 pour les seuils simulés |
| AN6 | **Facteurs associés, sans cause** | C-2-14 | Les indicateurs qui varient avec celui de la question sur les communes du département : corrélation de rang (Spearman) au-delà d'un seuil, à fixer par toi (V2-39, seuil statistique) | « Dans le département, les communes où {X} est élevé ont aussi souvent {Y} élevé. Cela ne veut pas dire que l'un cause l'autre. » Jamais le mot « explique » (version 1, 05, 5.4) | Niveau 2 (explication) |

## 3. Les relations et les interdépendances

### 3.1 Les relations permises entre objets (C-4-27)

La table des relations (T0b-13) n'accepte que ces couples. Les treize types existants viennent de
`contenus/reseau.yaml` ; les six derniers sont **nouveaux et proposés**. Toute relation hors de cette table est
refusée par le contrôle de la table.

| Type | Famille | De | Vers | Source attendue |
|---|---|---|---|---|
| `membre` | Gouvernance | Institution (commune, groupement) | Institution (groupement) | BANATIC |
| `preside` | Gouvernance | Personne (dans son mandat) | Institution | Répertoire national des élus |
| `rend_compte` | Gouvernance | Institution | Institution | Droit (article cité) |
| `exerce_pour` | Compétence | Institution | Territoire, pour une compétence | BANATIC, droit |
| `competences_propres` | Compétence | Institution | Territoire | Droit |
| `delegue` | Hiérarchie | Institution ou personne | Institution ou personne | Arrêtés, délibérations |
| `controle_legalite` | Contrôle | Institution (préfecture) | Institution | Droit |
| `controle_comptes` | Contrôle | Institution (chambre régionale des comptes) | Institution | Droit |
| `comptable` | Contrôle | Institution (service de gestion comptable) | Institution | Annuaire de l'administration |
| `subventionne` | Argent | Institution | Institution, par un projet | Subventions publiées (S209) |
| `percoit` | Argent | Institution | Territoire | Comptes, fiscalité |
| `exploite` | Contrat | Institution (opérateur) | Institution (autorité organisatrice) | Contrats publiés |
| `present` | Présence | Institution | Territoire, par un équipement | Annuaires, SIRENE |
| `navette_vers` *(proposé)* | Flux *(famille proposée)* | Territoire | Territoire | Navettes domicile-travail (S314), avec l'effectif |
| `etudie_vers` *(proposé)* | Flux | Territoire | Territoire | Mobilités scolaires de l'INSEE (à vérifier) |
| `dans_aire_de` *(proposé)* | Flux | Territoire | Territoire (pôle) | Aires d'attraction des villes (S312) |
| `porte` *(proposé)* | Projet | Institution | Projet | Subventions publiées |
| `finance` *(proposé)* | Argent | Financement | Projet | Subventions publiées |
| `s_applique_a` *(proposé)* | Document | Document stratégique | Territoire | Géoportail de l'urbanisme (HC13) |

**« Dépend de » n'est pas un type** (C-5-19). Le mot est trop vague, et il demanderait de juger. Les dépendances
s'écrivent par ces types sourcés : on va travailler ailleurs (`navette_vers`), on étudie ailleurs (`etudie_vers`), on
est dans l'aire d'un pôle (`dans_aire_de`), on a confié une compétence (`exerce_pour`).

### 3.2 Les réponses

| Exigences | Réponse | Où, quand |
|---|---|---|
| E1-4.4-01 Explorer les déplacements | Les navettes domicile-travail sont sourcées (S314). Les déplacements domicile-études viennent des mobilités scolaires de l'INSEE (à vérifier : fichier et licence). Les déplacements tous motifs n'ont pas de source ouverte par commune, à ma connaissance (à vérifier, par exemple pour une enquête de mobilité de Dijon Métropole) : Atlas le dit, au lieu de les estimer | Panneau de la commune : « Où vont les actifs qui habitent ici », effectifs des cinq destinations principales ; sur la carte, des traits d'épaisseur proportionnelle, dix au plus, seulement pour la sélection. C2 |
| E1-4.4-03, E1-4.4-09, C-21-12 Relations et dépendances entre communes ; cartes d'interdépendances | Une vue « Liens » dans Acteurs : pour la commune choisie, ses flux (`navette_vers`, `etudie_vers`), son aire (`dans_aire_de`) et ses appartenances (`membre`, `exerce_pour`), chacun avec sa source et son trait (`reseau.yaml` : la couleur n'est jamais seule) | DI-ACT, C2 ; les appartenances existent déjà, les flux au C2 |
| E1-4.4-07 Pôles et périphéries | Les aires d'attraction des villes (S312, déjà chargées) en couche catégorielle : pôle, couronne, hors aire. Le panneau dit : « {commune} est dans la couronne de l'aire de {pôle} », et, au C2, la part de ses actifs qui travaillent dans le pôle | Couche au C1 ; flux au C2 |
| C-5-19 « Dépend de » | Refusé comme type ; remplacé par les types sourcés de 3.1 | Table des relations (T0b-13) |
| C-5-07 Partenaires potentiels | Atlas ne désigne **pas** de partenaire « potentiel » : ce serait un conseil, et une inférence. Il montre les organismes qui agissent déjà sur la même politique dans le territoire ou à côté, avec leur relation et sa source. Le mot « potentiel » n'est jamais affiché | Acteurs, filtre « agit sur {politique} ». C1 |
| C-5-11 Dépendances avec d'autres problématiques | La version 1 écartait les dépendances calculées entre politiques comme spéculatives. Le refus est gardé. Atlas montre seulement les liens écrits dans le registre : les questions qui partagent une politique ou un indicateur (`contenus/sous-themes.yaml`, champs `politiques` et `couches`) | Panneau : « Questions liées ». C1 |

## 4. Les projets

| Exigences | Réponse | Où, quand |
|---|---|---|
| E1-3.5-02 Localiser les opérations | La précision dépend de la source. Les subventions de l'État (S209) et les programmes (Petites villes de demain, Action cœur de ville) ne donnent que la commune bénéficiaire. Un projet connu seulement à la commune n'est **pas** posé en point : ce serait inventer une position (INV7). Il est listé dans le panneau de la commune, et son nombre apparaît au survol. Seul un projet qui a une adresse ou une parcelle est posé | Contrat des objets localisés (V2-33) ; projets au C2 |
| E1-4.5-09 Historique des projets | La frise (CA-TEMPS) porte les projets d'un lieu à l'année de leur décision ou de leur financement. Cliquer un projet ouvre sa fiche | C2 |
| C-5-10 Projets connexes | Pas de rapprochement par mots sur l'étage public : c'est une inférence. Sont « connexes » les projets du même lieu, de la même politique et d'une période qui se recouvre : trois faits. Le rapprochement par mots reste possible dans l'atelier, comme une hypothèse à valider (nature « hypothèse », V2-27) | Fiche du projet, C2 |
| C-8-11 Projet, carte et financement synchronisés | Choisir un projet passe par le contexte partagé (une clé d'objet dans l'adresse) : la carte allume sa commune ou son point, le panneau montre ses financements (montant, financeur, année, source), la frise se place sur son année | CA-CTX, C2 |
| C-22-07 Cycle 5 : objectifs et évaluation | Un objectif est un indicateur choisi par la collectivité dans l'atelier, avec une valeur visée et une date. L'évaluation compare la série publiée à cette valeur, et affiche l'écart, sans jugement. Le cycle 5 reste conditionné au porteur et au territoire volontaire (V2-15) | C5, reporté |

## 5. L'interface

### 5.1 Le décompte des gestes (C-6-03, C-12-14, A1-04)

Gestes comptés **sur la spécification** (`specification-elements.md`) depuis l'ouverture de la salle, sans compte. Un
geste est un clic, un toucher, une touche ou une saisie. Ce sont des comptes raisonnés, pas une mesure : l'essai N1 les
joue sur la maquette, et les séances (V2-13) les mesurent avec de vrais utilisateurs.

| Parcours | Gestes | Détail |
|---|---|---|
| P3 Comprendre le vieillissement (Montbard) | 7 (5 si la question par défaut est `population/ages`, V2-29) | Ctrl K, « montbard », Entrée ; thème Population ; question « Âges » : la carte, la phrase de synthèse et les enjeux sont là. Diagnostiquer (semblables) ; Acteurs (qui tient l'action sociale) |
| P4 Trouver les institutions compétentes (inondations) | 6 | Ctrl K, « inondation », Entrée (question des risques) ; Acteurs ; compétence « Rivières » (GEMAPI) : la carte colore les porteurs ; clic sur une commune : le panneau nomme les structures et leurs sources |
| P6 Comparer les capacités financières | 7 | Ctrl K, nom de la commune, Entrée ; thème Institutions ; question « Finances » ; Diagnostiquer : le tableau des semblables ; changer de couche (taux d'épargne brute) |

**Le critère proposé** : une question d'un parcours trouve sa première réponse en sept gestes au plus, sans compte. Le
décompte sur le site actuel et sur les autres modèles d'interface de la version 1 (04, 4.1) reste à faire avec N1.

### 5.2 Les autres exigences d'interface

| Exigences | Réponse | Où, quand |
|---|---|---|
| C-14-12 Jouer les parcours sur les maquettes | P3, P4 et P6 sont joués sur la maquette dans l'essai N1 (une heure de plus), avec le décompte de 5.1 comme attendu | `plan-essais.md`, N1 ; cycle 0 bis |
| C-8-10 Synchroniser les documents | Un document (PLU, SCoT, PCAET) est un objet avec un territoire d'application (`s_applique_a`). Choisir une commune liste « Documents qui s'appliquent ici » ; choisir un document allume son périmètre. Les dates d'approbation viennent du Géoportail de l'urbanisme (HC13, essai G15) | Panneau, niveau 3 ; C2 |
| C-18-04 Explorateur d'entités | Pas de composant à part. On trouve un objet par la recherche unifiée (CA-RECH), par la liste des lieux de la question, ou par « Voir en tableau » étendu aux collections d'objets, avec des filtres dans l'atelier (C-18-14) | CA-TAB, C2 |
| C-18-13 Sélecteur de sources | Quand deux sources se recouvrent (population légale et estimation ; équipements par commune et au point), le registre fixe la source de référence de chaque indicateur. L'autre est montrée au niveau 3 : « Autre source : {source}, {valeur}, écart {e} ». Pas de choix libre sur l'étage public ; dans un dossier de l'atelier, le choix est permis et écrit dans le dossier | Niveau 3 ; atelier, C2 |
| C-18-14 Éditeur de filtres | Dans l'atelier : des conditions sur les communes ou sur une collection (valeur entre deux bornes, classe, état de la valeur, appartenance à un groupement), réunies par « et ». Le résultat est une sélection multiple, à comparer ou à garder. Le filtre est dans l'adresse. Sur l'étage public, le seul filtre est l'allumage d'une classe | AT-DOSS, CA-CTX ; C2 |
| C-21-02 Explorateur de situations | Évalué : une « situation » (par exemple « communes de moins de 1 000 habitants sans médecin à moins de 20 minutes ») est un filtre de l'éditeur ci-dessus, enregistré dans l'atelier. Ce n'est pas un produit à part. La liste qui en sort est alphabétique, jamais classée | C2, puis C3 avec les isochrones (CA-SPAT) |

## 6. L'échelle régionale (E1-4.2-04, C-7-11)

La région devient un territoire comme les autres, avec ses valeurs, **au cycle 2**, avec l'échelle nationale (décision
D9 de la version 1, essais G4 et G14). Les valeurs régionales viennent des producteurs quand ils les publient. Pour un
effectif, on peut aussi faire la somme des communes. Pour un taux, on ne fait jamais la moyenne des taux communaux. D'ici
là, la région reste « pas encore disponible » dans le fil d'Ariane (`specification-elements.md`, 2.2). C'est une
réponse reportée, avec son cycle et sa règle de calcul.

## 7. La technique

| Exigences | Réponse | Où, quand |
|---|---|---|
| C-9-30 Représentations compatibles | Un champ `representations` dans le registre des indicateurs, au vocabulaire fermé : `aplat_classes`, `aplat_divergent`, `symbole_proportionnel`, `categories`, `serie`, `repartition`, `tableau`. Règles : un taux ou un indice en aplat ; un effectif en symbole proportionnel (arbitrage C3) ; une catégorie en teintes catégorielles ; tout indicateur a un tableau. Modifier le registre est ta décision (V2-38) | Registre ; contrôlé par les schémas (T0b-10) |
| C-9-31 Calculé à la demande, précalculé ou repris de la source | Un champ `calcul` : `source` (le producteur publie la valeur à ce niveau, comme la population légale), `precalcule` (la chaîne la calcule à partir de plusieurs sources : taux, indices), `a_la_demande` (opérations du moteur sur une sélection libre : disparités, densité, croisements). Le classement des indicateurs se fait avec T0b-10, après V2-38 | Registre ; T0b-10 |
| C-16-25 Coût marginal d'une nouvelle famille | Il se mesure, au lieu d'être affirmé : durée de la tâche « ajouter une source » (compétence `ajouter-source`, `developpement-avec-claude.md`, section 7), relevée pour chacune des 33 sources sans fiche du lot de priorité 1. Cible : une session au plus pour une source simple | Mesure au cycle 1 |
| C-17-05 Index spatiaux | Étage public : aucune requête spatiale sur un serveur ; les tuiles PMTiles sont l'index spatial. Atelier : index GiST de PostGIS sur les géométries des objets dans PostgreSQL ; dans la chaîne, index R-tree de l'extension spatiale de DuckDB pour les rattachements | 03-technique (3.4) ; C2 |
| C-17-07 Vues matérialisées | L'étage public est entièrement précalculé par la chaîne. Dans l'atelier, une requête devient une table précalculée quand elle dépasse 500 ms au 95e centile sur une semaine de mesure (seuil proposé) | C2 |
| C-17-09 Requêtes limitées à l'emprise visible | Étage public : les tuiles ne chargent que la vue ; les lieux sont chargés par commune ou par tuile, jamais pour la France entière. Atelier : l'API exige une emprise pour toute collection de plus de 10 000 objets (seuil proposé) | CH-PUB, AT-API ; C2 |
| C-17-12 Virtualisation des tableaux | Au-delà de 1 000 lignes (la France entière en a 34 875), le tableau ne dessine que les lignes visibles. Seuil à confirmer par la mesure de l'INP sur le téléphone de référence (budget H2 : 200 ms au plus) | CA-TAB ; C1 (échelle nationale) |
| C-23-18 Contrôle des dépendances | Chaque mois et avant chaque mise en service : `pip-audit` (failles des paquets Python), `npm audit` (site), inventaire des licences (`pip-licenses`, et un outil équivalent pour npm), refus de toute bibliothèque d'IA (INV1). Les mises à jour se font une par une, tests passés. Sans dépôt distant, l'alerte automatique des services d'hébergement de code n'existe pas (E1 bis) | Chaîne lente (`taches.py`) ; maintenance (`01-fond.md`, 1.8) ; C1 |

## 8. Bilan

| Thème | Exigences | Après ce document |
|---|---|---|
| Tes règles | 12 (dont l'invariant « aucune IA », trois fois) | 12 complètes |
| Méthodes d'analyse | 11 | 11 complètes ; le seuil des facteurs associés et la concentration nommée attendent V2-39 |
| Relations et interdépendances | 9 | 8 complètes ; 1 partielle (les sources des déplacements hors travail, à vérifier) |
| Projets | 5 | 4 complètes ; 1 reportée (cycle 5) |
| Interface | 9 | 5 complètes ; 4 partielles (décompte mesuré et parcours joués : essai N1 et séances) |
| Échelle régionale | 2 | 2 reportées (cycle 2) |
| Technique | 8 | 6 complètes ; 2 partielles (classement des indicateurs après V2-38 ; coût marginal à mesurer) |
| **Total** | **56** (dont A3-01, que la relecture adverse jugeait déjà en partie traitée par l'inventaire, HC95) | **46 complètes, 7 partielles, 3 reportées ; aucune ne reste sans réponse** |

Le décompte exact par exigence est reporté dans `matrice-couverture.md` (colonne « Version 2 » et section 12).
