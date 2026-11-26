# S366 : professionnels de santé libéraux (Assurance maladie)

Fiche de préparation, rien n'est intégré. Constat du 21 novembre 2026 ; reprise et compléments le 25 novembre.
Question servie : « Les médecins sont-ils accessibles, et où sont les hôpitaux et les établissements de soins ? » (thème
Services, santé et mobilités, sous-thème `soins`, « Se soigner près de chez soi ? »).

## En une phrase

La Cnam publie des **effectifs et densités par profession, tranche d'âge et sexe, pour la France, la région et le
département**, de 2010 à 2025 : fiable et labellisé, mais **sans commune ni intercommunalité**. La seule donnée
communale de la Cnam trouvée est l'annuaire nominatif, qui ne compte pas des personnes et n'est pas retenu. Les
effectifs par commune sont **déjà** dans le projet, par la base permanente des équipements (S085).

## Source retenue : effectif et densité par tranche d'âge et sexe

- **Jeu** : « Professionnels de santé libéraux : effectif et densité par tranche d'âge, sexe et territoire (département,
  région) », identifiant `demographie-effectifs-et-les-densites`.
- **Producteur** : Caisse nationale de l'Assurance Maladie (Cnam), libellé du portail « Caisse nationale de l'Assurance
  Maladie (Cnam) ». Données issues du système national des données de santé (SNDS).
- **Licence** : Open Database License (ODbL), avec partage à l'identique (S358 de l'Urssaf est sous la même).
- **Page** : https://data.ameli.fr/explore/dataset/demographie-effectifs-et-les-densites/information/ ; même jeu sur
  data.gouv.fr, `6490ec5ccc5ebef87643d74a` (fréquence annuelle, mise à jour du 28 octobre 2026).
- **Méthode** : https://data.ameli.fr/pages/data-professionnels-sante-liberaux-methode/
- **Millésimes** : 2010 à 2025. Mises à jour annoncées par le producteur : 19 juin 2023 (2010-2021), 23 janvier 2024
  (2022 ajoutée, densités recalculées), 4 novembre 2024 (2023), 6 octobre 2025 (2024), 12 octobre 2026 (2025).
- **Labellisation** : « statistiques publiques d'intérêt général », dit la page du jeu (Autorité de la statistique
  publique).

### Adresse de téléchargement (reproductible, réduite au département)

Export Opendatasoft limité à la Côte-d'Or (`departement="21"`), plus la Bourgogne-Franche-Comté et la France pour
comparer (région « 27 » et « 99 », département « 999 ») ; colonnes `vision_*` écartées (utiles au seul site du
producteur) :

```
https://data.ameli.fr/api/explore/v2.1/catalog/datasets/demographie-effectifs-et-les-densites/exports/csv?where=departement%3D%2221%22%20or%20(departement%3D%22999%22%20and%20region%20in%20(%2227%22%2C%2299%22))&select=annee%2Cprofession_sante%2Cregion%2Cdepartement%2Cclasse_age%2Clibelle_classe_age%2Clibelle_sexe%2Ceffectif%2Cdensite&delimiter=%3B
```

Taille de la tranche : 6 789 852 octets, 92 352 lignes (30 784 pour la Côte-d'Or, autant pour la région et pour la
France). Le fichier national compte 3 694 080 lignes. L'en-tête commence par une marque d'ordre des octets (BOM),
DuckDB l'a lue sans difficulté.

### Profil constaté

Colonnes : `annee`, `profession_sante`, `region`, `departement`, `classe_age`, `libelle_classe_age`, `libelle_sexe`,
`effectif`, `densite`.

- 38 libellés de profession, agrégés compris (« Ensemble des médecins », « Ensemble des médecins généralistes »,
  « Ensemble des chirurgiens-dentistes », « Ensemble des auxiliaires médicaux »…) : ne jamais additionner un agrégat et
  ses parties. Le libellé « Médecins généralistes » seul **n'existe pas** : c'est « Ensemble des médecins
  généralistes », qui se décompose en « hors MEP » et « MEP ».
- Âges : `00-24`/`0-24`, puis tranches de cinq ans de `25-29` à `65-69`, `70 et +`, `inconnu` et `tout_age` (la somme).
- Sexes : `hommes`, `femmes`, `sexe inconnu` et `tout sexe` (la somme).
- **Contrôles passés sur les 592 couples année et profession de la Côte-d'Or** : la somme des sexes égale « tout sexe »
  (0 écart) ; la somme des tranches égale `tout_age` (0 écart).
