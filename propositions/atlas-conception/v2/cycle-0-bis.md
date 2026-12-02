# Le cycle 0 bis découpé en tâches (livrable L5)

Le cycle 0 bis pose les fondations. Il ne montre rien de neuf à un utilisateur, mais tout le reste en dépend.
Critères d'acceptation de la version 1 (dossier 7) :

- Montbard et Dijon s'affichent comme dans l'onglet Carte actuel ;
- les budgets de 7.4 sont tenus ;
- il n'y a plus qu'un seul composant de carte.

La version 2 ajoute deux choses :

- l'archivage de chaque version des données ;
- le lancement des actifs humains (juriste, expert, séances).

Chaque tâche suit le gabarit de `developpement-avec-claude.md` (section 2). Elle est terminée selon la définition de
cette même section : tests, captures regardées, relecteur, `ATTENTES.md`, commit.

**Avant la première tâche, il faut tes réponses** sur V2-01 (dépôt distant), V2-03 (garde-fous) et V2-04 (seuil de
taille). V2-02 (session de confiance) ne bloque que l'essai d'orchestration O15. Sans V2-01, les tâches peuvent
commencer, mais tout le travail repose sur un seul disque.

**Les tailles** : S, une heure ; M, deux à trois heures ; L, une session entière. Une session dure de deux à quatre
heures, ta relecture comprise (estimation, `03-technique-et-cycles.md`, 3.12).

**La commande de vérification** : `.venv\Scripts\python.exe taches.py tests-rapides`. Elle est notée « les tests
rapides » dans les fiches.

## 1. Vue d'ensemble

| Lot | Tâches | Sessions (estimation) | Sur le chemin critique |
|---|---|---|---|
| A. Méthode et sauvegarde | T0b-01 à T0b-06 | 5 | T0b-06 seulement : il sert de référence à toute la suite |
| B. Données gardées | T0b-07, T0b-08 | 1,5 | T0b-07 seulement : T0b-21 l'attend |
| C. Objets et identifiants | T0b-09 à T0b-12 | 3,5 | Oui (étape 1) |
| D. Relations et contexte | T0b-13 à T0b-17 | 5 | Oui (étape 2) |
| E. Carte MapLibre à parité | T0b-18 à T0b-30 | 12 | Oui (étape 3) |
| F. Actifs humains préparés | T0b-31 à T0b-33 | 2,5 | Non, mais leur délai est extérieur |
| **Total** | **33 tâches** | **29,5 sessions** | 22,5 sur le chemin critique, plus 13 h d'essais (G1, G2, R2, R3) |

La première estimation de `03-technique-et-cycles.md` disait 26 sessions. Le découpage en trouve 29,5. Il ajoute ce
qu'elle ne comptait pas : la préparation des actifs humains (lot F), la correction des carreaux Filosofi (T0b-08) et
les captures de référence (T0b-06). Les essais G1 et G3 ne sont pas comptés ici : ils sont dans `plan-essais.md`.

## 2. L'ordre de passage

Les tâches d'une même vague sont indépendantes. Celles dont les fichiers sont disjoints pourraient se faire en
parallèle, si l'essai O15 le justifie (`developpement-avec-claude.md`, section 5). Sinon, on les fait l'une après
l'autre, dans l'ordre du tableau.

| Vague | Tâches | Pourquoi à ce moment |
|---|---|---|
| 0 | T0b-01, T0b-31, T0b-32, T0b-33 | La sauvegarde d'abord. Les dossiers du juriste, de l'expert et des séances partent tout de suite : leur délai est extérieur. |
| 1 | T0b-02, T0b-03, T0b-05, T0b-07 | La mémoire et les garde-fous avant le code. L'archivage dès que possible : chaque jour d'attente perd une version. |
| 2 | T0b-04, T0b-06 | Les outils de vérification avant la première modification visible |
| **Recalage** | — | Après les cinq premières tâches de code, on compare les durées mesurées aux tailles estimées (section 5) |
| 3 | T0b-08, T0b-09, T0b-18 | Filosofi attend ton accord (V2-21) ; les identifiants ouvrent le chemin critique ; les tuiles n'attendent que l'essai G1 |
| 4 | T0b-10 | Les schémas, dont dépendent quatre tâches |
| 5 | T0b-11, T0b-12, T0b-13, T0b-15 | Les types, le contrat de la valeur, la table des relations, le magasin du contexte |
| 6 | T0b-14, T0b-16, T0b-19 | Les relations publiées ; la salle actuelle sur le contexte ; le composant de carte |
| 7 | T0b-17, T0b-20, T0b-21 | Tableau et provenance ; légende et états ; la publication par thème, qui raccourcit la boucle des migrations |
| 8 | T0b-22 | Budgets et repli |
| 9 | T0b-23 | La première question migrée, avec la parité complète, et ta recette |
| 10 | T0b-24, T0b-25 | La lentille compétences ; la première question à équipements |
| 11 | T0b-26, puis T0b-27, puis T0b-28 | Les 25 autres questions |
| 12 | T0b-29, puis T0b-30 | Le clavier et le lecteur d'écran ; la bascule, après ta recette |

