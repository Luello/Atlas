# Développer Atlas avec Claude : la stratégie (livrable L2)

Chaque recommandation dit d'où elle vient (exigence 4 bis.6) :

- **[Dn]** : la documentation de Claude Code ;
- **[An]** : un retour d'expérience d'Anthropic ;
- **[Tn]** : un retour d'expérience d'un tiers ;
- **mesure ici** : un fait mesuré sur ce dépôt ou pendant cette mission ;
- **raisonnement** : une déduction, à confirmer par un essai.

Les références renvoient à la bibliographie de `recherches/orchestration-claude-code.md` (section 6), où chaque source a
son adresse et sa date de consultation.

## 1. La mesure de départ, et les cibles

| Mesure | Aujourd'hui | Cible | Comment | Source |
|---|---|---|---|---|
| Boucle rapide (`taches.py tests-rapides`) | 44 s | Moins d'une minute, lancée automatiquement avant chaque commit | Crochet avant commit (section 7) | Mesure ici (27 novembre) ; [D1], [D7] |
| Tests de la chaîne (marqueur `chaine`) | 20 min 35 s sur un poste chargé ; 9 min sur un poste libre | 5 min | Un échantillon synthétique plus petit pour les tests d'intégration ; les tests les plus lents repérés par `pytest --durations=20` (essai O9) | Mesure ici ; ta mesure ; raisonnement |
| Publication complète | 5 min | Moins d'une minute pour une publication partielle par thème ; complète avant fusion seulement | Option `--theme` de la publication (tâche T0b-21) | Ta mesure ; raisonnement |
| Captures cartographiques | Manuelles avant cette mission | 14 vues aux trois largeurs en deux minutes au plus, à chaque modification de la carte | Le script de captures de la maquette (`maquettes/outils/capturer.mjs`, puppeteer-core) : 2,3 à 4,4 s par vue et 39 s pour 14 vues (série committée du 28 novembre) ; 2,6 à 11,7 s par vue et 78 s dans une série ultérieure du même jour (`maquettes/captures/bilan.json`) | Mesure ici (28 novembre) |
| Résumés de contexte | 47 en 21 jours, plus de deux par jour de travail | Au plus un par tâche ; aucune décision perdue | Tâches à la taille d'une session ; état écrit dans des fichiers ; crochet après compaction | Mesure ici ; [D4], [A1] |
| Plus gros fichier lu en entier | `SalleDesCartes.svelte`, 5 841 lignes (229 Ko), environ 60 000 jetons (estimation d'après la taille, à mesurer par O2) | Aucun fichier de plus de 400 lignes à lire en entier (seuil V2-04) | Découpage ; test de taille | Mesure ici ; [D4] |
| Interruptions par la limite d'usage | 4 pendant cette mission (27 au 29 novembre), 2 à 4 agents arrêtés à chaque fois | Aucun travail perdu ; au plus 2 ou 3 agents à la fois | Écrire par sections ; reprendre l'agent au lieu d'en relancer un | Mesure ici |

## 2. L'unité de travail : une tâche tient dans une session

Une tâche fait **une** chose, avec un contrat, des tests et une vérification. Elle tient dans une session sans
dépasser un résumé de contexte. Sources : [D1], [A1] (une fonctionnalité par session), [T6] (recherche, plan,
réalisation).

### Le gabarit d'une fiche de tâche

Chaque tâche du cycle 0 bis a sa fiche dans `cycle-0-bis.md`. Le gabarit :

```
Tâche T0b-NN : <titre à l'infinitif>
Objectif        : ce qui est vrai à la fin, en une phrase
Contrat         : entrées (fichiers, tables), sorties (fichiers, schéma), ce qui ne change pas
Fichiers        : la liste fermée des fichiers que la tâche peut modifier
Dépend de       : les tâches qui doivent être finies avant
Tests à écrire  : les tests nouveaux, avec leur cas
Vérification    : les commandes à lancer et le résultat attendu
Preuve          : ce que la session montre à la fin (sortie des commandes, captures)
Qui valide      : Claude seul, ou T (registre, seuil, règle, choix visible)
Effort, modèle  : section 9
Taille          : S (une heure), M (deux à trois heures), L (une session entière)
```

### La définition de « terminé »

Une tâche est terminée quand **tout** ce qui suit est vrai et montré :

1. `taches.py tests-rapides` passe. La sortie est collée dans le compte rendu. [D1]
2. Chaque correction a son test, qui échouait avant (`CLAUDE.md`). [T5]
3. Les contrôles des registres et `ruff` passent.
4. Pour une modification visible :
   - les captures aux trois largeurs (1 440, 1 000 et 375 px) ne montrent ni défilement de la page ni erreur de
     script ;
   - elles ont été regardées.

   Mesure ici : six défauts de la maquette n'ont été vus que sur les captures (un filtre mal écrit, une syntaxe de
   filtre périmée, un identifiant de bouton faux, des organismes vides, une page de 738 px sur téléphone, des
   identifiants bruts à la place des noms).
