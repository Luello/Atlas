# Vérifications : identité, hébergement, droit et sources de T

Recherche documentaire faite à la demande du coordinateur de la version 2 du dossier Atlas, du 26 au 28 novembre 2026,
sur des pages officielles (DINUM, ANSSI, CNIL, DILA, ministères, data.gouv.fr) et, à défaut, sur la presse
spécialisée, dite comme telle. Chaque fait porte son adresse et sa date de consultation. Ce qui n'a pas pu être
confirmé reste **à vérifier**, avec la manière de le confirmer. Aucune page n'est citée au-delà d'une phrase courte ;
tout le reste est paraphrasé. Aucun compte n'a été créé, aucun formulaire rempli, personne n'a été contacté.

Ce document n'est pas un avis juridique : les points de droit (licences, données personnelles des élus, droits
voisins, homologation) sont à faire relire par un juriste ou le délégué à la protection des données du porteur.

Déjà instruit dans le dépôt, et donc seulement recontrôlé ici : le répertoire national des élus (S301 à S305, S343),
BANATIC (S342), les données essentielles de la commande publique (S352), les procédures collectives du BODACC (S372),
les aides DETR et DSIL (S209) et les six fiches de `propositions/preparation-sources/` (S361 à S366).

## Verdicts en un coup d'œil

