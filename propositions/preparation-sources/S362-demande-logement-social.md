# S362 : demandes et attributions de logement social (préparation, rien n'est intégré)

Question servie : « Combien de logements sociaux, à quels prix, et qui loge les ménages modestes ? » (thème Logement,
sous-thème « Se loger selon ses moyens ? »).

Constaté le 21 novembre 2026, fiche écrite le 25. Proposition du prototype, à valider par T. Chaque chiffre vient du fichier lu ou du
document cité ; un calcul est signalé comme tel.

## Conclusion

**Aucun export ouvert et stable à la maille commune n'a été trouvé.** Les données communales existent (demandes en cours,
ménages logés, par commune nommée, 2015 à 2025) mais seulement dans un **générateur de rapports** du portail national :
un classeur par ancienne région, sans code de commune, obtenu par un formulaire à session (cookie puis envoi). Le prototype
ne sait pas le lire aujourd'hui, et la licence n'y est pas écrite. **À ne pas intégrer avant réponse de T et du ministère.**

## Ce qui existe, et où

| Où | Ce qui a été constaté |
|---|---|
| data.gouv.fr, jeu « Demande de logement social » (`57066d30c751df29c2dafbba`, page https://www.data.gouv.fr/datasets/demande-de-logement-social) | Seul jeu trouvé en dix recherches. Publié par le « Ministère de la Cohésion des territoires » (créé en 2016), licence `notspecified`, aucune donnée : une seule ressource, un lien vers https://www.demande-logement-social.gouv.fr/statistiques/ |
| Cette adresse | Réponse 200, mais redirigée vers l'accueil du portail (`/index`) : plus de rubrique statistique à cet endroit. L'accueil renvoie vers https://www.data.logement.gouv.fr/statistiques/ |
| https://www.data.logement.gouv.fr/statistiques/ | Rubrique « Statistiques » du portail national de la demande, qui annonce plus de 5 000 rapports issus du système national d'enregistrement. Choix : région (**découpage d'avant 2016**), demandes de mutation (toutes, seules, exclues), format (Excel, PDF), rapport. **Niveau EPCI** : évolution du stock. **Niveau commune** : 15 rapports sur les demandes en cours (ancienneté, âge, taille du ménage, revenus, plafonds de ressources, type de logement recherché…) et 16 sur les demandes satisfaites (même choix, plus le type de logement attribué et le réservataire) |
| Mise à jour affichée | 9 avril 2026. Rapports de **2015 à 2025** (33 par tableau : 11 années, 3 modes de mutation), aucun marqué « obsolète » dans les tableaux listés |
| Catalogue DiDo du SDES | 41 jeux, aucun sur la demande ou les attributions |
| Observatoire des territoires (ANCT) | Deux adresses de recherche essayées (404) : **non vérifié** |
| data.gouv.fr, discussions du jeu | Utilisateurs demandant en 2020, 2021 et 2022 des données structurées par commune ou une mise à jour ; la seule réponse à la demande de structuration est « Oui » (15 avril 2025), sans adresse |
| DREAL, observatoires locaux | Publications en PDF, hors Côte-d'Or ou sans fichier communal : **non examinées** |

### Preuve qu'il n'y a pas d'export direct

- La page des résultats ne contient **aucun lien** vers un fichier (recherche de xls, csv, zip, pdf, json dans les liens :
  aucun) ; elle contient des cases à cocher et un formulaire `POST` vers `/statistiques/envoyer.action`, lié à la session
  (cookie `JSESSIONID` et `jsessionid` dans l'adresse).
- Le résultat du téléchargement est une archive dont le nom porte l'heure (`data-logement_202611211111342.zip`) : ce n'est
  pas une adresse reproductible.
- Les rapports sont organisés par ancienne région : pas de filtre « Côte-d'Or » ni « commune ».

### Comment les quatre fichiers ci-dessous ont été obtenus

À savoir avant de s'appuyer dessus : ils ont été téléchargés **via le formulaire public du site** (recherche, puis six
envois du formulaire : quatre téléchargements et deux changements de taille de page), sans accord préalable de T, avec un User-Agent générique, sans
compte et sans donnée personnelle. Ce n'est ni une API ni une adresse stable. Aucun autre envoi n'a été fait depuis.

## Profil constaté, tranche Côte-d'Or (rapports 2025, mode « prendre en compte toutes les demandes », région Bourgogne)

Quatre archives, 47 à 82 Ko chacune, un classeur .xlsx d'une feuille « Rapport 1 » (4 départements : Côte-d'Or, Nièvre,
Saône-et-Loire, Yonne). Entête du classeur : édité le 31 mars 2026, données du 27 mars 2026. **Aucune note, aucune
définition, aucune licence dans les classeurs.**

