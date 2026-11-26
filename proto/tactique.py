"""Carte tactique de l'onglet « Territoire » (demandes de T des 17 et 18 novembre ; réponses du 18 novembre).

Une problématique (« planche », `contenus/planches.yaml`) posée sur la carte de chaque territoire de la Côte-d'Or,
lue en six registres reliés entre eux : le territoire, les acteurs, les règles, les moyens, les projets, le calendrier.
Un fichier par territoire (`tactique/<dossier>/<slug>.json`), demandé par la carte d'accueil.

Tout est lu dans les fichiers déjà publiés (fiches, chaînes d'acteurs, fond de carte, lieux) et, pour les positions,
dans l'entrepôt : l'annuaire de l'administration (S344) donne la position des sièges, le répertoire SIRENE (S347) celle
des établissements des personnes morales, les horaires publiés (S355) celle des gares et des arrêts. Un acteur sans
position connue est placé au centre de la commune de son siège, et le fichier le dit (« approche »). Rien n'est deviné :
ce qui manque est écrit « à charger ».

La plateforme rapproche, l'agent conclut (décision 42) : aucune note, aucun classement (RG20), aucune prévision.
Les rapprochements sont des juxtapositions de faits sourcés, écrites par modèles de phrases (RG30). Rien de personnel
(RG31) : les personnes nommées sont les élus, par leur fonction, comme dans les chaînes d'acteurs.
"""

from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

import yaml

from . import cartographie
from .config import CONFIG
from .fichiers import lire_texte
from .transports import MODE_SNCF, Contours

DOSSIERS = {"commune": "communes", "epci": "intercommunalites", "departement": "departements"}
# Monogrammes des acteurs uniques du département ; les autres sont tirés de leur nom.
MONOGRAMMES = {"region": "RÉG", "departement": "DÉP", "prefecture": "PRÉF", "crc": "CRC", "drfip": "DGFiP",
               "paierie": "PAIE"}
MOTS_VIDES = {"de", "du", "des", "la", "le", "les", "et", "d", "l", "sur", "en", "a", "au", "aux", "pour", "sous"}
FAMILLES = {
    "Région": "region", "Département": "departement", "Commune": "commune", "Communes": "commune",
    "Communauté de communes": "epci", "Communauté d'agglomération": "epci", "Communauté urbaine": "epci",
    "Métropole": "epci", "Service de l'État": "etat", "Juridiction financière": "etat",
    "Comptable public (DGFiP)": "etat", "Chambre consulaire": "consulaire",
}
# Arrêts montrés à l'échelle d'une intercommunalité tant qu'ils ne sont pas trop nombreux pour rester lisibles ; au-delà,
# les gares seulement (les arrêts restent à l'échelle de la commune).
ARRETS_EPCI = 400
EMPLOYEURS = 10
# Bâtiment protégé photographié reconnu comme le siège d'une institution : à moins de cette distance de l'adresse, et
# nommé comme un bâtiment public.
PHOTO_SIEGE_M = 60
BATIMENT_PUBLIC = re.compile(r"h[ôo]tel de ville|mairie|pr[ée]fecture|h[ôo]tel de r[ée]gion|h[ôo]tel du d[ée]partement|"
                             r"palais|sous-pr[ée]fecture", re.I)
DATE = re.compile(r"(\d{2})/(\d{2})/(\d{4})")
MOIS = {"janvier": 1, "février": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7, "août": 8,
        "septembre": 9, "octobre": 10, "novembre": 11, "décembre": 12}
ARTICLE = re.compile(r"articles? (L\. ?\d[\d-]*|R\. ?\d[\d-]*|\d+(?: bis)?)")


def _lire(chemin: Path):
    return json.loads(lire_texte(chemin))


def _cle(nom: str) -> str:
    nom = unicodedata.normalize("NFD", (nom or "").lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in nom if unicodedata.category(c) != "Mn"))


def _nombre(texte: str) -> int | None:
    m = re.sub(r"[^\d]", "", texte or "")
    return int(m) if m else None


def monogramme(ident: str, nom: str) -> str:
    if ident in MONOGRAMMES:
        return MONOGRAMMES[ident]
    sans = unicodedata.normalize("NFD", nom or "?")
    sans = "".join(c for c in sans if unicodedata.category(c) != "Mn")
    mots = [m for m in re.split(r"[\s\-'’()]+", sans) if m and m.lower() not in MOTS_VIDES]
    if ident.startswith("c:") or len(mots) == 1:
        return re.sub(r"[^A-Za-z]", "", mots[0] if mots else sans)[:3].upper() or "?"
    # Un sigle court en tête (« CC », « SM ») reste entier : « CC du Montbardois » donne « CCM ».
    tete = mots[0] if mots[0].isupper() and len(mots[0]) <= 3 else mots[0][0]
    lettres = tete + "".join(m[0] for m in mots[1:] if m[0].isalpha())
    return lettres[:4].upper() or sans[:3].upper()


def lien_legifrance(fondement: str | None) -> str | None:
    """Recherche de l'article sur Légifrance : le fondement cité y mène, sans identifiant deviné."""
    m = fondement and ARTICLE.search(fondement)
    return f"https://www.legifrance.gouv.fr/search/all?query={quote(m.group(1))}" if m else None


