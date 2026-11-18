"""Transports publics réguliers : réseaux, arrêts et lignes de chaque commune (plan de charge, « les opérateurs de
transport »).

Source : les horaires au format GTFS que les réseaux publient sur le point d'accès national transport.data.gouv.fr,
avec la fiche de chaque jeu (offre de transport, autorité organisatrice, licence). Le contrat nomme les jeux retenus ;
constaté le 18 novembre 2026, quatre jeux desservent la Côte-d'Or : Divia (Dijon Métropole), Côte&Bus (communauté
d'agglomération de Beaune), Mobigo en Côte-d'Or (région) et les trains et cars de la SNCF (jeu national). Les autocars
à longue distance (FlixBus, BlaBlaCar Bus) ne sont pas chargés.

Chaque archive est réduite dès l'acquisition, puis effacée : arrêts desservis (nom, position, gare de rattachement),
lignes (numéro, nom, type, transporteur nommé dans `agency.txt`) et paires arrêt-ligne tirées des horaires. Les fichiers
sont triés : l'empreinte ne dépend que du contenu publié (H1). Le transporteur est celui que nomme le fichier des
horaires (« KEOLIS DIJON » pour Divia, « MOBIGO 21 » pour Mobigo, qui ne nomme pas les autocaristes) : rien n'est déduit.

Un arrêt est placé dans une commune d'après sa position et les contours des communes (S002), simplifiés à 100 m. Un
arrêt à moins de 100 m d'une limite peut donc tomber chez la voisine : constaté sur 114 des 1 127 arrêts de Divia, en
ville surtout. Une commune n'est dite sans arrêt que si aucun arrêt n'est non plus à moins de 100 m de sa limite. Les
lignes sont toutes celles que publie le réseau, services scolaires, à la demande (type 715) ou réservés compris.
"""

from __future__ import annotations

import csv
import io
import math
import re
import zipfile
from collections import defaultdict

import requests

from .finances import ecrire_csv

TAD = "715"  # type de ligne GTFS étendu : transport à la demande
LIMITE = 100  # mètres : précision des contours simplifiés
MODE_SNCF = re.compile(r"StopPoint:OCE(.+)-\d+")
NOMMEES = 12  # au-delà, les lignes sont comptées


def _espaces(texte: str | None) -> str:
    return " ".join((texte or "").split())


# --------------------------------------------------------------------------- acquisition


def reduire_gtfs(archive, reseau: str) -> tuple[list, list, list]:
    """Arrêts desservis, lignes et paires arrêt-ligne d'une archive GTFS, triés."""
    with zipfile.ZipFile(archive) as z:
        def lire(nom):
            if nom not in z.namelist():
                return
            with z.open(nom) as f:
                yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))

        agences = {a.get("agency_id") or "": _espaces(a.get("agency_name")) for a in lire("agency.txt")}
        seule = next(iter(agences.values())) if len(agences) == 1 else ""
        routes = {r["route_id"]: [reseau, r["route_id"], _espaces(r.get("route_short_name")),
                                  _espaces(r.get("route_long_name")), (r.get("route_type") or "").strip(),
                                  agences.get(r.get("agency_id") or "", seule)] for r in lire("routes.txt")}
        trajets = {t["trip_id"]: t["route_id"] for t in lire("trips.txt")}
        paires = {(st["stop_id"], trajets[st["trip_id"]]) for st in lire("stop_times.txt") if st["trip_id"] in trajets}
        servis = {s for s, _ in paires}
        arrets = sorted([reseau, s["stop_id"], _espaces(s.get("stop_name")), (s.get("stop_lat") or "").strip(),
                         (s.get("stop_lon") or "").strip(), (s.get("parent_station") or "").strip()]
                        for s in lire("stops.txt") if s["stop_id"] in servis)
    lignes = [routes[r] for r in sorted({r for _, r in paires}) if r in routes]
    return arrets, lignes, sorted([reseau, s, r] for s, r in paires)


