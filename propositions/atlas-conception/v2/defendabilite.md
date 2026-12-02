# Ce qui est décisif, et difficile à reproduire

Exigence 4 bis.4 : dire, pour chaque fonction, si un développeur seul aidé d'une IA la referait en deux jours, et
pourquoi. Les actifs difficiles à reproduire passent en tête de la feuille de route (`03-technique-et-cycles.md`,
3.13). La recherche de fond est dans `recherches/positionnement.md`, sections 7 et 8 (sources citées). Ce document en
tire le classement par fonction.

## Le constat, en trois phrases

1. L'**interface se copie** : une carte des communes sur un fond de l'IGN, une fiche par commune avec des phrases à
   trous, une comparaison à la strate et un graphe d'adhésions tiré de BANATIC se refont en deux jours. C'est à peu
   près le niveau des Fiches territoriales de l'ANCT ou de DataFrance (`positionnement.md`, 8.1).
2. Ce qui ne se copie pas, c'est le **temps humain qualifié accumulé** : contrats tenus, règles relues, liens
   documentés, méthode validée, versions archivées, confiance d'un porteur.
3. Le risque principal n'est pas un éditeur. C'est une **équipe publique** qui étendrait ses fiches sans ces actifs,
   et occuperait la place avec une version plus pauvre mais officielle. La meilleure réponse est de lui proposer ces
   actifs, publiés en données ouvertes (`positionnement.md`, 8.3).

## Fonction par fonction

Verdict : **2 j** = reproductible en deux jours ; **semaines** = reproductible avec du temps de développement seul ;
**actif** = demande du temps humain qualifié ou de la durée, que le code ne remplace pas.

| Fonction (code) | Verdict | Pourquoi | Ce qui la rend défendable |
|---|---|---|---|
| Carte des communes en aplat (PU-CARTE) | 2 j | MapLibre, contours de l'IGN, une couche INSEE | Rien en soi. Sa valeur vient des états et des questions. |
| Sept états de chaque valeur (CH-CALC) | Semaines, puis actif | La règle est simple ; l'appliquer à 104 sources, chacune avec son secret, demande un contrat et des tests par source | 1,56 million de valeurs avec état, fiabilité et raison ; un contrat par source |
| Contrats de sources vérifiés (CH-ACQ) | Actif | Chaque source a des pièges (colonnes, secret, millésime, communes fusionnées) qu'on découvre sur une commune précise, des mois plus tard | 104 contrats, verrous d'empreintes, vérification contre les valeurs réelles |
| Géographie versionnée (CH-REF) | Semaines | Table de passage, contours par millésime | Table de passage de 36 961 codes, dont 1 992 anciens codes ; contrôle H3 |
| Questions par métier et lectures (CH-QUEST) | Actif | Les bonnes questions viennent d'entretiens ; les phrases doivent être comprises sans contresens (H8) | 27 questions écrites ; séances à faire (V2-13) |
| Comparaison aux semblables (PU-DIAG) | Semaines pour le calcul ; actif pour la validation | Un élu conteste ses « semblables » si la méthode n'est ni publiée ni relue | Groupes de 30 pour 99,8 à 100 % des communes ; relecture experte H4 à faire |
| Qui tient la compétence (PU-COMP, LE-COMP) | Actif | BANATIC dit ce qui est déclaré ; la réponse par commune demande des règles de droit par défaut, relues par un juriste, sinon l'erreur engage le porteur | 11 politiques résolues commune par commune ; fondements écrits ; relecture juridique à faire |
| Graphe des acteurs, relations sourcées et graduées (CH-GRAPHE) | Actif | La partie utile (syndicats, conventions, délégations, financements croisés) n'est dans aucune base unique : c'est un travail de documentaliste | 7 familles, 5 degrés de certitude ; 81 relations sur la CC du Montbardois |
| Profondeur historique (CH-PUB, archivage) | Actif, par la durée | Ce qui n'est pas archivé aujourd'hui ne se rattrape pas | À commencer au C0b (3.3) |
| Déclarations des collectivités (AT-CONTRIB) | Actif | Il faut des collectivités qui déclarent, et une modération | Cycle 2 |
| Recherche unifiée (PU-RECH) | 2 j | Index statique | — |
| Frise et séries (PU-TEMPS) | 2 j | Série de population | La profondeur des séries, oui (actif ci-dessus) |
| Exports avec preuve (PU-EXPORT) | 2 j pour le PNG et le CSV | — | L'insertion dans les vrais documents des agents (H14) : un actif d'usage, qui se mesure |
| Kits de documents (ABS, ROB…) | Semaines, puis actif | Le gabarit se fait vite ; la validation par des CCAS et des services financiers prend du temps (H5) | Kit ABS livré ; avis des CCAS à recueillir |
| Calendrier des échéances (C3) | Actif | Chaque échéance doit avoir une base légale vérifiée (H10) | 11 obligations vérifiées sur 43 |
| Confiance : provenance, homologation, accessibilité | Actif | Homologation, audit RGAA, registre des traitements : des procédures, pas du code | Provenance derrière chaque « ? » (existe) |
| Adoption par un porteur public (H13) | Actif | Une décision institutionnelle | À instruire (V2-07) |
| Contexte partagé, dispositions, mode Architecture | Semaines | Du code bien conçu | — |

## Ce que cela change dans l'ordre du travail

1. **Archiver les versions des données dès le cycle 0 bis.** C'est le seul actif qui se perd à chaque jour d'attente.
2. **Lancer les relectures humaines au cycle 0 bis, en parallèle du code** :
   - le juriste sur les circuits de compétences ;
   - l'expert sur les 20 communes (H4) ;
   - le protocole de séances.

   Ces relectures ont des délais extérieurs. Plus elles partent tôt, moins elles bloquent.
3. **Publier les tables de référence en données ouvertes au cycle 1** : compétences résolues, graphe, groupes de
   semblables, avec leur méthode. Une table publiée et tenue devient la référence que les autres réutilisent.
4. **Ne pas investir dans l'interface au-delà de la parité** tant que le porteur n'est pas connu (V2-07). L'interface
   est la partie la plus facile à refaire, et la plus exposée à un passage au DSFR.
5. **Mesurer l'insertion dans les documents (H14) dès le cycle 1** : un export repris dans un dossier de subvention
   prouve l'usage mieux qu'un compteur de visites.