def boite(d: str) -> tuple[float, float, float, float]:
    """Boîte d'un chemin du fond (« M x y l dx dy … »)."""
    xs, ys = [], []
    for sous in re.findall(r"M[^M]+", d):
        n = [int(v) for v in re.findall(r"-?\d+", sous)]
        x, y = n[0], n[1]
        xs.append(x), ys.append(y)
        for i in range(2, len(n) - 1, 2):
            x, y = x + n[i], y + n[i + 1]
            xs.append(x), ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def cadre_vue(boites: list[tuple], marge: float) -> list[int]:
    x0, y0 = min(b[0] for b in boites), min(b[1] for b in boites)
    x1, y1 = max(b[2] for b in boites), max(b[3] for b in boites)
    w, h = max(x1 - x0, 1), max(y1 - y0, 1)
    return [round(x0 - w * marge), round(y0 - h * marge), round(w * (1 + 2 * marge)), round(h * (1 + 2 * marge))]


# --------------------------------------------------------------------------- positions
class Positions:
    """Projection sur le fond publié et positions connues : sièges (annuaire), établissements (SIRENE), gares et
    arrêts (horaires publiés), bâtiments protégés photographiés."""

    def __init__(self, con, sortie: Path):
        from .chargement import existe

        contours = {c: json.loads(g) for c, g in con.execute("SELECT code, geometrie FROM brut_S002").fetchall()}
        self.contours = Contours(contours)
        c = cartographie.cadre(contours)
        self.x0, self.y1, self.echelle = c["x0"], c["y1"], c["echelle"]
        self.fond = _lire(sortie / "cartes" / "fond.json")
        self.communes = {x["c"]: x for x in self.fond["communes"]}
        self.metres = self.fond["metres_par_unite"]
        # Annuaire : identifiant → position ; mairie de chaque commune.
        self.annuaire: dict[str, tuple[float, float]] = {}
        self.mairie: dict[str, tuple[float, float]] = {}
        if existe(con, "brut_S344"):
            for ident, nom, code, adresse in con.execute(
                    "SELECT id, nom, code_insee_commune, adresse FROM brut_S344 ORDER BY id").fetchall():
                p = self._adresse(adresse)
                if p:
                    self.annuaire[ident] = p
                    if code and (nom or "").startswith("Mairie - ") and "déléguée" not in nom.lower():
                        self.mairie.setdefault(code, p)
        # SIRENE : établissements actifs placés (personnes morales diffusées seulement : voir proto/entreprises.py).
        self.etablissements: dict[str, list[dict]] = defaultdict(list)
        if existe(con, "brut_S347"):
            colonnes = [r[0] for r in con.execute("DESCRIBE brut_S347").fetchall()]
            if "x_lambert" in colonnes:
                for siret, siren, code, siege, employeur, x, y in con.execute(
                        "SELECT siret, siren, code_commune, siege, employeur, x_lambert, y_lambert FROM brut_S347 "
                        "WHERE fichier LIKE '%etablissements.csv' AND etat = 'A' AND coalesce(x_lambert, '') <> '' "
                        "ORDER BY siret").fetchall():
                    try:
                        px, py = self.lambert(float(x), float(y))
                    except ValueError:
                        continue
                    self.etablissements[siren].append({"siret": siret, "commune": code, "siege": siege == "O",
                                                       "employeur": employeur == "O", "x": px, "y": py})
        # BANATIC : siège des groupements (adresse écrite, commune du siège par son SIREN).
        self.groupements: dict[str, dict] = {}
        self.code_de_siren: dict[str, str] = {}
        if existe(con, "brut_S342"):
            for code, siren in con.execute("SELECT code_commune, siren_commune FROM brut_S342 "
                                           "WHERE fichier LIKE '%communes.csv'").fetchall():
                self.code_de_siren[siren] = code
            for siren, adresse, siege in con.execute("SELECT siren, adresse, commune_siege FROM brut_S342 "
                                                     "WHERE fichier LIKE '%groupements.csv' ORDER BY siren").fetchall():
                self.groupements[siren] = {"adresse": adresse or "", "siege": (siege or "").split(" - ")[0]}
        self._gares_arrets(con)
        self._photos(sortie)

    def lambert(self, x: float, y: float) -> tuple[float, float]:
        return round((x - self.x0) * self.echelle, 1), round((self.y1 - y) * self.echelle, 1)

    def wgs84(self, lon: float, lat: float) -> tuple[float, float]:
        return self.lambert(*cartographie.lambert93(lon, lat))

    def _adresse(self, adresse: str | None) -> tuple[float, float] | None:
        try:
            liste = json.loads(adresse or "[]")
        except ValueError:
            return None
        for a in sorted(liste, key=lambda a: a.get("type_adresse") != "Adresse"):
            try:
                return self.wgs84(float(a["longitude"]), float(a["latitude"]))
            except (KeyError, TypeError, ValueError):
                continue
        return None

    def centre(self, code: str) -> tuple[float, float] | None:
        c = self.communes.get(code)
        return (c["x"], c["y"]) if c else None

    def _gares_arrets(self, con) -> None:
        """Gares (points d'arrêt de la SNCF regroupés par gare) et arrêts des autres réseaux, par commune."""
        from .chargement import existe

        self.gares: dict[str, list[dict]] = defaultdict(list)
        self.arrets: dict[str, list[dict]] = defaultdict(list)
        if not existe(con, "brut_S355"):
            return
        reseaux = {r[0]: r[1] or r[2] for r in con.execute(
            "SELECT reseau, offre, titre FROM brut_S355 WHERE fichier LIKE '%reseaux.csv'").fetchall()}
        gares: dict[str, dict] = {}
        arrets: dict[tuple, dict] = {}
        lignes = con.execute("SELECT reseau, arret, nom, lat, lon, gare FROM brut_S355 WHERE fichier LIKE "
                             "'%arrets.csv' ORDER BY reseau, arret").fetchall()
        x0 = min(b[0] for _, b, _ in self.contours.polygones)
        x1 = max(b[2] for _, b, _ in self.contours.polygones)
        y0 = min(b[1] for _, b, _ in self.contours.polygones)
        y1 = max(b[3] for _, b, _ in self.contours.polygones)
        for reseau, arret, nom, lat, lon, gare in lignes:
            try:
                lon_, lat_ = float(lon), float(lat)
            except (TypeError, ValueError):
                continue
            if not (x0 <= lon_ <= x1 and y0 <= lat_ <= y1):
                continue
            if gare:
                g = gares.setdefault(gare, {"nom": nom, "lon": [], "lat": [], "modes": set()})
                g["lon"].append(lon_), g["lat"].append(lat_)
                m = MODE_SNCF.fullmatch(arret)
                if m:
                    g["modes"].add(m.group(1))
            else:
                a = arrets.setdefault((reseau, _cle(nom)), {"nom": nom, "reseau": reseaux.get(reseau, reseau),
                                                            "lon": [], "lat": []})
                a["lon"].append(lon_), a["lat"].append(lat_)
        for ident, g in sorted(gares.items()):
            lon_, lat_ = sum(g["lon"]) / len(g["lon"]), sum(g["lat"]) / len(g["lat"])
            commune, _ = self.contours.placer(lon_, lat_)
            if commune:
                x, y = self.wgs84(lon_, lat_)
                self.gares[commune].append({"id": f"l:gare:{_cle(ident)}", "nom": g["nom"], "x": x, "y": y,
                                            "modes": sorted(g["modes"])})
        for (reseau, cle), a in sorted(arrets.items()):
            lon_, lat_ = sum(a["lon"]) / len(a["lon"]), sum(a["lat"]) / len(a["lat"])
            commune, _ = self.contours.placer(lon_, lat_)
            if commune:
                x, y = self.wgs84(lon_, lat_)
                self.arrets[commune].append({"id": f"l:arret:{_cle(reseau)}:{cle}", "nom": a["nom"],
                                             "reseau": a["reseau"], "x": x, "y": y})

    def _photos(self, sortie: Path) -> None:
        self.photos: list[dict] = []
        chemin_l, chemin_p = sortie / "cartes" / "lieux.json", sortie / "cartes" / "photos-lieux.json"
        if not chemin_l.exists() or not chemin_p.exists():
            return
        lieux, credits = _lire(chemin_l), _lire(chemin_p)
        col = {k: i for i, k in enumerate(lieux["colonnes"])}
        for x in lieux["lieux"]:
            ref = x[col["id"]]
            if ref in credits["mentions"] and x[col["x"]] is not None and BATIMENT_PUBLIC.search(x[col["n"]] or ""):
                auteur, licence, fichier = credits["mentions"][ref]
                self.photos.append({"ref": ref, "nom": x[col["n"]], "x": x[col["x"]], "y": x[col["y"]],
                                    "auteur": auteur, "licence": credits["licences"][licence],
                                    "page": credits["page"] + fichier})

    def photo_siege(self, x: float, y: float) -> dict | None:
        """Photo d'un bâtiment protégé à l'adresse même du siège : jamais une photo approchée."""
        meilleur = None
        for p in self.photos:
            d = math.hypot(p["x"] - x, p["y"] - y) * self.metres
            if d <= PHOTO_SIEGE_M and (meilleur is None or d < meilleur[0]):
                meilleur = (d, p)
        if not meilleur:
            return None
        d, p = meilleur
        return {"ref": p["ref"], "nom": p["nom"], "distance": round(d), "auteur": p["auteur"], "licence": p["licence"],
                "page": p["page"]}