### Les chaînes de dépendances

- **Les objets** : T0b-09 → T0b-10, puis trois branches :
  - T0b-10 → T0b-11 et T0b-12 ;
  - T0b-10 → T0b-13 → T0b-14 ;
  - T0b-10 → T0b-15 → T0b-16 → T0b-17 (qui attend aussi T0b-12).
- **La carte** : essai G1 → T0b-18 → T0b-19 (qui attend aussi T0b-15) → T0b-20 → T0b-22.
- **La boucle rapide** : T0b-07 → T0b-21.
- **Les migrations** : T0b-23 attend T0b-17, T0b-20, T0b-21 et T0b-22. Puis :
  - T0b-23 → T0b-24 (qui attend aussi T0b-14) ;
  - T0b-23 → T0b-25 → T0b-26 → T0b-27 → T0b-28 → T0b-29 (qui attend aussi l'essai G2) → T0b-30.
- **Les références** : T0b-06 doit être fait avant T0b-14, T0b-16, T0b-20 et toutes les migrations, puisque leurs
  captures s'y comparent.
- **La méthode** : T0b-01 → T0b-03 → T0b-04, et T0b-05 → T0b-04.

### Le compte, tâche par tâche

Convention : L compte pour une session ; M pour une demi-session ou une session, selon l'effort ; S pour une
demi-session.

| Tâche | En bref | Taille | Sessions comptées |
|---|---|---|---|
| T0b-01 | Dépôt distant, état du chantier | S | 0,5 |
| T0b-02 | Découper `ATTENTES.md`, mettre `CLAUDE.md` à jour | M | 1 |
| T0b-03 | Crochets et permission (GF1 à GF5) | M | 0,5 |
| T0b-04 | Compétences, relecteur, passe locale (GF6 à GF12) | L | 1 |
| T0b-05 | Tests de la chaîne en cinq minutes | L | 1 |
| T0b-06 | Captures de référence | L | 1 |
| T0b-07 | Archivage des versions | L | 1 |
| T0b-08 | Filosofi 2021 et sa légende | M | 0,5 |
| T0b-09 | Identifiants stables | M | 1 |
| T0b-10 | Schémas JSON | L | 1 |
| T0b-11 | Types du site | M | 0,5 |
| T0b-12 | Contrat de la valeur | L | 1 |
| T0b-13 | Table des relations | L | 1 |
| T0b-14 | Publication des relations | L | 1 |
| T0b-15 | Magasin du contexte | M | 1 |
| T0b-16 | Salle actuelle sur le contexte | L | 1 |
| T0b-17 | Tableau et provenance | L | 1 |
| T0b-18 | Tuiles PMTiles | L | 1 |
| T0b-19 | Composant MapLibre et interrupteur | L | 1 |
| T0b-20 | Légende, états, survol | L | 1 |
| T0b-21 | Publication d'un seul thème | M | 0,5 |
| T0b-22 | Budgets et repli | L | 1 |
| T0b-23 | Migration de `population/ages` | L | 1 |
| T0b-24 | Lentille compétences | L | 1 |
| T0b-25 | Migration de `services/soins` | L | 1 |
| T0b-26 | Une question par autre thème | L | 1 |
| T0b-27 | Dix questions | L | 1 |
| T0b-28 | Les dix dernières | L | 1 |
| T0b-29 | Clavier et lecteur d'écran | L | 1 |
| T0b-30 | Bascule | S | 0,5 |
| T0b-31 | Dossier du juriste | L | 1 |
| T0b-32 | Relecture experte H4 | S | 0,5 |
| T0b-33 | Séances | M | 1 |
| **Total** | | | **29,5** |

## 3. Les fiches

### Lot A. Méthode et sauvegarde

```
Tâche T0b-01 : Brancher le dépôt distant et écrire l'état du chantier
Objectif        : le dépôt a une copie distante ; docs/etat.md dit où en est le chantier
Contrat         : entrées : l'adresse choisie par T (V2-01, E1 bis) ; sorties : un dépôt distant, docs/etat.md
                  (moins de 40 lignes) ; ne change pas : l'historique, les branches
Fichiers        : docs/etat.md ; configuration git du dépôt
Dépend de       : V2-01
Tests à écrire  : aucun
Vérification    : git remote -v ; la première poussée, faite par T ou avec son accord écrit (GF5)
Preuve          : la sortie de git remote -v et de git log --oneline -3 du dépôt distant
Qui valide      : T (adresse, visibilité, poussée)
Effort, modèle  : bas
Taille          : S
```

```
Tâche T0b-02 : Découper ATTENTES.md et mettre CLAUDE.md à jour
Objectif        : Claude ne lit plus 130 Ko à chaque séance ; CLAUDE.md ne contient plus de ligne périmée
Contrat         : entrées : ATTENTES.md, CLAUDE.md ; sorties : docs/vision.md, registre des décisions,
                  feuille de route, ATTENTES.md réduit au journal des demandes ; CLAUDE.md de moins de 80 lignes,
                  plus un CLAUDE.md par module (proto/, site/) ; ne change pas : le contenu des décisions
Fichiers        : ATTENTES.md, CLAUDE.md, proto/CLAUDE.md, site/CLAUDE.md, docs/
Dépend de       : E5 (accepté) ; V2-19 (ton accord sur le texte de CLAUDE.md)
Tests à écrire  : un test qui vérifie que chaque décision citée par le code existe dans le registre
Vérification    : les tests rapides ; aucune décision perdue (comptage avant et après)
Preuve          : le comptage des décisions et des demandes, avant et après
Qui valide      : T (texte de CLAUDE.md, partage de ATTENTES.md)
Effort, modèle  : moyen
Taille          : M
```

```
Tâche T0b-03 : Installer les crochets et la règle de permission (GF1 à GF5)
Objectif        : l'état revient après chaque résumé de contexte ; atlas.css et les registres partagés ne se
                  modifient pas sans T ; rien ne part vers le dépôt distant sans T
Contrat         : entrées : la liste acceptée en V2-03 ; sorties : .claude/settings.json, scripts de crochets,
                  crochet git pre-commit ; ne change pas : le code du prototype
Fichiers        : .claude/settings.json, .claude/crochets/, .git/hooks/pre-commit (ou outil d'installation)
Dépend de       : V2-03 ; T0b-01 (docs/etat.md existe)
Tests à écrire  : les essais O3 et O4, transformés en tests : une modification d'atlas.css est refusée ;
                  un git push est refusé
Vérification    : une compaction provoquée affiche l'état ; une écriture sur atlas.css est refusée
Preuve          : la sortie des deux refus et de l'affichage après compaction
Qui valide      : T (la liste ; aucune règle ne change sans lui)
Effort, modèle  : moyen
Taille          : M (une demi-session)
```

```
Tâche T0b-04 : Installer les compétences, le relecteur et la passe locale (GF6 à GF12)
Objectif        : ajouter une source, corriger un contrat, consigner une décision, publier et vérifier la carte
                  suivent chacune une procédure écrite ; le relecteur lit chaque diff ; taches.py ci existe
Contrat         : entrées : CLAUDE.md (étape 4), la définition de « terminé » ; sorties : cinq compétences, un
                  sous-agent en lecture seule, une tâche ci ; ne change pas : les règles métier
Fichiers        : .claude/skills/, .claude/agents/relecteur.md, taches.py
Dépend de       : T0b-03 ; T0b-05 (ci lance les tests accélérés)
Tests à écrire  : taches.py ci échoue si ruff, les tests rapides ou le contrôle des registres échouent
Vérification    : taches.py ci sur la branche ; le relecteur relit un diff qui contient une valeur devinée
                  (fabriquée pour l'essai, jamais committée) et la signale
Preuve          : la sortie de ci ; le compte rendu du relecteur
Qui valide      : T (la liste, V2-03)
Effort, modèle  : moyen
Taille          : L
```

```
Tâche T0b-05 : Ramener les tests de la chaîne à cinq minutes
Objectif        : les tests marqués chaine passent en cinq minutes sur le poste de référence
Contrat         : entrées : tests/synthetique.py, tests/test_chaine.py ; sorties : un échantillon synthétique
                  plus petit, les tests lents repérés ; ne change pas : ce que les tests vérifient
Fichiers        : tests/, taches.py
Dépend de       : essai O9 (liste des tests lents)
Tests à écrire  : aucun nouveau cas ; les tests existants restent, sur un échantillon plus petit
Vérification    : pytest -m chaine --durations=20, avant et après ; même nombre de tests
Preuve          : les deux durées, et la liste des tests lents avant et après
Qui valide      : Claude seul ; T si un test doit disparaître
Effort, modèle  : moyen
Taille          : L
```

```
Tâche T0b-06 : Prendre les captures de référence de la salle actuelle
Objectif        : chaque question de Montbard et de Dijon a sa capture de référence aux trois largeurs, prise
                  sur la salle actuelle, avant toute modification
Contrat         : entrées : le site construit ; sorties : 162 captures de référence (27 questions, deux
                  territoires, trois largeurs) hors du dépôt, avec leur liste et leur empreinte dans le dépôt ;
                  une tâche taches.py captures ; ne change pas : le site
Fichiers        : scripts/captures/ (repris de v2/maquettes/outils/capturer.mjs : puppeteer-core, rendu
                  WebGL logiciel), taches.py
Dépend de       : aucune
Tests à écrire  : la tâche signale un défilement de la page, une erreur de script, une capture vide
Vérification    : taches.py captures ; chaque capture regardée sur une planche
Preuve          : la planche, la durée (mesurée sur la maquette le 28 novembre : 2,3 à 11,7 s par vue selon
                  la série)
Qui valide      : Claude seul
Effort, modèle  : moyen
Taille          : L
```

### Lot B. Données gardées

```
Tâche T0b-07 : Archiver chaque version des données publiées
Objectif        : chaque publication reçoit un numéro de version et reste gardée, compressée, hors du dépôt ;
                  un fichier version.json dit laquelle est en ligne
Contrat         : entrées : donnees/sorties/site/ ; sorties : une archive par version, avec son empreinte
                  (H1) et la liste des sources et millésimes ; version.json ; ne change pas : le contenu publié
Fichiers        : proto/publication.py (ajout d'une étape), proto/archivage.py (nouveau), taches.py
Dépend de       : aucune
Tests à écrire  : deux publications identiques donnent la même empreinte ; une archive se relit ; version.json
                  ne contient aucun horodatage (règle de reproductibilité)
Vérification    : les tests rapides ; deux publications de suite, mêmes empreintes
Preuve          : la liste des archives, les empreintes
Qui valide      : T (où l'archive est gardée tant que V2-11 n'est pas tranché)
Effort, modèle  : moyen
Taille          : L
```

```
Tâche T0b-08 : Passer les carreaux Filosofi au millésime 2021 et corriger leur légende
Objectif        : la légende du calque des carreaux dit ce que fait l'INSEE (imputation pour les petits
                  carreaux) ; S351 charge le carroyage 2021
Contrat         : entrées : contrat S351, documentation de l'INSEE ; sorties : contrat corrigé, légende
                  corrigée ; ne change pas : les autres sources
Fichiers        : contrats/sources.yaml (S351), contrats/sources.lock.yaml, le module des carreaux, la légende
Dépend de       : V2-21 (ton accord : c'est un contrat et un libellé public) ; essai G13
Tests à écrire  : la somme des habitants des carreaux est stable ; la légende cite l'imputation
Vérification    : taches.py hors-ligne verifier ; les tests rapides ; capture du calque
Preuve          : le contrat avant et après, avec la raison (un commit par source, CLAUDE.md)
Qui valide      : T
Effort, modèle  : moyen
Taille          : M
```

### Lot C. Objets et identifiants (chemin critique, étape 1)

```
Tâche T0b-09 : Fixer les identifiants stables des objets
Objectif        : chaque objet publié a un identifiant qui ne change pas d'une publication à l'autre
Contrat         : entrées : les objets publiés aujourd'hui (communes, intercommunalités, institutions, lieux,
                  relations) ; sorties : une règle par famille (code INSEE et millésime pour un territoire, SIREN
                  pour une institution qui en a un, identifiant de la source pour un équipement), écrite dans
                  docs/ ; ne change pas : les adresses publiques des fiches
Fichiers        : docs/identifiants.md, proto/identifiants.py (nouveau)
Dépend de       : aucune
Tests à écrire  : deux publications donnent les mêmes identifiants ; aucun doublon par famille ; un ancien code
                  de commune se résout par la table de passage
Vérification    : les tests rapides
Preuve          : le nombre d'objets par famille et le nombre de doublons (zéro attendu)
Qui valide      : Claude seul ; T si une adresse publique devait changer
Effort, modèle  : élevé
Taille          : M
```

```
Tâche T0b-10 : Générer les schémas JSON des familles d'objets
Objectif        : chaque fichier publié a un schéma, généré depuis Python, et la publication le vérifie
Contrat         : entrées : les structures publiées ; sorties : contrats/schemas/*.json ; ne change pas : le
                  contenu des fichiers publiés
Fichiers        : proto/schemas.py (nouveau), contrats/schemas/, proto/publication.py (vérification)
Dépend de       : T0b-09
Tests à écrire  : chaque fichier publié est valide ; un champ retiré fait échouer un test
Vérification    : les tests rapides ; la publication complète valide tous les fichiers
Preuve          : le nombre de fichiers vérifiés par schéma
Qui valide      : Claude seul
Effort, modèle  : élevé
Taille          : L
```

```
Tâche T0b-11 : Générer les types du site depuis les schémas
Objectif        : un changement de schéma casse un contrôle du site
Contrat         : entrées : contrats/schemas/ ; sorties : types générés pour le site (JSDoc ou TypeScript) ;
                  ne change pas : le comportement du site
Fichiers        : site/src/lib/types/ (nouveau), script de génération, configuration du contrôle
Dépend de       : T0b-10
Tests à écrire  : un schéma modifié exprès fait échouer le contrôle du site (essai, non committé)
Vérification    : le contrôle des types du site ; les tests rapides
Preuve          : la sortie du contrôle, avant et après la modification d'essai
Qui valide      : Claude seul
Effort, modèle  : moyen
Taille          : M
```

```
Tâche T0b-12 : Écrire le contrat commun d'une valeur à sept états
Objectif        : toute valeur publiée porte son état, sa fiabilité, sa raison, sa source et son millésime, sous
                  la même forme dans tous les fichiers
Contrat         : entrées : les sept états (RG17), les fichiers publiés ; sorties : le schéma de la valeur,
                  repris par les autres ; ne change pas : les états eux-mêmes ni les valeurs
Fichiers        : contrats/schemas/valeur.json, proto/schemas.py, les modules qui publient des valeurs
Dépend de       : T0b-10
Tests à écrire  : un zéro n'est jamais un secret ; un secret garde le libellé du producteur ; une valeur sans
                  état fait échouer la publication
Vérification    : les tests rapides ; la publication complète
Preuve          : la répartition des 1,56 million de valeurs par état, avant et après (identique attendue)
Qui valide      : T si un état ou un libellé devait changer (règle)
Effort, modèle  : élevé
Taille          : L
```

### Lot D. Relations et contexte (chemin critique, étape 2)

```
Tâche T0b-13 : Construire la table des relations, bitemporelle
Objectif        : toutes les relations entre acteurs sont dans une seule table, avec les douze champs de la
                  version 1 (de, type, vers, territoire, debut, fin, source, preuve, regle, nature, certitude,
                  version) et vu_le, la date où Atlas l'a apprise
Contrat         : entrées : contenus/reseau.yaml, adhésions BANATIC, compétences résolues ; sorties : une table
                  DuckDB et son schéma ; ne change pas : les sept familles et les cinq degrés de certitude
Fichiers        : proto/relations.py (nouveau), proto/reseau.py, contrats/schemas/relation.json
Dépend de       : T0b-10 ; V2-27 (sens de « incertain »)
Tests à écrire  : chaque relation a une source ; une relation close garde sa fin ; « qui tenait la compétence à
                  une date » et « ce qu'Atlas en savait à une date » donnent la bonne réponse sur un cas fabriqué
                  dans les tests (jeu synthétique, jamais publié)
Vérification    : les tests rapides
Preuve          : le nombre de relations par famille et par source
Qui valide      : Claude seul ; T si une famille ou un degré devait changer (registre)
Effort, modèle  : élevé
Taille          : L
```

```
Tâche T0b-14 : Publier les relations et vérifier qu'aucune ne se perd
Objectif        : la fenêtre Acteurs lit la table des relations et montre les mêmes 81 relations sur la CC du
                  Montbardois
Contrat         : entrées : la table de T0b-13 ; sorties : acteurs/intercommunalites/*.json au nouveau format ;
                  ne change pas : l'affichage
Fichiers        : proto/publication.py (publier_acteurs), site/src/lib/reseau.js
Dépend de       : T0b-13
Tests à écrire  : pour chaque intercommunalité, l'ensemble des relations publiées est le même qu'avant
Vérification    : les tests rapides ; captures de la fenêtre Acteurs, comparées à T0b-06
Preuve          : la comparaison, intercommunalité par intercommunalité
Qui valide      : Claude seul
Effort, modèle  : moyen
Taille          : L
```

```
Tâche T0b-15 : Écrire le magasin du contexte partagé (CA-CTX)
Objectif        : lieu, sélection, question, couche, période, comparaison et disposition vivent dans un seul
                  magasin, lu et écrit dans l'adresse
Contrat         : entrées : la maquette (fonction agir() de salle.js) ; sorties : un module du site ; ne change
                  pas : les pages
Fichiers        : site/src/lib/contexte.js (nouveau), tests/js/
Dépend de       : T0b-10 (identifiants dans l'adresse)
Tests à écrire  : l'adresse redonne le même contexte ; un lieu inconnu ne casse rien ; retour arrière du
                  navigateur ; l'adresse porte toutes les clés du contexte (cf, per, k, o, sans compris) et
                  une clé absente reprend sa valeur par défaut au retour arrière (écart EM8 de la maquette)
Vérification    : les tests JavaScript ; les tests rapides
Preuve          : la sortie des tests
Qui valide      : Claude seul
Effort, modèle  : élevé
Taille          : M
```

```
Tâche T0b-16 : Brancher la salle actuelle sur le contexte partagé, sans changer l'affichage
Objectif        : SalleDesCartes.svelte lit et écrit le contexte partagé ; rien ne change à l'écran
Contrat         : entrées : T0b-15 ; sorties : la salle branchée, découpée en fichiers de 400 lignes au plus
                  pour les parties touchées (V2-04) ; ne change pas : l'affichage, les adresses
Fichiers        : site/src/lib/composants/SalleDesCartes.svelte et les fichiers qui en sortent
Dépend de       : T0b-15, T0b-06
Tests à écrire  : une adresse ouvre la même vue qu'avant
Vérification    : taches.py captures, comparées aux références de T0b-06
Preuve          : la comparaison (aucune différence au-delà de la tolérance)
Qui valide      : Claude seul
Effort, modèle  : élevé
Taille          : L
```

```
Tâche T0b-17 : Lire le tableau équivalent et la provenance depuis le contexte (CA-TAB, CA-PROV)
Objectif        : chaque carte a son tableau équivalent ; chaque « ? » ouvre la provenance de la valeur choisie
Contrat         : entrées : le contexte, le contrat de la valeur (T0b-12) ; sorties : deux composants branchés ;
                  ne change pas : la provenance existante
Fichiers        : site/src/lib/composants/Provenance.svelte, composant du tableau
Dépend de       : T0b-16, T0b-12
Tests à écrire  : le tableau donne les mêmes valeurs et états que la carte
Vérification    : captures ; lecture au clavier du tableau
Preuve          : captures et sortie des tests
Qui valide      : Claude seul
Effort, modèle  : moyen
Taille          : L
```

### Lot E. Carte MapLibre à parité (chemin critique, étape 3)

```
Tâche T0b-18 : Produire les tuiles PMTiles dans la chaîne
Objectif        : la chaîne produit les géométries des communes, intercommunalités et départements de la
                  Côte-d'Or en PMTiles, séparées des valeurs
Contrat         : entrées : le résultat de l'essai G1 ; sorties : une archive PMTiles par niveau, dans la sortie
                  publiée ; ne change pas : les fichiers de valeurs
Fichiers        : proto/tuiles.py (nouveau), proto/cartographie.py, taches.py
Dépend de       : essai G1
Tests à écrire  : deux productions donnent la même empreinte (H1) ; 698 communes présentes
Vérification    : les tests rapides ; taches.py h1
Preuve          : tailles, empreintes, durée
Qui valide      : Claude seul
Effort, modèle  : élevé
Taille          : L
```

```
Tâche T0b-19 : Écrire le composant de carte MapLibre, derrière l'interrupteur
Objectif        : ?carte=maplibre ouvre la nouvelle carte, sur le même contexte que l'ancienne
Contrat         : entrées : PMTiles, contexte, fond Plan IGN ; sorties : un composant de carte unique (PU-CARTE),
                  une liste des questions migrées dans un fichier de configuration ; ne change pas : l'ancienne
                  carte
Fichiers        : site/src/lib/composants/carte/ (nouveau), configuration des questions migrées
Dépend de       : T0b-18, T0b-15
Tests à écrire  : l'interrupteur coupé, rien ne change ; passer d'une carte à l'autre garde le lieu
Vérification    : taches.py captures ; aucune erreur de script
Preuve          : captures des deux cartes sur le même lieu
Qui valide      : Claude seul
Effort, modèle  : élevé
Taille          : L
```

```
Tâche T0b-20 : Donner à la nouvelle carte la légende, les états et le survol
Objectif        : mêmes classes et couleurs, secret hachuré, zéro coloré, « pas encore disponible » visible,
                  survol identique
Contrat         : entrées : couches publiées (classes, teintes) ; sorties : le style de la nouvelle carte ; ne
                  change pas : atlas.css
Fichiers        : site/src/lib/composants/carte/
Dépend de       : T0b-19, T0b-06
Tests à écrire  : chaque état a son rendu ; la légende compte les communes de chaque classe
Vérification    : captures comparées aux références, sur les états
Preuve          : la planche des états
Qui valide      : Claude seul
Effort, modèle  : moyen
Taille          : L
```

```
Tâche T0b-21 : Publier un seul thème
Objectif        : taches.py publier --theme <thème> republie un thème en moins d'une minute
Contrat         : entrées : l'entrepôt ; sorties : les fichiers du thème seulement ; ne change pas : le contenu
                  d'une publication complète (même empreinte)
Fichiers        : proto/publication.py, proto/__main__.py, taches.py
Dépend de       : T0b-07 (une publication partielle ne crée pas de version archivée)
Tests à écrire  : une publication partielle suivie d'une complète donne la même empreinte qu'une complète seule
Vérification    : les tests rapides ; la durée mesurée
Preuve          : la durée et les empreintes
Qui valide      : Claude seul
Effort, modèle  : moyen
Taille          : M
```

```
Tâche T0b-22 : Mesurer les budgets et écrire le repli sans WebGL 2
Objectif        : la nouvelle carte tient les budgets de 7.4 sur quatre pages ; sans WebGL 2, le tableau
                  s'ouvre
Contrat         : entrées : taches.py mesurer (Lighthouse, existe) ; sorties : mesures sur la nouvelle carte ;
                  le repli ; ne change pas : les budgets
Fichiers        : site/src/lib/composants/carte/, taches.py
Dépend de       : T0b-20 ; essais R2 et R3
Tests à écrire  : le repli s'affiche quand WebGL 2 manque
Vérification    : taches.py mesurer ; LCP, INP, CLS sur quatre pages
Preuve          : site/mesure.json, avant et après
Qui valide      : Claude seul ; T si un budget n'est pas tenu
Effort, modèle  : moyen
Taille          : L
```

```
Tâche T0b-23 : Migrer la question population/ages
Objectif        : la question des âges s'ouvre sur la nouvelle carte, à parité complète (3.2 de
                  03-technique-et-cycles.md), à Montbard et à Dijon
Contrat         : entrées : la question publiée ; sorties : la question dans la liste des migrées ; ne change
                  pas : la question, ses couches, ses lieux
Fichiers        : configuration des questions migrées, site/src/lib/composants/carte/
Dépend de       : T0b-20, T0b-21, T0b-22, T0b-17
Tests à écrire  : la phrase de synthèse est la même sur les deux cartes
Vérification    : captures comparées aux références ; budgets
Preuve          : planche avant et après, aux trois largeurs
Qui valide      : T (recette de la première question)
Effort, modèle  : élevé
Taille          : L
```

```
Tâche T0b-24 : Faire passer la lentille compétences sur la nouvelle carte
Objectif        : le mode compétences de la salle actuelle (politique choisie, porteur par commune, communes
                  où la loi s'applique, communes incertaines, « non déclaré ») marche sur la nouvelle carte
Contrat         : entrées : cartes/competences.json, la table des relations ; sorties : la lentille sur
                  MapLibre ; ne change pas : les règles de résolution des compétences
Fichiers        : site/src/lib/composants/carte/, composant de la lentille
Dépend de       : T0b-23, T0b-14
Tests à écrire  : une commune sans structure déclarée affiche « non déclaré », jamais une valeur devinée
Vérification    : captures des 11 politiques sur la CC du Montbardois
Preuve          : la planche des 11 politiques
Qui valide      : Claude seul ; T pour les libellés
Effort, modèle  : élevé
Taille          : L
```

```
Tâche T0b-25 : Migrer la question services/soins
Objectif        : la première question à équipements passe : lieux sur la carte, liste dans le panneau
Contrat         : comme T0b-23, avec les lieux (lieux.json, photos)
Fichiers        : configuration des questions migrées, site/src/lib/composants/carte/
Dépend de       : T0b-23
Tests à écrire  : chaque lieu publié a son point ; un lieu sans position est listé, pas placé au hasard
Vérification    : captures comparées aux références
Preuve          : planche avant et après
Qui valide      : Claude seul
Effort, modèle  : moyen
Taille          : L
```

```
Tâche T0b-26 : Migrer une question de chacun des cinq autres thèmes
Objectif        : cohesion/revenus, economie/emploi, environnement/risques, institutions/finances et
                  logement/parc passent sur la nouvelle carte
Contrat         : comme T0b-23
Fichiers        : configuration des questions migrées ; corrections du composant si un cas nouveau apparaît
Dépend de       : T0b-25
Tests à écrire  : un test par cas nouveau trouvé
Vérification    : captures comparées aux références
Preuve          : planche des cinq questions
Qui valide      : Claude seul
Effort, modèle  : moyen
Taille          : L
```

```
Tâche T0b-27 : Migrer dix des vingt questions restantes
Objectif        : dix questions de plus sur la nouvelle carte
Contrat         : comme T0b-23
Fichiers        : configuration des questions migrées
Dépend de       : T0b-26
Tests à écrire  : un test par cas nouveau
Vérification    : captures comparées aux références
Preuve          : planche des dix questions
Qui valide      : Claude seul
Effort, modèle  : moyen
Taille          : L
```

```
Tâche T0b-28 : Migrer les dix dernières questions
Objectif        : les 27 questions sont migrées
Contrat         : comme T0b-23
Fichiers        : configuration des questions migrées
Dépend de       : T0b-27
Tests à écrire  : un test par cas nouveau ; la liste des migrées compte 27 questions
Vérification    : captures comparées aux références, pour les 27 questions
Preuve          : planche complète
Qui valide      : Claude seul
Effort, modèle  : moyen
Taille          : L
```

```
Tâche T0b-29 : Rendre la nouvelle carte utilisable au clavier et au lecteur d'écran
Objectif        : zoom, déplacement et choix d'une commune au clavier ; la commune choisie est annoncée
Contrat         : entrées : le résultat de l'essai G2 ; la grammaire des gestes (02-design.md, 2.6) ; ne
                  change pas : les gestes à la souris
Fichiers        : site/src/lib/composants/carte/
Dépend de       : T0b-28, essai G2
Tests à écrire  : parcours au clavier automatisé sur une question ; le focus reste sur l'élément actionné
                  après chaque intention (écart EM7) ; sous 768 px, donc au zoom de 200 %, chaque fonction
                  reste accessible : fil d'Ariane, période, comparaison, Garder, couches, frise (écart EM6)
Vérification    : parcours avec NVDA, noté
Preuve          : le compte rendu du parcours
Qui valide      : Claude seul ; T pour la grammaire des gestes (choix visible)
Effort, modèle  : moyen
Taille          : L
```

```
Tâche T0b-30 : Faire de la nouvelle carte la carte par défaut
Objectif        : l'interrupteur s'inverse ; l'ancienne carte reste joignable un cycle (V2-20)
Contrat         : ne change pas : les adresses publiques
Fichiers        : configuration de l'interrupteur
Dépend de       : T0b-29 ; ta recette sur Montbard et Dijon
Tests à écrire  : sans paramètre, la nouvelle carte s'ouvre
Vérification    : captures ; budgets
Preuve          : planche et mesures
Qui valide      : T (recette)
Effort, modèle  : bas
Taille          : S
```

### Lot F. Actifs humains préparés par Claude

Ces tâches préparent un dossier. Le contact (juriste, expert, participants) est pris par toi ou par le porteur : je
n'écris à personne sans ton accord.

```
Tâche T0b-31 : Préparer le dossier du juriste sur les circuits de compétences
Objectif        : un juriste peut relire les 11 politiques, leurs règles par défaut et leurs fondements, sans
                  ouvrir le code
Contrat         : entrées : cartes/competences.json, contenus/politiques.yaml, proto/competences.py ; sorties :
                  un document (Word, par l'export existant) avec, par politique, la règle, le fondement, les cas
                  incertains et des exemples de communes ; ne change pas : les règles
Fichiers        : propositions/juriste/ (nouveau)
Dépend de       : aucune
Tests à écrire  : aucun
Vérification    : chaque règle publiée a sa ligne dans le dossier (comptage)
Preuve          : le comptage ; le document
Qui valide      : T (avant envoi)
Effort, modèle  : élevé
Taille          : L
```

```
Tâche T0b-32 : Préparer la relecture experte H4
Objectif        : le classeur des 20 communes et une note d'une page sont prêts à envoyer à l'expert
Contrat         : entrées : taches.py relecture (existe) ; sorties : classeur à jour, note ; ne change pas : les
                  points d'attention
Fichiers        : donnees/sorties/relecture-experte-H4.xlsx (régénéré), note dans propositions/
Dépend de       : aucune
Tests à écrire  : aucun
Vérification    : le classeur s'ouvre ; 20 communes
Preuve          : le classeur
Qui valide      : T (avant envoi)
Effort, modèle  : bas
Taille          : S
```

```
Tâche T0b-33 : Préparer les séances avec des utilisateurs
Objectif        : le questionnaire écrit sur dix phrases, le déroulé de 45 minutes et le formulaire de
                  consentement sont prêts
Contrat         : entrées : 01-fond.md (1.4) ; sorties : trois documents ; ne change pas : les phrases testées
Fichiers        : propositions/seances/ (nouveau)
Dépend de       : V2-13 (qui recrute)
Tests à écrire  : aucun
Vérification    : relecture par toi
Preuve          : les trois documents
Qui valide      : T
Effort, modèle  : moyen
Taille          : M
```

## 4. Ce qui n'est pas dans le cycle 0 bis

- **La recherche unifiée et la fiche d'objet.** Elles commencent au cycle 1 (étape 4 du chemin critique).
- **La suppression de l'ancienne carte.** Elle se fait un cycle plus tard, dans un commit à part, après ta validation
  de la liste des fonctions non reprises (V2-20).
- **Le passage à l'échelle nationale des tuiles** (essais G4 et G14). Il se fait au cycle 1.
- **La démarche vers un porteur.** Elle est à toi (V2-07) ; `01-fond.md` (1.3) en donne les éléments.

## 5. Le recalage après les cinq premières tâches de code

Les cinq premières tâches de code sont T0b-03, T0b-05, T0b-07, T0b-04 et T0b-06 (vagues 1 et 2, sans T0b-02, qui est
surtout de la rédaction). À la fin de la cinquième, j'écris dans `docs/etat.md` :

| Mesure | Comment |
|---|---|
| Durée réelle de chaque tâche, comparée à sa taille | Heure de début et de fin, notées dans la fiche |
| Nombre de résumés de contexte par tâche | Journal de la séance |
| Nombre d'interventions de ta part | Compté dans la séance |
| Défauts trouvés par les captures et par le relecteur | Compte rendu de la tâche |

Si l'écart moyen dépasse la moitié de la taille estimée, je refais le chiffrage du cycle 0 bis et des cycles suivants
(`03-technique-et-cycles.md`, 3.12), et je te le soumets avant la vague 3.
