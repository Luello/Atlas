# S365 : dossiers MaPrimeRénov' (Anah)

Fiche de préparation, rien n'est intégré. Constat du 21 novembre 2026 ; reprise et compléments le 25 novembre.
Question servie : « Combien de passoires thermiques, quels chauffages, et qui aide à rénover ? » (thème Logement,
sous-thème `energie`, « Les logements sont-ils économes ? »).

## En une phrase

**Aucun fichier ouvert de dossiers MaPrimeRénov' par commune n'a été trouvé.** Le seul fichier ouvert et relisible
trouvé s'arrête au département : un nombre cumulé de dossiers validés, chaque mois. Il ne dit ni les montants, ni les
types de travaux, ni les gains énergétiques.

## Ce qui a été cherché, et avec quel résultat

| Piste | Constat |
|---|---|
| data.gouv.fr, catalogue (API), organisation « Agence Nationale de l'Habitat » | 9 jeux, aucun sur les dossiers MaPrimeRénov' |
| data.gouv.fr, recherches « MaPrimeRénov », « maprimerenov », « MaPrime » | 0 jeu |
| DiDo (SDES), 41 jeux listés | aucun titre sur MaPrimeRénov' ; un jeu de certificats d'économies d'énergie par EPCI (`649bf6dbea4a7593d724e365`), non profilé : autre dispositif |
| SDES, « Les rénovations énergétiques par geste aidées par MaPrimeRénov' en 2024 » (publication du 24 juillet 2026), deux classeurs `.xlsx` téléchargés et ouverts | tableaux nationaux seulement, aucune ligne de territoire (pas de Côte-d'Or) |
| data.economie.gouv.fr (recherche « renov ») | 1 jeu sans rapport (bâtiments de l'État) |
| France Relance, indicateurs d'avancement par département (jeu data.gouv 601d0ca246f8afd647c28455) | arrêté en février 2021 |
| Baromètre des résultats de l'action publique (DITP), indicateur IND-292 | **trouvé, département et région et pays, mensuel** (profil plus bas) |
| Adresses essayées au hasard : data.anah.gouv.fr, anah.gouv.fr/open-data, anah.gouv.fr/donnees-ouvertes, anah.opendatasoft.com | pas de réponse pour la première, 404 pour les trois autres ; cela ne prouve pas que l'Anah n'ouvre rien ailleurs |
| Rapports PDF de l'Anah : 1er trimestre 2025 et 1er semestre 2026, ouverts le 25 novembre (texte extrait) | aucun tableau par commune, EPCI ou département dans le texte. La colonne « Commune » du tableau d'activité est une **catégorie de bénéficiaire** (« travaux d'office »), pas une maille : une première recherche l'avait prise pour un découpage communal. Les cartes éventuelles sont des images, non lues |
| Publications PDF de DREAL (autres régions) | signalées par une recherche comme ayant des cartes par EPCI ; non ouvertes, et un PDF n'est pas exploitable par la chaîne |
| CASD (données individuelles Anah) | accès sous autorisation, donc hors données ouvertes ; signalé par une recherche, conditions à lire avant toute démarche |

Recherche : 21 novembre 2026. Une recherche n'a pas trouvé le fichier communal ; elle ne démontre pas son absence.
Seul l'Anah ou la DREAL peut le confirmer.

## Source constatée (repli) : nombre de dossiers validés, par département

- **Producteur** : Direction interministérielle de la transformation publique (DITP), baromètre des résultats de
  l'action publique. La donnée d'origine vient de l'Anah (la documentation de l'ancien baromètre le dit ; la
  nouvelle ne le redit pas dans les fichiers lus).
- **Licence** : Licence Ouverte 2.0 (« lov2 » dans data.gouv.fr).
- **Page du jeu** : https://www.data.gouv.fr/datasets/barometre-des-resultats-de-laction-publique-1
- **Adresse retenue** : https://raw.githubusercontent.com/DITP-pilotage/barometre-resultats/prod/data/ind-292.csv
  (national, 200 262 octets). La branche `prod` change avec le temps : l'empreinte du verrou en garde la trace.
- **Fichier de définition** : dictionnaire des indicateurs (static.data.gouv.fr, 3 mai 2023). « IND-292, Nombre de
  dossiers MaPrimeRénov' validés », chantier « Accélérer la rénovation énergétique de l'habitat et des logements
  privés ».
- **Fréquence** : mensuelle. Le catalogue annonce une fréquence « punctual ».

### Profil constaté

Colonnes du fichier (séparateur virgule, en-tête) : `indic_id`, `enforce_zone_id`, `metric_enforce_date`, `maille`,
`indic_vi`, `indic_va`, `indic_vc`, `indic_ta`.

| Maille | Lignes | Territoires | Première date | Dernière date |
|---|---|---|---|---|
| NAT | 44 | 1 (`FRANCE`) | 1er décembre 2022 | 1er décembre 2026 (cible) |
| REG | 774 | 18 | 1er décembre 2022 | 1er juillet 2026 |
| DEPT | 4 343 | 101 | 1er décembre 2022 | 1er juillet 2026 |

- Pas de maille commune, EPCI ni autre. La Côte-d'Or est `D21` ; Dijon, Montbard et Dijon Métropole n'y sont pas.
- **Côte-d'Or, dossiers validés, cumul** : 13 985 en décembre 2022 (colonne `indic_vi`, valeur initiale), puis
  18 644 en décembre 2023, 20 691 en décembre 2024, 22 758 en décembre 2025, 23 850 en juillet 2026
  (colonne `indic_va`).
- Ce sont des nombres qui ne font que croître : sur les 101 départements, aucune baisse d'un mois au suivant.
- Écarts entre deux décembres (calcul sur le fichier) : 4 659 entre 2022 et 2023, 2 047 entre 2023 et 2024, 2 067
  entre 2024 et 2025.
- Une valeur de janvier 2026 manque pour tous les départements. Pour la Côte-d'Or, janvier 2025 répète décembre 2024
  (20 691).
- La valeur nationale de juillet 2026 porte un taux d'avancement (`indic_ta`) de 90,2 et la cible de décembre 2026 est
  3 003 659. Aucune cible n'est publiée par département dans ce fichier.
- Pas de secret ni de case masquée dans la maille département (pas de valeur vide hors la colonne de la cible).
- **Non publié** : montants, type de travaux, gain énergétique, catégorie d'occupant.

### Définition : ce qui est établi, ce qui ne l'est pas

- Documentation de l'**ancien** baromètre (« Documentation des indicateurs », PDF de data.gouv.fr,
  https://static.data.gouv.fr/resources/reformes-prioritaires-du-gouvernement-2017-2022/20231002-100804/doc-indicateurs-v3.pdf),
  relue pour l'indicateur « Nombre de dossiers MaPrimeRénov validés » : source ANAH, unité « nombre de dossiers »,
  « données renseignées de 01/2020 à 12/2022 », maille « départementale, nationale, régionale ». Elle définit la cible
  d'un département par le nombre de dossiers validés **rapporté au nombre de passoires thermiques** (« estimation
  logements F et G ») de ce département.
