# 2. Le design applicatif

Ce dossier comble les lacunes « Design applicatif » du prompt v2. Il s'appuie sur les maquettes (`maquettes/`, livrable
L3), qui en sont la preuve cliquable. La spécification de chaque élément (données, états, gestes, liens, test) est
dans `specification-elements.md`. Les codes renvoient à `referentiel-commun.md`.

## 2.1 Le système de design Atlas, et ce que la version 2 y ajoute

`site/src/lib/atlas.css` reste la référence. La mission ne le modifie pas (`CLAUDE.md`). Les maquettes le lisent tel
quel, sans copie. Ce qui existe :

| Famille de jetons | Jetons | Usage |
|---|---|---|
| Surfaces | `--papier`, `--surface`, `--surface-sourde`, `--carte-fond` | Fond de page, panneaux, zones calmes, fond de carte |
| Encres | `--encre`, `--encre-2`, `--encre-3` | Texte principal, secondaire, discret |
| Filets | `--filet`, `--filet-fort` | Séparateurs, bordures |
| Action | `--action`, `--action-survol`, `--action-fond` | Liens, boutons, sélection |
| États | `--attention-*`, `--fort-*`, `--erreur-*`, `--succes-*` | Signaux, erreurs, confirmations, avec une icône et un texte |
| Données | `--donnees-seq-1` à `5`, `--donnees-div-moins-3` à `plus-3`, `--donnees-cat-1` à `5`, `--donnees-reference`, `--donnees-secret`, `--donnees-sans` | Graphiques et cartes |
| Espacements, rayons, ombre | `--espace-1` à `8`, `--rayon-s/m/l/pilule`, `--ombre-flottant` | Rythme et flottants |
| Polices | `--font-serif` (Source Serif 4), `--font-sans` (Source Sans 3) | Titres et synthèse ; interface |
| Composants | `.at-btn`, `.at-vues`, `.at-puce`, `.at-badge`, `.at-legende`, `.at-tableau`, `.at-ariane`, `.at-flottant`, `.at-recherche`, `.at-signal`, `.at-secret` | Repris tels quels par les maquettes |

**Ce que la version 2 ajoute**. Ce sont des propositions, à faire entrer dans `atlas.css` par le projet de conception.

1. **Les rampes de carte par thème.** Les couches publiées par la chaîne nomment des variables `--carte-<thème>-1` à
   `5` (population, cohésion, économie, logement, services, environnement, institutions), avec une valeur de repli en
   hexadécimal. Ces variables ne sont pas définies dans `atlas.css` : c'est la valeur de repli qui s'affiche. Il faut
   les y déclarer, pour qu'une rampe se règle à un seul endroit.
2. **Les couleurs des porteurs de compétence**, choisies par Claude le 20 novembre, contrôlées pour la vision des
   couleurs, à valider par T (décision 47) :
   - quatre teintes attribuées par coloriage des voisins : `#2a78d6`, `#eb6834`, `#1baf7a`, `#cdb000` ;
   - « la commune elle-même » : `#5f6b78` ;
   - « plusieurs structures », en trois gris.

   La maquette les déclare dans `salle.css`, sous `--porteur-*` et `--plusieurs-*`.
3. **Les palettes catégorielles spéciales** que publie la chaîne :
   - nuances politiques (V2-09) ;
   - taux votés ;
   - occupation du sol ;
   - orientations agricoles ;
   - sphères de l'économie.

   Chacune a sa légende et son libellé de source.
4. **Le hachurage** du secret et du non-diffusé : un motif à 45°, le même sur la carte (`fill-pattern`) et dans la
   légende (`.at-secret`).

## 2.2 La typographie et les trois niveaux de lecture

Le panneau se lit en trois niveaux, les trois blocs de tes documents. La maquette les numérote ①, ② et ③ en petites
capitales.

