"""Lieux clés de la carte : monuments historiques (base Mérimée, S331) et musées de France (base Muséofile, S332).

Décision de T du 15 novembre : chaque lieu est placé à sa vraie position, jamais au centre de sa commune. Un lieu dont
les coordonnées manquent, ou tombent hors de sa commune déclarée, n'est pas placé : il reste compté, avec sa raison.
Le contrôle se fait sur les contours des communes actuelles (S002, généralisés à 100 m) : un point en bordure peut
tomber chez la voisine, d'où une tolérance de quelques centaines de mètres.

Le type d'édifice choisit la maquette dessinée sur la carte ; il est tiré de la dénomination de la notice, sans rien
inventer. Aucun classement (RG20) : les lieux sont rangés par commune, puis par nom. Rien de personnel n'est lu : les
personnes liées à l'édifice ne sont pas chargées (contrat S331).
"""

from __future__ import annotations

import json
import math
import re
import unicodedata

from .cartographie import anneaux, lambert93
from .chargement import existe

TOLERANCE_M = 300  # contours généralisés à 100 m : marge pour un point posé en bordure de commune

# Type de maquette selon la dénomination de l'édifice (premier motif trouvé, dans cet ordre).
TYPES = [
    ("musee", r"mus[ée]e"),
    ("hopital", r"h[ôo]pital|hospice|h[ôo]tel-dieu|maladrerie|l[ée]proserie"),
    ("abbaye", r"abbaye|couvent|prieur[ée]|chartreuse|monast[èe]re|[ée]tablissement conventuel|commanderie"),
    ("eglise", r"[ée]glise|chapelle|cath[ée]drale|basilique|collégiale|collegiale|oratoire|temple|synagogue"),
    ("chateau", r"ch[âa]teau|manoir|maison forte|logis seigneurial|castel"),  # avant « fort » : un château fort
    ("fort", r"\bfort\b|[ée]difice fortifi[ée]|enceinte|rempart|\btour\b|donjon|citadelle"),
    ("porte", r"porte de ville|\bporte\b|\barc\b"),
    ("pont", r"\bpont\b|aqueduc|viaduc|lavoir|moulin|fontaine|puits"),
    ("halle", r"halle|march[ée] couvert|cellier|grange|\bferme\b|forge|usine|\bgare\b"),
    ("prehistoire", r"menhir|dolmen|tumulus|pierre lev[ée]e|polissoir"),
    ("site", r"site arch[ée]ologique|\bcamp\b|oppidum|\bvilla\b|th[ée][âa]tre antique|ruines|vestiges"),
    ("croix", r"croix|calvaire|borne|monument|ob[ée]lisque|statue|stèle|st[èe]le"),
    ("palais", r"palais|h[ôo]tel de ville|mairie|beffroi"),
    ("demeure", r"h[ôo]tel|maison|immeuble|demeure|pavillon|villa|maisons"),
]
MOTIFS = [(t, re.compile(m)) for t, m in TYPES]
LIBELLES_TYPES = {"musee": "Musée", "hopital": "Hôpital, hospice", "abbaye": "Abbaye, couvent, prieuré",
                  "eglise": "Église, chapelle", "fort": "Fortification", "chateau": "Château, manoir",
                  "porte": "Porte, arc", "pont": "Pont, moulin, fontaine", "halle": "Halle, bâtiment agricole ou "
                  "industriel", "prehistoire": "Mégalithe", "site": "Site archéologique", "croix": "Croix, monument",
                  "palais": "Palais, hôtel de ville", "demeure": "Maison, hôtel, immeuble"}


def type_lieu(denomination: str | None, appellation: str | None = None) -> str:
    """Maquette à dessiner : d'après la dénomination de l'édifice, sinon d'après son appellation ; « demeure » par
    défaut (bâtiment simple), jamais un type plus prestigieux que ce que dit la notice."""
    for texte in (denomination, appellation):
        bas = (texte or "").split(";")[0].strip().lower()
        if not bas:
            continue
        for t, m in MOTIFS:
            if m.search(bas):
                return t
    return "demeure"


def protection(typologie: str | None) -> tuple[int, str]:
    """Niveau de protection lu dans la typologie de la notice : 2 classé, 1 classé en partie, 0 inscrit, -1 inconnu."""
    t = (typologie or "").lower()
    morceaux = [m.strip() for m in t.split(";") if m.strip()]
    if "classé mh" in morceaux:
        return 2, "Classé monument historique"
    if any(m.startswith("classé mh") for m in morceaux):
        return 1, "Classé monument historique en partie"
    if any(m.startswith("inscrit mh") for m in morceaux):
        return 0, ("Inscrit monument historique" if "inscrit mh" in morceaux
                   else "Inscrit monument historique en partie")
    return -1, "Protection non précisée"