# --------------------------------------------------------------------------- une planche d'un territoire
class Planche:
    """Les éléments d'une planche pour un territoire : chaque élément a un identifiant et la liste de ce qu'il relie
    (acteurs, lieux, autres éléments) ; les liens vont dans les deux sens à la lecture."""

    def __init__(self, ident: str, cfg: dict, t: dict, pos: Positions, tous: dict):
        self.ident, self.cfg, self.t, self.pos, self.tous = ident, cfg, t, pos, tous
        self.elements: list[dict] = []
        self.lieux: dict[str, dict] = {}
        self.liens: list[dict] = []
        self.calendrier: list[dict] = []
        self.pieces: dict[str, dict] = {}  # acteur → rôles dans cette planche
        self._fondements: dict[str, dict] = {}
        self.sources: set[str] = set()

    def element(self, registre: str, texte: str, source: str | None, **extra) -> dict:
        e = {"id": f"e{len(self.elements) + 1}", "registre": registre, "texte": texte, "source": source,
             "liens": []} | {k: v for k, v in extra.items() if v not in (None, [], "")}
        if source:
            self.sources.update(s for s in re.split(r"\s*·\s*", source) if s)
        self.elements.append(e)
        return e

    def relier(self, e: dict, *cibles: str | None) -> None:
        for c in cibles:
            if c and c not in e["liens"] and c != e["id"]:
                e["liens"].append(c)

    def piece(self, ident: str, role: str | None, e: dict | None) -> None:
        if ident not in self.tous:
            return
        p = self.pieces.setdefault(ident, {"roles": [], "elements": []})
        if role and role not in p["roles"]:
            p["roles"].append(role)
        if e and e["id"] not in p["elements"]:
            p["elements"].append(e["id"])

    def lien(self, de: str, vers: str, texte: str, nature: str, source: str) -> None:
        if de == vers or de not in self.tous or vers not in self.tous:
            return
        x = {"de": de, "vers": vers, "texte": texte, "nature": nature, "source": source}
        if x not in self.liens:
            self.liens.append(x)
            self.sources.add(source)

    def lieu(self, x: dict, e: dict | None = None) -> dict:
        lieu = self.lieux.setdefault(x["id"], dict(x, liens=[]))
        if e:
            self.relier(e, lieu["id"])
            if e["id"] not in lieu["liens"]:
                lieu["liens"].append(e["id"])
        return lieu

    def date(self, iso: str, texte: str, registre: str, source: str, precision: str = "jour",
             liens: list[str] | None = None, detail: str | None = None) -> None:
        x = {"date": iso, "precision": precision, "texte": texte, "registre": registre, "source": source,
             "liens": [v for v in (liens or []) if v]} | ({"detail": detail} if detail else {})
        if all((y["date"], y["texte"]) != (iso, texte) for y in self.calendrier):
            self.calendrier.append(x)

    def fondement(self, texte: str, acteur: str | None, e: dict) -> None:
        """Le fondement légal d'un rôle, rangé dans les règles du jeu ; un même texte n'y paraît qu'une fois."""
        r = self._fondements.get(texte)
        if r is None:
            r = self._fondements[texte] = self.element("regles", texte[0].upper() + texte[1:] + ".", "droit",
                                                       lien=lien_legifrance(texte), nature="fondement")
        self.relier(r, acteur, e["id"])
        self.relier(e, r["id"])

    def sortie(self) -> dict:
        # Les liens vers un élément sont rendus réciproques : la carte allume ce qui touche ce qu'on désigne.
        index = {e["id"]: e for e in self.elements}
        for e in self.elements:
            for c in list(e["liens"]):
                if c in index and e["id"] not in index[c]["liens"]:
                    index[c]["liens"].append(e["id"])
        self.calendrier.sort(key=lambda x: (x["date"], x["texte"]))
        return {"elements": self.elements, "lieux": sorted(self.lieux.values(), key=lambda x: x["id"]),
                "liens": self.liens, "calendrier": self.calendrier,
                "pieces": {k: self.pieces[k] for k in sorted(self.pieces)}}


