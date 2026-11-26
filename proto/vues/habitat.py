"""Vues détaillées : logement, foncier, équipements et services."""

from __future__ import annotations

import re

from ..acquisition import contrat
from ..chargement import colonnes, existe
from ..config import CONFIG
from ..entrepot import q
from ..formats import formater
from ..indicateurs import nombre
from .base import (
    Portee,
    _a_colonnes,
    _millesime_url,
    _num,
    _par_commune,
    _vers_communes,
    courbe,
    empilees,
    libelles_metadonnees,
    melodi,
    repartition,
    vue_absente,
)
from .economie import DESTINATIONS

TOTAUX_LOGEMENT = ("TDW", "L_STAY", "CARS", "CARPARK", "NOR", "TSH", "BUILD_END", "NRG_SRC")
# Découpages des résidences principales. Ne pas mêler les modalités qui se recouvrent (Locataire, C_GE1, Y_LT2021…).
DECOUPAGES_LOGEMENT = [
    (
        "statut",
        "Statut d'occupation",
        "TSH",
        ["100", "211", "221", "212_222", "300"],
        {
            "211": "Locataire du parc privé (vide)",
            "221": "Locataire du parc social (vide)",
            "212_222": "Locataire d'un meublé",
        },
    ),
    ("pieces", "Taille des logements", "NOR", ["R1", "R2", "R3", "R4", "R_GE5"], {}),
    (
        "anciennete",
        "Époque de construction",
        "BUILD_END",
        ["Y_LT1919", "Y1919T1945", "Y1946T1970", "Y1971T1990", "Y1991T2005", "Y2006TAAAA"],
        {"Y2006TAAAA": "Depuis 2006"},
    ),
    (
        "chauffage",
        "Énergie de chauffage",
        "NRG_SRC",
        ["TOWN_GAS", "ELC", "OIL", "BOT_GAS", "OTH"],
        {
            "TOWN_GAS": "Gaz de ville ou réseau de chaleur",
            "ELC": "Électricité",
            "OIL": "Fioul",
            "BOT_GAS": "Gaz en bouteilles ou en citerne",
            "OTH": "Autres (bois, solaire, géothermie…)",
        },
    ),
    ("emmenagement", "Ancienneté d'emménagement", "L_STAY", ["Y_LT2", "Y2T4", "Y5T9", "Y10T19", "Y20T29", "Y_GE30"], {}),
    (
        "voitures",
        "Voitures des ménages",
        "CARS",
        ["C0", "C1", "C_GE2"],
        {"C0": "Aucune voiture", "C1": "Une voiture", "C_GE2": "Deux voitures ou plus"},
    ),
]


# ------------------------------------------------------------------------- logement


