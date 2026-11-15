"""Méthode de chaque vue détaillée, affichée derrière son « ? »."""

from __future__ import annotations

from ..config import CONFIG

RP = (
    f"Recensement : fiable à partir de {CONFIG.rp_confiance} personnes ou logements, à interpréter avec prudence de "
    f"{CONFIG.rp_prudence} à {CONFIG.rp_confiance - 1}, indicatif en dessous ; rien sous "
    f"{CONFIG.denominateur_non_diffusion} cas."
)
DECOUPE = "toutes les autres dimensions du fichier prises à leur total ; parts sur la somme des catégories montrées."
METHODES_VUES = {
    "population": [
        "Populations municipales historiques de l'INSEE, une valeur par recensement ; sans doubles comptes pour "
        "les premiers recensements.",
        "Intercommunalité : somme des communes, seulement si aucune ne manque.",
    ],
    "ages": [
        "Effectifs par âge détaillé du recensement, additionnés en six tranches.",
        "Parts sur la population des six tranches.",
        RP,
    ],
    "niveaux": [
        "Déciles, quartiles et médiane du niveau de vie publiés par l'INSEE (Filosofi), repris tels quels.",
        "Là où l'INSEE ne les publie pas, rien n'est estimé.",
    ],
    "composition": ["Parts du revenu disponible publiées par l'INSEE ; les impôts directs viennent en déduction."],
    "parc": ["Logements du recensement par catégorie, " + DECOUPE, "Années : celles des recensements du fichier."],
    "types": ["Tous les logements, par type ; " + DECOUPE, RP],
    "vacance": [
        "Logements privés vacants depuis plus de deux ans (LOVAC), une colonne par année du fichier.",
        "Moins de 11 logements : le producteur protège la valeur ; la courbe s'interrompt.",
        "Pas de série intercommunale : le secret de petites communes empêche d'additionner.",
    ],
    "flux": [
        "Colonnes de flux par destination du fichier du Cerema, converties de m² en hectares.",
        "Le total de chaque année redonne le flux total du fichier.",
    ],
    "destinations": [
        "Flux de toute la période additionnés par destination ; part de la superficie d'après la surface "
        "communale du même fichier."
    ],
    "quotidien": [
        "Présence des cinq types d'équipements retenus dans le contrat de la source (base permanente des équipements)."
    ],
    "domaines": [
        "Total par domaine de la base permanente des équipements, rapporté à la population municipale × 1 000.",
        "Département : même calcul sur ses totaux.",
    ],
    "liste": ["Types d'équipements présents et leur nombre, libellés de la nomenclature de l'INSEE."],
    "soins": ["Équipements du domaine santé et action sociale, libellés de la nomenclature de l'INSEE."],
    "apl": [
        "Accessibilité tous âges de médecins, une valeur par feuille du classeur de la DREES.",
        "Intercommunalité, département et France : moyenne pondérée par la population standardisée, comme le recommande "
        "la DREES.",
    ],
    "relais": ["Colonnes de la DREES qui ne comptent que les médecins de 65, 62 ou 60 ans ou moins, dernière feuille."],
    "fonctionnement": [
        "Agrégats de l'OFGL, budget principal seul (choix provisoire), en euros courants.",
        "Intercommunalité et département : somme des budgets communaux.",
    ],
    "dette": ["Agrégat « Encours de dette » de l'OFGL, budget principal seul (choix provisoire)."],
    "subventions": [
        "Projets du fichier de la DGCL rattachés au code commune actuel, additionnés par dispositif et par année."
    ],
    "projets": ["Lignes du fichier de la DGCL pour cette commune, de la plus récente à la plus ancienne."],
    "zonages": [
        "Colonnes du fichier du Cerema : schéma de cohérence territoriale, aire d'attraction, zone ABC, lois "
        "littoral et montagne."
    ],
}

# Méthodes des vues ajoutées au fil des lots.
METHODES_VUES |= {
    "emplois": [
        "Emplois au lieu de travail et actifs occupés résidents, 15 ans ou plus, aux années de recensement du fichier.",
        "Leur rapport est l'indicateur de concentration d'emploi.",
    ],
    "activite": [
        "Population de 15 à 64 ans selon le statut d'activité du recensement ; parts sur la somme des statuts.",
        RP,
    ],
    "lieu_travail": ["Actifs occupés de 15 ans ou plus selon le lieu de travail ; moyens de transport à leur total.", RP],
    "transport": [
        "Actifs occupés de 15 ans ou plus selon le moyen de transport principal ; lieu de travail à son total.",
        RP,
    ],
    "secteurs": ["Effectifs salariés présents au 31 décembre, par grand secteur (Flores) ; employeurs publics compris."],
    "taille": ["Établissements selon leur nombre de salariés, y compris ceux sans salarié (Flores)."],
    "creations": [
        "Nouvelles entreprises (unités légales) par secteur et par année (Sirene) ; plus de cinq secteurs : "
        "les moins fournis sont regroupés dans le graphique, le tableau garde tout."
    ],
}
for _cle in ("statut", "pieces", "anciennete", "chauffage", "emmenagement", "voitures"):
    METHODES_VUES[_cle] = ["Résidences principales ; " + DECOUPE, RP]