# --------------------------------------------------------------------------- lecture des fiches
def lignes_fiche(fiche: dict) -> list[dict]:
    return [x for b in fiche.get("etat_des_lieux", []) for x in b["lignes"]]


def trouver(fiche: dict, source: str, mot: str | None = None) -> dict | None:
    for x in lignes_fiche(fiche):
        if x.get("source") == source and (not mot or mot.lower() in x["texte"].lower()):
            return x
    return None


def siren_du_lien(lien: str | None) -> str | None:
    m = lien and re.search(r"/entreprise/(\d{9})", lien)
    return m.group(1) if m else None


class Faits:
    """Ce que dit la fiche de chaque commune, réduit aux faits que les rapprochements juxtaposent."""

    def __init__(self, fiches: dict[str, dict], pos: Positions):
        self.par_commune: dict[str, dict] = {}
        for code, f in fiches.items():
            emploi = trouver(f, "S027")
            m = emploi and re.match(r"([\d  ]+) emplois sur place pour ([\d  ]+) actifs", emploi["texte"])
            friches = trouver(f, "S079")
            risques = trouver(f, "S117")
            self.par_commune[code] = {
                "nom": f["nom"],
                "pole": bool(m and _nombre(m.group(1)) > _nombre(m.group(2))),
                "periode_emploi": (emploi or {}).get("periode"),
                "friches": friches if friches and not friches["texte"].startswith("Aucune") else None,
                "inondation": risques if risques and "inondation" in risques["texte"] else None,
                "desservie": bool(pos.gares.get(code) or pos.arrets.get(code)),
            }

    def noms(self, codes: list[str], cle: str) -> list[str]:
        return sorted((self.par_commune[c]["nom"] for c in codes if c in self.par_commune
                       and self.par_commune[c][cle]), key=_cle)


# --------------------------------------------------------------------------- assemblage d'un territoire
def _acteur_soi(t: dict) -> str:
    return {"commune": f"c:{t['code']}", "epci": f"g:{t['code']}", "departement": "departement"}[t["type"]]


def _liste(noms: list[str]) -> str:
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]


