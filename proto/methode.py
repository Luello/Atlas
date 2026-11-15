"""Ce qui est réellement calculé, avec quels choix et quelles règles : affiché derrière le « ? » de chaque chiffre.

Tout est écrit d'après les registres, les contrats et la configuration : rien n'est recopié à la main, sauf les choix,
listés ici parce qu'ils sont des décisions. Un choix « provisoire » attend la décision de T. Les codes de règle restent
dans le code : l'application dit les règles en clair.
"""

from __future__ import annotations

import json

import duckdb

from .config import CONFIG
from .formats import formater

# Décisions prises pour calculer : « établi » quand le fichier ne laisse pas le choix, « provisoire » quand T doit trancher.
CHOIX = {
    "D02": [
        (
            "Série des populations municipales historiques de l'INSEE : le jeu des populations de référence ne porte "
            "qu'une année.",
            "établi",
        )
    ],
    "D04": [
        (
            "Jeu de l'INSEE détaillé par âge : le jeu des principaux indicateurs n'a pas de tranche des 75 ans ou plus.",
            "établi",
        )
    ],
    "D05": [
        (
            "Même jeu détaillé par âge que la part des 75 ans ou plus : il redonne exactement les tranches du "
            "jeu principal.",
            "établi",
        )
    ],
    "R01": [
        (
            "Secret statistique de l'INSEE repris tel quel ; sans publication à cette échelle, rien n'est reconstitué.",
            "établi",
        )
    ],
    "R02": [
        (
            "Secret statistique de l'INSEE repris tel quel ; sans publication à cette échelle, rien n'est reconstitué.",
            "établi",
        )
    ],
    "L02": [
        (
            "Vacants de l'année la plus récente rapportés au parc privé de l'année précédente : le fichier n'a pas de parc "
            "plus récent. Autre choix possible : tout prendre une année plus tôt.",
            "provisoire",
        )
    ],
    "F01": [
        ("Flux annuels seuls : le fichier contient aussi des cumuls de même forme, qui doubleraient le total.", "établi")
    ],
    "Q01": [
        (
            "Équipements pour 1 000 habitants, alors que la définition cible compte les types d'équipements par gamme.",
            "provisoire",
        )
    ],
    "S01": [
        (
            "Accessibilité tous âges de médecins, dernière feuille du classeur : les colonnes suivantes la restreignent "
            "aux médecins plus jeunes.",
            "établi",
        )
    ],
    "FI1": [
        ("Population municipale, alors que la définition cible rapporte les dépenses à la population DGF.", "provisoire"),
        ("Budget principal seul, sans les budgets annexes (eau, assainissement…).", "provisoire"),
    ],
    "FI2": [
        ("Budget principal seul, comme les dépenses par habitant.", "provisoire"),
        (
            "Le seuil de 20 cas s'applique aussi à ce rapport de montants : sans effet ici, les recettes dépassant 20 €.",
            "provisoire",
        ),
    ],
    "FI3": [
        ("Budget principal seul, comme les dépenses par habitant.", "provisoire"),
        (
            "Épargne brute négative : la valeur n'est pas publiée. L'état à afficher (« sans objet » ou "
            "autre) reste à décider.",
            "provisoire",
        ),
    ],
    "D03N": [
        (
            "Taux additif (solde / population moyenne / années) pour que les deux composantes s'additionnent et se "
            "recalculent à l'intercommunalité ; l'INSEE publie un taux total géométrique : écarts de quelques "
            "centièmes possibles.",
            "provisoire",
        )
    ],
    "D03M": [("Même méthode que la composante naturelle ; le solde migratoire apparent inclut les écarts de mesure "
              "entre deux recensements.", "établi")],
    "L03": [("Séries annuelles communales en date réelle ; la dernière année sans mises en chantier connues est "
             "écartée.", "établi")],
    "L05": [
        (
            "Prix médian au m² des statistiques DVF d'Etalab, sur toute la période disponible (environ cinq ans), "
            "alors que la définition cible dit prix médian de vente sur trois ans (décision de T du 11 novembre).",
            "provisoire",
        ),
        ("Moins de 20 ventes : pas de valeur ; moins de 100 : fiabilité abaissée (mêmes seuils que les petits "
         "effectifs).", "provisoire"),
    ],
    "NR1": [("Secteur résidentiel seul en chiffre clé, presque jamais secret ; les autres secteurs sont dans le "
             "détail (décision de T du 11 novembre).", "établi")],
    "NR2": [
        (
            "Solaire, éolien, hydraulique, bioénergies, géothermie et énergies marines ; pompage-turbinage, stockage et "
            "thermique non renouvelable exclus. Une commune absente du registre n'a pas d'installation : zéro.",
            "provisoire",
        )
    ],
    "N01": [("Locaux raccordables en fibre jusqu'à l'abonné sur locaux à desservir, tels que publiés par l'Arcep ; "
             "Paris, Lyon et Marseille additionnent leurs arrondissements.", "établi")],
    "D06": [("Moyenne des trois dernières années du fichier de l'état civil.", "établi")],
    "R03": [
        ("Revenu fiscal de référence total sur nombre de foyers fiscaux, ligne « Total » de chaque commune de "
         "l'IRCOM. Le revenu fiscal de référence n'est pas le revenu disponible de Filosofi : il ne se compare pas au "
         "niveau de vie.", "établi"),
        ("Une cellule « n.c. » (secret statistique de la DGFiP) rend la commune secrète ; une intercommunalité "
         "additionne les autres.", "établi"),
    ],
    "R03I": [("Foyers fiscaux imposés sur foyers fiscaux, ligne « Total » de chaque commune de l'IRCOM ; la DGFiP "
              "couvre souvent ce nombre par le secret dans les petites communes.", "établi")],
    "L06": [
        (
            "DPE des logements existants établis depuis juillet 2021 (méthode actuelle), hors DPE remplacés par un "
            "DPE plus récent du même logement (décision de T du 11 novembre) : l'ADEME retire déjà presque tous les "
            "DPE remplacés de sa base (114 restaient en novembre 2026). Un logement diagnostiqué deux fois sans lien "
            "de remplacement compte deux fois ; un DPE dont l'adresse n'a pas été géocodée (3 %) n'est rattaché à "
            "aucune commune.",
            "établi",
        ),
        ("Les logements diagnostiqués (vente, location, travaux) ne représentent pas tout le parc : la part ne vaut "
         "pas pour l'ensemble des logements de la commune.", "établi"),
    ],
    "R05": [
        (
            "Foyers allocataires du RSA des Caf en décembre, sur les résidences principales du recensement (un ménage "
            "par résidence principale) : les deux années diffèrent, et les foyers relevant de la MSA ne sont pas "
            "comptés.",
            "provisoire",
        ),
        ("La Cnaf arrondit les nombres de foyers à 5 : dans une petite commune, l'écart peut être de plusieurs points ; "
         "une intercommunalité additionne des nombres arrondis.", "établi"),
    ],
    "ED1": [
        (
            "Dernière rentrée seule, sans l'évolution sur cinq ans prévue par la définition : l'annuaire qui donne la "
            "commune d'une école ne garde que les écoles ouvertes, et les écoles fermées depuis (38 sur 532 en "
            "Côte-d'Or depuis 2020) manqueraient à l'année de départ.",
            "provisoire",
        ),
        ("Élèves comptés dans la commune de l'école, pas dans celle où ils habitent ; une commune sans école publique "
         "ni privée sous contrat a zéro élève.", "établi"),
    ],
    "F04": [
        (
            "Friches qualifiées seules (sans projet ou avec projet) : les friches potentielles, issues de bases "
            "nationales et non confirmées sur place, et les friches reconverties sont dans le détail.",
            "provisoire",
        ),
        ("Une commune sans site dans Cartofriches compte zéro friche recensée, ce qui ne prouve pas qu'elle n'en a "
         "pas.", "établi"),
    ],
    "D07": [
        (
            "Ménages d'une personne : somme des personnes seules par tranche d'âge, le fichier n'ayant pas de total. "
            "Ensemble des ménages : résidences principales du jeu Logement, même année.",
            "établi",
        )
    ],
    "D08": [("Exploitation complémentaire du recensement : rien n'est publié sous 2 000 habitants.", "établi")],
    "ED2": [
        (
            "Population de 15 ans ou plus du jeu Diplômes ; la définition cible dit « non scolarisés » et les métadonnées "
            "du jeu ne le précisent pas : à confirmer.",
            "provisoire",
        )
    ],
    "EN1": [
        (
            "Arrêtés distincts depuis le premier du fichier. Une intercommunalité additionne les reconnaissances de ses "
            "communes : un même arrêté y compte une fois par commune reconnue.",
            "établi",
        )
    ],
    "L04": [
        ("Taux de l'inventaire publié par le ministère, repris tel quel ; pas de valeur intercommunale.", "établi"),
        (
            "Quand le ministère publie un texte au lieu d'un taux (« >25% », « Entrée au dispositif »), le texte est "
            "cité et aucune valeur n'est publiée.",
            "provisoire",
        ),
    ],
    "M01": [("Moyen principal « voiture, camion ou fourgonnette » du recensement.", "établi")],
    "E03": [("Emplois et actifs occupés de 15 ans ou plus, dans les deux jeux du recensement, à la même année.", "établi")],
    "E04": [
        (
            "Établissements d'au moins un salarié, employeurs publics compris : le fichier ne sépare pas le privé, alors "
            "que la définition cible dit « privés ». Les effectifs salariés sont dans la vue détaillée.",
            "provisoire",
        )
    ],
    "E05": [
        (
            "Total des créations d'entreprises de la dernière année, sans le « dont micro-entrepreneurs » : le fichier ne "
            "distingue que les entrepreneurs individuels (décision de T).",
            "établi",
        )
    ],
    "FI5": [
        (
            "Bénéficiaires communaux seulement : une subvention versée à une intercommunalité n'a pas de code commune.",
            "établi",
        )
    ],
}


