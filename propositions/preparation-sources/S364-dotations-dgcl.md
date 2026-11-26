# S364 : dotations de l'État et critères (DGCL), préparation, rien n'est intégré

Question servie : « La collectivité dégage-t-elle de l'épargne, et combien de temps lui faudrait-il pour rembourser sa
dette ? » (thème Institutions, sous-thème des finances ; piste « La dotation et sa population » de la note des sources).

Fichiers lus le 21 novembre 2026, adresses retenues retéléchargées et chiffres recalculés le 25 novembre 2026. Proposition
du prototype, à valider par T. Chaque chiffre vient du fichier lu ou du document cité ; un calcul est signalé comme tel.

**En bref.** Trouvée à la commune, **2018 à 2026**, par l'OFGL, qui redistribue les fichiers de la DGCL. La tranche
complète de la Côte-d'Or pèse 76 Mo ; l'**export filtré proposé pèse 3 696 331 octets** (16 variables utiles). **Blocage :
aucune licence n'est affichée** sur ce jeu, et le site d'origine de la DGCL n'a pas répondu. **Pas de doublon** : S209 porte
les projets financés par DETR, DSIL, DPV et DSID (investissement), S151 quatre agrégats de comptes ; aucune source du
projet ne porte la DGF ni ses critères.

## La source

