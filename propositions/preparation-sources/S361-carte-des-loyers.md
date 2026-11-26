# S361 : carte des loyers (préparation, rien n'est intégré)

Question servie : « Combien de logements sociaux, à quels prix, et qui loge les ménages modestes ? » (thème Logement,
sous-thème « Se loger selon ses moyens ? »).

Fichiers lus le 21 novembre 2026 ; présence d'un millésime plus récent recontrôlée le 25 novembre 2026 (aucun). Proposition
du prototype, à valider par T. Chaque chiffre ci-dessous vient du fichier lu ou du document cité ; un calcul est signalé
comme tel.

## La source

| | |
|---|---|
| Nature | Loyers d'annonce **estimés par un modèle** (euros par m², charges comprises, logement non meublé) pour un bien type, par commune. Ni un loyer médian ou moyen, ni un loyer payé : le guide le dit expressément (p. 2). |
| Diffuseur | « Ministère de la Transition écologique » sur data.gouv.fr ; projet porté avec l'ANIL, qui fait les calculs depuis 2020 |
| Licence | `lov2` sur data.gouv.fr (Licence Ouverte 2.0), avec une mention demandée : « Estimations ANIL, à partir des données du Groupe SeLoger et de leboncoin » |
| Page du jeu (2025) | https://www.data.gouv.fr/datasets/carte-des-loyers-indicateurs-de-loyers-dannonce-par-commune-en-2025 (id `693aa2feed1bf4da603faa49`) |
| Page du ministère | https://www.ecologie.gouv.fr/politiques-publiques/carte-loyers |
| Fréquence | `punctual` sur data.gouv.fr : **un jeu neuf par millésime** ; le guide annonce une actualisation annuelle |
| Millésimes | 2018, 2022, 2023, 2024, 2025. **Pas de 2019, 2020 ni 2021** (trois recherches sur data.gouv.fr). Publication 2025 : 11 décembre 2025 |
| Guide 2025 | https://static.data.gouv.fr/resources/carte-des-loyers-indicateurs-de-loyers-dannonce-par-commune-en-2025/20251211-145105/guide-dutilisation-des-donnees.pdf |
| Note méthodologique 2025 | https://static.data.gouv.fr/resources/carte-des-loyers-indicateurs-de-loyers-dannonce-par-commune-en-2025/20251211-145128/note-methodologique.pdf |

Quatre fichiers nationaux en 2025 (34 900 communes, de 4,75 à 4,77 Mo chacun) : appartements toutes tailles ; **appartements
de 1 ou 2 pièces** ; appartements de 3 pièces et plus ; maisons. Encodage d'origine Windows (cp1252), séparateur `;`,
décimales à virgule.

### Adresse de téléchargement retenue

API tabulaire de data.gouv.fr, réduite au département et aux colonnes utiles (une seule requête GET, sans compte) :

```
https://tabular-api.data.gouv.fr/api/resources/14a1fe11-b2d1-49b3-9f6b-83d12df9482c/data/csv/?DEP__exact=21&columns=INSEE_C,id_zone,TYPPRED,loypredm2,lwr.IPm2,upr.IPm2,nbobs_com,nbobs_mail,R2_adj
```

- 64 075 octets, 698 lignes, UTF-8, séparateur `,`, décimales à point. sha256 `975af51b91b1b9a77c5050293a84e904780c36e9802e09b896589464daf0f39d`.
- Comparée ligne à ligne au fichier national d'origine : 698 communes sur 698 identiques (prix, bornes, R², nombres
  d'observations, maille). L'API n'est qu'une autre porte sur le fichier du producteur.
- L'identifiant de ressource change à chaque millésime : l'adresse est à mettre à jour tous les ans.
- Les trois autres fichiers répondent de la même façon (mêmes colonnes, 64 à 65 Ko) : ressources
  `55b34088-0964-415f-9df7-d87dd98a09be` (appartements), `5e3b28a4-cf56-43a3-ae79-43cceeb27f8c` (3 pièces et plus),
  `129f764d-b613-44e4-952c-5ff50a8c9b73` (maisons).
- Repli : fichier national de 4 754 556 octets, `.../20251211-144934/pred-app12-mef-dhup.csv`, à lire avec
  `encodage: cp1252` et `delim: ";"`.

## Profil constaté, tranche Côte-d'Or (2025)

