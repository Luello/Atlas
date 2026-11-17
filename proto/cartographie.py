"""Cartes du département : fond en Lambert-93, couches d'indicateurs et aperçus SVG.

Le fichier de contours porte des frontières exactement partagées entre communes voisines : un segment vu une seule
fois appartient au contour du département, un segment entre deux intercommunalités à leur limite. Aucun autre fichier
n'est nécessaire. Aucune bibliothèque cartographique n'est utilisée : le site reste léger (H2).

Règles (F-CAR-02, revue par T le 16 novembre) : toujours des aplats par classes, jamais de cercles ; un effectif est
rapporté à la population ou à la surface (`contenus/cartes.yaml`). Mêmes classes pour toutes les communes, une rampe
de couleur par mode de lecture. Un secret ou une valeur non diffusée n'a jamais la couleur d'une valeur (RG17, RG42).
Une carte montre une répartition sans publier de classement (RG20) : la liste équivalente reste alphabétique.
"""

from __future__ import annotations

import gzip
import json
import math
import re
from pathlib import Path

import duckdb

from .config import CONFIG
from .entrepot import inserer
from .formats import formater
from .geographie import slug

LARGEUR = 2000  # largeur du fond en unités SVG ; à cette échelle, une unité vaut environ 70 m
LARGEUR_APERCU = 480  # les aperçus sont des vignettes : une précision moindre les rend bien plus légers
MOTS_ETAT = {"secret": "Secret statistique", "non_diffuse_maille": "Non diffusé", "hors_couverture": "Hors du champ",
             "pas_encore_disponible": "Pas encore disponible", "sans_objet": "Sans objet"}
SEQUENTIELLE = ["--donnees-seq-1", "--donnees-seq-2", "--donnees-seq-3", "--donnees-seq-4", "--donnees-seq-5"]
DIVERGENTE = ["--donnees-div-moins-2", "--donnees-div-moins-1", "--donnees-div-0", "--donnees-div-plus-1",
              "--donnees-div-plus-2"]
SEUILS_DENSITE = [10, 20, 40, 100]  # mêmes seuils que les maquettes de la conception


def lambert93(lon: float, lat: float) -> tuple[float, float]:
    """Coordonnées Lambert-93 (EPSG:2154), projection conique conforme sur l'ellipsoïde GRS80."""
    e = 0.0818191910428158
    n = 0.725607765053267
    c = 11754255.4261
    s = math.sin(math.radians(lat))
    latitude_iso = math.atanh(s) - e * math.atanh(e * s)
    r = c * math.exp(-n * latitude_iso)
    gamma = n * (math.radians(lon) - math.radians(3.0))
    return 700000 + r * math.sin(gamma), 12655612.0499 - r * math.cos(gamma)


# Projection azimutale équivalente de Lambert (EPSG:3035, grille européenne des carreaux de l'INSEE) sur l'ellipsoïde
# GRS80 : formules de la note d'orientation 7-2 de l'EPSG (méthode 9820), centre 52° N, 10° E.
_E2 = 0.00669438002290
_E = math.sqrt(_E2)
_A = 6378137.0


def _q(phi: float) -> float:
    s = math.sin(phi)
    return (1 - _E2) * (s / (1 - _E2 * s * s) - math.log((1 - _E * s) / (1 + _E * s)) / (2 * _E))


_QP = _q(math.pi / 2)
_PHI0, _LAMBDA0 = math.radians(52.0), math.radians(10.0)
_BETA0 = math.asin(_q(_PHI0) / _QP)
_RQ = _A * math.sqrt(_QP / 2)
_D = _A * (math.cos(_PHI0) / math.sqrt(1 - _E2 * math.sin(_PHI0) ** 2)) / (_RQ * math.cos(_BETA0))