- **Densité** : seulement pour `tout_age` et `tout sexe` (592 lignes sur 30 784 pour la Côte-d'Or) ; partout ailleurs la
  case est vide.
- **Pas d'effectif vide** : 41 449 zéros sur 92 352 lignes (tous territoires), aucune case `NULL`. Un zéro est un zéro,
  pas un secret.
- Aucun secret marqué dans le fichier, et pourtant le producteur écrit que ses vues territoriales respectent le
  secret « lorsque les effectifs de professionnels sont suffisants » (page Méthode, rubrique « Anonymat des données »).
  Le fichier de téléchargement, lui, contient des effectifs de 1 à 4 : 3 815 lignes sur 21 312 pour la Côte-d'Or, hors
  lignes de total par âge et par sexe.

Côte-d'Or, `tout_age`, `tout sexe` (effectif ; densité entre parenthèses) :

| Année | Médecins généralistes (ensemble) | Infirmiers | Masseurs-kinésithérapeutes | Sages-femmes |
|---|---|---|---|---|
| 2010 | 534 (102) | 347 (66) | 437 (83) | 23 (19,0) |
| 2015 | 515 (97) | 445 (83) | 537 (101) | 32 (27,0) |
| 2020 | 522 (98) | 521 (97) | 632 (118) | 43 (37,0) |
| 2025 | 508 (94) | 526 (97) | 757 (140) | 64 (54,7) |

Chirurgiens-dentistes (ensemble, spécialistes ODF compris) en Côte-d'Or en 2025 : 281. Densité des généralistes, France :
96 en 2010, 81 en 2025 ; Bourgogne-Franche-Comté : 93 en 2010, 77 en 2025 (2 607 puis 2 160 généralistes).

Généralistes de 60 ans ou plus en Côte-d'Or (somme des tranches `60-64`, `65-69` et `70 et +`) : 98 sur 534 en 2010,
144 sur 515 en 2015, 168 sur 522 en 2020, 139 sur 508 en 2025. Infirmiers : 20 sur 347, 43 sur 445, 43 sur 521,
49 sur 526. Le total des tranches supérieures à 60 ans est un **constat**, pas une alerte.

**Dijon, Montbard, Dijon Métropole : absents du fichier**, qui n'a pas de commune ni d'EPCI. Valeurs indisponibles à ces
mailles.

### Méthode (page citée ci-dessus)

- « actifs au 31 décembre », exerçant en libéral, ayant perçu « au moins 1 euro d'honoraires », conventionnés ou non (« lorsqu'ils génèrent une
  prescription remboursée »).
- Comptés **une fois**, au lieu du **cabinet principal** : les cabinets secondaires d'un autre département ne comptent
  pas. Les remplaçants ne sont pas comptés. Les salariés exclusifs ne le sont pas non plus (hôpital, centres de santé,
  PMI).