| Point | Verdict | Change la conception ? |
|---|---|---|
| 1. ProConnect | Ouvert aux collectivités et à l'État par DataPass ; donne le SIRET de l'organisation mais ni la fonction ni la qualité d'élu ; aucune page officielle ne traite des élus ; un porteur privé ne peut l'utiliser que pour des agents publics | **Oui** : registre d'habilitations propre à Atlas, validé par un référent de chaque collectivité ; qualité d'élu déclarée puis validée ; niveau `acr` minimal pour les données internes |
| 2. Hébergement | SecNumCloud n'est légalement exigé que pour l'État, ses opérateurs et six GIP, et seulement pour les données d'une sensibilité particulière ; extension aux collectivités de plus de 30 000 habitants proposée, adoption non confirmée ; homologation RGS, RGPD (analyse d'impact probable), RGAA et droit des archives s'appliquent à un porteur public | **Oui** : l'atelier refuse par règle les données sensibles ; hébergeur qualifiable SecNumCloud si l'ANCT porte ; homologation, analyse d'impact, audit RGAA et avis des archives avant l'ouverture de l'atelier |
| 3. Légifrance | La base LEGI (codes et versions d'articles) est en données ouvertes, sans compte, sous Licence Ouverte, mise à jour chaque jour ; l'API PISTE, gratuite, demande un compte et ses quotas ne se lisent qu'une fois connecté | **Oui, en plus simple** : plus besoin de compte PISTE ; les versions d'articles se calculent hors ligne depuis LEGI |
| 4. BANATIC et élus | Licence Ouverte 2.0 pour les deux ; répertoire des élus republié le 20 novembre 2026, après la dernière acquisition du dépôt ; pas d'avis CNIL propre au répertoire trouvé, mais la CNIL admet la republication pour la transparence du mandat et met en garde contre les profils agrégés et les opinions politiques | **Oui, sur deux points** : recharger S301 à S305 et S343 ; faire examiner les nuances politiques et la piste « les mêmes personnes à plusieurs tables » par un juriste |
| 5. Chantiers de T | BOAMP et Fonds vert ouverts sans compte (Licence Ouverte) ; DECP déjà chargées ; fonds européens : obligation de liste par l'autorité de gestion, mais aucun tableur trouvé pour la Bourgogne-Franche-Comté ; Banque de France : aucune série départementale trouvée ; presse : liens et très courts extraits permis, reprise des titres non établie, conditions RSS média par média | **Oui** : BOAMP et Fonds vert chargeables tout de suite ; défaillances par le BODACC seulement ; titres de presse suspendus à un avis juridique |
| 6. Sources bloquées | Blocages techniques ou de maille toujours vrais (SNE, MaPrimeRénov', santé, REI) ; carte des loyers en attente d'une décision d'affichage ; licence non affichée de l'OFGL (dotations, bases fiscales) probablement levable par le régime général des informations publiques | **Oui, pour S364 et S363 B** : passent de « bloquées » à « à confirmer par un juriste » |
| 7. Licence du code | EUPL 1.2 et MIT sont toutes deux autorisées ; la DINUM recommande par défaut une licence permissive, la réciprocité quand une reprise propriétaire menace l'intérêt général ; code source communicable pour un porteur public | **Non** : le choix EUPL 1.2 reste défendable, à motiver ; séparer du code publié ce qui touche à la sécurité |
| 8. DSFR | Réservé aux sites de l'État ; collectivités hors périmètre et marque de l'État interdite aux autres ; application souple pour un opérateur | **Seulement si l'ANCT porte** : habillage DSFR minimal (marque, en-tête, pied de page) ; sinon le système de design Atlas reste |

---

## 1. ProConnect (ex-AgentConnect et MonComptePro)

**Verdict.** ProConnect convient à l'atelier pour les **agents** des collectivités et de l'État : toute
administration, collectivité comprise, peut l'intégrer, après une demande DataPass validée par la DINUM. Il donne
le nom, le prénom, l'adresse électronique, un identifiant et **le SIRET de l'organisation**, mais **pas la fonction
de la personne** dans l'organisation : il ne dit pas si l'on est maire, adjoint ou agent. **Les élus n'ont pas
d'identité propre dans ProConnect** : aucune page officielle consultée ne les mentionne. Un élu peut en pratique se
créer un compte ProConnect Identité avec une adresse de la mairie (ou par un code envoyé à l'adresse officielle de la
mairie), mais rien ne le distingue alors d'un agent. **Les habilitations d'Atlas (qui voit les dossiers et les
données internes de quelle collectivité) restent donc à gérer par Atlas.** Un porteur **privé** ne peut se servir de
ProConnect que pour des agents publics.

### Faits sourcés

- **Qui peut intégrer le bouton.** Toute administration, y compris une collectivité ; un éditeur peut faire la
  demande pour le compte d'une administration (en nommant son responsable de traitement et son délégué à la
  protection des données) ; une organisation privée peut l'intégrer, mais seulement pour authentifier des
  professionnels de la fonction publique, et les professionnels du privé ne peuvent alors pas s'y connecter.
  https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/eligibilite_installation (consulté le 26 novembre 2026).
- **Démarche.** Identifiants de test délivrés immédiatement sur l'espace partenaires ; implémentation du flux OpenID
  Connect « Authorization Code » ; contractualisation avec la DINUM par DataPass (validation en cinq jours ouvrés en
  moyenne) ; identifiants de production par un formulaire de demarches-simplifiees.fr (cinq jours ouvrés).
  https://partenaires.proconnect.gouv.fr/docs/fournisseur-service et
  https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/datapass-fs (consultés le 26 novembre 2026).
  Formulaire DataPass : https://datapass.api.gouv.fr/agent-connect-fs (non ouvert, non rempli).
- **Ce que demande le DataPass.** Respect du RGPD, plateforme visée (Internet ou réseau interministériel RIE), données
  demandées, et quatre personnes désignées : responsable de traitement (membre de l'organisme demandeur), délégué à
  la protection des données, responsable technique, RSSI. La page ne parle pas d'homologation de sécurité.
  https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/datapass-fs (consulté le 26 novembre 2026).
- **Attributs.** Toujours fournis : `given_name`, `usual_name`, `email`, `uid`, `siret` (14 chiffres) ; ajoutés par
  ProConnect : `sub` (identifiant à utiliser pour reconnaître la personne), `idp_id` (fournisseur d'identité utilisé),
  `organization_label`. Non systématiques et à demander : `roles`, `phone`, `organizational_unit`,
  `belonging_population`, `custom`, `chorusdt`, qui varient d'un fournisseur d'identité à l'autre.
  https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/donnees_fournies (consulté le 26 novembre 2026).
  Le service public de data.gouv.fr présente la même « identité pivot » (nom, prénom, adresse, uid, SIRET) et un accès
  restreint par DataPass : https://www.data.gouv.fr/dataservices/proconnect (consulté le 26 novembre 2026).
- **Niveaux de garantie.** Six niveaux `acr` (de `eidas0` à `eidas3`) ; seuls `eidas2` et `eidas3` supposent un lien
  à l'organisation certifié par une source officielle ; les niveaux inférieurs reposent sur une modération ou une
  déclaration. Un service peut exiger un niveau minimal.
  https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/niveaux-eidas (consulté le 26 novembre 2026).
- **Comment un agent de commune se rattache.** Avec une adresse professionnelle propre à la commune (ou à
  l'intercommunalité) ; une adresse d'un domaine gratuit n'est acceptée que si elle est l'adresse officiellement
  référencée de l'organisation.
  https://proconnect.crisp.help/fr/article/je-travaille-dans-une-commune-ou-une-intercommunalite-quelle-adresse-e-mail-utiliser-7izsnz/
  (centre d'aide officiel de ProConnect, consulté le 26 novembre 2026). Sans adresse au domaine de la structure,
  ProConnect envoie un code de huit lettres à l'adresse officielle de la structure **telle qu'elle figure dans
  l'Annuaire du service public**.
  https://proconnect.crisp.help/fr/article/modifier-ladresse-officielle-de-votre-mairie-ou-collectivite-12qxwsh/
  (consulté le 26 novembre 2026).
- **Vérification d'identité.** Depuis le 28 janvier 2026, ProConnect peut demander une vérification par
  FranceConnect (au plus une fois tous les trois mois), au nom du caractère nominatif des comptes ; elle vise surtout
  les entreprises individuelles et les petites associations à domaine gratuit.
  https://proconnect.crisp.help/fr/article/pourquoi-dois-je-midentifier-avec-franceconnect-1ti7e34/ (consulté le
  26 novembre 2026).
- **Élus.** Aucun des 48 articles de la catégorie « ProConnect Identité » du centre d'aide ne traite des élus
  (https://proconnect.crisp.help/fr/category/proconnect-identite-bvm5vh/, consulté le 26 novembre 2026) ; les pages
  d'éligibilité, de couverture et de données fournies non plus. Un service tiers, l'Annuaire des collectivités
  (collectivite.fr), réserve son espace d'administration aux élus et employés de la commune connectés par ProConnect,
  **plus une accréditation donnée par sa propre équipe** : exemple que l'identité ne suffit pas à établir la qualité
  d'élu (pages « /auth » de collectivite.fr vues dans les résultats de recherche, 26 novembre 2026 ; service privé,
  non officiel).
- **Couverture.** Exclus : étudiants (sauf élèves fonctionnaires), représentants d'entreprises étrangères,
  organisations de Nouvelle-Calédonie et de Polynésie française, associations sans SIRET.
  https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/couverture-proconnect (consulté le 26 novembre 2026).
- **Ordres de grandeur (presse spécialisée).** Environ 50 000 agents de collectivités, surtout des communes, s'en
  servaient en mars 2025 ; toute collectivité peut s'y inscrire avec une adresse professionnelle ou si elle est
  répertoriée par l'INSEE. Localtis (Banque des territoires), 10 mars 2025,
  https://www.banquedesterritoires.fr/proconnect-un-sesame-pour-acceder-des-applications-souveraines (consulté le
  26 novembre 2026).
- **MonComptePro et ProConnect Identité.** Une note de la DINUM présentait MonComptePro comme le fournisseur d'identité
  par défaut quand aucun fournisseur d'administration ne reconnaît la personne
  (https://moncomptepro.beta.gouv.fr/note_clarification_moncomptepro.pdf, vue dans les résultats de recherche, non
  datée). Le centre d'aide nomme aujourd'hui ce rôle « ProConnect Identité ». **À vérifier** : la date exacte du
  changement de nom (sans incidence sur la conception).
- **Indice d'usage.** MonServiceSécurisé, l'outil d'homologation de l'ANSSI, impose ProConnect pour s'y connecter
  (https://avis.monservicesecurise.cyber.gouv.fr/p/utilisation-de-proconnect-obligatoire-pour-se-connecter-a-monservicesecurise,
  vu dans les résultats de recherche le 26 novembre 2026).

### Alternatives

- **FranceConnect** identifie des **particuliers**, pas une personne au titre de son organisation : il ne fournit pas
  de SIRET. Il peut servir de vérification d'identité, pas de preuve de rattachement à une collectivité. (Déduction
  tirée de la page de couverture ci-dessus, qui renvoie les étudiants vers FranceConnect.)
- **Compte local** (adresse et mot de passe gérés par Atlas) : possible pour l'étage public enrichi ou pour les
  personnes hors ProConnect (élus sans adresse de mairie, partenaires), mais Atlas porterait alors seul la sécurité des
  mots de passe, la double authentification et la preuve du rattachement.

### Conséquence pour la conception

1. Garder ProConnect comme porte d'entrée de l'atelier (décision D3 du prompt v2), avec `sub` comme identifiant et
   `siret` comme rattachement à une organisation ; demander `organizational_unit` et `roles` sans compter dessus.
2. **Créer dans Atlas un registre d'habilitations** : un compte ProConnect ouvre l'atelier ; l'accès aux dossiers et
   aux données internes d'une collectivité est accordé par un référent de cette collectivité (ou par le porteur), pas
   déduit du SIRET seul. Exiger un niveau `acr` minimal (au moins `eidas1`) pour les données internes.
3. **Élus** : prévoir qu'un élu se connecte avec une adresse de la mairie, et que sa qualité d'élu soit **déclarée
   puis validée** par le référent, éventuellement rapprochée du répertoire national des élus (nom, commune, fonction).
   Ne jamais déduire la qualité d'élu de la seule identité.
4. Le choix du porteur compte : un porteur **privé** ne pourrait pas ouvrir l'atelier, par ProConnect, à d'autres
   publics que les agents publics.

### À vérifier, et comment

- Si un élu sans adresse de mairie peut se rattacher à sa commune dans ProConnect Identité, et comment la modération
  le traite : question écrite au support partenaires (`support.partenaires@mail.proconnect.gouv.fr`) **par le porteur,
  pas par Claude**.
- Si le scope `roles` peut porter une fonction d'élu pour une collectivité : même question.

### Décision à soumettre à T

- **D3 bis.** Les élus entrent-ils dans l'atelier par ProConnect avec une adresse de la mairie et une habilitation
  validée par un référent de la collectivité (proposition), ou par un compte local d'Atlas ?

---

## 2. Hébergement et obligations

**Verdict.** Aucun texte n'impose aujourd'hui un hébergeur qualifié SecNumCloud **pour Atlas tel qu'il est conçu**,
quel que soit le porteur, tant que l'atelier ne reçoit pas de « données d'une sensibilité particulière ». L'obligation
légale (article 31 de la loi SREN, décret du 14 avril 2026) vise l'État, ses opérateurs et une liste de GIP, pas les
collectivités ; une proposition de loi qui l'étendrait aux collectivités de plus de 30 000 habitants est en cours,
**adoption non confirmée**. En revanche, **quatre obligations s'appliquent dès qu'un porteur public ouvre l'atelier** :
homologation de sécurité (RGS), RGPD avec très probablement une analyse d'impact, accessibilité (RGAA, déclaration,
sanctions) et, pour les dossiers des collectivités, le **droit des archives publiques** (à vérifier). Le choix du
porteur change surtout la doctrine applicable (État) et l'accès à ProConnect (privé).

### Faits sourcés

- **Doctrine « cloud au centre ».** Circulaire de la Première ministre n° 6404/SG du 31 mai 2023 (publiée le 1er juin),
  qui actualise la circulaire n° 6282-SG du 5 juillet 2021 ; adressée aux membres du Gouvernement, donc aux
  administrations de l'État et, par leur tutelle, à leurs opérateurs ; elle précise quelles données doivent aller sur
  un cloud interne de l'État ou une offre qualifiée SecNumCloud. https://www.legifrance.gouv.fr/circulaire/id/45446
  (fiche Légifrance, consultée le 27 novembre 2026 ; le texte intégral, en PDF, n'a pas été relu ici : **à
  vérifier** pour le détail des critères).
- **Article 31 de la loi SREN et son décret.** Décret n° 2026-272 du 14 avril 2026 (NOR PRMJ2603578D) et arrêté du
  même jour sur les dérogations (NOR PRMJ2603774A) : publics concernés, les services de l'État, ses opérateurs et des
  GIP ; liste de six GIP, dont celui du système national d'enregistrement de la demande de logement social. Résumé et
  liens vers le Journal officiel :
  https://blog.landot-avocats.net/2026/04/19/deux-textes-sur-les-donnees-sensibles-de-certains-gip/ (blog d'avocats,
  consulté le 27 novembre 2026). Les données visées réunissent deux critères (relever d'un secret protégé par la loi ou
  des missions essentielles de l'État, et une violation qui porterait atteinte à l'ordre public, la sécurité, la santé,
  la vie des personnes ou la propriété intellectuelle), définis dans un vademecum de l'État ; les collectivités ne sont
  pas visées ; les projets engagés avant le décret ont au plus dix-huit mois pour migrer si une offre conforme existe.
  Localtis, 16 avril 2026,
  https://www.banquedesterritoires.fr/secnumcloud-6-gip-assujettis-les-donnees-sensibles-enfin-definies (consulté le
  27 novembre 2026). La fiche technique de la direction des affaires juridiques de Bercy (6 mai 2026) n'a pas pu être
  lue (accès refusé à l'outil) : **à vérifier** sur economie.gouv.fr.
- **Extension aux collectivités, en cours.** Proposition de loi sur la sécurisation des marchés publics numériques,
  déposée au Sénat le 7 octobre 2025 et adoptée par lui ; en commission des lois de l'Assemblée le 25 février 2026, le
  rapporteur y a ajouté l'extension de l'article 31 aux régions, départements, communes et intercommunalités de plus de
  30 000 habitants ; séance publique annoncée pour le 26 mars 2026. https://www.senat.fr/leg/ppl25-008.html et
  https://www.assemblee-nationale.fr/dyn/17/textes/l17b2258_proposition-loi.pdf (vus dans les résultats de recherche
  le 27 novembre 2026) ;
  https://www.banquedesterritoires.fr/les-collectivites-locales-bientot-obligees-dutiliser-un-cloud-souverain-pour-leurs-donnees
  (Localtis). **À vérifier** : vote définitif et promulgation, sur le dossier législatif de l'Assemblée (texte
  n° 2258, rapport n° 2522) ou sur Légifrance. Aucune trace de promulgation n'a été trouvée.
