# S363 : fiscalité locale votée (DGFiP, REI), préparation ; forme A intégrée

**La forme A est intégrée depuis le 26 novembre 2026** (décision 57 d'`ATTENTES.md`), avec les composantes du taux global
en plus des colonnes du bloc ci-dessous (syndicats, taxe spéciale d'équipement, taxe additionnelle) : leur somme redonne le
taux global publié, à 0,01 près, sur les 3 490 lignes. Les formes B et C et la CFE ne le sont pas.

Question servie : « La collectivité dégage-t-elle de l'épargne, et combien de temps lui faudrait-il pour rembourser sa
dette ? » (thème Institutions, sous-thème des finances ; piste « Les marges de fiscalité » de la note des sources).

Fichiers lus le 21 novembre 2026, adresses retenues retéléchargées et chiffres recalculés le 25 novembre 2026. Proposition
du prototype, à valider par T. Chaque chiffre vient du fichier lu ou du document cité ; un calcul est signalé comme tel.

**En bref.** Trouvée à la commune. Les **taux votés** sont prêts (DGFiP, Licence Ouverte 2.0, 357 605 octets pour la
Côte-d'Or, 2021 à 2025). Les **bases et produits** existent à la commune, mais soit dans un export léger **sans licence
affichée** (OFGL), soit dans un fichier national sous licence claire et de format lourd (REI). **Pas de doublon** : S210
est l'impôt sur le revenu, S353 les balances par fonction, S151 quatre agrégats de comptes (dépenses, recettes, épargne
brute, dette), aucune source du projet ne porte un taux ou une base d'impôt local.

## La source : trois portes sur la même donnée

| | A. Taux votés (DGFiP) | B. Base simplifiée (OFGL) | C. REI (DGFiP) |
|---|---|---|---|
| Contenu | taux votés et taux globaux : taxe foncière bâtie et non bâtie, taxe d'habitation, TEOM, GEMAPI ; CFE dans le jeu jumeau « professionnels » | base, taux, produit, marque de secret : foncier bâti, foncier non bâti, CFE, TEOM. **Pas de taxe d'habitation** | tout : bases, taux, produits, résidences secondaires, CFE, coefficient correcteur (plus de 1 000 colonnes) |
| Années | 2021 à 2025 | 2012 à 2025 | 1982 à 2025 |
| Maille | commune | commune | commune (34 907 lignes en 2025) |
| Licence affichée | Licence Ouverte v2.0 (Etalab) | **aucune** (champ vide dans les métadonnées) | Licence Ouverte v2.0 |
| Mise à jour affichée | 21 mai 2026, annuelle | 6 octobre 2026 | zip 2025 du 21 août 2026, annuelle |
| Export Côte-d'Or | oui, 357 605 octets | oui, 6 628 945 octets | **non** : fichier national, zip de 18 486 782 octets, CSV de 111 842 856 octets |
| Code commune | `insee_com`, prêt | `idcom`, prêt | `DEP` et `COM` séparés, à assembler |

Pages : A https://data.economie.gouv.fr/explore/dataset/fiscalite-locale-des-particuliers/ et
https://data.economie.gouv.fr/explore/dataset/fiscalite-locale-des-entreprises/ ;
B https://data.ofgl.fr/explore/dataset/base-fiscale-simplifiee/ ;
C https://www.data.gouv.fr/datasets/impots-locaux-fichier-de-recensement-des-elements-dimposition-a-la-fiscalite-directe-locale-rei-4
(id `6657c57abbefc8869c7c6364`). Licences et dates lues dans les métadonnées de l'API de chaque portail ; les pages
elles-mêmes n'ont pas été ouvertes dans un navigateur.

Sur le portail OFGL, l'absence de licence n'est pas générale : le jeu des comptes (S151) affiche bien la Licence Ouverte
v2.0, la base fiscale n'affiche rien. Les conditions du portail disent que chaque jeu a sa propre licence
(https://data.ofgl.fr/terms/terms-and-conditions/).

### Adresses testées

A, particuliers (357 605 octets, 3 490 lignes, UTF-8, `;`, sha256 `be8bc780c93eff58418dcaad245410080910c08fef6caaa26dbafab2a2fed379`) :

```
https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/fiscalite-locale-des-particuliers/exports/csv?where=dep%3D%2221%22&select=exercice%2Cinsee_com%2Clibcom%2Csirepci%2Coptepci%2Cb12vote%2Cb32vote%2Ce12vote%2Ce32vote%2Ch12vote%2Ch32vote%2Ctaux_plein_teom%2Ctaux_global_tfb%2Ctaux_global_tfnb%2Ctaux_global_th%2Ce52ggemapi%2Cind_majothrs%2Cthsurtaxrstau&order_by=exercice%2Cinsee_com&delimiter=%3B
```

A, professionnels, pour la CFE (199 352 octets, 3 490 lignes, sha256 `5fa4b420d7cacc6a91eb3b9255f6a06e0b202103551533f26ded4ebd25d92368`) :

```
https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/fiscalite-locale-des-entreprises/exports/csv?where=dep%3D%2221%22&select=exercice%2Cinsee_com%2Csirepci%2Cp12vote%2Cp32_2uvote%2Cp32_1vote%2Ctaux_global_cfe_hz%2Ctaux_global_tfb%2Ctaux_global_tfnb%2Ctaux_plein_teom&order_by=exercice%2Cinsee_com&delimiter=%3B
```

B (6 628 945 octets, 77 227 lignes, sha256 `901a8d4d89995bdb93688d5d0150bb8c705642bd1488d56d19c82117e73d86ca`) :

```
https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/base-fiscale-simplifiee/exports/csv?where=dep_code%3D%2221%22&select=exer%2Cinsee_n%2Cidcom%2Cnom%2Coptepci%2Cepci_code%2Cdispositif_fiscal%2Cdestinataire%2Cbase%2Ctaux_net%2Ctaux_vote%2Cproduit%2Csecret_statistique&delimiter=%3B&order_by=exer%2Cidcom%2Cdispositif_fiscal%2Cdestinataire
```

C, 2025 (sha256 du zip `8bd3745d2851ea1da6d3b9f4ee5a9f5c3b8aa87523785c9f69ee69b6606ced2c` ; notice, descriptif et données) :

```
https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/impots-locaux-fichier-de-recensement-des-elements-dimposition-a-la-fiscalite-dir/attachments/rei_2025_fichier_notice_tracezip
```

## Profil constaté, Côte-d'Or

### A. Taux votés, 2021 à 2025

- 698 communes par exercice, 3 490 lignes, aucun doublon (exercice, commune), 19 intercommunalités. Régimes : 15
  intercommunalités à fiscalité professionnelle unique en 2021 puis 16, une additionnelle, 3 « de zone » puis 2.
- Vides : `taux_plein_teom` 1 614 (314 en 2021, 325 par an ensuite) ; `thsurtaxrstau` 3 488. Aucun autre taux vide. La page
  du producteur dit qu'un taux de TEOM non renseigné peut tenir à la redevance (REOM) : **jamais un zéro**.
- Zéros : taux communal d'habitation à 0,0 pour cinq communes en 2021 (21178, 21183, 21272, 21452, 21623), jamais ensuite ;
  taux intercommunal de foncier bâti à 0,0 pour 70 lignes ; taux communal de CFE à 0,0 pour les communes d'intercommunalité
  à fiscalité professionnelle unique (c'est l'intercommunalité qui la vote). Aucun taux communal de foncier bâti n'est nul.
- Majoration de la taxe d'habitation sur les résidences secondaires : une commune, Levernois (21347), 5,0 en 2024 et 2025.
- **Contrôle** : taux communaux votés (bâti, non bâti, habitation) identiques à ceux du REI pour les 698 communes en 2023,
  2024 et 2025.
- Unité : pourcentage écrit `50.28`.

| Taux votés (%) | Dijon (21231) | Montbard (21425) |
|---|---|---|
| Foncier bâti, commune | 50,28 de 2021 à 2025 | 44,73 de 2021 à 2025 |
| Foncier bâti, intercommunalité | 0,612 en 2021, 1,41 ensuite | 2,20 ; 2,20 ; 2,31 ; 2,43 ; 2,43 |
| Foncier non bâti, commune | 92,79 chaque année | 80,87 chaque année |
| Habitation (rés. secondaires), commune | 23,89 chaque année | 23,69 chaque année |
| Habitation, intercommunalité | 9,17 chaque année | 1,90 ; 1,90 ; 2,00 ; 2,10 ; 2,10 |
| GEMAPI sur le bâti | 0,0 chaque année | 0,0 jusqu'en 2023, 0,418 puis 0,419 |
| CFE, intercommunalité | 27,04 chaque année | 24,75 chaque année |
| TEOM (taux plein) | 6,4 chaque année | non renseigné |
| Taux global foncier bâti | 51,28 ; 52,08 ; 52,06 ; 52,05 ; 52,05 | 46,93 ; 46,93 ; 47,04 ; 47,58 ; 47,58 |

Dijon Métropole (242100410, 23 communes) : un seul taux voté par taxe et par an dans les 23 communes, foncier bâti 0,612
(2021) puis 1,41 ; non bâti 4,95 ; habitation 9,17 ; CFE 27,04.

### B. Bases, taux et produits (OFGL), 2012 à 2025

- 77 227 lignes en long (une par exercice, commune, taxe, destinataire). Codes de l'année (`idcom`) : 706 de 2012 à 2016,
  705, 704, 703, puis 698 depuis 2020. Code 2025 (`insee_n`) : 698 partout, donc **402 doublons** entre 2012 et 2019
  (communes regroupées) : additionner les bases et les produits, **jamais les taux**.
- Destinataires du foncier bâti : commune, département et intercommunalité jusqu'en 2020 ; commune, intercommunalité et
  « Commune (coco) » (effet du coefficient correcteur, base toujours vide, 698 lignes par an) depuis 2021. GEMAPI
  distinguée depuis 2018.
- `taux_vote` communal vide avant 2019 (prendre `taux_net`), rempli ensuite.
- Secret marqué `sec_stat` : 168 à 305 lignes par an ; 199 en 2025, toutes sur la CFE (92 intercommunalité hors zone, 71
  GEMAPI, 32 commune, 3 zone éolienne, 1 zone d'activité). Aucune sur le foncier bâti ni le non bâti. Le producteur
  signale que la marque peut couvrir une commune non concernée, et qu'il retire les lignes à montant nul.
- **Contrôle** : bases 2025 identiques au REI pour les 698 communes.
- Taux communal de foncier bâti, médiane des communes (calcul du prototype) : 10,83 % en 2020, 32,065 % en 2021, 32,59 % en
  2025 (rupture, voir plus bas).

### C. REI, 2023 à 2025

- 698 communes par an, 19 intercommunalités ; 1 104 colonnes (2023), 1 101 (2024), 1 043 (2025). Encodage latin-1, `;`, fins
  de ligne CRLF, colonnes à code (`E11`, `E12VOTE`…). **Pas de colonne d'année.**
- 2020 à 2022 : classeurs xlsx à libellés longs (codes de département encodés `_x0032_1` en 2020), donc non repris.
- Taux voté de l'intercommunalité (`E32VOTE`) : unique dans chaque intercommunalité pour les trois années.

| 2025 (REI) | Dijon | Montbard |
|---|---|---|
| Base nette foncier bâti, commune (`E11`) | 260 326 952 € | 9 332 063 € |
| Produit foncier bâti, commune (`E13`) | 130 952 531 € | 4 175 184 € |
| Base foncier bâti, intercommunalité (`E31`) | 261 418 523 € | 9 456 101 € |
| Produit foncier bâti, intercommunalité (`E33`) | 3 686 108 € | 229 680 € |
| Base foncier non bâti, commune (`B11`) | 397 272 € | 63 046 € |
| Base habitation résidences secondaires (`H11THS`) | 10 511 409 € | 406 001 € |
| Nombre de locaux (`J13`) | 5 884 | 190 |
| Base CFE, intercommunalité (`P31_2`) | 61 904 521 € | 4 015 597 € |
| Produit CFE, intercommunalité (`P33_2`) | 16 735 618 € | 992 469 € |
| Coefficient correcteur (`COCO`) et effet (`EFFCOCO`) | 1,029994 ; +4 011 620 € | 0,881679 ; −609 865 € |

Base communale de foncier bâti : Dijon 243 875 844 € (2023), 253 688 918 € (2024) ; Montbard 8 833 776 €, 9 169 567 €.

**Produit d'un point** (calcul : base × 1 %) : 2 603 270 € à Dijon, 93 321 € à Montbard en 2025. Le produit publié diffère
un peu du calcul base × taux (Dijon 130 892 391 € contre 130 952 531 € publiés ; Montbard 4 174 232 € contre 4 175 184 €) ;
cause non dite par la notice.

**Dijon Métropole**, somme des 23 communes : foncier bâti complet (aucune case vide), 443 917 041 € de base et 6 259 091 €
de produit en 2025. **La CFE (1 commune vide) et la taxe d'habitation (7 communes vides en 2025, 5 en 2024, 14 en 2023) ne
s'additionnent pas** : les sommes des cases lues (120 176 780 € de base CFE, 13 501 084 € de base d'habitation) sont des
minorants. Preuve : les critères DGCL 2026 (jeu OFGL `dotations-gfp`, fiche S364) donnent à l'intercommunalité 32 530 588 € de CFE et 1 256 821 € d'habitation, contre
32 505 603 € et 1 238 037 € pour les cases lues ; le foncier bâti, 6 259 091 €, y est identique.

**Secret et cases vides.** La notice (point 5) dit que sont occultées les données portant sur moins de trois ou de onze
articles selon l'impôt, ou dont un article pèse plus de 85 % du total communal ; elle ne dit pas comment la case occultée
est marquée : on constate des cases **vides**. Base d'habitation vide : 672 communes sur 698 en 2023, 240 en 2024, 292 en
2025 (en 2025, le nombre de locaux est aussi vide 160 fois, et compris entre 11 et 28 pour les 132 autres). CFE communale : 98, 81,
82 ; CFE intercommunale : 92, 80, 84. Foncier bâti et non bâti : aucune. **L'ampleur de 2023 n'est pas expliquée** : 2023
n'est pas comparable.

## Ruptures de méthode

1. **2021, part départementale du foncier bâti passée aux communes.** Vu dans le fichier : Dijon, 29,28 % (commune, 2020) +
   21,00 % (département) = 50,28 % (commune, 2021) ; Montbard, 23,73 + 21,00 = 44,73. Le REI 2021 porte une colonne « taux voté
   2020 reconstitué (taux communal 2020 + taux départemental 2020) », égale au taux voté 2021 pour 605 communes sur 698.
   BOFiP (BOI-IF-COLOC-20-20-10, § 10) : règle de plafond particulière en 2021 ajoutant le taux du département. Une série qui
   traverse 2021 montre donc un transfert, pas une hausse votée ; les bases changent aussi (Montbard : 9 943 004 € en 2020,
   8 072 893 € en 2021). La FAQ officielle du coefficient correcteur n'a pas pu être relue (adresse en erreur 404 le 25 novembre).
2. **Taxe d'habitation** : depuis 2023 le REI ne porte plus que les résidences secondaires et les logements vacants (notice
   2023, point 4.1). Base des résidences secondaires de Dijon 29 138 138 € (2023), 20 222 456 € (2024), 10 511 409 € (2025) ;
   locaux 17 449, 10 432, 5 884. La notice 2025 (point 4.1) ajoute une compensation liée au « recentrage » de la taxe sur les seuls
   locaux à usage d'habitation (article 110 de la loi de finances pour 2025) ; elle **n'explique pas** la baisse : à montrer, pas
   à commenter.
3. **Plafonds légaux** : 2,5 fois le plus élevé du taux moyen départemental ou national de l'année précédente (foncier et
   habitation secondaire), 2 fois le taux moyen national (CFE), diminué des taux de l'intercommunalité (BOFiP, § 20, 70, 80, 100).
   La DGFiP publie chaque année les moyennes **nationales** en PDF ; lue, la fiche de février 2024
   (https://www.ardennes.gouv.fr/contenu/telechargement/11627/83625/file/Fiche%20sur%20les%20%C3%A9l%C3%A9ments%20de%20r%C3%A9f%C3%A9rence%20nationaux%20de%20fiscalit%C3%A9%20directe%20locale%202023%20pour%20l%E2%80%99ann%C3%A9e%202024.pdf) :
   39,42 % de moyenne nationale pour le bâti, plafond 98,55 %. Les moyennes **départementales** n'ont pas été trouvées en données
   ouvertes : le plafond d'une commune n'est pas calculable aujourd'hui.
4. **Fusion de communes** : données agrégées et taux moyens constatés quand les taux convergent (notice du REI 2025) ; le taux
   affiché peut différer de l'avis d'imposition.

## Contrat proposé

Bloc prêt (A, taux votés) ; famille de provenance proposée : `administratif` (celle de S151, S209, S210, S353).

```yaml
  # Taux votés de la fiscalité directe locale (note des sources, piste « Les marges de fiscalité »). Source proposée par
  # le prototype, à valider par T. Constat du 25 novembre 2026 : 3 490 lignes pour la Côte-d'Or (698 communes, 2021 à
  # 2025), taux communaux identiques au REI de la DGFiP en 2023, 2024 et 2025. Aucune base ni produit dans ce jeu.
  - id: S363
    nom: Taux votés de la fiscalité directe locale (taxes foncières, taxe d'habitation, TEOM), par commune
    producteur: Direction générale des Finances publiques (DGFiP)
    licence: Licence Ouverte 2.0
    acquisition:
      mode: url
      # Export du portail de données de la DGFiP réduit au département et aux colonnes utiles, trié (donc reproductible).
      page: https://data.economie.gouv.fr/explore/dataset/fiscalite-locale-des-particuliers/
      url: "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/fiscalite-locale-des-particuliers/exports/csv?where=dep%3D%2221%22&select=exercice%2Cinsee_com%2Clibcom%2Csirepci%2Coptepci%2Cb12vote%2Cb32vote%2Ce12vote%2Ce32vote%2Ch12vote%2Ch32vote%2Ctaux_plein_teom%2Ctaux_global_tfb%2Ctaux_global_tfnb%2Ctaux_global_th%2Ce52ggemapi%2Cind_majothrs%2Cthsurtaxrstau&order_by=exercice%2Cinsee_com&delimiter=%3B"
      fichier: dgfip_taux_fiscalite_particuliers.csv
    geographie: communes au code officiel de l'exercice, rattachées au code officiel de l'année par la table de passage ;
      intercommunalité par son SIREN
    precision: Taux votés en pourcentage, sans base ni produit ; taux global = commune, intercommunalité, syndicats, taxe
      spéciale d'équipement et GEMAPI, hors chambres consulaires ; taux de TEOM vide = non renseigné, redevance possible,
      jamais un zéro ; après une fusion de communes, taux moyen pendant la convergence ; série de 2021, année où la part
      départementale du foncier bâti est devenue communale
    donnees_personnelles: aucune (taux votés par des collectivités)
    verifie_le: 2026-11-25
    lecture:
      options: {delim: ";"}
    colonnes:
      exercice: {nom: exercice}
      code_commune: {nom: insee_com}
      siren_epci: {nom: sirepci}
      regime_fiscal: {nom: optepci}
      taux_foncier_bati_commune: {nom: e12vote}
      taux_foncier_bati_epci: {nom: e32vote}
      taux_foncier_non_bati_commune: {nom: b12vote}
      taux_foncier_non_bati_epci: {nom: b32vote}
      taux_habitation_commune: {nom: h12vote}
      taux_habitation_epci: {nom: h32vote}
      taux_global_foncier_bati: {nom: taux_global_tfb}
      taux_gemapi_foncier_bati: {nom: e52ggemapi}
      taux_teom: {nom: taux_plein_teom}
      taux_majoration_residences_secondaires: {nom: thsurtaxrstau}
```

Bloc jumeau (CFE, même producteur et même licence ; identifiant à attribuer) :

```yaml
  - id: S_A_ATTRIBUER
    nom: Taux votés de la cotisation foncière des entreprises, par commune et intercommunalité
    producteur: Direction générale des Finances publiques (DGFiP)
    licence: Licence Ouverte 2.0
    acquisition:
      mode: url
      page: https://data.economie.gouv.fr/explore/dataset/fiscalite-locale-des-entreprises/
      url: "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/fiscalite-locale-des-entreprises/exports/csv?where=dep%3D%2221%22&select=exercice%2Cinsee_com%2Csirepci%2Cp12vote%2Cp32_2uvote%2Cp32_1vote%2Ctaux_global_cfe_hz%2Ctaux_global_tfb%2Ctaux_global_tfnb%2Ctaux_plein_teom&order_by=exercice%2Cinsee_com&delimiter=%3B"
      fichier: dgfip_taux_fiscalite_professionnels.csv
    geographie: communes au code officiel de l'exercice, rattachées au code officiel de l'année par la table de passage
    precision: Taux votés en pourcentage ; la CFE est votée par l'intercommunalité en fiscalité professionnelle unique (taux
      communal à zéro, qui n'est pas un taux nul voté), par la commune et l'intercommunalité en fiscalité additionnelle
    donnees_personnelles: aucune (taux votés par des collectivités)
    verifie_le: 2026-11-25
    lecture:
      options: {delim: ";"}
    colonnes:
      exercice: {nom: exercice}
      code_commune: {nom: insee_com}
      siren_epci: {nom: sirepci}
      taux_cfe_commune: {nom: p12vote}
      taux_cfe_epci_unique: {nom: p32_2uvote}
      taux_cfe_epci_additionnelle: {nom: p32_1vote}
      taux_global_cfe: {nom: taux_global_cfe_hz}
```

Bloc B (bases et produits, **à n'ouvrir qu'après la décision de T sur la licence** ; identifiant à attribuer) :

```yaml
  - id: S_A_ATTRIBUER
    nom: Bases, taux et produits de la fiscalité directe locale, par commune (base simplifiée)
    producteur: OFGL, DGCL, DGFiP
    licence: non affichée par le producteur (à confirmer)
    acquisition:
      mode: url
      page: https://data.ofgl.fr/explore/dataset/base-fiscale-simplifiee/
      url: "https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/base-fiscale-simplifiee/exports/csv?where=dep_code%3D%2221%22&select=exer%2Cinsee_n%2Cidcom%2Cnom%2Coptepci%2Cepci_code%2Cdispositif_fiscal%2Cdestinataire%2Cbase%2Ctaux_net%2Ctaux_vote%2Cproduit%2Csecret_statistique&delimiter=%3B&order_by=exer%2Cidcom%2Cdispositif_fiscal%2Cdestinataire"
      fichier: ofgl_base_fiscale_simplifiee.csv
    geographie: communes au code officiel de l'exercice (idcom), rattachées au code officiel de l'année par la table de passage
    precision: Construite par l'OFGL depuis le REI de la DGFiP ; sans taxe d'habitation ; lignes à montant nul retirées par le
      producteur ; secret marqué sec_stat, qui peut aussi couvrir une commune non concernée ; taux communal à lire dans
      taux_net avant 2019 ; part départementale du foncier bâti transférée aux communes en 2021
    donnees_personnelles: aucune (montants agrégés par commune)
    verifie_le: 2026-11-25
    lecture:
      options: {delim: ";"}
    colonnes:
      exercice: {nom: exer}
      code_commune: {nom: idcom}
      siren_epci: {nom: epci_code}
      taxe: {nom: dispositif_fiscal}
      destinataire: {nom: destinataire}
      base: {nom: base}
      taux_net: {nom: taux_net}
      taux_vote: {nom: taux_vote}
      produit: {nom: produit}
      secret: {nom: secret_statistique}
```

REI (C) : pas de bloc complet. Il faudrait assembler `DEP` et `COM` et tirer l'année du nom de fichier, ce que la lecture
CSV du prototype ne fait pas aujourd'hui (`code:` n'existe que pour les classeurs), donc **du code**. Lecture qui
conviendrait ensuite : `membre: "^REI_2025\\.csv$"`, `encodage: cp1252`, `options: {delim: ";"}`, `garder` limité aux colonnes
utiles ; une adresse par année.

## Vues proposées

| Place | Vue | Visuel | Porte |
|---|---|---|---|
| « L'essentiel » (un seul graphique compact) | taux voté de foncier bâti, commune et intercommunalité, 2021 à 2025 | petite courbe (une échelle, en %) et phrase | A |
| Page du thème | taux par taxe, dernière année ; taux global et ses parts (commune, intercommunalité, GEMAPI, autres) | tableau et barres comparées, sans classement | A |
| Page du thème | évolution des taux votés, une courbe par taxe (pas de double axe) | courbes, note de 2021 | A |
| Page du thème, si B | base et produit du foncier bâti, deux graphiques en euros (jamais avec les taux) | courbes, trait de rupture en 2021 | B |
| Carte, couche | taux communal de foncier bâti, ou son évolution 2021-2025 | aplat par commune | A |
| Faits | taux voté et évolution, écart au groupe de comparaison | phrase | A |
| Analyse | séries « taux-foncier-bati-commune », « taux-foncier-bati-intercommunalite », « taux-cfe » ; si B, « base-foncier-bati » | axe du temps | A, B |

Phrases de lecture (modèles) :

- « En {annee}, {commune} a voté un taux de taxe foncière sur les propriétés bâties de {taux} %, et {intercommunalite} un taux de {taux_epci} %. »
- « Depuis {annee0}, le taux voté par {commune} est passé de {taux0} % à {taux} %. » ; si inchangé : « Le taux voté par {commune} n'a pas changé depuis {annee0}. »
- « Le taux global, toutes collectivités additionnées, est de {taux_global} % en {annee}. »
- « Un point de taux représente {produit_un_point} € (base {annee} × 1 %, calcul ; le produit réel peut différer). » (B ou C)
- TEOM vide : « Le taux de la taxe d'enlèvement des ordures ménagères n'est pas renseigné ; la collecte peut être financée par une redevance. »
- Secret (B, C) : « Cette donnée est masquée par le producteur (secret statistique). »

## À faire décider par T

1. **Bases et produits** : s'en tenir aux taux (A), demander à l'OFGL la licence de sa base (B), ou coder la lecture du REI (C) ?
2. **Taxes et niveaux montrés** : bâti, habitation secondaire, CFE, TEOM ; faut-il aussi non bâti, GEMAPI, majoration (une commune) ?
3. **Comparaison** : quel groupe pour situer un taux, et seuil éventuel d'écart « notable » (aucun seuil proposé) ?
4. **2021** : commencer la série en 2021 (proposition), ou montrer 2012-2020 avec un trait de rupture ?
5. **Plafonds légaux** : les montrer exige les moyennes départementales, non trouvées ; y renoncer ou les demander à la DGFiP ?
6. **Habitation secondaire** : montrer la baisse 2023-2025 (constat seul) ou l'écarter ; 2023 (672 cases vides) à ne pas reprendre ?
7. **Somme intercommunale** de CFE et d'habitation : afficher « pas encore disponible » plutôt qu'un minorant (proposition) ?

## Ce qui manque ou bloque

- Licence du jeu OFGL non affichée ; aucune autre adresse ouverte et légère pour les bases.
- Taux moyens et plafonds départementaux introuvables en données ouvertes ; l'adresse nationale « ERN » de collectivites-locales.gouv.fr
  (2024 pour 2025) et la FAQ du coefficient correcteur répondent 404 le 25 novembre 2026.
- REI sans année ni code commune d'un seul tenant : code nécessaire. Années 2020 à 2022 en classeurs, non profilées.
- Causes non établies : cases vides de l'habitation en 2023, baisse de sa base, baisse de base du foncier bâti à Montbard en 2021,
  cinq taux d'habitation à zéro en 2021.
- Lu par téléchargement direct (en-tête imposé). Les pages BOFiP et conditions OFGL ont été lues par l'outil de consultation de pages, qui
  n'envoie pas cet en-tête.
