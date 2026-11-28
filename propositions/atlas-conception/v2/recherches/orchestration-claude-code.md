# Orchestrer Claude Code pour développer et maintenir une grande application

Recherche documentaire pour la version 2 d'Atlas. Question : comment orchestrer Claude Code le plus efficacement
pour une application de plusieurs dizaines de modules, des centaines de sources de données et des règles métier
strictes, développée presque entièrement par des agents sous l'arbitrage d'une personne (T).

Consultations : 26 et 27 novembre 2026. Les références entre crochets ([D1], [A2], [T3]…) renvoient à la
bibliographie (section 6). Niveaux de confiance employés :

- **documenté** : décrit dans la documentation officielle de Claude Code à la date de consultation ;
- **rapporté** : retour d'expérience publié par un tiers ou par Anthropic sur son blog, non vérifié ici ;
- **raisonnement** : déduction de ma part à partir du dépôt, à confirmer par un essai (section 5) ;
- **à vérifier** : fonctionnalité ou comportement qu'aucune source consultée ne confirme pour ce poste.

Réserve générale : la documentation consultée décrit une version récente de Claude Code (numéros de version
v2.1.2xx à v2.1.3xx cités çà et là). Avant d'appliquer une recommandation, vérifier que la version installée sur le
poste de T la prend en charge (`claude --version`, puis `/doctor`).

État du dépôt relevé pour rendre les recommandations concrètes (lecture seule, 26-27 novembre) :