- **Offres qualifiées SecNumCloud.** La liste qui fait foi est celle de l'ANSSI (https://cyber.gouv.fr/secnumcloud et
  le catalogue des produits et services qualifiés) ; ces pages n'ont pas pu être lues par l'outil (contenu affiché par
  script). Les décomptes de la presse divergent (de huit à dix-sept prestataires selon les sources et les dates).
  **À vérifier** sur cyber.gouv.fr au moment du choix ; aucun fournisseur n'est recommandé ici.
- **Homologation de sécurité (RGS).** Le décret n° 2010-112 du 2 février 2010 fixe les règles de sécurité des systèmes
  d'information des **autorités administratives** au sens de l'ordonnance n° 2005-1516 ; son article 5 impose à
  l'autorité d'attester formellement auprès des utilisateurs que le système est protégé (c'est l'homologation) et,
  pour un téléservice, de rendre cette attestation accessible aux usagers.
  https://www.legifrance.gouv.fr/loda/id/JORFTEXT000021779444 (consulté le 27 novembre 2026). Les collectivités sont
  des autorités administratives au sens de cette ordonnance d'après les guides publics trouvés (**à vérifier** sur
  l'article 1er de l'ordonnance). L'ANSSI propose MonServiceSécurisé pour conduire l'homologation, avec connexion par
  ProConnect (point 1).
- **RGPD et analyse d'impact.** Une analyse d'impact est obligatoire si le traitement figure dans la liste de la CNIL
  (quatorze types, délibération du 11 octobre 2018) ou réunit au moins deux des neuf critères des lignes directrices
  européennes, parmi lesquels le croisement de données, la collecte à grande échelle et l'évaluation ou le profilage.
  https://www.cnil.fr/fr/ce-quil-faut-savoir-sur-lanalyse-dimpact-relative-la-protection-des-donnees-aipd et
  https://www.cnil.fr/fr/liste-traitements-aipd-requise (consultés le 27 novembre 2026). Atlas croise des élus nommés
  (répertoire, HATVP, sièges multiples), des titres de presse et des données de tout un département : deux critères au
  moins sont vraisemblablement réunis (croisement, grande échelle). **À faire confirmer par le délégué à la protection
  des données du porteur.**
- **Accessibilité.** Sont soumises les personnes morales de droit public, des organismes privés chargés d'une mission
  de service public ou d'intérêt général, et les entreprises de plus de 250 millions d'euros de chiffre d'affaires ;
  sites, intranets, extranets, progiciels en navigateur et applications mobiles sont visés ; référentiel en vigueur
  RGAA 4.1.2, version 5 annoncée pour fin 2026.
  https://accessibilite.numerique.gouv.fr/obligations/champ-application/ (consulté le 27 novembre 2026). La
  déclaration d'accessibilité dit l'état de conformité (totale, partielle à partir de 50 % des critères, ou
  non-conformité), liste les contenus non accessibles, donne un contact et le recours au Défenseur des droits ; elle
  est accessible depuis toute page, déposée par téléservice et mise à jour à chaque refonte et au plus tard tous les
  trois ans. https://accessibilite.numerique.gouv.fr/obligations/declaration-accessibilite/ (consulté le
  27 novembre 2026). Sanctions : jusqu'à 50 000 euros prononcées par l'Arcom depuis l'ordonnance n° 2023-859 du
  6 septembre 2023
  (https://www.vie-publique.fr/loi/290899-ordonnance-6-septembre-2023-accessibilite-sites-web-publics-renforcee, vu
  dans les résultats de recherche ; montant exact et sanction des obligations déclaratives **à vérifier** sur
  Légifrance). L'**atelier authentifié est couvert** au même titre que l'étage public (intranet, extranet, progiciel).
- **Archives publiques.** Les documents produits par une collectivité dans son activité sont des archives publiques ;
  confier leur conservation, même courante, à un tiers suppose, selon le service interministériel des archives de
  France, un prestataire agréé, une déclaration préalable aux archives départementales et un contrat ; les archives
  définitives ne peuvent pas être externalisées (articles L212-4 et R212-19 et suivants du code du patrimoine).
  https://francearchives.gouv.fr/article/239089582 et
  https://francearchives.gouv.fr/fr/file/9f944896526de43d998efa04d6be0f59e14db632/Externalisation-mutualisation_archivage_2022-04-06_vdef.pdf
  (vus dans les résultats de recherche le 27 novembre 2026, non lus en entier). **À vérifier** : si les dossiers de
  travail et les pièces internes déposés dans l'atelier relèvent de ce régime, auprès des Archives départementales de
  la Côte-d'Or ou du SIAF.

### Ce qui change selon le porteur

| | ANCT (opérateur de l'État) | Une collectivité (département, intercommunalité) | Une structure privée |
|---|---|---|---|
| Doctrine « cloud au centre » | s'applique (tutelle de l'État) | ne s'applique pas | ne s'applique pas |
| Article 31 SREN (données sensibles) | s'applique aux opérateurs pour les données sensibles | non, sauf adoption de la proposition de loi (plus de 30 000 habitants) | non |
| Homologation RGS | oui (autorité administrative) | oui (autorité administrative) | pas en propre ; exigée par les collectivités clientes dans leurs marchés |
| RGPD | responsable de traitement | responsable de traitement ; les autres collectivités peuvent être responsables conjointes | sous-traitant (article 28) ou responsable selon le montage |
| RGAA | oui | oui | oui si mission de service public ou plus de 250 M€ de chiffre d'affaires ; sinon exigé par contrat |
| ProConnect | oui, pour tous les publics professionnels | oui | **seulement pour des agents publics** |
| DSFR (point 8) | application souple pour un opérateur ; marque, en-tête et pied de page probables | hors périmètre : **DSFR et marque réservés à l'État** | **DSFR et marque réservés à l'État** |
| Code source (point 7) | document administratif communicable (organisme de plus de 50 agents) | communicable (collectivité de plus de 3 500 habitants) | aucune obligation légale trouvée |

Sources du tableau : celles des points 1, 2, 7 et 8 ; les lignes « RGPD » et « Homologation » pour une structure
privée sont des déductions à faire valider par un juriste.

### Conséquence pour la conception

1. **Étage public** (données ouvertes, pages statiques) : un hébergement ordinaire en France ou dans l'Union suffit ;
   aucune donnée personnelle hors élus déjà publiés par l'État ; homologation légère.
2. **Atelier** : exclure par conception les données d'une sensibilité particulière (données de santé, données sociales
   nominatives, secrets protégés), ce qui écarte l'obligation SecNumCloud et l'hébergement de données de santé ;
   l'écrire dans les conditions d'utilisation et le contrôler au dépôt. Retenir un hébergeur **qualifiable**
   SecNumCloud si l'ANCT porte Atlas ou si la proposition de loi est adoptée, pour ne pas migrer plus tard.
3. Inscrire dans la feuille de route, avant l'ouverture de l'atelier : homologation (dossier MonServiceSécurisé),
   registre de traitement et analyse d'impact, audit RGAA externe et déclaration, avis des archives sur les dossiers.

### Décisions à soumettre à T

- **D5. Hébergement** : (a) « à instruire » avec le futur porteur, en retenant d'emblée un hébergeur qualifiable
  SecNumCloud pour l'atelier (proposition) ; (b) hébergement ordinaire tant que l'atelier refuse les données
  sensibles ; (c) attendre le porteur.
- **D5 bis.** L'atelier refuse-t-il, par règle écrite, toute donnée personnelle d'usagers et toute donnée de santé ?
  (Proposition : oui.)

---

## 3. Légifrance : API PISTE ou fichiers LEGI