def coordonnees(texte: str | None) -> tuple[float, float] | None:
    """« 47.02, 4.83 » (latitude, longitude) en (longitude, latitude) ; None si absentes ou invraisemblables."""
    if not texte:
        return None
    morceaux = [m.strip() for m in str(texte).replace(";", ",").split(",")]
    if len(morceaux) != 2:
        return None
    try:
        lat, lon = float(morceaux[0]), float(morceaux[1])
    except ValueError:
        return None
    if not (41 <= lat <= 52 and -6 <= lon <= 10):  # hors de la France métropolitaine : coordonnées inversées ou fausses
        return None
    return lon, lat


def _plat(texte: str) -> str:
    t = unicodedata.normalize("NFD", texte or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t.replace("saint", "st")).strip()


def _dans(px: float, py: float, anneau: list[tuple[float, float]]) -> bool:
    dedans = False
    for (xa, ya), (xb, yb) in zip(anneau, anneau[1:], strict=False):
        if (ya > py) != (yb > py) and px < (xb - xa) * (py - ya) / (yb - ya) + xa:
            dedans = not dedans
    return dedans


def _distance(px: float, py: float, anneau: list[tuple[float, float]]) -> float:
    meilleure = math.inf
    for (xa, ya), (xb, yb) in zip(anneau, anneau[1:], strict=False):
        dx, dy = xb - xa, yb - ya
        u = max(0.0, min(1.0, ((px - xa) * dx + (py - ya) * dy) / (dx * dx + dy * dy))) if dx or dy else 0.0
        meilleure = min(meilleure, math.hypot(px - xa - u * dx, py - ya - u * dy))
    return meilleure


class Communes:
    """Contours des communes actuelles, en Lambert-93 : quelle commune contient un point, à quelle distance d'une autre."""

    def __init__(self, contours: dict[str, dict]):
        self.anneaux = {c: [[lambert93(*p[:2]) for p in a] for a in anneaux(g)] for c, g in contours.items()}
        self.boites = {c: (min(p[0] for a in rs for p in a), min(p[1] for a in rs for p in a),
                           max(p[0] for a in rs for p in a), max(p[1] for a in rs for p in a))
                       for c, rs in self.anneaux.items()}

    def contenant(self, x: float, y: float) -> str | None:
        for c, (x0, y0, x1, y1) in self.boites.items():
            # Règle pair-impair sur tous les anneaux : une enclave n'appartient pas à la commune qui l'entoure.
            if x0 <= x <= x1 and y0 <= y <= y1 and sum(_dans(x, y, a) for a in self.anneaux[c]) % 2:
                return c
        return None

    def distance(self, code: str, x: float, y: float) -> float:
        if code not in self.anneaux:
            return math.inf
        if sum(_dans(x, y, a) for a in self.anneaux[code]) % 2:
            return 0.0
        return min(_distance(x, y, a) for a in self.anneaux[code])


def _placer(communes: Communes, noms: dict[str, str], codes: list[str], villes: list[str],
            lonlat: tuple[float, float] | None) -> tuple[str | None, str]:
    """(commune retenue, raison). Le point doit tomber dans une commune que la notice déclare, par son code ou par son
    nom : deux champs indépendants qui s'accordent, jamais une supposition. Les codes du fichier sont parfois faux
    (un code postal, un code voisin) alors que le nom et les coordonnées concordent ; à l'inverse, un point éloigné de
    toutes les communes déclarées n'est pas placé."""
    if lonlat is None:
        return None, "sans_coordonnees"
    x, y = lambert93(*lonlat)
    trouvee = communes.contenant(x, y)
    if trouvee and (trouvee in codes or _plat(noms.get(trouvee, "")) in {_plat(v) for v in villes if v}):
        return trouvee, "place"
    for code in codes:
        if communes.distance(code, x, y) <= TOLERANCE_M:
            return code, "place"
    return None, ("hors_commune" if trouvee or codes else "hors_departement")


