"""Vues détaillées : emploi, flux domicile-travail, tourisme, agriculture, numérique."""

from __future__ import annotations

from ..formats import formater
from ..indicateurs import nombre
from .base import (
    Portee,
    Territoire,
    _a_colonnes,
    _millesime_url,
    _num,
    _par_commune,
    _vers_communes,
    cellule,
    courbe,
    derniere_periode,
    empilees,
    grille,
    libelles_metadonnees,
    melodi,
    repartition,
)

DESTINATIONS = [
    ("hab", "Habitat"),
    ("act", "Activité"),
    ("mix", "Mixte"),
    ("rou", "Routes"),
    ("fer", "Voies ferrées"),
    ("inc", "Destination inconnue"),
]


def vues_emploi(con, p: Portee) -> dict:
    sortie: dict = {}
    fr_cle = ("france", "F")

    def refs_de(t, d):
        dep = {k[0]: x[0] for k, x in d.get(p.departement.cle, {}).items()}
        fr = {k[0]: x[0] for k, x in d.get(fr_cle, {}).items()}
        return [("France", fr)] if t.type == "departement" else [(p.departement.nom, dep), ("France", fr)]

    if _a_colonnes(con, "brut_S027", "WKTIME") and _a_colonnes(con, "brut_S029", "EDUC"):
        lt = melodi(
            con,
            "brut_S027",
            p,
            {"RP_MEASURE": "NBEMP", "EMPSTA_ENQ": "1", "AGE": "Y_GE15", "SEX": "_T", "WKTIME": "_T", "EMPFORM": "_T"},
            ["TIME_PERIOD"],
        )
        lr = melodi(
            con,
            "brut_S029",
            p,
            {"RP_MEASURE": "POP", "EMPSTA_ENQ": "1", "AGE": "Y_GE15", "SEX": "_T", "EDUC": "_T"},
            ["TIME_PERIOD"],
        )
        for t in p.tous:
            a, b = lt.get(t.cle, {}), lr.get(t.cle, {})
            annees = sorted({k[0] for k in a} & {k[0] for k in b})
            if len(annees) < 2:
                continue
            series = [
                {"nom": "Emplois sur place", "points": [(int(x), a[(x,)][0]) for x in annees]},
                {"nom": "Actifs occupés résidents", "points": [(int(x), b[(x,)][0]) for x in annees]},
            ]
            e1, r1 = series[0]["points"][-1][1], series[1]["points"][-1][1]
            lecture = (
                f"{formater(e1)} emplois sur place pour {formater(r1)} actifs occupés résidents en {annees[-1]}."
                if e1 is not None and r1 is not None
                else ""
            )
            sortie.setdefault(t.cle, []).append(courbe("emplois", "Emplois et actifs", "S027", "personnes", series, lecture))
        statuts = [
            ("1", "Actifs occupés"),
            ("2", "Chômeurs"),
            ("31", "Retraités"),
            ("33", "Élèves et étudiants"),
            ("35T36", "Autres inactifs"),
        ]
        annee = derniere_periode(con, "brut_S029")
        d = melodi(
            con,
            "brut_S029",
            p,
            {
                "RP_MEASURE": "POP",
                "AGE": "Y15T64",
                "SEX": "_T",
                "EDUC": "_T",
                "EMPSTA_ENQ": [c for c, _ in statuts],
                "TIME_PERIOD": annee,
            },
            ["EMPSTA_ENQ"],
        )
        for t in p.tous:
            v = {k[0]: x[0] for k, x in d.get(t.cle, {}).items()}
            if v:
                sortie.setdefault(t.cle, []).append(
                    repartition(
                        "activite", "Activité des 15 à 64 ans", "S029", annee, statuts, v, refs_de(t, d), unite="personnes"
                    )
                )
    if _a_colonnes(con, "brut_S026", "WORK_AREA", "TRANS"):
        annee = derniere_periode(con, "brut_S026")
        base = {"RP_MEASURE": "POP", "EMPSTA_ENQ": "1", "AGE": "Y_GE15", "TIME_PERIOD": annee}
        lieux = [
            ("10", "Dans la commune"),
            ("21", "Ailleurs dans le département"),
            ("22", "Dans un autre département de la région"),
            ("23", "Dans une autre région de métropole"),
            ("24T30", "Hors de métropole"),
        ]
        moyens = [
            ("5", "Voiture, camion"),
            ("6", "Transports en commun"),
            ("2", "Marche à pied"),
            ("3", "Vélo"),
            ("4", "Deux-roues motorisé"),
            ("1", "Pas de transport"),
        ]
        d1 = melodi(con, "brut_S026", p, base | {"TRANS": "_T", "WORK_AREA": [c for c, _ in lieux]}, ["WORK_AREA"])
        d2 = melodi(con, "brut_S026", p, base | {"WORK_AREA": "_T", "TRANS": [c for c, _ in moyens]}, ["TRANS"])
        for t in p.tous:
            v1 = {k[0]: x[0] for k, x in d1.get(t.cle, {}).items()}
            v2 = {k[0]: x[0] for k, x in d2.get(t.cle, {}).items()}
            if v1:
                sortie.setdefault(t.cle, []).append(
                    repartition(
                        "lieu_travail",
                        "Où travaillent les actifs qui habitent ici",
                        "S026",
                        annee,
                        lieux,
                        v1,
                        refs_de(t, d1),
                        unite="actifs",
                    )
                )
            if v2:
                sortie.setdefault(t.cle, []).append(
                    repartition(
                        "transport", "Comment ils vont travailler", "S026", annee, moyens, v2, refs_de(t, d2), unite="actifs"
                    )
                )
    if _a_colonnes(con, "brut_S042", "ACTIVITY", "NUMBER_EMPL"):
        annee = derniere_periode(con, "brut_S042")
        secteurs_lib = libelles_metadonnees("S042", "ACTIVITY")
        tailles_lib = libelles_metadonnees("S042", "NUMBER_EMPL")
        secteurs = sorted(k for k in secteurs_lib if k != "_T")
        tailles = ["E0", "E1T4", "E5T9", "E10T19", "E20T49", "E50T99", "E100T199", "E200T499", "E_GE500"]
        base = {"LEGAL_FORM_WITH_PUBLIC": "1T9X7", "TIME_PERIOD": annee}
        d1 = melodi(
            con,
            "brut_S042",
            p,
            base | {"FLORES_MEASURE": "EMPL3112", "NUMBER_EMPL": "_T", "ACTIVITY": secteurs},
            ["ACTIVITY"],
        )
        d2 = melodi(
            con,
            "brut_S042",
            p,
            base | {"FLORES_MEASURE": "UNIT_LOC", "ACTIVITY": "_T", "NUMBER_EMPL": tailles},
            ["NUMBER_EMPL"],
        )
        for t in p.tous:
            v1 = {k[0]: x[0] for k, x in d1.get(t.cle, {}).items() if x[0]}
            v2 = {k[0]: x[0] for k, x in d2.get(t.cle, {}).items()}
            if v1:
                sortie.setdefault(t.cle, []).append(
                    repartition(
                        "secteurs",
                        "Salariés par secteur d'activité",
                        "S042",
                        annee,
                        [(k, secteurs_lib.get(k, k)) for k in secteurs if k in v1],
                        v1,
                        refs_de(t, d1),
                        unite="salariés",
                        recensement=False,
                    )
                )
            if v2:
                sortie.setdefault(t.cle, []).append(
                    repartition(
                        "taille",
                        "Établissements selon leur nombre de salariés",
                        "S042",
                        annee,
                        [(k, tailles_lib.get(k, k)) for k in tailles],
                        v2,
                        refs_de(t, d2),
                        unite="établissements",
                        recensement=False,
                    )
                )
    if _a_colonnes(con, "brut_S049", "SIDE_MEASURE", "LEGAL_FORM"):
        activites_lib = libelles_metadonnees("S049", "ACTIVITY")
        activites = sorted(k for k in activites_lib if k != "_T")
        d = melodi(
            con,
            "brut_S049",
            p,
            {"SIDE_MEASURE": "BURE", "LEGAL_FORM": "_T", "ACTIVITY": activites},
            ["ACTIVITY", "TIME_PERIOD"],
        )
        for t in p.tous:
            v = d.get(t.cle, {})
            annees = sorted({k[1] for k in v})
            if not annees:
                continue
            cats = [(activites_lib.get(a, a), [v.get((a, x), (0, None))[0] or 0 for x in annees]) for a in activites]
            total = sum(sum(c[1]) for c in cats)
            dernier = sum(c[1][-1] for c in cats)
            sortie.setdefault(t.cle, []).append(
                empilees(
                    "creations",
                    "Créations d'entreprises par secteur",
                    "S049",
                    "créations",
                    annees,
                    cats,
                    f"{formater(dernier)} entreprises créées en {annees[-1]}, {formater(total)} depuis {annees[0]}.",
                )
            )
    return sortie


