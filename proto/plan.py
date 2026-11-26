"""Plan sous la commune (demande de T du 19 novembre 2026) : axes, voies ferrées, eau et zones d'activité ou d'intérêt.

Source : la BD TOPO de l'IGN, lue sur le service WFS de la Géoplateforme (S356, Licence Ouverte), dans le rectangle qui
contient le département. Chaque couche est demandée page par page, triée par identifiant : l'ordre des objets ne dépend
que du contenu publié (H1). Les coordonnées sont gardées au mètre (Lambert-93) ; les autres champs, seulement ceux
que la carte lit (importance, numéro de route, nom de voie, nature, toponyme).

Publication, sur le fond du département :
- `cartes/plan/axes.json` : routes d'importance 1 et 2 (autoroutes, grandes liaisons), voies ferrées principales et
  à grande vitesse, cours d'eau d'importance 1 à 4, avec leurs numéros et leurs noms. Vus à toutes les échelles.
- `cartes/plan/<i>_<j>.json` : carreaux de 10 km, chargés en s'approchant : routes d'importance 3 et 4, tramway,
  petits cours d'eau nommés, plans d'eau, zones d'activité ou d'intérêt (catégorie, nature, nom, centre, surface en
  hectares, contour, commune), noms des quartiers, hameaux et lieux-dits habités (nom, centre, nature, importance).
- `cartes/plan.json` : le découpage, les nomenclatures des zones et la source.

Les tronçons voisins de même rang et de même nom sont raccordés, puis simplifiés (Douglas-Peucker) : environ 15 m pour
les axes, 4 m dans les carreaux. Les chemins s'écrivent en entiers, au vingtième d'unité du fond (environ 3,5 m), en
déplacements relatifs.
"""

from __future__ import annotations

import json
import math
import time
from collections import defaultdict
from pathlib import Path

import requests

from .config import CONFIG
from .fichiers import ecrire_texte, lire_texte

PAGE = 5000
ECHELLE = 20  # unités du fond → entiers des chemins publiés (1/20 d'unité, environ 3,5 m)
CARREAU_M = 10_000  # côté d'un carreau de plan, en mètres
TOLERANCE_AXES_M = 15
TOLERANCE_CARREAUX_M = 4
ETIQUETTE_ROUTE_M = 9_000  # un numéro de route tous les 9 km au plus
NOM_VOIE_MIN_M = 140  # une rue plus courte n'est pas nommée


# --------------------------------------------------------------------------- acquisition


def _requete(a: dict, couche: dict, debut: int) -> dict:
    x0, y0, x1, y1 = a["emprise"]
    filtre = f"BBOX(geometrie,{x0},{y0},{x1},{y1},'EPSG:2154')"
    if couche.get("filtre"):
        filtre += f" AND {couche['filtre']}"
    return {"SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature", "TYPENAMES": f"BDTOPO_V3:{couche['type']}",
            "OUTPUTFORMAT": "application/json", "SRSNAME": "EPSG:2154", "COUNT": PAGE, "STARTINDEX": debut,
            "SORTBY": "cleabs", "PROPERTYNAME": ",".join(["cleabs", *couche["champs"], "geometrie"]),
            "CQL_FILTER": filtre}


def _arrondir(coords):
    if coords and isinstance(coords[0], (int, float)):
        return [round(coords[0]), round(coords[1])]
    return [_arrondir(c) for c in coords]


def reduire(objet: dict, champs: list[str]) -> str | None:
    """Une ligne JSON par objet : identifiant, champs retenus, type et coordonnées au mètre ; rien sans géométrie."""
    g = objet.get("geometry")
    if not g or not g.get("coordinates"):
        return None
    p = objet["properties"]
    return json.dumps([p["cleabs"], {k: p.get(k) for k in champs}, g["type"], _arrondir(g["coordinates"])],
                      ensure_ascii=False, separators=(",", ":"))


