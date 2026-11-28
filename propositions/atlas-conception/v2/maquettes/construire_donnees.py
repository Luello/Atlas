"""Données réelles des maquettes de la conception version 2 (livrable L3).

Lit, en lecture seule, l'entrepôt (`donnees/entrepot.duckdb`) et les fichiers publiés par la chaîne
(`donnees/sorties/site/`), puis écrit `donnees.js` à côté de ce script. Rien n'est calculé ici qui ne soit déjà
publié, sauf deux choses dites dans `LISEZMOI.md` : les contours des intercommunalités et du département, tirés des
contours des communes (un segment partagé par deux communes de la même intercommunalité n'est pas une limite), et le
centre de chaque commune (barycentre de son plus grand polygone), qui sert à la navigation au clavier.

Lancer depuis la racine du prototype :
`.venv\\Scripts\\python.exe propositions\\atlas-conception\\v2\\maquettes\\construire_donnees.py`
"""

import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import duckdb
import yaml

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[3]
PUBLIE = RACINE / "donnees" / "sorties" / "site"
sys.path.insert(0, str(RACINE))
from proto.cartographie import cadre  # noqa: E402  (même passage du Lambert-93 au fond que la chaîne)

# Territoires dont la fiche complète est embarquée (le reste des communes n'a que sa valeur de couche).
EPCI_MAQUETTE = "242101491"  # CC du Montbardois
AUTRES_FICHES = ["21231", "21154", "21464", "21603"]  # Dijon et les trois semblables nommées de Montbard
CHAMPS_FICHE = ["code", "nom", "slug", "cartouche", "resume", "qui_vit_ici", "enjeux", "points", "semblables", "fil",
                "portrait", "groupe", "groupe_taille", "epci", "non_dit", "voisines"]


def lire(chemin: str):
    return json.loads((PUBLIE / chemin).read_text(encoding="utf-8"))


def polygones(geometrie: dict) -> list:
    return [geometrie["coordinates"]] if geometrie["type"] == "Polygon" else geometrie["coordinates"]


def centre(geometrie: dict) -> list[float]:
    """Barycentre de l'anneau extérieur du plus grand polygone (formule de l'aire signée)."""
    meilleur, aire_max = None, -1.0
    for poly in polygones(geometrie):
        anneau = poly[0]
        a = cx = cy = 0.0
        for (x0, y0), (x1, y1) in zip(anneau, anneau[1:], strict=False):
            f = x0 * y1 - x1 * y0
            a += f
            cx += (x0 + x1) * f
            cy += (y0 + y1) * f
        if abs(a) > aire_max and a != 0:
            aire_max, meilleur = abs(a), [round(cx / (3 * a), 4), round(cy / (3 * a), 4)]
    return meilleur


def lambert93_inverse(x: float, y: float) -> tuple[float, float]:
    """(longitude, latitude) d'un point Lambert-93 : inverse de `proto.cartographie.lambert93`."""
    e, n, c = 0.0818191910428158, 0.725607765053267, 11754255.4261
    dx, dy = x - 700000, y - 12655612.0499
    r = math.hypot(dx, dy)
    gamma = math.atan(dx / -dy)
    lon = 3.0 + math.degrees(gamma / n)
    iso = -math.log(r / c) / n
    phi = 2 * math.atan(math.exp(iso)) - math.pi / 2
    for _ in range(12):
        s = math.sin(phi)
        phi = 2 * math.atan(((1 + e * s) / (1 - e * s)) ** (e / 2) * math.exp(iso)) - math.pi / 2
    return round(lon, 5), round(math.degrees(phi), 5)


def segments(geometrie: dict):
    for poly in polygones(geometrie):
        for anneau in poly:
            for p, q in zip(anneau, anneau[1:], strict=False):
                a, b = tuple(p), tuple(q)
                if a != b:
                    yield (a, b) if a < b else (b, a)


def limites(groupes: dict[str, list[dict]]) -> dict[str, list]:
    """Segments qui n'apparaissent qu'une fois dans un groupe de communes : la limite du groupe."""
    sortie = {}
    for cle, geoms in groupes.items():
        compte = Counter(s for g in geoms for s in segments(g))
        sortie[cle] = [[list(a), list(b)] for (a, b), n in compte.items() if n == 1]
    return sortie


