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
