# Référentiel commun de la version 2

Ce fichier fixe les noms et les codes utilisés par tous les documents de la version 2. Un document qui cite un
utilisateur, un parcours, une capacité ou un cycle utilise le code d'ici. Proposition à valider par T.

## Étages (arbitrage A1)

| Code | Étage | Compte | Contenu |
|---|---|---|---|
| E-PUB | Étage public | Aucun | Toute la lecture et l'analyse à la demande ; fichiers statiques publiés par la chaîne |
| E-ATE | Atelier | Compte ProConnect (cycle 2) | Garder, partager, contribuer ; plus tard, données internes (cycle 4) |

La **frontière du compte** : seul ce qui garde des données (dossier, pièce, déclaration, préférence enregistrée) en
demande un.

## Espaces (arbitrage C1)

| Code | Espace | Rôle |
|---|---|---|
| ES-SALLE | La salle | Carte, questions, objets, analyse, comparaison |
| ES-DOSS | Mes dossiers | Retrouver, partager, reprendre ; produire un document (compte) |
| ES-SM | Sources et méthode | Référentiels, sources, indicateurs, méthodes, qualité, versions |

## Dispositions de la salle (arbitrage C2)

| Code | Disposition | Compte |
|---|---|---|
| DI-EXP | Explorer (par défaut) | Non |
| DI-DIAG | Diagnostiquer et comparer | Non |
| DI-ACT | Acteurs | Non |
| DI-PREP | Préparer | Oui (garde des options et des pièces) |

## Lentilles

| Code | Lentille | Cycle |
|---|---|---|
| LE-COMP | Compétences : qui tient quoi, commune par commune, avec le fondement | 1 (maquettée) |
| LE-FIN | Finances : ratios des comptes, comparaison, projets financés | 3 |
| LE-RISQ | Risques : arrêtés, plans de prévention, zonages | 3 |

## Capacités transversales (disponibles dans toute disposition)