- Le nouveau fichier (IND-292) commence en décembre 2022. Sa documentation de colonnes ne dit ni le point de départ du
  cumul, ni ce que « validé » recouvre (dossier accordé ? soldé ?), ni si les rénovations d'ampleur et les
  copropriétés y sont. **À faire confirmer par la DITP ou par l'Anah.**

## Bloc de contrat proposé (à valider par T)

Il n'a de sens que si T retient le repli départemental : ce contrat **ne couvre pas la commune**. Aucun contrat
n'est proposé pour des dossiers communaux, faute de fichier.

```yaml
  # Dossiers MaPrimeRénov' (note des sources, priorité 1, question « Combien de passoires thermiques, quels chauffages,
  # et qui aide à rénover ? »). Source proposée par le prototype, à valider par T. Aucun fichier communal ouvert n'a
  # été trouvé le 21 novembre 2026 : seulement un cumul mensuel par département (Côte-d'Or, D21, de décembre 2022 à
  # juillet 2026). Le mois de janvier 2026 manque pour tous les départements. Le producteur ne dit pas le point de
  # départ du cumul.
  - id: S365
    nom: Dossiers MaPrimeRénov' validés, cumul mensuel par département
    producteur: Direction interministérielle de la transformation publique (DITP), d'après l'Agence nationale de l'habitat (Anah)
    licence: Licence Ouverte 2.0
    acquisition:
      mode: url
      # Fichier national de l'indicateur IND-292 du baromètre des résultats de l'action publique ; le verrou en garde l'empreinte.
      url: "https://raw.githubusercontent.com/DITP-pilotage/barometre-resultats/prod/data/ind-292.csv"
      page: https://www.data.gouv.fr/datasets/barometre-des-resultats-de-laction-publique-1
      fichier: barometre_ind_292_maprimerenov.csv
    geographie: département (zone « D21 »), région et pays ; pas de commune ni d'intercommunalité
    precision: Dossiers MaPrimeRénov' validés, cumulés mois par mois ; point de départ du cumul, notion de dossier validé et
      périmètre (rénovations d'ampleur, copropriétés) non précisés par le fichier ; mois de janvier 2026 absent
    donnees_personnelles: aucune (nombres agrégés par département)
    verifie_le: 2026-11-21
    lecture:
      options: {delim: ","}
    colonnes:
      zone: {nom: enforce_zone_id}
      periode: {nom: metric_enforce_date}
      maille: {nom: maille}
      valeur: {nom: indic_va}
      valeur_initiale: {nom: indic_vi}
```