| Niveau | Ce qu'il contient | Typographie (maquette) | Règle |
|---|---|---|---|
| En-tête | Nature et rattachement (surtitre), nom du lieu, population et groupe de comparaison | Surtitre 12,5 px en capitales ; nom en Source Serif 4, 600, 28/32 px | Toujours visible ; l'action « Entrer » à droite |
| ① Synthèse | La réponse en une phrase, trois chiffres (lieu, intercommunalité, département), la nature de la valeur et sa source | Phrase en Source Serif 4, 18/26 px ; chiffres en Source Sans 3, 600, 22/28 px, chiffres tabulaires | Une phrase écrite par modèle (RG30), jamais plus de trois chiffres |
| ② Explication | Position parmi les semblables, évolution, répartition, qui tient la compétence | Titre 15 px, 650 ; texte 15/22 px ; graphiques compacts (texte 11 px) | Au plus un graphique compact par question (règle en place) |
| ③ Exploration | Méthode, source, millésime, limites, autres couches | Repliée par défaut ; texte 13,5/19 px | Rien n'y est caché qui change le sens d'un chiffre |

Les trois questions de fin (« Où ? Pourquoi ? Quelles décisions ? ») renvoient à des faits. La troisième montre qui
tient la compétence et sur quel fondement. Elle ne recommande rien.

## 2.3 Les palettes : une couleur, un rôle

| Rôle | Palette | Règle |
|---|---|---|
| Une valeur sur un territoire (aplat) | La rampe du thème, 5 classes (`--carte-<thème>-*`) | Une seule couche en aplat ; jamais pour un effectif (sauf arbitrage C3) |
| Un écart à une référence | Divergente (`--donnees-div-*`), gris au centre | Le centre est la référence nommée dans la légende |
| Un porteur de compétence | Quatre teintes de voisinage, plus « soi » et « plusieurs » | Les couleurs distinguent des voisins et ne disent rien d'autre, ce que la légende rappelle |
| Une famille de lieux | Catégorielle (`--donnees-cat-*`) : onze familles (`contenus/acteurs-carte.yaml`) pour cinq teintes catégorielles (`--donnees-cat-1` à `-5`) : des familles partagent une teinte et se distinguent par leur pictogramme (justice et sécurité ; emploi et professions) ; le transport prend la teinte de référence ; les trois familles d'employeurs prennent l'encre neutre (`--encre-2`). Proposé par Claude, à valider par T | Réservée aux lieux ; jamais pour une donnée |
| Un état de la donnée | Hachures (secret, non diffusé), gris `--donnees-sans` (pas de donnée) | Un zéro n'est jamais hachuré ; un secret n'est jamais coloré |
| Un signal | `--attention-*`, `--fort-*`, avec une icône et un texte | Jamais une couleur seule |

La couleur n'est **jamais seule** à porter une information. Les secrets ont un motif. Les relations ont un symbole de
certitude (● § ◐ ≈ ?). Les classes ont leurs bornes écrites dans la légende.

## 2.4 La grammaire d'objets : famille, couleur, pictogramme, numéro

C'est la grammaire de ta référence n° 4.

| Objet | Famille | Couleur | Pictogramme | Numéro |
|---|---|---|---|---|
| Lieu (équipement, service, organisme) | Les familles de `contenus/acteurs-carte.yaml` : collectivité, État, justice, sécurité, social, emploi, professions, employeurs privés, publics et de l'économie sociale, transport… | Catégorielle, cinq teintes pour onze familles (voir 2.3) | Celui du type (registre `types`), sur un rond de la couleur de famille ; c'est le pictogramme qui distingue deux familles de même teinte | Un numéro dans la liste du panneau, repris sur la carte quand les lieux sont peu nombreux (au plus 20 visibles) |
| Institution | La nature juridique (commune, groupement, département, région, État, établissement) | Aucune couleur propre ; sur la lentille, la couleur de son ressort | Le blason ou le logo, si la licence le permet (décision 51) | — |
| Relation | Les sept familles de `contenus/reseau.yaml` : gouvernance, compétence, hiérarchie, contrôle, argent, contrat, présence | Le trait (plein, tireté, pointillé) d'abord, la couleur ensuite | Le symbole de certitude | — |
| Valeur | Les sept états (RG17) | La classe, ou les hachures | Le badge de nature (« Statistique publique ») | — |