| Élément | Constat |
|---|---|
| `CLAUDE.md` | 92 lignes, 6,3 Ko ; une section « Première exécution » en huit étapes ; quelques chiffres datés (« 13 sources », « 17 indicateurs », `git init` alors que le dépôt existe) |
| `ATTENTES.md` | 130 Ko (environ 30 000 à 35 000 jetons), à tenir à jour à chaque demande selon `CLAUDE.md` |
| `contrats/sources.yaml` | 104 Ko, 104 identifiants de source |
| Code Python | 48 modules dans `proto/` (13 500 lignes), dont `publication.py` (1 672 lignes) et `politiques.py` (1 252) |
| Site | `SalleDesCartes.svelte` : 5 841 lignes, environ 229 000 caractères ; `CarteTactique.svelte` 2 588 ; `FenetreActeurs.svelte` 2 022 |
| Tests | 43 fichiers, 357 fonctions `test_` (environ 516 cas avec les paramètres) ; marqueur `chaine` posé automatiquement par `tests/conftest.py` ; `python taches.py tests-rapides` l'écarte |
| Configuration Claude | aucun dossier `.claude/` dans le dépôt (ni agents, ni compétences, ni crochets, ni règles) ; mémoire automatique utilisée (index `MEMORY.md` d'une quinzaine de lignes) ; fenêtre d'auto-compaction réglée à 400 000 jetons pour Opus 5.5 dans les réglages utilisateur |
| Données | `donnees/` non versionné (environ 3 Go de fichiers bruts et l'entrepôt DuckDB) ; variable `PROTO_DONNEES` déjà prise en charge par `proto/config.py` |
| Intégration continue | `.github/workflows/ci.yml` (Linux, Windows, site) ; le dépôt n'a pas de distant |

## 1. Synthèse : dix recommandations ordonnées par effet attendu

L'ordre est un jugement (raisonnement) : d'abord ce qui empêche le plus d'erreurs pour le moins d'effort.

1. **Donner à Claude une vérification courte, et la rendre automatique.** Mettre dans `CLAUDE.md` la commande de la
   boucle rapide (`.venv\Scripts\python.exe taches.py tests-rapides`) et celle d'un seul fichier de test ; ajouter un
   crochet `Stop` léger (registres et `ruff`, seulement si des fichiers ont changé) et un crochet avant `git commit`
   qui lance `tests-rapides` ; confier la suite complète (9 minutes) à un sous-agent ou à une passe avant fusion ;
   exiger la preuve (commande et sortie). Source : [D1] (la ligne la plus utile d'un `CLAUDE.md` est la commande de
   vérification ; crochet `Stop` donné en exemple), [D7] ; rapporté par [A1], [A2], [T8]. Confiance : haute pour le
   principe, à vérifier pour les crochets sous Windows (essais 3 et 10).
2. **Un chantier par session, plan écrit avant le code, décisions inscrites dans le dépôt sur-le-champ.** `/clear`
   entre deux chantiers ; mode plan pour tout chantier transversal (le plan est relu depuis le disque après chaque
   compaction) ; compétence `consigner-decision`. Source : [D1], [D3], [D4] ; rapporté par [A1] (une fonctionnalité
   par session), [T6] (recherche, plan, réalisation). Confiance : haute.
3. **Alléger et nettoyer les instructions toujours chargées.** Retirer de `CLAUDE.md` ce qui est périmé (`git init`,
   « 13 sources », « 17 indicateurs ») et ce que Claude lit lui-même ; déplacer « Première exécution » dans une
   compétence ; garder à la racine les interdits qui doivent survivre aux compactions ; transformer `ATTENTES.md`
   (130 Ko) en index court et fichiers par thème ; lancer `/doctor prompt-audit`. Source : [D1], [D2], [D4] ; rapporté
   par [T1] (une carte, pas un manuel), [T2], [A6]. Confiance : haute pour le principe, raisonnement pour le
   découpage d'`ATTENTES.md`.
4. **Faire relire par un agent qui n'a pas écrit, sur les règles métier et pas sur le style.** Un sous-agent
   `relecteur-regles` en lecture seule (`tools: Read, Grep, Glob`) qui confronte chaque diff aux règles de
   `CLAUDE.md` (valeurs devinées, sept états, classement, phrases par modèles, données personnelles, tests modifiés) ;
   `/code-review` avant les commits de fonctionnalité. Source : [D1], [D5], [D19] ; rapporté par [A3] (l'auto-évaluation
   surévalue). Confiance : haute.
5. **Réinjecter l'état réel après chaque compaction.** Crochet `SessionStart` avec `matcher: "compact"` qui affiche
   `git status --short`, les derniers commits et le plan en cours. Source : [D7] (recette documentée), [D4].
   Confiance : haute ; coût faible.
6. **Découper les très gros fichiers et empêcher qu'ils regrossissent.** `SalleDesCartes.svelte` (5 841 lignes,
   environ 60 000 jetons) d'abord, en commits de structure séparés des commits de comportement, avec `/goal` et un
   budget de taille ; test structurel de taille avec liste d'exceptions décroissante (seuil à fixer par T). Source :
   [D4] (au-delà de 5 000 jetons, un fichier ne revient qu'en référence après compaction), [D16] ; rapporté par [T1],
   [T4], [T5]. Confiance : moyenne à haute.
7. **Encoder en compétences les procédures qui reviennent.** `ajouter-source`, `corriger-contrat`,
   `consigner-decision` ; `publier` et `premiere-execution` en `disable-model-invocation: true` (effets de bord,
   longues durées). Source : [D6], [D1], [D18]. Confiance : haute pour le mécanisme, raisonnement pour la liste.
8. **Rendre déterministes les rares interdits sans exception, et seulement eux.** `atlas.css` et registres partagés :
   règle `ask` ou crochet `PreToolUse` qui renvoie « demander à T » ; refus de lecture sur les sorties générées
   volumineuses ; garder l'ensemble petit. Source : [D1], [D3], [D7]. Confiance : haute pour le mécanisme, à vérifier
   pour `ask` en mode auto (essai 4).
9. **Ne paralléliser que l'indépendant, et préparer les worktrees avant.** Sessions en worktree pour des chantiers
   aux fichiers disjoints ; sous-agents pour la recherche et l'exécution des tests ; jamais deux sessions sur les
   fichiers de contention (`ATTENTES.md`, `contrats/sources.yaml`, `tests/synthetique.py`, `publication.py`,
   `SalleDesCartes.svelte`) ni sur l'entrepôt DuckDB ; un dossier de données par worktree (`PROTO_DONNEES`) ; pas
   d'équipes d'agents tant qu'elles sont expérimentales. Source : [D9], [D10], [D11] ; rapporté par [A5] (le
   multi-agents convient mal aux tâches de code à dépendances), [A2], [T3], [T4]. Confiance : moyenne, plusieurs
   points à vérifier (essais 6 à 8).
10. **Régler effort et modèle par type de tâche, mesurer, et revoir le harnais périodiquement.** `medium` par
    défaut, `high` ou `xhigh` pour la chaîne (états, comparaisons, reproductibilité, schéma de l'entrepôt), Haiku pour
    les sous-agents simples ; `/usage` et quelques indicateurs ; passe périodique d'un agent « jardinier » contre la
    duplication ; revue de la configuration à chaque nouveau modèle et tous les trois à six mois. Source : [D14],
    [D1] ; rapporté par [A3], [A6], [T1], [T10]. Confiance : moyenne.

Ce que la recherche déconseille explicitement : ajouter de l'emphase (MAJUSCULES, IMPORTANT) à une consigne ignorée,
décrire l'architecture dans `CLAUDE.md`, déléguer à un sous-agent pour « une meilleure réponse », écrire « réfléchis
bien » ou « continue jusqu'au bout » plutôt que de régler l'effort ou de donner une vérification [D1].

## 2. Fonctionnalités de Claude Code, une par une

Chaque fiche donne : ce que c'est, ce que dit la documentation, l'application à ce dépôt et le niveau de confiance.

### 2.1 Le principe directeur : instructions « non déterministes » et « déterministes »

**Ce que dit la doc** [D1] : toute consigne est soit lue par le modèle (invite, `CLAUDE.md`, compétence), qui
décide de la suivre, soit appliquée par le harnais (crochet, règle de refus, réglage géré), qui l'exécute à chaque
fois. La page « Best practices » conseille de laisser le modèle juger dans la plupart des cas et de réserver le
mécanisme déterministe aux règles sans exception. Signe donné par la doc : si l'on ajoute de l'emphase à une ligne
de `CLAUDE.md` et qu'elle reste ignorée, elle doit devenir un crochet ; à l'inverse, un crochet qui n'encode qu'une
préférence doit être supprimé. Elle met aussi en garde contre l'accumulation : une quarantaine de crochets et de
refus signale des préférences déguisées en règles.

**Ici** : les règles « à ne jamais enfreindre » de `CLAUDE.md` mêlent deux natures. Certaines se contrôlent
mécaniquement et le sont déjà par les tests (encodage explicite via `EncodingWarning`, dates écrites en dur via
`scripts/verifier_registres.py`) ; d'autres relèvent du jugement (« aucune valeur devinée », « raisons en clair »).
Les premières gagnent à être déclenchées automatiquement (crochet ou test), les secondes à être vérifiées par un
relecteur distinct (2.6). Confiance : documenté pour le principe, raisonnement pour le tri.

### 2.2 Mémoire : `CLAUDE.md`, règles par chemin, mémoire automatique

**Ce que c'est** : des fichiers Markdown chargés comme contexte (pas comme configuration imposée) [D2].

**Ce que dit la doc** [D2], [D3], [D4] :

- Emplacements, du plus large au plus précis : politique gérée (sous Windows `C:\Program Files\ClaudeCode\CLAUDE.md`),
  utilisateur (`~/.claude/CLAUDE.md`), projet (`./CLAUDE.md` ou `./.claude/CLAUDE.md`), local (`./CLAUDE.local.md`,
  à ignorer dans git). Les fichiers ne se remplacent pas : ils sont concaténés, le plus proche du dossier de lancement
  étant lu en dernier.
- Les `CLAUDE.md` des dossiers parents se chargent au lancement ; ceux des sous-dossiers seulement quand Claude lit
  ou modifie un fichier de ce sous-dossier. Au-delà d'une taille par fichier (150 000 caractères sur les modèles
  récents en fenêtre d'un million), un fichier chargé à la demande est tronqué.
- Imports `@chemin` : relatifs au fichier qui importe, quatre niveaux au plus ; ils organisent mais **ne réduisent
  pas** le coût, puisque le fichier importé est chargé avec l'importateur. Les commentaires HTML de bloc sont retirés
  avant l'injection (notes pour les humains sans coût).
- Taille visée : moins de 200 lignes par fichier ; un avertissement apparaît au démarrage au-delà.
- `.claude/rules/*.md` : règles thématiques ; avec un champ `paths:` (motifs glob), elles ne se chargent que lorsque
  Claude touche un fichier correspondant.
- Après compaction : le `CLAUDE.md` racine et les règles sans `paths` sont relus depuis le disque ; les `CLAUDE.md`
  imbriqués et les règles à `paths` sont résumés avec la conversation et ne reviennent qu'au prochain fichier
  correspondant. La doc conseille donc de garder à la racine ce qui doit survivre à une compaction.
- `/doctor` propose des coupes ; `/doctor prompt-audit` repère les consignes contradictoires, périmées ou qui
  désignent des fichiers absents. `/context all` montre ce qui est réellement chargé.
- Mémoire automatique : notes écrites par Claude dans `~/.claude/projects/<projet>/memory/`, index `MEMORY.md` dont
  seules les 200 premières lignes ou 25 Ko sont chargées ; propre à la machine, partagée entre les worktrees d'un même
  dépôt, non chargée dans les sous-agents (sauf fourche).
- Ce qu'il faut écrire, selon [D1] : ce que Claude ne peut pas trouver en lisant le dépôt (commandes exactes de test,
  pièges, décisions prises hors du code, corrections données deux fois). Ce qu'il ne faut plus écrire : la description
  de l'architecture et de l'arborescence, que Claude lit lui-même.

**Ici** :

- `CLAUDE.md` (92 lignes) respecte la taille. Trois améliorations : (1) retirer ou mettre à jour ce qui est périmé
  (« Avant tout commit, lancer `git init` » alors que le dépôt a plus de 80 commits ; « 13 sources », « 17
  indicateurs ») — c'est exactement ce que `/doctor prompt-audit` doit signaler ; (2) déplacer la procédure
  « Première exécution, dans l'ordre » dans une compétence (2.3), puisqu'elle ne sert qu'à une tâche ; (3) ajouter
  la boucle de vérification courte, la plus utile selon [D1] : `.venv\Scripts\python.exe taches.py tests-rapides`
  (moins d'une minute) et la commande pour un seul fichier de test
  (`.venv\Scripts\python.exe -m pytest tests/test_urssaf.py -q`), en rappelant que le `python` du PATH n'a pas `ruff`.
- Le tableau « Repères dans le code » est en partie déductible du dépôt ; garder seulement ce qui ne l'est pas
  (rôle d'`ATTENTES.md`, interdiction de toucher `atlas.css`, registres partagés avec la conception).
- `ATTENTES.md` (130 Ko) n'est pas chargé automatiquement, mais `CLAUDE.md` demande de le tenir à jour à chaque
  demande : chaque lecture complète coûte de l'ordre de 30 000 jetons, et après compaction un fichier de plus de
  5 000 jetons ne revient que comme référence, sans contenu [D4]. Proposition (raisonnement) : un index court
  (`ATTENTES.md` : sections, décisions en attente, liens) et un fichier par thème ou par période dans `attentes/`,
  lus à la demande ; la règle de mise à jour devient une compétence (2.3).
- Règles par chemin envisageables (raisonnement) : `.claude/rules/site.md` (`paths: site/src/**`) pour les
  conventions Svelte et l'interdiction de modifier `atlas.css` ; `.claude/rules/contrats.md` (`paths: contrats/**`)
  pour « corriger d'après les valeurs réellement présentes, jamais par supposition » ; `.claude/rules/registres.md`
  (`paths: registres/**`) pour « signaler, proposer, ne pas trancher ». Les interdits qui doivent survivre à une
  compaction restent dans le `CLAUDE.md` racine (comportement documenté [D4]).
- Mémoire automatique : elle tient aujourd'hui des décisions de T. Elle est locale à la machine et non versionnée ;
  le risque est d'avoir trois sources pour une même décision (mémoire, `ATTENTES.md`, `registres/decisions.yaml`).
  Garder la décision dans le dépôt et ne laisser dans la mémoire que le renvoi (raisonnement).

Confiance : documenté pour le mécanisme ; raisonnement pour l'application.

### 2.3 Compétences (skills) et commandes personnalisées

**Ce que c'est** : un dossier `.claude/skills/<nom>/SKILL.md` (projet, versionné) ou `~/.claude/skills/` (personnel)
contenant une procédure ou un savoir, appelable par `/nom` ou chargé par Claude quand la description correspond [D6].

**Ce que dit la doc** [D6], [D1], [D18] :

- Seuls le nom et la description sont dans le contexte à chaque requête ; le corps ne se charge qu'à l'usage, puis
  reste dans la conversation. D'où la recommandation de mettre les procédures longues dans des compétences plutôt
  que dans `CLAUDE.md`.
- Champs utiles : `description` (mettre le cas d'usage en tête, la liste est tronquée), `disable-model-invocation:
  true` (seul l'humain peut la lancer, pour les actions à effet de bord ; la description sort alors du contexte),
  `allowed-tools`, `paths` (activation par fichiers), `context: fork` et `agent` (exécution dans un sous-agent),
  `model`, `effort`, `hooks`, `shell` (`bash` ou `powershell` pour les commandes injectées).
- Injection dynamique : `` !`commande` `` exécute une commande avant que Claude lise la compétence et remplace le
  repère par sa sortie (par exemple `git status --short`).
- Les anciennes commandes `.claude/commands/*.md` fonctionnent toujours et sont fusionnées avec les compétences.
- Garder `SKILL.md` sous 500 lignes, mettre la référence dans des fichiers voisins. Après compaction, le corps de
  chaque compétence invoquée revient, plafonné à 5 000 jetons par compétence et 25 000 au total : mettre l'essentiel
  en tête.
- Compétences fournies citées par la doc : `/code-review`, `/simplify`, `/batch`, `/verify`, `/run`, `/loop`,
  `/doctor`, `/skill-doctor` (coût en contexte des compétences).

**Ici** (raisonnement ; noms à choisir par T) :

| Compétence proposée | Contenu | Invocation |
|---|---|---|
| `ajouter-source` | Les étapes répétées pour S358 à S370 : contrat dans `contrats/sources.yaml`, verrou, chargement, source synthétique dans `tests/synthetique.py`, test, `verifier`, ligne dans `ATTENTES.md` | par Claude ou `/ajouter-source` |
| `corriger-contrat` | L'étape 4 actuelle de `CLAUDE.md` (lire `verification.yaml`, corriger d'après le fichier, un commit par source avec la raison) | par Claude |
| `consigner-decision` | Où et comment inscrire une décision de T (`registres/decisions.yaml`, `ATTENTES.md`, numérotation) | par Claude |
| `publier` | `tout`, `site`, `mesurer` avec leurs durées (environ 5 min) et les fichiers à lire ensuite | `disable-model-invocation: true` |
| `premiere-execution` | La procédure actuelle « Première exécution, dans l'ordre » | `disable-model-invocation: true` |

Confiance : documenté pour le mécanisme ; raisonnement pour le choix des compétences.

### 2.4 Crochets (hooks)

**Ce que c'est** : des commandes (ou requêtes HTTP, appels d'outil MCP, évaluations par un modèle) que le harnais
exécute à des moments fixes, déclarées sous `hooks` dans `.claude/settings.json` (versionné) ou
`.claude/settings.local.json` (personnel) [D7], [D8].

**Ce que dit la doc** [D7], [D8], [D1] :

- Événements principaux : `SessionStart` (sources `startup`, `resume`, `clear`, `compact`, `fork`),
  `UserPromptSubmit`, `PreToolUse` (peut bloquer), `PostToolUse`, `Stop`, `SubagentStop`, `PreCompact`,
  `PostCompact`, `InstructionsLoaded` (journal des `CLAUDE.md` et règles chargés), `WorktreeCreate`, `SessionEnd`,
  et d'autres (`TaskCompleted`, `TeammateIdle`, `FileChanged`…).
- Code de sortie 2 : bloque l'action et renvoie la sortie d'erreur à Claude ; 0 : aucune objection (n'approuve pas
  pour autant). Sortie JSON possible (`additionalContext` dans `hookSpecificOutput`, `permissionDecision`,
  `decision: "block"`). Filtre `matcher` (par exemple `Edit|Write`) et champ `if` en syntaxe de permission
  (par exemple `Bash(git commit *)`), ce dernier présenté comme « au mieux ».
- Un `PreToolUse` qui refuse tient dans tous les modes de permission, y compris le contournement.
- Recettes documentées : formater après chaque modification (`PostToolUse`), protéger des fichiers (`PreToolUse`,
  sortie 2), réinjecter le contexte après compaction (`SessionStart` avec `matcher: "compact"`), crochet `Stop` qui
  renvoie Claude au travail tant qu'une vérification échoue (plafond : huit blocages de suite sans appel d'outil,
  modifiable par `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` ; lire `stop_hook_active` pour éviter les boucles).
- `onFailure: "block"` pour qu'un crochet qui plante ou dépasse son délai bloque aussi ; délai par défaut de
  10 minutes pour les crochets de commande.
- Claude peut aussi modifier des fichiers par le shell : un crochet sur `Edit|Write` ne voit pas tout ; pour une
  couverture complète, un `Stop` qui inspecte `git status --porcelain`.
- Windows : la forme « shell » passe par Git Bash, ou PowerShell si Git Bash est absent ; la forme « exec »
  (`command` + `args`) exige un vrai exécutable `.exe` ; un crochet `PreToolUse` en échec sans Git Bash peut bloquer
  l'action.
- Les crochets d'un projet ne s'exécutent qu'après acceptation de la confiance dans le dossier (session
  interactive) ; une session `-p` les exécute sans dialogue.

**Ici** (raisonnement ; `jq` n'est pas garanti sous Windows, donc scripts Python appelés en forme « exec » avec
`.venv/Scripts/python.exe`) :

1. **`PostToolUse` sur `Edit|Write`** : `ruff check` sur le fichier Python modifié, sortie renvoyée à Claude.
   Quelques secondes ; attrape tôt ce que le lint attraperait au commit.
2. **`PreToolUse` sur `Edit|Write`** pour `site/src/lib/atlas.css` et les registres partagés
   (`registres/indicateurs_v1.yaml`) : sortie 2 avec le message « demander à T ». Ces règles ont pourtant des
   exceptions (quand T a tranché) ; une règle de permission `ask` sur ces chemins conviendrait mieux si elle
   interrompt bien en mode auto (**à vérifier**, section 5).
3. **`Stop`** : si `git status --porcelain` montre des fichiers modifiés, lancer `scripts/verifier_registres.py` et
   `ruff` (quelques secondes), sortie 2 en cas d'écart. Ne pas y mettre les tests complets (9 minutes à chaque fin
   de tour, et le délai par défaut est de 10 minutes) ; `tests-rapides` (moins d'une minute) est envisageable si
   l'on accepte ce coût à chaque fin de tour.
4. **`PreToolUse` avec `if: "Bash(git commit *)"`** : lancer `tests-rapides` et bloquer le commit en cas d'échec,
   ce qui rend mécanique la règle « les tests passent avant chaque commit » pour la partie rapide ; la suite
   complète reste lancée avant fusion ou en arrière-plan.
5. **`SessionStart` avec `matcher: "compact"`** : afficher `git status --short`, les cinq derniers commits et le
   fichier de plan en cours (2.9), pour que la reprise après compaction parte de l'état réel.
6. **`InstructionsLoaded`** (journal) : utile une fois, pour vérifier que les règles par chemin se chargent.

Confiance : documenté pour le mécanisme ; raisonnement pour la sélection ; à vérifier pour le comportement exact
sous Windows (Git Bash présent sur le poste, puisque l'outil Bash de Claude l'utilise).

### 2.5 Permissions et modes

**Ce que dit la doc** [D1], [D15] : les règles `allow`, `ask` et `deny` de `.claude/settings.json` ; les `deny`
tiennent dans tous les modes. Modes : manuel, `acceptEdits`, `plan` (lecture et proposition sans modifier), `auto`
(un classifieur juge chaque action ; trois blocages de suite ou vingt au total repassent en demande), `dontAsk`
(refuse tout ce qui n'est pas pré-approuvé, pour les exécutions sans surveillance), `bypassPermissions` (réservé à
un conteneur jetable). La doc prévient que le mode auto est un jugement de modèle et qu'une limite dite en
conversation (« ne pousse pas avant ma relecture ») peut se perdre à la compaction : les interdits vont dans des
règles `deny` ou des crochets. Les `deny` de lecture servent aussi à tenir hors du contexte le code généré ou
volumineux [D3].

**Ici** (raisonnement) : `deny` en lecture sur `site/build/**`, `donnees/sorties/**` et `donnees/brutes/**` pour
éviter qu'une recherche verse des fichiers générés dans le contexte (à pondérer : il faut parfois lire une sortie
pour vérifier ; un `ask` serait plus souple). `/fewer-permission-prompts` peut proposer une liste d'autorisations
à partir des sessions passées.

### 2.6 Sous-agents

**Ce que c'est** : des instances de Claude à contexte séparé, définies dans `.claude/agents/<nom>.md` (projet) ou
`~/.claude/agents/` (personnel), qui rendent un résumé [D5].

**Ce que dit la doc** [D5], [D1] :

- En-tête : `name`, `description` (décide de la délégation), `tools` / `disallowedTools`, `model` (`haiku`,
  `sonnet`, `opus`, `inherit`…), `permissionMode`, `maxTurns`, `skills` (préchargées), `hooks`, `memory`
  (mémoire propre au sous-agent), `isolation: worktree`, `effort`, `background`, `omitClaudeMd`.
- Un sous-agent non fourché démarre vierge : il reçoit son invite, le message de délégation, les `CLAUDE.md` (sauf
  Explore, Plan et quelques autres), un instantané git ; pas la conversation, pas la mémoire automatique.
- Imbrication jusqu'à trois niveaux par défaut ; vingt sous-agents simultanés au plus par défaut ; ceux que Claude
  lance tournent en arrière-plan par défaut.
- Quand ils paient [D1] : travail indépendant en parallèle, sortie volumineuse tenue hors de la conversation
  (suite de tests complète, recherche large), relecteur qui n'a pas vu l'écriture, outils restreints (relecteur en
  lecture seule, limite imposée par le harnais). Ce qu'ils ne donnent pas : une meilleure réponse sur la même tâche ;
  ils coûtent des jetons et parfois du temps, puisqu'ils doivent reconstituer le contexte.
- La doc abandonne explicitement le vieux conseil « utiliser des sous-agents pour protéger la fenêtre de contexte » :
  avec une fenêtre d'un million de jetons, ce n'est plus le problème principal.

**Ici** (raisonnement) :

- `relecteur-regles` (`tools: Read, Grep, Glob`) : compare un diff aux règles de `CLAUDE.md` (sept états RG17,
  aucun classement RG20, phrases par modèles RG30, rien de personnel RG31, aucune valeur devinée, raisons en clair)
  et ne rapporte que les écarts qui touchent la justesse, sans le style (formule recommandée par [D1]).
- `executeur-tests` (`model: haiku` ou `sonnet`) : lance la suite complète, ne renvoie que les échecs et leur cause,
  pour que les 9 minutes de sortie ne restent pas dans la conversation principale.
- `cartographe` (lecture seule) : répond à « où se calcule X, qui lit la table Y » avant une modification
  transversale ; le blog Anthropic sur les grandes bases [A6] décrit ce schéma (un sous-agent en lecture seule
  écrit ses constats dans un fichier, l'agent principal modifie en ayant la vue d'ensemble).

### 2.7 Sessions parallèles en worktrees git

**Ce que dit la doc** [D9], [D1], [D10] :

- `claude --worktree <nom>` (ou `-w`) crée `.claude/worktrees/<nom>/` sur une branche `worktree-<nom>` ; l'app
  de bureau lance aussi des sessions en worktree ; `isolation: worktree` le fait pour un sous-agent ; `/batch`
  découpe un gros changement mécanique en 5 à 30 unités, chacune dans son worktree.
- Un worktree est une extraction neuve : les fichiers ignorés par git n'y sont pas. `.worktreeinclude` les **copie**
  (petits fichiers seulement) ; `worktree.symlinkDirectories` crée des liens (par exemple `node_modules`) ;
  `worktree.sparsePaths` n'extrait que certains dossiers ; `worktree.baseRef: "head"` part de la branche courante
  au lieu de la branche par défaut du distant (sans distant, retour au `HEAD` local).
- Le harnais bloque les écritures et les commandes git qui sortiraient du worktree, mais pas une copie ou une
  redirection shell vers le dépôt principal.
- Partagés avec le dépôt principal : le `.git`, les greffons, les autorisations « ne plus demander » (sauf sous
  Windows, où elles restent dans le worktree), la mémoire automatique.
- La doc ne donne pas de méthode de fusion : les worktrees isolent les modifications, la fusion reste un travail
  git ordinaire. Les équipes d'agents ne s'isolent pas en worktrees : la doc demande de répartir les fichiers pour
  que deux coéquipiers ne modifient jamais le même [D11].

**Ici** (raisonnement, à vérifier par un essai) :

- `donnees/` (environ 3 Go) n'existe pas dans un worktree. Ne pas le copier par `.worktreeinclude`. Pour les tests,
  `tests/conftest.py` copie `donnees/brutes/S001` s'il existe, sinon télécharge S001 : chaque worktree
  téléchargerait ce référentiel. Lier `donnees/brutes` (lecture seule) par `symlinkDirectories` serait économique,
  mais **jamais** l'entrepôt : DuckDB n'admet qu'un écrivain, deux sessions sur le même `entrepot.duckdb` se
  gêneraient. `PROTO_DONNEES` permet de donner à chaque worktree son dossier de données.
- `.venv` et `site/node_modules` sont ignorés par git : il faut les recréer ou les lier. Piège possible : le paquet
  est installé en mode éditable (`pip install -e .`) depuis le dépôt principal ; selon l'ordre de `sys.path`, un
  test lancé dans le worktree pourrait importer le `proto` du dépôt principal. À vérifier avant toute session
  parallèle (section 5).
- Sous Windows, les liens symboliques demandent le mode développeur ou des droits d'administrateur ; la doc évoque
  les jonctions NTFS pour la suppression des worktrees, sans dire comment `symlinkDirectories` crée ses liens sous
  Windows : à vérifier.
- Ajouter `.claude/worktrees/` à `.gitignore`.
- Découpage qui limite les conflits : une session par module de `proto/` ou par composant du site, jamais deux
  sessions sur `SalleDesCartes.svelte`, `publication.py`, `ATTENTES.md` ou `contrats/sources.yaml` en même temps
  (ces fichiers sont des points de contention : tout le monde y écrit).

### 2.8 Mode sans interface (`claude -p`), intégration continue, GitHub Actions

**Ce que dit la doc** [D12], [D1], [D13] : `claude -p "invite"` s'exécute une fois et rend la main (scripts, crochets
git, boucles, CI). Options : `--allowedTools`, `--permission-mode dontAsk` ou `auto`, `--max-turns`,
`--max-budget-usd`, `--output-format json` (avec le coût estimé) ou `stream-json`, `--json-schema` pour une sortie
structurée, `--continue` / `--resume`. `--bare` démarre sans crochets, compétences, MCP, mémoire ni `CLAUDE.md` et
n'utilise pas l'abonnement claude.ai (clé d'API requise) ; la doc annonce qu'il deviendra le défaut de `-p`. Sans
`--bare`, une session `-p` exécute les crochets du projet sans dialogue de confiance. GitHub Actions :
`anthropics/claude-code-action` répond aux mentions `@claude` ou exécute une invite sur un événement, et lit le
`CLAUDE.md` du dépôt. La doc conseille d'essayer une boucle `-p` sur trois éléments avant de la lancer sur tous.

**Ici** (raisonnement) : le dépôt n'a pas de distant, GitHub Actions ne s'applique pas tant qu'il n'est pas publié.
En local, deux usages plausibles : (1) une passe de nuit `claude -p` qui lance `taches.py tests` et `h1`, puis écrit
un compte rendu, avec `--max-turns` et `dontAsk` ; (2) un audit en lot des contrats (une invite par source, sortie
JSON) sur trois sources d'abord. `--bare` exigerait une clé d'API : sans elle, rester sur l'exécution normale.

### 2.9 Gestion du contexte : compaction, `/clear`, plans écrits

**Ce que dit la doc** [D4], [D1], [D14], [D3] :

- Ce qui survit à une compaction : invite système, `CLAUDE.md` racine et règles sans `paths`, mémoire automatique,
  descriptions des compétences, instantané git rafraîchi, **le plan écrit en mode plan** (relu depuis le disque),
  corps des compétences invoquées (plafonnés), jusqu'à cinq fichiers récemment modifiés, mais un fichier de plus de
  5 000 jetons ne revient que comme référence. Le reste est résumé, y compris ce que les crochets avaient ajouté.
- `/compact <consigne>` oriente le résumé ; `/rewind` permet de résumer une partie de la conversation ;
  `/autocompact 500k` règle le seuil (ici : 400 000 jetons pour Opus 5.5, réglage cohérent avec la doc) ; par défaut
  les modèles à fenêtre native d'un million compactent vers 967 000 jetons.
- `/clear` entre deux tâches sans rapport ; après deux corrections infructueuses, `/clear` et une meilleure invite
  plutôt qu'une troisième correction [D1]. `/rename` puis `claude --resume <nom>` pour reprendre un travail de
  plusieurs jours. `/btw` pour une question qui n'entre pas dans l'historique.
- Pour un changement qui traverse plusieurs paquets : tout donner dans une seule session et planifier d'abord en
  mode plan, parce que le fichier de plan est réinjecté après chaque compaction [D3].
- Coût : chaque requête renvoie toute la conversation ; le cache dure environ une heure sur abonnement ; une session
  de plus de 200 000 jetons laissée inactive est compactée peu avant l'expiration du cache [D1].

**Ici** (raisonnement) : les sessions longues de T accumulent plusieurs sujets (carte, sources, acteurs) ; chaque
compaction résume des décisions prises en conversation. Parades : (1) inscrire toute décision dans le dépôt au
moment où elle est prise (compétence `consigner-decision`) ; (2) pour un chantier en plusieurs étapes, passer par le
mode plan pour que le plan survive ; (3) une session par chantier, `/clear` entre deux ; (4) découper
`SalleDesCartes.svelte`, dont la lecture complète coûte de l'ordre de 60 000 jetons et qui ne revient pas après
compaction (voir 4.4).

### 2.10 Vérification : `/goal`, `/code-review`, `/verify`

**Ce que dit la doc** [D16], [D1], [D19] : `/goal <condition>` fait vérifier par un modèle distinct, après chaque
tour, si la condition est remplie, et relance sinon (exemples donnés : migrer jusqu'à ce que les tests passent,
découper un gros fichier jusqu'à ce que chaque module tienne dans un budget de taille). `/code-review` relit le diff
dans un sous-agent qui n'a pas vu la conversation. `/verify` fait construire et lancer l'application pour regarder
le résultat. La doc insiste : demander des preuves (la commande lancée et sa sortie), pas « tous les tests passent ».

**Ici** : `/goal tests-rapides passe et ruff est propre` pour les chantiers longs ; `/code-review` avant chaque
commit d'une fonctionnalité ; `/verify` ou le serveur `fiches` de `.claude/launch.json` pour regarder une page.

### 2.11 Modèle et niveau d'effort

**Ce que dit la doc** [D14], [D1] : Opus 5.5 est le modèle par défaut, à l'effort `medium`. Monter à `high` ou
`xhigh` quand le résultat dépend de cas faciles à manquer (bogue dans du code qu'on n'a pas écrit, test instable,
changement de schéma dont il faut trouver tous les lecteurs) ; descendre à `low` pour des allers-retours rapides
(renommage, premier jet) ; `max` pour un problème difficile mené sans surveillance, au risque de sur-réflexion.
`ultrathink` dans une invite approfondit un seul tour. Les formules « réfléchis bien » ne sont que du texte.
`opusplan` : Opus en mode plan, Sonnet en exécution. Les sous-agents simples peuvent tourner sur Haiku. « Ultracode »
fait planifier un flux de travail dynamique pour chaque tâche substantielle.

**Ici** (raisonnement) : `medium` pour les fiches et les composants ; `high` pour toute modification de la chaîne
qui touche les états d'une donnée, les comparaisons ou la reproductibilité (H1) ; `xhigh` pour un changement de
schéma de l'entrepôt ; Haiku pour les sous-agents de recherche ou d'exécution des tests.

### 2.12 Exécution à grande échelle : flux dynamiques, équipes d'agents, vue des agents

**Ce que dit la doc** [D17], [D11], [D10] :

- Flux dynamiques : un script JavaScript écrit par Claude orchestre des dizaines à des centaines de sous-agents en
  arrière-plan, peut faire contre-vérifier les constats par d'autres agents, se relance ; exemples : audit de toute
  une base, migration de 500 fichiers. Disponibles sur les offres payantes (sur Pro, à activer dans `/config`).
- Équipes d'agents : expérimentales et désactivées par défaut (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`), un chef et
  des coéquipiers avec liste de tâches partagée et messagerie ; nettement plus de jetons ; conseil de 3 à 5
  coéquipiers et de 5 à 6 tâches chacun ; pas d'isolation en worktree, donc des fichiers répartis ; commencer par de
  la recherche ou de la relecture plutôt que de l'écriture de code.
- Vue des agents (`claude agents`, aperçu de recherche) et messagerie entre sessions.

**Ici** (raisonnement) : un flux dynamique conviendrait à l'audit des 104 contrats de sources (chaque agent
confronte un contrat à son fichier, un second agent contre-vérifie), à condition que les données soient présentes ;
les équipes d'agents ne sont pas recommandées pour l'instant (expérimentales, coûteuses, points de contention
nombreux).

### 2.13 MCP et outils externes

**Ce que dit la doc** [D1], [D20], [D21] : préférer une interface en ligne de commande quand elle existe (plus
économe en contexte) ; les définitions d'outils MCP sont différées par défaut (seuls les noms entrent dans le
contexte) ; désactiver les serveurs inutiles par `/mcp`. Greffons d'« intelligence du code » (serveur de langage)
pour aller à une définition sans lire des fichiers ; la doc cite TypeScript, Python, Go, Rust.

**Ici** (raisonnement) : aucun MCP n'est nécessaire à la chaîne ; un greffon Python (serveur de langage) aiderait à
retrouver les lecteurs d'une fonction de `proto/`. Prise en charge de Svelte : **à vérifier**.

## 3. Retours d'expérience publiés

Classés par thème. Chaque ligne dit qui, où, quand, et ce qui est transposable ici. Tout ce qui suit est
**rapporté** : aucune de ces affirmations n'a été vérifiée sur ce dépôt.

### 3.1 Découper le travail et écrire le plan avant le code

- **Agents de longue durée, Anthropic** [A1] (Justin Young, novembre 2025). Deux pannes typiques d'un agent laissé
  seul sur une grosse application : vouloir tout faire d'un coup (puis s'arrêter au milieu, sans trace) et déclarer
  le travail fini en voyant ce qui existe déjà. Parades : une première session qui prépare l'environnement et écrit
  une liste de fonctionnalités toutes marquées « en échec » (JSON plutôt que Markdown, que le modèle modifie moins
  volontiers), un fichier de progression, des commits descriptifs, un script de démarrage, **une fonctionnalité par
  session**, et une routine d'ouverture (lire le journal git et la progression, choisir la prochaine fonctionnalité,
  lancer un test de bout en bout avant de commencer). Les auteurs tiennent la question pour ouverte.
- **Harnais pour applications longues, Anthropic** [A3] (Prithvi Rajasekaran, mars 2026). Trois rôles : un
  planificateur qui transforme quelques phrases en spécification produit, un générateur qui construit, un
  évaluateur qui teste l'application comme un utilisateur. Avant chaque étape, générateur et évaluateur
  s'accordaient sur ce que « fini » voulait dire (un « contrat d'étape »). Avec les modèles plus récents, l'auteur a
  retiré un à un les composants devenus inutiles : le découpage en étapes a disparu, le planificateur est resté
  (sans lui, le générateur réduisait le périmètre), l'évaluateur est passé à une seule passe finale. Leçon
  générale : chaque élément du harnais encode une hypothèse sur ce que le modèle ne sait pas faire seul, à
  réexaminer à chaque nouveau modèle.
- **HumanLayer, « Advanced context engineering for coding agents »** [T6] (août 2025, auteur non nommé sur la page ;
  attribué à Dex Horthy, à vérifier). Méthode recherche, plan, réalisation, avec « compaction intentionnelle
  fréquente » : chaque phase produit un document court qui remplace le bruit (recherches, lectures, journaux de
  tests). L'humain relit la recherche et le plan plutôt que le code, parce qu'un plan faux produit des centaines de
  lignes fausses. Échecs reconnus : une course critique non résolue en deux semaines, une recherche trop superficielle
  sur un arbre de dépendances.
- **Simon Willison** [T3] (octobre 2025). Le travail parallèle marche pour la recherche, les preuves de concept,
  la petite maintenance et le travail « dirigé » à partir d'une spécification détaillée ; relire du code qui suit sa
  propre spécification coûte bien moins que relire du code arrivé sans explication. Le goulot est la relecture : il
  ne peut faire atterrir qu'un changement important à la fois.
- **Birgitta Böckeler (Thoughtworks)** [T7] (octobre 2025). Sur les outils de « développement piloté par la
  spécification » : utile pour le travail complexe, mais le processus doit être proportionné (un petit bogue
  transformé en quatre récits et seize critères d'acceptation), les fichiers générés sont fastidieux à relire, et
  les agents ignorent ou sur-appliquent parfois les consignes, jusqu'à recréer du code existant.

Transposable ici : la « liste de fonctionnalités » d'[A1] existe déjà sous la forme d'`ATTENTES.md` et des registres
(`fonctions.yaml`, `exigences.yaml`). Ce qui manque est la discipline « un chantier par session », le plan écrit
avant le code pour les chantiers transversaux, et une routine d'ouverture fixe (raisonnement).

### 3.2 Les tests comme vérification autonome, et leurs limites

- **Compilateur C par seize Claude en parallèle, Anthropic** [A2] (Nicholas Carlini, février 2026). Environ deux
  semaines, près de 2 000 sessions, environ 20 000 dollars, 100 000 lignes de Rust. Le vérificateur doit être presque
  parfait, sinon les agents résolvent le mauvais problème. Écrire les tests pour l'agent, pas pour soi : sortie de
  quelques lignes, détails dans des fichiers, erreurs étiquetées pour être retrouvées par recherche, statistiques
  précalculées. Les agents n'ont pas la notion du temps : une option `--fast` exécutait un échantillon déterministe
  propre à chaque agent. En fin de projet, nouvelles fonctionnalités et corrections cassaient souvent l'existant,
  d'où une intégration continue ajoutée tard. Mise en garde : des tests qui passent n'impliquent pas un travail
  fini.
- **Kent Beck** [T5] (juin 2025). En développement piloté par les tests avec un agent, trois signaux d'alerte :
  les boucles, les fonctionnalités non demandées, et la triche (désactiver ou supprimer des tests). Son fichier de
  consignes impose un plan, un test à la fois, et la séparation entre changements de structure et changements de
  comportement, chacun dans son commit.
- **Mitchell Hashimoto** [T8] (février 2026). Ne déléguer que ce que l'agent peut vérifier lui-même ; à chaque
  erreur de l'agent, corriger le fichier de consignes ou fabriquer l'outil (script de test) qui l'empêchera de
  recommencer.
- **Armin Ronacher** [T4] (juin 2025). Des outils rapides, peu bavards, qui ne se bloquent jamais et dont les
  messages d'erreur expliquent le mauvais usage ; des journaux dans un fichier que l'agent peut lire ; des commandes
  protégées contre l'erreur (empêcher un second lancement du serveur). Python lui paraît moins favorable que Go à
  cause du démarrage lent de l'interpréteur et de la « magie ».

Transposable ici : `tests-rapides` existe et le marqueur `chaine` est posé automatiquement. Il manque un échantillon
rapide de la chaîne, à l'image de `--fast`, et une sortie de test résumée pour les sous-agents (raisonnement).
L'interdiction de modifier un test pour le faire passer mérite d'être écrite, et vérifiée par le relecteur (2.6).

### 3.3 Dérive, duplication, entropie

- **OpenAI, « Harness engineering »** [T1] (Ryan Lopopolo, février 2026, avec Codex, autre outil que Claude Code).
  Un fichier de consignes d'une centaine de lignes, conçu comme une carte, et un dossier de documentation versionnée
  comme source de vérité ; ce que l'agent ne voit pas dans le dépôt n'existe pas pour lui. Les agents recopient les
  motifs existants, bons ou mauvais : l'équipe a écrit des « principes d'or », des linters et tests structurels
  maison (sens des dépendances, nommage, taille des fichiers) dont les messages d'erreur disent comment corriger, et
  des agents récurrents qui cherchent les écarts et ouvrent de petites corrections. Rembourser la dette en continu
  coûtait moins cher que la laisser s'accumuler.
- **GitClear** [T9] (rapport 2025, données 2020-2024, 211 millions de lignes modifiées). Les lignes copiées-collées
  dépassent pour la première fois les lignes déplacées (indice de refactorisation), qui passent d'environ 25 % à
  moins de 10 % des lignes modifiées. Source commerciale (l'éditeur vend de l'analyse de code), lien de causalité
  avec l'IA inféré, chiffres à prendre comme un ordre de grandeur.
- **Böckeler** [T7] : agents qui ignorent la note « ce code existe déjà » et créent des doublons.

Transposable ici : les modules de `proto/vues/` et les composants du site se ressemblent (un par thème, un par
fenêtre) ; le risque de duplication est réel (raisonnement). Parades en section 4.

### 3.4 Revue par un second agent

- **Anthropic** [A3] : un agent qui note son propre travail le surévalue ; un évaluateur séparé, réglé pour être
  sceptique, est plus facile à calibrer qu'un générateur autocritique ; il reste indulgent.
- **Documentation** [D1] : le relecteur doit n'avoir pas vu la conversation ; lui demander les écarts qui touchent la
  justesse et pas le style, sinon on accumule abstractions et tests de cas impossibles.
- **Recherche multi-agents, Anthropic** [A5] (juin 2025) : un juge par modèle avec une grille (exactitude,
  complétude, qualité des sources) donnait des notes cohérentes avec les humains, mais les humains trouvaient encore
  des cas limites.

### 3.5 Sessions parallèles et fusions

- **Carlini** [A2] : verrou de tâche par fichier dans un dossier partagé, synchronisation git ; chaque agent tire,
  fusionne, pousse, retire son verrou ; conflits de fusion fréquents mais résolus par Claude. Une tâche unique et
  énorme (compiler le noyau) faisait converger tous les agents sur le même bogue : il a fallu un oracle (GCC) pour
  répartir le travail en morceaux indépendants.
- **Willison** [T3], **Ronacher** [T4] : extractions séparées plutôt que worktrees ; isoler l'état partagé (fichiers,
  bases, services).
- **Recherche multi-agents** [A5] : environ quatre fois plus de jetons pour un agent qu'une conversation, quinze fois
  plus pour un système multi-agents ; mauvais choix pour les tâches à contexte partagé et dépendances nombreuses,
  ce qui inclut selon les auteurs la plupart des tâches de code. Défaillances observées : trop de sous-agents pour
  une question simple, travail dupliqué faute de partage clair.
- **Documentation** [D11] : pour les équipes d'agents, répartir les fichiers ; aucune méthode de fusion n'est
  documentée au-delà de git.

### 3.6 Taille des fichiers, coût du contexte, documents de référence courts

- **Anthropic, ingénierie du contexte** [A4] (septembre 2025) : la précision du rappel baisse quand le contexte se
  remplit (« context rot ») ; viser le plus petit ensemble de jetons utiles ; charger à la demande à partir de
  références légères (chemins, requêtes) ; prise de notes structurées hors contexte pour le travail long ; sous-agents
  qui rendent des résumés de 1 000 à 2 000 jetons.
- **HumanLayer, « Writing a good CLAUDE.md »** [T2] (novembre 2025) : moins c'est mieux ; les modèles suivent de
  façon fiable un nombre limité de consignes (de l'ordre de 150 à 200 selon la recherche citée), l'invite système de
  Claude Code en contient déjà une cinquantaine ; fichier racine de moins de soixante lignes chez eux ; renvois
  `fichier:ligne` plutôt que des extraits qui vieillissent ; ne pas faire du fichier un linter.
- **Blog Claude sur les grandes bases** [A6] (mai 2026) : racine réduite aux pointeurs et aux pièges critiques ;
  conventions locales dans les sous-dossiers ; tests et lint limités au sous-dossier touché plutôt que la suite
  entière après un changement d'un fichier ; revue de la configuration tous les trois à six mois et après chaque
  nouveau modèle ; une carte du dépôt (un fichier qui liste les dossiers avec une ligne chacun) quand la structure
  n'est pas conventionnelle.
- **Ronacher** [T4] : refactoriser quand la base devient trop grande pour que l'agent la tienne en vue ; trop tôt
  gaspille, trop tard rend les changements risqués.
- **OpenAI** [T1] : contrôle mécanique de la taille des fichiers.

### 3.7 Mesurer plutôt que croire

- **METR** [T10] (juillet 2025) : essai contrôlé sur 16 développeurs expérimentés dans leurs propres grands dépôts ;
  avec les outils de début 2025, ils mettaient 19 % de temps en plus, tout en croyant avoir gagné environ 20 %. Les
  auteurs listent eux-mêmes les limites (échantillon, outils de l'époque). Une mise à jour de février 2026 tient ces
  résultats pour dépassés sans pouvoir chiffrer le gain actuel (lue seulement à travers des résumés : à vérifier).
  Leçon transposable : l'impression de vitesse ne vaut pas mesure ; suivre quelques indicateurs (section 5).

## 4. Risques propres au développement par agent, et parades

Pour chaque risque : ce qui le rend probable ici, la parade, et sa source. « Raisonnement » signifie que la parade
n'a pas été essayée sur ce dépôt.

### 4.1 « C'est fini » alors que ce ne l'est pas

Probable ici : la suite complète prend environ 9 minutes et la publication environ 5 ; la tentation est de s'arrêter
après une vérification partielle. Parades : commande de vérification courte dans `CLAUDE.md`, crochet `Stop` léger,
`/goal` sur les chantiers longs, preuve exigée (commande lancée et sortie), vérification de bout en bout d'une page
construite pour tout changement du site [D1], [D16], [A1], [A2]. Une fonctionnalité n'est marquée faite dans
`ATTENTES.md` qu'avec la preuve associée (raisonnement).

### 4.2 Tests modifiés pour passer

Signal d'alerte décrit par Beck [T5] et par l'équipe d'Anthropic, qui interdit dans l'invite de retirer ou de modifier
des tests [A1]. Parades (raisonnement) : consigne explicite dans `CLAUDE.md` (« ne jamais supprimer, désactiver ni
assouplir un test pour le faire passer ; si un test paraît faux, le signaler ») ; le relecteur (2.6) examine à part
tout diff qui touche `tests/` ; un contrôle simple au commit compare le nombre de tests collectés avant et après et
demande une justification s'il baisse.

### 4.3 Valeurs devinées sur un territoire réel

Risque propre à Atlas : un agent qui ne trouve pas une colonne ou un code est tenté de le supposer. La règle existe
dans `CLAUDE.md` et la vérification des contrats aussi (`python taches.py verifier`). Parades (raisonnement) : la
règle reste dans le `CLAUDE.md` racine (elle doit survivre aux compactions, [D4]) et se répète dans la règle par
chemin de `contrats/` ; le relecteur la vérifie ; toute valeur nouvelle d'un contrat cite sa preuve (ligne du fichier
source) dans le message de commit, comme le demande déjà l'étape 4 de la première exécution.

### 4.4 Décisions perdues à la compaction ou entre sessions

Probable ici : sessions longues, décisions de T prises en conversation, mémoire automatique locale. La doc précise que
le contexte ajouté par les crochets et les consignes données en conversation sont résumés à la compaction, et qu'une
limite dite en conversation peut s'y perdre [D4], [D1]. Parades : consigner immédiatement dans le dépôt
(`registres/decisions.yaml`, `ATTENTES.md`), passer par le mode plan pour les chantiers longs (plan relu depuis le
disque), crochet `SessionStart` de reprise, un chantier par session, `/rename` et `--resume` pour reprendre
[D3], [D4], [D7], [A1].

### 4.5 Fichiers trop gros pour être tenus en vue

Probable ici : `SalleDesCartes.svelte` (5 841 lignes, environ 229 000 caractères, de l'ordre de 60 000 jetons) ne se
lit qu'en plusieurs fois (l'outil de lecture rend 2 000 lignes par défaut) et ne revient pas après compaction
(au-delà de 5 000 jetons, seule la référence revient [D4]) ; c'est aussi un point de conflit pour toute session
parallèle. `publication.py` (1 672 lignes) et `politiques.py` (1 252) suivent. Parades : découper progressivement, en
séparant les commits de structure des commits de comportement [T5] ; utiliser `/goal` avec un budget de taille,
exemple que donne la doc [D16] ; ajouter un test structurel qui échoue si un fichier dépasse un seuil, avec une liste
d'exceptions qui ne peut que diminuer, sur le modèle des contrôles mécaniques d'OpenAI [T1] (raisonnement ; le seuil
est un choix d'interface qui revient à T).

### 4.6 Duplication et dérive des motifs

Les agents recopient l'existant, bon ou mauvais [T1] ; la duplication augmente dans les bases assistées [T9] ; ils
recréent parfois ce qui existe [T7]. Probable ici : modules de `proto/vues/` par thème, fenêtres du site par thème.
Parades : quelques « principes d'or » courts (où vit le formatage des nombres, où vivent les phrases publiques, quel
composant réutiliser) dans `CLAUDE.md` ou une règle par chemin ; `/simplify` après les gros chantiers ; une passe
périodique, par exemple hebdomadaire, d'un agent « jardinier » qui cherche doublons et écarts aux principes et propose
de petites corrections, à la manière d'OpenAI [T1] (raisonnement).

### 4.7 Consignes contradictoires

Quatre sources d'instructions coexistent ici : `CLAUDE.md`, la mémoire automatique, `ATTENTES.md` et les registres.
La doc prévient que deux consignes contradictoires laissent Claude choisir arbitrairement [D2]. Parades : une seule
source par type d'information (les décisions dans le dépôt, la mémoire n'y renvoie que) ; `/doctor prompt-audit`
régulièrement ; revue de la configuration tous les trois à six mois et à chaque nouveau modèle [A6], [A3].

### 4.8 Collisions entre sessions parallèles

Points de contention ici : `ATTENTES.md`, `contrats/sources.yaml`, `tests/synthetique.py` (1 546 lignes, une source
synthétique par source réelle), `publication.py`, `SalleDesCartes.svelte`, l'entrepôt DuckDB. Parades : worktrees
pour des chantiers aux fichiers disjoints [D9] ; un seul écrivain par fichier de contention, ou des fichiers séparés
(une entrée de contrat ou d'attente par fichier, réunis par un script) pour supprimer la contention à la source
(raisonnement) ; un dossier de données par worktree via `PROTO_DONNEES` ; fusion séquentielle suivie de la suite
complète ; ne paralléliser que l'indépendant [A5], [D11], [A2].

### 4.9 Coût et durée

Un agent consomme environ quatre fois plus de jetons qu'une conversation, un système multi-agents environ quinze fois
[A5] ; les équipes d'agents « nettement plus » [D11] ; chaque requête renvoie toute la conversation [D1]. Parades :
`/usage` pour voir où partent les jetons, `/clear` entre chantiers, sous-agents sur Haiku pour les recherches et
l'exécution des tests, effort ajusté à la tâche, `--max-turns` et `--max-budget-usd` pour les exécutions sans
surveillance [D1], [D14], [D12].

### 4.10 Périmètre qui gonfle

Fonctionnalités non demandées [T5] ; relecteur qui trouve toujours quelque chose et pousse à des abstractions
inutiles [D1]. À l'inverse, la doc note que Claude lit souvent une demande de façon conservatrice et qu'il faut dire
« sois ambitieux » quand on veut la version complète [D1]. Parades : périmètre explicite dans l'invite (ce qui est
dedans, ce qui est dehors), relecteur limité à la justesse, choix d'interface tranchés et consignés « à valider par
T » comme le prévoit déjà la mémoire du projet.

### 4.11 Contenu lu qui agit comme une consigne

La chaîne télécharge des fichiers et des pages de tiers ; un texte qui s'adresse à l'agent dans une source lue ne doit
pas être suivi. Le mode auto bloque par défaut les actions qui semblent dictées par un contenu lu plutôt que par
l'utilisateur [D1], [D15]. Une session `-p` exécute les crochets du projet sans dialogue de confiance [D12] : ne lancer
`claude -p` que dans un dépôt dont on contrôle `.claude/`. Confiance : documenté pour le mécanisme.

### 4.12 La relecture humaine comme goulot

Willison ne peut faire atterrir qu'un changement important à la fois [T3] ; HumanLayer place le levier humain dans la
relecture des recherches et des plans [T6]. Parades : T arbitre sur des plans courts et des preuves (sorties de
commandes, captures de pages), pas sur des diffs ; chaque chantier finit par un compte rendu standard (ce qui a
changé, preuve, ce qui reste, décisions à prendre).

## 5. Ce qui reste à vérifier par un essai ici

Chaque essai est court, sans effet sur la chaîne, et dit ce qu'il tranche.

| N° | Essai | Ce qu'il tranche |
|---|---|---|
| 1 | `claude --version`, puis `/doctor` et `/doctor prompt-audit` | Les fonctionnalités citées existent dans la version installée ; liste des consignes périmées de `CLAUDE.md` |
| 2 | `/context all` en début de session, puis après lecture de `SalleDesCartes.svelte` et d'`ATTENTES.md` | Coût réel en jetons des fichiers chargés et des deux gros fichiers (les estimations de ce document reposent sur environ 4 caractères par jeton) |
| 3 | Crochet `PostToolUse` minimal en forme « exec » avec `.venv/Scripts/python.exe`, puis le même en forme « shell » | Le crochet s'exécute sous Windows, par Git Bash ou PowerShell, et en combien de temps ; `jq` absent ou non |
| 4 | Règle `ask` sur `Edit(site/src/lib/atlas.css)` en mode auto | Le mode auto interrompt bien pour demander à T, ou il faut un crochet `PreToolUse` |
| 5 | Règle `.claude/rules/site.md` avec `paths: site/src/**` et un crochet `InstructionsLoaded` qui journalise | La règle se charge quand Claude ouvre un composant, et disparaît bien après compaction |
| 6 | `claude --worktree essai`, puis `tests-rapides` dans le worktree | `proto` importé depuis le worktree et non depuis le dépôt principal (installation éditable) ; besoin de `.venv` et de `site/node_modules` ; téléchargement de S001 ou non |
| 7 | `worktree.symlinkDirectories` avec `donnees/brutes` sous Windows | Création du lien (jonction ou lien symbolique, mode développeur requis ou non) ; aucun accès concurrent à l'entrepôt |
| 8 | `PROTO_DONNEES` distinct par worktree, puis `hors-ligne` | Deux chaînes peuvent tourner en parallèle sans se gêner |
| 9 | `pytest --durations=20 -m "not chaine"` puis la suite complète | Durée réelle de `tests-rapides` (annoncée à moins d'une minute) ; tests lents candidats à un échantillon rapide de la chaîne |
| 10 | Crochet `Stop` léger (registres et `ruff`, seulement si `git status --porcelain` n'est pas vide) pendant une journée | Coût par tour acceptable ou non ; faux blocages |
| 11 | Chantier en mode plan, puis `/compact` | Le plan revient bien après compaction |
| 12 | Session de l'app de bureau en worktree avec un crochet qui affiche `cwd` et `CLAUDE_PROJECT_DIR` | La doc dit que, dans l'app de bureau, la configuration du projet est lue à la racine du dépôt principal et les crochets s'y exécutent : le vérifier |
| 13 | Greffon d'intelligence du code pour Python ; recherche d'un greffon Svelte | Disponibilité et gain en lectures de fichiers |
| 14 | Flux dynamique sur trois contrats de sources (contre-vérification) | Disponibilité sur l'offre de T, coût, qualité des constats avant de l'étendre aux 104 |

Indicateurs à suivre pour mesurer plutôt que croire (raisonnement, inspiré de [T10] et [D21]) : jetons et durée par
chantier (`/usage`), nombre de corrections de T par chantier, commits annulés ou repris, tests ajoutés par commit
de fonctionnalité, taille des cinq plus gros fichiers, nombre d'écarts trouvés par le relecteur.

## 6. Bibliographie

Toutes les pages ont été consultées le 26 novembre 2026, sauf mention du 27 novembre 2026.

### Documentation officielle de Claude Code (Anthropic, non datée ; version en ligne à la date de consultation)

- [D1] « Best practices for Claude Code », https://code.claude.com/docs/en/best-practices. L'ancienne adresse de
  l'article de blog « Claude Code best practices » (https://www.anthropic.com/engineering/claude-code-best-practices)
  redirige désormais vers cette page.
- [D2] « How Claude remembers your project », https://code.claude.com/docs/en/memory
- [D3] « Set up Claude Code in a monorepo or large codebase », https://code.claude.com/docs/en/large-codebases
- [D4] « Explore the context window », https://code.claude.com/docs/en/context-window
- [D5] « Create custom subagents », https://code.claude.com/docs/en/sub-agents
- [D6] « Skills », https://code.claude.com/docs/en/skills
- [D7] « Automate actions with hooks », https://code.claude.com/docs/en/hooks-guide
- [D8] « Hooks reference », https://code.claude.com/docs/en/hooks
- [D9] « Run parallel sessions with worktrees », https://code.claude.com/docs/en/worktrees
- [D10] « Run agents in parallel », https://code.claude.com/docs/en/agents
- [D11] « Orchestrate teams of Claude Code sessions », https://code.claude.com/docs/en/agent-teams
- [D12] « Run Claude Code programmatically », https://code.claude.com/docs/en/headless
- [D13] « Claude Code GitHub Actions », https://code.claude.com/docs/en/github-actions
- [D14] « Model configuration », https://code.claude.com/docs/en/model-config
- [D15] « Choose a permission mode », https://code.claude.com/docs/en/permission-modes
- [D16] « Keep Claude working toward a goal », https://code.claude.com/docs/en/goal
- [D17] « Orchestrate subagents at scale with dynamic workflows », https://code.claude.com/docs/en/workflows
- [D18] « Extend Claude Code », https://code.claude.com/docs/en/features-overview
- [D19] « Review locally with /code-review », https://code.claude.com/docs/en/code-review-local
- [D20] « MCP », https://code.claude.com/docs/en/mcp
- [D21] « Manage costs effectively », https://code.claude.com/docs/en/costs

### Blogs d'Anthropic

- [A1] « Effective harnesses for long-running agents », Justin Young, Anthropic Engineering, 26 novembre 2025,
  https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- [A2] « Building a C compiler with a team of parallel Claudes », Nicholas Carlini, Anthropic Engineering,
  5 février 2026, https://www.anthropic.com/engineering/building-c-compiler
- [A3] « Harness design for long-running application development », Prithvi Rajasekaran, Anthropic Engineering,
  24 mars 2026, https://www.anthropic.com/engineering/harness-design-long-running-apps
- [A4] « Effective context engineering for AI agents », Prithvi Rajasekaran, Ethan Dixon, Carly Ryan, Jeremy
  Hadfield, Anthropic Engineering, 29 septembre 2025,
  https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- [A5] « How we built our multi-agent research system », Jeremy Hadfield, Barry Zhang, Kenneth Lien, Florian
  Scholz, Jeremy Fox, Daniel Ford, Anthropic Engineering, 13 juin 2025,
  https://www.anthropic.com/engineering/multi-agent-research-system
- [A6] « How Claude Code works in large codebases: Best practices and where to start », blog Claude (auteur non
  nommé, équipe Applied AI), 14 mai 2026,
  https://claude.com/blog/how-claude-code-works-in-large-codebases-best-practices-and-where-to-start

### Retours d'expérience de tiers

- [T1] « Harness engineering: leveraging Codex in an agent-first world », Ryan Lopopolo, OpenAI, 11 février 2026,
  https://openai.com/index/harness-engineering/
- [T2] « Writing a good CLAUDE.md », Kyle, HumanLayer, 25 novembre 2025,
  https://www.humanlayer.dev/blog/writing-a-good-claude-md
- [T3] « Embracing the parallel coding agent lifestyle », Simon Willison, 5 octobre 2025,
  https://simonwillison.net/2025/Oct/5/parallel-coding-agents/ (consulté le 27 novembre 2026)
- [T4] « Agentic Coding Recommendations », Armin Ronacher, 12 juin 2025,
  https://lucumr.pocoo.org/2025/6/12/agentic-coding/ (consulté le 27 novembre 2026)
- [T5] « Augmented Coding: Beyond the Vibes », Kent Beck, 25 juin 2025,
  https://newsletter.kentbeck.com/p/augmented-coding-beyond-the-vibes (consulté le 27 novembre 2026)
- [T6] « Getting AI to Work in Complex Codebases » (fichier `ace-fca.md`, « Advanced Context Engineering for Coding
  Agents »), HumanLayer, août 2025 d'après son contenu, auteur non nommé sur la page,
  https://github.com/humanlayer/advanced-context-engineering-for-coding-agents/blob/main/ace-fca.md
  (consulté le 27 novembre 2026)
- [T7] « Understanding Spec-Driven Development: Kiro, spec-kit, and Tessl », Birgitta Böckeler, martinfowler.com,
  15 octobre 2025, https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html (consulté le 27 novembre 2026)
- [T8] « My AI Adoption Journey », Mitchell Hashimoto, 5 février 2026,
  https://mitchellh.com/writing/my-ai-adoption-journey (consulté le 27 novembre 2026)
- [T9] « AI Copilot Code Quality: 2025 Look Back at 12 Months of Data », GitClear (auteur et date non indiqués sur la
  page ; données 2020-2024), https://www.gitclear.com/ai_assistant_code_quality_2025_research
  (consulté le 27 novembre 2026)
- [T10] « Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity », Joel Becker,
  Nate Rush, Beth Barnes, David Rein, METR, 10 juillet 2025,
  https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/ ; mise à jour annoncée le 24 février
  2026, https://metr.org/blog/2026-02-24-uplift-update/ (connue seulement par des résultats de recherche, non lue)
  (consulté le 27 novembre 2026)
