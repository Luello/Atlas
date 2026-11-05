"""Classeur de relecture experte des points signalés (hypothèse H4).

Pour les 20 communes tirées d'avance (tests écrits, § 8), le classeur liste chaque point signalé avec
sa règle, la valeur de la commune et la position dans son groupe. L'expert répond dans deux colonnes
(avis, commentaire) et note à part les points qu'il attendait. Le classeur ne contient que des
données publiées ; il est produit à partir de l'entrepôt après une exécution avec les sources réelles.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from .config import CONFIG
from .indicateurs import definitions
from .publication import formater

# Échantillon tiré le 4 novembre 2026 (graine 20261104), par tranche de population et en alternant
# les trois arrondissements ; Dijon exclue. Voir l'onglet « Tests écrits du cycle 0 », § 8.
ECHANTILLON = [
    "21625", "21220", "21321", "21325", "21646", "21550",  # moins de 200 habitants
    "21035", "21331", "21413", "21001", "21130",  # 200 à 499
    "21461", "21273", "21008", "21458",  # 500 à 1 999
    "21295", "21605", "21663",  # 2 000 à 9 999
    "21054", "21617",  # 10 000 et plus
]
AVIS = ["Pertinent", "Pas pertinent", "Je ne sais pas"]
ENTETE = PatternFill("solid", fgColor="E8EEF6")


def _largeurs(ws, largeurs: list[int]) -> None:
    for i, w in enumerate(largeurs):
        ws.column_dimensions[chr(65 + i)].width = w


def produire(con: duckdb.DuckDBPyConnection, sortie: Path | None = None, codes: list[str] | None = None) -> Path:
    codes = codes or ECHANTILLON
    sortie = sortie or CONFIG.sorties / "relecture-experte-H4.xlsx"
    defs = definitions()
    communes = {c: (n, p) for c, n, p in con.execute(
        "SELECT code, nom, population FROM ref_communes WHERE code IN (SELECT unnest(?))", [codes]).fetchall()}
    lignes = con.execute("""
        SELECT p.code, p.famille, p.indicateur, p.texte, p.regle, v.valeur, c.mediane, c.q1, c.q3, c.taille, c.portee
        FROM points p
        LEFT JOIN valeurs v ON v.type = 'commune' AND v.code = p.code AND v.indicateur = p.indicateur
        LEFT JOIN comparaisons c ON c.code = p.code AND c.indicateur = p.indicateur
        WHERE p.code IN (SELECT unnest(?))
        ORDER BY p.code, p.famille, p.intensite DESC""", [codes]).fetchall()

    wb = Workbook()
    ws = wb.active
    ws.title = "Consignes"
    consignes = [
        "Relecture experte des points signalés — hypothèse H4",
        "",
        "Pour chaque point de l'onglet « Points », choisissez un avis dans la colonne Avis : Pertinent, Pas pertinent "
        "ou Je ne sais pas. Expliquez en une phrase dans la colonne Commentaire, surtout pour « Pas pertinent ».",
        "Un point est pertinent s'il attire l'attention sur quelque chose qu'un agent de la commune devrait regarder, "
        "compte tenu de ce que vous savez du territoire.",
        "Dans l'onglet « Points manquants », notez ce que vous vous attendiez à voir signalé pour une commune et qui "
        "n'apparaît pas.",
        "Les points sont repérés automatiquement : valeur parmi les 10 % les plus élevées ou les plus faibles des "
        "communes semblables (même tranche de population, même niveau de densité, même région), trois au plus par "
        "famille. Aucun classement n'est publié.",
        "",
        f"{len(communes)} communes, {len(lignes)} points. Données publiques ; aucune donnée personnelle.",
    ]
    for i, t in enumerate(consignes, 1):
        ws.cell(row=i, column=1, value=t).alignment = Alignment(wrap_text=True, vertical="top")
    ws["A1"].font = Font(bold=True, size=14)
    ws.column_dimensions["A"].width = 120

    wp = wb.create_sheet("Points")
    entetes = ["Commune", "Code", "Habitants", "Famille", "Indicateur", "Point signalé", "Règle", "Valeur",
               "Médiane du groupe", "Moitié centrale", "Groupe", "Avis", "Commentaire"]
    wp.append(entetes)
    for code, famille, ind, texte, regle, val, med, q1, q3, taille, portee in lignes:
        nom, pop = communes.get(code, (code, None))
        dec = defs.get(ind, {}).get("decimales", 0)
        wp.append([nom, code, pop, "Point d'attention" if famille == "attention" else "Point fort",
                   defs.get(ind, {}).get("libelle", ind), texte, regle, formater(val, dec), formater(med, dec),
                   f"{formater(q1, dec)} à {formater(q3, dec)}" if q1 is not None else None,
                   f"{taille} communes ({portee})" if taille else None, None, None])
    dv = DataValidation(type="list", formula1='"' + ",".join(AVIS) + '"', allow_blank=True,
                        promptTitle="Avis", prompt="Pertinent, Pas pertinent ou Je ne sais pas")
    wp.add_data_validation(dv)
    if lignes:
        dv.add(f"L2:L{len(lignes) + 1}")
    _largeurs(wp, [24, 8, 10, 16, 32, 60, 8, 10, 12, 16, 22, 16, 50])
    for c in wp[1]:
        c.font, c.fill = Font(bold=True), ENTETE
    wp.freeze_panes = "B2"

    wm = wb.create_sheet("Points manquants")
    wm.append(["Commune", "Code", "Point attendu", "Pourquoi"])
    for code in codes:
        wm.append([communes.get(code, (code,))[0], code, None, None])
    _largeurs(wm, [24, 8, 60, 60])
    for c in wm[1]:
        c.font, c.fill = Font(bold=True), ENTETE

    wc = wb.create_sheet("Communes")
    wc.append(["Commune", "Code", "Habitants", "Points d'attention", "Points forts"])
    for code in codes:
        nom, pop = communes.get(code, (code, None))
        att = sum(1 for r in lignes if r[0] == code and r[1] == "attention")
        fort = sum(1 for r in lignes if r[0] == code and r[1] != "attention")
        wc.append([nom, code, pop, att, fort])
    _largeurs(wc, [24, 8, 10, 18, 14])
    for c in wc[1]:
        c.font, c.fill = Font(bold=True), ENTETE

    sortie.parent.mkdir(parents=True, exist_ok=True)
    wb.save(sortie)
    return sortie
