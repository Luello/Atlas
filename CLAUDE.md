# Prototype du cycle 0 — consignes pour Claude Code

Tout se fait en français : code, commentaires, messages, documentation, échanges avec T.

## Le projet

Service national qui aide les agents des collectivités territoriales à comprendre leur territoire. Le pilote porte
sur Dijon et la Côte-d'Or. La conception (dossier, registres, récits utilisateurs, maquettes) vit dans un projet
claude.ai, hors de ce dépôt. Ce dépôt est le prototype du cycle 0 : une chaîne reproductible (Python, DuckDB) qui
télécharge 13 sources ouvertes, calcule 17 indicateurs et publie des fiches statiques (SvelteKit 3, près de 8 000 pages).
Il sert à tester quatre hypothèses :

- **H1** la chaîne est reproductible (mêmes empreintes d'une exécution à l'autre) ;
- **H2** les fiches statiques sont légères et rapides (LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1 sur mobile) ;
- **H3** la géographie versionnée tient (populations recalculées dans le millésime 2026 identiques à l'INSEE) ;
- **H4** les comparaisons et les points d'attention sont pertinents (groupes de 30 membres pour au moins 95 % des
  communes ; avis d'un expert de la Côte-d'Or sur 20 communes).

Le README donne les critères exacts, les sources, les règles appliquées et les résultats obtenus sans accès aux
producteurs.

## Poste de travail

- Windows. Pas de `make` : toutes les tâches passent par `python taches.py <tâche>` (`--liste` pour les voir).
- Python 3.11 ou plus récent. Si `python --version` donne moins, créer un environnement :
  `conda create -n territoires python=3.12`, puis `conda activate territoires`.
- Node.js 22.17 ou plus récent pour le site. Google Chrome pour la mesure Lighthouse.
- Le dossier personnel contient lui-même un dépôt git (`~/.git`). Avant tout commit, lancer `git init` **dans ce
  dossier** pour que le prototype ait son propre dépôt ; ne jamais committer dans le dépôt parent.
- `donnees/` (fichiers bruts, entrepôt, sorties) n'est pas versionné ; le verrou `contrats/sources.lock.yaml` l'est.

## Première exécution, dans l'ordre

1. Vérifier Python et Node ; `git init`, puis un premier commit de l'état reçu.
2. `python taches.py installer`, puis `python taches.py tests` : tous les tests doivent passer.
3. `python taches.py tout` : télécharge les 13 sources (une dizaine de minutes, environ 3 Go). Les erreurs de
   téléchargement sont dans `donnees/rapport_acquisition.yaml` ; elles n'arrêtent pas la chaîne.
4. `python taches.py verifier`, puis lire `donnees/verification.yaml`. Pour chaque ligne `ambigu` ou `absent`,
   corriger `contrats/sources.yaml` **d'après les valeurs réellement présentes dans le fichier**, jamais par
   supposition. Jeu Melodi introuvable : `python -m proto sources --chercher <MOT>`. Relancer
   `python taches.py hors-ligne verifier` jusqu'à ce que tout soit `ok`, puis retirer `a_verifier: true` et
   renseigner `verifie_le`. Un commit par source corrigée, avec la raison.
5. `python taches.py h1` : le manifeste doit dire `reproductible: true`.
6. `python taches.py site mesurer` : construction des fiches et Lighthouse sur quatre pages.
7. `python taches.py relecture` : classeur `donnees/sorties/relecture-experte-H4.xlsx` pour l'expert.
8. Écrire `donnees/sorties/bilan-premiere-execution.md` : sources acquises ou en erreur, corrections de contrats
   (avant, après, preuve), résultats H1, H2 (chiffres Lighthouse et `site/mesure.json`), H3 et H4 (d'après
   `donnees/sorties/controles.yaml`), durées, anomalies et questions ouvertes. T reportera ce bilan dans le
   projet de conception, avec `verification.yaml` et `controles.yaml`.

S'arrêter et demander à T avant de modifier un registre, un seuil ou une règle (voir plus bas).

## Règles à ne jamais enfreindre

- **Aucune valeur devinée ni fictive** sur un territoire réel. Mesure non vérifiée : état « pas encore disponible »,
  avec sa raison en clair.
- **Sept états d'une donnée** (RG17). Un zéro n'est jamais un secret ; le secret du producteur est repris tel quel.
- **Aucun classement public** des territoires (RG20). Textes générés par modèles de phrases, sans modèle de langue
  (RG30). Rien de personnel sur les pages publiques (RG31).
- **Pas de date écrite en dur** dans les phrases ou libellés : `scripts/verifier_registres.py` le contrôle.
- **Reproductibilité** : aucun horodatage dans les sorties publiées ; tout texte lu ou écrit passe par
  `proto/fichiers.py` (UTF-8, fins de ligne « \n »), tout chemin placé dans une requête par `chemin_sql`.
  Les tests échouent sur toute lecture ou écriture sans encodage explicite.
- **Raisons en clair** sur les fiches : les codes de règle (RGxx) restent dans le code et la documentation.
- Chaque correction s'accompagne d'un test ; `python taches.py tests` passe avant chaque commit.

## Ce qui ne se décide pas ici

Ces points relèvent de T et des référents du projet : signaler, proposer, ne pas trancher.

- les seuils statistiques (RG16, RG41, RG42, RG45, ADR-16) ;
- l'affichage public des points d'attention ;
- la règle de date de mise à jour des fiches (appliquée à titre provisoire : dernière acquisition d'un contenu
  nouveau, lue dans le verrou) ;
- les thèmes et libellés du registre `registres/indicateurs_v1.yaml`, partagés avec le dossier de conception.

## Repères dans le code

| Besoin | Fichier |
|---|---|
| Attentes de T, décisions en attente, reste à construire (à tenir à jour à chaque demande) | `ATTENTES.md` |
| Contrat d'une source (acquisition, colonnes, secret, licence) | `contrats/sources.yaml` |
| Calcul des 17 indicateurs | `registres/indicateurs_prototype.yaml`, `proto/indicateurs.py` |
| Règles métier et phrases publiques | `proto/regles.py` |
| Groupes de comparaison et position | `proto/comparaison.py` |
| Points signalés | `proto/vigilance.py` |
| Contrôles H3 et H4 | `proto/controles.py` |
| Fiches JSON publiées | `proto/publication.py` |
| Vues détaillées par thème | `proto/approfondissement.py` |
| Cartes (fond, couches, aperçus) | `proto/cartographie.py` |
| Pages du site | `site/src/routes/`, composants dans `site/src/lib/composants/` |
| Système de design « Atlas » | `site/src/lib/atlas.css` (ne pas modifier sans le projet de conception) |