def laea(lon: float, lat: float) -> tuple[float, float]:
    """Coordonnées ETRS89-LAEA (EPSG:3035) d'un point en degrés."""
    beta = math.asin(_q(math.radians(lat)) / _QP)
    dl = math.radians(lon) - _LAMBDA0
    b = _RQ * math.sqrt(2 / (1 + math.sin(_BETA0) * math.sin(beta) + math.cos(_BETA0) * math.cos(beta) * math.cos(dl)))
    return (4321000 + b * _D * math.cos(beta) * math.sin(dl),
            3210000 + (b / _D) * (math.cos(_BETA0) * math.sin(beta) - math.sin(_BETA0) * math.cos(beta) * math.cos(dl)))


def laea_inverse(x: float, y: float) -> tuple[float, float]:
    """(longitude, latitude) en degrés d'un point ETRS89-LAEA (EPSG:3035)."""
    dx, dy = x - 4321000, y - 3210000
    rho = math.hypot(dx / _D, _D * dy)
    if rho == 0:
        return 10.0, 52.0
    c = 2 * math.asin(rho / (2 * _RQ))
    beta = math.asin(math.cos(c) * math.sin(_BETA0) + _D * dy * math.sin(c) * math.cos(_BETA0) / rho)
    lam = _LAMBDA0 + math.atan2(dx * math.sin(c), _D * rho * math.cos(_BETA0) * math.cos(c)
                                - _D * _D * dy * math.sin(_BETA0) * math.sin(c))
    e4, e6 = _E2 * _E2, _E2 ** 3
    phi = (beta + (_E2 / 3 + 31 * e4 / 180 + 517 * e6 / 5040) * math.sin(2 * beta)
           + (23 * e4 / 360 + 251 * e6 / 3780) * math.sin(4 * beta) + (761 * e6 / 45360) * math.sin(6 * beta))
    return math.degrees(lam), math.degrees(phi)


def lire_geojson(chemin: Path) -> dict:
    with open(chemin, "rb") as f:
        compresse = f.read(2) == b"\x1f\x8b"
    ouvrir = gzip.open if compresse else open
    with ouvrir(chemin, "rt", encoding="utf-8") as f:
        return json.load(f)


def charger_contours(con: duckdb.DuckDBPyConnection, chemin: Path, cfg=CONFIG) -> int:
    """Contours des communes du département pilote, gardés tels quels dans l'entrepôt."""
    d = lire_geojson(chemin)
    con.execute("DROP TABLE IF EXISTS brut_S002")
    con.execute("CREATE TABLE brut_S002 (code VARCHAR, geometrie VARCHAR)")
    lignes = [(x["properties"]["code"], json.dumps(x["geometry"], separators=(",", ":"))) for x in d["features"]
              if x["properties"].get("departement") == cfg.departement_pilote]
    inserer(con, "brut_S002", lignes)
    con.execute("DROP TABLE IF EXISTS ref_voisins")
    con.execute("CREATE TABLE ref_voisins (code VARCHAR, voisin VARCHAR)")
    inserer(con, "ref_voisins", sorted(voisinages(d["features"], cfg.departement_pilote)))
    return len(lignes)


def charger_contours_iris(con: duckdb.DuckDBPyConnection, chemin: Path) -> int:
    """Contours des IRIS (Géoplateforme), gardés tels quels : code, nom, type, commune et géométrie."""
    d = lire_geojson(chemin)
    con.execute("DROP TABLE IF EXISTS brut_S330")
    con.execute("CREATE TABLE brut_S330 (code_iris VARCHAR, nom_iris VARCHAR, type_iris VARCHAR, code_insee VARCHAR, "
                "geometrie VARCHAR)")
    lignes = [(x["properties"]["code_iris"], x["properties"]["nom_iris"], x["properties"]["type_iris"],
               x["properties"]["code_insee"], json.dumps(x["geometry"], separators=(",", ":"))) for x in d["features"]]
    inserer(con, "brut_S330", sorted(lignes))
    return len(lignes)


def _segments(geometrie: dict) -> set[tuple]:
    sortie = set()
    for a in anneaux(geometrie):
        for m, n in zip(a, a[1:], strict=False):
            m, n = tuple(m[:2]), tuple(n[:2])
            if m != n:
                sortie.add((m, n) if m < n else (n, m))
    return sortie


