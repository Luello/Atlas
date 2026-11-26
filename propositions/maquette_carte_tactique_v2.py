"""Maquette cliquable de la carte tactique refondue (décision 43 de T, 18 novembre au soir), sur données réelles.

Sujet « Accueillir une activité économique », sur cinq territoires : la Côte-d'Or, Dijon Métropole, Dijon, la CC du
Montbardois et Montbard. Tout ce que montre la maquette est lu dans les fichiers publiés (`donnees/sorties/site` :
fond de carte et fichiers `tactique/`) ; les leviers viennent du brouillon `propositions/leviers-brouillon.yaml`, à
valider par T.

    python propositions/maquette_carte_tactique_v2.py

écrit `propositions/maquette-carte-tactique-v2.html` à partir du gabarit voisin. La note qui l'accompagne :
`propositions/carte-tactique-pistes.md` (sections 2 et 13).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

import yaml  # noqa: E402

from proto.fichiers import ecrire_texte, lire_texte  # noqa: E402
from proto.tactique import lien_legifrance  # noqa: E402

SITE = RACINE / "donnees" / "sorties" / "site"
GABARIT = Path(__file__).with_name("maquette_carte_tactique_v2.gabarit.html")
LEVIERS = Path(__file__).with_name("leviers-brouillon.yaml")
SORTIE = Path(__file__).with_name("maquette-carte-tactique-v2.html")

SUJET = "economie"
TERRITOIRES = [
    ("departements", "21-cote-d-or"),
    ("intercommunalites", "242100410-dijon-metropole"),
    ("communes", "21231-dijon"),
    ("intercommunalites", "242101491-cc-du-montbardois"),
    ("communes", "21425-montbard"),
]
DEPART = "commune/21231"
INSTITUTIONS = {"commune", "epci", "departement", "region", "etat"}
# Élément qui recense des établissements par leur seule activité déclarée : des présences (cercle 3), pas des acteurs.
PRESENCES = "Établissements actifs"


def lire(chemin: str) -> dict:
    return json.loads(lire_texte(SITE / chemin))


def anneaux(d: str) -> list[list[tuple[int, int]]]:
    """Anneaux d'un chemin du fond (« M x y l dx dy … »)."""
    out = []
    for m in re.finditer(r"M\s*(-?\d+)\s+(-?\d+)\s*l([^M]*)", d):
        x, y = int(m.group(1)), int(m.group(2))
        anneau = [(x, y)]
        nombres = [int(n) for n in re.findall(r"-?\d+", m.group(3))]
        for i in range(0, len(nombres) - 1, 2):
            x, y = x + nombres[i], y + nombres[i + 1]
            anneau.append((x, y))
        out.append(anneau)
    return out


def dedans(x: float, y: float, rs: list[list[tuple[int, int]]]) -> bool:
    c = False
    for r in rs:
        for i in range(len(r)):
            (x1, y1), (x2, y2) = r[i], r[i - 1]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                c = not c
    return c


class Localisateur:
    """Commune qui contient un point du fond."""

    def __init__(self, fond: dict):
        self.formes = []
        for c in fond["communes"]:
            rs = anneaux(c["d"])
            xs = [p[0] for r in rs for p in r]
            ys = [p[1] for r in rs for p in r]
            self.formes.append((c["c"], min(xs), min(ys), max(xs), max(ys), rs))

    def commune(self, x: float, y: float) -> str | None:
        for code, x0, y0, x1, y1, rs in self.formes:
            if x0 <= x <= x1 and y0 <= y <= y1 and dedans(x, y, rs):
                return code
        return None


def sigle(nom: str) -> str | None:
    """Sigle officiel écrit dans le nom publié, entre parenthèses ; jamais fabriqué."""
    m = re.findall(r"\(([A-Z0-9ÉÈÀ][A-Z0-9ÉÈÀ&.\- ]{1,14})\)", nom)
    return m[-1].strip() if m else None


def cercle(ident: str, a: dict, presences: set[str]) -> int:
    if a.get("famille") in INSTITUTIONS or ident.startswith("g:") or ident in {"crc", "drfip", "prefecture"}:
        return 1
    return 3 if ident in presences else 2


def territoire(dossier: str, slug: str, loc: Localisateur) -> dict:
    x = lire(f"tactique/{dossier}/{slug}.json")
    pl = x["planches"][SUJET]
    elements = pl["elements"]
    for e in elements:
        if e["texte"].startswith(PRESENCES):
            e["presences"] = True
    dans_acteurs = {i for e in elements if not e.get("presences") for i in e.get("acteurs") or []}
    presences = {i for e in elements if e.get("presences") for i in e.get("acteurs") or []} - dans_acteurs
    utiles = set(pl["pieces"]) | {i for lien in pl["liens"] for i in (lien["de"], lien["vers"])}
    utiles |= {i for e in elements for i in e.get("acteurs") or []}
    acteurs = {}
    for ident in sorted(utiles):
        a = dict(x["acteurs"].get(ident) or {})
        if not a:
            continue
        a["cercle"] = cercle(ident, a, presences)
        a["sigle"] = sigle(a.get("nom") or "")
        a.pop("court", None)  # monogramme calculé : jamais affiché (principe 5)
        s = a.get("siege") or {}
        if s.get("x") is not None:
            a["ville"] = s.get("commune") or loc.commune(s["x"], s["y"])
        acteurs[ident] = a
    sources = {k: v for k, v in x["sources"].items()}
    t = x["territoire"]
    cle = f"{t['type']}/{t['code']}"
    return {
        "cle": cle, "territoire": t, "cadre": x["cadre"], "communes": x.get("communes"),
        "titre": pl["titre"], "question": pl["question"], "politique": SUJET,
        "elements": elements, "lieux": pl["lieux"], "liens": pl["liens"], "calendrier": pl["calendrier"],
        "pieces": pl["pieces"], "acteurs": acteurs, "politiques": x.get("politiques") or {}, "roles": x["roles"],
        "sources": sources,
    }


def leviers() -> dict:
    reg = yaml.safe_load(lire_texte(LEVIERS))
    for bloc in (*reg["leviers"], *reg["guichet"]):
        for f in bloc.get("fondements") or []:
            f["lien"] = lien_legifrance(f["texte"])
    return reg


def main() -> None:
    fond = lire("cartes/fond.json")
    loc = Localisateur(fond)
    territoires = {}
    for dossier, slug in TERRITOIRES:
        t = territoire(dossier, slug, loc)
        territoires[t["cle"]] = t
    donnees = {
        "depart": DEPART,
        "fond": {k: fond[k] for k in ("communes", "contours_epci", "departement", "intercommunalites",
                                      "metres_par_unite", "viewBox")},
        "territoires": territoires,
        "leviers": leviers(),
    }
    texte = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    s = lire_texte(GABARIT).replace("/*DONNEES*/null", texte)
    ecrire_texte(SORTIE, s)
    print(SORTIE.relative_to(RACINE), f"{len(s) // 1024} Ko",
          {k: (len(v["acteurs"]), len(v["lieux"])) for k, v in territoires.items()})


if __name__ == "__main__":
    main()