def acquerir_plan(c: dict, session: requests.Session):
    """Chaque couche du contrat, page par page, réduite en lignes JSON triées (`<nom>.jsonl`)."""
    from .acquisition import EXPORT_PAGINE, ErreurAcquisition, Fichier, _get, sha256

    a = c["acquisition"]
    dossier = CONFIG.brutes / c["id"]
    dossier.mkdir(parents=True, exist_ok=True)
    fichiers = []
    for couche in a["couches"]:
        lignes, debut = [], 0
        while True:
            objets = None
            for essai in range(3):  # le service renvoie parfois une page vide ou tronquée : on la redemande
                try:
                    objets = _get(session, a["url"], params=_requete(a, couche, debut)).json().get("features")
                    break
                except ValueError:
                    time.sleep(5 * (essai + 1))
            if objets is None:
                raise ErreurAcquisition(f"{c['id']} : réponse sans objets pour {couche['type']} (page {debut})")
            lignes += [x for x in (reduire(o, couche["champs"]) for o in objets) if x]
            if len(objets) < PAGE:
                break
            debut += PAGE
        lignes.sort()
        chemin = dossier / f"{couche['nom']}.jsonl"
        ecrire_texte(chemin, "\n".join(lignes) + "\n")
        fichiers.append(Fichier(c["id"], chemin, a["url"], sha256(chemin), chemin.stat().st_size, EXPORT_PAGINE))
    return fichiers


def verifier_plan(c: dict) -> tuple[str, str]:
    """Vérification du plan, qui n'a pas de table : chaque couche du contrat acquise, en lignes JSON lisibles qui portent
    une géométrie. Une couche sans objet ressort « ambigu » (filtre du contrat ou nom de type à revoir)."""
    comptes = []
    for couche in c["acquisition"]["couches"]:
        chemin = CONFIG.brutes / c["id"] / f"{couche['nom']}.jsonl"
        if not chemin.exists():
            return "absent", f"couche {couche['nom']} non acquise"
        try:
            objets = [json.loads(x) for x in lire_texte(chemin).splitlines() if x.strip()]
        except ValueError as e:
            return "ambigu", f"couche {couche['nom']} illisible : {e}"
        if not objets or any(len(o) != 4 or not o[3] for o in objets):
            return "ambigu", f"couche {couche['nom']} vide ou sans géométrie"
        comptes.append(f"{couche['nom']} {len(objets)}")
    return "ok", "objets : " + ", ".join(comptes)


def lire_couche(source: str, nom: str) -> list[list]:
    chemin = CONFIG.brutes / source / f"{nom}.jsonl"
    if not chemin.exists():
        return []
    return [json.loads(x) for x in lire_texte(chemin).splitlines() if x.strip()]


# --------------------------------------------------------------------------- géométrie


def lignes_de(type_: str, coords) -> list[list]:
    if type_ == "LineString":
        return [coords]
    if type_ == "MultiLineString":
        return list(coords)
    if type_ == "Polygon":
        return list(coords)
    if type_ == "MultiPolygon":
        return [a for p in coords for a in p]
    return []


def raccorder(troncons: list[tuple]) -> list[tuple]:
    """Tronçons (clé, points) raccordés bout à bout quand ils partagent une extrémité et la même clé, et que le point
    commun n'en réunit pas plus de deux : une route se lit d'un seul trait, un carrefour la coupe."""
    par_cle = defaultdict(list)
    for cle, pts in troncons:
        if len(pts) >= 2:
            par_cle[cle].append([tuple(p) for p in pts])
    sortie = []
    for cle in sorted(par_cle, key=lambda k: json.dumps(k, ensure_ascii=False)):
        morceaux = par_cle[cle]
        bouts = defaultdict(list)
        for i, m in enumerate(morceaux):
            bouts[m[0]].append(i)
            bouts[m[-1]].append(i)
        faits = set()

        def suivant(bout, bouts=bouts, faits=faits):
            libres = [j for j in bouts[bout] if j not in faits]
            return libres[0] if len(bouts[bout]) == 2 and libres else None

        for i in range(len(morceaux)):
            if i in faits:
                continue
            faits.add(i)
            ligne = list(morceaux[i])
            while (j := suivant(ligne[-1])) is not None:  # prolonger par la fin
                faits.add(j)
                m = morceaux[j] if morceaux[j][0] == ligne[-1] else morceaux[j][::-1]
                ligne += m[1:]
            while (j := suivant(ligne[0])) is not None:  # puis par le début
                faits.add(j)
                m = morceaux[j] if morceaux[j][-1] == ligne[0] else morceaux[j][::-1]
                ligne = m[:-1] + ligne
            sortie.append((cle, ligne))
    return sortie