- Densité pour 100 000 habitants au 1er janvier suivant (estimation de l'Insee) ; pour les **sages-femmes** elle porte sur
  les femmes de 15 à 49 ans, pour les **gynécologues** sur les femmes de 15 ans et plus, pour les **pédiatres** sur les
  habitants de moins de 15 ans. Les densités ne se comparent donc pas d'une profession à l'autre.
- Densités recalculées quand les populations provisoires de l'Insee deviennent définitives (« généralement après 3 ans »).

### Ruptures et pièges relevés

1. **Code d'âge des moins de 25 ans** : `0-24` de 2010 à 2022, `00-24` de 2023 à 2025. Un seul libellé, « moins de
   25 ans ». À normaliser avant toute courbe par âge.
2. **Deux professions** n'existent dans le fichier que de 2018 à 2025 (Médecins vasculaires, Allergologues), soit 592
   couples au lieu de 608. Le producteur dit que ces spécialités, auparavant expertises particulières des généralistes,
   sont qualifiantes depuis 2017 ; le lien entre ce changement et le début du fichier est une déduction. Pas de
   courbe avant 2018 pour elles.
3. **Précision de la densité** inégale : 94,0 pour les généralistes, 0,55 pour les allergologues (constaté). Ne pas y
   chercher d'écarts fins.
4. **Petits effectifs** : en 2025, Côte-d'Or, moins de 5 pour les allergologues (3), les médecins nucléaires (4), les
   néphrologues (3) et les stomatologues (4) ; par âge et par sexe, beaucoup de 1 et de 2. Le croisement âge x sexe
   d'une petite profession décrit une ou deux personnes (voir les décisions pour T).

## Bloc de contrat proposé (à valider par T)

```yaml
  # Professionnels de santé libéraux (note des sources, priorité 1, question « Les médecins sont-ils accessibles, et où
  # sont les hôpitaux et les établissements de soins ? »). Source proposée par le prototype, à valider par T. Jeu
  # constaté le 21 novembre 2026 : 92 352 lignes pour la Côte-d'Or, la région et la France (30 784 chacune), de 2010 à
  # 2025, sans commune ni intercommunalité. Effectifs et densités agrégés seulement, aucun professionnel nommé.
  - id: S366
    nom: Professionnels de santé libéraux, effectifs et densités par profession, âge et sexe, par département
    producteur: Caisse nationale de l'Assurance Maladie (Cnam)
    licence: Open Database License (ODbL)
    acquisition:
      mode: url
      # Export du portail data.ameli.fr réduit au département, à la région et à la France ; toutes les années publiées.
      url: "https://data.ameli.fr/api/explore/v2.1/catalog/datasets/demographie-effectifs-et-les-densites/exports/csv?where=departement%3D%2221%22%20or%20(departement%3D%22999%22%20and%20region%20in%20(%2227%22%2C%2299%22))&select=annee%2Cprofession_sante%2Cregion%2Cdepartement%2Cclasse_age%2Clibelle_classe_age%2Clibelle_sexe%2Ceffectif%2Cdensite&delimiter=%3B"
      page: https://data.ameli.fr/explore/dataset/demographie-effectifs-et-les-densites/information/
      fichier: cnam_professionnels_sante_effectifs.csv
    geographie: département « 21 », région « 27 » et France (département « 999 », région « 99 ») ; pas de commune
    precision: Professionnels libéraux actifs au 31 décembre, comptés une fois au lieu du cabinet principal (remplaçants et
      salariés exclusifs non comptés) ; densité pour 100 000 habitants au 1er janvier suivant, sur une autre population pour
      les sages-femmes, les gynécologues et les pédiatres, publiée seulement tous âges et tous sexes confondus ; tranche des
      moins de 25 ans codée 0-24 jusqu'en 2022 et 00-24 ensuite
    secret: Le producteur annonce que ses vues territoriales respectent le secret statistique ; aucun marquage de secret dans le
      fichier, qui contient des effectifs de 1 à 4
    donnees_personnelles: aucune (effectifs agrégés, aucun nom ni adresse)
    verifie_le: 2026-11-21
    lecture:
      options: {delim: ";"}
    colonnes:
      annee: {nom: annee}
      profession: {nom: profession_sante}
      region: {nom: region}
      departement: {nom: departement}
      classe_age: {nom: classe_age}
      libelle_sexe: {nom: libelle_sexe}
      effectif: {nom: effectif}
      densite: {nom: densite}
```

Famille de provenance proposée : **statistique** (le jeu porte le label de l'Autorité de la statistique publique et la
Cnam publie ces séries au titre de cette labellisation) ou **administratif** (fichier de gestion des remboursements, SNDS,
comme S358 pour l'Urssaf). Le libellé « Caisse nationale de l'Assurance Maladie (Cnam) » n'est pas encore dans
`contrats/sources.yaml` ; le choix de la famille revient à T.

Sur la **licence ODbL** : elle impose l'attribution et le partage à l'identique d'une base dérivée, à vérifier par T avec
le juriste si la série est republiée telle quelle.

## Doublons et voisins déjà dans le projet

| Déjà chargé | Ce que c'est | Rapport avec S366 |
|---|---|---|
| S096, S315 (APL, DREES) | accessibilité par commune aux généralistes, infirmiers, kinés, dentistes, sages-femmes | **pas un doublon** : un indicateur calculé, pas un effectif |
| S085 (BPE 2025, INSEE) | **effectifs par commune**, par type d'équipement (D265 médecin généraliste, D281 infirmier, D279 kiné, D277 dentiste, D278 sage-femme…) | **recouvrement de sujet** : c'est la seule maille communale disponible. La BPE n'a ni âge ni sexe, et ne compte pas la même chose (voir ci-dessous) |

Effectifs lus dans `donnees/brutes/S085/DS_BPE_2025_data.csv` (codes `GEO` et `FACILITY_TYPE`) :

| Territoire | Médecins généralistes (D265) | Infirmiers (D281) | Kinés (D279) | Dentistes (D277) | Sages-femmes (D278) |
|---|---|---|---|---|---|
| Dijon (21231) | 184 | 83 | 306 | 136 | 21 |
| Montbard (21425) | 8 | 8 | 5 | 4 | 1 |
| Dijon Métropole (242100410) | 341 | 193 | 510 | 187 | 37 |
| Côte-d'Or (21) | 609 | 537 | 843 | 286 | 78 |

La Côte-d'Or compte 609 médecins généralistes dans la BPE et 508 dans S366 : **ce ne sont pas les mêmes objets**
(équipements comptés dans l'une, personnes comptées une fois à leur cabinet principal dans l'autre). Ne jamais les
soustraire ni les empiler. Les pages de l'INSEE lues le 25 novembre (série s1161 et présentation s2278) disent que l'unité statistique est
l'équipement, « le plus souvent » l'établissement ; elles ne disent ni la source des professionnels de santé, ni si l'on
compte des personnes, des lieux ou des cabinets. À établir avant toute comparaison sur une page.

## Pistes écartées

- **Annuaire santé Ameli** (`68e51e04c4258097a201a3cc`, Licence Ouverte 2.0, hebdomadaire, 157 Mo, 559 982 lignes) :
  fichier **nominatif** (nom, prénom, adresse, téléphone). Il n'est pas téléchargé. Il n'a pas de code de commune,
  seulement code postal et ville, pas d'âge, pas d'identifiant, pas d'historique. Il ne donne que des lignes (le
  descriptif ne dit pas si une ligne est une personne ou un lieu d'exercice).
  Les agrégations de l'API tabulaire de data.gouv.fr permettent de compter sans télécharger aucun nom : 4 586 lignes
  pour les codes postaux de la Côte-d'Or, dont 752 lignes « Médecin généraliste » (trois codes de spécialité
  regroupés), face à 508 personnes dans S366. Les lignes ne sont donc pas des personnes.
  Le champ « nature d'exercice » contient une modalité sensible (une interdiction d'exercer) : il ne doit **jamais** être
  lu, compté ou croisé à un lieu. Le fichier de travail qui l'a croisé a été supprimé le 25 novembre ; il n'a
  pas servi à cette fiche.
