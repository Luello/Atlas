"""Calques géographiques de la carte (demande de T du 17 novembre) : comprendre d'un coup d'œil si un territoire est
rural ou urbain, son relief, et, au sein des villes, où vivent les habitants.

- Relief : estompage de l'IGN (BD ALTI au pas de 25 m), image d'ombres du service d'images de la Géoplateforme.
- Occupation du sol : CORINE Land Cover 2018, regroupée en quatre familles de la nomenclature (niveau 1, eau et zones
  humides réunies) ; chaque pixel prend la famille de la couleur de légende la plus proche.
- Habitants au carreau de 200 m : fichier carroyé de l'INSEE (Filosofi 2019), carreaux de la grille européenne
  (EPSG:3035) reprojetés en Lambert-93 et tracés en vecteurs, aux couleurs du système de design.

Images et carreaux sont servis par le site : aucun appel à un service tiers depuis le navigateur (RG31). Les images
sont posées sur le fond par leur emprise en Lambert-93, lue dans l'adresse du contrat."""

from __future__ import annotations

import csv
import math
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import requests

from .cartographie import SEQUENTIELLE, laea_inverse, lambert93
from .config import CONFIG
from .raster import ErreurPng, ecrire_png, entete_png, lire_png

# --------------------------------------------------------------------------- occupation du sol (CORINE Land Cover)

# Couleurs de la légende officielle de CORINE Land Cover (Agence européenne pour l'environnement), par code de niveau 3,
# telles que le service d'images les dessine.
LEGENDE_CLC = {
    "111": (230, 0, 77), "112": (255, 0, 0), "121": (204, 77, 242), "122": (204, 0, 0), "123": (230, 204, 204),
    "124": (230, 204, 230), "131": (166, 0, 204), "132": (166, 77, 0), "133": (255, 77, 255), "141": (255, 166, 255),
    "142": (255, 230, 255), "211": (255, 255, 168), "212": (255, 255, 0), "213": (230, 230, 0), "221": (230, 128, 0),
    "222": (242, 166, 77), "223": (230, 166, 0), "231": (230, 230, 77), "241": (255, 230, 166), "242": (255, 230, 77),
    "243": (230, 204, 77), "244": (242, 204, 166), "311": (128, 255, 0), "312": (0, 166, 0), "313": (77, 255, 0),
    "321": (204, 242, 77), "322": (166, 255, 128), "323": (166, 230, 77), "324": (166, 242, 0), "331": (230, 230, 230),
    "332": (204, 204, 204), "333": (204, 255, 204), "334": (0, 0, 0), "335": (166, 230, 204), "411": (166, 166, 255),
    "412": (77, 77, 255), "421": (204, 204, 255), "422": (230, 230, 255), "423": (166, 166, 230), "511": (0, 204, 242),
    "512": (128, 242, 230), "521": (0, 255, 166), "522": (166, 255, 230), "523": (230, 242, 255),
}
# Familles du niveau 1 de la nomenclature ; zones humides (4) et surfaces en eau (5) réunies. Couleurs catégorielles du
# système de design « Atlas » (`--donnees-cat-*`), cuites dans l'image : une image ne lit pas les variables CSS.
FAMILLES_SOL = [
    {"code": "1", "libelle": "Territoires artificialisés", "couleur": (122, 78, 126), "jeton": "--donnees-cat-4"},
    {"code": "2", "libelle": "Territoires agricoles", "couleur": (201, 150, 46), "jeton": "--donnees-cat-2"},
    {"code": "3", "libelle": "Forêts et milieux semi-naturels", "couleur": (91, 127, 90), "jeton": "--donnees-cat-3"},
    {"code": "45", "libelle": "Zones humides et surfaces en eau", "couleur": (47, 93, 140), "jeton": "--donnees-cat-1"},
]


def famille_clc(code: str) -> int:
    return next(i for i, f in enumerate(FAMILLES_SOL) if code[0] in f["code"])