def douglas_peucker(pts: list, tol: float) -> list:
    """Simplification d'une ligne : les points à moins de `tol` de la corde sont retirés (itératif, sans récursion)."""
    if len(pts) < 3:
        return list(pts)
    garder = [False] * len(pts)
    garder[0] = garder[-1] = True
    pile = [(0, len(pts) - 1)]
    while pile:
        a, b = pile.pop()
        (xa, ya), (xb, yb) = pts[a], pts[b]
        dx, dy = xb - xa, yb - ya
        n = math.hypot(dx, dy)
        loin, k = -1.0, -1
        for i in range(a + 1, b):
            x, y = pts[i]
            d = abs(dy * (x - xa) - dx * (y - ya)) / n if n else math.hypot(x - xa, y - ya)
            if d > loin:
                loin, k = d, i
        if loin > tol and k > 0:
            garder[k] = True
            pile += [(a, k), (k, b)]
    return [p for p, g in zip(pts, garder, strict=True) if g]


def longueur(pts: list) -> float:
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:], strict=False))


def chemin(lignes: list[list], ferme: bool = False) -> str:
    """Chemin SVG en entiers relatifs ; deux points confondus après arrondi ne sont écrits qu'une fois."""
    parts, avant = [], None
    for pts in lignes:
        q = []
        for x, y in pts:
            p = (round(x), round(y))
            if not q or p != q[-1]:
                q.append(p)
        if len(q) < 2:
            continue
        x0, y0 = q[0]
        if avant is None:
            parts.append(f"M{x0} {y0}")
        else:
            parts.append(f"m{x0 - avant[0]} {y0 - avant[1]}")
        rel = [f"{b[0] - a[0]} {b[1] - a[1]}" for a, b in zip(q, q[1:], strict=False)]
        parts.append("l" + " ".join(rel))
        if ferme:
            parts.append("z")
        avant = q[0] if ferme else q[-1]
    return "".join(parts)


def _milieu(pts: list) -> tuple[float, float, float]:
    """Point au milieu d'une ligne et angle du segment qui le porte, ramené entre −90° et 90° (lisible)."""
    total = longueur(pts)
    fait = 0.0
    for a, b in zip(pts, pts[1:], strict=False):
        s = math.hypot(b[0] - a[0], b[1] - a[1])
        if fait + s >= total / 2 and s:
            k = (total / 2 - fait) / s
            angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            if angle > 90:
                angle -= 180
            elif angle < -90:
                angle += 180
            return a[0] + k * (b[0] - a[0]), a[1] + k * (b[1] - a[1]), angle
        fait += s
    return pts[0][0], pts[0][1], 0.0


def _jalons_angle(pts: list, pas: float) -> list[tuple[float, float, float]]:
    """Points espacés de `pas` le long d'une ligne, le premier à mi-pas (ou au milieu d'une ligne plus courte), avec
    l'angle lisible du segment qui les porte : un numéro de route ou un nom de rivière s'y répète."""
    total = longueur(pts)
    if total < pas:
        return [_milieu(pts)] if total > pas / 3 else []
    sortie, prochain, fait = [], pas / 2, 0.0
    for a, b in zip(pts, pts[1:], strict=False):
        s = math.hypot(b[0] - a[0], b[1] - a[1])
        while s and fait + s >= prochain:
            k = (prochain - fait) / s
            angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            angle = angle - 180 if angle > 90 else angle + 180 if angle < -90 else angle
            sortie.append((a[0] + k * (b[0] - a[0]), a[1] + k * (b[1] - a[1]), angle))
            prochain += pas
        fait += s
    return sortie