**Verdict.** **Le compte PISTE n'est pas nécessaire** pour ce dont Atlas a besoin (articles du CGCT et des autres codes,
avec leurs versions datées) : la base **LEGI** est publiée en données ouvertes, sans compte, sous Licence Ouverte,
avec une base complète et un incrément chaque soir. L'API reste utile pour une recherche en direct ; elle est
gratuite mais demande un compte, l'acceptation de deux jeux de conditions, et ses quotas ne sont visibles qu'une fois
connecté. La note des sources (« compte requis : accord de T ») peut être levée pour la voie LEGI.

### Faits sourcés

- **Fichiers LEGI sans compte.** Répertoire https://echanges.dila.gouv.fr/OPENDATA/LEGI/ (consulté le 27 novembre
  2026) : une base complète « Freemium » du 8 novembre 2026 (1,2 Go compressés), puis un incrément par jour (de 3 Ko à
  14 Mo), le dernier daté du 26 novembre 2026 au soir.
- **Jeu LEGI sur data.gouv.fr.** Producteur : Premier ministre (diffusion DILA) ; **Licence Ouverte** ; contenu : texte
  intégral consolidé de la législation et de la réglementation nationales, dont les 73 codes en vigueur, avec les
  versions modifiées ou abrogées des articles ; format XML avec sa DTD ; mise à jour affichée le 27 novembre 2026.
  https://www.data.gouv.fr/datasets/legi-codes-lois-et-reglements-consolides (consulté le 27 novembre 2026).
- **API Légifrance.** Accès restreint, gratuit après inscription sur PISTE (https://piste.gouv.fr/registration) ;
  licence des données : Licence Ouverte 2.0 ; appels limités par des quotas par jeton, détaillés sur PISTE seulement ;
  bac à sable sur `sandbox-api.piste.gouv.fr`. https://www.data.gouv.fr/dataservices/legifrance/ (consulté le
  27 novembre 2026). Version stable de l'API depuis le 4 avril 2023 ; licence et conditions rappelées sur
  https://www.legifrance.gouv.fr/contenu/pied-de-page/open-data-et-api (consulté le 27 novembre 2026).
- **Conditions de l'API** (résumé d'une bibliothèque tierce, à confirmer sur le document de la DILA) : conditions
  d'utilisation de l'API en version 1.0 du 15 décembre 2022 ; quotas par seconde, minute ou jour, modifiables par la
  DILA, dépassement signalé par une erreur 429 ; objectif de disponibilité de 95 % par jour en production, aucun pour
  le bac à sable ; obligation de citer la source et la date de dernière mise à jour, interdiction de laisser croire à
  une certification de la DILA après modification.
  https://pylegifrance.github.io/pylegifrance/en/concepts/api-terms-and-quotas/ (consulté le 27 novembre 2026).
  Conditions de PISTE : https://piste.gouv.fr/images/cgu/CGU_open_data_V8.pdf (vu dans les résultats de recherche,
  non lu). **À vérifier** : chiffres des quotas, qui ne se lisent qu'avec un compte.

### Conséquence pour la conception

1. Charger les articles utiles (CGCT, code de l'urbanisme, code de l'environnement, code de l'action sociale…) depuis
   la base LEGI : extraire de l'archive complète les seuls codes utiles, puis appliquer les incréments ; chaque
   article garde son identifiant `LEGIARTI`, ses dates de début et de fin de version et son texte.
2. La question « la règle a-t-elle changé ? » de la fenêtre Acteurs se calcule hors ligne, sans dépendre d'une API ni
   d'un quota ; le lien public pointe vers la page de l'article sur legifrance.gouv.fr.
3. Mention à afficher : source (DILA, Légifrance) et date de dernière mise à jour de la base lue.
4. Coût : une archive de 1,2 Go à lire une fois, puis quelques mégaoctets par jour ; prévoir un analyseur XML et un
   test sur une dizaine d'articles connus du CGCT.

### Décision à soumettre à T

- **Légifrance** : passer par les fichiers LEGI, sans compte (proposition), ou ouvrir un compte PISTE (à créer par T
  lui-même) pour l'API ?

---

## 4. BANATIC et répertoire national des élus

**Verdict.** Les deux sources sont sous **Licence Ouverte 2.0** et leur usage actuel dans le dépôt (S342, S301 à S305,
S343) est confirmé. Deux mises à jour sont à prendre en compte : **le répertoire des élus a été republié le
20 novembre 2026**, après la dernière acquisition du dépôt (11 novembre) ; la **table de passage communes-SIREN** de
BANATIC sur data.gouv.fr date du 12 mars 2025. Sur les données personnelles des élus : **aucun avis de la CNIL propre
au répertoire n'a été trouvé**, mais ses recommandations de juin 2024 aux réutilisateurs donnent expressément comme
exemple légitime la republication de données institutionnelles pour rendre compte de l'exercice du mandat, à
condition de respecter les droits des personnes ; elles mettent aussi en garde contre la **constitution de profils
nominatifs par agrégation de sources**, ce qui touche la piste « les mêmes personnes à plusieurs tables » et les
nuances politiques.

### Faits sourcés

- **BANATIC.** Jeu « Base nationale sur les intercommunalités », DGCL, Licence Ouverte 2.0, fréquence déclarée
  trimestrielle. Ressources : l'export national du site officiel (format xlsx, régénéré le jour même : modifié le
  27 novembre 2026 à 11 h 41 UTC), la correspondance codes communes et SIREN (CSV du 12 mars 2025), et des CSV de
  février 2025 (liste des groupements, adresses, périmètre des EPCI à fiscalité propre, codes et catégories de
  compétences). Contenu : nature juridique, date de création, périmètre, profil financier, coordonnées, compétences
  exercées. https://www.data.gouv.fr/api/1/datasets/5e1f20058b4c414d3f94460d/ (consulté le 27 novembre 2026). Le
  dépôt lit l'export xlsx et la table de passage (`proto/gouvernance.py`).
- **Répertoire national des élus.** Jeu du ministère de l'Intérieur, Licence Ouverte 2.0, fréquence trimestrielle,
  douze fichiers CSV par mandat. Tenu par les préfectures, les hauts-commissariats et le ministère à partir des
  déclarations de candidature ; un élu à plusieurs mandats figure dans plusieurs fichiers. La publication du
  **20 novembre 2026** intègre le renouvellement municipal, communautaire, d'arrondissement et métropolitain de
  mars 2026 ; les fichiers des Français de l'étranger restent au 5 mai 2026. Profession déclarative (PCS 2003). Les
  rectifications se demandent à la préfecture, pas sur data.gouv.fr, et paraissent à la publication suivante. Aucune
  restriction autre que la licence n'est écrite.
  https://www.data.gouv.fr/api/1/datasets/5c34c4d1634f4173183a64f1/ (consulté le 27 novembre 2026).
- **Ce que le dépôt a chargé.** S301 a été acquis le 11 novembre 2026 depuis une ressource du 11 août 2026
  (`contrats/sources.lock.yaml`) ; toutes ses dates de début de mandat sont déjà en 2026 (contrôle local du fichier
  brut, 27 novembre). Le fichier contient date de naissance, catégorie socio-professionnelle et nationalité, que le
  contrat ne garde pas.
- **Cadre de création du répertoire.** Décret n° 2014-1479 du 9 décembre 2014 relatif aux traitements « Application
  élection » et « Répertoire national des élus » (cité par https://www.senat.fr/reglement/pouvoirs_publics29.html, vu
  dans les résultats de recherche le 27 novembre 2026). **À vérifier** : la délibération de la CNIL sur ce décret
  (Journal officiel de décembre 2014) et ce qu'elle dit de la diffusion.
- **Recommandations de la CNIL aux réutilisateurs** (juin 2024). L'intérêt légitime peut fonder la réutilisation, dans
  le respect des droits (rectification en particulier), de données publiées par des sites institutionnels pour rendre
  plus transparentes les conditions d'exercice du mandat des élus ; en revanche, établir des profils nominatifs en
  agrégeant toutes les données en ligne sur une personne relève d'un autre niveau de risque, qui peut exiger le
  consentement ; les réutilisateurs de fichiers de data.gouv.fr doivent suivre leur rythme d'actualisation ; les
  données révélant des **convictions politiques** sont des données sensibles (article 9 du RGPD), traitables seulement
  dans les exceptions prévues. https://cnil.fr/fr/recommandations-reutilisateurs-donnees-internet et le document
  https://cnil.fr/sites/cnil/files/2024-06/recommandations_reutilisateurs_donnees_publiees_sur_internet.pdf (pages
  11, 27 et 33, consultés le 27 novembre 2026).

### Conséquence pour la conception

1. **Recharger S301 à S305 et S343** depuis la publication du 20 novembre 2026, et caler l'acquisition sur le rythme
   trimestriel du producteur (la CNIL demande de suivre ce rythme).
