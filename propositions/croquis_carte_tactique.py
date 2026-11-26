"""Croquis pour la refonte de la carte tactique, à discuter avec T (retour du 18 novembre au soir).

    python propositions/croquis_carte_tactique.py

écrit `propositions/croquis-carte-tactique.html` à partir du gabarit voisin. Le fond (Dijon Métropole et ses voisines,
contour de la Côte-d'Or) et les lieux des modes de carte sont lus dans les fichiers publiés
(`donnees/sorties/site`) ; les textes des fenêtres sont dans le gabarit. La note qui l'accompagne :
`propositions/carte-tactique-pistes.md`.
"""

from __future__ import annotations

import json
import re
import sys
from html import escape
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from proto.fichiers import ecrire_texte, lire_texte  # noqa: E402

SITE = RACINE / "donnees" / "sorties" / "site"
GABARIT = Path(__file__).with_name("croquis_carte_tactique.gabarit.html")
SORTIE = Path(__file__).with_name("croquis-carte-tactique.html")

EPCI = "242100410"
COMMUNE = "21231"
MARGE = 1.0  # voisines gardées autour de l'intercommunalité, en part de sa largeur et de sa hauteur


def lire(chemin: str) -> dict:
    return json.loads(lire_texte(SITE / chemin))


def points(d: str) -> list[tuple[int, int]]:
    """Sommets d'un chemin du fond (« M x y l dx dy … »)."""
    out = []
    for m in re.finditer(r"M\s*(-?\d+)\s+(-?\d+)\s*l([^M]*)", d):
        x, y = int(m.group(1)), int(m.group(2))
        out.append((x, y))
        nombres = [int(n) for n in re.findall(r"-?\d+", m.group(3))]
        for i in range(0, len(nombres) - 1, 2):
            x, y = x + nombres[i], y + nombres[i + 1]
            out.append((x, y))
    return out


def fond(f: dict) -> str:
    membres = [c for c in f["communes"] if c.get("e") == EPCI]
    pts = [p for c in membres for p in points(c["d"])]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    mx, my = MARGE * (x1 - x0), MARGE * (y1 - y0)
    voisines = [c for c in f["communes"] if c.get("e") != EPCI
                and any(x0 - mx <= a <= x1 + mx and y0 - my <= b <= y1 + my for a, b in points(c["d"]))]
    commune = next(c for c in membres if c["c"] == COMMUNE)
    return "".join([
        '<g id="fond">',
        '<g class="v">', *(f'<path d="{c["d"]}"/>' for c in voisines), "</g>",
        '<g class="m">', *(f'<path d="{c["d"]}"/>' for c in membres if c["c"] != COMMUNE), "</g>",
        f'<path class="dij" d="{commune["d"]}"/>',
        f'<path class="dep" d="{f["departement"]}"/>',
        f'<path class="epci" d="{f["contours_epci"][EPCI]}"/>',
        "</g>",
    ])


def titre(lieu: dict) -> str:
    return f"<title>{escape(lieu.get('nom') or '')}</title>"


def symbole(lieu: dict) -> str:
    x, y = lieu["x"], lieu["y"]
    if lieu["type"] == "etablissement":
        return f'<circle cx="{x}" cy="{y}" r="7" fill="#2e7d5b" stroke="#fff" stroke-width="2">{titre(lieu)}</circle>'
    if lieu["type"] == "gare":
        return (f'<g transform="translate({x} {y})"><rect x="-8" y="-8" width="16" height="16" rx="3" fill="#fff" '
                f'stroke="#1d2733" stroke-width="2"/><path d="M-4 3h8M-3 -3h6v4h-6z" stroke="#1d2733" fill="none" '
                f'stroke-width="1.6"/>{titre(lieu)}</g>')
    if lieu["type"] == "risque":
        return (f'<path transform="translate({x} {y})" d="M0 -10L9 6H-9Z" fill="rgba(179,36,59,.14)" stroke="#b3243b" '
                f'stroke-width="2" stroke-dasharray="3 2">{titre(lieu)}</path>')
    return (f'<rect x="{x - 8}" y="{y - 8}" width="16" height="16" fill="url(#hach)" stroke="#a87a3a" stroke-width="1.6" '
            f'stroke-dasharray="3 2">{titre(lieu)}</rect>')


def main() -> None:
    f = lire("cartes/fond.json")
    epci = lire(f"tactique/intercommunalites/{EPCI}-dijon-metropole.json")
    lieux = [lieu for pl in epci["planches"].values() for lieu in pl["lieux"]]
    uniques = {lieu["id"]: lieu for lieu in lieux}.values()
    par_type = {t: [lieu for lieu in uniques if lieu["type"] == t] for t in ("etablissement", "gare", "risque", "friche")}
    s = lire_texte(GABARIT).replace("<!--FOND-->", fond(f))
    for marque, t in (("EMPLOYEURS", "etablissement"), ("GARES", "gare"), ("RISQUES", "risque"), ("FRICHES", "friche")):
        s = s.replace(f"<!--{marque}-->", "".join(symbole(lieu) for lieu in par_type[t]))
        s = s.replace(f"<!--N_{marque}-->", str(len(par_type[t])))
    ecrire_texte(SORTIE, s)
    print(SORTIE.relative_to(RACINE), {t: len(v) for t, v in par_type.items()}, f"{len(s) // 1024} Ko")


if __name__ == "__main__":
    main()