- **« Comptage des professionnels de santé libéraux par commune »** (data.gouv.fr `53699133a3a729239d203bcf`) : 2013,
  hébergé sur pilote41.fr (Loir-et-Cher, d'après l'adresse), périmé.
- **DREES, « La démographie des professionnels de santé depuis 2012 »** : autre producteur (déjà dans le projet), fichiers
  par profession ; mailles non vérifiées, pas retenu.
- **`demographie-ages-moyens-part-des-femmes-part-des-plus-de-60-ans`** (593 lignes) : non profilé ; à regarder si T veut
  une part des 60 ans et plus publiée par le producteur.

## Vues proposées et leur place

D'après « Où vont les nouvelles données : un visuel par usage ». Une seule échelle par graphique, tableau des valeurs
dessous, note de rupture.

- **Page du thème, niveau Côte-d'Or (département)** : courbe des effectifs d'une profession à la fois (généralistes par
  défaut), de 2010 à la dernière année publiée ; écarts par tranche d'âge (barres divergentes) entre deux années, avec
  une seule tranche pour les moins de 25 ans ; tableau.
- **« L'essentiel »** : au plus un petit graphique (la courbe de l'effectif des généralistes de la Côte-d'Or) ; aux
  niveaux commune et intercommunalité, « pas encore disponible », avec la raison « L'assurance maladie publie ces
  effectifs par département, pas par commune ».
- **Espace d'analyse** : série de la Côte-d'Or (et France, région) ; ne pas la mêler à l'APL ni à la BPE.
- **Carte** : rien ; la maille n'existe pas. La couche APL reste celle de la question.
- **Jamais** : effectifs croisés âge x sexe pour une petite profession, liste de professionnels, adresse, carte de
  cabinets tirée de l'annuaire.

Phrases (modèles) :

- « En {annee}, {n} médecins généralistes libéraux exerçaient en {departement}, au lieu de leur cabinet principal. »
- « La part des 60 ans et plus parmi eux était de {part} % en {annee}. » (à n'écrire que si T accepte un regroupement de
  tranches, voir les décisions)
- « La densité publiée par l'assurance maladie était de {densite} pour 100 000 habitants. »

## Points à faire décider par T

1. **Retenir une source départementale** pour une question communale, ou laisser les communes à la BPE et à l'APL.
2. **Petits effectifs** : seuil en dessous duquel on n'affiche pas une profession, une tranche d'âge ou un sexe. Le
   producteur publie des 1 et des 2 ; je ne propose aucun seuil.
3. **Les départs à venir** (« Les départs à venir », note des sources) : le nombre de généralistes de 60 ans et plus est
   publié par le producteur au département seulement. Regrouper trois tranches est un calcul à nous : à accepter ou non.
   La note envisageait « sinon au bassin de vie » : non trouvé.
4. **Famille de provenance** : statistique ou administratif.
5. **Sens de « accessible »** : les effectifs par habitant ne remplacent pas l'APL. Dire laquelle répond à la question.
6. **Licence ODbL** : accepter l'obligation de partage à l'identique.

## Ce qui manque ou bloque

- Pas de maille communale ni EPCI dans la source retenue : c'est un fait du jeu, pas un problème d'accès.
- Définition des professionnels de la BPE : non trouvée dans les deux pages de l'INSEE lues ; à établir avant d'afficher la
  BPE et S366 côte à côte.
- La règle exacte de secret du producteur dans les fichiers (ce qu'il retire, ce qu'il montre) n'est pas écrite dans la
  page lue, au-delà de la phrase citée.
- Densités provisoires : le producteur recalcule les millésimes récents ; à l'acquisition, une valeur peut changer.