2. Garder la minimisation actuelle (nom, prénom, fonction, dates, commune de rattachement) ; afficher sur chaque page
   d'élu la source, la date de la publication lue et le chemin de rectification (la préfecture).
3. **Piste « les mêmes personnes à plusieurs tables »** et rapprochements avec la HATVP ou la presse : rester sur les
   mandats et fonctions publiques ; ne jamais construire de fiche nominative qui agrège des sources hors mandat
   (presse, réseaux) ; décrire ce choix dans l'analyse d'impact.
4. **Nuances politiques** affichées par la carte (décisions du 15 novembre) : ce sont des informations sur les
   opinions politiques. **À faire examiner par un juriste** : si leur republication relève d'une exception de
   l'article 9 (données rendues publiques par la personne, ou publiées par l'État dans les résultats électoraux), et
   si la nuance attribuée par la préfecture se traite comme l'étiquette choisie par le candidat.
5. BANATIC : **à vérifier**, en comparant au code officiel géographique 2026, que la table de passage du 12 mars 2025
   couvre les communes nouvelles créées depuis ; à défaut, tirer les SIREN des communes de SIRENE (S347).

### Décision à soumettre à T

- Les nuances politiques restent-elles affichées en attendant l'avis d'un juriste, ou sont-elles retirées de l'étage
  public jusqu'à cet avis ?

---

## 5. Chantiers de données de T (lots 10 à 12)

**Verdict.** Quatre des six chantiers ont une voie ouverte, sans compte : **BOAMP** (API ouverte, Licence Ouverte),
**Fonds vert** (liste des projets financés 2023 à 2025, Licence Ouverte 2.0, code commune et bénéficiaire),
**DECP** (déjà chargées, S352) et **fonds européens** (liste des opérations que chaque autorité de gestion doit
publier ; pour la Bourgogne-Franche-Comté, **aucun fichier tableur trouvé**, seulement des documents de comité en PDF).
**Défaillances de la Banque de France** : publiées au niveau national seulement dans les pages lues ; **aucune série
départementale trouvée** ; le BODACC (S372, déjà chargé) reste la voie communale. **Presse locale** : la loi permet les
liens et les mots isolés ou très courts extraits, sans se substituer à l'article ; **la reprise des titres n'est pas
établie comme libre** (le titre peut être une œuvre protégée) et chaque flux RSS a ses propres conditions : à faire
valider par un juriste et média par média.

### Faits sourcés

- **BOAMP.** Jeu « API BOAMP » du Premier ministre (DILA) sur data.gouv.fr, licence « fr-lo » (Licence Ouverte),
  accès ouvert ; contenu : avis d'appel public à la concurrence et résultats de marchés de l'État, des collectivités et
  de leurs établissements, avis de concession ; diffusion deux fois par jour, sept jours sur sept ; mise à jour du
  27 novembre 2026. https://www.data.gouv.fr/api/1/datasets/api-boamp/ (consulté le 27 novembre 2026). L'API
  (plateforme Opendatasoft de la DILA) compte 1 730 770 avis traités le 26 novembre 2026 et porte notamment le
  département (`code_departement`), le type d'avis (`type_avis`), la nature du marché, la famille, la date limite de
  réponse (`datelimitereponse`), l'acheteur (`nomacheteur`) et le titulaire ; sa propre fiche ne renseigne pas de
  licence, mais le site indique Etalab 2.0 sauf mention contraire.
  https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp et
  https://boamp-datadila.opendatasoft.com/explore/dataset/boamp/information/ (consultés le 27 novembre 2026).
  Présentation de l'API : https://echanges.dila.gouv.fr/OPENDATA/BOAMP/DILA_API-BOAMP_Presentation_20220628.pdf (non
  lue). **À vérifier** : quotas de l'API Opendatasoft et présence de noms de personnes (contacts) dans le champ
  `donnees`.
- **DECP.** Le dépôt lit le jeu consolidé de Colmo (Licence Ouverte 2.0, mise à jour quotidienne, 27 novembre 2026),
  construit à partir des données publiées selon l'arrêté du 22 décembre 2022 ; un même marché peut occuper plusieurs
  lignes (titulaires, modifications) ; l'API tabulaire de ce jeu est sur abonnement, les fichiers non.
  https://www.data.gouv.fr/api/1/datasets/608c055b35eb4e6ee20eb325/ (consulté le 27 novembre 2026). Le format en
  vigueur depuis le 1er janvier 2024 fusionne données essentielles et recensement (direction des affaires juridiques
  de Bercy, https://www.economie.gouv.fr/daj/publication-arretes-donnees-essentielles, vue dans les résultats de
  recherche). **À vérifier** : le seuil de publication en vigueur (40 000 euros hors taxes selon l'usage courant, non
  recontrôlé ici).
- **Fonds vert.** Jeu « Fonds Vert - Liste des projets subventionnés » du ministère de la Transition écologique,
  Licence Ouverte 2.0, annuel, mis à jour le 28 juillet 2026 ; dossiers financés en 2023, 2024 et 2025 (pas les refus
  ni les retraits), y compris le Fonds vert biodiversité en 2024 et 2025 ; colonnes : commune et code commune (du
  projet, sinon du porteur), bénéficiaire avec SIRET, montant engagé, démarche (axe en 2023) ; fichiers CSV et XLSX.
  https://www.data.gouv.fr/api/1/datasets/66a215a463a9da4fb801b8cf/ (consulté le 27 novembre 2026).
- **Fonds européens.** Le règlement (UE) 2021/1060, article 49, paragraphe 3, oblige l'autorité de gestion à publier
  la liste des opérations sélectionnées avec des champs obligatoires ; la plateforme Kohesio de la Commission les
  agrège (CSV, XLSX, RDF) sans garantir leur exactitude (https://kohesio.ec.europa.eu/fr/FAQ et
  https://kohesio.ec.europa.eu/fr, vus dans les résultats de recherche le 27 novembre 2026 ; pages non lisibles par
  l'outil). La Normandie publie sa liste sur data.gouv.fr
  (https://www.data.gouv.fr/datasets/liste-des-beneficiaires-feder-fse-ftj-en-normandie-2021-2027, vue) ; pour la
  Bourgogne-Franche-Comté, seuls des ordres du jour et fiches de comités régionaux de programmation en PDF ont été vus
  sur https://www.europe-bfc.eu/ (2025 et 2026). **À vérifier** : la liste de l'article 49 de la région (fichier et
  licence), sur europe-bfc.eu ou auprès de l'autorité de gestion, et la licence des données de Kohesio.
- **Défaillances (Banque de France).** La publication mensuelle de septembre 2026 (mise en ligne le 6 novembre 2026)
  donne 71 139 défaillances en cumul sur douze mois à fin septembre, par secteur et par taille, **sans ventilation
  régionale ni départementale** ; séries sur le portail Webstat.
  https://www.banque-france.fr/fr/statistiques/entreprises/defaillances-dentreprises-2026-09 (consulté le
  27 novembre 2026). Conditions de Webstat : une licence ouverte pour les jeux en accès libre (réutilisation et
  extraction permises, source à citer) et une licence particulière pour d'autres ; vérifier la licence de chaque jeu
  avant extraction ; le texte lu porte encore des marques de version de test.
  https://webstat.banque-france.fr/terms/terms-and-conditions/?flg=fr-fr (consulté le 27 novembre 2026). Les données
  fines passent par le CASD (accès sur autorisation). **À vérifier** : existence d'une série départementale dans
  Webstat (recherche dans le catalogue de séries) ; à défaut, le BODACC (S372) reste la source par territoire.
- **Presse locale.** Le droit voisin des éditeurs de presse (loi du 24 juillet 2019, article L218-2 du code de la
  propriété intellectuelle) ne permet pas d'interdire les actes d'hyperlien ni l'usage de mots isolés ou de très
  courts extraits, sauf si cet usage se substitue à l'article ou dispense de le lire (texte de l'exception lu dans les
  travaux de l'Assemblée nationale, https://www.assemblee-nationale.fr/15/pdf/rapports/r1912-tI.pdf, et sur une page
  tierce qui la rattache à l'article L211-3-1, vus dans les résultats de recherche le 27 novembre 2026). **À
  vérifier** sur Légifrance : numéro et rédaction en vigueur. Deux limites restent ouvertes : un **titre original**
  peut être protégé par le droit d'auteur comme l'œuvre (article L112-4 du même code, non relu ici) ; un **flux RSS**
  n'emporte pas par lui-même d'autorisation de réutilisation, ses conditions sont celles de l'éditeur, à lire média par
  média (la note du lot 10 le prévoyait déjà).

### Conséquence pour la conception

1. **BOAMP** : la rubrique « Ce qui se construit » peut lire les avis en cours par département, sans compte ;
   rattacher l'acheteur par son SIRET (comme S352) ; ne garder ni contact ni nom de personne.