def vues_logement(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S065", "OCS", *TOTAUX_LOGEMENT):
        base = {d: "_T" for d in TOTAUX_LOGEMENT} | {"RP_MEASURE": "DWELLINGS"}
        cat = melodi(con, "brut_S065", p, base | {"OCS": ["DW_MAIN", "DW_SEC_DW_OCC", "DW_VAC"]}, ["OCS", "TIME_PERIOD"])
        periodes = sorted({k[1] for v in cat.values() for k in v})
        noms = [
            ("DW_MAIN", "Résidences principales"),
            ("DW_SEC_DW_OCC", "Résidences secondaires"),
            ("DW_VAC", "Logements vacants"),
        ]
        for t in p.tous:
            v = cat.get(t.cle)
            if not v:
                continue
            series = [(lib, [v.get((k, a), (0, None))[0] or 0 for a in periodes]) for k, lib in noms]
            t0, t1 = sum(s[1][0] for s in series), sum(s[1][-1] for s in series)
            sortie.setdefault(t.cle, []).append(
                empilees(
                    "parc",
                    "Évolution du parc de logements",
                    "S065",
                    "logements",
                    periodes,
                    series,
                    f"Le parc compte {formater(t1)} logements en {periodes[-1]}, contre {formater(t0)} en {periodes[0]}.",
                )
            )

        def decoupe(ident, titre, dim, codes, noms_cours, ocs, labels):
            f = {k: v for k, v in base.items() if k != dim} | {dim: codes, "OCS": ocs, "TIME_PERIOD": periodes[-1]}
            d = melodi(con, "brut_S065", p, f, [dim])
            cats = [(c, noms_cours.get(c) or labels.get(c, c)) for c in codes]
            fr = {k[0]: x[0] for k, x in d.get(("france", "F"), {}).items()}
            dep = {k[0]: x[0] for k, x in d.get(p.departement.cle, {}).items()}
            for t in p.tous:
                v = {k[0]: x[0] for k, x in d.get(t.cle, {}).items()}
                if not v:
                    continue
                refs = [("France", fr)] if t.type == "departement" else [(p.departement.nom, dep), ("France", fr)]
                sortie.setdefault(t.cle, []).append(repartition(ident, titre, "S065", periodes[-1], cats, v, refs))

        decoupe(
            "types",
            "Maisons et appartements",
            "TDW",
            ["1", "2", "3T6"],
            {"3T6": "Autres logements"},
            "_T",
            libelles_metadonnees("S065", "TDW"),
        )
        for ident, titre, dim, codes, noms_cours in DECOUPAGES_LOGEMENT:
            decoupe(ident, titre, dim, codes, noms_cours, "DW_MAIN", libelles_metadonnees("S065", dim))
    if existe(con, "brut_S066"):
        cols = colonnes(con, "brut_S066")
        annees = sorted(int(m.group(1)) for c in cols if (m := re.fullmatch(r"pp_vacant_plus_2ans_(\d{2})", c)))
        if annees:
            noms_col = ", ".join(f'"pp_vacant_plus_2ans_{a}"' for a in annees)
            d = {r[0]: r[1:] for r in con.execute(f"SELECT CODGEO_26, {noms_col} FROM brut_S066").fetchall()}
            for t in p.communes:
                ligne = d.get(t.code)
                if not ligne:
                    continue
                pts = [
                    (2000 + a, None if str(x).strip().lower() == "s" else float(x))
                    for a, x in zip(annees, ligne, strict=True)
                ]
                connus = [(a, v) for a, v in pts if v is not None]
                if len(connus) < 2:
                    sortie.setdefault(t.cle, []).append(
                        vue_absente(
                            "vacance",
                            "Logements vacants depuis plus de deux ans",
                            "secret",
                            "Moins de 11 logements vacants : le producteur protège ces valeurs "
                            "(secret statistique et fiscal).",
                            "S066",
                        )
                    )
                    continue
                notes = (
                    ["Une année sous le seuil de 11 logements reste secrète : elle apparaît comme un trou dans la courbe."]
                    if len(connus) < len(pts)
                    else []
                )
                sortie.setdefault(t.cle, []).append(
                    courbe(
                        "vacance",
                        "Logements vacants depuis plus de deux ans",
                        "S066",
                        "logements",
                        [{"nom": t.nom, "points": pts, "absent": "secret"}],
                        f"{formater(connus[-1][1])} logements privés sont vacants depuis plus de deux ans "
                        f"en {connus[-1][0]}, "
                        f"contre {formater(connus[0][1])} en {connus[0][0]}.",
                        notes,
                    )
                )
            raison = (
                "Le secret des petites communes empêche d'additionner cette série : "
                "la valeur de chaque commune reste visible sur sa fiche."
            )
            for t in [*p.epci, p.departement]:
                sortie.setdefault(t.cle, []).append(
                    vue_absente("vacance", "Logements vacants depuis plus de deux ans", "non_diffuse_maille", raison, "S066")
                )
    return sortie


# ------------------------------------------------------------------------- foncier


def vues_foncier(con, p: Portee) -> dict:
    if not existe(con, "brut_S077"):
        return {}
    cols = set(colonnes(con, "brut_S077"))
    debuts = [a for a in range(11, 40) if f"art{a}hab{a + 1}" in cols and f"naf{a}art{a + 1}" in cols]
    if not debuts:
        return {}
    noms = [f"art{a}{d}{a + 1}" for a in debuts for d, _ in DESTINATIONS]
    choix = ", ".join(f'coalesce(TRY_CAST("{n}" AS DOUBLE), 0)' for n in noms)
    lignes = (
        con.execute(f"SELECT idcom, {choix}, TRY_CAST(surfcom2025 AS DOUBLE) FROM brut_S077").fetchall()
        if "surfcom2025" in cols
        else []
    )
    par_com = {str(r[0]).zfill(5): (r[1:-1], r[-1]) for r in lignes}
    periodes = [str(2000 + a + 1) for a in debuts]
    sortie: dict = {}
    for t in p.tous:
        codes = [c for c in p.communes_de(t) if c in par_com]
        if len(codes) != len(p.communes_de(t)):
            continue
        cumul = [sum(par_com[c][0][i] for c in codes) / 10_000 for i in range(len(noms))]  # fichier en m²
        n = len(DESTINATIONS)
        cats = [(lib, [cumul[y * n + i] for y in range(len(debuts))]) for i, (_, lib) in enumerate(DESTINATIONS)]
        total = sum(cumul)
        surface = sum(par_com[c][1] or 0 for c in codes) / 10_000
        grande = max(cats, key=lambda x: sum(x[1]))
        lecture = (
            f"{formater(total, 1)} hectares consommés entre le 1er janvier {2000 + debuts[0]} et le 1er janvier "
            f"{2000 + debuts[-1] + 1}, surtout pour : {grande[0].lower()} ({formater(sum(grande[1]), 1)} ha)."
        )
        vues = [
            empilees(
                "flux",
                "Consommation d'espaces par année et par destination",
                "S077",
                "hectares",
                periodes,
                cats,
                lecture,
                ["Chaque année va du 1er janvier de l'année précédente au 1er janvier indiqué."],
                2,
            )
        ]
        if surface and total:
            lignes_r = [
                {
                    "libelle": lib,
                    "valeur": round(sum(v), 2),
                    "valeur_texte": formater(sum(v), 1),
                    "mesure": round(sum(v) / total * 100, 1),
                    "mesure_texte": formater(sum(v) / total * 100, 1),
                    "refs": [],
                }
                for lib, v in cats
                if sum(v)
            ]
            vues.append(
                {
                    "id": "destinations",
                    "type": "repartition",
                    "titre": "À quoi ces espaces ont servi",
                    "source": "S077",
                    "periode": f"{2000 + debuts[0]}-{2000 + debuts[-1] + 1}",
                    "unite": "%",
                    "unite_valeur": "hectares",
                    "lecture": f"Ces surfaces représentent {formater(total / surface * 100, 2)} % "
                    "de la superficie du territoire.",
                    "lignes": lignes_r,
                    "notes": [],
                    "references": [],
                    "total_texte": formater(total, 1),
                }
            )
        sortie[t.cle] = vues
    return sortie


# ------------------------------------------------------------------------- équipements


def vues_equipements(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S085", "FACILITY_DOM", "FACILITY_SDOM", "FACILITY_TYPE"):
        return {}
    annee = con.execute("SELECT max(TIME_PERIOD) FROM brut_S085").fetchone()[0]
    doms = libelles_metadonnees("S085", "FACILITY_DOM")
    sdoms = libelles_metadonnees("S085", "FACILITY_SDOM")
    types = libelles_metadonnees("S085", "FACILITY_TYPE")
    totaux = melodi(
        con, "brut_S085", p, {"FACILITY_SDOM": "_T", "FACILITY_TYPE": "_T", "TIME_PERIOD": annee}, ["FACILITY_DOM"]
    )
    detail = melodi(con, "brut_S085", p, {"TIME_PERIOD": annee}, ["FACILITY_DOM", "FACILITY_SDOM", "FACILITY_TYPE"])
    cles = contrat("S085").get("equipements_cles") or {}
    noms_cles = {v["FACILITY_TYPE"]: k for k, v in cles.items()}
    pop_dep = p.population[p.departement.cle]
    ref = {k[0]: x[0] for k, x in totaux.get(p.departement.cle, {}).items()}
    ordre = sorted(k for k in doms if k != "_T")
    sortie: dict = {}
    for t in p.tous:
        pop = p.population.get(t.cle) or 0
        tot = {k[0]: x[0] for k, x in totaux.get(t.cle, {}).items()}
        lignes = []
        for dom in ordre:
            n = tot.get(dom) or 0
            taux = n / pop * 1000 if pop else None
            lig = {
                "libelle": doms[dom],
                "valeur": n,
                "valeur_texte": formater(n),
                "mesure": round(taux, 2) if taux is not None else 0,
                "mesure_texte": formater(taux, 1),
                "refs": [],
            }
            if t.type != "departement" and ref.get(dom):
                x = ref[dom] / pop_dep * 1000
                lig["refs"].append({"nom": p.departement.nom, "mesure": round(x, 2), "mesure_texte": formater(x, 1)})
            lignes.append(lig)
        d = detail.get(t.cle, {})
        presents = {k[2]: x[0] for k, x in d.items() if k[2] != "_T" and x[0]}
        quotidien = [
            {
                "libelle": types.get(c, c),
                "valeur": presents.get(c, 0),
                "valeur_texte": formater(presents.get(c, 0)),
                "present": c in presents,
            }
            for c in noms_cles
        ]
        groupes: dict = {}
        for (_, sd, ty), x in d.items():
            if ty != "_T" and sd != "_T" and x[0]:
                groupes.setdefault(sd, []).append(
                    {"code": ty, "libelle": types.get(ty, ty), "n": x[0], "valeur_texte": formater(x[0])}
                )
        liste = [
            {
                "code": sd,
                "domaine": sd[0],
                "libelle": sdoms.get(sd, sd),
                "types": sorted(groupes[sd], key=lambda e: e["libelle"]),
                "total_texte": formater(sum(e["n"] for e in groupes[sd])),
            }
            for sd in sorted(groupes)
        ]
        total = sum(tot.get(dom) or 0 for dom in ordre)
        absents = [q["libelle"].lower() for q in quotidien if not q["present"]]
        sortie[t.cle] = [
            {
                "id": "quotidien",
                "type": "presence",
                "titre": "Équipements du quotidien",
                "source": "S085",
                "periode": annee,
                "notes": [],
                "lecture": "Tous sont présents sur le territoire."
                if not absents
                else f"Absents du territoire : {', '.join(absents)}.",
                "lignes": quotidien,
            },
            {
                "id": "domaines",
                "type": "repartition",
                "titre": "Équipements par domaine",
                "source": "S085",
                "periode": annee,
                "unite": "pour 1 000 habitants",
                "unite_valeur": "équipements",
                "notes": [],
                "total_texte": formater(total),
                "lecture": f"{formater(total)} équipements et services recensés.",
                "lignes": lignes,
                "references": [p.departement.nom] if t.type != "departement" else [],
            },
            {
                "id": "liste",
                "type": "liste",
                "titre": "Tout ce qui est recensé ici",
                "source": "S085",
                "periode": annee,
                "notes": [],
                "lecture": None,
                "groupes": liste,
            },
        ]
    return sortie


SRU_FAITS = [
    ("Taux_cible_commune", "Taux à atteindre"),
    ("commune_deficitaire_au_01-01-2025", "Commune déficitaire"),
    ("Commune_carencee_2023_2025", "Commune carencée"),
    ("Commune_exemptee_2026_2028", "Commune exemptée"),
]


def fait_sru(brut) -> str:
    """« 22,14% » devient « 22,14 % », « 1 » et « 0 » deviennent « Oui » et « Non » ; un autre texte reste tel quel."""
    t = str(brut).strip()
    if t in ("0", "1"):
        return "Oui" if t == "1" else "Non"
    if t.endswith("%") and (x := nombre(t[:-1])) is not None:
        return f"{formater(x, 2 if round(x) != x else 0)} %"
    return t


def vues_logement_social(con, p: Portee) -> dict:
    if not existe(con, "brut_S075"):
        return {}
    cols = colonnes(con, "brut_S075")
    taux = next((c for c in cols if c.startswith("Taux_SRU")), None)
    if not taux or "Code_INSEE_commune" not in cols:
        return {}
    m = re.search(r"(20\d{2})", taux)
    autres = [(c, lib) for c, lib in SRU_FAITS if c in cols]
    choix = "".join(", " + q(c) for c, _ in autres)
    d = {
        str(r[0]).strip().zfill(5): r[1:]
        for r in con.execute(f"SELECT Code_INSEE_commune, {q(taux)}{choix} FROM brut_S075").fetchall()
        if r[0]
    }
    sortie: dict = {}
    for t in p.communes:
        ligne = d.get(t.code)
        if not ligne:
            continue
        faits = [("Taux de logements sociaux", ligne[0])] + [
            (lib, v) for (_, lib), v in zip(autres, ligne[1:], strict=True)
        ]
        sortie[t.cle] = [{"id": "sru", "type": "faits", "titre": "Obligations de la loi SRU", "source": "S075",
                          "periode": m.group(1) if m else None, "notes": [], "lecture": None,
                          "lignes": [{"libelle": a, "valeur_texte": fait_sru(b)} for a, b in faits
                                     if b and str(b).strip()]}]
    return sortie


PIECES_RPLS = [("1", "1 pièce"), ("2", "2 pièces"), ("3", "3 pièces"), ("4", "4 pièces"), ("5", "5 pièces et plus")]
ORIGINES_RPLS = [("1", "Construits par le bailleur"), ("2", "Achetés, avec travaux"), ("3", "Achetés, sans travaux"),
                 ("4", "Achetés sur plan (VEFA)")]  # codes du dictionnaire du producteur, dans leur ordre
ETIQUETTES_DPE = list("ABCDEFG")
CHAMP_RPLS = (
    "Logements déclarés par les bailleurs sociaux au 1er janvier, loués ou non (le fichier ouvert ne le dit pas) ; "
    "les logements non conventionnés des sociétés d'économie mixte n'y sont pas. Ce n'est pas l'inventaire de la loi "
    "SRU, qui compte autrement (foyers, logements conventionnés de particuliers)."
)


def _financement_rpls(code: str, libelle: str) -> str:
    """Libellé du producteur, sans l'équivalent outre-mer (« PLUS/LLS dans les DOM » → « PLUS ») ; majuscule
    initiale."""
    lib = re.sub(r"\s*/\s*[^/]*dans les DOM\s*$", "", str(libelle or code).strip()) or str(code)
    return lib[:1].upper() + lib[1:]


def vues_parc_social(con, p: Portee) -> dict:
    """Répertoire des logements des bailleurs sociaux (S360), logement par logement, au 1er janvier du millésime :
    combien, où (quartiers prioritaires), de quelle taille, de quel financement (une idée du niveau de loyer, que le
    fichier ne publie pas), de quelle étiquette énergie, et entrés quand dans le parc.

    Une commune absente du fichier n'a pas de vue (rien n'est déduit). Les répartitions suivent la règle de
    diffusion : sous le seuil, le détail n'est pas publié. Catégories dans l'ordre des codes du producteur."""
    if not _a_colonnes(con, "brut_S360", "DEPCOM", "NBPIECE", "FINAN_CODE", "DPEENERGIE", "QPV_CODE", "PATRIMOINE"):
        return {}
    annee = _millesime_url("S360")
    au = f"au 1er janvier {annee}" if annee else "au 1er janvier du millésime"
    lignes = _vers_communes(con, _par_commune(
        con, "SELECT DEPCOM, NBPIECE, PATRIMOINE, ORIGINE, FINAN_CODE, FINAN_LIBELLE, CONV, DPEENERGIE, QPV_CODE, "
             "TYPECONST_CODE FROM brut_S360"))
    financements: dict[str, str] = {}
    for ls in lignes.values():
        for r in ls:
            if r[3] is not None:  # (pièces, entrée, origine, code de financement, libellé, …)
                financements.setdefault(str(r[3]).strip(), _financement_rpls(r[3], r[4]))
    ordre_fin = sorted(financements, key=lambda c: (len(c), c))
    entrees = [int(annee) - 10 + i for i in range(10)] if annee else []

    def compter(codes: list[str]) -> dict | None:
        # Échelles ordonnées (pièces, étiquettes) : un zéro est montré, il dit quelque chose ; le financement,
        # nominal, ne garde que les catégories présentes.
        c = {"total": 0, "qpv": 0, "conv": 0, "maisons": 0, "etudiants": 0,
             "pieces": {k: 0 for k, _ in PIECES_RPLS}, "fin": {}, "dpe": dict.fromkeys(ETIQUETTES_DPE, 0),
             "dpe_inconnu": 0, "entrees": {}}
        for code in codes:
            for pieces, patri, origine, fin, _, conv, dpe, qpv, typ in lignes.get(code, []):
                c["total"] += 1
                c["qpv"] += str(qpv).strip() == "1"
                c["conv"] += str(conv).strip() == "1"
                c["maisons"] += str(typ).strip() == "I"
                c["etudiants"] += str(typ).strip() == "E"
                n = _num(pieces)
                if n:
                    k = str(min(int(n), 5))
                    c["pieces"][k] = c["pieces"].get(k, 0) + 1
                if fin is not None:
                    k = str(fin).strip()
                    c["fin"][k] = c["fin"].get(k, 0) + 1
                e = str(dpe or "").strip().upper()
                if e in ETIQUETTES_DPE:
                    c["dpe"][e] = c["dpe"].get(e, 0) + 1
                else:
                    c["dpe_inconnu"] += 1
                a = _num(patri)
                if a and int(a) in entrees:
                    o = str(origine).strip() if str(origine).strip() in dict(ORIGINES_RPLS) else "0"
                    c["entrees"].setdefault(o, [0] * len(entrees))[entrees.index(int(a))] += 1
        return c if c["total"] else None

    dep = compter(p.communes_de(p.departement))
    sortie: dict = {}
    for t in p.tous:
        c = compter(p.communes_de(t))
        if not c:
            continue
        tot = c["total"]

        def part(n: int, tot: int = tot) -> str:
            return f"{formater(n)} ({formater(100 * n / tot, 1)} %)"

        faits = [("Logements des bailleurs sociaux", formater(tot)),
                 ("dont en quartier prioritaire (déclaré par le bailleur)", part(c["qpv"])),
                 ("dont conventionnés (ouvrant droit à l'APL)", part(c["conv"])),
                 ("dont maisons individuelles", part(c["maisons"]))]
        if c["etudiants"]:
            faits.append(("dont logements étudiants", part(c["etudiants"])))
        vues = [{"id": "parc_social", "type": "faits", "titre": "Parc des bailleurs sociaux", "source": "S360",
                 "periode": annee,
                 "lecture": f"{formater(tot)} logements des bailleurs sociaux {au}"
                            + (f", dont {formater(c['qpv'])} en quartier prioritaire." if c["qpv"] else "."),
                 "notes": [CHAMP_RPLS],
                 "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits]}]
        def ref(cle: str, t=t) -> list:
            return [] if t.type == "departement" or not dep else [(p.departement.nom, dep[cle])]

        vues.append(repartition("parc_social_pieces", "Logements sociaux selon le nombre de pièces", "S360", annee,
                                PIECES_RPLS, c["pieces"], ref("pieces"), unite="logements", recensement=False))
        cats_fin = [(k, financements[k]) for k in ordre_fin]
        v = repartition("parc_social_financement", "Logements sociaux selon leur financement initial", "S360", annee,
                        cats_fin, c["fin"], ref("fin"), unite="logements", recensement=False)
        if v["type"] == "repartition":
            v["notes"] = ["Financement d'origine, dans l'ordre des codes du producteur : des prêts actuels (PLAI pour "
                          "les ménages les plus modestes, PLUS, PLS) aux financements d'avant leur création (HBM, "
                          "HLM/O). Il donne une idée du niveau de loyer, que le fichier ne publie pas.", *v["notes"]]
        vues.append(v)
        v = repartition("parc_social_dpe", "Logements sociaux selon leur étiquette énergie", "S360", annee,
                        [(e, f"Étiquette {e}") for e in ETIQUETTES_DPE], c["dpe"], ref("dpe"),
                        unite="logements", recensement=False)
        if v["type"] == "repartition":
            v["notes"] = ["Dernier diagnostic de performance énergétique déclaré par le bailleur ; ceux établis avant "
                          "la réforme du diagnostic ne se comparent pas tout à fait aux récents."
                          + (f" {formater(c['dpe_inconnu'])} logements sans étiquette déclarée ne sont pas comptés."
                             if c["dpe_inconnu"] else ""), *v["notes"]]
        vues.append(v)
        if entrees and c["entrees"]:
            cats = [(lib, c["entrees"].get(k, [0] * len(entrees))) for k, lib in [*ORIGINES_RPLS,
                                                                                 ("0", "Origine non renseignée")]]
            n = sum(sum(v) for _, v in cats)
            construits = sum(c["entrees"].get("1", []))
            vues.append(empilees(
                "parc_social_entrees", "Logements sociaux entrés dans le parc, par année", "S360", "logements",
                [str(a) for a in entrees], cats,
                f"{formater(n)} des logements présents {au} sont entrés dans le parc depuis {entrees[0]}, dont "
                f"{formater(construits)} construits par le bailleur.",
                ["Année d'entrée dans le patrimoine du bailleur. Seuls les logements encore présents au 1er janvier "
                 "sont comptés : ceux vendus ou démolis depuis n'y figurent pas, et un logement vendu d'un bailleur à "
                 "un autre peut compter à la date de cette vente.", CHAMP_RPLS]))
        sortie[t.cle] = vues
    return sortie


def vues_construction(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S068", "COMM", "LOG_COM"):
        lignes = _par_commune(con, """SELECT COMM, ANNEE, TRY_CAST(LOG_AUT AS DOUBLE), TRY_CAST(LOG_COM AS DOUBLE)
                                      FROM brut_S068""")
        passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
        par: dict = {}
        for c, ls in lignes.items():
            par.setdefault(passage.get(c, c), []).extend(ls)
        annees = sorted({a for ls in par.values() for a, *_ in ls})
        for t in p.tous:
            aut: dict = {}
            com: dict = {}
            for c in p.communes_de(t):
                for an, la, lc in par.get(c, []):
                    if la is not None:
                        aut[an] = aut.get(an, 0) + la
                    if lc is not None:
                        com[an] = com.get(an, 0) + lc
            if not aut:
                continue
            series = [{"nom": "Logements autorisés", "points": [(int(a), aut.get(a)) for a in annees],
                       "absent": "pas encore connu"},
                      {"nom": "Logements commencés", "points": [(int(a), com.get(a)) for a in annees],
                       "absent": "pas encore connu"}]
            dernier = max((a for a in annees if a in com), default=None)
            lecture = (f"{formater(com[dernier])} logements commencés et {formater(aut.get(dernier, 0))} autorisés en "
                       f"{dernier}." if dernier else "")
            sortie.setdefault(t.cle, []).append(courbe(
                "construction", "Logements autorisés et commencés", "S068", "logements", series, lecture,
                ["La dernière année n'a pas encore ses mises en chantier : elles sont connues avec retard."]
                if dernier and dernier != annees[-1] else []))
    if _a_colonnes(con, "brut_S069", "code_geo", "med_prix_m2_whole_maison"):
        d = {r[0]: r[1:] for r in con.execute(
            """SELECT code_geo, med_prix_m2_whole_maison, nb_ventes_whole_maison, med_prix_m2_whole_appartement,
                      nb_ventes_whole_appartement FROM brut_S069 WHERE echelle_geo = 'commune'""").fetchall()}
        for t in p.communes:
            x = d.get(t.code)
            if not x:
                continue
            faits = []
            for lib, ventes_lib, prix, ventes in (("maisons", "Ventes de maisons", x[0], x[1]),
                                                  ("appartements", "Ventes d'appartements", x[2], x[3])):
                n = _num(ventes) or 0
                if n >= CONFIG.denominateur_non_diffusion and _num(prix) is not None:
                    faits.append((f"Prix médian au m², {lib}", f"{formater(_num(prix))} €"))
                faits.append((ventes_lib, formater(n) if n else "aucune"))
            sortie.setdefault(t.cle, []).append({
                "id": "prix", "type": "faits", "titre": "Prix des ventes de logements", "source": "S069",
                "periode": None, "notes": [f"Prix médian non publié sous {CONFIG.denominateur_non_diffusion} ventes."],
                "lecture": None, "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits]})
    return sortie


STATUTS_FRICHES = [("friche sans projet", "Friches sans projet"), ("friche avec projet", "Friches avec projet"),
                   ("friche potentielle", "Friches potentielles, à confirmer"),
                   ("friche reconvertie", "Friches reconverties")]


def vues_friches(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S079", "site_statut", "comm_insee"):
        return {}
    lignes = _vers_communes(con, _par_commune(con, """
        SELECT comm_insee, site_statut, count(DISTINCT site_id),
               sum(TRY_CAST(unite_fonciere_surface AS DOUBLE)), count(TRY_CAST(unite_fonciere_surface AS DOUBLE))
        FROM brut_S079 GROUP BY 1, 2"""))
    sortie: dict = {}
    for t in p.tous:
        cumul: dict = {}
        for c in p.communes_de(t):
            for statut, n, m2, connues in lignes.get(c, []):
                x = cumul.setdefault(statut, [0, 0.0, 0])
                x[0] += n
                x[1] += m2 or 0
                x[2] += connues
        if not cumul:
            sortie[t.cle] = [{"id": "friches", "type": "faits", "titre": "Friches recensées dans Cartofriches",
                              "source": "S079", "periode": None, "notes": [], "lignes": [],
                              "lecture": "Aucun site n'est recensé dans Cartofriches. Le recensement dépend des "
                                         "contributions locales : une friche peut exister sans y figurer."}]
            continue
        faits = [(lib, formater(cumul[s][0])) for s, lib in STATUTS_FRICHES if s in cumul]
        actives = [cumul[s] for s, _ in STATUTS_FRICHES[:3] if s in cumul]
        if actives:
            sites, connues = sum(x[0] for x in actives), sum(x[2] for x in actives)
            texte = f"{formater(sum(x[1] for x in actives) / 10000, 1)} ha"
            if connues < sites:
                texte += f" (surface connue pour {formater(connues)} sites sur {formater(sites)})"
            faits.append(("Surface des unités foncières des friches non reconverties", texte))
        sortie[t.cle] = [{"id": "friches", "type": "faits", "titre": "Friches recensées dans Cartofriches",
                          "source": "S079", "periode": None, "lecture": None,
                          "notes": ["Le recensement dépend des contributions locales : une friche peut exister sans "
                                    "y figurer. Une friche potentielle vient d'une base nationale et n'a pas encore "
                                    "été confirmée sur place."],
                          "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits]}]
    return sortie