def construire_planche(ident: str, cfg: dict, t: dict, fiche: dict, acteurs_t: dict | None, codes: list[str],
                       pos: Positions, tous: dict, faits: Faits, a_charger_reg: dict,
                       competences: dict[str, list[str]], titres: dict[str, str] | None = None) -> dict:
    p = Planche(ident, cfg, t, pos, tous)
    soi = _acteur_soi(t)
    politiques = {x["id"]: x for x in (acteurs_t or {}).get("politiques", [])}
    pivot = politiques.get(cfg["politique"])

    # --- acteurs : les chaînes des politiques de la planche, rôle par rôle
    if pivot and pivot.get("resume"):
        p.element("acteurs", pivot["resume"], "S342", nature="resume", politique=cfg["politique"])
    for pol, roles in cfg["politiques"].items():
        x = politiques.get(pol)
        if not x:
            continue
        # À l'échelle du département, les politiques voisines ne posent pas leurs pièces (des dizaines de syndicats) :
        # une ligne dit combien d'acteurs y tiennent un rôle ; leurs pièces se posent sur la carte des intercommunalités.
        if t["type"] == "departement" and pol != cfg["politique"]:
            els = [el for role in roles for el in x["chaine"].get(role, [])]
            ids = {i for el in els for i in [el.get("acteur"), *(el.get("acteurs") or [])]
                   if isinstance(i, str) and i in tous}
            if ids:
                n = len(ids)
                src = " · ".join(sorted({el["source"] for el in els if el.get("source")}))
                p.element("acteurs", f"{(titres or {}).get(pol, pol)} : {n} acteur{'s' if n > 1 else ''} "
                                     f"{'y tiennent' if n > 1 else 'y tient'} un rôle dans le département ; leurs pièces "
                                     f"se posent sur la carte de chaque intercommunalité.", src or None, politique=pol,
                          nature="resume")
            continue
        for role in roles:
            for el in x["chaine"].get(role, []):
                ids = [i for i in ([el["acteur"]] if el.get("acteur") else []) + (el.get("acteurs") or [])
                       if isinstance(i, str)]
                source = el.get("source")
                if not source:
                    continue  # renvoi vers un autre onglet : la planche porte la ligne elle-même, avec sa source
                if source == "S209":
                    e = p.element("projets", el["texte"], source, periode=el.get("periode"), note=el.get("note"),
                                  liste=[{"nom": pr["intitule"], "detail": f"{pr['exercice']} · {pr['dispositif']} · "
                                                                           f"{pr['montant']} · {pr['beneficiaire']}"}
                                         for pr in el.get("projets", [])], politique=pol)
                    for pr in el.get("projets", []):
                        benef = next((k for k, a in tous.items() if k[:2] in ("c:", "g:")
                                      and _cle(a.get("nom")) == _cle(pr["beneficiaire"])), None)
                        p.relier(e, benef)
                        if benef in p.pieces:
                            p.piece(benef, None, e)
                        if re.fullmatch(r"\d{4}", pr.get("exercice") or ""):
                            p.date(f"{pr['exercice']}-07-01", pr["intitule"], "projets", "S209", "annee",
                                   [e["id"], benef], f"{pr['dispositif']} · {pr['montant']}")
                    continue
                registre = ("moyens" if role == "finance" else "acteurs" if role != "met_en_oeuvre" or ids
                            else "territoire")
                noms_comp = [competences[pol][i] for i in el.get("competences") or [] if i < len(competences[pol])]
                e = p.element(registre, el["texte"], source, role=role, politique=pol, acteurs=ids,
                              competences=noms_comp,
                              fondement=el.get("fondement"), lien=lien_legifrance(el.get("fondement")),
                              personnes=el.get("personnes"), details=el.get("liens"), periode=el.get("periode"),
                              note=el.get("note"))
                for i in ids:
                    p.relier(e, i)
                    p.piece(i, role, e)
                    for per in el.get("personnes") or []:
                        if per.get("depuis"):
                            p.date(per["depuis"], f"{per['fonction']} : {per['nom']}", "acteurs", per["source"],
                                   liens=[e["id"], i])
                if el.get("fondement") and role in ("competent", "controle", "finance"):
                    p.fondement(el["fondement"], ids[0] if ids else None, e)
                if source == "S354" or "versement mobilit" in el["texte"].lower():
                    m = re.search(r"depuis le 1er (\w+) (\d{4})", el["texte"])
                    if m and m.group(1) in MOIS:
                        p.date(f"{m.group(2)}-{MOIS[m.group(1)]:02d}-01", "Versement mobilité : taux en vigueur",
                               "moyens", source, liens=[e["id"], *ids])
                # Le cadre que la région fixe aux aides des intercommunalités et des communes.
                if role == "competent" and ids and ids[0] == "region" and pol == cfg["politique"]:
                    for autre in x["chaine"].get("competent", []):
                        if autre.get("acteur", "").startswith(("g:", "c:")):
                            p.lien("region", autre["acteur"], "fixe le cadre des aides de", "legal", "droit")

    # --- liens déclarés : appartenance aux groupements ; contrôle des actes et des comptes
    for g in ((acteurs_t or {}).get("liens") or {}).get("groupements", []):
        chemin = [soi, *(g.get("par") or []), g["acteur"]]
        for a, b in zip(chemin, chemin[1:], strict=False):
            if b in p.pieces or a in p.pieces:
                p.lien(a, b, "membre de", "declare", "S342")
    for el in ((acteurs_t or {}).get("liens") or {}).get("etat", []):
        if el.get("acteur") in tous:
            e = p.element("acteurs", el["texte"], el.get("source"), role="controle", acteurs=[el["acteur"]],
                          fondement=el.get("fondement"), lien=lien_legifrance(el.get("fondement")))
            p.relier(e, el["acteur"], soi)
            p.piece(el["acteur"], "controle", e)
            p.lien(el["acteur"], soi, {"prefecture": "contrôle la légalité des actes de", "crc": "contrôle les comptes de",
                                       "drfip": "tient les comptes de"}.get(el["acteur"], "contrôle"), "legal", "droit")
            if el.get("fondement"):
                p.fondement(el["fondement"], el["acteur"], e)
    p.piece(soi, None, None)

    # --- lignes des fiches, par registre
    for registre, choix in cfg["lignes"].items():
        for source, *mot in choix:
            ligne = trouver(fiche, source, mot[0] if mot else None)
            if not ligne:
                continue
            e = p.element(registre, ligne["texte"], source, periode=ligne.get("periode"), note=ligne.get("note"),
                          liste=[{k: v for k, v in x.items() if k in ("nom", "detail", "lien")}
                                 for x in ligne.get("liste") or []])
            if source in ("S353", "S151", "S209", "S352"):
                p.relier(e, soi)
            if source == "S077" and mot and mot[0] == "cohérence":
                porteur = next((el.get("acteur") for el in (politiques.get("urbanisme") or {}).get("chaine", {})
                                .get("competent", []) if 1 in (el.get("competences") or [])), None)
                p.relier(e, porteur)
            if source == "S309" and "Petites villes" in ligne["texte"]:
                m = DATE.search(ligne["texte"])
                if m:
                    p.date(f"{m.group(3)}-{m.group(2)}-{m.group(1)}", "Petites villes de demain : convention signée",
                           "moyens", source, liens=[e["id"], soi])
            if source == "S352":
                for x in ligne.get("liste") or []:
                    m = DATE.search(x.get("detail") or "")
                    if m:
                        p.date(f"{m.group(3)}-{m.group(2)}-{m.group(1)}", f"Marché notifié : {x['nom']}", "projets",
                               source, liens=[e["id"], soi], detail=x.get("detail"))
                    fin = re.search(r"au (\d{1,2})(?:er)? (\w+) (\d{4})", x["nom"])
                    if fin and fin.group(2) in MOIS:
                        p.date(f"{fin.group(3)}-{MOIS[fin.group(2)]:02d}-{int(fin.group(1)):02d}",
                               f"Fin du marché (date écrite dans son intitulé) : {x['nom']}", "projets", source,
                               liens=[e["id"], soi])
            if source == "S209":
                for x in ligne.get("liste") or []:
                    an = re.match(r"(\d{4})", x.get("detail") or "")
                    if an:
                        p.date(f"{an.group(1)}-07-01", x["nom"], "projets", source, "annee", [e["id"], soi],
                               x.get("detail"))
            # Lieux reliés à la ligne.
            if source == "S347" and "etablissement" in cfg["lieux"]:
                for x in (ligne.get("liste") or [])[:EMPLOYEURS]:
                    siren = siren_du_lien(x.get("lien"))
                    places = [y for y in pos.etablissements.get(siren or "", []) if y["commune"] in codes]
                    places.sort(key=lambda y: (not y["employeur"], not y["siege"], y["siret"]))
                    if places:
                        y = places[0]
                        p.lieu({"id": f"l:etab:{y['siret']}", "type": "etablissement", "nom": x["nom"],
                                "detail": x.get("detail"), "lien": x.get("lien"), "x": y["x"], "y": y["y"],
                                "source": "S347"}, e)
            if source == "S355":
                ajouter_transports(p, cfg, t, codes, pos, e)
            if source == "S079" and "friche" in cfg["lieux"]:
                for c in codes if t["type"] != "departement" else []:
                    f = faits.par_commune.get(c, {}).get("friches")
                    if f and pos.centre(c):
                        x, y = pos.centre(c)
                        p.lieu({"id": f"l:friches:{c}", "type": "friche", "nom": f"Friches · {faits.par_commune[c]['nom']}",
                                "detail": f["texte"], "x": x - 7, "y": y + 7, "approche": True, "source": "S079"}, e)
            if source == "S117" and "risque" in cfg["lieux"]:
                for c in codes if t["type"] != "departement" else []:
                    f = faits.par_commune.get(c, {}).get("inondation")
                    if f and pos.centre(c):
                        x, y = pos.centre(c)
                        p.lieu({"id": f"l:risque:{c}", "type": "risque", "nom": f"Risques · {faits.par_commune[c]['nom']}",
                                "detail": f["texte"], "x": x + 7, "y": y + 7, "approche": True, "source": "S117"}, e)
    if t["type"] == "departement" and "gare" in cfg["lieux"]:
        e = p.element("territoire", "Gares du département, d'après les horaires publiés par la SNCF.", "S355")
        ajouter_transports(p, cfg, t, codes, pos, e)

    # --- rapprochements : faits posés côte à côte, sans conclusion
    rapprocher(p, ident, t, codes, faits)

    # --- ce qui manque
    for x in cfg.get("a_charger", []):
        p.element(x["registre"], x["texte"], None, a_charger=x["source"])
    if not any(e["registre"] == "calendrier" for e in p.elements):
        p.element("calendrier", "Échéances légales (renouvellements, révisions obligatoires des documents, fins de "
                                "conventions) : registre à constituer.", None, a_charger=a_charger_reg["calendrier"])
    return p.sortie() | {"sources": sorted(p.sources)}


