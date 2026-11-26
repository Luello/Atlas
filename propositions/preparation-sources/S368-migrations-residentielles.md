# S368 — Migrations résidentielles : lieu de résidence un an avant (recensement, INSEE)

Fiche de préparation ; **la partie A est intégrée depuis le 25 novembre 2026** (décision 56 d'`ATTENTES.md`), les parties B
et C ne le sont pas. Fichiers téléchargés le 21 novembre 2026, rédaction le 25 novembre 2026. Chaque
chiffre est lu dans un fichier téléchargé ou cité d'une page de l'INSEE.

## Ce qu'est la source

Trois fichiers de l'INSEE décrivent la même question du recensement (« Où habitiez-vous le 1er janvier de l'année
précédente ? »). **Deux sont proposés pour le service, le troisième est décrit seulement.**

| | A. Principaux indicateurs | B. Base des flux 2023 | C. Fichier détail MIGCOM 2023 |
|---|---|---|---|
| Nom | « Migrations résidentielles – Principaux indicateurs » `DS_RP_MIGRES_PRINC` | « Migrations résidentielles en 2023 : lieu de résidence actuelle - lieu de résidence antérieure » | « Migrations résidentielles : localisation à la commune de résidence et à la commune de résidence antérieure » |
| Maille | commune et au-dessus (EPCI, département, région, France) | commune × commune (France hors Mayotte) | individu pondéré, commune × commune |
| Exploitation | **principale** (les communes de moins de 10 000 habitants y sont recensées en entier) | complémentaire | complémentaire |
| Âge | oui, 4 tranches (pour deux lignes seulement, voir plus bas) | non | oui, 5 ans |
| Millésimes | 2012, 2017, 2023 | 2023 | 2023 |
| Taille | archive 14 680 926 octets, CSV 117 475 697 | archive 6 498 663, CSV 24 483 478 | 177 932 671 (Parquet) |
| Décision proposée | **contrat S368** | **second contrat, identifiant à attribuer** (arrivées et départs entre zones) | pas de contrat : décrit ci-dessous |

- **Producteur** : INSEE. **Licence** : Licence Ouverte 2.0, selon les conditions du site
  (<https://www.insee.fr/fr/information/2008466>, lue le 21 novembre 2026 ; la fiche du jeu dans l'API Melodi ne porte pas
  de champ « licence »).
- **Pages** : A, <https://catalogue-donnees.insee.fr/fr/catalogue/recherche/DS_RP_MIGRES_PRINC> (fiche Melodi lue le 21
  novembre 2026 : publié le 1er juin 2026, modifié le 25 juin 2026, géographie au 1er janvier 2026 ; documentation des
  mêmes tableaux : <https://www.insee.fr/fr/statistiques/9006414>). B, <https://www.insee.fr/fr/statistiques/8998241> (paru le
  25 juin 2026, géographie au 1er janvier 2026). C, <https://www.insee.fr/fr/statistiques/9004805>.