Colonnes du fichier national, dans l'ordre : `id_zone`, `INSEE_C`, `LIBGEO`, `EPCI`, `DEP`, `REG`, `loypredm2`,
`lwr.IPm2`, `upr.IPm2`, `TYPPRED`, `nbobs_com`, `nbobs_mail`, `R2_adj`. Deux noms contiennent un point : à mettre entre
guillemets dans les requêtes.

| | 1 ou 2 pièces | Appartements (toutes tailles) | 3 pièces et plus | Maisons |
|---|---|---|---|---|
| Lignes = communes | 698 | 698 | 698 | 698 |
| Mailles distinctes qui touchent le département | 30 | 43 | 32 | 29 |
| Calculé **à la commune** | 22 | 38 | 25 | 11 |
| Calculé **à l'intercommunalité** (`EPCI`) | 0 | 0 | 0 | 37 |
| Calculé **à la maille** | 676 | 660 | 673 | 650 |
| Communes avec moins de 30 annonces | 649 | 622 | 638 | 637 |
| Communes à R² inférieur à 0,5 | 7 | 0 | 0 | 0 |
| Loyer le plus bas et le plus haut (€/m²) | 7,94 à 16,88 | 6,61 à 15,17 | 5,54 à 12,75 | 5,74 à 13,08 |

