# Registre des obligations : brouillon à valider (lot 17)

Pour T. Rien de ce qui suit n'est publié ni lu par la chaîne de publication. Fichiers :

- `propositions/obligations.yaml` : projet de registre (14 obligations, dont 13 au texte vérifié) ;
- `proto/obligations.py` : moteur pur (F-OBL-01 applicabilité, F-OBL-02 justification, F-OBL-06 fiche d'une
  obligation) ;
- `tests/test_obligations.py` : un jeu de test par règle (au-dessus, en dessous, juste au seuil, donnée absente,
  donnée au secret ou non diffusée), 163 tests verts.

Chaque seuil a été recopié depuis la version en vigueur de l'article sur Légifrance, consultée le 14 novembre 2026
dans le navigateur intégré. Un test vérifie que chaque seuil figure bien dans la citation de l'article. La double
vérification (F-ADM-05) reste à faire : aucune obligation n'est publiable (`publiable: false`).

## Le point bloquant : la population totale n'est pas dans l'entrepôt

La règle sur les seuils réglementaires exige la **population totale en vigueur**. L'entrepôt n'a que la
**population municipale** (indicateur D01, millésime 2023, référentiel S001 ; la série S024 ne porte que PMUN et
PSDC). La mesure `population_totale` du contrat S023 est le total par âge et par sexe du recensement, c'est-à-dire
une population municipale : ce n'est pas la population totale légale, malgré son nom.

Le moteur ne remplace jamais une population par une autre. Résultat : **en règle stricte, toutes les obligations à
seuil de population donnent « à vérifier » pour les 698 communes et les 19 intercommunalités de Côte-d'Or.**

Le registre propose, sans l'appliquer par défaut, une règle de minorant : la population totale est la population
municipale plus la population comptée à part, donc toujours au moins égale. Si la population municipale franchit
déjà un seuil « au moins N » ou « plus de N », la population totale le franchit aussi. Sous le seuil, on ne peut
rien conclure, et le moteur garde « à vérifier ». Avec cette règle, aucune obligation ne peut donner « ne s'applique
pas » sur un critère de population.

Les deux colonnes de résultat ci-dessous montrent ce que change cette proposition : **strict / avec minorant**.

## Communes

Résultats calculés depuis `donnees/entrepot.duckdb` (ouvert en lecture seule). Populations municipales 2023 :
Montbard 4 639, Dijon 161 830, Vitteaux 1 054, Vougeot 150. Abréviations : **AV** = à vérifier localement,
**S** = s'applique, **NS** = ne s'applique pas.

| Obligation | Texte | Seuil (citation) | Donnée exigée, source | Montbard | Dijon | Vitteaux | Vougeot |
|---|---|---|---|---|---|---|---|
| Rapport d'orientation budgétaire | [CGCT L2312-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051731867) al. 3, [L1612-26](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051731792) | non applicable « aux communes de moins de 3 500 habitants » → ≥ 3 500 | population totale ; absente | AV / S | AV / S | AV / AV | AV / AV |
| Rapport égalité femmes-hommes | [CGCT L2311-1-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051731846), [L1612-24](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051731799) | non applicable « aux communes de 20 000 habitants et moins » → > 20 000 | population totale ; absente | AV / AV | AV / S | AV / AV | AV / AV |
| Rapport développement durable | [CGCT L2311-1-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051731848), [L1612-23](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051731801) | non applicable « aux communes de 50 000 habitants et moins » → > 50 000 | population totale ; absente | AV / AV | AV / S | AV / AV | AV / AV |
| Règlement intérieur du conseil | [CGCT L2121-8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000031038627) | « communes de 1 000 habitants et plus » | population totale ; absente | AV / S | AV / S | AV / S | AV / AV |
| Centre communal d'action sociale | [CASF L123-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000031106575) | « toute commune de 1 500 habitants et plus » | population totale ; absente | AV / S | AV / S | AV / AV | AV / AV |
| Commission pour l'accessibilité | [CGCT L2143-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000041587038) | « communes de 5 000 habitants et plus » | population totale ; absente | AV / AV | AV / S | AV / AV | AV / AV |
| Commission des services publics locaux | [CGCT L1413-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045210163) | « communes de plus de 10 000 habitants », si service délégué ou régie autonome | population totale ; absente ; mode de gestion inconnu | AV / AV | AV / AV | AV / AV | AV / AV |
| Conseils de quartier | [CGCT L2143-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000028640661) | « communes de 80 000 habitants et plus » | population totale ; absente | AV / AV | AV / S | AV / AV | AV / AV |
| Taux de logements sociaux (SRU) | [CCH L302-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045214963) | ≥ 3 500 hors unité urbaine de Paris, dans une agglomération ou intercommunalité > 50 000 avec une commune > 15 000 | liste de l'État : S075, `Commune_sru_au_01_01_2026` et `Commune_exemptee_2026_2028` | AV / AV | S / S | AV / AV | AV / AV |
| Plan communal de sauvegarde | [CSI L731-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044375292) | sept critères (plans de prévention, PPI, TRI, sismicité, forêts…) | absents de l'entrepôt | AV / AV | AV / AV | AV / AV | AV / AV |
| Information communale sur les risques (DICRIM) | [C. env. R125-10](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048082447), [R125-11](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048082436) | dix critères et liste préfectorale | absents de l'entrepôt | AV / AV | AV / AV | AV / AV | AV / AV |