def _modalites(filtres: dict) -> str:
    morceaux = []
    for dim, mod in filtres.items():
        if isinstance(mod, list):
            morceaux.append(f"{dim} de {mod[0]} à {mod[-1]} ({len(mod)} modalités additionnées)")
        elif mod != "_T":
            morceaux.append(f"{dim} = {mod}")
    totaux = [d for d, m in filtres.items() if m == "_T"]
    if totaux:
        morceaux.append(f"total pour {', '.join(totaux)}")
    return " ; ".join(morceaux)


def _mesure(contrat: dict, cle: str) -> str:
    acq = contrat["acquisition"]
    if contrat["id"] == "S151":
        filtres = acq.get("filtres") or {}
        budget = f", {', '.join(str(v).lower() for v in filtres.values())}" if filtres else ""
        return f"agrégat « {contrat['agregats'][cle]['libelle']} »{budget}, dernier exercice"
    filtres = contrat["mesures"][cle]["filtres"]
    return f"{cle.replace('_', ' ')} (jeu {acq['jeu']} : {_modalites(filtres)})"


def calcul(d: dict, contrats: dict[str, dict], resolu: dict) -> list[str]:
    """Le calcul réellement fait, étape par étape, d'après le registre du prototype et les contrats."""
    c = d["calcul"]
    t = c["type"]
    src = contrats.get(c.get("source", d["source"]), {})
    lignes = []
    if t == "referentiel_population":
        lignes.append("Population municipale du référentiel géographique (INSEE, empaqueté par Etalab).")
    elif t == "evolution":
        lignes.append(
            f"Taux annuel moyen entre deux années distantes de {c['ecart']} ans : "
            f"(population récente ÷ population ancienne) puissance 1/{c['ecart']}, moins 1."
        )
        lignes.append("Mesure : " + _mesure(src, c["mesure"]) + ".")
    elif t == "ratio":
        lignes.append(f"Rapport : numérateur ÷ dénominateur × {c['facteur']}.")
        lignes.append("Numérateur : " + _mesure(src, c["numerateur"]) + ".")
        src_den = contrats.get(c.get("source_denominateur", c.get("source", d["source"])), src)
        lignes.append("Dénominateur : " + _mesure(src_den, c["denominateur"]) + ".")
        if c.get("source_denominateur"):
            lignes.append("Les deux jeux sont pris à la même année de recensement.")
    elif t == "par_habitant":
        lignes.append(f"Mesure ÷ population municipale × {c['facteur']}.")
        lignes.append("Mesure : " + _mesure(src, c["mesure"]) + ".")
    elif t == "colonnes_ratio":
        num, den = resolu.get(c["numerateur"]), resolu.get(c["denominateur"])
        lignes.append(
            f"Colonne {num[0] if num else c['numerateur']} ÷ colonne {den[0] if den else c['denominateur']} "
            f"× {c['facteur']}, dans le fichier du producteur."
        )
    elif t == "somme_colonnes":
        cols = resolu.get(c["colonnes"]) or []
        if cols:
            lignes.append(f"Somme des {len(cols)} colonnes de flux annuels, de {cols[0]} à {cols[-1]}.")
        lignes.append("Unité déduite du total national : un fichier en m² est converti en hectares.")
    elif t == "colonne_valeur":
        lec = resolu.get("lecture") or {}
        lignes.append(
            f"Colonne « {lec.get('valeur_derniere', '?')} » de la feuille « {lec.get('feuille', '?')} », "
            "reprise telle quelle."
        )
    elif t == "moyenne_periodes":
        lignes.append(f"Moyenne des {c['periodes']} dernières années du fichier : " + _mesure(src, c["mesure"]) + ".")
        lignes.append("Une année manquante rend la moyenne indisponible : rien n'est estimé.")
    elif t == "comptage":
        lignes.append(f"Nombre de valeurs distinctes de la colonne {resolu.get(c['cle'], [c['cle']])[0]} par commune, "
                      "depuis la première année du fichier.")
    elif t == "agregat":
        col = lambda k: resolu.get(k, [k])[0]  # noqa: E731
        texte = (f"Nombre de valeurs distinctes de la colonne « {col(c['valeur'])} » par commune" if c.get("compter")
                 else f"Somme de la colonne « {col(c['valeur'])} » par commune")
        if c.get("denominateur"):
            texte = (f"Somme de « {col(c['valeur'])} » sur somme de « {col(c['denominateur'])} », "
                     f"multipliée par {c.get('facteur', 1)}")
        if c.get("filtres"):
            texte += ", lignes " + ", ".join(f"{col(k)} = {v if not isinstance(v, list) else ' ou '.join(v)}"
                                             for k, v in c["filtres"].items())
        if c.get("exclure"):
            texte += ", sauf " + ", ".join(f"{col(k)} = {v}" for k, v in c["exclure"].items())
        lignes.append(texte + ".")
        if c.get("source_denominateur"):
            lignes.append(f"Rapporté à {_mesure(contrats.get(c['source_denominateur'], {}), c['mesure_denominateur'])}"
                          f", multiplié par {c.get('facteur', 1)}.")
        if c.get("part"):
            lignes[-1] = (f"Lignes distinctes de la colonne « {col(c['part']['colonne'])} » égale à "
                          f"{' ou '.join(c['part']['modalites'])}, sur l'ensemble des lignes distinctes, par commune, "
                          f"multiplié par {c.get('facteur', 1)}.")
        if c.get("sauf_remplaces"):
            lignes.append(f"Une ligne dont le numéro figure dans la colonne « {col(c['sauf_remplaces'])} » d'une "
                          "autre ligne a été remplacée : elle n'est pas comptée.")
        if c.get("rattachement"):
            lignes.append(f"Commune lue dans la source {c['rattachement']['source']} par la colonne "
                          f"« {col(c['rattachement']['par'])} ».")
        if c.get("periodes", 1) > 1:
            lignes.append(f"Moyenne des {c['periodes']} dernières années renseignées ; une année manquante rend la "
                          "moyenne indisponible.")
        if c.get("seuil_sur"):
            lignes.append(f"Nombre de cas : colonne « {col(c['seuil_sur'])} » ; les mêmes seuils de petits effectifs "
                          "s'appliquent.")
    elif t == "soldes":
        lignes.append("Solde entre les deux derniers recensements, divisé par la population moyenne et par le nombre "
                      "d'années, multiplié par 100.")
        lignes.append("Solde naturel : naissances moins décès. Solde migratoire apparent : variation de la population "
                      "moins le solde naturel.")
    elif t == "colonne_taux":
        lignes.append(f"Colonne « {resolu.get(c['valeur'], [c['valeur']])[0]} » du fichier, reprise telle quelle ; "
                      "un texte (« Pas d'inventaire ») n'est pas un taux.")
    elif t == "effectif":
        lignes.append("Effectif publié par le producteur, dernière année du fichier : " + _mesure(src, c["mesure"]) + ".")
    elif t == "somme_subventions":
        lignes.append("Somme des subventions attribuées, projet par projet, toutes années du fichier.")
    elif t == "categorie":
        lec = resolu.get("lecture") or {}
        lignes.append(f"Niveau lu dans la colonne {lec.get('niveau7', 'du niveau à 7 postes')} de la grille de l'INSEE.")
    seulement = src.get("acquisition", {}).get("charger_seulement")
    if seulement:
        lignes.append("Seules ces modalités du fichier sont chargées : " + _modalites(seulement) + ".")
    lignes.append(
        f"Communes dans leurs limites au 1er janvier {CONFIG.millesime_geo} : un code ancien est rattaché à la "
        "commune actuelle ; les effectifs sont additionnés, une médiane ou un indice n'est pas reconstitué."
    )
    return lignes


