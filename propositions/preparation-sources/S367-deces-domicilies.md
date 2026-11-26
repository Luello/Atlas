# S367 — Décès domiciliés par commune et par année (état civil, INSEE)

Fiche de préparation ; **source intégrée depuis le 25 novembre 2026** (décision 54 d'`ATTENTES.md`). Source constatée le 21 novembre 2026, rédigée le 25 novembre 2026. Chaque
chiffre ci-dessous est lu dans le fichier téléchargé ou cité d'une page de l'INSEE ; aucun n'est supposé.

## Ce qu'est la source

- **Jeu** : « Nombre de décès annuels par commune » (`DS_ETAT_CIVIL_DECES_COMMUNES`), catalogue Melodi de l'INSEE,
  publié le 2 juillet 2026, modifié le 9 juillet 2026.
- **Producteur** : INSEE (état civil).
- **Licence** : Licence Ouverte 2.0 (Etalab). Les conditions du site de l'INSEE placent sous cette licence, sauf
  mention contraire, les données et fichiers qu'il diffuse (<https://www.insee.fr/fr/information/2008466>, page mise à
  jour le 13 avril 2026, lue le 21 novembre 2026). **La fiche du jeu dans l'API Melodi ne porte pas de champ
  « licence »** : la licence retenue est celle du site, comme pour les autres jeux Melodi déjà chargés.
- **Page du jeu** : <https://catalogue-donnees.insee.fr/fr/catalogue/recherche/DS_ETAT_CIVIL_DECES_COMMUNES>. Page
  voisine, « Naissances et décès domiciliés 2016-2025 − État civil », parue le 9 juillet 2026 :
  <https://www.insee.fr/fr/statistiques/zones/9019810> (page de choix d'une zone, sans fiche de méthode).
- **Adresse de téléchargement retenue** :
  <https://api.insee.fr/melodi/file/DS_ETAT_CIVIL_DECES_COMMUNES/DS_ETAT_CIVIL_DECES_COMMUNES_2025_CSV_FR>
  (archive de 3 062 956 octets ; CSV de 28 605 805 octets et métadonnées ; empreinte SHA-256
  `81e1663305da0d7cd1c1ccb436deb9c6b91218e24d5b8f72dbad4bc675c6f956`). Le fichier est **national** ; l'API propose aussi
  une lecture d'un seul territoire (`.../melodi/data/DS_ETAT_CIVIL_DECES_COMMUNES?GEO=COM-21231`, réponse reçue), mais
  je n'ai pas trouvé de filtre qui donne « toutes les communes du département ». Vu la taille, le fichier entier suffit.
- **Population couverte** : décès **enregistrés en France et domiciliés en France**, au lieu de domicile du défunt. Un
  résident mort à l'étranger n'y est donc pas (note de champ de l'API, reprise au contrat). Il s'agit de nombres,
  jamais d'une liste de personnes.

## Profil constaté (tranche Côte-d'Or)

Lecture : `read_csv(..., delim=';', all_varchar=true)`.

| | |
|---|---|
| Colonnes exactes | `FREQ`, `GEO`, `GEO_OBJECT`, `EC_MEASURE`, `OBS_STATUS`, `TIME_PERIOD`, `OBS_VALUE` |
| Lignes nationales | 752 688 (communes : 627 750 lignes, 34 875 codes ; EPCI 22 554 ; départements 1 818 ; etc.) |
| Tranche Côte-d'Or, communes | 12 564 lignes, **698 communes** (toutes les communes actuelles du référentiel S001, ni plus ni moins), **18 années, 2008 à 2025** |
| Mesure | `EC_MEASURE = DTH` seulement (`LVB`, naissances, est dans S028) |
| Valeurs manquantes ou secrètes | aucune en Côte-d'Or : `OBS_STATUS = A` pour les 12 564 lignes, aucune vide. Au national, `K` (« données incluses dans une autre catégorie ») et `W` (« inclut les données d'une autre catégorie ») touchent quelques communes (par exemple 14666, 14712) et une unité urbaine, sans que la documentation lue dise pourquoi ; `M` (valeur manquante) touche Mayotte de 2008 à 2013. **Aucun de ces statuts en Côte-d'Or** |
| Zéros | 2 991 lignes sur 12 564 (une commune sans décès une année donnée est publiée à zéro, sans secret) |
| Arrondis | aucun : valeurs entières |
| Somme des communes = département | exacte chaque année, de 2008 à 2025 |
| Somme 2017-2022 (S367) contre S025, période 2023 | **identique pour les 698 communes**, aucun écart. Même contrôle pour les naissances (S028), identique aussi |

Petits effectifs en 2025 : **569 des 698 communes comptent moins de 5 décès** ; médiane 2 décès, 3 au troisième
quartile. Sur les trois années 2023-2025 cumulées, 37 communes sont à 0, 270 de 1 à 4, 202 de 5 à 9, 96 de 10 à 19, 93 à 20
ou plus. 525 communes ont au moins une année sans décès entre 2008 et 2025.