Remarques sur ce tableau :

- **Montbard, égalité femmes-hommes, accessibilité** : 4 639 est sous les seuils de 5 000 et 20 000, mais la
  population totale pourrait être un peu plus élevée. On ne peut pas conclure « ne s'applique pas » pour 5 000 sans
  la population totale ; pour 20 000 l'écart est tel qu'un « NS » serait sans risque en pratique, mais rien ne borne
  la population comptée à part dans les textes consultés.
- **SRU, Montbard, Vitteaux et Vougeot** : ces communes ne figurent pas dans le fichier S075 (2 206 communes, celles
  du périmètre étudié par l'État). L'absence d'une commune n'est pas lue comme « ne s'applique pas » (voir
  question 3). En Côte-d'Or, 11 communes sont dans le fichier, toutes soumises et aucune exemptée.
- **Dijon, SRU** : soumise, taux SRU 22,14 % au 1er janvier 2025, taux cible 20 %, non déficitaire (lu dans S075 ;
  le moteur ne reprend pas encore ces trois valeurs dans la justification).

## Intercommunalités

Populations municipales 2023 (somme des communes membres) : CC du Montbardois 9 981, Dijon Métropole 261 178.

| Obligation | Texte | Seuil (citation) | Donnée exigée, source | CC du Montbardois | Dijon Métropole |
|---|---|---|---|---|---|
| Commission des services publics locaux | [CGCT L1413-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045210163) | « EPCI de plus de 50 000 habitants », si service délégué ou régie autonome | population totale ; absente ; mode de gestion inconnu | AV / AV | AV / AV |
| Plan climat-air-énergie territorial | [C. env. L229-26](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051732467) | « EPCI à fiscalité propre regroupant plus de 20 000 habitants » | population totale ; absente | AV / AV | AV / S |
| Programme local de l'habitat | CCH L302-1 (non consulté) | non relevé | — | AV / AV | AV / AV |

## Nombre de territoires par résultat en Côte-d'Or (F-OBL-06)

Pour la fiche d'une obligation : nombres seulement, sans liste ordonnée ni classement.

| Obligation | Strict | Avec minorant |
|---|---|---|
| Rapport d'orientation budgétaire | 698 AV | 18 S, 680 AV |
| Rapport égalité femmes-hommes | 698 AV | 2 S, 696 AV |
| Rapport développement durable | 698 AV | 1 S, 697 AV |
| Règlement intérieur | 698 AV | 73 S, 625 AV |
| Centre communal d'action sociale | 698 AV | 45 S, 653 AV |
| Commission pour l'accessibilité | 698 AV | 14 S, 684 AV |
| Commission des services publics locaux (communes) | 698 AV | 698 AV |
| Conseils de quartier | 698 AV | 1 S, 697 AV |
| Logements sociaux (SRU) | 11 S, 687 AV | 11 S, 687 AV |
| Plan communal de sauvegarde | 698 AV | 698 AV |
| DICRIM | 698 AV | 698 AV |
| Commission des services publics locaux (intercommunalités) | 19 AV | 19 AV |
| Plan climat-air-énergie territorial | 19 AV | 6 S, 13 AV |
| Programme local de l'habitat | 19 AV | 19 AV |