def classer_occupation(png: bytes) -> tuple[int, int, list[bytearray], dict[int, int]]:
    """Image du service → image RVBA aux couleurs des familles, et nombre de pixels par famille. Un pixel transparent
    (hors couverture) le reste ; un pixel lissé au bord de deux zones prend la famille de la couleur la plus proche."""
    largeur, hauteur, canaux, lignes = lire_png(png)
    legende = [(rgb, famille_clc(code)) for code, rgb in LEGENDE_CLC.items()]
    memo: dict[bytes, int] = {}
    sortie, comptes = [], dict.fromkeys(range(len(FAMILLES_SOL)), 0)
    couleurs = [bytes(f["couleur"]) + b"\xff" for f in FAMILLES_SOL]
    for ligne in lignes:
        dest = bytearray(largeur * 4)
        for x in range(largeur):
            px = bytes(ligne[x * canaux:(x + 1) * canaux])
            if canaux == 4 and px[3] < 128:
                continue
            k = memo.get(px)
            if k is None:
                r, v, b = px[0], px[1], px[2]
                k = memo[px] = min(legende, key=lambda x: (x[0][0] - r) ** 2 + (x[0][1] - v) ** 2 + (x[0][2] - b) ** 2)[1]
            dest[x * 4:x * 4 + 4] = couleurs[k]
            comptes[k] += 1
        sortie.append(dest)
    return largeur, hauteur, sortie, comptes


PAS_OMBRE = 4  # 64 niveaux d'ombre : l'œil n'en distingue pas davantage, l'image pèse deux fois moins