def regles(d: dict, contrats: dict[str, dict], cfg=CONFIG) -> list[str]:
    """Les règles appliquées à cet indicateur, en clair et avec leurs seuils effectifs."""
    sortie = []
    src = contrats.get(d["source"], {})
    if "secret" in src:
        sortie.append("Secret du producteur repris tel quel, jamais recalculé.")
    if d.get("exploitation"):
        sortie.append(
            f"Recensement : fiable à partir de {cfg.rp_confiance} personnes ou logements, à interpréter avec "
            f"prudence de {cfg.rp_prudence} à {cfg.rp_confiance - 1}, indicatif en dessous."
        )
    if d["agregation"] == "ratio" and d["calcul"]["type"] != "par_habitant":
        sortie.append(
            f"Non publié sous {cfg.denominateur_non_diffusion} au dénominateur ; fiabilité abaissée sous "
            f"{cfg.denominateur_declassement}."
        )
    if d.get("comparable"):
        sortie.append(
            f"Comparé aux communes de même niveau de densité et de même tranche de population, dans la région ; "
            f"dans toute la France si la région en compte moins de {cfg.taille_min_groupe}."
        )
        if d.get("sens") != "neutre":
            sortie.append("Point signalé si la valeur est parmi les 10 % les plus élevées ou les plus faibles du groupe.")
    epci = {
        "somme": "Intercommunalité : somme des communes.",
        "ratio": "Intercommunalité : rapport des sommes des communes, et non moyenne des taux.",
        "evolution": "Intercommunalité : recalculée à partir des populations additionnées.",
        "non_agregeable": "Intercommunalité : pas de valeur recalculée, elle viendra du producteur.",
        "categorie": "Intercommunalité : sans objet.",
    }
    sortie.append(epci.get(d["agregation"], ""))
    sortie.append(
        "Fiabilité de base : "
        + {"A": "fiable", "B": "à interpréter avec prudence", "C": "indicatif"}[d["fiabilite_base"]]
        + "."
    )
    return [x for x in sortie if x]