def voisinages(features: list[dict], departement: str) -> set[tuple[str, str]]:
    """Paires (commune du département, commune voisine) qui partagent au moins un segment de frontière (F-TRO-06).

    Les frontières du fichier sont exactement partagées : un même segment appartient aux deux communes. Les voisines
    d'un autre département sont trouvées de la même façon ; un simple point commun ne suffit pas."""
    proprietaires: dict[tuple, list[str]] = {}
    for x in features:
        if x["properties"].get("departement") == departement:
            for s in _segments(x["geometry"]):
                proprietaires.setdefault(s, []).append(x["properties"]["code"])
    paires = set()
    for x in features:
        code = x["properties"]["code"]
        for s in _segments(x["geometry"]):
            for autre in proprietaires.get(s, ()):
                if autre != code:
                    paires.add((autre, code))
    return paires


def anneaux(geometrie: dict) -> list[list[list[float]]]:
    """Tous les anneaux d'un polygone ou multipolygone ; ceux d'une enclave comptent comme frontière."""
    polygones = [geometrie["coordinates"]] if geometrie["type"] == "Polygon" else geometrie["coordinates"]
    return [a for p in polygones for a in p]


def _chemin(points: list[tuple[int, int]], ferme: bool = True) -> str:
    """Chemin SVG compact en coordonnées relatives ; les points confondus après arrondi sont retirés."""
    uniques = [p for i, p in enumerate(points) if i == 0 or p != points[i - 1]]
    if len(uniques) < 2:
        return ""
    x, y = uniques[0]
    morceaux = [f"M{x} {y}l"]
    deltas = []
    for a, b in zip(uniques, uniques[1:], strict=False):
        deltas.append(f"{b[0] - a[0]} {b[1] - a[1]}")
    morceaux.append(" ".join(deltas).replace(" -", "-"))
    return "".join(morceaux) + ("z" if ferme else "")


def _relier(segments: list[tuple[tuple[int, int], tuple[int, int]]]) -> list[list[tuple[int, int]]]:
    """Assemble des segments en lignes continues, pour un tracé plus court qu'une suite de segments isolés."""
    voisins: dict = {}
    for a, b in segments:
        voisins.setdefault(a, []).append(b)
        voisins.setdefault(b, []).append(a)
    faits, lignes = set(), []
    for depart in sorted(voisins):
        for suivant in sorted(voisins[depart]):
            if (depart, suivant) in faits:
                continue
            ligne, courant, prochain = [depart], depart, suivant
            while True:
                faits |= {(courant, prochain), (prochain, courant)}
                ligne.append(prochain)
                libres = [p for p in sorted(voisins[prochain]) if (prochain, p) not in faits]
                if len(voisins[prochain]) != 2 or not libres:
                    break
                courant, prochain = prochain, libres[0]
            lignes.append(ligne)
    return lignes


def cadre(contours: dict[str, dict], largeur: int = LARGEUR) -> dict:
    """Passage du Lambert-93 aux unités d'un fond : origine (x0, y1), échelle et hauteur. Un point (X, Y) se place en
    ((X − x0) · échelle, (y1 − Y) · échelle) ; deux fonds bâtis sur des contours différents se superposent ainsi."""
    xs = [lambert93(*p[:2])[0] for g in contours.values() for a in anneaux(g) for p in a]
    ys = [lambert93(*p[:2])[1] for g in contours.values() for a in anneaux(g) for p in a]
    echelle = largeur / (max(xs) - min(xs))
    return {"x0": min(xs), "y1": max(ys), "echelle": echelle, "hauteur": math.ceil((max(ys) - min(ys)) * echelle)}


def superposition(local: dict, general: dict) -> list[float]:
    """[s, tx, ty] : la transformation SVG « matrix(s 0 0 s tx ty) » qui pose un fond local sur le fond général."""
    s = general["echelle"] / local["echelle"]
    return [round(s, 6), round((local["x0"] - general["x0"]) * general["echelle"], 2),
            round((general["y1"] - local["y1"]) * general["echelle"], 2)]