Valeurs manquantes ou secrètes : **aucune case vide** dans la tranche (colonnes de prix, bornes, R² et nombre
d'annonces) ; aucun marqueur de secret. L'absence d'annonce ne laisse pas de trou : la commune reçoit la valeur de sa
maille. Les valeurs ne sont pas arrondies (jusqu'à 14 décimales), et l'arrondi est à faire à l'affichage.

### Ce que dit le fichier « 1 ou 2 pièces » pour la Côte-d'Or

- 411 communes sur 698 n'ont **aucune annonce** (`nbobs_com` = 0), 238 en ont de 1 à 29, 27 de 30 à 99, 22 au moins 100.
  Les 22 calculées à la commune sont exactement celles d'au moins 101 annonces ; le guide fixe la règle à 100.
- Dans une maille, toutes les communes calculées « à la maille » portent **la même valeur**. L'afficher comme la valeur
  de la commune serait trompeur : 676 communes sur 698.
- Les 30 mailles débordent du département : 599 communes hors Côte-d'Or les partagent.
- L'intervalle de prédiction à 95 % est large : de 31 % à 55 % du prix (45 % en médiane), soit de 4,0 à 7,1 €/m².
  Calcul du prototype : (borne haute moins borne basse) divisé par le prix.

| Commune | Maille de calcul | Prix €/m² | Intervalle | Annonces (commune ; maille) | R² |
|---|---|---|---|---|---|
| Dijon (21231), 1 ou 2 pièces | commune | 15,34 | 12,61 à 18,66 | 35 182 ; 35 300 | 0,77 |
| Montbard (21425), 1 ou 2 pièces | commune | 9,69 | 7,52 à 12,48 | 343 ; 490 | 0,71 |
| Dijon, appartements | commune | 13,34 | 10,83 à 16,43 | 51 194 ; 52 269 | 0,87 |
| Montbard, appartements | commune | 9,90 | 7,84 à 12,51 | 722 ; 815 | 0,73 |
| Dijon, 3 pièces et plus | commune | 12,10 | 9,60 à 15,25 | 15 961 ; 16 522 | 0,70 |
| Montbard, 3 pièces et plus | commune | 7,42 | 6,04 à 9,10 | 361 ; 471 | 0,74 |
| Dijon, maisons | commune | 13,08 | 9,76 à 17,52 | 1 228 ; 1 869 | 0,81 |
| Montbard, maisons | commune | 8,33 | 6,31 à 11,00 | 158 ; 506 | 0,76 |

**Dijon Métropole (242100410)** : 23 communes au fichier, 10 calculées à la commune, 13 à la maille ; de 10,62 à 16,88
€/m². **Aucune valeur d'intercommunalité, aucune valeur de département** : le producteur ne publie qu'une valeur par
commune. Aucune moyenne n'est calculée ici.

Lecture pour le bien type (calcul : prix × 37 m², surface de référence du guide) : 567 € par mois à Dijon
(intervalle 466 à 690), 358 € à Montbard (278 à 462). Le producteur publie lui-même des loyers en euros pour ce bien
type (tableau 12 de la note) mais pas par commune.

### Ruptures et précautions du producteur

- **Les millésimes ne se comparent pas.** Le guide 2025 (p. 2) écrit que les cartes 2024 et 2025 ne peuvent pas être
  comparées (maillage revu chaque année) et que la carte ne mesure pas d'évolution. La note (E, 2) ajoute que les biens
  types changent d'une version à l'autre. La page du jeu est moins stricte : comparaison possible si l'indicateur est
  calculé à la commune à chaque millésime. Les deux textes ne disent pas la même chose.
- Valeurs lues pour Dijon (1 ou 2 pièces, toujours à la commune) : 14,07 (2022), 14,51 (2023), 14,46 (2024), 15,34
  (2025) ; Montbard (toujours à la commune) : 9,09, 9,28, 8,77, 9,69. **À ne pas présenter comme une évolution** sans
  décision de T.
- Bien type « 1 ou 2 pièces » : 37 m² à chaque millésime, surface par pièce 22,9 / 23,0 / 22,9 / 22,9 m² (2022 à 2025),
  d'après les descriptions des jeux. 2018 ne distingue pas les petits appartements (bien type de 49 m²) et a été construit
  avec PAP ; les cartes suivantes sont limitées aux locations non meublées (note 2025, E, 2).
- Le producteur invite à la prudence si le R² est inférieur à 0,5, si la commune compte moins de 30 annonces ou si
  l'intervalle est « très large » (non chiffré). Un R² supérieur à 0,5 est jugé bon, un intervalle étroit plus fiable.
- Annonces, donc loyers de flux (nouvelles locations), **charges comprises** ; pas d'étage, d'année, d'étiquette énergie.
- Annonces de 2019 à septembre 2025, bien type loué au 3e trimestre 2025 ; géographie au 1er janvier 2025 ; hors Mayotte.

## Contrat proposé

Le fichier des petits appartements seulement (il répond à la piste « deux-pièces »). Les trois autres seraient des
contrats distincts.

```yaml
  # Loyers d'annonce estimés par commune (note des sources, priorité 1, question « Se loger selon ses moyens ? »).
  # Source proposée par le prototype, à valider par T. Constatée le 21 novembre 2026 : 698 communes de Côte-d'Or,
  # dont 22 calculées à la commune et 676 à une maille de communes (toutes les communes d'une maille ont la même
  # valeur). Millésimes non comparables selon le producteur : pas de série. Adresse à changer chaque année.
  - id: S361
    nom: Loyers d'annonce estimés, appartements de 1 ou 2 pièces, par commune (carte des loyers)
    producteur: ANIL, d'après les annonces du Groupe SeLoger et de leboncoin
    licence: "Licence Ouverte 2.0, avec la mention « Estimations ANIL, à partir des données du Groupe SeLoger et de leboncoin »"
    acquisition:
      mode: url
      # API tabulaire de data.gouv.fr, réduite au département et aux colonnes utiles (valeurs identiques au fichier
      # national, vérifié commune par commune). La ressource change à chaque millésime.
      url: "https://tabular-api.data.gouv.fr/api/resources/14a1fe11-b2d1-49b3-9f6b-83d12df9482c/data/csv/?DEP__exact=21&columns=INSEE_C,id_zone,TYPPRED,loypredm2,lwr.IPm2,upr.IPm2,nbobs_com,nbobs_mail,R2_adj"
      page: https://www.data.gouv.fr/datasets/carte-des-loyers-indicateurs-de-loyers-dannonce-par-commune-en-2025
      fichier: carte_des_loyers_1_2_pieces_2025.csv
    geographie: communes au 1er janvier 2025 (code officiel géographique), rattachées au code officiel de l'année par
      la table de passage
    precision: Loyer d'annonce estimé par un modèle, charges comprises, non meublé, bien type de 37 m² loué au
      3e trimestre 2025 ; ni loyer moyen ni loyer payé ; calculé à la commune à partir de 100 annonces, sinon à la
      maille (même valeur pour toutes ses communes) ; intervalle de prédiction à 95 % ; prudence si moins de 30 annonces
      dans la commune ou si le R² est inférieur à 0,5 ; millésimes non comparables entre eux
    donnees_personnelles: aucune (indicateurs estimés par commune)
    verifie_le: 2026-11-21
    lecture:
      options: {delim: ","}
    colonnes:
      code_commune: {nom: INSEE_C}
      maille: {nom: id_zone}
      niveau_calcul: {nom: TYPPRED}
      loyer_m2: {nom: loypredm2}
      borne_basse: {nom: lwr.IPm2}
      borne_haute: {nom: upr.IPm2}
      annonces_commune: {nom: nbobs_com}
      annonces_maille: {nom: nbobs_mail}
      r2: {nom: R2_adj}
```

**Famille de provenance proposée : `administratif`, faute de famille exacte.** L'ANIL n'est ni l'INSEE ni un service
statistique ministériel, et le producteur qualifie ces indicateurs d'expérimentaux : les mettre dans « Statistique
publique » serait dire plus que le producteur. Le précédent suivi est celui des valeurs produites par un organisme à partir
d'autres données (S069, S077, S079). Le libellé « Ministère de la Transition écologique » (S075) n'est pas repris parce
que le calcul est celui de l'ANIL et que la licence demande sa mention ; s'il fallait le reprendre, la famille
`administratif` serait de toute façon imposée (un producteur, une famille).

## Vues proposées et leur place

| Place | Vue | Contenu |
|---|---|---|
| Page du thème Logement | faits (pas de courbe, pas de répartition) | loyer estimé au m² et pour le bien type, intervalle, nombre d'annonces, **niveau de calcul écrit en toutes lettres** (commune, maille) |
| « L'essentiel » de « Se loger selon ses moyens ? » | un constat chiffré, sans graphique | une ligne, avec la mention du niveau de calcul ; rien si la valeur est celle d'une maille, ou la phrase qui le dit (décision de T) |
| Carte, couches | aplat par commune | possible mais déconseillé tel quel : 676 communes auraient la couleur de leur maille ; à n'ouvrir que si T décide d'un traitement des mailles (hachures ou valeur absente) |
| Analyse | aucune série | les millésimes ne sont pas comparables selon le producteur |
| Page du thème, à côté de S033 | faits rapprochés, sans rapport calculé par défaut | loyer du bien type (mois) et niveau de vie médian (Filosofi, S033, an par unité de consommation) posés côte à côte, chacun avec sa source |

Phrases de lecture (modèles, aucune valeur) :

- Calculé à la commune : « À {commune}, un appartement de 1 ou 2 pièces (bien type de 37 m²) se loue environ {prix} € par
  mois charges comprises dans les annonces de {période}, entre {borne basse} et {borne haute}
  (estimation ANIL, à partir de {n} annonces de la commune). »
- Calculé à la maille : « {commune} compte {n} annonce(s) : sa valeur, {prix} €/m², est celle d'un groupe de {k} communes
  voisines, pas la sienne seule. »
- Prudence : « Moins de 30 annonces dans la commune (ou R² inférieur à 0,5) : le producteur invite à la prudence. »
- Côte à côte : « Loyer estimé : {prix} € par mois. Niveau de vie médian : {niveau} € par an et par unité de consommation.
  Ces deux nombres ne portent pas sur les mêmes ménages. »

## À faire décider par T

1. **Afficher ou non la valeur d'une maille** pour une commune qui n'a pas d'annonce propre (676 sur 698 communes), et avec
   quelle formule. Par défaut : dire le niveau de calcul, et ne pas écrire « à {commune} » pour une valeur de maille.
2. **Seuils de diffusion** : le producteur alerte sous 30 annonces, sous un R² de 0,5 et si l'intervalle est « très
   large » (sans chiffre). Quel traitement pour chacun ? Aucun seuil n'est tranché ici.
3. **Évolution** : pas de courbe entre millésimes (guide et note 2025), sauf décision contraire pour les communes toujours
   calculées à la commune (la page du jeu l'autorise, le guide non).
4. **Loyer et revenu** : la piste de la note dit « rapporté au revenu médian, sans seuil d'alerte ». Un rapport suppose
   de choisir le revenu (niveau de vie par unité de consommation ou revenu du ménage), le bien (37 m², pas « un
   deux-pièces ») et de mêler un loyer de nouvelle location charges comprises à un revenu annuel. Par défaut : côte à côte.
5. **Intercommunalité et département** : le producteur ne publie que la commune. Ne rien agréger, ou laquelle pondération ?
6. **Famille de provenance** (ci-dessus) et libellé du producteur.
7. Faut-il aussi les trois autres fichiers (toutes tailles, 3 pièces et plus, maisons) ? Maisons : 37 communes sont
   calculées à l'intercommunalité, 650 à la maille.

## Ce qui manque ou bloque

- Rien ne bloque le chargement : adresse, licence, colonnes et encodage sont vérifiés.
- Non vérifié : la durée de vie de l'adresse de l'API tabulaire (service de data.gouv.fr, pas du producteur) ; le repli
  national est donné.
- Non vérifié : la lecture par `mode: url` de l'adresse retenue dans la chaîne du prototype (la chaîne n'a pas été lancée).
- Pas de millésime 2026 au 25 novembre 2026 ; le 2025 date du 11 décembre 2025.
