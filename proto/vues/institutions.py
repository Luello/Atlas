"""Vues détaillées : finances locales, contexte territorial."""

from __future__ import annotations

import json

from ..acquisition import contrat
from ..chargement import _colonne, colonnes, existe, filtre_ofgl
from ..config import CONFIG
from ..entrepot import q
from ..fichiers import lire_texte
from ..formats import formater
from .base import Portee, _a_colonnes, additionner, courbe, empilees, vue_absente

AGREGATS = [
    ("depenses_fonctionnement", "Dépenses de fonctionnement"),
    ("recettes_fonctionnement", "Recettes de fonctionnement"),
    ("epargne_brute", "Épargne brute"),
]


# ------------------------------------------------------------------------- finances


def vues_finances(con, p: Portee) -> dict:
    sortie: dict = {}
    if existe(con, "brut_S151"):
        libs = {k: contrat("S151")["agregats"][k]["libelle"] for k, _ in AGREGATS}
        libs["encours_dette"] = contrat("S151")["agregats"]["encours_dette"]["libelle"]
        champs = json.loads(lire_texte(CONFIG.brutes / "S151" / "champs.json"))
        cols = colonnes(con, "brut_S151")
        noms = ("code_commune", "exercice", "agregat", "montant")
        code_c, ex_c, agr_c, mt_c = (q(_colonne(cols, champs[k])) for k in noms)
        rows = con.execute(
            f"""SELECT {code_c}, {ex_c}, {agr_c}, sum(TRY_CAST({mt_c} AS DOUBLE)) FROM brut_S151
                WHERE {filtre_ofgl(contrat("S151"), cols)} AND left({code_c}, 2) = ? GROUP BY 1, 2, 3""",
            [p.departement.code],
        ).fetchall()
        d: dict = {}
        for code, ex, agr, m in rows:
            d.setdefault(agr, {}).setdefault(ex, {})[code] = m
        annees = sorted({e for a in d.values() for e in a})
        for t in p.tous:
            codes = p.communes_de(t)

            def serie(cle, codes=codes):
                return [(int(a), additionner(d.get(libs[cle], {}).get(a, {}), codes)) for a in annees]

            series = [{"nom": lib, "points": serie(k)} for k, lib in AGREGATS]
            dette = serie("encours_dette")
            if not any(y is not None for _, y in series[0]["points"]):
                continue
            notes = ["Budgets principaux, en euros courants."]
            if t.type != "commune":
                notes.append("Somme des budgets communaux : le budget propre de l'intercommunalité n'y figure pas.")
            derniere = next((x for x in reversed(series[0]["points"]) if x[1] is not None), None)
            sortie.setdefault(t.cle, []).append(
                courbe(
                    "fonctionnement",
                    "Dépenses, recettes et épargne",
                    "S151",
                    "€",
                    series,
                    f"{formater(derniere[1])} € de dépenses de fonctionnement en {derniere[0]}.",
                    notes,
                )
            )
            connus = [(a, y) for a, y in dette if y is not None]
            if connus:
                sortie[t.cle].append(
                    courbe(
                        "dette",
                        "Encours de dette",
                        "S151",
                        "€",
                        [{"nom": "Encours de dette", "points": dette}],
                        f"{formater(connus[-1][1])} € d'encours de dette fin {connus[-1][0]}, "
                        f"contre {formater(connus[0][1])} € fin {connus[0][0]}.",
                        list(notes),
                    )
                )
    if _a_colonnes(con, "brut_S209", "code_2026", "subvention", "dispositif", "intitule"):
        rows = con.execute(
            """SELECT code_2026, exercice, dispositif, trim(intitule),
                                     TRY_CAST(replace(subvention, ',', '.') AS DOUBLE),
                                     TRY_CAST(replace(cout_ht, ',', '.') AS DOUBLE)
                              FROM brut_S209 WHERE left(code_2026, 2) = ?
                              ORDER BY exercice DESC, 5 DESC, 4""",
            [p.departement.code],
        ).fetchall()
        for t in p.tous:
            codes = set(p.communes_de(t))
            lignes = [r for r in rows if r[0] in codes and r[4] is not None]
            if not lignes:
                sortie.setdefault(t.cle, []).append(
                    vue_absente(
                        "subventions",
                        "Subventions d'investissement de l'État",
                        "zero",
                        "Aucune subvention DETR, DSIL, DPV ou DSID n'est enregistrée pour ce territoire.",
                        "S209",
                    )
                )
                continue
            annees = sorted({r[1] for r in lignes})
            disp = sorted({r[2] for r in lignes})
            cats = [(x, [sum(r[4] for r in lignes if r[1] == a and r[2] == x) for a in annees]) for x in disp]
            total = sum(r[4] for r in lignes)
            vues = [
                empilees(
                    "subventions",
                    "Subventions d'investissement de l'État",
                    "S209",
                    "€",
                    annees,
                    cats,
                    f"{formater(total)} € attribués de {annees[0]} à {annees[-1]}, pour {formater(len(lignes))} projets.",
                    ["Bénéficiaires communaux : les subventions versées à une intercommunalité n'ont pas de code commune."],
                )
            ]
            if t.type == "commune":
                vues.append(
                    {
                        "id": "projets",
                        "type": "projets",
                        "titre": "Projets subventionnés",
                        "source": "S209",
                        "periode": f"{annees[0]}-{annees[-1]}",
                        "lecture": None,
                        "notes": [],
                        "lignes": [
                            {
                                "annee": r[1],
                                "dispositif": r[2],
                                "intitule": r[3],
                                "subvention_texte": formater(r[4]),
                                "cout_texte": formater(r[5]),
                            }
                            for r in lignes
                        ],
                    }
                )
            sortie.setdefault(t.cle, []).extend(vues)
    return sortie


# ------------------------------------------------------------------------- contexte


def vues_contexte(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S077", "scot", "libaav2020", "littoral", "montagne_urba", "abc"):
        return {}
    d = {
        str(r[0]).zfill(5): r[1:]
        for r in con.execute("SELECT idcom, scot, libaav2020, littoral, montagne_urba, abc FROM brut_S077").fetchall()
    }
    sortie: dict = {}
    for t in p.communes:
        ligne = d.get(t.code)
        if not ligne:
            continue
        scot, aav, littoral, montagne, abc = ligne
        faits = [
            ("Schéma de cohérence territoriale", scot or "Aucun"),
            ("Aire d'attraction de la ville", aav),
            ("Zone du logement (ABC)", abc),
            ("Loi littoral", "Non concernée" if littoral in (None, "NC") else "Concernée"),
            ("Loi montagne", "Non concernée" if montagne in (None, "out") else "Concernée"),
        ]
        sortie[t.cle] = [
            {
                "id": "zonages",
                "type": "faits",
                "titre": "Zonages et appartenances",
                "source": "S077",
                "lecture": None,
                "periode": None,
                "notes": [],
                "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits if b],
            }
        ]
    return sortie