### Valeurs lues (décès : S367 ; naissances : S028 déjà chargée ; solde naturel = naissances moins décès, calculé)

| Année | Côte-d'Or, décès | Solde naturel | Dijon Métropole, décès | Solde | Dijon, décès | Solde | Montbard, décès | Solde |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2008 | 4 362 | +1 598 | 1 806 | +1 052 | 1 137 | +670 | 77 | −21 |
| 2009 | 4 481 | +1 371 | 1 792 | +959 | 1 118 | +586 | 62 | −5 |
| 2010 | 4 403 | +1 560 | 1 800 | +1 087 | 1 139 | +676 | 78 | −38 |
| 2011 | 4 500 | +1 406 | 1 790 | +1 034 | 1 141 | +625 | 63 | +2 |
| 2012 | 4 701 | +1 204 | 1 931 | +994 | 1 224 | +591 | 76 | −8 |
| 2013 | 4 688 | +1 081 | 1 927 | +914 | 1 212 | +482 | 79 | −31 |
| 2014 | 4 422 | +1 357 | 1 876 | +1 049 | 1 170 | +634 | 66 | −9 |
| 2015 | 4 808 | +676 | 1 968 | +755 | 1 206 | +451 | 98 | −59 |
| 2016 | 4 819 | +559 | 2 030 | +719 | 1 206 | +524 | 87 | −45 |
| 2017 | 5 070 | +324 | 2 170 | +566 | 1 278 | +361 | 65 | −26 |
| 2018 | 4 975 | +216 | 2 003 | +589 | 1 209 | +419 | 91 | −56 |
| 2019 | 4 920 | +142 | 2 052 | +549 | 1 195 | +437 | 71 | −26 |
| 2020 | 5 594 | −429 | 2 371 | +234 | 1 397 | +196 | 93 | −61 |
| 2021 | 5 091 | −114 | 2 119 | +316 | 1 227 | +237 | 85 | −56 |
| 2022 | 5 402 | −524 | 2 179 | +183 | 1 265 | +195 | 81 | −45 |
| 2023 | 5 279 | −765 | 2 192 | +48 | 1 252 | +94 | 67 | −25 |
| 2024 | 5 235 | −902 | 2 110 | +100 | 1 230 | +158 | 93 | −65 |
| 2025 | 5 289 | −1 050 | 2 247 | −103 | 1 293 | +51 | 95 | −71 |

Nombre de communes de Côte-d'Or où, la dernière année, les décès dépassent les naissances (simple compte, aucun
classement) : 297 (2025) ; les naissances dépassent les décès : 247 ; égalité : 154. En 2008, respectivement 221, 342
et 135.

### Ce qu'elle ajoute à S025 et S028

- **S025** (série du recensement) ne donne que des **cumuls entre deux recensements** ; sa dernière période (2023) est la
  somme des décès de 2017 à 2022 : le cumul de S367 sur ces six années la redonne exactement, commune par commune.
- S367 ajoute **chaque année**, et **les trois années qui suivent cette fenêtre (2023, 2024, 2025)** : 5 279, 5 235 et 5 289
  décès en Côte-d'Or.
- Avec **S028** (naissances annuelles, mêmes 698 communes, mêmes années 2008-2025, même structure), elle donne le
  **solde naturel annuel** de chaque commune. C'est une précision qu'aucune source chargée ne donne : le solde naturel
  de Côte-d'Or était positif jusqu'en 2019 (+142), est négatif depuis 2020 (−429) et atteint −1 050 en 2025 ; celui de
  Dijon Métropole est négatif pour la première fois en 2025 (−103) ; celui de Montbard est négatif toutes les années
  de 2008 à 2025 sauf 2011 (+2).
- Elle **ne donne ni l'âge, ni la cause, ni le lieu du décès** (autres jeux).
- Elle ne permet pas de calculer un **solde migratoire annuel** : les populations municipales annuelles ne se comparent
  pas sur moins de cinq ans, selon l'INSEE (fiche « Evolutions : quel écart privilégier entre deux recensements ? »,
  décembre 2021, <https://www.insee.fr/fr/statistiques/fichier/2383177/fiche-evol_quinquennales_2021-12.pdf>). Le solde migratoire reste donc
  celui de S025, par période.

## Contrat proposé

Calqué sur S028, qui porte les mêmes fichiers (naissances au lieu de décès).