- **Adresses de téléchargement retenues** :
  - A : <https://api.insee.fr/melodi/file/DS_RP_MIGRES_PRINC/DS_RP_MIGRES_PRINC_2023_CSV_FR>, SHA-256
    `dc09e18d641aee9d1fe8cadea4d7ea38981608a2cda7c686f1fbf1c715a50d30` ;
  - B : <https://www.insee.fr/fr/statistiques/fichier/8998241/base-flux-mobilite-residentielle-2023_csv.zip>, SHA-256
    `77ede15c49e64fa51bd3ca563d10499eb021f4ec4e60d1241507872576b7651c`.
  Les deux sont nationaux ; je n'ai pas trouvé d'adresse déjà réduite au département (l'API Melodi sait répondre pour un
  territoire, `.../melodi/data/<jeu>?GEO=COM-21231`, pas pour « toutes les communes d'un département »). Le modèle
  existe dans le projet : S314 (flux domicile-travail) lit le fichier national et la vue ne garde que les flux qui
  touchent le département.
- **Dans C** : 169 Mo annoncés (177 932 671 octets), 17 515 462 observations et 33 variables ; **téléchargé** (sous la
  limite de 500 Mo), tranche Côte-d'Or extraite en Parquet, **1 470 728 octets, 134 776 lignes**.

## Conseils de l'INSEE à respecter (documentation citée)

- **Petits effectifs** : pour l'INSEE, un effectif supérieur à 500 se lit en confiance, un effectif inférieur à 200
  avec précaution (il peut ne pas être significatif), et l'on ne compare pas de petits territoires entre eux (page des
  bases détaillées 2023, <https://www.insee.fr/fr/statistiques/9006414>).
- **Fichiers détail** : même règle, et l'INSEE recommande de ne pas utiliser l'exploitation complémentaire pour une zone
  de moins de 2 000 habitants (<https://www.insee.fr/fr/information/2383290>). Les effectifs se calculent avec le poids de
  l'individu (`IPONDI`), en gardant toutes ses décimales. La Côte-d'Or compte **669
  communes de moins de 2 000 habitants d'un an ou plus, sur 698** (lu dans A), et **5 communes d'au moins 10 000** : les
  fichiers B et C ne peuvent pas se lire commune par commune pour les petites communes.
- **Exploitation principale** : les communes de moins de 10 000 habitants sont enquêtées en entier, sans imprécision liée
  au sondage (Conseils d'utilisation, synthèse, juin 2026, <https://www.insee.fr/fr/information/2383177>). Ce qui vaut pour A,
  pas pour B ni C.
- **Comparer deux recensements** : l'INSEE recommande d'attendre au moins 5 ans entre deux millésimes, et 6 ans pour
  les millésimes 2019 à 2023, à cause du report de l'enquête annuelle 2021
  (<https://www.insee.fr/fr/statistiques/fichier/2383177/fiche-evol_quinquennales_2021-12.pdf>). 2023 et 2017 sont à 6 ans.
- **Millésime 2012** : la page de la base des flux (B) dit les données 2011 et 2012 imputées, à prendre avec précaution ;
  la fiche sur les migrations résidentielles (mai 2018) date la diffusion complète du millésime 2013
  (<https://www.insee.fr/fr/statistiques/fichier/2383177/fiche-migrations.pdf>). Aucun de ces textes ne nomme le fichier A :
  l'avertissement vaut pour lui par rapprochement, sans qu'il soit écrit pour lui.
- **Vocabulaire** : le recensement compte des **personnes** dont la résidence a changé, pas des déménagements ; les
  départs à l'étranger ne sont pas connus, donc aucun solde migratoire avec l'étranger ne se calcule (même fiche, § 1.2.2).
  Les enfants de moins d'un an sont hors champ.

## Profil constaté (tranche Côte-d'Or)

### A. `DS_RP_MIGRES_PRINC`

- Colonnes : `GEO`, `GEO_OBJECT`, `AGE`, `PREV_RES_AREA`, `RP_MEASURE`, `FREQ`, `OBS_STATUS`, `TIME_PERIOD`, `OBS_VALUE`.
- Tranche Côte-d'Or (communes) : **35 598 lignes, 698 communes, 3 périodes (2012, 2017, 2023)**, 11 866 lignes par période.
  `OBS_STATUS = A` pour toutes, **aucune valeur vide ni secrète**. 14 010 zéros. 15 881 valeurs ont des décimales (poids).
- `PREV_RES_AREA` : `11` même logement, `12` autre logement de la commune, `20_30` autre commune (au sens large, étranger
  compris), `21` autre commune du département, `22` autre département de la région, `23` hors de la région en
  métropole, `24` dans un DOM, `25T32` « Hors métropole ou DOM », `_T` total. Vérifié sur les 698 communes : `_T` =
  `11` + `12` + `20_30` et `20_30` = `21` + `22` + `23` + `24` + `25T32` (écart d'arrondi seulement, 2e-5).
- `AGE` : `Y_GE1` (1 an ou plus), `Y1T14`, `Y15T24`, `Y25T54`, `Y_GE55`. **L'origine détaillée (21 à 25T32) n'existe que
  pour `Y_GE1` ; l'âge n'existe que pour `12` et `20_30`.** Une tranche « 65 ans ou plus » n'existe pas ici.
- La somme des communes égale le département pour chaque modalité (2023, 1 an ou plus).
- **Attention au niveau supra-communal** : pour un département ou une intercommunalité, `20_30` et `21` comptent aussi
  les déplacements entre communes de la zone, qui ne sont pas des arrivées dans la zone. Pour ces zones, les arrivées
  de l'extérieur viennent de B.

| 2023, personnes de 1 an ou plus | Dijon | Montbard | Côte-d'Or | Dijon Métropole |
|---|---:|---:|---:|---:|
| Total | 160 421,1 | 4 613,7 | 535 393,4 | 258 878,7 |
| Même logement | 132 567,0 | 4 176,1 | 475 248,1 | 221 307,9 |
| Autre logement de la même commune | 13 927,4 | 181,0 | 21 481,3 | 16 110,3 |
| Autre commune (étranger compris) | 13 926,8 | 256,6 | 38 664,1 | 21 460,6 |
| dont autre commune du département | 3 795,3 | 130,3 | 20 416,9 | 8 740,2 |
| dont autre département de la région | 3 656,5 | 47,3 | 6 314,6 | 4 438,6 |
| dont hors région, en métropole | 4 922,7 | 61,0 | 9 420,2 | 6 451,5 |
| dont hors région, dans un DOM | 143,2 | 0,0 | 248,0 | 188,2 |
| dont hors métropole ou DOM | 1 409,1 | 17,9 | 2 264,4 | 1 642,2 |

Arrivés d'une autre commune (`20_30`, 2023), par âge : Dijon 15-24 ans 7 045,1, 25-54 ans 4 786,8, 55 ans ou plus 1 067,7, 1-14
ans 1 027,2 ; Montbard 53,6, 112,5, 46,2 et 44,2. En 2017 et 2012, mêmes modalités, lues dans le fichier.

### B. Base des flux 2023

- Colonnes : `CODGEO`, `LIBGEO`, `DCRAN`, `L_DCRAN`, `NBFLUX_C23_POP01P` ; 442 259 lignes nationales, aucune valeur vide ;
  `DCRAN = 99999` est l'étranger (pays non donné). La ligne `CODGEO = DCRAN` compte les personnes restées dans la commune.
- Tranche Côte-d'Or : **6 372 lignes**, dont 698 lignes de personnes restées (une par commune), 1 664 flux entre deux
  communes du département, 2 148 flux venus d'un autre département, 52 venus de l'étranger et 1 810 départs du 21 vers
  ailleurs ; 698 communes de résidence. **4 354 des 5 674 flux entre deux communes différentes
  concernent moins de 10 personnes** (22 moins d'une) : un flux commune à commune ne se publie pas, seules des
  **zones** s'additionnent.
- Dijon : 146 982,7 restés ; 13 502,4 arrivés d'une autre commune (dont 1 509,5 de la même intercommunalité, 2 106,1 du
  reste de la Côte-d'Or, 8 562,8 d'ailleurs en France, 1 324,0 de l'étranger) ; 12 113,4 partis vers une autre commune de
  France. Montbard : 268,3 arrivés (31,6 de la même intercommunalité, 131,4 du
  reste de la Côte-d'Or, 89,5 d'ailleurs en France, 15,8 de l'étranger), 258,2 partis.
- Dijon Métropole (23 communes) : 15 683,1 arrivés de l'extérieur (étranger compris), 12 842,3 partis vers l'extérieur,
  5 103,4 déménagements entre ses communes.
- Côte-d'Or : 17 903,4 arrivés de hors du département (dont 2 233,3 de l'étranger), 14 267,6 partis vers un autre
  département de France, 19 907,7 déménagements entre communes du département.
- **Le résultat diffère un peu de A** (Dijon 13 502,4 en B, 13 926,8 en A) : exploitation complémentaire contre principale.

### C. Fichier détail MIGCOM 2023 (décrit, non retenu)

- 33 colonnes, dont `COMMUNE`, `DCRAN`, `IRAN`, `AGEREVQ`, `IPONDI` ; `AGEREVQ` par tranches de 5 ans jusqu'à 120 ; `IRAN` de 0 à 9
  (0 « Commune ou arrondissement de rattachement », 1 même logement, 2 autre logement même commune, 3 autre commune du
  département, 4 autre département de la région, 5 hors région en métropole, 6 DOM, 7 TOM-COM, 8 étranger UE, 9
  étranger hors UE) ; poids `IPONDI` dans la tranche 21 : de 0,445 à 17,0, moyenne 4,1 (une ligne vaut environ quatre
  personnes), somme 535 677,3 ; aucun champ vide dans la tranche.
- **La base des flux (B) égale la somme pondérée du fichier détail**, aux chiffres comparés (Dijon 13 502,4 ; Côte-d'Or
  17 903,4 arrivés de hors du département ; 14 267,6 partis ; 19 907,7 internes) : C n'apporte que l'âge, à ce
  prix-là (petits effectifs).
- Dans le fichier détail, **410 des 456 communes de Côte-d'Or qui ont au moins un arrivant ont moins de 20 lignes
  d'arrivants**, 1 seule en a 500 ou plus. En personnes pondérées, 10 communes
  seulement dépassent 500 arrivés d'une autre commune, 16 sont entre 200 et 499, 430 au-dessous de 200 (bornes citées par
  l'INSEE, pas un seuil du service).
- Exemple d'âge, Dijon, arrivés d'ailleurs en France (poids, 2023) : 0-14 ans 465,7, 15-19 ans 2 512,0, 20-29 ans 3 698,4, 30-59 ans
  1 503,7, 60-74 ans 262,9, 75 ans ou plus 120,1. Montbard : 17 lignes, 89,5 personnes pondérées.

### Ce qu'elle ajoute aux sources chargées

S025 donne le solde migratoire **apparent** entre deux recensements (population moins solde naturel) : elle dit combien la
population a varié, pas d'où viennent les habitants. S368 ajoute **d'où viennent ceux qui sont arrivés** (même commune, autre
commune du département, autre département de la région, ailleurs, étranger), l'âge des arrivants (quatre tranches),
et, avec B, la part qui vient de la même intercommunalité et les **départs vers une autre commune de France**. Elle ne dit
pas les départs à l'étranger.

## Contrats proposés

```yaml
  # Lieu de résidence un an avant, recensement 2023 (demande de T du 20 novembre, priorité 1, question « La population
  # évolue-t-elle ? »). Source proposée par le prototype, à valider par T. Fichier lu le 21 novembre 2026 : 35 598 lignes
  # pour la Côte-d'Or (698 communes, 2012, 2017, 2023), aucune valeur vide ni secrète, somme des communes égale au
  # département. L'origine détaillée n'existe que pour l'ensemble des 1 an ou plus, l'âge que pour les deux premières
  # modalités de résidence antérieure.
  - id: S368
    nom: Recensement de la population 2023, migrations résidentielles (principaux indicateurs)
    producteur: INSEE
    licence: Licence Ouverte 2.0
    acquisition:
      mode: melodi
      jeu: DS_RP_MIGRES_PRINC
    geographie: COG au 1er janvier 2026
    exploitation: principale
    precision: Population de 1 an ou plus selon la résidence au 1er janvier de l'année précédente ; personnes, pas
      déménagements ; les départs à l'étranger ne sont pas connus ; communes de moins de 10 000 habitants recensées en
      entier, échantillon d'environ 40 % au-delà ; millésimes 2012, 2017 et 2023 (2012 imputé, prudence) ; valeurs
      pondérées avec décimales ; au département et à l'intercommunalité, les codes 20_30 et 21 comptent aussi les
      déplacements internes à la zone
    donnees_personnelles: aucune (effectifs agrégés)
    verifie_le: 2026-11-21
    mesures:
      population_1_an_et_plus: {filtres: {RP_MEASURE: POP, AGE: Y_GE1, PREV_RES_AREA: _T}}
      meme_logement: {filtres: {RP_MEASURE: POP, AGE: Y_GE1, PREV_RES_AREA: "11"}}
      autre_logement_meme_commune: {filtres: {RP_MEASURE: POP, AGE: Y_GE1, PREV_RES_AREA: "12"}}
      autre_commune: {filtres: {RP_MEASURE: POP, AGE: Y_GE1, PREV_RES_AREA: "20_30"}}
      autre_commune_departement: {filtres: {RP_MEASURE: POP, AGE: Y_GE1, PREV_RES_AREA: "21"}}
      autre_departement_region: {filtres: {RP_MEASURE: POP, AGE: Y_GE1, PREV_RES_AREA: "22"}}
      hors_region_metropole: {filtres: {RP_MEASURE: POP, AGE: Y_GE1, PREV_RES_AREA: "23"}}
      hors_region_dom: {filtres: {RP_MEASURE: POP, AGE: Y_GE1, PREV_RES_AREA: "24"}}
      hors_metropole_ou_dom: {filtres: {RP_MEASURE: POP, AGE: Y_GE1, PREV_RES_AREA: "25T32"}}

  # Second contrat, identifiant à attribuer par le projet (aucun code n'est réservé ici) : les zones d'origine et de
  # destination, sur le modèle de S314 (flux domicile-travail).
  - id: "à attribuer"
    nom: Migrations résidentielles, flux entre communes (recensement 2023)
    producteur: INSEE
    licence: Licence Ouverte 2.0
    acquisition:
      mode: url
      page: https://www.insee.fr/fr/statistiques/8998241
      url: https://www.insee.fr/fr/statistiques/fichier/8998241/base-flux-mobilite-residentielle-2023_csv.zip
      format: zip
    geographie: COG au 1er janvier 2026 (arrondissements municipaux pour Paris, Lyon et Marseille)
    exploitation: complementaire
    precision: Effectifs pondérés de l'exploitation complémentaire, champ des personnes de 1 an ou plus ; l'INSEE
      déconseille l'usage des données issues de l'exploitation complémentaire pour les zones de moins de 2 000 habitants
      et la lecture des effectifs inférieurs à 200 ; flux commune à commune presque tous inférieurs à 10 personnes,
      seules les zones s'additionnent ; 99999 est l'étranger, sans pays ; les départs à l'étranger ne sont pas connus
    donnees_personnelles: aucune (effectifs agrégés)
    verifie_le: 2026-11-21
    lecture:
      membre: "\\.csv$"
      options: {delim: ";"}
    colonnes:
      residence: {nom: CODGEO}
      residence_anterieure: {nom: DCRAN}
      personnes: {nom: NBFLUX_C23_POP01P}
```

Le fichier A est une seule table (`charger_seulement` n'est pas nécessaire pour la taille, 117 Mo de CSV ; il faut garder
`GEO_OBJECT` = COM, EPCI, DEP et FRANCE, car la vue lit aussi le pays).

## Vues proposées (règle : un visuel par usage)

| Panneau | Contenu | Visuel |
|---|---|---|
| Page du thème, Démographie | où vivaient les habitants un an plus tôt (A, dernière période) : même logement, autre logement de la commune, autre commune du département, autre département de la région, hors région, étranger | répartition (parts), catégories dans l'ordre de la nomenclature, comparée à la Côte-d'Or |
| Page du thème, Démographie | d'où viennent et où partent les habitants, par zones emboîtées (même commune, intercommunalité, département, ailleurs en France, étranger) | répartition, comme la vue des actifs S314 ; jamais une liste de communes |
| Page du thème | arrivés d'une autre commune par âge (4 tranches de A), avec la Côte-d'Or en référence | répartition ; **pas d'âge au-delà de 55 ans ou plus** dans A |
| Carte, « L'essentiel » de « La population évolue-t-elle ? » | au plus un graphique compact : la part des habitants arrivés d'une autre commune dans l'année, ou rien si le solde naturel annuel (S367) l'occupe | écarts ou aucun |
| Carte, couches | **aucune** (effectifs trop petits à la commune, valeurs pondérées) | - |
| Analyse | série « arrivees-d-une-autre-commune », 2017 et 2023 (2012 selon décision), sans aplat | série de l'axe du temps |

Pour le **département et les intercommunalités**, les arrivées et départs de l'extérieur viennent de B. Pour la
**commune**, A suffit ; B n'y est pas lu au-dessous de 2 000 habitants.

Phrases construites par modèle (RG30, sans date en dur) :

- `{n} habitants de {nom} vivaient un an plus tôt dans une autre commune ({part} de la population d'un an ou plus).`
- `Parmi ceux qui ont changé de commune, {n_dep} étaient déjà dans le département et {n_hors} venaient d'ailleurs.`
- `Parmi eux, {n_epci} venaient d'une autre commune de {epci}.` (seulement avec B, zone d'au moins 2 000 habitants)
- `{n_age} d'entre eux avaient {tranche}.` (quatre tranches)
- Le mot « arrivés » reste « personnes qui habitaient ailleurs un an plus tôt », pas « déménagements ».

## À faire décider par T

1. **Un ou deux contrats** : A seul, ou A avec B pour « même intercommunalité », départs et arrivées des zones.
2. **Petits effectifs** : le service a déjà `rp_prudence` (200), `rp_confiance` (500) et `rp_complementaire_min_habitants`
   (2 000), qui reprennent les conseils de l'INSEE ; confirmer qu'ils s'appliquent à A et B, et à quelle maille B
   cesse d'être montré. **Aucun seuil nouveau n'est proposé.**
3. **2012** : montrer, ou non, une période imputée par l'INSEE (seules 2017 et 2023, à 6 ans d'intervalle, sont
   recommandées pour comparer).
4. **Âge des arrivants** : se contenter des 4 tranches de A, ou charger le jeu détaillé `DS_RP_TD_MIGRES_PRINC`
   (« MIG1 », 157 059 417 octets à l'archive, 8 modalités d'âge dont 55-64, 65-79 et 80 ans ou plus, non téléchargé : codes
   lus dans l'API Melodi) pour dire les personnes âgées.
5. **Le mot de la phrase** : « arrivés » ou « habitaient ailleurs un an plus tôt ».

## Ce qui manque ou bloque

- Aucune adresse « tout le département » trouvée : les fichiers nationaux sont petits (A 14,7 Mo, B 6,5 Mo), donc sans
  conséquence ; le filtrage se fait à la lecture.
- Dans A, pas de « même intercommunalité » (c'est ce qu'ajoute B), pas d'âge au-delà de 55 ans ou plus.
- `MIG1` non téléchargé ; le fichier C est téléchargé et lu, mais je ne propose pas de le charger (petits effectifs).
- Aucun blocage d'accès constaté. Les pages de l'INSEE et l'API Melodi ont répondu.