def acquerir_transports(c: dict, session: requests.Session):
    """Fiche et horaires de chaque jeu du contrat (une seule ressource GTFS principale par jeu, choisie par son titre
    quand le jeu en a plusieurs) ; quatre fichiers réduits."""
    from .acquisition import ErreurAcquisition, Fichier, _get, sha256, telecharger
    from .config import CONFIG

    a = c["acquisition"]
    catalogue = {x["slug"]: x for x in _get(session, f"{a['portail']}/api/datasets").json()}
    dossier = CONFIG.brutes / c["id"]
    reseaux, arrets, lignes, dessertes = [], [], [], []
    for j in a["jeux"]:
        x = catalogue.get(j["jeu"])
        if not x:
            raise ErreurAcquisition(f"jeu « {j['jeu']} » absent du catalogue de {a['portail']}.")
        motif = j.get("ressource")
        ressources = [r for r in x.get("resources", []) if r.get("format") == "GTFS" and r.get("type") == "main"
                      and (not motif or re.search(motif, r.get("title") or ""))]
        if len(ressources) != 1:
            raise ErreurAcquisition(f"jeu « {j['jeu']} » : {len(ressources)} ressources GTFS retenues, une attendue.")
        r = ressources[0]
        archive = dossier / f"{j['jeu']}.zip"
        telecharger(session, r["url"], archive)
        try:
            a_, l_, d_ = reduire_gtfs(archive, j["jeu"])
        except (zipfile.BadZipFile, KeyError) as e:
            raise ErreurAcquisition(f"jeu « {j['jeu']} » : archive GTFS illisible ({e}).") from e
        finally:
            archive.unlink(missing_ok=True)
        arrets += a_
        lignes += l_
        dessertes += d_
        offres = x.get("offers") or []
        offre = offres[0] if len(offres) == 1 else {}
        proprietaires = x.get("legal_owners") or []
        aom = proprietaires[0] if len(proprietaires) == 1 else {}
        meta = r.get("metadata") or {}
        reseaux.append([j["jeu"], _espaces(x.get("title")), _espaces(offre.get("nom_commercial")),
                        _espaces(offre.get("type_transport")), _espaces(offre.get("nom_aom")),
                        aom.get("siren") or "" if aom.get("type") == "aom" else "",
                        aom.get("insee") or "" if aom.get("type") == "region" else "", x.get("licence") or "",
                        x.get("page_url") or "", meta.get("start_date") or "", meta.get("end_date") or ""])
    fichiers = []
    for nom, titre, entete, contenu in (
            ("reseaux.csv", "Fiches des jeux", ["reseau", "titre", "offre", "type_transport", "aom", "aom_siren",
                                                "aom_region", "licence", "page", "debut", "fin"], reseaux),
            ("arrets.csv", "Arrêts desservis", ["reseau", "arret", "nom", "lat", "lon", "gare"], arrets),
            ("lignes.csv", "Lignes", ["reseau", "ligne", "numero", "nom", "type", "transporteur"], lignes),
            ("dessertes.csv", "Paires arrêt-ligne", ["reseau", "arret", "ligne"], dessertes)):
        chemin = dossier / nom
        ecrire_csv(chemin, entete, contenu)
        fichiers.append(Fichier(c["id"], chemin, f"{a['portail']}/api/datasets", sha256(chemin),
                                chemin.stat().st_size, f"{titre} : {len(contenu)} lignes"))
    return fichiers


# --------------------------------------------------------------------------- géométrie


def _dans(x: float, y: float, anneau) -> bool:
    dedans, j = False, len(anneau) - 1
    for i in range(len(anneau)):
        (xi, yi), (xj, yj) = anneau[i][:2], anneau[j][:2]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            dedans = not dedans
        j = i
    return dedans


def _distance(x: float, y: float, anneau) -> float:
    """Distance approchée en mètres du point au bord de l'anneau (projection locale)."""
    kx, ky = 111320 * math.cos(math.radians(y)), 110540
    meilleure = math.inf
    for (x1, y1), (x2, y2) in zip((p[:2] for p in anneau), (p[:2] for p in anneau[1:]), strict=False):
        px, py, vx, vy = (x - x1) * kx, (y - y1) * ky, (x2 - x1) * kx, (y2 - y1) * ky
        t = max(0.0, min(1.0, (px * vx + py * vy) / ((vx * vx + vy * vy) or 1)))
        meilleure = min(meilleure, math.hypot(px - t * vx, py - t * vy))
    return meilleure


class Contours:
    """Polygones des communes du département, pour placer un point et trouver les limites proches."""

    def __init__(self, geometries: dict[str, dict]):
        self.polygones = []
        for code, g in sorted(geometries.items()):
            for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
                xs, ys = [q[0] for q in p[0]], [q[1] for q in p[0]]
                self.polygones.append((code, (min(xs), min(ys), max(xs), max(ys)), p))

    def placer(self, x: float, y: float) -> tuple[str | None, set[str]]:
        """Commune qui contient le point, et communes dont la limite passe à moins de `LIMITE` mètres."""
        marge = LIMITE / 70000  # degrés, large
        commune, proches = None, set()
        for code, (x0, y0, x1, y1), p in self.polygones:
            if not (x0 - marge <= x <= x1 + marge and y0 - marge <= y <= y1 + marge):
                continue
            if commune is None and _dans(x, y, p[0]) and not any(_dans(x, y, t) for t in p[1:]):
                commune = code
            if any(_distance(x, y, a) < LIMITE for a in p):
                proches.add(code)
        return commune, proches