## Questions pour T

1. **Population totale.** Faut-il ajouter une source des populations légales qui porte la population totale (INSEE,
   populations légales 2023 en vigueur au 1er janvier 2026) ? C'est la seule façon d'obtenir « ne s'applique pas »
   sur un seuil de population. Cela touche `contrats/sources.yaml` et la chaîne : hors de ce lot.
2. **Minorant.** En attendant, la règle « population municipale au-dessus du seuil ⇒ s'applique » peut-elle être
   validée ? Elle ne produit jamais « ne s'applique pas ».
3. **SRU, communes absentes du fichier.** Une commune absente du fichier S075 doit-elle rester « à vérifier », ou
   l'absence vaut-elle « ne s'applique pas » ? Il faudrait une preuve que le fichier couvre toutes les communes
   étudiées par l'État.
4. **Millésime.** Le décret d'authentification des populations millésimées 2023 n'a pas été consulté. Le moteur
   sait refuser un millésime non admis (`millesimes_admis`), mais la liste proposée (`2023`) reste à confirmer.
5. **Intercommunalités.** Le rapport d'orientation budgétaire, le rapport égalité et le rapport développement
   durable ont aussi des règles pour les intercommunalités (renvois depuis L1612-23 à L1612-26, articles L5211-36
   et suivants), non consultées. Les ajouter ?
6. **Population d'une intercommunalité.** La somme des populations municipales des communes membres est-elle le
   bon minorant, et la population totale de l'intercommunalité est-elle bien la somme des populations totales des
   communes ?
7. **PCS et DICRIM.** Les critères demandent des zonages (sismicité, radon), des plans de prévention et des plans
   particuliers d'intervention. Faut-il charger ces données (base Gaspar, fichiers PPRN, zonage sismique) ? Et pour
   le PCS, le 6° (« concernée par une zone de sismicité ») couvre-t-il la zone 1, c'est-à-dire tout le territoire ?
8. **Commission des services publics locaux.** Le mode de gestion des services (délégation, régie autonome) n'est
   pas connu nationalement : faut-il garder « à vérifier localement » au-dessus du seuil, comme le prévoit la règle
   « compétence inconnue » ?
9. **Nombre de conseillers et mode de scrutin.** L'article L252 du code électoral, consulté, fixe le seuil de
   1 000 habitants pour le mode de scrutin, mais depuis la loi n° 2025-444 du 21 mai 2025 les communes de moins de
   1 000 habitants votent aussi par listes, qui peuvent compter jusqu'à deux candidats de moins. C'est une règle
   électorale, pas une obligation à produire. Le nombre de conseillers (CGCT L2121-2) est un barème, pas un
   oui ou non. Les deux sortent du moteur à trois résultats : à garder hors du registre ?

## Points non vérifiés

- **Programme local de l'habitat (CCH L302-1)** : texte non consulté, statut `a_verifier`. Le moteur rend toujours
  « à vérifier » pour lui.
- **Décret d'authentification des populations** : non consulté (question 4).
- **Fin des articles longs** : L1413-1 (périodicité des rapports examinés par la commission), L2143-3 (commission
  intercommunale) et L302-5 (au-delà du III) n'ont été lus qu'en partie. Les seuils cités sont dans la partie lue.
- **Périodicité SRU** : la périodicité triennale vient du renvoi à L302-8 dans L302-5 ; L302-8 et L302-6
  (inventaire) n'ont pas été consultés.
- **DICRIM** : R125-10 et R125-11 ne fixent pas de périodicité de mise à jour ; la sous-section n'a pas été lue en
  entier.
- **Fiscalité propre** : le PCAET vise les intercommunalités à fiscalité propre ; on suppose que toutes celles du
  référentiel le sont (communautés et métropoles), à confirmer.
- **Double vérification** : à faire par une seconde personne, article par article, avant tout affichage.