2. **Fonds vert** : source de la rubrique « aides reçues », à la commune, avec la mise en garde du producteur (code
   commune du porteur à défaut du projet) ; le fichier 2023 n'a pas les mêmes colonnes que 2024 et 2025.
3. **Fonds européens** : pas de chargement tant que la liste régionale n'est pas trouvée en tableur ; ne pas lire les
   PDF de comités (ce sont des projets programmés, pas une liste stable).
4. **Défaillances** : garder le BODACC (S372) ; ne pas annoncer de défaillances « Banque de France » au département
   tant qu'une série n'est pas trouvée.
5. **Presse** : garder la règle du lot 10 (lien, nom du média, date) ; **le titre seul est le point à faire trancher**
   par un juriste ; à défaut d'avis, ne montrer que le lien et le nom du média, ou ne retenir que les médias dont les
   conditions autorisent la reprise du titre.

### Décisions à soumettre à T

- **B4. Presse locale** : titres et liens après avis d'un juriste et lecture des conditions de chaque média
  (proposition), ou liens sans titre en attendant ?
- **Lot 11** : charger le BOAMP et le Fonds vert maintenant (proposition, rien ne bloque), et demander la liste des
  opérations FEDER et FSE+ à l'autorité de gestion régionale (par T, pas par Claude) ?

---

## 6. Les six sources bloquées

**Verdict.** Les blocages techniques et de maille restent vrais (SNE, MaPrimeRénov', professionnels de santé, REI
lourd) ; la carte des loyers n'attend qu'une décision d'affichage. **Le blocage « aucune licence affichée » des
dotations (S364) et des bases fiscales de l'OFGL (S363, forme B) est probablement levable** : selon la CNIL et le code
des relations entre le public et l'administration, une information publique se réutilise librement, même sans
licence, à condition de ne pas l'altérer ni la dénaturer et d'en citer la source et la date de mise à jour. C'est à
faire confirmer par un juriste (et, plus simplement, à faire afficher par l'OFGL), mais l'absence de licence n'est pas
en soi une interdiction.

### Faits sourcés

- **Règle générale.** Les informations publiques peuvent être réutilisées par toute personne à d'autres fins que la
  mission de service public qui les a produites ; sauf accord exprès de l'administration, elles ne doivent pas être
  altérées ni dénaturées, et leur source et la date de leur dernière mise à jour doivent être citées ; des droits de
  propriété intellectuelle de tiers peuvent restreindre la réutilisation ; s'il y a des données personnelles, le RGPD
  s'applique. https://www.cnil.fr/fr/comment-reutiliser-les-donnees-diffusees (page du 17 octobre 2019, consultée le
  28 novembre 2026). Article L322-1 du code des relations entre le public et l'administration, cité par
  https://francearchives.gouv.fr/article/28204488 (vu dans les résultats de recherche) ; **à vérifier** sur Légifrance
  (rédaction en vigueur).
- **S364, dotations (OFGL).** Le 28 novembre 2026, la fiche du jeu « Dotations des communes - montants et critères »
  n'a toujours ni licence ni adresse de licence ; éditeur indiqué : DGCL ; dernière mise à jour le 24 août 2026 ;
  27 117 228 lignes. https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/dotations-communes (consulté le
  28 novembre 2026). Le site d'origine de la DGCL n'a pas répondu (délai dépassé ; certificat valable seulement sans
  `www`). Sur data.gouv.fr, le ministère de l'Intérieur avait publié les critères de la DGF 2018 sous Licence Ouverte
  (jeu `5b39f139c751df2a68a61d15`, dernière mise à jour en 2018), ce qui montre l'usage du producteur mais ne couvre pas
  les années récentes. https://www.data.gouv.fr/api/1/datasets/?q=dotation%20globale%20de%20fonctionnement (consulté
  le 28 novembre 2026). **Blocage** : licence toujours non affichée ; **voie ouverte** : régime général des
  informations publiques ci-dessus, à faire confirmer, ou demande d'affichage à l'OFGL.
- **S363, bases et produits (OFGL, forme B).** Même constat : « Fiscalité directe locale 2012-2025 - base simplifiée »,
  sans licence ni éditeur affichés, mise à jour le 6 octobre 2026.
  https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/base-fiscale-simplifiee (consulté le 28 novembre 2026). La
  forme C (REI de la DGFiP, Licence Ouverte 2.0) reste ouverte mais lourde (fiche S363). **Même voie** que S364.
- **S361, carte des loyers.** Aucun millésime 2026 publié au 28 novembre 2026 : le dernier est celui de 2025, publié le
  11 décembre 2025 (Licence Ouverte 2.0). https://www.data.gouv.fr/api/1/datasets/?q=carte%20des%20loyers%20indicateurs%20de%20loyers%20d%27annonce
  (consulté le 28 novembre 2026). Le blocage est une **décision d'affichage** de T (valeur d'un groupe de communes),
  toujours d'actualité ; un millésime 2026 est vraisemblable en décembre (rythme des années passées, non annoncé).
- **S362, demande de logement social (SNE).** Le jeu de data.gouv.fr est inchangé : licence « non spécifiée », une
  seule ressource (lien vers l'ancien portail, signalé en erreur 404), dernière mise à jour le 25 mai 2024.
  https://www.data.gouv.fr/api/1/datasets/57066d30c751df29c2dafbba/ (consulté le 28 novembre 2026). Le blocage
  **technique** (rapports par formulaire à session, sans code de commune) reste entier ; le blocage de licence relève
  sans doute du même régime général que S364 (à confirmer). Fait nouveau sans effet direct : le GIP SNE fait partie des
  six GIP soumis à l'article 31 de la loi SREN (point 2).
- **S365, MaPrimeRénov'.** Aucune donnée communale de l'Anah trouvée dans le moteur de recherche de data.gouv.fr
  (huit résultats, aucun de l'Anah sur les dossiers ; seul un ancien jeu France Relance par département, arrêté en
  février 2021). https://www.data.gouv.fr/api/2/datasets/search/?q=MaPrimeRenov (consulté le 28 novembre 2026).
  **Blocage toujours vrai** ; une recherche ne prouve pas l'absence : seuls l'Anah, la DREAL ou la DDT peuvent le dire.
- **S366, professionnels de santé.** Les jeux de la Cnam sur data.ameli.fr consultés (patientèle, effectifs par secteur
  conventionnel, Optam) sont au département et à la région, sous ODbL ; 12 jeux sur 51 seulement ont pu être lus.
  https://data.ameli.fr/api/explore/v2.1/catalog/datasets?limit=50 (consulté le 28 novembre 2026). Le seul jeu
  communal trouvé sur data.gouv.fr date de 2011 (`53699133a3a729239d203bcf`, Licence Ouverte). **Blocage de maille
  toujours vrai** pour la Cnam ; **voie ouverte déjà notée par la fiche S366** : compter par commune dans l'annuaire
  santé (Licence Ouverte 2.0) sans jamais lire ni publier de nom, en plus de la base permanente des équipements
  (S085).

### Conséquence pour la conception

1. S364 et S363 (forme B) peuvent passer de « bloquées » à « en attente d'une confirmation juridique » ; si elle est
   donnée, la mention « Source : DGCL, diffusion OFGL, données du {date} » suffit, sans modification des valeurs.
2. Les quatre autres restent où elles sont ; aucune ne demande de compte.

### Décisions à soumettre à T

- **S364 et S363 B** : intégrer au titre du régime général des informations publiques après avis d'un juriste
  (proposition), ou attendre que l'OFGL affiche une licence ?
- **S361** : la décision d'affichage reste à prendre ; attendre un éventuel millésime 2026 (les précédents sont parus en
  décembre) ?

---

## 7. Licence du code : EUPL 1.2 ou MIT

**Verdict.** **Les deux licences sont autorisées** pour un logiciel d'administration (liste de l'article D323-2-1 du
code des relations entre le public et l'administration). La doctrine publiée par la DINUM recommande par défaut une
licence **permissive** (comme MIT) et une licence à réciprocité quand une reprise propriétaire menacerait l'intérêt
général, en citant l'AGPL pour un service en ligne ; elle cite l'EUPL 1.2 parmi les licences en français. Le code
source d'une administration est un document administratif : un porteur public devra le publier (collectivité de plus
de 3 500 habitants, organisme de plus de 50 agents), sauf exceptions de sécurité. **Le choix EUPL 1.2 du prompt v2
reste défendable** ; il diffère de la recommandation par défaut, et c'est à motiver.

### Faits sourcés