## 2.5 Le langage visuel validé et les décisions 43 à 61, portés sur la nouvelle carte (arbitrage C5)

| Décision ou acquis | Ce qu'elle était | Ce qu'elle devient sur MapLibre | Où le voir |
|---|---|---|---|
| 43 Sept principes (« dense mais ordonné, tout se lit ensemble, sigles officiels ») | Règles de la carte tactique | Règles de la salle : une couche en aplat, au plus une couche de symboles, des calques de périmètre ; sigles officiels dans les légendes | Maquette, Explorer |
| 44 Lieux du thème | Registre `acteurs-carte.yaml` | Calque « Lieux de la question », filtré par les types d'organismes de la question ; ronds de la couleur de famille | Maquette, calques |
| 45 Questions de chaque thème | Registre `sous-themes.yaml` | Le rail des questions et la recherche ; 27 questions (V2-18) | Maquette, rail |
| 46 Carte seule, bandeau, infobulles | Pas de défilement, étiquettes discrètes | Pas de défilement à 1 440, 1 000 et 375 px (mesuré) ; le survol se lit dans un flottant fixe, pas sur la carte | Maquette, survol |
| 47 « Qui tient la compétence » | Mode de lecture de la carte | Lentille LE-COMP : aplat des porteurs, légende par structure, fondement en droit quand rien n'est déclaré | Maquette, Acteurs |
| 48 Fiche ancrée | Fiche à côté du lieu | La fiche d'objet unique, dans le panneau ; le lieu reste allumé sur la carte | Maquette, panneau |
| 49, 50 Fenêtre « Acteurs », fenêtre liée au thème | Fenêtre à cinq questions | Disposition DI-ACT : fiche d'institution, relations par famille et par certitude | Maquette, Acteurs |
| 51 Blasons et logos | Vignettes | En-tête de la fiche, avec l'auteur et la licence ; relecture juridique avant l'ouverture publique | Spécification, zone `institution` |
| 52 à 61 Sources nouvelles (France Travail, bailleurs sociaux, naissances, migrations, fiscalité, comptes OFGL, SIRENE) | Vues par thème dans la carte | Couches des questions ; leurs vues détaillées réécrites en spécifications d'analyse (C2) | `03-technique-et-cycles.md`, 3.4 |
| Maquettes isométriques et socles (867 lieux, 779 photos) | Lieux posés en volume | Vignette du lieu dans sa fiche et dans la liste. Sur la carte, au zoom 13 et plus : la miniature sur son socle, en icône MapLibre. En dessous : un rond de la couleur de famille. | À essayer (`plan-essais.md`, essai G5) |
| Bandeau de contexte | Bandeau haut | En-tête de contexte : lieu, période, « comparé à », disposition, garder, exporter | Maquette, en-tête |

## 2.6 La grammaire d'interaction, vérifiée contre le comportement actuel

Trois règles :

- pas de double-clic ;
- pas de geste sans équivalent visible ;
- le survol n'est jamais nécessaire (au toucher, il n'existe pas).