def principal() -> None:
    con = duckdb.connect(str(RACINE / "donnees" / "entrepot.duckdb"), read_only=True)
    lignes = con.execute(
        "SELECT c.code, c.nom, c.slug, c.epci, c.population, g.geometrie FROM ref_communes c "
        "JOIN brut_S002 g USING (code) WHERE c.departement = '21' ORDER BY c.code").fetchall()
    epcis = {code: {"code": code, "nom": nom, "slug": slug, "type": typ, "population": pop, "communes": nb}
             for code, nom, slug, typ, pop, nb in con.execute(
                 "SELECT code, nom, slug, type, population, nb_communes FROM ref_epci "
                 "WHERE code IN (SELECT DISTINCT epci FROM ref_communes WHERE departement = '21')").fetchall()}
    con.close()

    communes, par_epci, toutes = [], defaultdict(list), []
    for code, nom, slug, epci, pop, geo in lignes:
        g = json.loads(geo)
        communes.append({"type": "Feature", "id": int(code), "geometry": g,
                         "properties": {"code": code, "nom": nom, "slug": slug, "epci": epci, "population": pop,
                                        "centre": centre(g)}})
        par_epci[epci].append(g)
        toutes.append(g)
    lim_epci = limites(par_epci)
    lim_dep = limites({"21": toutes})["21"]

    questions = lire("cartes/questions.json")
    ids_couches = sorted({c for qs in questions["themes"].values() for q in qs for c in q.get("couches", [])})
    couches = {}
    for ident in ids_couches:
        chemin = PUBLIE / "cartes" / "couches" / f"{ident}.json"
        if not chemin.exists():
            continue
        c = json.loads(chemin.read_text(encoding="utf-8"))
        couches[ident] = {k: c.get(k) for k in ("id", "titre", "unite", "periode", "source", "theme", "famille", "mode",
                                                 "classes", "etats", "methode", "departement", "valeurs", "fiche")}
        couches[ident]["epci"] = (c.get("epci") or {}).get("valeurs")
        for v in list((couches[ident]["valeurs"] or {}).values()) + list((couches[ident]["epci"] or {}).values()):
            if isinstance(v.get("v"), float):
                v["v"] = round(v["v"], 2)
    manquantes = [i for i in ids_couches if i not in couches]

    fiches = {}
    codes_fiches = [code for code, *_ in lignes if _[2] == EPCI_MAQUETTE] + AUTRES_FICHES
    slugs = {code: slug for code, _n, slug, *_ in lignes}
    for code in codes_fiches:
        f = lire(f"communes/{slugs[code]}.json")
        fiches[code] = {k: f.get(k) for k in CHAMPS_FICHE}
    # Millésime de la population des communes : celui des fiches publiées, à condition qu'il soit unique et que leurs
    # populations soient celles du référentiel lu plus haut ; sinon, aucune année n'est affichée.
    pop_ref = {code: pop for code, _n, _s, _e, pop, *_ in lignes}
    millesimes = {fiches[c]["cartouche"].get("population_millesime") for c in fiches if fiches[c].get("cartouche")}
    accord = all(fiches[c]["cartouche"].get("population") == pop_ref.get(c) for c in fiches if fiches[c].get("cartouche"))
    population_millesime = millesimes.pop() if len(millesimes) == 1 and accord else None
    fiche_epci = lire(f"intercommunalites/{epcis[EPCI_MAQUETTE]['slug']}.json")

    population = lire("series/population.json")
    # Les lieux publiés sont placés dans les unités du fond SVG du département : on les ramène en longitude et latitude
    # par le même cadre que la chaîne (`proto.cartographie.cadre`, sur les contours des communes).
    cd = cadre({code: json.loads(geo) for code, *_r, geo in lignes})
    def lonlat(x: float, y: float) -> list[float]:
        return list(lambert93_inverse(x / cd["echelle"] + cd["x0"], cd["y1"] - y / cd["echelle"]))
    acteurs_carte = lire("cartes/acteurs.json")
    acteurs_epci = lire(f"acteurs/intercommunalites/{epcis[EPCI_MAQUETTE]['slug']}.json")
    # Noms des structures citées dans le réseau de la CC : registre commun des acteurs, limité aux identifiants utiles.
    registre_acteurs = lire("acteurs/commun.json")["acteurs"]
    cites = {x for r in acteurs_epci["reseau"]["relations"] for x in (r["de"], r["vers"])}
    acteurs_epci["noms"] = {i: registre_acteurs[i]["nom"] for i in sorted(cites) if i in registre_acteurs}
    donnees = {
        "provenance": {
            "entrepot": "donnees/entrepot.duckdb (lecture seule)",
            "publie": "donnees/sorties/site/ (fiches, couches, questions, compétences, acteurs, séries)",
            "couches_manquantes": manquantes,
        },
        "communes": {"type": "FeatureCollection", "features": communes},
        "epci": epcis,
        "limites_epci": lim_epci,
        "limite_departement": lim_dep,
        "themes": questions["themes"],
        "jauges": questions["jauges"],
        "lectures": questions["lectures"],
        "couches": couches,
        "fiches": fiches,
        "population_millesime": population_millesime,
        "fiche_epci": {k: fiche_epci.get(k) for k in ("code", "nom", "slug", "cartouche", "resume", "fil", "portrait",
                                                      "enjeux", "communes", "competences", "groupe")},
        "serie_population": population,
        "competences": lire("cartes/competences.json"),
        "acteurs_epci": acteurs_epci,
        "lieux": {"colonnes": ["id", "n", "k", "lon", "lat", "c", "r"],
                  "lieux": [[i, n, k, *lonlat(x, y), c, r] for i, n, k, x, y, c, r in acteurs_carte["lieux"]],
                  "familles": acteurs_carte.get("familles"), "formes": acteurs_carte.get("formes"),
                  # Famille, forme, ressort et mission de chaque type de lieu : registre `contenus/acteurs-carte.yaml`.
                  "types": yaml.safe_load((RACINE / "contenus" / "acteurs-carte.yaml").read_text(encoding="utf-8"))
                  ["types"]},
    }
    texte = "window.ATLAS = " + json.dumps(donnees, ensure_ascii=False, separators=(",", ":")) + ";\n"
    with open(ICI / "donnees.js", "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)
    print(f"donnees.js : {len(texte.encode('utf-8')) // 1024} Ko ; {len(communes)} communes, {len(epcis)} "
          f"intercommunalités, {len(couches)} couches, {len(fiches)} fiches ; couches manquantes : {manquantes}")


if __name__ == "__main__":
    principal()