def methodes(con: duckdb.DuckDBPyConnection, definitions: dict[str, dict], contrats: dict) -> dict[str, dict]:
    """{indicateur: {calcul, choix, regles}} pour le « ? » de chaque chiffre."""
    par_source = {c["id"]: c for c in contrats["sources"]}
    resolu: dict[str, dict] = {}
    for src, cle, r in con.execute("SELECT source, cle, resolu FROM verif").fetchall():
        resolu.setdefault(src, {})[cle] = json.loads(r) if r and r != "null" else None
    sortie = {}
    for ind, d in definitions.items():
        sortie[ind] = {
            "calcul": calcul(d, par_source, resolu.get(d["calcul"].get("source", d["source"]), {})),
            "choix": [{"texte": t, "statut": s} for t, s in CHOIX.get(ind, [])],
            "regles": regles(d, par_source),
        }
    return sortie


def decisions_en_attente(definitions: dict[str, dict], cfg=CONFIG) -> list[dict]:
    """Tout ce qui est provisoire, au même endroit : les choix de calcul et les seuils de détection."""
    sortie = [
        {"indicateur": definitions[i]["libelle"], "id": i, "texte": t}
        for i, liste in CHOIX.items()
        if i in definitions
        for t, s in liste
        if s == "provisoire"
    ]
    sortie.append(
        {
            "indicateur": "Sources de l'emploi",
            "id": None,
            "texte": "Identifiants S027 (emplois au lieu de travail) et S029 (actifs) créés faute de catalogue des sources "
            "dans ce dépôt ; S026, S042 et S049 reprennent ceux du registre V1. S025 (série historique du recensement, pour "
            "D03) et S105 (annuaire de l'éducation, pour ED1) sont créés de même ; S071 et S210 reprennent ceux du "
            "registre V1. À aligner sur le dossier de conception.",
        }
    )
    sortie.append(
        {
            "indicateur": "Agriculture et climat",
            "id": None,
            "texte": "Le recensement agricole est lu dans sa reprise par l'outil TACCT de l'ADEME (S317 à S320) : Agreste "
            "ne publie ses résultats communaux qu'en cartes. Le registre V1 n'a pas d'indicateur agricole : les vues "
            "sont rangées dans « Emploi et économie », en attendant un éventuel thème. Le climat futur (EN3) renvoie "
            "vers Climadiag Commune : les projections ne sont ouvertes que sur une grille de 8 km. Identifiants S317 "
            "à S321 créés faute de catalogue. S322 à S328 (projections Omphale, populations légales, IRIS) de même.",
        }
    )
    sortie.append(
        {
            "indicateur": "Synthèses par enjeu",
            "id": None,
            "texte": "Cinq enjeux du portrait (vieillissement et soins, précarité énergétique, fragilités sociales, "
            "attractivité résidentielle, dépendance à la voiture) : choix des indicateurs croisés et modèles de phrases "
            "rédigés par le prototype, à valider.",
        }
    )
    sortie.append(
        {
            "indicateur": "Détecteurs d'anomalies",
            "id": None,
            "texte": f"Seuils de détection : valeur isolée au-delà de {formater(cfg.anomalie_ecarts_mad, 0)} écarts absolus "
            f"médians, durée de désendettement au-delà de {cfg.anomalie_duree_max} ans, écart entre sources au-delà "
            f"de {formater(cfg.anomalie_ecart_sources_pct, 0)} %, rupture de série au-delà de "
            f"{formater(cfg.anomalie_rupture_pct, 0)} %.",
        }
    )
    return sortie