def ombres(png: bytes) -> tuple[int, int, list[bytes]]:
    """Estompage du service (noir, l'ombre dans la transparence) → un seul canal gris, blanc sans ombre : posé en
    multiplication, il assombrit le fond exactement comme le noir transparent (fond × (1 − ombre))."""
    largeur, hauteur, canaux, lignes = lire_png(png)
    if canaux not in (2, 4):
        raise ValueError("l'estompage attendu porte l'ombre dans sa transparence")
    table = bytes(255 - (a // PAS_OMBRE) * PAS_OMBRE for a in range(256))
    return largeur, hauteur, [bytes(ligne[canaux - 1::canaux]).translate(table) for ligne in lignes]


def emprise(url: str) -> tuple[float, float, float, float]:
    """Emprise (x min, y min, x max, y max) en Lambert-93 d'une demande d'image WMS 1.3.0 en EPSG:2154."""
    q = {k.upper(): v[0] for k, v in parse_qs(urlsplit(url).query).items()}
    if q.get("CRS") != "EPSG:2154":
        raise ValueError(f"image demandée en {q.get('CRS')}, pas en Lambert-93 (EPSG:2154)")
    x0, y0, x1, y1 = (float(v) for v in q["BBOX"].split(","))
    return x0, y0, x1, y1


# Bandes que chaque image doit porter : l'ombre de l'estompage est dans sa transparence, l'occupation du sol en couleurs.
BANDES = {"S349": ((2, 4), "une transparence"), "S350": ((3, 4), "des couleurs")}


def verifier_image(sid: str, chemin: Path) -> tuple[str, str]:
    """Vérification d'une image de calque, qui n'a pas de table : un PNG lisible, avec les bandes attendues. Ses
    dimensions importent peu : le service d'images couvre toujours toute l'emprise demandée. Une erreur du service
    (texte au lieu d'image) ressort « ambigu »."""
    if not chemin.exists():
        return "absent", "fichier non acquis"
    try:
        largeur, hauteur, canaux = entete_png(chemin.read_bytes()[:29])
    except ErreurPng as e:
        return "ambigu", f"image illisible : {e}"
    attendus, quoi = BANDES.get(sid, ((1, 2, 3, 4), "des pixels"))
    if canaux not in attendus:
        return "ambigu", f"image à {canaux} bande(s) : il en faut avec {quoi}"
    return "ok", f"image de {largeur} × {hauteur} pixels, {canaux} bandes"


# --------------------------------------------------------------------------- habitants au carreau de 200 m (INSEE)

COLONNES_CARREAUX = ["idcar_200m", "i_est_200", "lcog_geo", "ind", "men"]
SEUILS_CARREAUX = [10, 50, 150, 400]  # habitants par carreau de 4 ha ; seuils de lecture, à valider par T


def dans_departement(lcog_geo: str, departement: str) -> bool:
    """« lcog_geo » met bout à bout les codes des communes que le carreau touche (« 2123121054 »)."""
    return any(lcog_geo[i:i + 5].startswith(departement) for i in range(0, len(lcog_geo), 5))


def reduire_carreaux(lecteur, departement: str) -> list[list[str]]:
    """Carreaux du département, colonnes utiles seulement (aucune n'est personnelle : des agrégats d'au moins un
    ménage, approchés par l'INSEE sous 11 ménages)."""
    return [[r[c] for c in COLONNES_CARREAUX] for r in lecteur if dans_departement(r["lcog_geo"] or "", departement)]


def _extraire_7z(archive: Path, dossier: Path) -> None:
    """L'INSEE livre le fichier dans une archive 7z ; `tar` de Windows (bsdtar, libarchive) la lit."""
    tar = shutil.which("bsdtar") or (Path(r"C:\Windows\System32\tar.exe") if Path(r"C:\Windows\System32\tar.exe")
                                     .exists() else None) or shutil.which("tar")
    if not tar:
        raise RuntimeError("aucun outil pour lire l'archive 7z de l'INSEE (bsdtar ou tar de Windows)")
    subprocess.run([str(tar), "-xf", str(archive), "-C", str(dossier)], check=True, capture_output=True)


def acquerir_carreaux(c: dict, session: requests.Session):
    """Archive nationale téléchargée, fichier des carreaux extrait, réduit au département ; l'archive et le fichier
    national (465 Mo) ne sont pas gardés."""
    from .acquisition import ErreurAcquisition, Fichier, sha256, telecharger

    a = c["acquisition"]
    dossier = CONFIG.brutes / c["id"]
    dossier.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dossier) as tmp:
        tmp = Path(tmp)
        archive = tmp / Path(urlsplit(a["url"]).path).name
        telecharger(session, a["url"], archive)
        with zipfile.ZipFile(archive) as z:
            for nom in z.namelist():
                z.extract(nom, tmp / "zip")
        for sept in (tmp / "zip").rglob("*.7z"):
            _extraire_7z(sept, tmp / "zip")
        # Un fichier pour la métropole, un par département d'outre-mer couvert : tous lus, le département filtre.
        csvs = sorted(p for p in (tmp / "zip").rglob("*.csv") if "200m" in p.name)
        if not csvs:
            raise ErreurAcquisition(f"{c['id']} : aucun fichier de carreaux de 200 m dans l'archive")
        lignes = []
        for chemin_csv in csvs:
            with open(chemin_csv, encoding="utf-8", newline="") as f:
                lignes += reduire_carreaux(csv.DictReader(f), a["departement"])
        lignes.sort()
    chemin = dossier / f"carreaux_200m_{a['departement']}.csv"
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([COLONNES_CARREAUX, *lignes])
    return [Fichier(c["id"], chemin, a["url"], sha256(chemin), chemin.stat().st_size,
                    f"Carreaux de 200 m du département : {len(lignes)} lignes")]


def coin_carreau(ident: str) -> tuple[int, int]:
    """« CRS3035RES200mN2685000E3901400 » → (x, y) du coin sud-ouest en EPSG:3035."""
    n, e = ident.split("N")[-1].split("E")
    return int(e), int(n)


def calque_carreaux(con, cadre: dict) -> dict | None:
    """Carreaux tracés sur le fond : un chemin par classe d'habitants, coordonnées entières en dixièmes d'unité du
    fond (environ 5 m). Chaque coin est reprojeté (EPSG:3035 → Lambert-93) et arrondi une fois : deux carreaux voisins
    partagent exactement leurs coins, sans jour entre eux ; les côtés s'écrivent en déplacements relatifs."""
    from .chargement import existe  # import tardif : le chargement importe l'acquisition, qui importe ce module

    if not existe(con, "brut_S351"):
        return None
    x0, y1, ech = cadre["x0"], cadre["y1"], cadre["echelle"]

    def point(x: float, y: float) -> tuple[int, int]:
        lx, ly = lambert93(*laea_inverse(x, y))
        return round((lx - x0) * ech * 10), round((y1 - ly) * ech * 10)

    memo: dict[tuple[int, int], tuple[int, int]] = {}

    def coin(x: int, y: int) -> tuple[int, int]:
        if (x, y) not in memo:
            memo[x, y] = point(x, y)
        return memo[x, y]

    classes: list[list[str]] = [[] for _ in range(len(SEUILS_CARREAUX) + 1)]
    approches = total = 0
    for ident, ind, estime in con.execute(
            "SELECT idcar_200m, CAST(ind AS DOUBLE), CAST(i_est_200 AS VARCHAR) FROM brut_S351 "
            "WHERE ind IS NOT NULL ORDER BY idcar_200m").fetchall():
        x, y = coin_carreau(ident)
        a, b, c, d = coin(x, y), coin(x + 200, y), coin(x + 200, y + 200), coin(x, y + 200)
        k = sum(ind >= s for s in SEUILS_CARREAUX)
        classes[k].append(f"M{a[0]} {a[1]}l{b[0] - a[0]} {b[1] - a[1]} {c[0] - b[0]} {c[1] - b[1]} "
                          f"{d[0] - c[0]} {d[1] - c[1]}z")
        total += 1
        approches += estime == "1"
    bornes = [1, *SEUILS_CARREAUX]
    libelles = [f"{bornes[i]} à {bornes[i + 1] - 1}" for i in range(len(SEUILS_CARREAUX))] + [
        f"{SEUILS_CARREAUX[-1]} ou plus"]
    return {"echelle": 0.1, "carreaux": total, "approches": approches,
            "classes": [{"libelle": libelles[i], "teinte": SEQUENTIELLE[i], "d": "".join(classes[i])}
                        for i in range(len(classes))]}


# --------------------------------------------------------------------------- publication


def _pose(boite: tuple[float, float, float, float], cadre: dict) -> dict:
    x0, y0, x1, y1 = boite
    e = cadre["echelle"]
    return {"x": round((x0 - cadre["x0"]) * e, 2), "y": round((cadre["y1"] - y1) * e, 2),
            "largeur": round((x1 - x0) * e, 2), "hauteur": round((y1 - y0) * e, 2)}


def periode(url: str) -> str | None:
    """Millésime lu dans l'adresse du contrat (« CLC18 », « Filosofi2019 ») : jamais écrit en dur."""
    if m := re.search(r"CLC(\d\d)(?!\d)", url):
        return f"20{m.group(1)}"
    if m := re.search(r"Filosofi(\d{4})", url):
        return m.group(1)
    return None


def publier_calques(con, sortie: Path, cadre: dict, contrats: dict, sources: dict, ecrire) -> list[dict]:
    """Images et carreaux des calques dans `cartes/calques/`, et leur liste (`cartes/calques.json`). Un calque dont la
    source manque n'est pas publié ; la carte ne propose que ceux qui existent. `ecrire` : l'écriture JSON stable de
    la publication."""
    par_id = {c["id"]: c for c in contrats["sources"]}
    dossier = sortie / "cartes" / "calques"
    calques = []

    def source(sid: str) -> dict:
        return {"source": sid, "producteur": sources.get(sid, {}).get("producteur"),
                "periode": periode(par_id[sid]["acquisition"]["url"])}

    image = next((p for p in sorted((CONFIG.brutes / "S349").glob("*.png"))), None) if "S349" in par_id else None
    if image:
        largeur, hauteur, lignes = ombres(image.read_bytes())
        ecrire_png(dossier / "relief.png", largeur, hauteur, 1, lignes, filtre=1)
        calques.append({"id": "relief", "titre": "Relief (estompage)", "type": "image", "href": "calques/relief.png",
                        **_pose(emprise(par_id["S349"]["acquisition"]["url"]), cadre), **source("S349"),
                        "legende": "Ombres calculées sur le modèle numérique de terrain au pas de 25 m, éclairé du "
                                   "nord-est et du zénith : les versants à l'ombre apparaissent plus sombres."})
    image = next((p for p in sorted((CONFIG.brutes / "S350").glob("*.png"))), None) if "S350" in par_id else None
    if image:
        largeur, hauteur, lignes, comptes = classer_occupation(image.read_bytes())
        ecrire_png(dossier / "occupation-du-sol.png", largeur, hauteur, 4, lignes)
        calques.append({"id": "occupation", "titre": "Occupation du sol", "type": "image",
                        "href": "calques/occupation-du-sol.png",
                        **_pose(emprise(par_id["S350"]["acquisition"]["url"]), cadre), **source("S350"),
                        "classes": [{"libelle": f["libelle"], "jeton": f["jeton"]} for i, f in enumerate(FAMILLES_SOL)
                                    if comptes[i]],
                        "legende": "Inventaire européen par photo-interprétation : zones d'au moins 25 hectares, "
                                   "regroupées ici en quatre familles de sa nomenclature."})
    carreaux = calque_carreaux(con, cadre)
    if carreaux:
        ecrire(dossier / "habitants-carreaux.json", carreaux)
        calques.append({"id": "carreaux", "titre": "Habitants au carreau de 200 m", "type": "chemins",
                        "href": "calques/habitants-carreaux.json", **source("S351"),
                        "classes": [{"libelle": c["libelle"], "teinte": c["teinte"]} for c in carreaux["classes"]],
                        "unite": "habitants par carreau de 4 ha",
                        "legende": f"{carreaux['carreaux']:,} carreaux habités".replace(",", "\u202f")
                                   + ". Sous 11 ménages, l'INSEE publie des valeurs approchées pour protéger le secret "
                                     f"statistique ({math.floor(100 * carreaux['approches'] / max(1, carreaux['carreaux']))}"
                                     " % des carreaux ici)."})
    ecrire(sortie / "cartes" / "calques.json", calques)
    return calques