| Intention | Souris | Clavier | Toucher | Aujourd'hui (`SalleDesCartes.svelte`) | Changement |
|---|---|---|---|---|---|
| Sélectionner un territoire | Clic | Flèches : passer à la commune voisine dans la direction, la carte ayant le focus | Toucher | Un clic sur un territoire **y entre** directement (navigation, lignes 738 à 749) | Le clic sélectionne seulement : le panneau montre la réponse, rien ne bouge |
| Changer de lieu (entrer) | Bouton « Entrer » du panneau | Entrée | Bouton « Entrer » de la feuille du bas | Clic | Un geste explicite ; il ajoute une entrée à l'historique, et le retour arrière fonctionne |
| Ajouter à la comparaison | Maj + clic, ou bouton « Comparer » | Maj + Entrée, ou bouton | Bouton « Comparer » | — | Nouveau |
| Déplacer la carte | Glisser | Maj + flèches | Glisser à un doigt | Flèches (lignes 941 à 948) | Les flèches seules passent aux voisines ; Maj + flèches déplacent la carte |
| Zoomer | Molette, sans Ctrl (ta règle) ; boutons + et − | + et − | Pincer | Molette, + et − | Inchangé ; double-clic désactivé |
| Recadrer | — | 0 | — | 0 | Inchangé |
| Allumer une classe | Clic sur la ligne de légende ou la barre | Tab puis Entrée | Toucher | — | Nouveau ; un second clic éteint |
| Ouvrir un lieu (équipement) | Clic sur le rond | Liste des lieux dans le panneau, Tab puis Entrée | Toucher | Clic (`choisirLieu`) | Inchangé ; son ressort s'allume |
| Changer de disposition | Onglets | Tab puis flèches dans la liste d'onglets | Liste déroulante | Chiffres 1 à 7 (modes), actifs sur toute la page | Quatre dispositions ; les raccourcis chiffrés restent, annoncés dans l'aide, actifs seulement au focus de la carte ou du panneau (critère WCAG 2.1.4 ; proposé, V2-30) |
| Afficher ou masquer les lieux | Bouton « Lieux » | Tab puis Entrée ; `l` au focus de la carte | Bouton | `l` sur toute la page (`basculerLieux`, `SalleDesCartes.svelte`, lignes 939 et 940) | Gardé ; `l` seulement au focus de la carte (V2-30) |
| Changer de lecture (compétences ou question) | Lentille « Compétences » | Tab puis Entrée ; `c` au focus de la carte | Bouton | `c` sur toute la page (`changerLecture`, mêmes lignes) | Remplacé par la lentille (V2-37) ; `c` seulement au focus de la carte (V2-30) |
| Fermer, effacer | — | Échap : ferme ce qui est ouvert, puis vide la sélection | Bouton « fermer » | Échap (même ordre) | Inchangé |
| Rechercher | Clic sur le champ | Ctrl K ; « / » au focus de l'en-tête (V2-30) | Toucher le champ | Champ de l'en-tête sur toutes les pages (communes, intercommunalités, indicateurs, thèmes ; `+layout.svelte`, ligne 49) ; « / » sur toute la page | Nouveau : Ctrl K, les questions et les institutions dans l'index |
| Panneau du téléphone | — | — | Tirer la poignée : trois hauteurs (basse, moyenne, haute) | Feuille du bas | Inchangé ; la poignée est aussi un bouton |

## 2.7 Les quatre dispositions (arbitrage C2)

La charpente ne bouge pas : contexte en haut, rail à gauche, carte au centre, panneau à droite, temps en bas. Seuls le
panneau et ce qui est mis en avant changent.