def construire_fond(contours: dict[str, dict], epci_de: dict[str, str | None], largeur: int = LARGEUR) -> dict:
    """Fond du département : {viewBox, communes: {code: {d, x, y}}, departement, epci}."""
    projetes = {c: [[lambert93(*p[:2]) for p in a] for a in anneaux(g)] for c, g in contours.items()}
    c = cadre(contours, largeur)
    x0, y1, echelle, hauteur = c["x0"], c["y1"], c["echelle"], c["hauteur"]

    def point(p: tuple[float, float]) -> tuple[int, int]:
        return round((p[0] - x0) * echelle), round((y1 - p[1]) * echelle)

    communes, proprietaires = {}, {}
    for code in sorted(projetes):
        chemins, aire, cx, cy = [], 0.0, 0.0, 0.0
        for a in projetes[code]:
            pts = [point(p) for p in a]
            chemins.append(_chemin(pts))
            for m, n in zip(pts, pts[1:], strict=False):
                if m != n:
                    proprietaires.setdefault(tuple(sorted((m, n))), []).append(code)
            for (xa, ya), (xb, yb) in zip(pts, pts[1:], strict=False):
                t = xa * yb - xb * ya
                aire, cx, cy = aire + t, cx + (xa + xb) * t, cy + (ya + yb) * t
        centre = (cx / (3 * aire), cy / (3 * aire)) if aire else point(projetes[code][0][0])
        communes[code] = {"d": "".join(chemins), "x": round(centre[0]), "y": round(centre[1])}
    exterieur = [s for s, p in proprietaires.items() if len(p) == 1]
    entre_epci = [s for s, p in proprietaires.items() if len(p) == 2 and epci_de.get(p[0]) != epci_de.get(p[1])]
    tracer = lambda segs: "".join(_chemin(ligne, False) for ligne in _relier(segs))  # noqa: E731
    # Contour propre de chaque intercommunalité (partie du département) : ses segments qui la séparent d'une autre ou
    # de l'extérieur. La carte souligne ainsi l'intercommunalité d'un territoire sans tracer ses limites internes.
    bords: dict[str, list] = {}
    for s, p in proprietaires.items():
        dans = [epci_de.get(x) for x in p]
        for e in set(dans):
            if e is not None and dans.count(e) == 1:
                bords.setdefault(e, []).append(s)
    return {"viewBox": f"0 0 {largeur} {hauteur}", "largeur": largeur, "hauteur": hauteur, "communes": communes,
            "departement": tracer(exterieur), "epci": tracer(entre_epci), "metres_par_unite": round(1 / echelle, 3),
            "contours_epci": {e: tracer(bords[e]) for e in sorted(bords)}}


# ------------------------------------------------------------------------- classes