```yaml
  # Décès domiciliés par commune (demande de T du 20 novembre, priorité 1, question « La population évolue-t-elle ? »).
  # Source proposée par le prototype, à valider par T. Fichier lu le 21 novembre 2026 : 12 564 lignes pour la Côte-d'Or
  # (698 communes, années 2008 à 2025), aucune valeur vide ni secrète, zéros publiés ; somme des communes égale au
  # département chaque année ; somme 2017-2022 égale aux décès de S025 pour chacune des 698 communes.
  - id: S367
    nom: Décès domiciliés par commune et par année (état civil)
    producteur: INSEE
    licence: Licence Ouverte 2.0
    acquisition:
      mode: melodi
      # Même structure que S028 (naissances) ; seul EC_MEASURE change (DTH).
      jeu: DS_ETAT_CIVIL_DECES_COMMUNES
    geographie: COG au 1er janvier 2026
    precision: Décès enregistrés et domiciliés en France, au lieu de domicile du défunt (les décès survenus à l'étranger
      n'y sont pas) ; nombres entiers, sans arrondi ni secret ; années 2008 à 2025, une commune sans décès une année
      est à zéro. Le solde naturel d'une année est la différence entre les naissances (S028) et ces décès, calculée par
      le prototype
    donnees_personnelles: aucune (nombres agrégés par commune)
    verifie_le: 2026-11-21
    mesures:
      deces: {filtres: {EC_MEASURE: DTH}}
```

À ajouter à `contenus/provenances.yaml`, famille `statistique`.

## Vues proposées (règle : un visuel par usage)

| Panneau | Contenu | Visuel |
|---|---|---|
| Page du thème, Démographie | naissances et décès chaque année (même unité, une seule échelle, deux courbes) | courbe |
| Page du thème, Démographie | solde naturel annuel, de 2008 à la dernière année, au-dessus ou au-dessous de zéro | barres divergentes (écarts), signe écrit en toutes lettres à côté de la couleur |
| Page du thème, bloc « Naissances, décès et migrations » (faits, S025) | les faits existants restent ; nouveaux faits : naissances, décès et solde naturel de la dernière année et de l'année précédente | faits |
| Carte, « L'essentiel » de « La population évolue-t-elle ? » | un seul graphique compact au plus : le solde naturel annuel (barres) ; à choisir à la place de la petite courbe actuelle, voir décisions | écarts |
| Carte, couches | **aucune** : `contenus/dimensions.yaml` réserve l'aplat d'évolution aux effectifs assez grands et réguliers ; ce qui y vaut pour deux naissances vaut pour deux décès | - |
| Analyse | séries « deces » et « solde-naturel » (communes, intercommunalité, département) | série de l'axe du temps, sans aplat |

Règles appliquées : une seule échelle par graphique ; tableau des valeurs sous chaque graphique ; note du champ (décès
domiciliés en France) ; pas de classement.

Phrases construites par modèle (RG30, aucune date en dur, aucune valeur inventée) :

- `{deces} décès en {annee}, contre {deces0} en {annee0}.` (même modèle que la vue « naissances » existante)
- `En {annee} : {naissances} naissances et {deces} décès, soit un solde naturel de {solde}.`
- `Le solde naturel est {positif|négatif} {n} années sur {total} depuis {annee_debut}.` (compte, jamais un classement)
- `Le solde naturel a changé de signe pour la dernière fois en {annee}.` (phrase seulement si le signe change)
- `Les décès sont plus nombreux que les naissances depuis {annee}.` (phrase seulement si la série ne remonte pas)
- Quand une commune est à zéro, la phrase le dit avec `{zero}` et n'invente pas de « aucun décès enregistré » pour une
  année non publiée (il n'y en a pas dans le fichier).

## À faire décider par T

1. **Petits effectifs.** 569 communes sur 698 ont moins de 5 décès en 2025. L'INSEE les publie (zéros compris), sans
   secret : il n'y a pas de seuil du producteur. T décide si le service montre ces nombres année par année, ou s'il les
   cumule sur plusieurs années, et lesquelles. **Aucun seuil n'est proposé ici.** (Le service a déjà des seuils sur les
   dénominateurs, `denominateur_non_diffusion` à 20, appliqués aux parts et non à un simple compte.)
2. **L'affichage des deux courbes** : naissances et décès sur la même échelle, ou seulement le solde naturel ; le
   choix du graphique compact de « L'essentiel » (un par question au plus).
3. **Le vocabulaire** : « solde naturel » est déjà dans le glossaire ; faut-il dire « solde naturel annuel » pour le
   distinguer du solde naturel de la période intercensitaire (S025, indicateur D03N) ?
4. Le passage en 2025 : voir ci-dessous.

## Ce qui manque ou bloque

- **Statut des données 2025** (provisoires ou définitives) : le fichier ne porte aucun code « provisoire » et la page
  de l'INSEE ne dit rien de plus ; je n'ai pas trouvé de documentation qui tranche. À ne pas qualifier dans le texte.
- **Lieu de domicile d'une personne qui vivait en établissement** (EHPAD, hôpital) : je n'ai pas trouvé, dans la
  documentation INSEE que j'ai pu lire, la règle qui dit si la commune de l'établissement devient le domicile. C'est
  une question de méthode à vérifier avant d'écrire une phrase sur une commune qui accueille un établissement.
- Page de la source « État civil » (<https://www.insee.fr/fr/metadonnees/source/serie/s1170>) lue le 25 novembre 2026 : elle ne
  donne pas cette règle.
- Aucun blocage d'accès : le téléchargement, l'API Melodi et le site de l'INSEE ont répondu.