| | |
|---|---|
| Producteur | DGCL (champ « publisher » du jeu) ; diffusion OFGL |
| Page | https://data.ofgl.fr/explore/dataset/dotations-communes/information/ (« Dotations des communes - montants et critères ») |
| Origine citée par le jeu | http://www.dotations-dgcl.interieur.gouv.fr/consultation/accueil.php : HTTP 503 le 21 novembre, connexion impossible le 25 |
| Licence | **aucune affichée** (métadonnées vides). Les conditions du portail disent que chaque jeu a sa propre licence (https://data.ofgl.fr/terms/terms-and-conditions/) ; le jeu des comptes (S151), lui, affiche la Licence Ouverte v2.0 |
| Mise à jour affichée | 24 août 2026 |
| Millésimes | 2018 à 2026 ; toutes les variables de la DGCL de 2020 à 2026, nombre réduit en 2018 et 2019 (description du jeu) |
| Taille nationale | 27 117 228 lignes, format long (une ligne par exercice, commune et variable) |
| Autre porte | data.gouv.fr `5e174be4634f414cd8a244f1` (DGCL, 2016 à 2019 seulement, licence non précisée, dernière mise à jour 10 janvier 2020) : écartée |

### Adresse retenue : export filtré (colonnes, département, 16 variables)

```
https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/dotations-communes/exports/csv?where=code_departement%3D%2221%22+AND+variable+IN+%28%22Montant+Dotation+DGF%22%2C+%22Montant+Dotation+forfaitaire%22%2C+%22Montant+Dotation+DSR%22%2C+%22Montant+Dotation+DSU%22%2C+%22Montant+Dotation+DNP%22%2C+%22Population+DGF%22%2C+%22Population+INSEE%22%2C+%22Potentiel+financier+par+hab.%22%2C+%22Effort+fiscal%22%2C+%22Montant+de+l%27%C3%A9cr%C3%AAtement%22%2C+%22Part+dynamique+de+la+population+des+communes%22%2C+%22Dotation+forfaitaire+N-1+apr%C3%A8s+retraitement+CPS%22%2C+%22Attribution+compensant+le+transfert+de+la+part+CPS+aux+EPCI+%C3%A0+FA%22%2C+%22Montant+dotation+biodiversit%C3%A9+et+am%C3%A9nit%C3%A9s+rurales%22%2C+%22Montant+Dotation+Commune+nouvelle%22%2C+%22R%C3%A9sidences+secondaires%22%29&select=exercice%2Ccode_insee%2Csiren_epci%2Cvariable%2Cvaleur&delimiter=%3B&order_by=exercice%2Ccode_insee%2Cvariable
```

- **3 696 331 octets, 66 519 lignes**, UTF-8 (avec marque d'ordre), `;`, décimales à point, trié donc reproductible : deux
  téléchargements successifs identiques, sha256 `f39500c2779ee6de5d186b05e52af8d793db78b6284a3ad098be6b692f69feba`.
- Pour mémoire : même département sans filtre de variables, 76 088 916 octets et 524 623 lignes. Filtre à 14 variables, 3 291 275
  octets. Le filtre porte sur le **libellé exact** de chaque variable, apostrophes et accents compris : un libellé changé par la DGCL
  ferait disparaître la variable sans erreur (à contrôler à l'intégration, voir « Ruptures »).
- Intercommunalités, jeu `dotations-gfp` (même portail, même absence de licence) : 94 049 octets, 890 lignes, sha256
  `9c0a64de8b35c8b7dc9768759a70bcf91ae871e4d9f8102255649a5f44835e0d` :

```
https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/dotations-gfp/exports/csv?where=code_departement%3D%2221%22+AND+variable+IN+%28%22Montant+DGF%22%2C+%22Montant+Dotation+intercommunalit%C3%A9%22%2C+%22Montant+Dotation+de+compensation%22%2C+%22Population+DGF%22%2C+%22CIF%22%29&select=exercice%2Csiren%2Cnom_epci%2Ccategorie%2Cvariable%2Cunite%2Cvaleur&delimiter=%3B&order_by=exercice%2Csiren%2Ccategorie%2Cvariable
```

## Profil constaté, Côte-d'Or

- Colonnes de l'export : `exercice`, `code_insee`, `siren_epci`, `variable`, `valeur` (le jeu complet ajoute commune, `code_insee_cheflieu`,
  strate, `categorie`, `unite`). Aucune case `valeur` vide dans l'export ; dans le jeu complet, 1 381 vides, toutes sur des
  variables de rang de la DSU en 2023. Aucun doublon (exercice, commune, catégorie, variable).
- Communes : 704 en 2018, 700 en 2019, 698 de 2020 à 2026 (codes de l'année, rattachés ensuite par la table de passage) ;
  19 intercommunalités. Variables dans le jeu complet : 39 en 2018 et 2019, 153 à 168 ensuite.
- Présence des lignes par variable (nombre d'exercices et de lignes) : dotation forfaitaire, DGF, population DGF, population INSEE,
  potentiel financier, effort fiscal : toutes les communes, chaque année. **DSR** : 673 à 680 communes par an. **DSU** : 6 communes
  en 2018, 2019 et 2020, 5 en 2021 et 2022, 4 depuis 2023. **DNP** : 277 à 317. **Écrêtement** : 382 à 505 communes selon
  l'année, **aucune en 2023**. Dotation « biodiversité et aménités rurales » : depuis 2023 (207, 245, 251, 253 communes).
  « Commune nouvelle » : 6 communes, depuis 2024. Résidences secondaires : depuis 2020.
- **Zéros** : la dotation forfaitaire est à 0 pour 8 communes en 2018, 12, 16, 19, 30, 21, 33, 40 puis 63 en 2026 (une vraie valeur, à
  garder). DGF à 0 : 7 à 12 communes. DSR, DSU et DNP n'ont aucune ligne à zéro. L'absence de ligne vaut zéro dans la DGF
  du fichier (l'identité ci-dessous tient), mais ne dit pas pourquoi (non éligible ou non attribuée) : **état « sans objet »,
  jamais un 0 affiché**.
- Unités : euros, habitants, euros par habitant (potentiel financier), coefficient (effort fiscal), nombre (résidences).
  Montants sans décimale, potentiel et effort avec.
- Identités vérifiées sur les 698 communes, chaque année de 2018 à 2026 : **DGF = forfaitaire + DSR + DSU + DNP** (à l'euro près ;
  la dotation « commune nouvelle » et celle de biodiversité n'y sont pas) ; **population DGF = population INSEE + résidences
  secondaires + places de caravanes après majoration** (à 1 près, 2020 à 2026). **Dotation forfaitaire = dotation N-1 après retraitement
  de la part CPS + part dynamique de la population − écrêtement**, exacte pour toutes les communes sauf trois cas (21452
  et 21183 en 2020, qui ont une majoration de 5 % de commune nouvelle ; 21054, Beaune, en 2026, écart 143 137 €, non expliqué).

### Dijon (21231) et Montbard (21425)

| | Dijon 2018 | Dijon 2026 | Montbard 2018 | Montbard 2026 |
|---|---|---|---|---|
| Dotation forfaitaire (€) | 21 180 787 | 21 653 473 | 265 693 | **0** (0 chaque année depuis 2022 ; 197 411 en 2019, 127 936 en 2020, 56 416 en 2021) |
| DSU (€) | 2 768 753 | 4 956 534 | pas de ligne | pas de ligne |
| DSR (€) | pas de ligne | pas de ligne | 45 307 | 65 711 |
| DNP (€) | 481 998 | 1 818 426 | pas de ligne | pas de ligne |
| DGF (€) | 24 431 538 | 28 428 433 | 311 000 | 65 711 |
| Population DGF | 161 275 | 168 970 | 5 581 | 4 893 |
| Population INSEE | 159 168 | 164 963 | 5 479 | 4 773 |
| Potentiel financier par habitant (€) | 1 199,34 | 1 282,47 | 1 731,74 | 2 077,50 |
| Effort fiscal | 1,3244 | 1,3318 | 1,2784 | 1,2639 |

Dijon, écrêtement : 184 866 € (2018), 196 343, 163 806, 143 746 (2021), puis aucune ligne ; part dynamique entre 47 468 et
277 231 € de 2022 à 2026. Montbard, écrêtement : entre 43 366 et 68 644 € de 2018 à 2022, part dynamique entre −18 097 et
+362 € ; plus aucune de ces lignes depuis 2023 (dotation nulle).

**Dijon Métropole (242100410)**, somme des communes : 23 communes de 2020 à 2026 (24 avant) ; forfaitaire 26 156 300 € (2018) → 23 809 199 € (2026), DGF des
communes 34 992 917 → 37 909 749 € ; population DGF 260 420 (2018) → 270 875 (2026), identique à celle du jeu des
intercommunalités. **Intercommunalité elle-même** (jeu `dotations-gfp`) : DGF 30 844 125 € (2018) → 27 389 952 € (2026),
dont dotation d'intercommunalité 7 770 921 → 8 082 897 € et dotation de compensation 23 073 204 → 19 307 055 € (la somme
fait la DGF pour les 19 intercommunalités, chaque année) ; CIF 0,338408 → 0,428843 (l'unité affichée est « pourcentage », la valeur est un rapport). Le SIREN 252108147 (syndicat
d'aménagement touristique de Beaune et Merceuil, DGF de 153 331 € de 2018 à 2022, 155 149 € en 2024, 0 en 2025 et 2026) n'est **pas une
intercommunalité à fiscalité propre** : à exclure.

Côte-d'Or (communes, calcul) : forfaitaire 50 250 545 € (2018) → 42 083 459 € (2026) ; DGF 70 109 987 → 73 120 277 € ;
population DGF 561 505 → 568 961 ; population INSEE 546 601 → 551 336.

## Ruptures de méthode

1. **2024, part CPS.** La page officielle « DGF des communes » (collectivites-locales.gouv.fr) dit que l'article 240 de la loi de finances
   2024 transfère aux intercommunalités toute la part « compensation part salaires » encore comprise dans la dotation forfaitaire,
   avec compensation pour les communes d'intercommunalités additionnelles ou de zone. Vu dans le fichier : 140 communes (et aucune dans l'autre sens) ont une
   base 2024 (variable « après retraitement CPS ») inférieure à la dotation 2023, pour 675 997 € retirés, et
   l'« Attribution compensant le transfert de la part CPS aux EPCI à FA » compense 119 communes pour 671 385 € par an de 2024 à 2026.
   Cette attribution **n'est pas dans la dotation forfaitaire ni dans la DGF du fichier** : à Châtillon-sur-Seine (21154), la dotation passe de
   1 160 531 € (2023) à 806 590 € (2024) avec une attribution de 350 884 €. Toute série de dotation forfaitaire doit signaler
   2024, et la comparaison 2023-2024 doit se lire sur la base retraitée. Les communes concernées sont dans trois intercommunalités
   surtout (76 dans 242101434, 30 dans 200071207, 29 dans 200071173).
2. **2022, dix communes** de l'intercommunalité 242101442 : base retraitée inférieure de 131 705 € (part CPS). Le fichier
   DGFiP des taux (S363) montre la même année le passage de cette intercommunalité à la fiscalité professionnelle unique : coïncidence
   de dates, lien non démontré ici.
3. **2023, écrêtement** : aucune ligne dans le fichier ; la page officielle ne l'explique pas (raison non vérifiée). En 2022, 2021 et avant, présent.
4. **Page officielle** (même page, vérifiée) : la population DGF ajoute à la population INSEE les résidences secondaires et les
   places de caravanes conventionnées ; l'écrêtement vise les communes au potentiel fiscal supérieur à 85 % de la moyenne nationale,
   pour financer la hausse de la dotation des communes qui gagnent des habitants.
5. **Unité changée, taux** : « Taux communal et départemental consolidé de FB 2020 » vaut 0,5028 en 2022 et 50,28 ensuite (Dijon ;
   Montbard 0,4473 puis 44,73). Cette variable n'est pas dans l'export proposé ; à contrôler si elle y entre.
6. **Longueur de voirie** (critère de la DSR) : Dijon 396 072 m de 2020 à 2024, 502 594 m en 2025, 503 010 m en 2026 ; Montbard
   40 243 m en 2020, 40 418 m de 2021 à 2024, 63 923 m en 2025, 64 534 m en 2026. Le jeu « VOIRIE DGF » (https://www.data.gouv.fr/datasets/voirie-dgf, Licence Ouverte 2.0)
   explique qu'à partir de 2025 la DGCL utilise la BD TOPO de l'IGN (article 178 de la loi de finances 2025-127, article
   L. 2334-22 du CGCT) et non plus la voirie communale : un bond **sans hausse du territoire**. Hors export proposé.
7. **Résidences secondaires** : entières jusqu'en 2024, décimales pour 532 communes sur 690 en 2025 et 488 en 2026 (Dijon 3 620,07 en 2025, 4 006,58
   en 2026 ; Montbard 69,57 puis 69,74). Origine non vérifiée : à ne pas expliquer tant que la DGCL
   ne l'a pas documentée. La population DGF, elle, est entière pour toutes les communes et toutes les années.
8. **Libellés** : « Revenu fiscal de référence par hab. » (2018) devient « par habitant » (2025-2026) : preuve que les libellés bougent.
9. **Communes nouvelles** : jusqu'en 2023, mode de calcul particulier des fractions de DSR (description du jeu) ; supprimé en 2024.

## Contrat proposé

Famille de provenance proposée : `administratif` (comme S209, S151). Le libellé du producteur existe déjà : `DGCL` (S209).
**Licence à confirmer avant toute intégration** : aucune n'est affichée.

```yaml
  # Dotations de l'État aux communes et critères de répartition (note des sources, piste « La dotation et sa population »).
  # Source proposée par le prototype, à valider par T. Constat du 25 novembre 2026 : 66 519 lignes pour la Côte-d'Or
  # (2018 à 2026, 704 communes en 2018, 698 depuis 2020), 16 variables retenues ; DSR, DSU et DNP sans ligne pour
  # certaines communes. Aucune licence affichée par le portail de l'OFGL : décision de T avant intégration.
  - id: S364
    nom: Dotations de l'État aux communes et critères de répartition
    producteur: DGCL
    licence: non affichée par le producteur (à confirmer)
    acquisition:
      mode: url
      # Export du portail de l'OFGL réduit au département et aux variables utiles, trié (donc reproductible).
      page: https://data.ofgl.fr/explore/dataset/dotations-communes/information/
      url: "https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/dotations-communes/exports/csv?where=code_departement%3D%2221%22+AND+variable+IN+%28%22Montant+Dotation+DGF%22%2C+%22Montant+Dotation+forfaitaire%22%2C+%22Montant+Dotation+DSR%22%2C+%22Montant+Dotation+DSU%22%2C+%22Montant+Dotation+DNP%22%2C+%22Population+DGF%22%2C+%22Population+INSEE%22%2C+%22Potentiel+financier+par+hab.%22%2C+%22Effort+fiscal%22%2C+%22Montant+de+l%27%C3%A9cr%C3%AAtement%22%2C+%22Part+dynamique+de+la+population+des+communes%22%2C+%22Dotation+forfaitaire+N-1+apr%C3%A8s+retraitement+CPS%22%2C+%22Attribution+compensant+le+transfert+de+la+part+CPS+aux+EPCI+%C3%A0+FA%22%2C+%22Montant+dotation+biodiversit%C3%A9+et+am%C3%A9nit%C3%A9s+rurales%22%2C+%22Montant+Dotation+Commune+nouvelle%22%2C+%22R%C3%A9sidences+secondaires%22%29&select=exercice%2Ccode_insee%2Csiren_epci%2Cvariable%2Cvaleur&delimiter=%3B&order_by=exercice%2Ccode_insee%2Cvariable"
      fichier: dgcl_dotations_communes.csv
    geographie: communes du code officiel de l'exercice, rattachées au code officiel de l'année par la table de passage ;
      intercommunalité par son SIREN
    precision: Montants en euros et critères, une ligne par variable ; DSR, DSU et DNP sans ligne pour certaines
      communes (raison non dite par la source) ; dotation forfaitaire nulle = valeur réelle ; DGF du fichier = forfaitaire + DSR + DSU + DNP, sans dotation
      commune nouvelle ni dotation de biodiversité ; en 2024 la part CPS est retirée de la dotation forfaitaire de
      certaines communes, dont une partie reçoit une attribution distincte ; aucune ligne d'écrêtement en 2023
    donnees_personnelles: aucune (montants et critères de collectivités)
    verifie_le: 2026-11-25
    lecture:
      options: {delim: ";"}
    colonnes:
      exercice: {nom: exercice}
      code_commune: {nom: code_insee}
      siren_epci: {nom: siren_epci}
      variable: {nom: variable}
      valeur: {nom: valeur}
```

Bloc jumeau pour l'intercommunalité (identifiant à attribuer), à ne prendre que si T veut la DGF de l'intercommunalité :

```yaml
  - id: S_A_ATTRIBUER
    nom: Dotations de l'État aux intercommunalités et critères de répartition
    producteur: DGCL
    licence: non affichée par le producteur (à confirmer)
    acquisition:
      mode: url
      page: https://data.ofgl.fr/explore/dataset/dotations-gfp/information/
      url: "https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/dotations-gfp/exports/csv?where=code_departement%3D%2221%22+AND+variable+IN+%28%22Montant+DGF%22%2C+%22Montant+Dotation+intercommunalit%C3%A9%22%2C+%22Montant+Dotation+de+compensation%22%2C+%22Population+DGF%22%2C+%22CIF%22%29&select=exercice%2Csiren%2Cnom_epci%2Ccategorie%2Cvariable%2Cunite%2Cvaleur&delimiter=%3B&order_by=exercice%2Csiren%2Ccategorie%2Cvariable"
      fichier: dgcl_dotations_epci.csv
    geographie: établissements publics de coopération intercommunale à fiscalité propre, par SIREN (code_departement du siège)
    precision: Montants en euros, critères (CIF en rapport, 0,34 par exemple, alors que l'unité affichée est « pourcentage ») ; un syndicat (SIREN 252108147) est présent et à exclure
    donnees_personnelles: aucune (montants et critères de collectivités)
    verifie_le: 2026-11-25
    lecture:
      options: {delim: ";"}
    colonnes:
      exercice: {nom: exercice}
      siren_epci: {nom: siren}
      categorie: {nom: categorie}
      variable: {nom: variable}
      valeur: {nom: valeur}
```

## Vues proposées

| Place | Vue | Visuel |
|---|---|---|
| « L'essentiel » (un seul graphique compact) | dotation forfaitaire, 2018 à 2026, en euros, note 2024 | petite courbe, phrase d'évolution |
| Page du thème | dotation forfaitaire, puis population DGF, deux graphiques séparés (jamais un double axe) | deux courbes ; pas d'indice base 100 quand la dotation passe par zéro (Montbard) |
| Page du thème | composition de la DGF l'année choisie (forfaitaire, DSR, DSU, DNP), dans l'ordre de la nomenclature | barres, tableau ; composante absente écrite « sans objet », pas 0 |
| Page du thème | ce qui a fait bouger la dotation forfaitaire : base retraitée, population, écrêtement (trois montants du fichier) | barres divergentes, phrase |
| Page du thème, si le jumeau est pris | DGF de l'intercommunalité (dotation d'intercommunalité, dotation de compensation) | courbes |
| Carte, couche | évolution de la dotation forfaitaire sur la dernière période, hors communes à dotation nulle au départ | aplat par commune |
| Faits | évolution de la dotation et de la population DGF ; lecture par composante | phrases |
| Analyse | séries « dotation-forfaitaire », « dgf-commune », « population-dgf » | axe du temps |

Phrases de lecture (modèles) :

- « Entre {annee0} et {annee}, la dotation forfaitaire de {commune} est passée de {x0} € à {x} € ; la population DGF, de {p0} à {p} habitants. »
- Dotation nulle : « {commune} ne reçoit pas de dotation forfaitaire en {annee} (0 €). »
- Composante absente : « Aucune ligne de {dotation} dans le fichier de {annee} pour {commune}. »
- Rupture 2024 : « En 2024, une part de l'ancienne compensation a été retirée de la dotation forfaitaire ; {montant} € sont reversés par une attribution distincte. » (seulement si la ligne existe)
- Écrêtement : « En {annee}, {montant} € ont été retirés au titre de l'écrêtement ; la population y a ajouté {part} €. » ; pas d'écrêtement : « Aucune ligne d'écrêtement en {annee}. »

## À faire décider par T

1. **Licence** : demander à l'OFGL (et à la DGCL) la licence du jeu avant d'intégrer ; ou renoncer tant qu'elle n'est pas affichée ?
2. **Périmètre de variables** : les seize de l'export suffisent-elles (forfaitaire, DSR, DSU, DNP, DGF, populations, potentiel financier, effort fiscal, écrêtement, part dynamique, base retraitée, attribution CPS, biodiversité, commune nouvelle, résidences secondaires) ?
3. **Place de la DSU et de la DNP** : 4 communes de Côte-d'Or ont une ligne de DSU depuis 2023 (Chenôve 21166, Chevigny-Saint-Sauveur 21171, Dijon 21231, Talant 21617) ; l'afficher par commune désigne de fait un type de commune. Proposition : montrer comme composante, sans classement.
4. **Rupture 2024** : comparer sur la base retraitée, ou arrêter l'analyse à 2023 ?
5. **Seuils d'un écart ou d'une évolution « notable »** : aucun proposé.
6. **Intercommunalité** : ajouter ou non le bloc jumeau (19 intercommunalités).
7. **DILICO** (37 lignes, prélèvement 522 800 € en 2025, reversement 156 842 € en 2026) : à montrer ou hors champ ?

## Ce qui manque ou bloque

- **Licence non affichée** (communes et intercommunalités), et site d'origine `dotations-dgcl.interieur.gouv.fr` injoignable (503 le 21, échec
  de connexion le 25) : la source originelle n'a pas pu être comparée, ni sa licence lue.
- Les noms de variables peuvent changer d'une année à l'autre : un contrôle du nombre de lignes par variable est nécessaire à l'acquisition.
- Causes non établies : écrêtement absent en 2023, résidences secondaires décimales depuis 2025, absence de ligne DSR, DSU ou DNP (éligibilité
  ou montant nul : non distingué par le fichier), écart de Beaune (21054) en 2026.
- Définitions lues sur la page officielle
  https://www.collectivites-locales.gouv.fr/gerer-les-finances-publiques-locales/execution-des-recettes-et-des-depenses-locales/recettes-locales/dotations/dotation-globale-de-fonctionnement/dgf-des-communes
  (200 le 25 novembre) ; la page du jeu OFGL a été lue par l'outil de consultation de pages, qui n'envoie pas l'en-tête imposé.