def vues_numerique(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S148", "INSEE_COM", "Locaux", "ftth"):
        return {}
    lignes = _par_commune(con, "SELECT INSEE_COM, Locaux, ftth, zone, oi FROM brut_S148")
    zones = {"ZTD": "Zone très dense", "zipri": "Zone d'initiative privée",
             "zipu": "Zone d'initiative publique (réseau des collectivités)"}
    sortie: dict = {}
    for t in p.tous:
        loc = raccord = 0.0
        vus = 0
        zone = oi = None
        for c in p.communes_de(t):
            for lo, ft, zo, o in lignes.get(c, []):
                loc += _num(lo) or 0
                raccord += _num(ft) or 0
                vus += 1
                zone, oi = zo, o
        if not vus:
            continue
        faits = [("Locaux à desservir", formater(loc)), ("Locaux raccordables à la fibre", formater(raccord)),
                 ("Locaux restant à raccorder", formater(max(loc - raccord, 0)))]
        if t.type == "commune":
            faits += [("Zone de déploiement", zones.get(str(zone), zone)), ("Opérateurs d'infrastructure", oi)]
        sortie[t.cle] = [{"id": "fibre", "type": "faits", "titre": "Raccordement à la fibre", "source": "S148",
                          "periode": None, "notes": [], "lecture": None,
                          "lignes": [{"libelle": a, "valeur_texte": str(b)} for a, b in faits if b]}]
    return sortie


HEBERGEMENTS = [("I551", "Hôtels", "PLACE", "chambres"), ("I553", "Campings", "PLACE", "emplacements"),
                ("I552B", "Résidences de tourisme", "BEDPLACE", "lits"),
                ("I552A", "Villages vacances et maisons familiales", "BEDPLACE", "lits"),
                ("I552C", "Auberges de jeunesse et centres sportifs", "BEDPLACE", "lits")]


def vues_tourisme(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S316", "ACTIVITY", "TOUR_MEASURE"):
        return {}
    annee = derniere_periode(con, "brut_S316")
    d = melodi(con, "brut_S316", p, {"UNIT_LOC_RANKING": "_T", "L_STAY": "_T", "TIME_PERIOD": annee,
                                     "ACTIVITY": [a for a, *_ in HEBERGEMENTS],
                                     "TOUR_MEASURE": ["UNIT_LOC", "PLACE", "BEDPLACE"]}, ["ACTIVITY", "TOUR_MEASURE"])
    sortie: dict = {}
    for t in p.tous:
        v = {k: x[0] for k, x in d.get(t.cle, {}).items()}
        if not v:
            continue
        rangs = [{"libelle": lib, "precision": unite,
                  "cellules": [cellule(v.get((act, "UNIT_LOC"))), cellule(v.get((act, mesure)))]}
                 for act, lib, mesure, unite in HEBERGEMENTS if v.get((act, "UNIT_LOC"))]  # types absents : omis
        total = sum(v.get((act, "UNIT_LOC")) or 0 for act, *_ in HEBERGEMENTS)
        lecture = (f"{formater(total)} établissements d'hébergement touristique au 1er janvier {annee}."
                   if total else f"Aucun hôtel, camping ni autre hébergement touristique recensé au 1er janvier {annee}.")
        sortie[t.cle] = [grille("hebergement_touristique", "Hébergement touristique", "S316", annee,
                                ["Hébergement", "Établissements", "Capacité"], rangs if total else [], lecture,
                                ["Hors meublés de tourisme et chambres d'hôtes, que l'INSEE ne recense pas ici."])]
    return sortie


def vues_flux(con, p: Portee) -> dict:
    """Où travaillent les actifs qui habitent le territoire, et d'où viennent ceux qui y travaillent, par zone.

    Aucune liste de communes triée par nombre d'actifs (RG20) : les flux sont regroupés en zones emboîtées (la
    commune, son intercommunalité, le département, au-delà)."""
    if not _a_colonnes(con, "brut_S314", "CODGEO", "DCLT"):
        return {}
    from ..indicateurs import commune_des_arrondissements

    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
    geo = {c: (e, d) for c, e, d in con.execute("SELECT code, epci, departement FROM ref_communes").fetchall()}
    dep = p.departement.code

    def actuel(code: str) -> str:
        c = commune_des_arrondissements(str(code).strip())
        return passage.get(c, c)

    flux: dict[tuple[str, str], float] = {}
    for o, d, n in con.execute(
        "SELECT CODGEO, DCLT, TRY_CAST(NBFLUX_C20_ACTOCC15P AS DOUBLE) FROM brut_S314 "
        "WHERE left(CODGEO, 2) = ? OR left(DCLT, 2) = ?", [dep, dep]
    ).fetchall():
        k = (actuel(o), actuel(d))
        flux[k] = flux.get(k, 0.0) + (n or 0.0)

    def zone(t: Territoire, autre: str) -> str:
        e, d = geo.get(autre, (None, None))
        if t.type == "commune":
            if autre == t.code:
                return "commune"
            if e and e == geo.get(t.code, (None,))[0]:
                return "epci"
        elif t.type == "epci" and e == t.code:
            return "epci"
        return "departement" if d == dep else "ailleurs"

    libelles = {"commune": "Dans la commune", "epci": "Ailleurs dans l'intercommunalité",
                "departement": "Ailleurs dans le département", "ailleurs": "Hors du département"}
    sortie: dict = {}
    for t in p.tous:
        membres = set(p.communes_de(t))
        sorties: dict[str, float] = {}
        entrees: dict[str, float] = {}
        for (o, d), n in flux.items():
            if o in membres:
                z = "commune" if t.type != "commune" and d in membres else zone(t, d)
                sorties[z] = sorties.get(z, 0.0) + n
            if d in membres:
                z = "commune" if t.type != "commune" and o in membres else zone(t, o)
                entrees[z] = entrees.get(z, 0.0) + n
        if t.type == "epci":
            libs = {"commune": "Dans l'intercommunalité", "departement": "Ailleurs dans le département",
                    "ailleurs": "Hors du département"}
        elif t.type == "departement":
            libs = {"commune": "Dans le département", "ailleurs": "Hors du département"}
        else:
            libs = libelles
        cats = list(libs.items())
        vues = []
        for ident, titre, v in (("lieux_de_travail", "Où travaillent les actifs qui habitent ici", sorties),
                                ("origine_des_actifs", "D'où viennent les actifs qui travaillent ici", entrees)):
            if v:
                vue = repartition(ident, titre, "S314", "2020", cats, v, [], unite="actifs")
                vue.setdefault("notes", []).append("Recensement de 2020 : dernière édition de la base des flux "
                                                   "accessible à une adresse stable.")
                vues.append(vue)
        if vues:
            sortie[t.cle] = vues
    return sortie


# ------------------------------------------------------------------------- agriculture, cours d'eau, climat

SANS_EXPLOITATION = "Sans exploitation"
SECRET_AGRESTE = {"texte": "secret statistique", "etat": "secret"}


def _une_valeur(lignes: list) -> tuple[str, str | None]:
    """Valeur communale d'un fichier par commune : (« valeur », texte), (« secret », None), (« plusieurs », None)
    quand plusieurs communes du fichier sont devenues une seule, ou (« absente », None)."""
    if not lignes:
        return "absente", None
    if len(lignes) > 1:
        return "plusieurs", None
    v = lignes[0][0]
    return ("valeur", str(v).strip()) if v is not None and str(v).strip() else ("secret", None)


def _part_agricole(lignes: list, sans_exploitation: bool) -> str | None:
    etat, v = _une_valeur(lignes)
    if sans_exploitation:
        return "sans objet, aucune exploitation"
    if etat == "valeur":
        x = nombre(v)
        return f"{formater(x, 0 if x == round(x) else 1)} %" if x is not None else None
    return {"secret": "couverte par le secret statistique",
            "plusieurs": "non calculable (communes fusionnées depuis le recensement)"}.get(etat)


SAU_CULTURES = [
    ("terres_arables", "Terres arables", None),
    ("terres_arables_cereales", "Céréales", "dont"),
    ("terres_arables_oleagineux", "Oléagineux", "dont"),
    ("terres_arables_fourrageres", "Cultures fourragères", "dont"),
    ("cultures_permanentes", "Cultures permanentes", None),
    ("cultures_permanentes_vigne", "Vigne", "dont"),
    ("cultures_permanentes_fruits", "Vergers", "dont"),
    ("herbe", "Surfaces toujours en herbe", None),
]


def vues_agriculture(con, p: Portee) -> dict:
    """Recensement agricole 2020, repris par l'ADEME (TACCT) : orientation, âge des exploitants, irrigation par
    commune ; surface agricole utilisée par type de culture pour l'intercommunalité."""
    if not _a_colonnes(con, "brut_S317", "code_geographique", "otex_12_postes"):
        return {}
    annee = _millesime_url("S317")
    otex = _vers_communes(con, _par_commune(con, "SELECT code_geographique, otex_12_postes FROM brut_S317"))
    age = (_vers_communes(con, _par_commune(con, "SELECT code_geographique, agriculture_part_over_55 FROM brut_S318"))
           if _a_colonnes(con, "brut_S318", "agriculture_part_over_55") else None)
    irr = (_vers_communes(con, _par_commune(con, "SELECT code_geographique, part_irr_SAU_2020 FROM brut_S319"))
           if _a_colonnes(con, "brut_S319", "part_irr_SAU_2020") else None)
    sau = ({r[0]: r[1:] for r in con.execute(
        "SELECT epci, " + ", ".join(f"superficie_sau{'_' + k if k else ''}, exploitation_sau{'_' + k if k else ''}"
                                    for k in [""] + [c for c, *_ in SAU_CULTURES]) + " FROM brut_S320").fetchall()}
           if _a_colonnes(con, "brut_S320", "superficie_sau", "epci") else {})
    note_ademe = ("Résultats communaux du recensement agricole d'Agreste, repris par l'outil TACCT de l'ADEME ; une "
                  "exploitation est rattachée à la commune de son siège.")
    sortie: dict = {}
    for t in p.tous:
        vues = []
        if t.type == "commune":
            etat, lib = _une_valeur(otex.get(t.code, []))
            if etat == "absente":
                continue
            sans = lib == SANS_EXPLOITATION
            orientation = ("aucune exploitation agricole n'a son siège dans la commune" if sans
                           else lib if etat == "valeur" else
                           "non calculable (communes fusionnées depuis le recensement)" if etat == "plusieurs"
                           else "non renseignée")
            faits = [("Orientation agricole dominante", orientation)]
            if age is not None and (x := _part_agricole(age.get(t.code, []), sans)):
                faits.append(("Chefs d'exploitation et coexploitants de 55 ans ou plus", x))
            if irr is not None and (x := _part_agricole(irr.get(t.code, []), sans)):
                faits.append(("Part de la surface agricole irriguée", x))
            vues.append({"id": "agriculture", "type": "faits", "titre": "Agriculture", "source": "S317",
                         "periode": annee, "lecture": None, "notes": [note_ademe],
                         "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits]})
        else:
            compte: dict[str, int] = {}
            for c in p.communes_de(t):
                etat, lib = _une_valeur(otex.get(c, []))
                if etat == "valeur":
                    compte[lib] = compte.get(lib, 0) + 1
            if compte:
                n = sum(compte.values())
                rangs = [{"libelle": lib, "cellules": [cellule(k), {"texte": f"{formater(100 * k / n)} %",
                                                                    "etat": "valeur"}]}
                         for lib, k in sorted(compte.items(), key=lambda kv: (kv[0] == SANS_EXPLOITATION, -kv[1],
                                                                                kv[0]))]
                vues.append(grille("orientations_agricoles", "Orientation agricole dominante des communes", "S317",
                                   annee, ["Orientation", "Communes", "Part des communes"], rangs,
                                   f"{formater(n)} communes classées ; une commune est rattachée à la production qui "
                                   "fait au moins les deux tiers de la production de ses exploitations.",
                                   [note_ademe]))
        if t.type == "epci" and t.code in sau:
            x = sau[t.code]
            total = _num(x[0])
            rangs = []
            for i, (_, lib, dont) in enumerate(SAU_CULTURES, start=1):
                surf, expl = _num(x[2 * i]), _num(x[2 * i + 1])
                rangs.append({"libelle": lib, "precision": dont,
                              "cellules": [cellule(surf) if surf is not None else SECRET_AGRESTE,
                                           ({"texte": f"{formater(100 * surf / total, 1 if surf < total / 100 else 0)} %",
                                             "etat": "valeur"}
                                            if surf is not None and total else SECRET_AGRESTE),
                                           cellule(expl) if expl is not None else SECRET_AGRESTE]})
            lecture = (f"{formater(total)} hectares de surface agricole utilisée, exploités par "
                       f"{formater(_num(x[1]))} exploitations ayant leur siège dans l'intercommunalité."
                       if total is not None and _num(x[1]) is not None else None)
            vues.append(grille("surface_agricole", "Surface agricole utilisée par type de culture", "S320", annee,
                               ["Culture", "Hectares", "Part de la surface", "Exploitations"], rangs, lecture,
                               ["Surfaces des exploitations ayant leur siège dans l'intercommunalité, où qu'elles "
                                "soient situées. Une exploitation compte dans chaque culture qu'elle pratique.",
                                "Une cellule couverte par le secret statistique ne veut pas dire que la culture est "
                                "absente."]))
        if vues:
            sortie[t.cle] = vues
    return sortie