| Code | Capacité | Cycle |
|---|---|---|
| CA-CTX | Contexte partagé : lieu, sélection, question, couche, période, comparaison, disposition ; dans l'adresse | 0 bis |
| CA-RECH | Recherche unifiée (Ctrl K) : lieux, institutions, questions, indicateurs ; plus tard adresses, équipements, élus | 1 |
| CA-CMP | Comparer : semblables, voisines, intercommunalité, choix libre (Maj + clic) ; sans classement | 1 |
| CA-TEMPS | Temps : frise, séries, millésimes ; versions des données | 1 (proposé ; la version 1 disait 2 : V2-34) |
| CA-PROV | Provenance : source, millésime, méthode, état de la valeur derrière chaque « ? » | 0 bis |
| CA-EXPO | Exporter avec la preuve : carte avec légende et source, tableau, lien ; Word ; diaporama | 1 (PNG, CSV, lien), 1 fin (Word), 2 (diaporama) |
| CA-TAB | Voir en tableau : l'équivalent accessible de chaque carte | 0 bis |
| CA-SPAT | Analyse spatiale : distances, populations concernées, isochrones | 2 |
| CA-GARD | Garder : épingler dans un dossier, avec la version des données | 2 (compte) |
| CA-SIGN | Signaler une erreur ; déclarer (collectivités, degré « déclaré dans l'atelier » : V2-31) | 2 (compte pour déclarer) |

## Objets (dossier 2 de la version 1)

Espace : territoire, équipement, infrastructure, service, zonage. Mesure : indicateur, valeur (la population est une
mesure). Institutions : institution, personne (rôle public), mandat, compétence ; « acteur » et « responsabilité »
sont des relations. Droit : réglementation, dispositif, document stratégique. Action : politique publique, projet,
financement, décision, événement, scénario. Ajoutés : dossier, géographie à façon. Les trois natures du jugement
(contrainte, signal, enjeu) suivent la section 2.3 de la version 1.

## Utilisateurs nommés

| Code | Utilisateur | Étage | Priorité (A2) |
|---|---|---|---|
| U1 | Secrétaire de mairie d'une commune de moins de 3 500 habitants | Public | Cycle 1 |
| U2 | Maire ou adjoint | Public, puis atelier | Cycle 1 |
| U3 | Directeur général des services (commune ou intercommunalité) | Atelier | Cycle 1 |
| U4 | Chargé de mission d'une intercommunalité (développement, habitat, mobilité) | Atelier | Cycle 1 |
| U5 | Analyste d'un observatoire ou d'une agence d'urbanisme | Atelier | Cycle 1 |
| U6 | Responsable des finances d'une collectivité | Atelier | Cycle 1 |
| U7 | Sous-préfet d'arrondissement | Atelier | Cycle 2 |
| U8 | Délégué territorial de l'ANCT (le préfet de département) et son équipe | Atelier | Cycle 2 |
| U9 | Agent d'un service déconcentré (DDT, ARS, rectorat) | Atelier | Cycle 2 |
| U10 | Habitant, association, journaliste, étudiant | Public | Servi sans être visé |

## Parcours (dossier 6 de la version 1)

| Code | Parcours |
|---|---|
| P1 | Évaluer l'implantation d'une maison de santé (CC du Montbardois) |
| P2 | Repérer les zones mal desservies par un service (France services, en Côte-d'Or) |
| P3 | Comprendre les conséquences du vieillissement (Montbard) |
| P4 | Trouver les institutions compétentes (les inondations sur un bassin) |
| P5 | Préparer une réunion entre une commune et son intercommunalité |
| P6 | Comparer les capacités financières de communes semblables |
| P7 | Identifier les contraintes d'un projet d'aménagement (une parcelle) |
| P8 | Étudier la mutualisation entre communes |
| P9 | Préparer un arbitrage budgétaire |
| P10 | Suivre les effets territoriaux d'une politique (une commune du programme Petites villes de demain) |
| P11 | Préparer le rendez-vous d'un sous-préfet dans une commune (fiche « rendez-vous », H11) — ajouté en version 2 |

## Questions

Les 27 questions du registre publié (`donnees/sorties/site/cartes/questions.json`, tiré de
`contenus/sous-themes.yaml`), citées par leur identifiant `theme/question` (par exemple `population/ages`).

## Modules

Les 25 modules du schéma d'architecture (`v2/maquettes/architecture.js`), cités par leur code : CH-ACQ, CH-REF,
CH-CALC, CH-GRAPHE, CH-QUEST, CH-PUB, CH-CTRL ; PU-HOTE, PU-CTX, PU-CARTE, PU-PANNEAU, PU-RECH, PU-TEMPS, PU-DIAG,
PU-COMP, PU-EXPORT, PU-SM ; AT-ID, AT-API, AT-BASE, AT-DOSS, AT-CONTRIB, AT-TACHES, AT-OBS, AT-INTERNE.

## Composants d'écran

Les 21 zones de la maquette (attribut `data-zone`) : contexte, ariane, recherche, dispositions, garder, exporter,
questions, lentilles, carte, legende, survol, synthese, explication, exploration, decisions, repartition, tableau,
serie, frise, institution, feuille.

## Familles de codes

Plusieurs documents ont leurs propres séries. Pour éviter les homonymes, chaque série a son préfixe.

| Préfixe | Ce qu'il désigne | Où il est défini |
|---|---|---|
| S001 à S372 | Sources sous contrat | `contrats/sources.yaml` |
| S361 à S368, et leurs suffixes (S363-B, S368-C…) | Fiches de préparation de sources, sans contrat pour S361, S362, S364, S365 et S366 ; suffixes posés par l'inventaire | `inventaire-conservation.md`, 2.4 |
| HC01 à HC126 | Sources hors contrat, à charger ou évoquées | `inventaire-conservation.md`, section 2 |
| H1 à H14 | Hypothèses à valider | `01-fond.md`, 1.4 (v1 : `07`, 7.8) |
| D1 à D12 | Décisions de la version 1 | `../00-synthese.md`. Citées « décision D9 de la version 1 » |
| A1 à E7 | Arbitrages du prompt v2, dont D1 à D6 | `../08-prompt-version-2.md`, section 4. Cités « arbitrage D5 » |
| D3 bis, D5 bis | Sous-questions posées par la version 2 (entrée des élus ; refus des données sensibles) | `decisions-ordonnees.md`, V2-12 et V2-11 |
| [D1] à [D21], [A1]…, [T1]… | Sources documentaires de la recherche sur Claude Code, toujours entre crochets | `recherches/orchestration-claude-code.md`, section 6 |
| V2-01 à V2-49 | Décisions soumises par la version 2 (V2-40 à V2-49 : périmètre fonctionnel du 2 décembre) | `decisions-ordonnees.md` |
| INV1 à INV7 | Tes règles reprises comme invariants (aucune IA, pas de fonction étrangère, pas de reporting, niveau affiché, climat, voisines, coordonnées) | `reponses-aux-lacunes.md`, section 1 |
| AN1 à AN6 | Méthodes d'analyse du moteur (disparités, concentration, densité, croisement, sensibilité, facteurs associés) | `reponses-aux-lacunes.md`, section 2 |
| T0b-01 à T0b-33 | Tâches du cycle 0 bis | `cycle-0-bis.md` |
| G, R, O, N, F, J, V, I suivis d'un numéro | Essais : carte et géographie, recherche, méthode, salle dans le navigateur, faits à vérifier, droit, validation, identité | `plan-essais.md` |
| GF1 à GF12 | Garde-fous automatiques | `developpement-avec-claude.md`, section 7 |
| EM1 à EM26 | Écarts entre la maquette et la spécification | `specification-elements.md`, 6.1 |
| PV1 à PV16 | Points à vérifier de la spécification | `specification-elements.md`, section 7 |
| CT1 à CT9 | Cas de test de référence de la spécification | `specification-elements.md`, 1.8 |
| TR01 à TR69 ; EA01 à EA49 | Travaux construits ; travaux en attente | `inventaire-conservation.md`, 3.1 et 3.2 |
| RA-01 à RA-52 | Trouvailles de la relecture adverse | `relecture-adverse.md` |
| Décision 1 à 62 | Décisions de T dans `ATTENTES.md` | `ATTENTES.md`, section 4. Toujours écrites « décision 45 », jamais D45 |

Les codes de colonne propres à un tableau (par exemple « V1 » pour la version 1, ou « E1, E2 » pour `ELEMENTS_1` et
`ELEMENTS_2` dans la colonne « Où évoquée » de l'inventaire) sont définis en tête de ce tableau et ne servent pas
ailleurs.

## Cycles (ordre de la version 1, revu en version 2)

| Code | Cycle | Changement en version 2 |
|---|---|---|
| C0b | Fondations | S'y ajoutent l'archivage de chaque version des données (l'historique ne se rattrape pas) et le lancement des actifs humains (juriste, expert, séances, porteur) |
| C1 | Lire et relier | Les exports avec preuve (carte, tableau, lien) et l'extrait Word y passent : l'insertion dans les documents des agents est un actif |
| C2 | Analyser et garder | Inchangé : comptes, dossiers, déclarations et signalements (B2), moteur d'analyse, isochrones |
| C3 | Anticiper | S'y ajoutent le calendrier des échéances et les lentilles Finances et Risques |
| C4 | Préparer les arbitrages | Données internes d'un territoire volontaire (A5) |
| C5 | Suivre | Inchangé, conditionné à un porteur public (H13) |

Le détail et le chiffrage sont dans `03-technique-et-cycles.md`.