def ajouter_transports(p: Planche, cfg: dict, t: dict, codes: list[str], pos: Positions, e: dict) -> None:
    if "gare" in cfg["lieux"]:
        for c in codes:
            for g in pos.gares.get(c, []):
                p.lieu({"id": g["id"], "type": "gare", "nom": f"Gare de {g['nom']}" if not g["nom"].lower().startswith(
                    "gare") else g["nom"], "detail": ", ".join(g["modes"]) or None, "x": g["x"], "y": g["y"],
                        "source": "S355"}, e)
    if "arret" in cfg["lieux"] and t["type"] != "departement":
        arrets = [a for c in codes for a in pos.arrets.get(c, [])]
        if t["type"] == "commune" or len(arrets) <= ARRETS_EPCI:
            for a in arrets:
                p.lieu({"id": a["id"], "type": "arret", "nom": a["nom"], "detail": a["reseau"], "x": a["x"],
                        "y": a["y"], "source": "S355"}, e)
        else:
            p.element("territoire", f"{len(arrets)} arrêts de transport public dans ces communes : ils se lisent à "
                                    f"l'échelle de chaque commune.", "S355")


def _relier_sources(p: Planche, e: dict) -> None:
    """Un rapprochement est relié aux éléments dont il pose les faits côte à côte, et à leurs lieux."""
    for s in re.split(r"\s*·\s*", e["source"] or ""):
        autre = next((x for x in p.elements if x["source"] == s and x is not e and x["registre"] != "rapprochements"),
                     None)
        if autre:
            p.relier(e, autre["id"], *[c for c in autre["liens"] if c.startswith("l:")])