Points de forme relevés : `producteur` n'a pas encore de libellé dans `contrats/sources.yaml` (ni DITP, ni Anah n'y
figurent) ; la famille de provenance proposée est **administratif** (donnée de gestion d'une agence, publiée par un
service de l'État ; même famille que S358 et les autres registres). Ni l'un ni l'autre n'est ajouté à
`contenus/provenances.yaml` : c'est à faire au moment de l'intégration.

## Vues proposées et leur place

D'après « Où vont les nouvelles données : un visuel par usage ».

- **Page du thème « Logement », au niveau Côte-d'Or seulement** : une courbe du cumul mensuel et, dessous, un tableau
  des écarts d'un décembre au suivant. Jamais de double axe.
- **« L'essentiel » de la question, niveau Côte-d'Or** : une petite courbe à côté du nombre, au plus. Aux niveaux
  commune et intercommunalité, la donnée est dans l'état « pas encore disponible », avec sa raison en clair (« Le
  producteur ne publie pas ces dossiers par commune »). Pas de valeur de la Côte-d'Or mise à la place.
- **Carte** : rien à poser, la source n'a pas de maille communale.
- **Espace d'analyse** : série de la Côte-d'Or seule, à ne pas mélanger avec des séries communales.

Phrases (modèles, jamais de valeur inventée) :

- « {departement} : {n} dossiers MaPrimeRénov' validés au total en {mois}, selon le cumul publié par le baromètre des
  résultats de l'action publique. »
- « Entre {mois_a} et {mois_b}, le cumul a augmenté de {n} dossiers. »
- Phrase de limite, toujours à côté : « Ce cumul ne dit pas si le logement rénové était classé F ou G, ni quels travaux
  ont été faits. »

Règle de rapprochement : aucun rapport « dossiers pour 100 passoires » ne doit être construit tant que T n'a pas
tranché (voir ci-dessous).

## Repères de passoires, pour mesurer l'écart avec la piste de la note

Compté sur `donnees/brutes/S071/dpe_logements_existants.csv` (lecture seule ; commune de l'adresse géocodée commençant
par 21, numéro de DPE distinct, hors DPE remplacés, règle déjà utilisée par le projet) :

| Territoire | DPE distincts | dont F ou G |
|---|---|---|
| Communes dont le code commence par 21 (compte brut, sans table de passage) | 134 980 | 14 324 |
| Dijon (21231) | 64 033 | 5 793 |
| Montbard (21425) | 1 562 | 153 |

Ces DPE sont ceux établis depuis le 1er juillet 2021. Ils ne couvrent pas le parc : un logement jamais diagnostiqué
n'y est pas. Le rapport entre un cumul de dossiers (tous logements, F et G ou non) et ces diagnostics n'a donc pas de
sens fixe, et il n'est pas calculé ici. L'ancien baromètre rapportait, lui, les dossiers à une **estimation** du nombre
de logements F et G par département, que ce fichier ne donne pas.

## Points à faire décider par T

1. **Afficher, ou non, un repli départemental** quand la question est communale, au risque que la Côte-d'Or se lise
   comme une commune.
2. **Demander à l'Anah, à la DREAL Bourgogne-Franche-Comté ou à la DDT de la Côte-d'Or** un fichier communal ouvert, ou
   une convention. Je n'ai contacté personne.
3. **Rapport « dossiers pour 100 passoires »** : quel numérateur, quel dénominateur (diagnostics F et G, estimation du
   parc, autre), et à partir de quel nombre de dossiers on l'affiche. Aucun seuil n'est proposé ici.
4. **Nommer le rapport** si T le garde : « pour 100 passoires » laisserait croire que chaque dossier concerne une
   passoire.
5. **Garder ou non** les écarts entre décembres, sachant que le point de départ du cumul est inconnu et qu'un
   changement de périmètre ne s'y verrait pas.

## Ce qui manque ou bloque

- Le fichier par commune : pas trouvé.
- La définition de « validé » et le début du cumul : non documentés dans ce qui a été lu.
- Les montants, les types de travaux et les gains : absents de toute maille territoriale trouvée.
- Accès essayés sans réussite : voir le tableau « Ce qui a été cherché ».

## Jeux communaux de l'Anah repérés au passage (hors S365, non téléchargés)

Les trois premiers portent sur « qui aide à rénover », pas sur les dossiers (licence « lov2 » dans data.gouv.fr) :
`6a1d5761c0e706be4aaef8e4` (communes et espaces conseil France Rénov' associés, quotidien), `66d87a775750052e4c80b6b6`
(communes couvertes par une opération programmée, quotidien), `688795fcacd3ab6d06b5f58a` (indicateurs du parc privé à
occupation modeste, annuel). Colonnes, maille exacte et limites **non vérifiées**.
