"""Vues détaillées : population, revenus, éducation, santé, sécurité."""

from __future__ import annotations

import re

from ..acquisition import lire_verrou
from ..chargement import lire_tableur
from ..config import CONFIG
from ..formats import formater
from ..indicateurs import nombre
from .base import (
    OBJET_MELODI,
    Portee,
    Territoire,
    _a_colonnes,
    _num,
    _par_commune,
    _repartitions,
    _vers_communes,
    additionner,
    barres_annuelles,
    cellule,
    courbe,
    derniere_periode,
    fiabilite_effectif,
    grille,
    marquer_evolutions,
    melodi,
    repartition,
    vue_absente,
)
from .habitat import vues_equipements

TRANCHES_AGE = [
    ("Moins de 15 ans", 0, 15),
    ("15 à 29 ans", 15, 30),
    ("30 à 44 ans", 30, 45),
    ("45 à 59 ans", 45, 60),
    ("60 à 74 ans", 60, 75),
    ("75 ans ou plus", 75, 101),
]
REVENU = [
    ("S_EI_DI", "Revenus d'activité"),
    ("S_RET_PEN_DI", "Retraites et pensions"),
    ("S_INC_ASS_DI", "Revenus du patrimoine"),
    ("S_SOC_BEN_DI", "Prestations sociales"),
    ("S_DIR_TAX_DI", "Impôts directs"),
]


# ------------------------------------------------------------------------- démographie