| Tableau (code du producteur) | Contenu | Lignes Côte-d'Or | Communes nommées | Lignes « Autres » |
|---|---|---|---|---|
| Tab03-15_C | Demandes en cours par type de logement recherché, fin décembre 2025 | 100 | 61 | 19 |
| Tab03-09_C | Demandes en cours par rapport aux plafonds de ressources, fin décembre 2025 | 100 | 61 | 19 |
| Tab04-15_C | Demandes satisfaites par type de logement attribué, janvier à décembre 2025 | 69 | 33 | 16 |
| Tab04-09_C | Demandes satisfaites par rapport aux plafonds de ressources, même période | 69 | 33 | 16 |

Les lignes Côte-d'Or comprennent une ligne département, 19 lignes d'intercommunalités, les communes et les « Autres ».

Colonnes (noms tels quels, ligne d'entête ; la colonne du territoire n'a pas de titre) :

- Tab03-15_C : `Total`, `Chambre`, `T1`, `T2`, `T3`, `T4`, `T5`.
- Tab03-09_C et Tab04-09_C : `Total`, `=< PLAI`, `> PLAI et =< PLUS`, `> PLUS et =<PLS`, `> PLS`, `RFR non renseigné`.
- Tab04-15_C : `Total`, `T1`, `T2`, `T3`, `T4`, `T5`, `T6`, `T7`, `T8`, `T9 et plus`.
- Sous chaque ligne « nombre de demandes » ou « nombre de ménages logés » : une ou deux lignes de pourcentages
  (`% EPCI`, `% Département`, `% Région`, `% France`), à ne pas lire comme des effectifs.

### Valeurs lues

| | Demandes en cours, fin décembre 2025 | Ménages logés en 2025 | Demandes en cours ≤ plafond PLAI | Ménages logés ≤ plafond PLAI |
|---|---|---|---|---|
| Dijon | 8 422 | 1 592 | 6 178 | 1 240 |
| Montbard | 177 | 88 | 122 | 63 |
| Dijon Métropole | 11 836 | 2 584 | 8 350 | 1 967 |
| Côte-d'Or | 15 088 | 3 765 | 10 452 | 2 773 |
| Bourgogne (4 départements) | 36 078 | 10 856 | 24 700 | 7 860 |
| France | 2 886 367 | 394 138 | 1 823 297 | 277 566 |

Calculs du prototype à partir du tableau, à titre de lecture : demandes en cours pour un ménage logé dans l'année, 5,3 à
Dijon, 2,0 à Montbard, 4,6 à Dijon Métropole, 4,0 en Côte-d'Or ; part sous le plafond PLAI, 73,4 % des demandes et 77,9 % des
ménages logés à Dijon, 69,3 % et 73,7 % en Côte-d'Or. **Un stock de fin d'année et un flux d'une année ne se divisent pas
sans décision** (voir plus bas).

### Ce qu'il faut savoir avant de s'en servir

- **Communes absentes, jamais zéro.** 61 communes sur 698 ont une ligne pour les demandes, 33 pour les logements attribués ;
  les autres sont regroupées par intercommunalité sous « Autres » (ou « Autres Communes »). Aucune règle de nommage n'est
  écrite. Constat : toutes les communes nommées comptent au moins 10 demandes ou ménages logés, sauf **Saint-Rémy**
  (1 demande) : ce n'est pas une règle.
- **Aucun code de commune.** Les noms des 61 communes de Côte-d'Or se rattachent chacun à un seul code (aucun homonyme
  dans le département, vérifié avec la liste de communes 2025) ; ailleurs en France, ce ne serait pas garanti.