5. Le sous-agent relecteur a lu le diff sur les règles métier (section 7). [D5], [A3]
6. `ATTENTES.md` est à jour (journal des demandes).
7. Le commit est fait sur la branche du chantier, avec un message qui dit le pourquoi (E2).
8. Si la tâche touche un registre, un seuil ou une règle, elle s'arrête **avant** et demande à T (`CLAUDE.md`).

## 3. La mémoire du projet

### Ce que Claude lit, dans quel ordre

| Ordre | Fichier | Taille visée | Rôle | Source |
|---|---|---|---|---|
| 1 | `CLAUDE.md` à la racine | Moins de 80 lignes | Les interdits qui doivent survivre aux compactions, la commande de vérification, les adresses des autres fichiers | [D1], [D2], [T2] |
| 2 | `docs/etat.md` | Moins de 40 lignes | La branche, la tâche en cours, la dernière tâche finie, ce qui attend T. Réécrit à la fin de chaque tâche. | [A1] (fichier de progression) ; raisonnement |
| 3 | La fiche de la tâche | Une page | Le contrat et la vérification | [D1], [T7] |
| 4 | `CLAUDE.md` du module (`proto/`, `site/`) | Moins de 60 lignes | Les règles propres au module, chargées seulement quand on y travaille | [D2], [D3] |
| 5 | Les contrats et registres concernés | — | La vérité sur les données | Existe |

**Ce qui n'est pas lu à chaque séance** :

- `ATTENTES.md` (130 Ko, mesuré ; environ 30 000 jetons, estimation d'après la taille, à mesurer par O2). Il est
  découpé selon E5 : `docs/vision.md`, un registre des décisions, une feuille de route. Seul le journal des demandes
  reste dans `ATTENTES.md`. [D4].
- Les documents de conception, lus seulement quand la tâche les cite.

**Les lignes périmées de `CLAUDE.md`** (« git init », « 13 sources », « 17 indicateurs ») sont à corriger. Je te
soumets le texte avant de toucher au fichier (V2-19), car un sous-agent l'a relevé : ce n'est pas une décision de T.

### L'état écrit dans des fichiers, pas dans la conversation

Une décision prise en séance est écrite dans le dépôt **sur-le-champ** : registre des décisions, `docs/etat.md` ou la
fiche de tâche. Après un résumé de contexte, seul le disque fait foi. Un crochet `SessionStart` (déclencheur
`compact`) réaffiche l'état réel : `git status`, les derniers commits, le plan en cours. Sources : [D7] (recette
documentée), [D4], [A1].

## 4. L'économie de contexte