- **Licences autorisées.** Permissives : Apache 2.0, BSD 2 et 3 clauses, CeCILL-B, **MIT** ; avec réciprocité :
  CeCILL 2.1, CeCILL-C, GPL 3.0 ou ultérieure, LGPL 3.0 ou ultérieure, AGPL 3.0 ou ultérieure, MPL 2.0, EPL 2.0,
  **EUPL 1.2** ; une autre licence doit être homologuée (article D323-2-2).
  https://www.data.gouv.fr/pages/legal/licences (consulté le 27 novembre 2026).
- **Doctrine.** Licence permissive par défaut ; réciprocité conseillée si la réutilisation dans un logiciel
  propriétaire menace l'intérêt général (AGPL citée pour un logiciel en service en ligne) ; EUPL 1.2 ou CeCILL si une
  licence en français est nécessaire. Codes sources communicables : collectivités de plus de 3 500 habitants et
  organismes de plus de 50 agents, code achevé et détenu par l'organisme ; exceptions : secret des affaires, sûreté de
  l'État, sécurité publique, **sécurité des systèmes d'information**, prévention des infractions ; avis de la CADA du
  8 janvier 2015. https://code.gouv.fr/documentation/ (consulté le 27 novembre 2026 ; page longue lue presque en
  entier).
