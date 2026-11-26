# 6. Dix parcours professionnels pour éprouver l'architecture

Chaque parcours suit tes dix points. Les lieux sont réels (Côte-d'Or) ; je ne donne aucune valeur que je n'ai pas
vérifiée. **En gras**, ce qui manque aujourd'hui. La matrice finale (6.11) dit quelles capacités chaque parcours
sollicite : c'est elle qui fixe les priorités du dossier 7.

## 6.1 Évaluer l'implantation d'une maison de santé (CC du Montbardois)

| Point | Contenu |
|---|---|
| Question initiale | Où implanter une maison de santé pour servir le plus d'habitants mal desservis ? |
| Entrée dans Atlas | Recherche « CC du Montbardois », question « Les soins sont-ils proches ? » |
| Données | Accessibilité potentielle aux généralistes et aux infirmiers (S096, S315), carreaux de population (S351), âges à l'IRIS, **équipements de santé géolocalisés (BPE, FINESS)**, routes (BD TOPO) |
| Interactions | Aplat de l'accessibilité par commune → carreaux au zoom → outil « tester un emplacement » : clic sur 2 ou 3 sites candidats |
| Analyses | **Isochrones depuis chaque site**, population couverte et population âgée couverte, différence avec l'offre actuelle |
| Représentations | Aplat → carreaux → isochrones superposées → tableau comparatif des sites |
| Relations révélées | Compétence santé (aucune obligatoire pour la commune) ; ARS ; contrat local de santé s'il existe ; aides (DETR, Fonds vert si éligible) |
| Résultat | Pour chaque site : habitants couverts, écart à l'offre actuelle, contraintes (zonages), aides mobilisables, avec preuves |
| Décisions éclairées | Choix du site ; dossier de subvention |
| Limites | Les médecins ne disent pas s'ils prennent de nouveaux patients ; les temps de trajet ignorent la congestion ; le projet médical compte plus que l'emplacement |

## 6.2 Repérer les zones mal desservies par un service (France services, en Côte-d'Or)

| Point | Contenu |
|---|---|
| Question initiale | Quels habitants sont à plus de 20 minutes d'une France services ? |
| Entrée | Département, question « Les services du quotidien sont-ils proches ? » |
| Données | France services (S311), carreaux (S351), routes |
| Interactions | Choix du service et du seuil → la carte montre les carreaux hors zone → clic sur une zone → communes concernées |
| Analyses | **Isochrones**, population hors zone par commune et par intercommunalité |
| Représentations | Carreaux hors zone ; tableau par intercommunalité |
| Relations | Qui porte chaque France services (commune, intercommunalité, La Poste, association) ; préfecture (labellisation) |
| Résultat | Nombre d'habitants hors zone, où, et qui pourrait porter une antenne |
| Décisions | Demande de labellisation, itinérance |
| Limites | La qualité du service et ses horaires ne sont pas mesurés |

## 6.3 Comprendre les conséquences du vieillissement (Montbard)

| Point | Contenu |
|---|---|
| Question initiale | Que va changer le vieillissement pour la commune et ses partenaires ? |
| Entrée | Montbard, question « Quels âges, quels besoins ? » (existe) |
| Données | Âges (recensement, IRIS), personnes seules, revenus, décès, projections départementales (S322, S323), **établissements pour personnes âgées (FINESS)**, accessibilité aux soins |
| Interactions | Synthèse → explication (évolution depuis 1968, semblables) → lentille acteurs → frise jusqu'en 2070 |
| Analyses | Évolution, écart aux semblables, part des 75 ans seuls par IRIS, projection au département |
| Représentations | Aplat → série → organigramme des responsabilités |
| Relations | Département (autonomie), CCAS, CARSAT, ARS, intercommunalité si elle a l'action sociale d'intérêt communautaire |
| Résultat | Un diagnostic sourcé, et qui fait quoi |
| Décisions | Analyse des besoins sociaux, programmation (logement adapté, portage de repas) |
| Limites | **Pas de projection communale officielle** : on ne fabrique pas de projection locale sans méthode validée |

## 6.4 Trouver les institutions compétentes (les inondations sur un bassin)

| Point | Contenu |
|---|---|
| Question initiale | Qui est responsable de la prévention des inondations ici ? |
| Entrée | Recherche « inondation » → question « Qui gère l'eau et les risques ? » |
| Données | BANATIC (GEMAPI), risques (S116, S117), **zonages de prévention (Géorisques)**, Légifrance |
| Interactions | Lentille compétences « GEMAPI » → clic sur le syndicat → fiche → périmètre en évidence |
| Analyses | Chaîne : commune → intercommunalité (compétence obligatoire) → syndicat (transfert) → État (plan de prévention) |
| Représentations | Carte des compétences, matrice des responsabilités |
| Relations | Toutes documentées, avec leur certitude |
| Résultat | Qui est compétent, qui finance (taxe GEMAPI si votée), qui contrôle |
| Décisions | À qui s'adresser ; préparer une convention |
| Limites | Transferts récents parfois absents de BANATIC ; circuits à relire par un juriste |

## 6.5 Préparer une réunion entre une commune et son intercommunalité

| Point | Contenu |
|---|---|
| Question initiale | Que faut-il savoir avant la réunion de lundi sur la mobilité ? |
| Entrée | Mes dossiers → « Réunion mobilité » (ou le kit « Préparer une réunion », qui existe) |
| Données | Navettes (S314), versement mobilité (S354), lignes (S355), comptes, compétences |
| Interactions | Épingler 5 éléments dans la salle → disposition « Préparer » → exporter |
| Analyses | Flux sortants, desserte, qui est autorité organisatrice, moyens |
| Représentations | Flux, carte des lignes, matrice |
| Relations | Autorité organisatrice, région, opérateurs (marchés) |
| Résultat | Une note de deux pages, sourcée |
| Décisions | Position de la commune en réunion |
| Limites | Fréquentation réelle des lignes inconnue |

## 6.6 Comparer les capacités financières de communes semblables

| Point | Contenu |
|---|---|
| Question initiale | Notre épargne et notre dette sont-elles dans la norme de communes comparables ? |
| Entrée | Commune, disposition « Finances » |
| Données | Comptes OFGL (S151), balances par fonction (S353), taux votés (S363), groupe de 30 semblables |
| Interactions | Ratio choisi → position dans le groupe → série sur 10 ans → détail par fonction |
| Analyses | Écart au groupe sans rang, évolution, capacité de désendettement |
| Représentations | Intervalles du groupe, série, tableau |
| Relations | Strates, dotations (bloquées par une décision de T) |
| Résultat | Une annexe du ROB, prête à coller |
| Décisions | Orientations budgétaires |
| Limites | Budgets annexes ; classement fonctionnel propre à chaque collectivité |

## 6.7 Identifier les contraintes d'un projet d'aménagement (une parcelle)

| Point | Contenu |
|---|---|
| Question initiale | Que peut-on construire ici, et sous quelles contraintes ? |
| Entrée | **Recherche d'adresse (BAN)** → palier de la parcelle |
| Données | **Zones du PLU et servitudes (Géoportail de l'urbanisme), zonages de risques (Géorisques), cadastre**, monuments historiques (S331), consommation d'espaces (S077) |
| Interactions | Clic sur la parcelle → fiche « contraintes » → chaque contrainte renvoie vers son acte |
| Analyses | Intersections parcelle × zonages |
| Représentations | Plan, zonages hachurés |
| Relations | Autorité compétente en urbanisme, architecte des Bâtiments de France si un périmètre s'applique |
| Résultat | La liste des contraintes documentées, avec l'acte et la date |
| Décisions | Faisabilité, consultation à prévoir |
| Limites | Ce n'est pas un certificat d'urbanisme ; documents non numérisés |

## 6.8 Étudier la mutualisation entre communes

| Point | Contenu |
|---|---|
| Question initiale | Quelles communes voisines pourraient partager un équipement ou un service ? |
| Entrée | Intercommunalité, disposition « Acteurs » |
| Données | BANATIC (syndicats existants), équipements (BPE), distances, flux |
| Interactions | Sélection multiple → matrice compétences × communes → carte des équipements |
| Analyses | Doublons d'équipements à moins de X minutes ; syndicats existants |
| Représentations | Matrice, points, isochrones |
| Relations | Adhésions, conventions connues |
| Résultat | Les rapprochements possibles, sans recommandation |
| Décisions | Ouvrir une discussion, créer une entente |
| Limites | Taux d'occupation des équipements inconnu |

## 6.9 Préparer un arbitrage budgétaire

| Point | Contenu |
|---|---|
| Question initiale | Quels investissements prioriser l'an prochain ? |
| Entrée | Mes dossiers → disposition « Préparer » |
| Données | Comptes, obligations à venir, projets subventionnés, **budget et plan pluriannuel internes (pièces locales)** |
| Interactions | Lister les options → poser ses critères et ses poids → regarder la sensibilité |
| Analyses | Multicritère transparent, sensibilité, aides mobilisables pour chaque option |
| Représentations | Tableau des options, carte de leurs emplacements |
| Relations | Financeurs possibles par option |
| Résultat | Une note d'arbitrage avec les hypothèses de l'auteur |
| Décisions | Le choix revient aux élus |
| Limites | Sans données internes, seule la partie publique est éclairée |

## 6.10 Suivre les effets territoriaux d'une politique (une commune du programme Petites villes de demain)

| Point | Contenu |
|---|---|
| Question initiale | Qu'est-ce qui a changé depuis l'entrée dans le programme ? |
| Entrée | Commune → « Ce qui a changé depuis » (date d'entrée, S309) |
| Données | Vacance (LOVAC), commerces (SIRENE), logements commencés, population, projets aidés |
| Interactions | Frise : avant / après ; comparaison avec des semblables hors programme |
| Analyses | Évolutions comparées |
| Représentations | Séries, carte des écarts |
| Relations | Programme (ANCT), chef de projet, financeurs |
| Résultat | Un état sourcé des évolutions |
| Décisions | Ajuster le plan d'action |
| Limites | **Une évolution n'est pas un effet** : attribuer un changement au programme demande une méthode d'évaluation, que je ne propose pas d'automatiser |

## 6.11 Ce que les parcours disent de l'architecture

| Capacité | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Contexte partagé et carte multi-échelle | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | 10 |
| Relations et lentille compétences | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | 10 |
| Dossier, épingle, export avec preuve | ● | | ● | | ● | ● | ● | ● | ● | ● | 8 |
| Comparaison aux semblables | | | ● | | | ● | | | | ● | 3 |
| Temps (frise, avant / après) | | | ● | | | ● | | | | ● | 3 |
| Analyse spatiale (isochrones, populations concernées) | ● | ● | | | | | ● | ● | | | 4 |
| Recherche d'adresse et palier de la parcelle | | | | | | | ● | | | | 1 |
| Données à charger (BPE géolocalisée, FINESS, Géorisques, urbanisme) | ● | | ● | ● | | | ● | ● | | | 5 |
| Multicritère, scénarios | ● | | | | | | | | ● | | 2 |
| Données internes | | | | | | | | | ● | (●) | 1 à 2 |

**Ce que j'en conclus** :

- Le **contexte**, la **carte** et les **relations** servent les dix parcours : ce sont les fondations.
- Le **dossier avec preuve** en sert huit : il doit venir tôt, donc les comptes aussi.
- L'**analyse spatiale** en sert quatre, et demande des données à charger d'abord.
- Le **multicritère** et les **données internes** ne servent qu'un ou deux parcours : ils viennent tard.

C'est la base du séquencement du dossier 7.