def seuils_quantiles(valeurs: list[float], decimales: int, classes: int = 5) -> list[float]:
    """Seuils de classes à effectifs voisins, arrondis à la précision de l'indicateur, sans doublon."""
    tri = sorted(valeurs)
    seuils: list[float] = []
    if not tri:  # aucune valeur diffusée dans le département : une seule classe, la carte dit l'état de chaque commune
        return seuils
    for i in range(1, classes):
        s = round(tri[min(len(tri) - 1, i * len(tri) // classes)], decimales)
        if s > tri[0] and s not in seuils and s <= tri[-1]:
            seuils.append(s)
    return seuils


def classer(v: float, seuils: list[float]) -> int:
    return sum(v >= s for s in seuils)


def libelles_classes(seuils: list[float], decimales: int, signe: bool) -> list[str]:
    t = [formater(s, decimales, signe) for s in seuils]
    if not t:
        return ["Toutes les valeurs"]
    return [f"Moins de {t[0]}", *[f"De {a} à moins de {b}" for a, b in zip(t, t[1:], strict=False)], f"{t[-1]} ou plus"]


def etaler(rampe: list[str], n: int) -> list[str]:
    """`n` teintes prises dans la rampe, ses deux extrémités comprises : deux classes vont du plus clair au plus foncé."""
    return rampe if n == len(rampe) else [rampe[round(i * (len(rampe) - 1) / max(n - 1, 1))] for i in range(n)]


def couche(ident: str, titre: str, theme: str | None, unite: str, source: str, periode: str | None, decimales: int,
           lignes: dict[str, tuple[float | None, str]], mode: str = "aplats", seuils: list[float] | None = None,
           divergente: bool = False, fiche: str | None = None, rampe: list[str] | None = None) -> dict:
    """`lignes` : {code: (valeur ou None, état)}. Les valeurs non diffusées gardent leur état, jamais une classe.

    `rampe` : teintes séquentielles du mode de lecture (« --carte-logement-3, #d07f55 »), Atlas par défaut."""
    nums = [v for v, e in lignes.values() if v is not None and e in ("valeur", "zero")]
    signe = divergente
    positifs = [v for v in nums if v > 0]
    # Beaucoup de zéros (friches, écoles, logements commencés) : les zéros forment leur classe, les autres valeurs se
    # partagent les quatre suivantes. Sinon, les seuils à effectifs voisins tombent tous sur zéro.
    zeros_a_part = (seuils is None and mode == "aplats" and not divergente and positifs and min(nums) == 0
                    and len(nums) - len(positifs) >= len(nums) / 5)
    if zeros_a_part:
        seuils = [round(min(positifs), decimales) or 10 ** -decimales,
                  *[s for s in seuils_quantiles(positifs, decimales, 4) if s > round(min(positifs), decimales)]]
    seuils = seuils if seuils is not None else seuils_quantiles(nums, decimales) if mode == "aplats" else []
    # Des seuils entiers se lisent sans décimale, quelle que soit la précision de l'indicateur.
    noms = libelles_classes(seuils, 0 if all(float(x).is_integer() for x in seuils) else decimales, signe)
    if zeros_a_part:
        noms[0] = "0"
    teintes = etaler(DIVERGENTE if divergente else rampe or SEQUENTIELLE, len(noms))
    valeurs, comptes, etats = {}, [0] * len(noms), {}
    for code, (v, e) in lignes.items():
        if v is not None and e in ("valeur", "zero"):
            k = classer(v, seuils) if mode == "aplats" else 0
            comptes[k] += 1
            valeurs[code] = {"k": k, "t": formater(v, decimales, signe), "v": round(v, 3)}
        else:
            mot = MOTS_ETAT.get(e, e)
            etats[mot] = etats.get(mot, 0) + 1
            valeurs[code] = {"m": mot}
    return {"id": ident, "slug": slug(ident), "titre": titre, "theme": theme, "unite": unite, "source": source,
            "periode": periode,
            "mode": mode, "fiche": fiche, "maximum": max(nums, default=0),
            "classes": [{"libelle": n, "teinte": t, "n": c} for n, t, c in zip(noms, teintes, comptes, strict=True)],
            "etats": [{"mot": m, "n": n} for m, n in sorted(etats.items(), key=lambda x: -x[1])], "valeurs": valeurs}


def couche_categories(ident: str, titre: str, theme: str | None, source: str, periode: str | None,
                      lignes: dict[str, tuple[str, str] | str | None], familles: dict, ordre: list[str],
                      prefixe: str = "--nuance-") -> dict:
    """Couche de catégories (nuance du conseil, occupation du sol…) : même forme qu'une couche d'aplats, une classe
    par famille.

    `lignes` : {code: (famille, texte)}, ou le mot d'un état (« Sans exploitation »), ou None quand la donnée manque.
    La teinte porte sa couleur de secours (« --nuance-gauche, #d6604d ») : la couche se lit sur toute page, même sans
    variable CSS déclarée."""
    presentes = [f for f in ordre if any(isinstance(x, tuple) and x[0] == f for x in lignes.values())]
    rang = {f: k for k, f in enumerate(presentes)}
    valeurs, comptes, etats = {}, [0] * len(presentes), {}
    for code, x in lignes.items():
        if isinstance(x, tuple) and x[0] in rang:
            valeurs[code] = {"k": rang[x[0]], "t": x[1]}
            comptes[rang[x[0]]] += 1
        else:
            mot = x if isinstance(x, str) else MOTS_ETAT["pas_encore_disponible"]
            etats[mot] = etats.get(mot, 0) + 1
            valeurs[code] = {"m": mot}
    return {"id": ident, "slug": slug(ident), "titre": titre, "theme": theme, "unite": "", "source": source,
            "periode": periode, "mode": "aplats", "categories": True, "fiche": None, "maximum": 0,
            "classes": [{"libelle": familles[f]["libelle"], "teinte": f"{prefixe}{f.replace('_', '-')}, "
                         f"{familles[f]['couleur']}", "n": n} for f, n in zip(presentes, comptes, strict=True)],
            "etats": [{"mot": m, "n": n} for m, n in sorted(etats.items(), key=lambda x: -x[1])],
            "valeurs": valeurs}


# ------------------------------------------------------------------------- aperçus SVG


def jetons_atlas(chemin: Path | None = None) -> dict[str, str]:
    """Couleurs d'Atlas, lues dans sa feuille : un aperçu est un fichier autonome, sans variables CSS."""
    chemin = chemin or CONFIG.racine / "site" / "src" / "lib" / "atlas.css"
    if not chemin.exists():
        return {}
    return dict(re.findall(r"(--[a-z0-9-]+):\s*(#[0-9a-fA-F]{3,6})", chemin.read_text(encoding="utf-8")))


def apercu(fond: dict, cou: dict | None, jetons: dict[str, str], titre: str) -> str:
    """Carte autonome, sans interaction : pour les vignettes des pages et le repère de situation."""
    def teinte(n: str, defaut: str = "#cccccc") -> str:
        nom, _, secours = n.partition(",")  # « --nuance-gauche, #d6604d » : couleur de secours après la virgule
        return jetons.get(nom.strip(), secours.strip() or defaut)

    neutre = teinte("--carte-fond", "#efece5")
    morceaux = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{fond["viewBox"]}" role="img"><title>{titre}</title>']
    pattern = teinte("--donnees-sans", "#d9d6cf")
    groupes: dict[str, list[str]] = {}
    if cou is None:  # carte de situation : le contour suffit, le fichier reste très léger
        morceaux.append(f'<path fill="{neutre}" d="{fond["departement"]}"/>')
    for code, c in (fond["communes"].items() if cou else ()):
        v = (cou or {}).get("valeurs", {}).get(code)
        if cou and cou["mode"] == "aplats" and v and "k" in v:
            couleur = teinte(cou["classes"][v["k"]]["teinte"])
        else:
            couleur = pattern if cou and cou["mode"] == "aplats" else neutre
        groupes.setdefault(couleur, []).append(c["d"])
    for couleur in sorted(groupes):
        morceaux.append(f'<path fill="{couleur}" d="{"".join(groupes[couleur])}"/>')
    trait = teinte("--encre", "#14213d")
    morceaux.append(f'<path fill="none" stroke="{trait}" stroke-opacity=".45" stroke-width="2.5" d="{fond["epci"]}"/>')
    morceaux.append(f'<path fill="none" stroke="{trait}" stroke-width="4" d="{fond["departement"]}"/>')
    if cou and cou["mode"] == "symboles" and cou["maximum"]:
        rayon = fond["largeur"] * 0.04
        ronds = sorted(((v["v"], c) for c, v in cou["valeurs"].items() if v.get("v") and c in fond["communes"]),
                       reverse=True)
        couleur = teinte("--donnees-seq-4", "#3b6399")
        for v, c in ronds:
            r = rayon * math.sqrt(v / cou["maximum"])
            morceaux.append(f'<circle cx="{fond["communes"][c]["x"]}" cy="{fond["communes"][c]["y"]}" r="{r:.1f}" '
                            f'fill="{couleur}" fill-opacity=".7" stroke="#fff" stroke-width="1.5"/>')
    morceaux.append("</svg>")
    return "".join(morceaux)