| Disposition | Carte | Panneau (largeur à 1 440 px) | Mis en avant | Sortie |
|---|---|---|---|---|
| DI-EXP Explorer | Dominante ; la couche de la question | Synthèse, explication courte, trois questions (420 px) | Recherche, questions | Carte PNG, lien |
| DI-DIAG Diagnostiquer et comparer | Couche de la question ; classes allumables | Répartition reliée aux classes, tableau des territoires comparés sans classement, série (jusqu'à 640 px) | Frise, comparaison | Tableau CSV ; extrait Word (C1 fin) |
| DI-ACT Acteurs | Lentille compétences : qui tient la politique choisie | Fiche d'institution ou « qui tient quoi » dans la commune (480 px) | Liste des politiques | Matrice des responsabilités (C1) |
| DI-PREP Préparer (compte) | Le lieu et ses contraintes | Options, critères et poids de l'utilisateur, pièces | Dossier | Note de décision (C2, puis C4) |

La version 1 en proposait sept. Ce qu'elles deviennent :

- « Comparer » rejoint « Diagnostiquer » : on compare pour diagnostiquer.
- « Finances » devient une lentille (LE-FIN).
- « Suivre » attend des données internes (C5).

## 2.8 La première utilisation

| Situation | Ce que voit l'utilisateur | Ce qu'il ne voit pas |
|---|---|---|
| Arrivée sans contexte (adresse nue) | La Côte-d'Or en aplat sur la question par défaut ; le champ de recherche avec le texte « Votre commune, une institution, une question… » ; trois exemples cliquables sous le champ (une commune, une intercommunalité, une question) | Ni visite guidée, ni fenêtre d'accueil, ni demande de compte |
| Arrivée par un lien partagé | Exactement la vue partagée : lieu, question, couche, sélection, disposition. Le bandeau de contexte dit ce qui est montré. | — |
| Arrivée depuis un moteur de recherche (fiche statique d'une commune) | La fiche publique, avec « Ouvrir dans la salle » qui garde le lieu | — |
| Premier survol, premier clic | Une ligne d'aide fixe, toujours à la même place : « Clic : choisir. « Entrer » : y aller. Maj + clic : comparer. », avec le lien « Aide au clavier » (`specification-elements.md`, 4.8) | Rien n'est mémorisé d'une visite à l'autre : une préférence enregistrée demande un compte (A1). Donc ni « ne plus afficher », ni bandeau de cookies |
| Écran trop petit, ou WebGL 2 absent | Le tableau équivalent (CA-TAB), avec la même question et le même lieu | Un écran blanc |

## 2.9 L'étage public

Tout ce qui ne garde rien est public, sans compte (A1) :

- la salle, dans les trois dispositions sans compte ;
- les fiches statiques de chaque commune et de chaque intercommunalité, indexables ;
- Sources et méthode ;
- tous les exports.

**Rien de personnel n'y figure** (RG31), sauf les élus dans leur fonction publique, tels que l'État les publie (nom,
fonction, dates, commune). Chaque élu a sa source, la date de la publication lue et le chemin de rectification
(`recherches/verifications-identite-hebergement-droit.md`, section 4).

**Aucun classement** n'y figure (RG20). Les tableaux suivent l'ordre choisi par l'utilisateur, et la colonne du lieu
choisi est marquée, pas son rang.

## 2.10 Les exports

Chaque export porte sa **preuve** :

- la source et son code ;
- le millésime ;
- la méthode (un lien vers Sources et méthode) ;
- la date de l'export ;
- la version des données ;
- l'adresse de la vue, qui la reproduit.

| Export | Format | Contenu | Cycle | État |
|---|---|---|---|---|
| Carte | PNG | La carte, sa légende, son titre, sa source, l'échelle | C1 | Réel dans la maquette |
| Tableau | CSV (UTF-8, séparateur point-virgule) | La couche sur toutes les communes, avec l'état de chaque valeur en clair | C1 | Réel dans la maquette |
| Lien | Adresse | Le contexte complet | C1 | Réel dans la maquette |
| Extrait de diagnostic | Word (.docx) | La synthèse, les trois chiffres, le graphique, le tableau comparé et les sources, en paragraphes modifiables | C1 fin | `docx.js` existe dans le site ; désactivé dans la maquette |
| Fiche « rendez-vous » | Word et PDF, une page | P11 | C2 | Proposé |
| Diaporama | PowerPoint (.pptx), une diapositive par carte | Pour le conseil municipal ou communautaire | C2 | Proposé |

## 2.11 L'accessibilité

Le RGAA 4.1 s'impose quel que soit le porteur public (`recherches/positionnement.md`, section 9). Un audit externe a
lieu avant l'ouverture.

| Exigence | Ce que fait la maquette | Ce qui reste |
|---|---|---|
| Focus visible | Contour de 3 px aux couleurs de l'action | Audit |
| Lien d'évitement | « Aller à la carte » | — |
| Carte au clavier | Flèches entre voisines, Entrée, Échap, + et − | Annonce de la commune atteinte (fait : zone `aria-live`) ; test avec un lecteur d'écran |
| Équivalent de la carte | « Voir la carte en tableau » : un tableau triable, lisible au clavier | — |
| Annonce des changements de contexte | Zone `aria-live="polite"` : « Montbard sélectionnée », « Disposition : Acteurs » | Vérifier avec NVDA et VoiceOver |
| Zoom à 200 % | À 200 % sur un écran de 1 440 px, la page fait 720 px de large et prend la mise en page du téléphone, sans défilement horizontal (même règle que la capture à 375 px) | Mesurer avec le zoom du navigateur |
| Mouvement réduit | `prefers-reduced-motion` : pas d'animation de vol, pas de transition de la feuille | — |
| Couleur jamais seule | Hachures, symboles de certitude, bornes écrites | — |
| Cibles tactiles | 44 px au moins pour les boutons principaux (`.at-btn`) ; 36 px pour les compacts | Vérifier les puces du rail |

## 2.12 La frontière du compte

| Geste | Sans compte | Avec un compte |
|---|---|---|
| Lire, chercher, comparer, changer de disposition | Oui | Oui |
| Exporter (carte, tableau, lien, Word) | Oui | Oui |
| Signaler une erreur | Oui | Oui, avec le suivi de la réponse |
| Garder dans un dossier, reprendre, partager | Non : l'état « permission » explique pourquoi et propose de copier le lien | Oui |
| Préparer (options, critères, poids) | Non : idem | Oui |
| Déclarer pour sa collectivité | Non | Oui, avec une habilitation (V2-12) |
| Données internes | Non | Cycle 4, territoire volontaire |

**L'état « permission »** ne mène jamais à un refus. Le bouton « Garder » ouvre une explication : ce que garder
permet, pourquoi il faut un compte, ce qu'on peut faire sans (copier le lien, exporter). La maquette la montre
(disposition Préparer).

## 2.13 Les maquettes (livrable L3)

| Maquette | Adresse (serveur local, configuration « atlas-v2 ») | Vérifié |
|---|---|---|
| La salle, Explorer, 1 440 px | `maquettes/salle.html?d=explorer&t=population&q=ages&c=indice-de-vieillissement&s=21425` | Pas de défilement ; aucune erreur |
| La salle, Diagnostiquer et comparer, 1 440 px | `…?d=diagnostiquer&…` | Idem |
| Fiche d'institution, lentille compétences | `…?d=acteurs&s=e:242101491&l=e:242101491&pol=mobilite` | Idem ; 81 relations nommées, avec leur certitude |
| Qui tient quoi dans une commune | `…?d=acteurs&s=21425&pol=eau` | Idem ; « non déclaré » écrit en clair |
| La salle, 1 000 px | `…?d=explorer&t=cohesion&q=revenus&c=taux-de-pauvrete&s=21425` | Idem |
| La salle sur téléphone, 375 px | Même adresse | Pas de défilement de la page ; feuille du bas ; légende repliable |
| Mode Architecture | `…&archi=1` | Chaque zone porte son module ; un clic ouvre la fiche du module |
| Schéma d'architecture navigable | `maquettes/architecture.html` (ancres `#CH-GRAPHE`…) | 1 440 et 375 px |

Les captures ont été faites avec Chrome sans fenêtre (puppeteer-core, rendu WebGL logiciel). Le partage des
maquettes comme page en ligne (C6) n'est pas fait : il demande de copier `atlas.css` et les polices hors du dépôt.
À faire si tu le souhaites.