def rapprocher(p: Planche, ident: str, t: dict, codes: list[str], faits: Faits) -> None:
    avant = len(p.elements)
    _rapprocher(p, ident, t, codes, faits)
    for e in p.elements[avant:]:
        _relier_sources(p, e)


def _rapprocher(p: Planche, ident: str, t: dict, codes: list[str], faits: Faits) -> None:
    if t["type"] == "commune":
        f = faits.par_commune.get(t["code"], {})
        morceaux = []
        if f.get("friches"):
            morceaux.append(("des friches potentielles, à confirmer", "S079"))
        if f.get("inondation"):
            morceaux.append(("un risque d'inondation recensé", "S117"))
        if ident == "economie" and f.get("pole"):
            morceaux.append(("plus d'emplois sur place que d'actifs occupés qui y habitent", "S027"))
        if f.get("desservie"):
            morceaux.append(("des arrêts de transport public réguliers", "S355"))
        if len(morceaux) >= 2:
            p.element("rapprochements", f"Dans la commune se rencontrent {_liste([m for m, _ in morceaux])}. Les "
                                        f"positions exactes des friches et des zones inondables restent à charger : on "
                                        f"ne sait pas si elles se touchent.", " · ".join(s for _, s in morceaux))
        return
    friches_inondation = sorted(set(faits.noms(codes, "friches")) & set(faits.noms(codes, "inondation")), key=_cle)
    if ident == "economie":
        poles = faits.noms(codes, "pole")
        if poles and t["type"] == "epci":
            p.element("territoire", f"Communes où les emplois sur place dépassent les actifs occupés qui y habitent : "
                                    f"{_liste(poles)} (ordre alphabétique).", "S027")
        elif poles:
            p.element("territoire", f"{len(poles)} communes comptent plus d'emplois sur place que d'actifs occupés qui "
                                    f"y habitent ; la liste se lit dans chaque intercommunalité.", "S027")
        if friches_inondation and t["type"] == "epci":
            p.element("rapprochements", f"Communes qui comptent à la fois des friches potentielles et un risque "
                                        f"d'inondation recensé : {_liste(friches_inondation)}. Les positions restent à "
                                        f"charger : on ne sait pas si elles se touchent.", "S079 · S117")
    if ident == "mobilite":
        sans = sorted((faits.par_commune[c]["nom"] for c in codes if c in faits.par_commune
                       and not faits.par_commune[c]["desservie"]), key=_cle)
        if sans and t["type"] == "epci":
            p.element("rapprochements", f"Communes sans arrêt de transport public régulier dans les horaires publiés : "
                                        f"{_liste(sans)}. Le transport à la demande n'y figure pas toujours.", "S355")
        elif sans:
            p.element("rapprochements", f"{len(sans)} communes sur {len(codes)} n'ont aucun arrêt de transport public "
                                        f"régulier dans les horaires publiés ; la liste se lit dans chaque "
                                        f"intercommunalité.", "S355")


# --------------------------------------------------------------------------- acteurs du fichier
def decrire_acteur(ident: str, a: dict, pos: Positions, territoire_codes: list[str]) -> dict:
    nature = a.get("nature") or ""
    famille = FAMILLES.get(nature)
    if famille is None:
        n = nature.lower()
        if "consulaire" in n or "chambre" in n:
            famille = "consulaire"
        elif ident.startswith("g:") or "syndicat" in n or "pôle" in n:
            famille = "syndicat"
        elif "association" in n or "organisation" in n or "fédération" in n:
            famille = "association"
        elif "public" in n or "publique" in n or ident.startswith("s:"):
            famille = "service"
        else:
            famille = "entreprise"
    x = {"id": ident, "nom": a.get("nom", ident), "nature": nature, "famille": famille,
         "court": monogramme(ident, a.get("nom", ident))}
    if a.get("contact"):
        x["contact"] = {k: v for k, v in a["contact"].items() if k in ("adresse", "telephone", "site", "fiche",
                                                                         "courriel", "organigramme")}
    if a.get("page"):
        x["page"] = a["page"]
    if a.get("detail"):
        x["detail"] = a["detail"]
    if a.get("lien"):
        x["lien"] = a["lien"]
    if a.get("communes") and not a.get("tout"):
        x["perimetre"] = sorted(a["communes"])
    siege = siege_acteur(ident, a, pos, territoire_codes)
    if siege:
        x["siege"] = siege
        if siege["precision"] == "adresse" and famille in ("region", "departement", "commune", "epci", "etat"):
            photo = pos.photo_siege(siege["x"], siege["y"])
            if photo:
                x["photo"] = photo
    return x