METHODES_VUES |= {
    "naissances": ["Naissances vivantes de mères domiciliées dans le territoire, par année (état civil)."],
    "personnes_seules": [
        "Personnes vivant seules dans une résidence principale, par tranche d'âge ; le fichier n'a pas de total.",
        RP,
    ],
    "familles": [
        "Familles par type, quel que soit le nombre d'enfants. Exploitation complémentaire du recensement : "
        "rien n'est publié sous 2 000 habitants.",
        RP,
    ],
    "diplomes": ["Personnes de 15 ans ou plus selon le diplôme le plus élevé ; niveaux qui ne se recouvrent pas.", RP],
    "catnat": [
        "Arrêtés interministériels de catastrophe naturelle (base GASPAR), comptés une fois par commune et par péril.",
        "Une intercommunalité additionne les reconnaissances de ses communes.",
    ],
    "sru": ["Inventaire SRU du ministère, repris tel quel. Une commune non soumise à la loi n'a pas d'inventaire."],
    "secteurs_energie": [
        "Consommations annuelles par secteur publiées par les gestionnaires de réseaux (Agence ORE), dernière année.",
        "Une consommation secrète reste secrète ; une somme qui en contient une n'est pas calculée.",
    ],
    "residentiel": ["Électricité et gaz du secteur résidentiel, par année ; une année avec une ligne secrète est un trou."],
    "filieres": [
        "Puissance maximale installée des installations renouvelables du registre, pompage-turbinage exclu.",
        "Les installations que le registre ne rattache à aucune commune ne sont pas comptées.",
    ],
    "fibre": ["Locaux à desservir et locaux raccordables en fibre jusqu'à l'abonné, dernier trimestre publié par l'Arcep."],
    "construction": ["Logements autorisés et commencés en date réelle (Sitadel), par année, tous types de logements."],
    "prix": ["Statistiques DVF d'Etalab : prix médian au m² et nombre de ventes sur toute la période disponible."],
    "soldes": [
        "Naissances et décès cumulés entre les deux derniers recensements, publiés par l'INSEE ; le solde migratoire "
        "apparent est la variation de la population moins le solde naturel.",
    ],
    "delinquance": [
        "Base communale du ministère de l'Intérieur, trois dernières années, selon le lieu de commission des faits.",
        "Les valeurs non diffusées par le ministère restent non diffusées ; une somme qui en contient une n'est pas "
        "calculée.",
        "Taux pour 1 000 habitants publié par le ministère, sans recalcul.",
    ],
    "autres_soignants": ["Indicateur d'accessibilité potentielle localisée de la DREES (dernier millésime) aux "
                         "infirmiers, masseurs-kinésithérapeutes, chirurgiens-dentistes et sages-femmes."],
    "hebergement_touristique": ["Capacités d'hébergement touristique de l'INSEE au 1er janvier : établissements et "
                                "chambres, emplacements ou lits selon le type d'hébergement."],
    "lieux_de_travail": ["Actifs occupés de 15 ans ou plus qui habitent le territoire, selon la commune où ils "
                         "travaillent (base des flux de mobilité de l'INSEE), regroupés par zone.",
                         "Les communes de destination ne sont pas listées par nombre d'actifs : aucun classement."],
    "origine_des_actifs": ["Actifs occupés qui travaillent dans le territoire, selon leur commune de résidence, "
                           "regroupés par zone."],
    "categories_sociales": ["Personnes de 15 ans ou plus selon leur catégorie socioprofessionnelle, retraités et "
                            "autres inactifs compris. Exploitation complémentaire du recensement : rien n'est publié "
                            "sous 2 000 habitants.", RP],
    "executif_communal": ["Maire et adjoints du Répertoire national des élus (ministère de l'Intérieur), avec la date "
                          "de début de leur fonction. Ni âge, ni profession, ni nuance politique."],
    "executif_intercommunal": ["Président et vice-présidents du conseil communautaire, d'après le Répertoire national des "
                               "élus ; certaines intercommunalités n'y ont pas encore leurs fonctions."],
    "conseillers_departementaux": ["Conseillers départementaux du ou des cantons de la commune (table du ministère de "
                                   "l'Intérieur, communes rattachées au code officiel 2026)."],
    "parlementaires": ["Député de la ou des circonscriptions de la commune, sénateurs du département, d'après le "
                       "Répertoire national des élus."],
    "dispositifs": ["Petites villes de demain et France services (ANCT), Action cœur de ville (Banque des Territoires), "
                    "par commune bénéficiaire ou d'implantation."],
    "aire_attraction": ["Zonage en aires d'attraction des villes 2020 de l'INSEE, communes au 1er janvier 2026."],
    "tranches_rfr": [
        "Foyers fiscaux par tranche de revenu fiscal de référence (IRCOM de la DGFiP), dernier millésime publié.",
        "La DGFiP ne détaille par tranche que les communes assez peuplées ; une tranche secrète rend le détail "
        "secret.",
    ],
    "ecoles": [
        "Élèves des écoles publiques et privées sous contrat à la dernière rentrée, par secteur.",
        "Commune de l'école lue dans l'annuaire de l'Éducation nationale par le numéro de l'école : le fichier des "
        "effectifs ne donne que le code postal. Une école absente de l'annuaire n'est pas comptée.",
    ],
    "friches": [
        "Sites de Cartofriches par statut : sans projet, avec projet, potentielle (issue d'une base nationale, non "
        "confirmée), reconvertie.",
        "Surface : unité foncière du site, en hectares ; un site sans surface publiée n'est pas compté dans la somme.",
    ],
    "risques_majeurs": [
        "Risques recensés commune par commune par le dossier départemental des risques majeurs (base GASPAR).",
        "Un risque est précisé par ses formes quand le dossier les donne (crue lente, coulée de boue…).",
    ],
    "agriculture": [
        "Orientation technico-économique de la commune en 12 postes : la production qui fait au moins les deux tiers "
        "de la production brute standard de ses exploitations ; sinon « exploitations non classées ».",
        "Part des chefs d'exploitation et coexploitants de 55 ans ou plus, et part de la surface agricole utilisée "
        "irriguée au moins une fois dans l'année, telles que publiées.",
        "Une valeur absente du fichier est un secret statistique d'Agreste, jamais un zéro. Une commune issue d'une "
        "fusion après le recensement n'a pas de part calculable : les effectifs ne sont pas publiés.",
    ],
    "orientations_agricoles": [
        "Communes du territoire comptées selon leur orientation agricole dominante, sans pondération par la surface.",
    ],
    "surface_agricole": [
        "Surface agricole utilisée des exploitations ayant leur siège dans l'intercommunalité, par type de culture ; "
        "les sous-catégories (« dont ») n'épuisent pas leur catégorie.",
        "Part de la surface : hectares de la culture rapportés à la surface agricole utilisée totale.",
    ],
    "cours_d_eau": [
        "Cours d'eau ou tronçons nommés qui traversent la commune, avec leur état écologique (cinq classes).",
        "Pour une intercommunalité ou le département, chaque cours d'eau compte une fois.",
    ],
    "projections": [
        "Projections Omphale 2022 de l'INSEE pour le département : scénario central, et scénarios de population "
        "basse et haute, qui encadrent les autres.",
        "Aucune projection n'est estimée pour une commune ou une intercommunalité.",
    ],
    "quartiers": [
        "Recensement de l'INSEE par IRIS : population par âge, logements par occupation et statut, actifs et chômeurs "
        "de 15 à 64 ans, familles par type ; taux recalculés depuis les effectifs du fichier.",
        "La ligne de la commune additionne ses IRIS. Taux non publié sous 20 à la base, indicatif sous 200.",
        "Niveau de vie médian et taux de pauvreté : Filosofi par IRIS, tels que publiés ; ils ne s'additionnent pas.",
    ],
    "carte_quartiers": [
        "Contours des IRIS de l'IGN et de l'INSEE ; classes à effectifs voisins, établies entre les quartiers de la "
        "commune (quatre classes sous 15 quartiers, cinq au-delà).",
    ],
    "vieillissement": [
        "Effectifs projetés par sexe et âge quinquennal de l'INSEE (Omphale 2022), additionnés à partir de 75 et de 85 "
        "ans, et rapportés à la population projetée de la même année et du même scénario.",
        "Éventail : scénarios « population jeune » et « population âgée », que l'INSEE construit pour encadrer la "
        "structure par âge ; aucune moyenne entre scénarios.",
    ],
    "ages_projetes": [
        "Effectifs projetés par sexe et âge quinquennal (scénario central), regroupés en quatre âges et rapportés à la "
        "population projetée de la même année.",
    ],
    "populations_legales": [
        "Populations légales de l'INSEE, telles que publiées : municipale, comptée à part, totale.",
    ],
    "climat_futur": [
        "Aucune projection n'est calculée ici : la page renvoie vers le service de Météo-France.",
    ],
}