def aire_et_centre(anneau: list) -> tuple[float, float, float]:
    a = cx = cy = 0.0
    for (x1, y1), (x2, y2) in zip(anneau, anneau[1:], strict=False):
        t = x1 * y2 - x2 * y1
        a, cx, cy = a + t, cx + (x1 + x2) * t, cy + (y1 + y2) * t
    if not a:
        return 0.0, anneau[0][0], anneau[0][1]
    return abs(a) / 2, cx / (3 * a), cy / (3 * a)


# --------------------------------------------------------------------------- publication


def _projeter(cadre: dict):
    x0, y1, e = cadre["x0"], cadre["y1"], cadre["echelle"]
    return lambda p: ((p[0] - x0) * e * ECHELLE, (y1 - p[1]) * e * ECHELLE)


def _decouper(pts: list, cote: float) -> list[tuple[tuple[int, int], list]]:
    """Une ligne coupée par carreau : chaque segment va au carreau de son milieu ; les morceaux se suivent sans jour."""
    sortie, courant, morceau = [], None, []
    for a, b in zip(pts, pts[1:], strict=False):
        k = (int(((a[0] + b[0]) / 2) // cote), int(((a[1] + b[1]) / 2) // cote))
        if k != courant:
            if morceau:
                sortie.append((courant, morceau))
            courant, morceau = k, [a]
        morceau.append(b)
    if morceau:
        sortie.append((courant, morceau))
    return sortie


def _dans(pts: list, largeur: float, hauteur: float) -> bool:
    return any(-largeur * 0.05 <= x <= largeur * 1.05 and -hauteur * 0.05 <= y <= hauteur * 1.05 for x, y in pts)


def construire(cadre: dict, largeur: float, source: str = "S356") -> dict | None:
    """Axes du département, carreaux et index du plan, sur le fond (coordonnées en vingtièmes d'unité)."""
    routes = lire_couche(source, "routes")
    if not routes:
        return None
    vers = _projeter(cadre)
    unite_m = 1 / cadre["echelle"]  # mètres par unité du fond
    m = ECHELLE / unite_m  # entiers publiés par mètre
    L, H = largeur * ECHELLE, cadre["hauteur"] * ECHELLE
    cote = CARREAU_M * m
    tol_axes, tol_car = TOLERANCE_AXES_M * m, TOLERANCE_CARREAUX_M * m

    axes = {"routes": {"1": [], "2": []}, "fer": [], "lgv": [], "eau": [], "numeros": [], "rivieres": []}
    carreaux: dict = defaultdict(lambda: {"routes": {"3": [], "4": []}, "tram": [], "eau": [], "plans": [],
                                          "zones": [], "noms": [], "lieux": []})

    # Routes : raccordées par rang et par numéro (axes) ou par nom de voie (rues).
    troncons, vus = [], set()
    for _, p, t, co in routes:
        rang = p.get("importance")
        if rang not in ("1", "2", "3", "4"):
            continue
        cle = (rang, p.get("cpx_numero") or "") if rang in ("1", "2") else (rang, p.get("nom_voie_ban_gauche") or "")
        for ligne in lignes_de(t, co):
            troncons.append((cle, [vers(x) for x in ligne]))
    for (rang, nom), pts in raccorder(troncons):
        if not _dans(pts, L, H):
            continue
        if rang in ("1", "2"):
            s = douglas_peucker(pts, tol_axes)
            axes["routes"][rang].append(s)
            if nom:
                for x, y, _ in _jalons_angle(pts, ETIQUETTE_ROUTE_M * m):
                    # Un numéro par route et par maille de 9 km : les deux chaussées d'une autoroute n'en font qu'un.
                    maille = (nom, int(x // (ETIQUETTE_ROUTE_M * m)), int(y // (ETIQUETTE_ROUTE_M * m)))
                    if maille not in vus and 0 <= x <= L and 0 <= y <= H:
                        vus.add(maille)
                        axes["numeros"].append([nom, round(x), round(y), int(rang)])
        else:
            s = douglas_peucker(pts, tol_car)
            for k, morceau in _decouper(s, cote):
                carreaux[k]["routes"][rang].append(morceau)
            if nom and longueur(pts) > NOM_VOIE_MIN_M * m:
                x, y, a = _milieu(pts)
                carreaux[(int(x // cote), int(y // cote))]["noms"].append([nom, round(x), round(y), round(a), int(rang)])

    # Voies ferrées : principales et à grande vitesse sur les axes, tramway dans les carreaux.
    fer = []
    for _, p, t, co in lire_couche(source, "fer"):
        for ligne in lignes_de(t, co):
            fer.append((p.get("nature") or "", [vers(x) for x in ligne]))
    for nature, pts in raccorder(fer):
        if not _dans(pts, L, H):
            continue
        if nature == "Tramway":
            for k, morceau in _decouper(douglas_peucker(pts, tol_car), cote):
                carreaux[k]["tram"].append(morceau)
        else:
            axes["lgv" if nature == "LGV" else "fer"].append(douglas_peucker(pts, tol_axes))

    # Cours d'eau, raccordés par nom : les grands sur les axes, nommés tous les 15 km ; les petits nommés dans les
    # carreaux, une fois par carreau.
    cours = []
    for _, p, t, co in lire_couche(source, "cours"):
        grand = (p.get("importance") or "6") <= "4"
        if not grand and not p.get("toponyme"):
            continue
        for ligne in lignes_de(t, co):
            cours.append(((grand, p.get("toponyme") or ""), [vers(x) for x in ligne]))
    grands = defaultdict(list)
    for (grand, nom), pts in raccorder(cours):
        if not _dans(pts, L, H):
            continue
        if grand:
            s = douglas_peucker(pts, tol_axes)
            axes["eau"].append(s)
            grands[nom].append(s)
        else:
            s = douglas_peucker(pts, tol_car)
            for k, morceau in _decouper(s, cote):
                carreaux[k]["eau"].append(morceau)
                if longueur(morceau) > 600 * m:
                    x, y, a = _milieu(morceau)
                    carreaux[k]["noms"].append([nom, round(x), round(y), round(a), 0])

    # Un grand cours d'eau est souvent publié en plusieurs bras : son nom se pose le long de ses morceaux assez longs,
    # ou au milieu du plus long.
    for nom, morceaux in grands.items():
        if not nom:
            continue
        poses = [j for s in morceaux for j in _jalons_angle(s, 15_000 * m) if 0 <= j[0] <= L and 0 <= j[1] <= H]
        if not poses:
            x, y, a = _milieu(max(morceaux, key=longueur))
            poses = [(x, y, a)] if 0 <= x <= L and 0 <= y <= H and sum(map(longueur, morceaux)) > 2000 * m else []
        axes["rivieres"] += [[nom, round(x), round(y), round(a)] for x, y, a in poses]

    # Plans d'eau et zones d'activité ou d'intérêt : surfaces, dans le carreau de leur centre.
    for _, p, t, co in lire_couche(source, "plans"):
        anneaux = [[vers(x) for x in a] for a in lignes_de(t, co)]
        if not anneaux or not _dans(anneaux[0], L, H):
            continue
        aire, cx, cy = aire_et_centre(anneaux[0])
        if aire / (m * m) < 5000:  # un plan d'eau de moins d'un demi-hectare ne se voit pas
            continue
        k = (int(cx // cote), int(cy // cote))
        carreaux[k]["plans"].append([chemin([douglas_peucker(a, tol_car) for a in anneaux], True),
                                     p.get("toponyme") or "", round(cx), round(cy), round(aire / (m * m) / 10000, 1)])
    categories, natures = [], []
    for ident, p, t, co in lire_couche(source, "zones"):
        anneaux = [[vers(x) for x in a] for a in lignes_de(t, co)]
        if not anneaux or not _dans(anneaux[0], L, H):
            continue
        aire, cx, cy = aire_et_centre(anneaux[0])
        cat, nat = p.get("categorie") or "", p.get("nature") or ""
        if cat not in categories:
            categories.append(cat)
        if nat not in natures:
            natures.append(nat)
        k = (int(cx // cote), int(cy // cote))
        carreaux[k]["zones"].append([ident, categories.index(cat), natures.index(nat), p.get("toponyme") or "",
                                     round(cx), round(cy), round(aire / (m * m) / 10000, 2),
                                     chemin([douglas_peucker(a, tol_car) for a in anneaux], True),
                                     (p.get("insee_commune") or "")[:5] or None])
    # Noms des quartiers, hameaux et lieux-dits habités : un point au centre de la plus grande surface, avec sa nature
    # et son importance (1 à 6, la plus grande d'abord) ; le site les pose selon l'échelle.
    habitats = []
    for _, p, t, co in lire_couche(source, "habitat"):
        nom = p.get("toponyme")
        anneaux = [[vers(x) for x in a] for a in lignes_de(t, co)]
        if not nom or not anneaux:
            continue
        aire, cx, cy = max((aire_et_centre(a) for a in anneaux), key=lambda x: x[0])
        if not (0 <= cx <= L and 0 <= cy <= H):
            continue
        nature = p.get("nature") or ""
        if nature not in habitats:
            habitats.append(nature)
        importance = int(p["importance"]) if str(p.get("importance") or "").isdigit() else 6
        carreaux[(int(cx // cote), int(cy // cote))]["lieux"].append([nom, round(cx), round(cy), habitats.index(nature),
                                                                      importance])
    hab_tri = sorted(habitats)
    for c in carreaux.values():
        c["lieux"] = sorted([[x[0], x[1], x[2], hab_tri.index(habitats[x[3]]), x[4]] for x in c["lieux"]],
                            key=lambda x: (x[4], x[0], x[1], x[2]))

    # Nomenclatures triées : l'ordre de lecture des fichiers ne change pas les indices publiés (H1).
    cat_tri, nat_tri = sorted(categories), sorted(natures)
    for c in carreaux.values():
        c["zones"] = sorted([[z[0], cat_tri.index(categories[z[1]]), nat_tri.index(natures[z[2]]), *z[3:]]
                             for z in c["zones"]])

    sortie_axes = {"routes": {r: chemin(v) for r, v in axes["routes"].items()}, "fer": chemin(axes["fer"]),
                   "lgv": chemin(axes["lgv"]), "eau": chemin(axes["eau"]),
                   "numeros": sorted(axes["numeros"]), "rivieres": sorted(axes["rivieres"])}
    sortie_carreaux = {}
    for (i, j), c in sorted(carreaux.items()):
        sortie_carreaux[f"{i}_{j}"] = {"routes": {r: chemin(v) for r, v in c["routes"].items()},
                                       "tram": chemin(c["tram"]), "eau": chemin(c["eau"]),
                                       "plans": sorted(c["plans"], key=lambda x: (x[2], x[3])),
                                       "zones": [z[1:] for z in c["zones"]], "noms": sorted(c["noms"]),
                                       "lieux": c["lieux"]}
    index = {"echelle": 1 / ECHELLE, "carreau": round(cote / ECHELLE, 4), "carreaux": sorted(sortie_carreaux),
             "categories": cat_tri, "natures": nat_tri, "habitats": hab_tri}
    return {"axes": sortie_axes, "carreaux": sortie_carreaux, "index": index}


def publier_plan(sortie: Path, cadre: dict, largeur: float, sources: dict, ecrire) -> dict | None:
    """`cartes/plan.json`, `cartes/plan/axes.json` et un fichier par carreau ; rien si la source n'est pas chargée."""
    x = construire(cadre, largeur)
    if not x:
        return None
    s = sources.get("S356", {})
    index = x["index"] | {"source": "S356", "producteur": s.get("producteur"), "nom": s.get("nom")}
    ecrire(sortie / "cartes" / "plan" / "axes.json", x["axes"])
    for cle, c in x["carreaux"].items():
        ecrire(sortie / "cartes" / "plan" / f"{cle}.json", c)
    ecrire(sortie / "cartes" / "plan.json", index)
    return index