def vues_demographie(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S024", "POPREF_MEASURE", "TIME_PERIOD"):
        rows = con.execute("""SELECT GEO_OBJECT, GEO, TIME_PERIOD, POPREF_MEASURE, TRY_CAST(OBS_VALUE AS DOUBLE)
                              FROM brut_S024 WHERE GEO_OBJECT IN ('COM', 'DEP')""").fetchall()
        com: dict[str, dict[int, float]] = {}
        for obj, geo, an, _, val in rows:
            com.setdefault(f"{obj}|{geo}", {})[int(an)] = val
        annees = sorted({a for d in com.values() for a in d})
        for t in p.tous:
            if t.type == "epci":
                pts = [
                    (a, additionner({c: com.get(f"COM|{c}", {}).get(a) for c in p.membres[t.code]}, p.membres[t.code]))
                    for a in annees
                ]
            else:
                d = com.get(f"{OBJET_MELODI[t.type]}|{t.code}", {})
                pts = [(a, d.get(a)) for a in annees]
            pts = [(a, v) for a, v in pts if v is not None]
            if len(pts) < 2:
                continue
            a0, v0, a1, v1 = pts[0][0], pts[0][1], pts[-1][0], pts[-1][1]
            sens = "passe" if v0 != v1 else "reste"
            lecture = f"La population {sens} de {formater(v0)} habitants en {a0} à {formater(v1)} en {a1}."
            pic = max(pts, key=lambda x: x[1])
            if pic[0] not in (a0, a1):
                lecture += f" Son plus haut niveau : {formater(pic[1])} habitants en {pic[0]}."
            sortie.setdefault(t.cle, []).append(
                courbe(
                    "population",
                    "Population depuis les premiers recensements",
                    "S024",
                    "habitants",
                    [{"nom": t.nom, "points": pts}],
                    lecture,
                    [
                        f"Géographie au 1er janvier {CONFIG.millesime_geo} : les communes fusionnées sont additionnées "
                        "sur toute la période. Population sans doubles comptes pour les premiers recensements, "
                        "population municipale ensuite."
                    ],
                )
            )
    if _a_colonnes(con, "brut_S023", "AGE", "SEX"):
        modalites = [f"Y{a}" for a in range(100)] + ["Y_GE100"]
        annee = derniere_periode(con, "brut_S023")
        d = melodi(con, "brut_S023", p, {"SEX": "_T", "AGE": modalites, "TIME_PERIOD": annee}, ["AGE"])

        def tranches(valeurs: dict) -> dict:
            sortie_t = {}
            for lib, a, b in TRANCHES_AGE:
                codes = [(f"Y{x}",) for x in range(a, min(b, 100))] + ([("Y_GE100",)] if b > 100 else [])
                sortie_t[lib] = sum(valeurs[k][0] or 0 for k in codes if k in valeurs)
            return sortie_t

        par_terr = {k: tranches(v) for k, v in d.items()}
        cats = [(lib, lib) for lib, _, _ in TRANCHES_AGE]
        fr = par_terr.get(("france", "F"), {})
        dep = par_terr.get(p.departement.cle, {})
        for t in p.tous:
            v = par_terr.get(t.cle)
            if not v:
                continue
            refs = [("France", fr)] if t.type == "departement" else [(p.departement.nom, dep), ("France", fr)]
            sortie.setdefault(t.cle, []).append(
                repartition("ages", "Structure par âge", "S023", annee, cats, v, refs, unite="habitants")
            )
    return sortie


# ------------------------------------------------------------------------- revenus


def absence_filosofi(v: dict, ident: str, titre: str, mesure: str) -> dict:
    """Le secret (CONF_STATUS = C) n'est dit que lorsque le producteur le déclare ; sinon la valeur n'est pas diffusée."""
    if v.get((mesure,), (None, None))[1] == "secret":
        return vue_absente(
            ident, titre, "secret", "Le producteur protège ces valeurs (secret statistique ou fiscal).", "S033"
        )
    return vue_absente(ident, titre, "non_diffuse_maille", "L'INSEE ne publie pas ce détail à cette échelle.", "S033")


def vues_revenus(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S033", "FILOSOFI_MEASURE", "CONF_STATUS"):
        return {}
    annee = derniere_periode(con, "brut_S033")
    d = melodi(con, "brut_S033", p, {"TIME_PERIOD": annee}, ["FILOSOFI_MEASURE"], conf=True)
    sortie: dict = {}
    bornes = [
        ("D1_SL", "1 sur 10 vit avec moins de"),
        ("Q1_SL", "1 sur 4 vit avec moins de"),
        ("MED_SL", "Médiane"),
        ("Q3_SL", "1 sur 4 vit avec plus de"),
        ("D9_SL", "1 sur 10 vit avec plus de"),
    ]

    def ligne_intervalle(nom: str, v: dict) -> dict | None:
        vals = {k: v.get((k,), (None, None))[0] for k, _ in bornes}
        if any(x is None for x in vals.values()):
            return None
        return {
            "nom": nom,
            "bornes": [{"cle": k, "libelle": lib, "valeur": vals[k], "texte": formater(vals[k])} for k, lib in bornes],
        }

    fr = d.get(("france", "FM"), {})  # ce jeu ne couvre que la France métropolitaine
    metro = "France métropolitaine"
    dep = d.get(p.departement.cle, {})
    for t in p.tous:
        v = d.get(t.cle, {})
        vues = []
        ici = ligne_intervalle(t.nom, v)
        if ici:
            lignes = [
                ici,
                *[
                    x
                    for x in (
                        ligne_intervalle(p.departement.nom, dep) if t.type != "departement" else None,
                        ligne_intervalle(metro, fr),
                    )
                    if x
                ],
            ]
            med = ici["bornes"][2]["texte"]
            rapport = v.get(("IR_D9_D1_SL",), (None, None))[0]
            lecture = f"La moitié des habitants vit avec moins de {med} € par an et par unité de consommation."
            if rapport is not None:
                lecture += (
                    f" Les 10 % les plus aisés disposent d'au moins {formater(rapport, 1)} fois "
                    "le niveau de vie maximal des 10 % les plus modestes."
                )
            vues.append(
                {
                    "id": "niveaux",
                    "type": "intervalles",
                    "titre": "Écarts de niveau de vie",
                    "source": "S033",
                    "periode": annee,
                    "unite": "€ par an",
                    "lecture": lecture,
                    "lignes": lignes,
                    "notes": [],
                }
            )
        else:
            mediane = v.get(("MED_SL",), (None, None))[0]
            if mediane is not None:  # sans déciles publiés, la médiane reste comparable au département et à la France
                refs = ([(p.departement.nom, dep)] if t.type != "departement" else []) + [(metro, fr)]
                lignes = [{"libelle": t.nom, "mesure": mediane, "mesure_texte": formater(mediane), "refs": []}]
                lignes += [
                    {"libelle": n, "mesure": r[("MED_SL",)][0], "mesure_texte": formater(r[("MED_SL",)][0]), "refs": []}
                    for n, r in refs
                    if r.get(("MED_SL",), (None, None))[0] is not None
                ]
                vues.append(
                    {
                        "id": "niveaux",
                        "type": "repartition",
                        "titre": "Niveau de vie médian",
                        "source": "S033",
                        "periode": annee,
                        "unite": "€ par an",
                        "unite_valeur": None,
                        "total_texte": None,
                        "references": [],
                        "lignes": lignes,
                        "lecture": f"La moitié des habitants vit avec moins de {formater(mediane)} € par an "
                        "et par unité de consommation.",
                        "notes": ["L'INSEE ne publie pas les déciles à cette échelle : seule la médiane est disponible."],
                    }
                )
            else:
                vues.append(absence_filosofi(v, "niveaux", "Écarts de niveau de vie", "MED_SL"))
        part = {k: v.get((k,), (None, None))[0] for k, _ in REVENU}
        if all(x is not None for x in part.values()):
            lignes = []
            for k, lib in REVENU:
                refs = [
                    {
                        "nom": n,
                        "mesure": r.get((k,), (None, None))[0],
                        "mesure_texte": formater(r.get((k,), (None, None))[0], 1),
                    }
                    for n, r in ([(p.departement.nom, dep)] if t.type != "departement" else []) + [(metro, fr)]
                    if r.get((k,), (None, None))[0] is not None
                ]
                lignes.append({"libelle": lib, "mesure": part[k], "mesure_texte": formater(part[k], 1), "refs": refs})
            vues.append(
                {
                    "id": "composition",
                    "type": "repartition",
                    "titre": "Composition du revenu disponible",
                    "source": "S033",
                    "periode": annee,
                    "unite": "%",
                    "lecture": f"Les revenus d'activité représentent {lignes[0]['mesure_texte']} % "
                    f"du revenu disponible, les retraites et pensions {lignes[1]['mesure_texte']} %.",
                    "lignes": lignes,
                    "notes": ["Les impôts directs viennent en déduction : la somme des parts positives dépasse 100 %."],
                    "references": [
                        n for n, _ in ([(p.departement.nom, 0)] if t.type != "departement" else []) + [(metro, 0)]
                    ],
                    "unite_valeur": None,
                    "total_texte": None,
                }
            )
        else:
            vues.append(absence_filosofi(v, "composition", "Composition du revenu disponible", "S_EI_DI"))
        sortie[t.cle] = vues
    return sortie


# ------------------------------------------------------------------------- santé


def apl_series(chemin, feuilles: list[str]) -> dict[str, dict]:
    """APL par millésime et par commune : (valeur tous âges, restreintes, population standardisée)."""
    sortie: dict[str, dict] = {}
    for feuille in feuilles:
        motifs = {
            "code": ["^Code commune INSEE$"],
            "tous": ["^APL aux médecins généralistes$"],
            "m65": [r"^APL aux médecins généralistes de 65 ans"],
            "m62": [r"^APL aux médecins généralistes de 62 ans"],
            "m60": [r"^APL aux médecins généralistes de 60 ans"],
            "poids": ["^Population standardisée"],
        }
        res, lignes = lire_tableur(chemin, motifs, feuille)
        d = {}
        for ligne in lignes:
            code = ligne[res["code"]]
            if code and re.fullmatch(r"\d[\dAB]\d{3}", str(code)):
                d[str(code)] = {k: ligne[res[k]] for k in ("tous", "m65", "m62", "m60", "poids")}
        sortie[feuille[-4:]] = d
    return sortie


def vues_sante(con, p: Portee, cfg=CONFIG) -> dict:
    fichiers = list((cfg.brutes / "S096").glob("*.xlsx"))
    sortie: dict = {}
    if fichiers:
        from openpyxl import load_workbook

        wb = load_workbook(fichiers[0], read_only=True)
        feuilles = sorted(n for n in wb.sheetnames if re.fullmatch(r"APL 20\d{2}", n))
        wb.close()
        try:
            apl = apl_series(fichiers[0], feuilles)
        except ValueError:  # feuille de forme inattendue : pas de série plutôt qu'une série fausse
            apl = {}
        annees = sorted(apl)

        def ponderee(codes: list[str], annee: str, cle: str = "tous") -> float | None:
            lignes = [apl[annee][c] for c in codes if c in apl[annee] and apl[annee][c][cle] is not None]
            poids = sum(x["poids"] or 0 for x in lignes)
            return sum(x[cle] * (x["poids"] or 0) for x in lignes) / poids if poids else None

        ref_dep = {a: ponderee(p.communes_de(p.departement), a) for a in annees}
        ref_fr = {a: ponderee(list(apl[a]), a) for a in annees}
        for t in p.tous:
            codes = p.communes_de(t)
            pts = [(int(a), ponderee(codes, a)) for a in annees]
            if not annees or pts[-1][1] is None:
                continue
            series = [{"nom": t.nom, "points": pts}]
            if t.type != "departement":
                series.append({"nom": p.departement.nom, "points": [(int(a), ref_dep[a]) for a in annees]})
            series.append({"nom": "France", "points": [(int(a), ref_fr[a]) for a in annees]})
            notes = (
                ["Moyenne pondérée par la population standardisée, comme le recommande la DREES."]
                if t.type != "commune"
                else []
            )
            vues = [
                courbe(
                    "apl",
                    "Accessibilité aux médecins généralistes",
                    "S096",
                    "consultations par an et par habitant",
                    series,
                    f"{formater(pts[-1][1], 1)} consultations accessibles par an et par habitant en {pts[-1][0]}, "
                    f"contre {formater(pts[0][1], 1)} en {pts[0][0]}.",
                    notes,
                    1,
                )
            ]
            dern = annees[-1]
            lignes = []
            for cle, lib in (
                ("tous", "Tous les médecins"),
                ("m65", "Médecins de 65 ans ou moins"),
                ("m62", "Médecins de 62 ans ou moins"),
                ("m60", "Médecins de 60 ans ou moins"),
            ):
                v = ponderee(codes, dern, cle)
                if v is not None:
                    lignes.append({"libelle": lib, "mesure": round(v, 2), "mesure_texte": formater(v, 1), "refs": []})
            if len(lignes) == 4:
                vues.append(
                    {
                        "id": "relais",
                        "type": "repartition",
                        "titre": "Si les médecins les plus âgés cessaient leur activité",
                        "source": "S096",
                        "periode": dern,
                        "unite": "consultations",
                        "unite_valeur": None,
                        "total_texte": None,
                        "lecture": f"Sans les médecins de plus de 60 ans, l'accès passerait de {lignes[0]['mesure_texte']} "
                        f"à {lignes[3]['mesure_texte']} consultations par an et par habitant.",
                        "lignes": lignes,
                        "notes": [],
                        "references": [],
                    }
                )
            sortie[t.cle] = vues
    if _a_colonnes(con, "brut_S085", "FACILITY_DOM", "FACILITY_SDOM", "FACILITY_TYPE"):
        for t, vues in vues_equipements(con, p).items():
            liste = next(v for v in vues if v["id"] == "liste")
            sante = [g for g in liste["groupes"] if g["domaine"] == "D"]
            sortie.setdefault(t, []).append(
                {**liste, "id": "soins", "titre": "Professionnels et établissements présents", "groupes": sante}
            )
    return sortie


def _etat_civil(con, p: Portee, table: str, mesure: str) -> dict[tuple[str, str], dict[int, float | None]]:
    """{(type, code): {année: nombre}} d'un fichier de l'état civil par commune (naissances ou décès)."""
    if not _a_colonnes(con, table, "EC_MEASURE"):
        return {}
    return {cle: {int(a): x[0] for (a,), x in v.items()}
            for cle, v in melodi(con, table, p, {"EC_MEASURE": mesure}, ["TIME_PERIOD"]).items()}


CHAMP_ETAT_CIVIL = ("Naissances de mères domiciliées et décès de personnes domiciliées dans le territoire, enregistrés en "
                    "France (état civil).")
PEU_D_EVENEMENTS = ("Une commune peu peuplée compte peu de naissances et de décès : d'une année à l'autre, l'écart peut "
                    "tenir à quelques événements. Le total de la période est plus solide.")


def _naissances(n: float) -> str:
    """« 0 naissance », « 1 naissance », « 2 naissances » (décès est invariable)."""
    return f"{formater(n)} naissance{'s' if n >= 2 else ''}"


def vues_etat_civil(con, p: Portee) -> dict:
    """Naissances (S028) et décès (S367) de chaque année, et leur différence, le solde naturel. Les deux fichiers de
    l'INSEE ont les mêmes communes et les mêmes années ; une année absente de l'un n'a pas de solde (rien n'est
    déduit). Le solde migratoire annuel n'est pas calculé : les populations légales de deux années voisines ne se
    comparent pas (recensement, au moins cinq ans)."""
    nais, deces = _etat_civil(con, p, "brut_S028", "LVB"), _etat_civil(con, p, "brut_S367", "DTH")
    sortie: dict = {}
    for t in p.tous:
        n, m = nais.get(t.cle, {}), deces.get(t.cle, {})
        annees = sorted(set(n) | set(m))
        if len(annees) < 2:
            continue
        vues = sortie.setdefault(t.cle, [])
        a0, a1 = annees[0], annees[-1]
        series = [{"nom": nom, "points": [(a, d.get(a)) for a in annees], "absent": "non publié"}
                  for nom, d in (("Naissances domiciliées", n), ("Décès domiciliés", m)) if d]

        def en(a: int, n=n, m=m) -> str:
            mots = [_naissances(n[a])] if n.get(a) is not None else []
            return " et ".join(mots + ([f"{formater(m[a])} décès"] if m.get(a) is not None else []))

        lecture = f"{en(a1)} en {a1}, contre {en(a0)} en {a0}." if en(a1) and en(a0) else ""
        titre = "Naissances et décès domiciliés" if m else "Naissances domiciliées"
        vues.append(courbe("naissances", titre, "S028", "nombre par an" if m else "naissances", series, lecture,
                           [CHAMP_ETAT_CIVIL] if m else []))
        communes = [a for a in annees if n.get(a) is not None and m.get(a) is not None]
        if len(communes) < 2:
            continue
        solde = {a: n[a] - m[a] for a in communes}
        fin = communes[-1]
        plus_de, moins_de = ("naissances", "décès") if solde[fin] > 0 else ("décès", "naissances")
        depuis = fin
        for a in reversed(communes):
            if solde[a] * solde[fin] <= 0:
                break
            depuis = a
        lecture = (f"En {fin} : {_naissances(n[fin])} et {formater(m[fin])} décès, soit un solde naturel de "
                   f"{formater(solde[fin], 0, True)}.")
        if solde[fin] and depuis != fin:
            # Depuis la première année du fichier, rien n'est dit d'avant : la phrase donne les deux bornes.
            quand = f"de {depuis} à {fin}" if depuis == communes[0] else f"depuis {depuis}"
            lecture += f" Plus de {plus_de} que de {moins_de} chaque année {quand}."
        sn, sm = sum(n[a] for a in communes), sum(m[a] for a in communes)
        notes = [f"De {communes[0]} à {fin} : {_naissances(sn)} et {formater(sm)} décès, soit un solde naturel de "
                 f"{formater(sn - sm, 0, True)} sur la période.", CHAMP_ETAT_CIVIL]
        if t.type == "commune":
            notes.append(PEU_D_EVENEMENTS)
        vues.append(barres_annuelles(
            "solde_naturel", "Solde naturel, chaque année", "S367", "naissances moins décès", "Solde naturel",
            [(a, solde.get(a)) for a in annees],
            [("Naissances", [n.get(a) for a in annees]), ("Décès", [m.get(a) for a in annees])],
            lecture, "plus de naissances que de décès", "plus de décès que de naissances", notes))
    return sortie


def vues_demographie_menages(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S030", "NOC", "AGE"):
        ages = [("Y15T24", "15 à 24 ans"), ("Y25T39", "25 à 39 ans"), ("Y40T54", "40 à 54 ans"),
                ("Y55T64", "55 à 64 ans"), ("Y65T79", "65 à 79 ans"), ("Y_GE80", "80 ans ou plus")]
        _repartitions(con, p, sortie, "brut_S030", "S030", "personnes_seules", "Personnes vivant seules, par âge",
                      {"RP_MEASURE": "ONEPERS", "NOC": "P1", "OCS": "DW_MAIN", "COUPLE": "_T", "CIVIL_STATUS": "_T"},
                      "AGE", ages, "personnes")
    if _a_colonnes(con, "brut_S032", "TFN", "NCH"):
        types = [("21", "Couple sans enfant"), ("22", "Couple avec enfant"), ("12", "Mère seule avec enfant"),
                 ("11", "Père seul avec enfant")]
        _repartitions(con, p, sortie, "brut_S032", "S032", "familles", "Types de familles",
                      {"RP_MEASURE": "NBFAM", "NCH": "_T"}, "TFN", types, "familles")
    return sortie


CATEGORIES_SOCIALES = [
    ("1", "Agriculteurs exploitants"), ("2", "Artisans, commerçants et chefs d'entreprise"),
    ("3", "Cadres et professions intellectuelles supérieures"), ("4", "Professions intermédiaires"),
    ("5", "Employés"), ("6", "Ouvriers"), ("7", "Retraités"), ("9", "Autres inactifs"),
]


def vues_categories_sociales(con, p: Portee) -> dict:
    """Population de 15 ans ou plus par catégorie socioprofessionnelle (exploitation complémentaire du recensement)."""
    sortie: dict = {}
    if _a_colonnes(con, "brut_S313", "PCS", "AGE"):
        _repartitions(con, p, sortie, "brut_S313", "S313", "categories_sociales",
                      "Population de 15 ans ou plus par catégorie socioprofessionnelle",
                      {"RP_MEASURE": "POP", "SEX": "_T", "AGE": "Y_GE15"}, "PCS", CATEGORIES_SOCIALES, "personnes")
    return sortie


def vues_education(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S111", "EDUC"):
        niveaux = [("001T100_RP", "Aucun diplôme ou certificat d'études"), ("200_RP", "Brevet des collèges"),
                   ("300_RP", "CAP, BEP"), ("350T351_RP", "Baccalauréat"), ("500_RP", "Bac + 2"),
                   ("600_RP", "Bac + 3 ou + 4"), ("700_RP", "Bac + 5 ou plus")]
        _repartitions(con, p, sortie, "brut_S111", "S111", "diplomes", "Diplôme le plus élevé des 15 ans ou plus",
                      {"RP_MEASURE": "POP", "AGE": "Y_GE15", "SEX": "_T"}, "EDUC", niveaux, "personnes")
    return sortie


def vues_securite(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S112", "indicateur", "est_diffuse", "CODGEO_2026"):
        return {}
    annees = [r[0] for r in con.execute("SELECT DISTINCT annee FROM brut_S112 ORDER BY 1 DESC LIMIT 3").fetchall()][::-1]
    if not annees:
        return {}
    con.execute("CREATE OR REPLACE TEMP TABLE _communes (code VARCHAR)")
    con.executemany("INSERT INTO _communes VALUES (?)", [[c.code] for c in p.communes])
    val: dict = {}
    unites: dict[str, str] = {}
    for code, annee, ind, unite, n, tx, diff in con.execute(
        f"""SELECT lpad(CODGEO_2026, 5, '0'), annee, indicateur, unite_de_compte, nombre, taux_pour_mille, est_diffuse
            FROM brut_S112 JOIN _communes ON code = lpad(CODGEO_2026, 5, '0')
            WHERE annee IN ({", ".join(repr(a) for a in annees)})"""
    ).fetchall():
        unites[ind] = unite
        val[code, annee, ind] = (nombre(n), nombre(tx)) if diff == "diff" else (None, None)
    indicateurs = sorted(unites)
    sortie: dict = {}
    for t in p.tous:
        membres = p.communes_de(t)
        if not any(k[0] in membres for k in val):
            continue
        commune = t.type == "commune"
        rangs = []
        for ind in indicateurs:
            cells, sommes = [], []
            for a in annees:
                vals = [val.get((c, a, ind)) for c in membres]
                if any(x is not None and x[0] is None for x in vals):
                    cells.append(cellule(None, "non_diffuse" if commune else "incalculable"))
                    sommes.append(None)
                elif all(x is None for x in vals):
                    cells.append(cellule(None, "absent"))
                    sommes.append(None)
                else:
                    sommes.append(sum(x[0] for x in vals if x is not None))
                    cells.append(cellule(sommes[-1]))
            marquer_evolutions(cells, sommes, annees)
            if commune:
                x = val.get((t.code, annees[-1], ind))
                cells.append(cellule(x[1], decimales=1) if x and x[1] is not None
                             else cellule(None, "non_diffuse" if x else "absent"))
            rangs.append({"libelle": ind, "precision": unites[ind], "cellules": cells})
        if not commune and all(c["etat"] != "valeur" for r in rangs for c in r["cellules"]):
            sortie[t.cle] = [vue_absente(
                "delinquance", "Faits de délinquance enregistrés", "non_diffuse_maille",
                "Dans chaque catégorie, au moins une commune a une valeur que le ministère ne diffuse pas : additionner "
                "les autres donnerait un total incomplet. Les valeurs de chaque commune restent sur sa fiche.", "S112")]
            continue
        entetes = ["Catégorie", *annees] + ([f"Pour 1 000 habitants en {annees[-1]}"] if commune else [])
        notes = ["« Non diffusé » : le ministère ne publie pas les petits nombres d'une commune ; la valeur n'est pas "
                 "nulle pour autant.",
                 "Flèches : hausse ou baisse du nombre de faits par rapport à l'année précédente. Une hausse peut "
                 "aussi venir de plaintes plus nombreuses, par exemple pour les violences intrafamiliales."]
        if not commune:
            notes.append("« Non calculable » : au moins une commune a une valeur non diffusée, la somme serait "
                         "incomplète.")
        lecture = ("Faits enregistrés par la police et la gendarmerie là où ils ont été commis. Ils ne mesurent pas "
                   "toute la délinquance, seulement ce qui a été déclaré ou constaté.")
        sortie[t.cle] = [grille("delinquance", "Faits de délinquance enregistrés", "S112", f"{annees[0]}-{annees[-1]}",
                                entetes, rangs, lecture, notes)]
    return sortie


def vues_soldes(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S025", "RP_MEASURE"):
        return {}
    periodes = [r[0] for r in con.execute("SELECT DISTINCT TIME_PERIOD FROM brut_S025 WHERE RP_MEASURE = 'POP' "
                                          "ORDER BY 1 DESC LIMIT 2").fetchall()]
    if len(periodes) < 2:
        return {}
    fin, debut = periodes
    d = melodi(con, "brut_S025", p, {"RP_MEASURE": ["POP", "BRTH", "DEATH"], "OCS": "_T",
                                     "TIME_PERIOD": [debut, fin]}, ["RP_MEASURE", "TIME_PERIOD"])
    sortie: dict = {}
    for t in p.tous:
        v = {k: x[0] for k, x in d.get(t.cle, {}).items()}
        p1, p2 = v.get(("POP", debut)), v.get(("POP", fin))
        n, m = v.get(("BRTH", fin)), v.get(("DEATH", fin))
        if None in (p1, p2, n, m):
            continue
        naturel, total = n - m, p2 - p1
        faits = [(f"Population en {debut}", formater(p1)), (f"Population en {fin}", formater(p2)),
                 ("Naissances", formater(n)), ("Décès", formater(m)),
                 ("Solde naturel (naissances moins décès)", formater(naturel, 0, True)),
                 ("Solde migratoire apparent (arrivées moins départs)", formater(total - naturel, 0, True))]
        principal = "le solde naturel" if abs(naturel) >= abs(total - naturel) else "les arrivées et les départs"
        sortie[t.cle] = [{"id": "soldes", "type": "faits", "titre": f"Naissances, décès et migrations de {debut} à {fin}",
                          "source": "S025", "periode": f"{debut}-{fin}", "notes": [],
                          "lecture": f"L'évolution de la population s'explique surtout par {principal}.",
                          "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits]}]
    return sortie


# Résidence un an avant le recensement : (clé, libellé, codes de l'INSEE). « Autre région » réunit la métropole (23) et les
# départements d'outre-mer (24) ; 25T32, « hors métropole ou DOM », réunit les collectivités d'outre-mer et l'étranger.
RESIDENCE_ANTERIEURE = [
    ("meme", "Même logement", ["11"]),
    ("commune", "Même commune", ["12"]),
    ("departement", "Autre commune du département", ["21"]),
    ("region", "Autre département de la région", ["22"]),
    ("france", "Autre région de France", ["23", "24"]),
    ("etranger", "Étranger ou collectivité d'outre-mer", ["25T32"]),
]
HORS_DEPARTEMENT = ["22", "23", "24", "25T32"]
AGES_ARRIVANTS = [("Y1T14", "1 à 14 ans"), ("Y15T24", "15 à 24 ans"), ("Y25T54", "25 à 54 ans"),
                  ("Y_GE55", "55 ans ou plus")]
# L'INSEE conseille six ans entre deux recensements comparés depuis le report de l'enquête annuelle de 2021.
ECART_RECENSEMENTS = 6
CHAMP_MIGRATIONS = ("Habitants d'un an ou plus, selon leur logement au 1er janvier de l'année précédente : des personnes, "
                    "pas des déménagements. Les départs ne sont pas dans ce fichier.")
DEPLACEMENTS_INTERNES = {
    "epci": "Une « autre commune » peut être une commune de l'intercommunalité : le fichier ne les sépare pas.",
    "departement": "Une « autre commune » peut être une commune du département : le fichier ne les sépare pas.",
}


def _residents(n: float) -> tuple[str, str]:
    """(« 12 habitants », « vivaient ») ; l'accord suit le nombre affiché."""
    plusieurs = round(n) >= 2
    return f"{formater(n)} habitant{'s' if plusieurs else ''}", "vivaient" if plusieurs else "vivait"


def vues_migrations(con, p: Portee) -> dict:
    """Où vivaient les habitants un an avant le recensement (S368), et l'âge de ceux qui vivaient dans une autre commune.
    Pour une intercommunalité ou un département, « une autre commune » compte aussi les déplacements internes : le texte
    le dit, et le département est lu par ceux qui vivaient hors de ses limites. La période comparée est la dernière à six
    ans ou plus."""
    if not _a_colonnes(con, "brut_S368", "PREV_RES_AREA", "AGE"):
        return {}
    periodes = sorted(r[0] for r in con.execute("SELECT DISTINCT TIME_PERIOD FROM brut_S368").fetchall())
    fin = periodes[-1]
    avant = max((x for x in periodes if int(fin) - int(x) >= ECART_RECENSEMENTS), default=None)
    d = melodi(con, "brut_S368", p, {"RP_MEASURE": "POP", "TIME_PERIOD": [x for x in (avant, fin) if x]},
               ["TIME_PERIOD", "AGE", "PREV_RES_AREA"])

    def lire(cle, periode, age: str | None = "Y_GE1", zone: str | None = None) -> dict[str, float | None]:
        """{zone: valeur} pour un âge, ou {âge: valeur} pour une zone."""
        return {(z if zone is None else a): x[0] for (q, a, z), x in d.get(cle, {}).items()
                if q == periode and (a == age if zone is None else z == zone)}

    def arrivees(zones: dict, codes: list[str]) -> tuple[float, float] | None:
        """(effectif, part des habitants) de ceux qui vivaient dans ces zones ; rien si une valeur manque."""
        n, total = additionner(zones, codes), zones.get("_T")
        return (n, n / total * 100) if n is not None and total else None

    def categories(zones: dict) -> dict[str, float | None]:
        return {cle: additionner(zones, codes) for cle, _, codes in RESIDENCE_ANTERIEURE}

    france = next((c for c in (("france", "F"), ("france", "FM")) if d.get(c)), None)
    dep = lire(p.departement.cle, fin)
    cats = [(cle, libelle) for cle, libelle, _ in RESIDENCE_ANTERIEURE]
    sortie: dict = {}
    for t in p.tous:
        zones = lire(t.cle, fin)
        valeurs = categories(zones)
        if not zones.get("_T") or None in valeurs.values():
            continue
        est_dep = t.type == "departement"
        refs = [] if est_dep or not dep else [(p.departement.nom, categories(dep))]
        if france:
            refs.append(("France", categories(lire(france, fin))))
        vue = repartition("residence_anterieure", "Part des habitants qui vivaient dans un autre logement un an plus tôt",
                          "S368", fin, cats, valeurs, refs, total=zones["_T"], unite="habitants", sans_barre=("meme",))
        changes = additionner(zones, ["12", "20_30"])
        if vue["type"] == "repartition" and changes is not None:
            vue["lecture"] = _lecture_arrivees(t, arrivees, zones, lire(t.cle, avant) if avant else {}, avant, dep,
                                               lire(france, fin) if france else {})
            meme = valeurs["meme"] / zones["_T"] * 100
            if changes < CONFIG.denominateur_non_diffusion:
                vue = _peu_de_changements(vue, zones, changes, arrivees)
            else:
                vue["notes"] = [f"En part de l'ensemble des habitants d'un an ou plus ; les autres ({formater(meme, 1)} %) "
                                "vivaient déjà dans le même logement.", CHAMP_MIGRATIONS,
                                *([DEPLACEMENTS_INTERNES["epci"]] if t.type == "epci" else []), *vue["notes"]]
        sortie.setdefault(t.cle, []).append(vue)
        ages = lire(t.cle, fin, zone="20_30")
        # Sans personne venue d'une autre commune, il n'y a pas d'âge à répartir : la première vue le dit.
        if zones.get("20_30") and all(ages.get(a) is not None for a, _ in AGES_ARRIVANTS):
            refs = [] if est_dep or not dep else [(p.departement.nom, lire(p.departement.cle, fin, zone="20_30"))]
            if france:
                refs.append(("France", lire(france, fin, zone="20_30")))
            vue = repartition("arrivants_ages", "Habitants qui vivaient dans une autre commune un an plus tôt, par âge",
                              "S368", fin, AGES_ARRIVANTS, ages, refs, unite="habitants")
            if vue["type"] == "repartition":
                internes = DEPLACEMENTS_INTERNES.get(t.type)
                vue["notes"] = [CHAMP_MIGRATIONS, *([internes] if internes else []), *vue["notes"]]
            sortie[t.cle].append(vue)
    return sortie


def _peu_de_changements(vue: dict, zones: dict, changes: float, arrivees) -> dict:
    """Moins de vingt habitants ont changé de logement : les nombres d'ensemble, sans l'origine (RG16). Un zéro est dit."""
    def fait(libelle: str, codes: list[str]) -> dict:
        n, part = arrivees(zones, codes)
        return {"libelle": libelle, "valeur_texte": f"{formater(n)} ({formater(part, 1)} %)"}

    notes = [f"Moins de {CONFIG.denominateur_non_diffusion} habitants vivaient dans un autre logement : le détail de leur "
             "origine n'est pas publié."] if changes else []
    return {"id": vue["id"], "type": "faits", "titre": "Logement des habitants un an plus tôt", "source": vue["source"],
            "periode": vue["periode"], "lecture": vue["lecture"], "notes": [*notes, CHAMP_MIGRATIONS],
            "lignes": [fait("Même logement", ["11"]), fait("Autre logement de la commune", ["12"]),
                       fait("Autre commune", ["20_30"])]}


def _lecture_arrivees(t: Territoire, arrivees, zones: dict, zones_avant: dict, avant: str | None, dep: dict,
                      france: dict) -> str:
    """Combien d'habitants vivaient ailleurs un an plus tôt. Sous le seuil de prudence du recensement, l'effectif est un
    ordre de grandeur : il n'est comparé ni au département ni au recensement précédent."""
    est_dep = t.type == "departement"
    codes = HORS_DEPARTEMENT if est_dep else ["20_30"]
    n, part = arrivees(zones, codes)
    if not n:
        ou = "hors du département" if est_dep else "dans une autre commune"
        return f"Aucun habitant recensé ne vivait {ou} un an plus tôt."
    qui, vivaient = _residents(n)
    ou = {"epci": "dans une autre commune, de l'intercommunalité ou non",
          "departement": "hors du département"}.get(t.type, "dans une autre commune")
    if fiabilite_effectif(n) == "C":
        return (f"Un an plus tôt, environ {qui} {vivaient} {ou} ({formater(part, 1)} %) : moins de {CONFIG.rp_prudence} "
                "personnes, ordre de grandeur seulement.")
    ancien = arrivees(zones_avant, codes) if zones_avant else None
    repere = arrivees(france if est_dep else dep, codes)
    ensemble = "la France" if est_dep else "l'ensemble du département"
    reperes = []
    if ancien and fiabilite_effectif(ancien[0]) != "C":
        reperes.append(f"{formater(ancien[1], 1)} % au recensement de {avant}")
    if repere:
        reperes.append(f"{formater(repere[1], 1)} % pour {ensemble}")
    contre = ", contre " + " et ".join(reperes) if reperes else ""
    dedans = additionner(zones, ["21"])
    detail = ""
    if dedans is not None:
        detail = (f" ; {formater(dedans)} vivaient dans une autre commune du département" if est_dep
                  else f", dont {formater(dedans)} dans le département")
    return f"Un an plus tôt, {qui} {vivaient} {ou} ({formater(part, 1)} %{contre}){detail}."


def vues_ecoles(con, p: Portee) -> dict:
    if not (_a_colonnes(con, "brut_S106", "numero_ecole", "nombre_total_eleves")
            and _a_colonnes(con, "brut_S105", "identifiant_de_l_etablissement", "code_commune")):
        return {}
    rentree = con.execute("SELECT max(rentree_scolaire) FROM brut_S106").fetchone()[0]
    lignes = _vers_communes(con, _par_commune(con, """
        SELECT a.code_commune, e.secteur, count(*), sum(TRY_CAST(e.nombre_total_eleves AS DOUBLE))
        FROM brut_S106 e JOIN (SELECT identifiant_de_l_etablissement AS uai, any_value(code_commune) AS code_commune
                               FROM brut_S105 GROUP BY 1) a ON a.uai = e.numero_ecole
        WHERE e.rentree_scolaire = ? GROUP BY 1, 2""", [rentree]))
    sortie: dict = {}
    for t in p.tous:
        cumul: dict = {}
        for c in p.communes_de(t):
            for secteur, n, eleves in lignes.get(c, []):
                cle = "public" if secteur == "PUBLIC" else "prive"
                x = cumul.setdefault(cle, [0, 0.0])
                x[0] += n
                x[1] += eleves or 0
        if not cumul:
            sortie[t.cle] = [{"id": "ecoles", "type": "faits", "titre": "Écoles et élèves", "source": "S106",
                              "periode": rentree, "notes": [], "lignes": [],
                              "lecture": f"Aucune école publique ou privée sous contrat à la rentrée {rentree}."}]
            continue
        pu, pr = cumul.get("public", [0, 0.0]), cumul.get("prive", [0, 0.0])
        faits = [("Écoles publiques", formater(pu[0])), ("Élèves des écoles publiques", formater(pu[1])),
                 ("Écoles privées sous contrat", formater(pr[0])),
                 ("Élèves des écoles privées sous contrat", formater(pr[1]))]
        sortie[t.cle] = [{"id": "ecoles", "type": "faits", "titre": "Écoles et élèves", "source": "S106",
                          "periode": rentree, "notes": [], "lecture": None,
                          "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits]}]
    return sortie


PROFESSIONS_APL = [("infirmiers", "Infirmiers"), ("kinésithérapeutes", "Masseurs-kinésithérapeutes"),
                   ("chirurgiens-dentistes", "Chirurgiens-dentistes"), ("sages-femmes", "Sages-femmes")]


def vues_soignants(con, p: Portee) -> dict:
    """Accessibilité potentielle localisée aux autres professions de santé de proximité (DREES).

    Une intercommunalité ou le département : moyenne des APL communaux pondérée par la population standardisée,
    comme la DREES le prescrit pour agréger l'indicateur."""
    if not _a_colonnes(con, "brut_S315", "apl", "population_standardisee"):
        return {}
    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
    apl: dict[tuple[str, str], list[float]] = {}
    for code, valeur, poids, fichier in con.execute(
        "SELECT code_commune, TRY_CAST(apl AS DOUBLE), TRY_CAST(population_standardisee AS DOUBLE), fichier "
        "FROM brut_S315 WHERE code_commune IS NOT NULL"
    ).fetchall():
        prof = next((k for k, _ in PROFESSIONS_APL if k in fichier), None)
        if prof is None or valeur is None or poids is None:
            continue
        x = apl.setdefault((passage.get(code, code), prof), [0.0, 0.0])
        x[0] += valeur * poids
        x[1] += poids

    def moyenne(codes: list[str], prof: str) -> float | None:
        s = [apl[c, prof] for c in codes if (c, prof) in apl]
        poids = sum(x[1] for x in s)
        return sum(x[0] for x in s) / poids if poids else None

    tout = p.communes_de(p.departement)
    sortie: dict = {}
    for t in p.tous:
        membres = p.communes_de(t)
        rangs = []
        for prof, lib in PROFESSIONS_APL:
            ici = moyenne(membres, prof)
            if ici is None:
                continue
            cells = [cellule(ici, decimales=1)]
            if t.type != "departement":
                cells.append(cellule(moyenne(tout, prof), decimales=1))
            rangs.append({"libelle": lib, "precision": "ETP pour 100 000 habitants", "cellules": cells})
        if not rangs:
            continue
        entetes = ["Profession", "Ce territoire"] + ([p.departement.nom] if t.type != "departement" else [])
        sortie[t.cle] = [grille(
            "autres_soignants", "Accès aux autres professionnels de santé", "S315", "2024", entetes, rangs,
            "Équivalents temps plein accessibles pour 100 000 habitants, compte tenu de la distance et de l'âge de "
            "la population (indicateur d'accessibilité potentielle localisée).",
            [] if t.type == "commune" else ["Moyenne des communes pondérée par leur population standardisée, comme la "
                                            "DREES le prescrit."])]
    return sortie


TRANCHES_RFR = ["0 à 10 000", "10 001 à 12 000", "12 001 à 15 000", "15 001 à 20 000", "20 001 à 30 000",
                "30 001 à 50 000", "50 001 à 100 000", "+ de 100 000"]


def vues_ircom(con, p: Portee) -> dict:
    """Foyers fiscaux par tranche de revenu fiscal de référence : la DGFiP ne détaille que les communes assez
    peuplées, et ne donne pas ces tranches pour une intercommunalité."""
    if not _a_colonnes(con, "brut_S210", "tranche", "foyers", "code_commune"):
        return {}
    titres = " ".join(f.get("titre", "") for f in lire_verrou().get("S210", {}).get("fichiers", []))
    m = re.search(r"revenus de (\d{4})", titres)
    lignes = _par_commune(con, "SELECT code_commune, tranche, foyers FROM brut_S210 WHERE tranche <> 'Total'")
    sortie: dict = {}
    for t in p.communes:
        ls = dict(lignes.get(t.code, []))
        if not ls:
            continue
        titre = "Foyers fiscaux par tranche de revenu fiscal de référence"
        if any(_num(v) is None for v in ls.values()):
            sortie[t.cle] = [vue_absente("tranches_rfr", titre, "secret",
                                         "La DGFiP couvre au moins une tranche par le secret statistique.", "S210")]
            continue
        cats = [(tr, f"{tr} €") for tr in TRANCHES_RFR if tr in ls]
        vue = repartition("tranches_rfr", titre, "S210", m.group(1) if m else None, cats,
                          {k: _num(v) for k, v in ls.items()}, [], unite="foyers", recensement=False)
        sortie[t.cle] = [vue]
    return sortie