- **Détail incomplet par type de logement.** Pour Tab03-15_C, la somme de `Chambre` à `T5` ne fait pas le `Total` sur 74
  lignes du classeur, dont la France : Côte-d'Or 15 046 sur 15 088, Dijon 8 400 sur 8 422, France 2 872 188 sur
  2 886 367. Le classeur ne dit pas ce qui manque (la colonne `T5` n'est pas « T5 et plus »). Les trois autres tableaux
  tombent juste partout.
- **Cases vides.** Dans Tab03-09_C, 58 lignes ont des cases vides, toutes sommables à zéro (le total se retrouve). Aucun
  marqueur de secret dans les quatre fichiers.
- Types de logement non comparables d'un tableau à l'autre : les demandes ont `Chambre` et s'arrêtent à `T5`, les attributions
  vont de `T1` à `T9 et plus`.
- « Toutes les demandes » comprend les **mutations** (locataires du parc social) ; un autre mode les exclut. « Hors
  associations » est dans le titre du rapport.
- Inconnu : si la commune est celle du premier choix, de la résidence ou du logement attribué. Le fichier et le portail ne le
  disent pas. Une notice de la DRIHL (Île-de-France) parle du premier choix, mais elle ne porte pas sur ce tableau.
- Sommes vérifiées sur la Côte-d'Or : communes et « Autres » = intercommunalité, intercommunalités = département.
- Série longue possible (2015 à 2025, un classeur par an) : **non téléchargée, comparabilité non documentée**.

## Licence

- Jeu data.gouv.fr : `notspecified`.
- Portail www.demande-logement-social.gouv.fr : le pied de page (lu sur la page d'erreur de l'adresse
  `/mentionlegal.init`, qui n'existe plus) indique que, sauf mention contraire, les contenus sont proposés sous
  licence `etalab-2.0`. Ce site n'est pas celui des rapports.
- Rapports (data.logement.gouv.fr) : aucune licence trouvée sur la page lue ; mention « © 2016, Ministère du Logement et
  de l'Habitat Durable ».
- **Donc licence non établie pour les rapports.** À demander.

## Contrat proposé (conditionnel, non chargeable en l'état)

Aucun mode d'acquisition existant n'obtient ces fichiers (le mode `url` ne gère ni session ni formulaire). Le bloc
ci-dessous décrit ce que serait le contrat d'un tableau **si** T retient la voie du classeur déposé par le producteur ou d'un
mode à écrire. Il ne doit pas être chargé tel quel. Colonnes nommées ici parce que l'en-tête ne porte pas de titre pour le
territoire : leur position a été lue dans le fichier, pas dans la chaîne.

```yaml
  # Demandes de logement social en cours, par commune et plafond de ressources (note des sources, priorité 1, question
  # « Se loger selon ses moyens ? »). Non chargeable en l'état (mode à écrire, licence à obtenir). À valider par T.
  # Constaté le 21 novembre 2026 : classeur « région Bourgogne » du générateur data.logement.gouv.fr, sans code de
  # commune ; 61 communes nommées sur 698 pour les demandes, les autres regroupées sous « Autres » par intercommunalité.
  - id: S362
    nom: Demandes de logement social en cours par rapport aux plafonds de ressources, par commune nommée (SNE)
    producteur: Ministère chargé du Logement, d'après le système national d'enregistrement (SNE)
    licence: "non établie (à obtenir du ministère chargé du Logement)"
    a_verifier: true
    acquisition:
      mode: rapport_sne  # à écrire, ou dépôt manuel ; le site exige une session et l'envoi d'un formulaire
      page: https://www.data.logement.gouv.fr/statistiques/
      fichier: sne_demandes_plafonds.xlsx
    geographie: communes nommées par le producteur (sans code), anciennes régions ; rattachées par le nom, commune par
      commune, à contrôler
    precision: Demandes en cours à la fin de l'année, mutations incluses, hors associations ; communes non nommées
      regroupées par intercommunalité, jamais mises à zéro ; règle de nommage et commune de rattachement non documentées
    donnees_personnelles: aucune (nombres agrégés par commune), petits effectifs à traiter selon la règle de diffusion
    lecture:
      tableur:
        apres: Total
        lignes_entete: 1
        colonnes: [vide, territoire, mesure, total, plai, plai_plus, plus_pls, pls, non_renseigne, vide2]
      options: {delim: ";"}
    colonnes:
      territoire: {nom: territoire}
      mesure: {nom: mesure}
      total: {nom: total}
      inf_plai: {nom: plai}
      plai_a_plus: {nom: plai_plus}
      plus_a_pls: {nom: plus_pls}
      sup_pls: {nom: pls}
      rfr_non_renseigne: {nom: non_renseigne}
```

Attention, si la lecture est un jour construite : ligne « nombre de demandes » seulement (les lignes `%` ont le même nom de
territoire) ; totaux régionaux et nationaux à écarter ; un nom peut être celui d'une intercommunalité.

**Famille de provenance proposée : `administratif`** (fichier de gestion d'un service de l'État). Libellé de producteur
nouveau : aucun contrat existant n'a le même organisme.

## Vues proposées et leur place (si la source devient disponible)

| Place | Vue | Contenu |
|---|---|---|
| Page du thème Logement | faits | demandes en cours en fin d'année ; ménages logés dans l'année, avec les dates lues dans le fichier |
| Page du thème | répartition | demandes en cours et ménages logés selon les plafonds de ressources (cinq catégories du producteur, dans son ordre), comparés à la Côte-d'Or |
| « L'essentiel » | une répartition compacte | demandes en cours selon les plafonds, comparées à la Côte-d'Or |
| Page du thème | faits, **sans graphique** | demandes en cours pour un ménage logé, seulement si T décide de diviser un stock par un flux |
| Carte, couches | aucune | une commune sur onze (61 sur 698) ne fait pas une couche ; le reste serait une absence, jamais un zéro |
| Analyse | aucune série | 2015 à 2025 non téléchargée, comparabilité inconnue |

Phrases de lecture (modèles, aucune valeur) :

- « {territoire} : {n} demandes de logement social en cours à la fin de {année}, dont {p} % au-dessous du plafond PLAI
  (mutations comprises). »
- « {n} ménages ont été logés en {année}. »
- Commune non nommée : « Le producteur ne nomme pas cette commune : elle est comprise dans « Autres » de {intercommunalité},
  pas à zéro. »
- Rapport (si T le décide) : « {d} demandes en cours pour un ménage logé dans l'année, au {date} : un stock rapporté à un
  flux. »

Seuils : la règle de diffusion du prototype (sous 20 cas, le détail n'est pas publié) s'appliquerait telle quelle.

## À faire décider par T

1. **Attendre ou passer par le formulaire** : demander un fichier ouvert et stable (ci-dessous), ou écrire un mode qui
   utilise le générateur (session, envoi de formulaire, classeur par ancienne région) ? Le second est fragile et demande
   une décision explicite.
2. **Affichage des communes non nommées** : dire « comprise dans Autres », ou ne rien montrer ?
3. **Petits effectifs** : la ligne Saint-Rémy (1 demande) est publiée par le producteur ; la règle du prototype la
   tairait. Aucun seuil n'est tranché ici.
4. **Diviser un stock par un flux** (demandes en cours pour une attribution) : la note le propose ; convenir des dates
   (fin d'année, année pleine), des mutations et de l'année à citer.
5. **Inclure les mutations** ou les exclure (deux modes du producteur).
6. Type de logement : faut-il un comparatif demandes / attributions malgré des catégories différentes et des demandes
   non réparties ?

## Ce qui manque ou bloque, et à qui le demander

À la DGALN (DHUP) ou au GIP SNE, éventuellement par la DREAL Bourgogne-Franche-Comté :

1. Un fichier ouvert (CSV) **par commune avec code INSEE**, par année, à une adresse stable, demandes en cours et demandes
   satisfaites, au moins plafonds de ressources et types de logement.
2. La licence des rapports.
3. La définition de la commune (premier choix, résidence, logement attribué).
4. La règle de regroupement sous « Autres » et les seuils de diffusion.
5. Ce qui manque dans le détail par type de logement (écart au total), et la note de méthode des séries 2015 à 2025.

Tout le reste de la fiche attend ces réponses. Aucune donnée de substitution n'est proposée (RPLS, S360, ne dit ni qui
loge dans le parc ni qui le demande).