- **Fondement.** La loi pour une République numérique du 7 octobre 2016 a rangé les codes sources parmi les documents
  administratifs communicables (résumé de cabinet d'avocats et de DoRANum vus dans les résultats de recherche). **À
  vérifier** sur Légifrance : articles L300-2 et L312-1-1 du même code (obligation de publication en ligne).
- **À vérifier** : que l'EUPL 1.2 étend la réciprocité à la mise à disposition en ligne d'un logiciel (définition de
  la « distribution ou communication » dans le texte de la licence) ; ce point est la raison d'être du choix EUPL pour
  un service en ligne.

### Conséquence pour la conception

1. Publier le dépôt sous une licence de la liste, avec un fichier `LICENSE` et un en-tête par fichier ; vérifier la
   compatibilité des dépendances (MapLibre, SvelteKit, DuckDB…) avec la licence retenue.
2. Séparer ce qui ne se publie pas (configuration de sécurité, secrets, données internes) du code publié : c'est
   l'exception « sécurité des systèmes d'information ».
3. Les données publiées restent sous Licence Ouverte 2.0 (ou ODbL quand la source l'impose) : la licence du code ne
   s'applique pas aux données.

### Décision à soumettre à T

- **D6. Licence du code** : EUPL 1.2 (réciprocité, y compris en ligne si le point ci-dessus se confirme ; choix du
  prompt v2) ou MIT (recommandation par défaut de la DINUM, réutilisation la plus large) ?

---

## 8. Système de design de l'État (DSFR)

**Verdict.** **Le DSFR est réservé aux sites de l'État.** Une collectivité ne doit pas l'utiliser, ni sa marque : les
conseils régionaux et départementaux sont expressément hors du périmètre, et les ressources du DSFR ne servent qu'aux
sites et applications des services de l'État, sous peine de sanctions pour appropriation de la marque. Si l'ANCT
(opérateur de l'État) portait Atlas, la note du SIG prévoit une application plus souple pour les opérateurs, et un
outil applicatif de l'État doit au moins porter la marque de l'État et l'en-tête et le pied de page du DSFR. **Le
système de design Atlas peut donc rester, sauf portage par l'État**, auquel cas un habillage DSFR minimal serait à
prévoir.

### Faits sourcés

- **Périmètre.** Note du SIG du 13 juillet 2023 (référence 23-217), application de la circulaire du 7 juillet 2023 :
  application stricte aux personnes morales de l'État (administrations centrales, préfectures, services
  déconcentrés…), plus souple pour les opérateurs de l'État ; hors périmètre notamment les juridictions, les
  autorités indépendantes, les conseils régionaux et départementaux, le Parlement, sauf sites portés pour un
  ministère. Pour un site « extranet, outils, collaboratif, applicatif, intranet » de l'État, le tableau 1 exige la
  marque de l'État et le domaine `.gouv.fr`, et du DSFR l'en-tête et le pied de page (lecture d'un tableau mis en page,
  à revérifier sur l'original). Migration obligatoire à l'occasion des refontes ; échéances au 1er juillet 2025 et au
  1er janvier 2026 pour les soixante-quinze sites prioritaires. Les ressources du DSFR sont la propriété de l'État et
  ne servent qu'aux sites et applications de ses services ; toute appropriation de la marque peut être sanctionnée
  (articles 433-12 et 433-13 du code pénal).
  https://www.systeme-de-design.gouv.fr/static/file/Note_SIG_d_application_du_DSFR_et_gouv_fr_13_07_2023.pdf
  (consulté le 27 novembre 2026, texte extrait du PDF).
- **Licence du code du DSFR.** Etalab 2.0, mais l'usage est encadré par des modalités, et le DSFR ne doit pas être
  utilisé par des entités extérieures à l'administration. Fichier de licence du dépôt GouvernementFR/dsfr,
  https://api.github.com/repos/GouvernementFR/dsfr/license (consulté le 27 novembre 2026).
- Les conditions générales d'utilisation du site (https://www.systeme-de-design.gouv.fr/) n'ont pas pu être lues
  (accès refusé à l'outil) : **à vérifier**.

### Conséquence pour la conception

1. Porteur collectivité ou privé : garder le système de design Atlas (`atlas.css`) ; ne reprendre ni la Marianne, ni
   le bloc-marque, ni la police Marianne, ni les composants du DSFR.
2. Porteur ANCT : prévoir dès la conception un en-tête et un pied de page DSFR et le domaine `.gouv.fr` autour de
   l'interface Atlas, et faire confirmer par le SIG l'étendue exigée pour un opérateur ; le RGAA s'applique dans tous
   les cas (point 2).

### Décision à soumettre à T

- Aucune tant que le porteur n'est pas choisi ; à reprendre avec la décision sur le porteur (H13).

---

## Sources consultées (points 1 à 8)

« Lue » : page ouverte et lue par l'outil. « Vue » : page seulement vue dans les résultats d'un moteur de recherche,
son contenu n'a pas été lu en entier ; ce qui en vient est signalé dans le texte et reste à vérifier.

### Point 1, ProConnect (26 novembre 2026)

| Adresse | Éditeur | État |
|---|---|---|
| https://partenaires.proconnect.gouv.fr/ | DINUM | lue |
| https://partenaires.proconnect.gouv.fr/docs/fournisseur-service | DINUM | lue |
| https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/table_matieres | DINUM | lue |
| https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/eligibilite_installation | DINUM | lue |
| https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/datapass-fs | DINUM | lue |
| https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/donnees_fournies | DINUM | lue |
| https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/couverture-proconnect | DINUM | lue |
| https://partenaires.proconnect.gouv.fr/docs/fournisseur-service/niveaux-eidas | DINUM | lue |
| https://www.data.gouv.fr/dataservices/proconnect | data.gouv.fr | lue |
| https://proconnect.crisp.help/fr/category/proconnect-identite-bvm5vh/ | centre d'aide de ProConnect | lue |
| https://proconnect.crisp.help/fr/article/utiliser-proconnect-au-sein-dune-collectivite-ou-dune-mairie-1mobnb6/ | centre d'aide de ProConnect | lue |
| https://proconnect.crisp.help/fr/article/je-travaille-dans-une-commune-ou-une-intercommunalite-quelle-adresse-e-mail-utiliser-7izsnz/ | centre d'aide de ProConnect | lue |
| https://proconnect.crisp.help/fr/article/modifier-ladresse-officielle-de-votre-mairie-ou-collectivite-12qxwsh/ | centre d'aide de ProConnect | lue |
| https://proconnect.crisp.help/fr/article/pourquoi-dois-je-midentifier-avec-franceconnect-1ti7e34/ | centre d'aide de ProConnect | lue |
| https://www.service-public.gouv.fr/particuliers/actualites/A18961 | DILA (actualité du 17 juin 2026) | lue |
| https://www.banquedesterritoires.fr/proconnect-un-sesame-pour-acceder-des-applications-souveraines | Localtis (10 mars 2025) | lue |
| https://moncomptepro.beta.gouv.fr/note_clarification_moncomptepro.pdf | DINUM | vue |
| https://avis.monservicesecurise.cyber.gouv.fr/p/utilisation-de-proconnect-obligatoire-pour-se-connecter-a-monservicesecurise | ANSSI | vue |
| Pages « /auth » de collectivite.fr (Annuaire des collectivités) | service privé | vues |
| https://www.proconnect.gouv.fr/ | DINUM | ouverte, contenu affiché par script, non lisible par l'outil |
| https://datapass.api.gouv.fr/agent-connect-fs | DINUM | citée, non ouverte |

### Point 2, hébergement et obligations (27 novembre 2026)

| Adresse | Éditeur | État |
|---|---|---|
| https://www.legifrance.gouv.fr/circulaire/id/45446 | Légifrance (circulaire du 31 mai 2023) | lue (fiche ; texte intégral en PDF non lu) |
| https://www.banquedesterritoires.fr/secnumcloud-6-gip-assujettis-les-donnees-sensibles-enfin-definies | Localtis (16 avril 2026) | lue |
| https://blog.landot-avocats.net/2026/04/19/deux-textes-sur-les-donnees-sensibles-de-certains-gip/ | cabinet d'avocats | lue |
| https://www.economie.gouv.fr/daj/nouvelle-fiche-technique-sur-la-mise-en-oeuvre-de-larticle-31-de-la-loi-du-21-mai-2024-visant-securiser-et-reguler-lespace-numerique-associee-des | DAJ de Bercy | refusée à l'outil (403) |
| https://www.senat.fr/leg/ppl25-008.html | Sénat | vue |
| https://www.assemblee-nationale.fr/dyn/17/textes/l17b2258_proposition-loi.pdf | Assemblée nationale | vue |
| https://www.banquedesterritoires.fr/les-collectivites-locales-bientot-obligees-dutiliser-un-cloud-souverain-pour-leurs-donnees | Localtis | vue |
| https://cyber.gouv.fr/secnumcloud | ANSSI | ouverte, contenu affiché par script, non lisible |
| https://cyber.gouv.fr/produits-services-qualifies | ANSSI | ouverte, contenu affiché par script, non lisible |
| https://www.legifrance.gouv.fr/loda/id/JORFTEXT000021779444 | Légifrance (décret n° 2010-112) | lue |
| https://cyber.gouv.fr/rgs | ANSSI | ouverte, contenu affiché par script, non lisible |
| https://www.cnil.fr/fr/ce-quil-faut-savoir-sur-lanalyse-dimpact-relative-la-protection-des-donnees-aipd | CNIL | lue |
| https://www.cnil.fr/fr/liste-traitements-aipd-requise | CNIL | lue (la liste elle-même est dans un PDF non lu) |
| https://accessibilite.numerique.gouv.fr/obligations/champ-application/ | DINUM | lue |
| https://accessibilite.numerique.gouv.fr/obligations/declaration-accessibilite/ | DINUM | lue |
| https://www.vie-publique.fr/loi/290899-ordonnance-6-septembre-2023-accessibilite-sites-web-publics-renforcee | vie-publique.fr | vue |
| https://francearchives.gouv.fr/article/239089582 | SIAF | ouverte, contenu non lisible par l'outil |
| https://francearchives.gouv.fr/fr/file/9f944896526de43d998efa04d6be0f59e14db632/Externalisation-mutualisation_archivage_2022-04-06_vdef.pdf | SIAF | vue |

### Point 3, Légifrance (27 novembre 2026)

| Adresse | Éditeur | État |
|---|---|---|
| https://echanges.dila.gouv.fr/OPENDATA/LEGI/ | DILA | lue (liste des fichiers) |
| https://www.data.gouv.fr/datasets/legi-codes-lois-et-reglements-consolides | data.gouv.fr (Premier ministre, DILA) | lue |
| https://www.data.gouv.fr/dataservices/legifrance/ | data.gouv.fr | lue |
| https://www.legifrance.gouv.fr/contenu/pied-de-page/open-data-et-api | Légifrance | lue |
| https://pylegifrance.github.io/pylegifrance/en/concepts/api-terms-and-quotas/ | bibliothèque tierce | lue (résumé secondaire) |
| https://piste.gouv.fr/images/cgu/CGU_open_data_V8.pdf | PISTE | vue |

### Point 4, BANATIC et répertoire national des élus (27 novembre 2026)

| Adresse | Éditeur | État |
|---|---|---|
| https://www.data.gouv.fr/api/1/datasets/5e1f20058b4c414d3f94460d/ | data.gouv.fr (DGCL) | lue |
| https://www.data.gouv.fr/api/1/datasets/5c34c4d1634f4173183a64f1/ | data.gouv.fr (ministère de l'Intérieur) | lue |
| https://cnil.fr/fr/recommandations-reutilisateurs-donnees-internet | CNIL (juin 2024) | lue |
| https://cnil.fr/sites/cnil/files/2024-06/recommandations_reutilisateurs_donnees_publiees_sur_internet.pdf | CNIL (juin 2024) | lue (pages 11, 27 et 33) |
| https://www.senat.fr/reglement/pouvoirs_publics29.html | Sénat | vue |
| `contrats/sources.lock.yaml` et `donnees/brutes/S301/` du dépôt | dépôt | lus (27 novembre 2026) |

### Point 5, chantiers de T (27 novembre 2026)

| Adresse | Éditeur | État |
|---|---|---|
| https://www.data.gouv.fr/api/1/datasets/api-boamp/ | data.gouv.fr (Premier ministre, DILA) | lue |
| https://boamp-datadila.opendatasoft.com/explore/dataset/boamp/information/ | DILA | lue |
| https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp | DILA | lue (métadonnées et champs) |
| https://echanges.dila.gouv.fr/OPENDATA/BOAMP/DILA_API-BOAMP_Presentation_20220628.pdf | DILA | citée, non lue |
| https://www.data.gouv.fr/api/1/datasets/608c055b35eb4e6ee20eb325/ | data.gouv.fr (Colmo) | lue |
| https://www.economie.gouv.fr/daj/publication-arretes-donnees-essentielles | DAJ de Bercy | vue |
| https://www.data.gouv.fr/api/1/datasets/66a215a463a9da4fb801b8cf/ | data.gouv.fr (ministère de la Transition écologique) | lue |
| https://kohesio.ec.europa.eu/fr/FAQ et https://kohesio.ec.europa.eu/fr | Commission européenne | vues (pages non lisibles par l'outil) |
| https://www.data.gouv.fr/datasets/liste-des-beneficiaires-feder-fse-ftj-en-normandie-2021-2027 | région Normandie | vue |
| https://www.europe-bfc.eu/ (documents de comités 2025 et 2026) | région Bourgogne-Franche-Comté | vus |
| https://www.banque-france.fr/fr/statistiques/entreprises/defaillances-dentreprises-2026-09 | Banque de France | lue |
| https://webstat.banque-france.fr/fr/themes/entreprises/defaillances-entreprises/ | Banque de France | lue (navigation seulement) |
| https://webstat.banque-france.fr/terms/terms-and-conditions/?flg=fr-fr | Banque de France | lue |
| https://www.assemblee-nationale.fr/15/pdf/rapports/r1912-tI.pdf | Assemblée nationale | vue |

### Point 6, sources bloquées (28 novembre 2026)

| Adresse | Éditeur | État |
|---|---|---|
| https://www.cnil.fr/fr/comment-reutiliser-les-donnees-diffusees | CNIL (17 octobre 2019) | lue |
| https://francearchives.gouv.fr/article/28204488 | SIAF | vue |
| https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/dotations-communes | OFGL | lue |
| https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/base-fiscale-simplifiee | OFGL | lue |
| https://dotations-dgcl.interieur.gouv.fr/consultation/accueil.php | DGCL | sans réponse (délai dépassé) |
| https://www.data.gouv.fr/api/1/datasets/?q=dotation%20globale%20de%20fonctionnement | data.gouv.fr | lue |
| https://www.data.gouv.fr/api/1/datasets/?q=carte%20des%20loyers%20indicateurs%20de%20loyers%20d%27annonce | data.gouv.fr | lue |
| https://www.data.gouv.fr/api/1/datasets/57066d30c751df29c2dafbba/ | data.gouv.fr | lue |
| https://www.data.gouv.fr/api/2/datasets/search/?q=MaPrimeRenov | data.gouv.fr | lue |
| https://www.data.gouv.fr/api/1/datasets/?q=professionnels%20de%20sant%C3%A9%20lib%C3%A9raux%20commune | data.gouv.fr | lue |
| https://data.ameli.fr/api/explore/v2.1/catalog/datasets?limit=50 | Cnam | lue en partie (12 jeux sur 51) |
| Fiches `propositions/preparation-sources/S361` à `S366` du dépôt | dépôt | lues (26 novembre 2026) |

### Points 7 et 8, licence du code et DSFR (27 novembre 2026)

| Adresse | Éditeur | État |
|---|---|---|
| https://www.data.gouv.fr/pages/legal/licences | data.gouv.fr (DINUM) | lue |
| https://code.gouv.fr/documentation/ | DINUM | lue presque en entier |
| https://www.systeme-de-design.gouv.fr/static/file/Note_SIG_d_application_du_DSFR_et_gouv_fr_13_07_2023.pdf | SIG (note du 13 juillet 2023) | lue (texte extrait du PDF) |
| https://api.github.com/repos/GouvernementFR/dsfr/license | SIG (dépôt du DSFR) | lue |
| https://www.systeme-de-design.gouv.fr/ | SIG | refusée à l'outil (403) |

---