def siege_acteur(ident: str, a: dict, pos: Positions, codes: list[str]) -> dict | None:
    m = re.search(r"/([0-9a-f-]{36})/?$", (a.get("contact") or {}).get("fiche") or "")
    if m and m.group(1) in pos.annuaire:
        x, y = pos.annuaire[m.group(1)]
        return {"x": x, "y": y, "precision": "adresse", "source": "S344"}
    if ident.startswith("u:"):
        places = pos.etablissements.get(ident[2:], [])
        ici = [p for p in places if p["commune"] in codes] or [p for p in places if p["siege"]]
        if ici:
            ici.sort(key=lambda p: (not p["employeur"], not p["siege"], p["siret"]))
            return {"x": ici[0]["x"], "y": ici[0]["y"], "precision": "adresse", "source": "S347"}
    if ident.startswith("g:"):
        g = pos.groupements.get(ident[2:])
        code = g and pos.code_de_siren.get(g["siege"])
        if code and "mairie" in g["adresse"].lower() and code in pos.mairie:
            x, y = pos.mairie[code]
            return {"x": x, "y": y, "precision": "adresse", "source": "S342 · S344"}
        if code and pos.centre(code):
            x, y = pos.centre(code)
            return {"x": x, "y": y, "precision": "commune", "commune": code, "source": "S342"}
    if ident.startswith("c:") and ident[2:] in pos.mairie:
        x, y = pos.mairie[ident[2:]]
        return {"x": x, "y": y, "precision": "adresse", "source": "S344"}
    communes = a.get("communes") or []
    if len(communes) == 1 and pos.centre(communes[0]):
        x, y = pos.centre(communes[0])
        return {"x": x, "y": y, "precision": "commune", "commune": communes[0],
                "source": (a.get("sources") or [None])[0]}
    return None


# --------------------------------------------------------------------------- publication
def publier_tactique(con, sortie: Path, slugs: dict, contrats: dict, cfg=CONFIG) -> dict:
    """Un fichier par territoire : `tactique/<dossier>/<slug>.json`."""
    from .publication import ecrire, page_du_jeu

    if not (sortie / "cartes" / "fond.json").exists() or not (sortie / "acteurs" / "commun.json").exists():
        return {"territoires": 0}
    reg = yaml.safe_load(lire_texte(cfg.racine / "contenus" / "planches.yaml"))
    pols = yaml.safe_load(lire_texte(cfg.racine / "contenus" / "politiques.yaml"))["politiques"]
    competences = {k: [c.strip() for c in v["competences"]] for k, v in pols.items()}
    titres = {k: v["titre"] for k, v in pols.items()}
    pos = Positions(con, sortie)
    commun = _lire(sortie / "acteurs" / "commun.json")
    fiches_communes = {code: _lire(sortie / "communes" / f"{s}.json") for (ty, code), s in sorted(slugs.items())
                       if ty == "commune" and (sortie / "communes" / f"{s}.json").exists()}
    faits = Faits(fiches_communes, pos)
    noms_sources = {c["id"]: {"nom": c["nom"], "producteur": c["producteur"],
                              "page": page_du_jeu(c.get("acquisition") or {})} for c in contrats["sources"]}
    noms_sources["droit"] = {"nom": "La loi (codes en vigueur)", "producteur": "Légifrance",
                             "page": "https://www.legifrance.gouv.fr/"}
    epci_de = {c["c"]: c.get("e") for c in pos.fond["communes"]}
    noms_epci = {i["c"]: i["n"] for i in pos.fond.get("intercommunalites", [])}
    a_charger_reg = {"calendrier": "registre des échéances légales"}
    n = 0
    for (type_, code), slug in sorted(slugs.items()):
        dossier = DOSSIERS[type_]
        chemin_fiche = sortie / dossier / f"{slug}.json"
        if not chemin_fiche.exists():
            continue
        fiche = _lire(chemin_fiche)
        chemin_a = sortie / "acteurs" / dossier / f"{slug}.json"
        acteurs_t = _lire(chemin_a) if chemin_a.exists() else None
        codes = ([code] if type_ == "commune" else
                 sorted(c for c, e in epci_de.items() if e == code) if type_ == "epci" else sorted(epci_de))
        t = {"type": type_, "code": code, "nom": fiche["nom"], "slug": slug}
        tous = dict(commun["acteurs"])
        tous.update((acteurs_t or {}).get("acteurs", {}))
        planches = {pid: construire_planche(pid, pc, t, fiche, acteurs_t, codes, pos, tous, faits, a_charger_reg,
                                            competences, titres)
                    for pid, pc in reg["planches"].items()}
        utiles = sorted({a for x in planches.values() for a in x["pieces"]}
                        | {v for x in planches.values() for y in x["liens"] for v in (y["de"], y["vers"])})
        acteurs = {a: decrire_acteur(a, tous[a], pos, codes) for a in utiles if a in tous}
        sources = sorted({s for x in planches.values() for s in x.pop("sources")} - {""})
        boites = [boite(pos.communes[c]["d"]) for c in codes if c in pos.communes]
        marge = {"commune": 0.35, "epci": 0.08, "departement": 0.03}[type_]
        x = {
            "territoire": t | ({"epci": {"code": epci_de.get(code), "nom": noms_epci.get(epci_de.get(code))}}
                               if type_ == "commune" and epci_de.get(code) else {}),
            "communes": codes if type_ != "departement" else [],
            "cadre": cadre_vue(boites, marge) if boites else None,
            "registres": reg["registres"],
            "roles": reg["roles"],
            "politiques": {k: titres[k] for k in sorted({k for pc in reg["planches"].values() for k in pc["politiques"]})
                           if k in titres},
            "planches": {pid: {"titre": pc["titre"], "question": pc["questions"][type_]} | planches[pid]
                         for pid, pc in reg["planches"].items()},
            "acteurs": acteurs,
            "sources": {s: noms_sources[s] for s in sources if s in noms_sources},
        }
        ecrire(sortie / "tactique" / dossier / f"{slug}.json", x)
        n += 1
    return {"territoires": n}
