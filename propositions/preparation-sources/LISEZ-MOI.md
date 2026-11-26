# Préparation des sources S361 à S368

Fiches rédigées les 21 et 25 novembre 2026, à la demande de T (« prépare en parallèle d'autres données prévues »). Une fiche
décrit une source telle qu'elle a été constatée, propose un contrat, des vues et des phrases, et liste ce que T doit
décider. **Une fiche n'est pas une intégration** : S367, S368 (partie A) et S363 (forme A) sont chargées et publiées
(décisions 54, 56 et 57 d'`ATTENTES.md`).

Les sources s'intègrent une par une : les contrats, les familles de provenance, le jeu fictif des tests, le registre des
questions et `ATTENTES.md` sont des fichiers partagés.

## Où en est chaque source

| Source | Maille | Licence | État | Ce qui manque |
|---|---|---|---|---|
| [S367](S367-deces-domicilies.md) décès domiciliés | commune, chaque année depuis 2008 | Licence Ouverte 2.0 | **intégrée le 25 novembre** | validation par T |
| [S368](S368-migrations-residentielles.md) migrations résidentielles, principaux indicateurs (A) | commune, 2012, 2017 et 2023 | Licence Ouverte 2.0 | **intégrée le 25 novembre** (partie A) | validation par T ; parties B (flux) et C (détail) non chargées |
| [S363](S363-fiscalite-locale-rei.md) taux votés de la fiscalité locale (forme A) | commune, 2021 à 2025 | Licence Ouverte 2.0 | **intégrée le 26 novembre** (forme A) | validation par T ; groupe de comparaison ; bases, produits et CFE non chargés |
| [S361](S361-carte-des-loyers.md) carte des loyers | commune, mais 676 communes sur 698 portent la valeur d'un groupe de communes | Licence Ouverte 2.0, mention demandée | **prête à charger**, affichage à décider | montrer ou non une valeur qui n'est pas celle de la commune seule |
| [S364](S364-dotations-dgcl.md) dotations de l'État | commune, 2018 à 2026 | **aucune affichée** | en attente | demander la licence à l'OFGL ou à la DGCL |
| [S366](S366-professionnels-de-sante.md) professionnels de santé | **département seulement**, 2010 à 2025 | ODbL (partage à l'identique) | en attente | décider si une source départementale sert la question ; lire la licence avec le juriste |
| [S365](S365-maprimerenov.md) MaPrimeRénov' | **département seulement** (cumul mensuel, sans montant ni travaux) | Licence Ouverte 2.0 | en attente | aucun fichier communal trouvé : le demander à l'Anah, à la DREAL ou à la DDT |
| [S362](S362-demande-logement-social.md) demande de logement social | commune, mais seulement par un formulaire à session, sans code de commune | **non établie** | **bloquée** | demander à la DHUP ou au GIP SNE un fichier par code de commune, sa licence et ses définitions |

## Ordre proposé (à valider par T)

1. ~~**S368, partie A**~~ : intégrée le 25 novembre (question « Qui arrive, et d'où ? »).
2. ~~**S363, forme A**~~ : intégrée le 26 novembre (question « Quels impôts locaux ? »).
3. **S361** : dès que T a dit comment montrer une valeur calculée pour un groupe de communes.
4. **S364** : dès que la licence est connue ; la fiche et l'export filtré sont prêts.
5. **S366 et S365** : seulement si T juge utile une donnée départementale, dite comme telle.
6. **S362** : après réponse du ministère.

**Vérifié le 26 novembre** (décision 58 d'`ATTENTES.md`) : aucune des fiches 3 à 6 ne peut être intégrée sans une
décision de T ou la réponse d'un producteur. Ces huit fiches ne couvrent que des sources du palier 3 de la note des
sources : l'état des 47 sources de priorité 1, et l'ordre proposé pour la suite, sont dans
`propositions/sources-et-analyses-par-sous-theme.md`, section « État des sources de priorité 1 ».

## Décisions qui commandent la suite

- **S361** : pour les communes sans annonce propre, ne rien montrer, ou montrer la valeur du groupe en le disant ?
- **S364 et S363 (bases et produits)** : écrire à l'OFGL pour connaître la licence (contact sur data.ofgl.fr) ? Personne
  n'a été contacté.
- **S362 et S365** : demander les fichiers communaux (DHUP ou GIP SNE ; Anah, DREAL ou DDT) ? Personne n'a été contacté.
- **S366** : garder les effectifs de la base permanente des équipements (S085, seule source communale) et l'accessibilité
  (S096, S315), ou y ajouter la série départementale de la Cnam ?

## À savoir

- **Formulaire public du SNE (S362)** : le 21 novembre, pour constater le contenu des rapports, le formulaire public de
  statistiques du portail a été envoyé six fois (quatre téléchargements, deux changements de page), sans compte ni donnée
  personnelle, mais **sans l'accord préalable de T**. Aucun envoi depuis.
- **Annuaire santé nominatif (S366)** : il n'a pas été téléchargé ; seuls des comptes agrégés ont été demandés à l'API de
  data.gouv.fr. Un premier comptage croisait un champ sensible (interdiction d'exercer) : le fichier de travail a été
  supprimé, et la fiche dit de ne jamais lire ce champ.