# --------------------------------------------------------------------------- lecture


def _cle_ligne(numero: str):
    return [(0, int(m), "") if m.isdigit() else (1, 0, m) for m in re.findall(r"\d+|\D+", numero or "")]


class TransportsPublics:
    """Réseaux, arrêts et lignes de chaque commune du département, d'après les horaires publiés."""

    def __init__(self, con):
        import json

        from .chargement import existe  # chargement importe l'acquisition, qui importe ce module

        self.reseaux: dict[str, dict] = {}
        self.lignes: dict[tuple[str, str], dict] = {}
        # commune → réseau → {"arrets": noms, "lignes": identifiants, "gares": nom → {"modes", "lignes"}}
        self.ici: dict[str, dict[str, dict]] = defaultdict(lambda: defaultdict(
            lambda: {"arrets": set(), "lignes": set(),
                     "gares": defaultdict(lambda: {"modes": set(), "lignes": set()})}))
        self.limites: dict[str, int] = defaultdict(int)  # commune → arrêts proches de sa limite, placés ailleurs
        self.gares: set[str] = set()  # réseaux dont les arrêts se rattachent à des gares
        if not existe(con, "brut_S355") or not existe(con, "brut_S002"):
            return
        for r in _lignes(con, "reseaux.csv", ["reseau", "titre", "offre", "type_transport", "aom", "aom_siren",
                                               "aom_region", "licence", "page", "debut", "fin"]):
            self.reseaux[r["reseau"]] = r
        for r in _lignes(con, "lignes.csv", ["reseau", "ligne", "numero", "nom", "type", "transporteur"]):
            self.lignes[(r["reseau"], r["ligne"])] = r
        desserte: dict[tuple[str, str], set[str]] = defaultdict(set)
        for r in _lignes(con, "dessertes.csv", ["reseau", "arret", "ligne"]):
            desserte[(r["reseau"], r["arret"])].add(r["ligne"])
        contours = Contours({c: json.loads(g) for c, g in con.execute("SELECT code, geometrie FROM brut_S002")
                             .fetchall()})
        if not contours.polygones:
            return
        x0 = min(b[0] for _, b, _ in contours.polygones)
        y0 = min(b[1] for _, b, _ in contours.polygones)
        x1 = max(b[2] for _, b, _ in contours.polygones)
        y1 = max(b[3] for _, b, _ in contours.polygones)
        for r in _lignes(con, "arrets.csv", ["reseau", "arret", "nom", "lat", "lon", "gare"]):
            try:
                x, y = float(r["lon"]), float(r["lat"])
            except (TypeError, ValueError):
                continue
            if not (x0 <= x <= x1 and y0 <= y <= y1):
                continue
            commune, proches = contours.placer(x, y)
            for autre in proches - {commune}:
                self.limites[autre] += 1
            if commune is None:
                continue
            ici = self.ici[commune][r["reseau"]]
            lignes = desserte.get((r["reseau"], r["arret"]), set())
            ici["arrets"].add(r["nom"])
            ici["lignes"] |= lignes
            if r["gare"]:  # point d'arrêt d'une gare : le mode est dans l'identifiant de la SNCF
                self.gares.add(r["reseau"])
                m = MODE_SNCF.fullmatch(r["arret"])
                gare = ici["gares"][r["nom"]]
                gare["lignes"] |= lignes
                if m:
                    gare["modes"].add(m.group(1))

    def nom(self, reseau: str) -> str:
        r = self.reseaux[reseau]
        return r["offre"] or r["titre"]

    def designation(self, reseau: str) -> str:
        """« Divia, transport collectif urbain » : le nom commercial de l'offre et son type, tels que la fiche du jeu
        les donne."""
        r = self.reseaux[reseau]
        quoi = r["type_transport"][:1].lower() + r["type_transport"][1:] if r["type_transport"] else ""
        return ", ".join(x for x in (self.nom(reseau), quoi) if x)

    def par_gare(self, reseau: str) -> bool:
        """Réseau dont les arrêts se rattachent à des gares (la SNCF) : montré gare par gare."""
        return reseau in self.gares

    def presents(self, codes: list[str]) -> list[str]:
        """Réseaux qui ont au moins un arrêt dans l'une des communes, par nom."""
        return sorted({r for c in codes for r in self.ici.get(c, {})}, key=lambda r: (self.nom(r), r))

    def tous(self) -> str:
        return _et(sorted(self.nom(r) for r in self.reseaux))

    def annees(self, reseaux: list[str]) -> str | None:
        """Années couvertes par les horaires des réseaux (« 2025-2027 »)."""
        a = sorted({x[:4] for r in reseaux for x in (self.reseaux[r]["debut"], self.reseaux[r]["fin"]) if x})
        return None if not a else a[0] if len(a) == 1 else f"{a[0]}-{a[-1]}"

    def note(self, reseaux: list[str]) -> str:
        validite = " ; ".join(f"{self.nom(r)} {p}" for r in reseaux if (p := self.periode(r)))
        return ("Arrêts et lignes des horaires que chaque réseau publie sur le point d'accès national "
                f"transport.data.gouv.fr{f' (valables : {validite})' if validite else ''}. Un arrêt est placé dans une "
                "commune d'après sa position et les contours des communes, simplifiés à 100 m : un arrêt situé à moins "
                "de 100 m d'une limite peut être compté chez la voisine. Toutes les lignes publiées comptent, services "
                "scolaires, à la demande ou réservés compris ; le transporteur est celui que nomme le fichier des "
                "horaires.")

    def gares_en_mots(self, reseau: str, codes: list[str]) -> list[tuple[str, str]]:
        """(gare, « Car TER, TGV INOUI et Train TER · 4 lignes : … ») pour chaque gare ou arrêt du réseau."""
        sortie = []
        for c in codes:
            for nom, g in sorted(self.ici.get(c, {}).get(reseau, {}).get("gares", {}).items()):
                modes = _et(sorted(g["modes"]))
                sortie.append((nom, " · ".join(x for x in (modes, self.lignes_en_mots(reseau, g["lignes"], True)) if x)))
        return sorted(sortie)

    def periode(self, reseau: str) -> str | None:
        from .mobilite import date_en_mots

        r = self.reseaux[reseau]
        if r["debut"] and r["fin"]:
            return f"du {date_en_mots(r['debut'])} au {date_en_mots(r['fin'])}"
        return None

    def transporteurs(self, reseau: str, lignes) -> list[str]:
        return sorted({self.lignes[(reseau, x)]["transporteur"] for x in lignes
                       if (reseau, x) in self.lignes and self.lignes[(reseau, x)]["transporteur"]})

    def lignes_en_mots(self, reseau: str, lignes, noms: bool = False) -> str:
        """« 3 lignes : 101, 104 et 150 (à la demande) », ou le seul nombre au-delà de `NOMMEES`."""
        connues = sorted((self.lignes[(reseau, x)] for x in lignes if (reseau, x) in self.lignes),
                         key=lambda r: (_cle_ligne(r["numero"]), r["nom"]))
        tad = sum(1 for r in connues if r["type"] == TAD)
        n = f"{len(connues)} ligne{'s' if len(connues) > 1 else ''}"
        if len(connues) > NOMMEES:
            return n + (f", dont {tad} à la demande" if tad else "")
        etiquettes = []
        for r in connues:
            e = (r["nom"] if noms else r["numero"]) or r["numero"] or r["nom"]
            if e and e.strip(" -"):
                etiquettes.append(e + (" (à la demande)" if r["type"] == TAD else ""))
        etiquettes = list(dict.fromkeys(etiquettes))
        return n + (f" : {_et(etiquettes)}" if etiquettes else "")

    def desservies(self, reseau: str, codes: list[str]) -> list[str]:
        return [c for c in codes if reseau in self.ici.get(c, {})]

    def proches(self, codes: list[str]) -> int:
        return sum(self.limites.get(c, 0) for c in codes)


def _et(mots: list[str]) -> str:
    return " et ".join([", ".join(mots[:-1]), mots[-1]]) if len(mots) > 1 else "".join(mots)


def _lignes(con, fichier: str, colonnes: list[str]) -> list[dict]:
    choix = ", ".join(f'"{c}"' for c in colonnes)
    return [dict(zip(colonnes, ("" if v is None else v for v in x), strict=True)) for x in con.execute(
        f"SELECT {choix} FROM brut_S355 WHERE fichier LIKE '%{fichier}' ORDER BY ALL").fetchall()]