- **Des fichiers courts** : 400 lignes au plus (V2-04). Un composant de 5 841 lignes coûte environ 60 000 jetons à
  chaque lecture (estimation d'après sa taille, 229 Ko ; à mesurer par O2). Au-delà de 5 000 jetons, un fichier ne
  revient qu'en référence après une compaction. [D4].
- **Des index** : chaque dossier de plus de dix fichiers a un `LISEZMOI.md` d'une page, qui dit quel fichier fait
  quoi. Le schéma `maquettes/architecture.js` donne la carte des modules. [T1] (« une carte, pas un manuel »).
- **Des contrats lisibles** : schémas JSON générés, plus courts à lire que le code qui les produit.
- **Les sous-agents pour lire large** : une recherche dans 50 fichiers se fait dans un sous-agent, qui rend une
  conclusion et non les fichiers. Mesure ici : l'inventaire de conservation a lu le dépôt entier en 166 000 jetons de
  sous-agent, sans charger la session principale. [D5]
- **Pas de sortie volumineuse dans la conversation** : on lit `head` d'un journal, pas le journal ; on refuse la
  lecture des sorties générées volumineuses (règle de permission). [D15]

## 5. Le parallélisme

### Ce qui se parallélise, et ce qui ne se parallélise pas

| Mode | Pour quoi | Pour quoi pas | Source |
|---|---|---|---|
| Sous-agents | Lecture et recherche larges ; relecture ; exécution des tests longs ; vérifications documentaires | Écrire du code lié à ce que fait la session | [D5] ; mesure ici (neuf sous-agents dans cette mission) |
| Sessions en worktree | Des chantiers aux fichiers disjoints : une source, un composant, un essai | Deux chantiers sur les fichiers de contention | [D9], [T3] |
| Équipes d'agents | — | Expérimentales ; la recherche dit qu'elles conviennent mal aux tâches de code à dépendances | [D11], [A5] |

**Les fichiers de contention** ne sont jamais touchés par deux sessions à la fois :

- `ATTENTES.md` ;
- `contrats/sources.yaml` ;
- `tests/synthetique.py` ;
- `proto/publication.py` ;
- `SalleDesCartes.svelte` ;
- l'entrepôt DuckDB.

Chaque worktree a son propre dossier de données (`PROTO_DONNEES`, déjà pris en charge par `proto/config.py`).
Source : `recherches/orchestration-claude-code.md`, recommandation 9.

### Les règles

1. **Les contrats d'abord** : on change le schéma avant le code qui l'utilise. Deux sessions qui partagent un contrat
   ne commencent qu'une fois le contrat fusionné. [T7] ; raisonnement.
2. **L'ordre de fusion** : contrats, puis chaîne, puis site. On fusionne dans `main` une branche à la fois, après
   `taches.py tests-rapides` sur le résultat de la fusion.
3. **Au plus deux ou trois agents à la fois.** Mesure ici : quatre fois, la limite d'usage de cinq heures a arrêté
   jusqu'à quatre agents en même temps. Les agents repris ont gardé leur travail ; ceux qui écrivaient leur fichier à la fin
   avaient tout perdu.
4. **Un agent écrit son fichier par sections**, pas en un bloc à la fin. Mesure ici.

### L'essai d'orchestration réel (exigence 4 bis.5)

**Ce qui est prévu.** Deux sessions, chacune dans son worktree, sur deux essais indépendants :

- PMTiles et MapLibre sur la Côte-d'Or (essai G1) ;
- isochrones de la Géoplateforme (essai G3).

Leurs fichiers seront disjoints : `v2/essais/pmtiles/` et `v2/essais/isochrones/`, deux dossiers à créer au
lancement de O15 (ils n'existent pas encore).

**Ce qui est mesuré**, pour chaque session :

- la durée ;
- le nombre de résumés de contexte ;
- les interventions de T ;
- les conflits à la fusion ;
- la justesse du résultat, relu par moi.

On compare au même travail fait à la suite dans une seule session (estimation tirée des durées).

**L'état.** L'essai **n'a pas pu être lancé**. Les quatre tentatives des 27 et 28 novembre ont été refusées par
l'application, qui attend que tu fasses confiance au dépôt (V2-02). Je le lance dès que c'est fait. Les résultats
viendront ici, et la règle 3 sera révisée d'après eux.

**Ce que cette mission a déjà mesuré**, avec des sous-agents à la place des sessions :

| Agent | Jetons | Appels d'outils | Durée | Remarque |
|---|---|---|---|---|
| Inventaire de conservation | 166 531 | 32 | 9 min 44 s | Repris après une interruption ; 829 lignes |
| Matrice de couverture | 222 445 | 22 | 10 min 51 s | Repris après une interruption ; 831 exigences |
| Vérifications géographiques | 325 981 | 47 | 7 min 30 s (après reprise) | 594 lignes |
| Identité, hébergement, droit | 317 713 | 3 (dernière reprise) | 37 s (dernière reprise) | Deux interruptions |

Ce qu'on en tire :

- La reprise d'un agent garde son travail. Relancer un agent neuf coûterait la relecture complète.
- Les agents de recherche coûtent de 150 000 à 330 000 jetons. Leur parallélisme fait atteindre la limite d'usage :
  il faut les échelonner.

## 6. La vérification autonome

| Étage | Commande | Durée | Quand | Source |
|---|---|---|---|---|
| Tests rapides (marqueur `not chaine`) | `.venv\Scripts\python.exe taches.py tests-rapides` | 44 s | À chaque tâche, avant chaque commit | Mesure ici ; [D1] |
| Un seul fichier de test | `.venv\Scripts\python.exe -m pytest tests/test_x.py -q` | Quelques secondes | Pendant le travail | [D1] |
| Chaîne complète | `taches.py tests` | 9 à 20 min | Avant la fusion dans `main`, par un sous-agent ou en fin de séance | Mesure ici ; [D5] |
| Publication partielle | `taches.py publier --theme population` (à écrire) | Moins d'une minute (cible) | Après une modification d'une question | Raisonnement |
| Captures cartographiques | `node maquettes/outils/capturer.mjs <dossier> [filtre]` (après `npm install` dans `maquettes/outils/`) | 2,3 à 11,7 s par vue selon la série (28 novembre) | Après toute modification visible | Mesure ici |
| Navigateur | Panneau navigateur de Claude Desktop, lecture de la page et de la console | — | Pour un comportement (clic, clavier) | [D10] |
| Revue | Sous-agent `relecteur-regles`, puis `/code-review` avant les commits de fonctionnalité | — | Avant chaque commit | [D5], [D19], [A3] |

**Mesure ici** : la capture sans fenêtre de Chrome (`--screenshot`) ne dessine pas la carte WebGL. Il faut
puppeteer-core avec `--use-angle=swiftshader --enable-unsafe-swiftshader`, puis attendre `carte.loaded()`.

## 7. Les garde-fous (liste soumise à ton accord, V2-03)

| N° | Garde-fou | Type | Ce qu'il fait | Coût | Source |
|---|---|---|---|---|---|
| GF1 | Réinjection de l'état après compaction | Crochet `SessionStart`, déclencheur `compact` | Affiche `git status --short`, les cinq derniers commits, `docs/etat.md` | Nul | [D7] |
| GF2 | Fichiers protégés | Crochet `PreToolUse` sur Edit et Write | Refuse la modification d'`atlas.css`, des registres partagés et des seuils, avec le message « demander à T » | Nul | [D7], [D15] ; essai O4 |
| GF3 | Vérification légère en fin de tour | Crochet `Stop` | Contrôle des registres et `ruff`, seulement si des fichiers ont changé | Quelques secondes par tour | [D1], [D7] ; essai O10 |
| GF4 | Avant commit | Crochet git `pre-commit` | `taches.py tests-rapides`, contrôle des registres, test de taille | 44 s par commit | [D7] |
| GF5 | Pas de poussée sans accord | Règle de permission `deny` sur `git push` | Rien ne part vers un dépôt distant sans toi (E2) | Nul | [D15] |
| GF6 | Ajouter une source | Compétence `ajouter-source` | Contrat, vérification contre les valeurs réelles, test, commit par source | — | [D6] |
| GF7 | Corriger un contrat | Compétence `corriger-contrat` | La procédure de `CLAUDE.md` (étape 4), avec la preuve | — | [D6] |
| GF8 | Consigner une décision | Compétence `consigner-decision` | Écrit la décision dans le registre et `docs/etat.md` sur-le-champ | — | [D6], [D1] |
| GF9 | Publier et vérifier | Compétence `publier`, à lancer seulement par toi ou sur demande (`disable-model-invocation`) | Publication, captures, contrôles | — | [D6] |
| GF10 | Vérifier la carte | Compétence `verifier-carte` | Captures aux trois largeurs, défilement, erreurs, comparaison aux captures de référence | — | [D6] ; mesure ici |
| GF11 | Relecteur des règles | Sous-agent en lecture seule (`Read`, `Grep`, `Glob`) | Confronte le diff aux règles : valeurs devinées, sept états, classement, phrases par modèles, données personnelles, tests modifiés pour passer | — | [D5], [A3] |
| GF12 | Intégration continue locale | `taches.py ci` | `ruff`, tests rapides, registres, taille, construction du site, captures | 2 à 3 min (estimation) | [D12], [T1] |

**Ce que la recherche déconseille** :

- ajouter de l'emphase (« IMPORTANT ») à une consigne ignorée ;
- décrire l'architecture dans `CLAUDE.md` ;
- écrire « réfléchis bien » au lieu de régler l'effort.

Source : [D1].

## 8. Les rôles : qui tranche quoi

| Qui | Tranche | Ne tranche pas | Comment la décision circule |
|---|---|---|---|
| Claude | Les choix d'interface (« à valider par T ») ; l'ordre des tâches dans un cycle ; le découpage du code ; les tests | Les registres, seuils et règles ; les libellés du registre des indicateurs ; ce qui part en dehors du dépôt | Écrite dans le registre des décisions ; te parvient par lots, au plus une fois par séance, les bloquantes d'abord (E6) |
| T | Les registres, seuils et règles ; les arbitrages ; les validations de choix d'interface ; ce qui est publié ; les contacts extérieurs | — | Dans `ATTENTES.md`, sections 3 et 4 ; Claude reporte ta réponse dans le registre |
| Un juriste | Les circuits de compétences, les obligations (H10), les nuances politiques (V2-09), les licences douteuses (V2-25) | — | Une note écrite, citée dans la règle qu'elle fonde |
| L'expert de la Côte-d'Or | La pertinence des groupes et des points d'attention (H4) | — | Le classeur de relecture (existe) |
| Les utilisateurs | Ce qu'ils comprennent et ce qui leur manque | Les règles | Les comptes rendus de séance (`01-fond.md`, 1.4) |

## 9. L'effort et le modèle, selon la tâche

| Tâche | Effort | Modèle | Pourquoi | Source |
|---|---|---|---|---|
| Conception, arbitrage, architecture | Élevé | Le plus capable (Opus) | Le coût d'une erreur est le plus haut | [D14] |
| Chaîne : états, comparaisons, reproductibilité, schéma de l'entrepôt | Élevé | Opus | Règles métier strictes | [D14] ; `recherches/orchestration-claude-code.md`, recommandation 10 |
| Code mécanique (déplacer, renommer, découper sans changer le comportement) | Moyen | Sonnet | Le test dit si c'est juste | [D14], [D21] |
| Lecture large, inventaire, recherche dans le dépôt | Moyen | Sonnet ou Haiku, en sous-agent | Le résultat est une liste, relue ensuite | [D5], [D21] |
| Relecture adverse | Élevé | Opus, en sous-agent sans contexte de l'auteur | L'auto-évaluation surévalue | [A3] |

## 10. Les risques propres au développement par agent, et leurs parades

| Risque | Ce qui s'est vu | Parade | Source |
|---|---|---|---|
| « C'est fini » alors que ce ne l'est pas | Mesure ici : la capture du téléphone semblait juste en chiffres (« pas de défilement ») alors que la page faisait 738 px de large | La preuve est exigée (sortie des commandes, captures regardées) ; le crochet avant commit | [A1], [A3] |
| Tests modifiés pour passer | — | Le relecteur vérifie que les tests modifiés le sont pour une raison écrite | `recherches/orchestration-claude-code.md`, 4.2 |
| Valeurs devinées sur un territoire réel | Mesure ici : la maquette affichait un porteur vide pour les compétences sans structure déclarée (habitat, social, énergie à Montbard) ; corrigé en « Aucune structure ne la déclare ici dans le registre » | Règle de `CLAUDE.md` ; relecteur ; tests sur les sept états | `CLAUDE.md` ; 4.3 |
| Décisions perdues à la compaction | 47 compactions en 21 jours | Décisions écrites sur-le-champ ; crochet GF1 | [D4], [D7] |
| Fichiers trop gros | `SalleDesCartes.svelte`, 5 841 lignes | Seuil V2-04 ; découpage en commits de structure séparés des commits de comportement | [D4], [T4] |
| Duplication et dérive des motifs | Trois composants de carte (`SalleDesCartes`, `CarteTactique` sans usage, la future carte MapLibre) | Un seul composant de carte (critère du C0b) ; détection des duplications ; passe d'un agent « jardinier » à chaque fin de cycle | [T1], [T9] |
| Confiance excessive dans un sous-agent | Mesure ici : un sous-agent a proposé de modifier `CLAUDE.md` | Un sous-agent ne décide pas : ses propositions passent par toi | Raisonnement |
| Quota épuisé en plein travail | Quatre interruptions dans cette mission | Au plus deux ou trois agents à la fois ; écriture par sections ; reprise plutôt que relance | Mesure ici |