def lieux(con, departement: str, transformation: dict) -> dict:
    """Lieux clés du département, placés sur le fond de carte, et bilan de ce qui n'a pas pu l'être.

    Renvoie {"lieux": [...], "bilan": {...}, "par_commune": {code: [lieux]}, "non_places": {code: n}} : un lieu non
    placé reste compté dans sa commune déclarée, quand elle est connue. Tout est vide sans les sources."""
    sortie: dict = {"lieux": [], "bilan": {}, "par_commune": {}, "non_places": {}}
    if not existe(con, "brut_S002") or not (existe(con, "brut_S331") or existe(con, "brut_S332")):
        return sortie
    contours = {c: json.loads(g) for c, g in con.execute("SELECT code, geometrie FROM brut_S002").fetchall()}
    communes = Communes(contours)
    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
    noms = dict(con.execute("SELECT code, nom FROM ref_communes WHERE departement = ?", [departement]).fetchall())
    bilan = {"monuments": 0, "musees": 0, "places": 0, "sans_coordonnees": 0, "hors_commune": 0,
             "hors_departement": 0}

    def projeter(lonlat: tuple[float, float]) -> tuple[float, float]:
        x, y = lambert93(*lonlat)
        t = transformation
        return round((x - t["x0"]) * t["echelle"], 1), round((t["y1"] - y) * t["echelle"], 1)

    def ajouter(ident, nom, typ, niveau, libelle_protection, siecle, codes, villes, lonlat, source, maj) -> None:
        code, raison = _placer(communes, noms, codes, villes, lonlat)
        if code and code not in noms:
            code, raison = None, "hors_departement"
        bilan[raison if raison != "place" else "places"] += 1
        if not code:
            declaree = next((c for c in codes if c in noms), None)
            if declaree:
                sortie["non_places"][declaree] = sortie["non_places"].get(declaree, 0) + 1
            return
        x, y = projeter(lonlat)
        sortie["lieux"].append({"id": ident, "n": nom, "type": typ, "p": niveau, "pl": libelle_protection,
                                "s": siecle, "c": code, "x": x, "y": y, "src": source, "maj": maj or None})

    if existe(con, "brut_S331"):
        for ref, titre, denom, typo, code, villes, coord, siecle, maj in con.execute(
            "SELECT Reference, Titre_editorial_de_la_notice, Denomination_de_l_edifice, Typologie_de_la_protection, "
            "COG_Insee_lors_de_la_protection, Commune_forme_editoriale, coordonnees_au_format_WGS84, "
            "Format_abrege_du_siecle_de_construction, Date_de_la_derniere_mise_a_jour FROM brut_S331 "
            "WHERE Departement_format_numerique = ? ORDER BY Reference", [departement]
        ).fetchall():
            bilan["monuments"] += 1
            # Code officiel à la date de la protection, ramené au millésime courant (fusions de communes).
            codes = [passage.get(c.strip(), c.strip()) for c in (code or "").split(";") if c.strip()]
            niveau, libelle = protection(typo)
            ajouter(ref, (titre or denom or ref).strip(), type_lieu(denom, titre), niveau, libelle,
                    (siecle or "").replace(";", ", ") or None, codes, (villes or "").split(";"), coordonnees(coord),
                    "S331", maj)
    if existe(con, "brut_S332"):
        nom_dep = con.execute("SELECT nom FROM ref_departements WHERE code = ?", [departement]).fetchone()
        for ident, nom, ville, coord, maj in con.execute(
            "SELECT Identifiant, Nom_officiel, Ville, Coordonnees, Date_de_mise_a_jour FROM brut_S332 WHERE Departement = ? "
            "ORDER BY Identifiant", [nom_dep[0] if nom_dep else ""]
        ).fetchall():
            bilan["musees"] += 1
            # Aucun code officiel au fichier : la commune est celle des coordonnées, si son nom est celui de la ville.
            nom = (nom or ident).strip()
            ajouter(ident, nom[:1].upper() + nom[1:], "musee", -2, "Musée de France", None, [], [ville],
                    coordonnees(coord), "S332", maj)
    sortie["lieux"].sort(key=lambda x: (x["c"], _plat(x["n"]), x["id"]))
    for x in sortie["lieux"]:
        sortie["par_commune"].setdefault(x["c"], []).append(x)
    sortie["bilan"] = bilan
    return sortie


def synthese(liste: list[dict], non_places: int = 0) -> dict:
    """Comptes d'un territoire : monuments classés (en tout ou partie), inscrits, musées de France, lieux non placés.
    Un compte, jamais un rang : le patrimoine ne se compare pas entre communes (RG20)."""
    return {"classes": sum(1 for x in liste if x["p"] in (1, 2)), "inscrits": sum(1 for x in liste if x["p"] == 0),
            "autres": sum(1 for x in liste if x["p"] == -1), "musees": sum(1 for x in liste if x["src"] == "S332"),
            "non_places": non_places}


def lien_notice(lieu: dict) -> str:
    """Notice du lieu sur la Plateforme ouverte du patrimoine (POP), chez le producteur."""
    base = "merimee" if lieu["src"] == "S331" else "museo"
    return f"https://pop.culture.gouv.fr/notice/{base}/{lieu['id']}"
