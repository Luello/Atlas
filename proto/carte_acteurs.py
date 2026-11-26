"""Acteurs et lieux posés sur la carte d'accueil, par grand thème (demande de T du 18 novembre au soir).

« Les points d'intérêt doivent être liés à la thématique, et avoir des fenêtres dédiées […] ; rien ne doit être proposé
au hasard, sans pouvoir être justifié et approfondi. » Le registre `contenus/acteurs-carte.yaml` (proposition à valider)
donne à chaque type de lieu sa forme, sa famille, son ressort, ses thèmes et sa mission. Trois sources :

- l'annuaire de l'administration (S344) : organismes publics, à la position publiée, avec les communes que l'annuaire
  leur rattache ;
- le répertoire SIRENE (S347) : établissements employeurs des personnes morales, à la position publiée par l'INSEE ;
- les horaires publiés (S355) : gares, et les lignes qui les desservent.

Chaque position est contrôlée contre la commune déclarée, à `patrimoine.TOLERANCE_M` près, comme les monuments : un lieu
hors de sa commune n'est pas posé, et le bilan le compte. Rien de personnel (RG31) : ni entrepreneur individuel, ni
unité à diffusion restreinte (leur dénomination et leur position sont vidées dès l'acquisition), aucune adresse de
courriel. Aucun classement (RG20) : la tranche d'effectif choisit seulement ce qui se voit de loin.

Fichiers :
- `cartes/acteurs.json` : registre, organismes et gares (positions), bilan et sources ; lu avec la carte ;
- `cartes/employeurs/<thème>.json` : employeurs d'un thème (positions), demandé à l'ouverture du thème ;
- `cartes/acteurs/<code>.json` : fiches détaillées des lieux d'une commune, demandées à l'ouverture d'une fenêtre ; les
  employeurs d'une commune très fournie sont répartis en paquets (`<code>-<n>.json`), d'après leur SIRET.
"""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from . import cartographie, patrimoine
from .chargement import existe
from .config import CONFIG
from .etat_des_lieux import ANNUAIRE_ENTREPRISES, TRANCHES, horaires
from .fichiers import lire_texte
from .politiques import _adresse_annuaire, _premier, _site
from .transports import MODE_SNCF, TransportsPublics

REGISTRE = CONFIG.racine / "contenus" / "acteurs-carte.yaml"
# Sections de la NAF rév. 2 par divisions (nomenclature de l'INSEE).
SECTIONS_NAF = {"A": (1, 3), "B": (5, 9), "C": (10, 33), "D": (35, 35), "E": (36, 39), "F": (41, 43), "G": (45, 47),
                "H": (49, 53), "I": (55, 56), "J": (58, 63), "K": (64, 66), "L": (68, 68), "M": (69, 75), "N": (77, 82),
                "O": (84, 84), "P": (85, 85), "Q": (86, 88), "R": (90, 93), "S": (94, 96), "T": (97, 98), "U": (99, 99)}
CATEGORIES_ENTREPRISE = {"PME": "Petite ou moyenne entreprise", "ETI": "Entreprise de taille intermédiaire",
                         "GE": "Grande entreprise"}
PAQUET = 300  # fiches d'employeurs par fichier de détail, au plus (une commune très fournie en a plusieurs)
MARCHES_MONTRES = 5
SNCF = "horaires-sncf"


def registre(chemin: Path = REGISTRE) -> dict:
    return yaml.safe_load(lire_texte(chemin))


def section_naf(code: str | None) -> str | None:
    division = (code or "")[:2]
    if not division.isdigit():
        return None
    n = int(division)
    return next((s for s, (a, b) in SECTIONS_NAF.items() if a <= n <= b), None)


def forme_employeur(reg: dict, activite: str | None) -> str:
    s = section_naf(activite)
    return next((forme for forme, sections in reg["employeurs"]["sections"].items() if s in sections), "bureau")


def famille_employeur(categorie: str | None, ess: str | None) -> str:
    """Personne morale de droit public (catégorie juridique 7), économie sociale et solidaire, ou entreprise privée."""
    if (categorie or "").startswith("7"):
        return "employeur_public"
    return "employeur_ess" if ess == "O" else "employeur_prive"


def themes_employeur(reg: dict, activite: str | None, categorie: str | None) -> list[str]:
    e = reg["employeurs"]
    themes = list(e["themes"])
    for prefixe, liste in (e.get("themes_par_activite") or {}).items():
        if (activite or "").startswith(prefixe):
            themes += liste
    themes += (e.get("themes_par_categorie") or {}).get(categorie or "", [])
    ordre = list(reg["themes"])
    return sorted(set(themes), key=ordre.index)


def de_loin(reg: dict, tranche: str | None) -> bool:
    """Vu de loin : un établissement d'au moins la tranche du registre (d'après son code, jamais deviné)."""
    seuil = reg["employeurs"]["tranche_de_loin"]
    return bool(tranche and tranche.isdigit() and int(tranche) >= int(seuil))


def paquet(siret: str, n: int) -> int:
    return int(siret) % n if n > 1 else 0


class Placement:
    """Projection sur le fond publié, et contrôle d'une position contre la commune déclarée."""

    def __init__(self, con, departement: str):
        contours = {c: json.loads(g) for c, g in con.execute("SELECT code, geometrie FROM brut_S002").fetchall()}
        self.communes = patrimoine.Communes(contours)
        c = cartographie.cadre(contours)
        self.x0, self.y1, self.echelle = c["x0"], c["y1"], c["echelle"]
        self.noms = dict(con.execute("SELECT code, nom FROM ref_communes WHERE departement = ?",
                                     [departement]).fetchall())

    def fond(self, x: float, y: float) -> tuple[float, float]:
        return round((x - self.x0) * self.echelle, 1), round((self.y1 - y) * self.echelle, 1)

    def lambert(self, code: str | None, x: float, y: float) -> str | None:
        """La commune déclarée, si le point y tombe (à la tolérance près) ; sinon rien."""
        if code in self.noms and self.communes.distance(code, x, y) <= patrimoine.TOLERANCE_M:
            return code
        return None


def _position(adresse: str | None) -> tuple[tuple[float, float] | None, str | None]:
    """(longitude, latitude) et commune écrites de l'adresse géographique de l'annuaire."""
    try:
        liste = json.loads(adresse or "[]")
    except ValueError:
        return None, None
    for a in sorted(liste, key=lambda a: a.get("type_adresse") != "Adresse"):
        try:
            return (float(a["longitude"]), float(a["latitude"])), a.get("nom_commune")
        except (KeyError, TypeError, ValueError):
            continue
    return None, None


def _colonne(con, table: str, nom: str) -> str:
    noms = {r[0] for r in con.execute("SELECT column_name FROM information_schema.columns WHERE table_name = ?",
                                      [table]).fetchall()}
    return f'"{nom}"' if nom in noms else "NULL"


# --------------------------------------------------------------------------- organismes de l'annuaire
def organismes(con, reg: dict, place: Placement, epci_de: dict, arrondissement_de: dict) -> tuple[list, dict, dict]:
    """(lieux, fiches par commune, bilan). Un organisme est posé s'il a un type du registre et une position dans sa
    commune déclarée."""
    bilan = Counter()
    hors_registre = Counter()
    lieux, fiches = [], defaultdict(dict)
    if not existe(con, "brut_S344"):
        return lieux, fiches, {}
    ouverture = _colonne(con, "brut_S344", "plage_ouverture")
    hierarchie = _colonne(con, "brut_S344", "hierarchie")
    lignes = con.execute(
        f'SELECT id, nom, sigle, "pivot", code_insee_commune, adresse, telephone, site_internet, url_service_public, '
        f"siret, {ouverture}, {hierarchie} FROM brut_S344 ORDER BY id").fetchall()
    noms = {r[0]: ((r[1] or "").strip(), r[8]) for r in lignes}
    parents: dict[str, str] = {}
    enfants: dict[str, list[str]] = defaultdict(list)
    for r in lignes:
        try:
            liens = json.loads(r[11] or "[]")
        except ValueError:
            liens = []
        for x in liens if isinstance(liens, list) else []:
            if x.get("type_hierarchie") == "Service Fils" and x.get("service") in noms:
                enfants[r[0]].append(x["service"])
                parents[x["service"]] = r[0]
    for ident, nom, sigle, pivot, code, adresse, tel, site, fiche, siret, plages, _ in lignes:
        try:
            pivots = json.loads(pivot or "[]")
        except ValueError:
            pivots = []
        types = [p for p in pivots if p.get("type_service_local")]
        connu = next((p for p in types if p["type_service_local"] in reg["types"]), None)
        if connu is None:
            for p in types:
                hors_registre[p["type_service_local"]] += 1
            continue
        bilan["organismes"] += 1
        typ = connu["type_service_local"]
        lonlat, ville = _position(adresse)
        declares = [c for c in [code, *(connu.get("code_insee_commune") or [])] if c]
        commune, raison = patrimoine._placer(place.communes, place.noms, declares, [ville], lonlat)
        if commune is None or commune not in place.noms:
            bilan[raison if commune is None else "hors_departement"] += 1
            continue
        bilan["places"] += 1
        x, y = place.fond(*cartographie.lambert93(*lonlat))
        servies = sorted({c for c in connu.get("code_insee_commune") or [] if c in place.noms})
        lieux.append([ident, (nom or "").strip(), typ, x, y, commune, servies if len(servies) > 1 else None])
        perimetre = _perimetre(reg["types"][typ]["ressort"], commune, servies, epci_de, arrondissement_de)
        fiches[commune][ident] = {k: v for k, v in {
            "sigle": (sigle or "").strip() or None,
            "adresse": _adresse_annuaire(adresse), "horaires": horaires(plages), "telephone": _premier(tel),
            "site": _site(_premier(site)), "fiche": fiche or None, "siret": (siret or "").strip() or None,
            "perimetre": perimetre,
            "parent": {"nom": noms[parents[ident]][0], "fiche": noms[parents[ident]][1]} if ident in parents else None,
            "services": [{"nom": noms[e][0], "fiche": noms[e][1]} for e in sorted(enfants.get(ident, []),
                                                                                  key=lambda e: noms[e][0])],
        }.items() if v}
    lieux.sort(key=lambda r: r[0])
    return lieux, fiches, dict(bilan) | {"types_hors_registre": dict(sorted(hors_registre.items()))}


def _perimetre(ressort: str, commune: str, servies: list[str], epci_de: dict, arrondissement_de: dict) -> dict:
    """Périmètre montré sur la carte : les communes que l'annuaire rattache au service quand il en donne plusieurs ;
    sinon celui de son ressort (commune, intercommunalité, arrondissement, département). Rien n'est tracé pour un
    ressort que l'annuaire ne publie pas."""
    if len(servies) > 1:
        return {"codes": servies, "origine": "annuaire"}
    if ressort == "commune":
        return {"codes": [commune], "origine": "ressort"}
    if ressort == "epci" and epci_de.get(commune):
        return {"epci": epci_de[commune], "origine": "ressort"}
    if ressort == "arrondissement" and arrondissement_de.get(commune):
        a = arrondissement_de[commune]
        return {"codes": sorted(c for c, x in arrondissement_de.items() if x == a), "origine": "ressort"}
    if ressort in ("departement", "departements", "region"):
        return {"departement": True, "origine": "ressort"}
    return {"origine": "non_publie"}


# --------------------------------------------------------------------------- gares
def gares(con, place: Placement) -> tuple[list, dict]:
    """Gares voyageurs (points d'arrêt de la SNCF regroupés par gare), et leurs lignes d'après les horaires."""
    lieux, fiches = [], defaultdict(dict)
    if not existe(con, "brut_S355"):
        return lieux, fiches
    tp = TransportsPublics(con)
    groupes: dict[str, dict] = {}
    for gare, nom, lat, lon, arret in con.execute(
            "SELECT gare, nom, lat, lon, arret FROM brut_S355 WHERE fichier LIKE '%arrets.csv' AND reseau = ? "
            "AND coalesce(gare, '') <> '' ORDER BY gare, arret", [SNCF]).fetchall():
        try:
            lon_, lat_ = float(lon), float(lat)
        except (TypeError, ValueError):
            continue
        g = groupes.setdefault(gare, {"nom": nom, "lon": [], "lat": [], "modes": set()})
        g["lon"].append(lon_), g["lat"].append(lat_)
        m = MODE_SNCF.fullmatch(arret or "")
        if m:
            g["modes"].add(m.group(1))
    for ident, g in sorted(groupes.items()):
        lon_, lat_ = sum(g["lon"]) / len(g["lon"]), sum(g["lat"]) / len(g["lat"])
        xl, yl = cartographie.lambert93(lon_, lat_)
        commune = place.communes.contenant(xl, yl)
        if commune not in place.noms:
            continue
        x, y = place.fond(xl, yl)
        cle = "gare:" + ident.split(":")[-1]
        lieux.append([cle, g["nom"], "gare", x, y, commune, None])
        ici = tp.ici.get(commune, {}).get(SNCF, {}).get("gares", {}).get(g["nom"], {})
        lignes = sorted((tp.lignes[(SNCF, x)] for x in ici.get("lignes", ()) if (SNCF, x) in tp.lignes),
                        key=lambda r: (r["numero"], r["nom"]))
        fiches[commune][cle] = {
            "modes": sorted(g["modes"]),
            "lignes": [{"numero": r["numero"], "nom": r["nom"]} for r in lignes if (r["nom"] or "").strip(" -")],
            "reseau": tp.designation(SNCF) if SNCF in tp.reseaux else None,
            "periode": tp.periode(SNCF) if SNCF in tp.reseaux else None,
            "perimetre": {"origine": "non_publie"},
        }
    return lieux, fiches


# --------------------------------------------------------------------------- employeurs
def employeurs(con, reg: dict, place: Placement) -> tuple[list, dict, dict, dict]:
    """(lieux, fiches par commune, libellés des activités, bilan). Établissements actifs et employeurs des personnes
    morales nommées (dénomination vide à l'acquisition pour les autres), à la position publiée par l'INSEE."""
    if not existe(con, "brut_S347"):
        return [], {}, {}, {}
    if _colonne(con, "brut_S347", "x_lambert") == "NULL":
        return [], {}, {}, {}
    activites = dict(con.execute("SELECT CAST(code_activite AS VARCHAR), libelle_activite FROM brut_S347 "
                                 "WHERE fichier LIKE '%activites.csv'").fetchall())
    categories = dict(con.execute("SELECT CAST(code_categorie AS VARCHAR), libelle_categorie FROM brut_S347 "
                                  "WHERE fichier LIKE '%categories_juridiques.csv'").fetchall())
    acheteurs = dict(con.execute("SELECT CAST(siren AS VARCHAR), denomination FROM brut_S347 "
                                 "WHERE fichier LIKE '%unites_legales.csv' AND coalesce(denomination, '') <> ''")
                     .fetchall())
    marches = _marches(con, acheteurs)
    bilan = Counter()
    lieux, fiches = [], defaultdict(dict)
    for (siret, siren, code, siege, activite, tranche, annee, creation, enseigne, x, y, nom, sigle, categorie, ess,
         taille) in con.execute("""
            SELECT CAST(e.siret AS VARCHAR), CAST(e.siren AS VARCHAR), CAST(e.code_commune AS VARCHAR), e.siege,
                   e.activite, lpad(CAST(e.tranche_effectifs AS VARCHAR), 2, '0'), CAST(e.annee_effectifs AS VARCHAR),
                   CAST(e.date_creation AS VARCHAR), e.enseigne, e.x_lambert, e.y_lambert, u.denomination, u.sigle,
                   CAST(u.categorie_juridique AS VARCHAR), u.ess, u.categorie_entreprise
            FROM brut_S347 e JOIN brut_S347 u ON u.siren = e.siren AND u.fichier LIKE '%unites_legales.csv'
            WHERE e.fichier LIKE '%etablissements.csv' AND e.etat = 'A' AND e.employeur = 'O'
              AND coalesce(u.denomination, '') <> '' AND coalesce(u.categorie_juridique, '') <> '1000'
            ORDER BY 1""").fetchall():
        bilan["employeurs"] += 1
        try:
            xl, yl = float(x), float(y)
        except (TypeError, ValueError):
            bilan["sans_coordonnees"] += 1
            continue
        commune = place.lambert(code, xl, yl)
        if commune is None:
            bilan["hors_commune"] += 1
            continue
        bilan["places"] += 1
        px, py = place.fond(xl, yl)
        nom = nom.strip() + (f" ({sigle.strip()})" if (sigle or "").strip() else "")
        enseigne = (enseigne or "").strip()
        enseigne = enseigne if enseigne and enseigne.lower() not in nom.lower() else None
        t = tranche if tranche in TRANCHES else None
        lieux.append([siret, nom, px, py, commune, forme_employeur(reg, activite), famille_employeur(categorie, ess),
                      t, activite, enseigne, themes_employeur(reg, activite, categorie)])
        annee = (annee or "").split(".")[0]
        fiches[commune][siret] = {k: v for k, v in {
            "siege": siege == "O", "creation": (creation or "")[:10] or None,
            "effectif": TRANCHES.get(t) if t else None, "effectif_annee": annee if t and annee else None,
            "categorie_juridique": categories.get(categorie) or categorie,
            "categorie_entreprise": CATEGORIES_ENTREPRISE.get(taille or ""), "ess": ess == "O",
            "marches": marches.get(siret),
            "lien": f"{ANNUAIRE_ENTREPRISES}/{siren}",
        }.items() if v is not None and v != ""}
    utilisees = {r[8] for r in lieux if r[8]}
    return lieux, fiches, {k: activites[k] for k in sorted(utilisees) if k in activites}, dict(bilan)


def _marches(con, acheteurs: dict) -> dict:
    """Marchés publics remportés, par SIRET du titulaire : les plus récents d'abord, l'acheteur nommé quand le répertoire
    le connaît."""
    if not existe(con, "brut_S352"):
        return {}
    par_titulaire: dict[str, list] = defaultdict(list)
    for _ident, acheteur, objet, montant, date, *titulaires in con.execute(
            "SELECT id, acheteur_siret, objet, montant, date_notification, titulaire_1, type_titulaire_1, titulaire_2, "
            "type_titulaire_2, titulaire_3, type_titulaire_3 FROM brut_S352 WHERE fichier LIKE '%marches.csv' "
            "ORDER BY date_notification DESC, id").fetchall():
        for t, typ in zip(titulaires[::2], titulaires[1::2], strict=True):
            if t and typ == "SIRET":
                try:
                    m = float(str(montant).replace(",", "."))
                except (TypeError, ValueError):
                    m = 0.0
                par_titulaire[t].append({k: v for k, v in {
                    "date": (date or "")[:10] if (date or "")[:4] >= "2016" else None,
                    "objet": " ".join((objet or "").split()) or None,
                    "acheteur": acheteurs.get((acheteur or "")[:9]),
                    "montant": round(m) if m > 0 else None}.items() if v})
    return {s: {"nombre": len(x), "derniers": x[:MARCHES_MONTRES]} for s, x in par_titulaire.items()}


# --------------------------------------------------------------------------- publication
def publier(con, sortie: Path, departement: str, sources: dict, verrou: dict, ecrire, chemin: Path = REGISTRE) -> dict:
    if not existe(con, "brut_S002"):
        return {}
    reg = registre(chemin)
    place = Placement(con, departement)
    communes = con.execute("SELECT code, epci, arrondissement FROM ref_communes WHERE departement = ? ORDER BY code",
                           [departement]).fetchall()
    epci_de = {c: e for c, e, _ in communes}
    arrondissement_de = {c: a for c, _, a in communes}
    noms_arrondissements = dict(con.execute("SELECT code, nom FROM ref_arrondissements").fetchall())
    org, fiches, bilan_org = organismes(con, reg, place, epci_de, arrondissement_de)
    gar, fiches_gares = gares(con, place)
    emp, fiches_emp, activites, bilan_emp = employeurs(con, reg, place)
    utilisees = [s for s, oui in (("S344", org), ("S355", gar), ("S347", emp)) if oui and s in sources]
    ecrire(sortie / "cartes" / "acteurs.json", {
        "statut": reg["statut"],
        "familles": reg["familles"], "formes": reg["formes"], "ressorts": reg["ressorts"], "themes": reg["themes"],
        "types": reg["types"]
        | {"gare": {k: reg["gares"][k] for k in ("famille", "forme", "ressort", "themes", "mission", "source")}},
        "employeurs": {k: reg["employeurs"][k] for k in ("themes", "mission", "source")}
        | {"de_loin": TRANCHES.get(reg["employeurs"]["tranche_de_loin"], "").split(" à ")[0],
           "tranche_de_loin": int(reg["employeurs"]["tranche_de_loin"]),
           "communes": TRANCHES.get(reg["employeurs"]["tranche_communes"], "").split(" à ")[0],
           "tranche_communes": int(reg["employeurs"]["tranche_communes"]),
           "themes_par_activite": reg["employeurs"].get("themes_par_activite") or {},
           "themes_par_categorie": reg["employeurs"].get("themes_par_categorie") or {}},
        "patrimoine": reg["patrimoine"],
        # r : communes que l'annuaire rattache au service, quand il en donne plusieurs (sinon le ressort du type).
        "colonnes": ["id", "n", "k", "x", "y", "c", "r"],
        "lieux": org + gar,
        "employeurs_themes": [t for t in reg["themes"] if any(t in r[10] for r in emp)],
        "arrondissements": {"communes": {c: a for c, a in arrondissement_de.items() if a},
                            "noms": {a: noms_arrondissements[a] for a in sorted(set(arrondissement_de.values()))
                                     if a in noms_arrondissements}},
        "sources": [{**{k: sources[s][k] for k in ("id", "nom", "producteur", "licence")},
                     "acquis_le": (verrou.get(s, {}).get("acquis_le") or "")[:10] or None} for s in utilisees],
        "bilan": {"organismes": bilan_org, "employeurs": bilan_emp, "gares": len(gar)},
        "tolerance_m": patrimoine.TOLERANCE_M,
    })
    # Employeurs : un fichier par thème, demandé à son ouverture ; colonnes nommées une fois, famille par son rang dans
    # `familles`, forme et libellé par le code d'activité (tableaux compacts : le fichier n'est lu que par la carte).
    par_commune = Counter(r[4] for r in emp)
    paquets = {c: math.ceil(n / PAQUET) for c, n in sorted(par_commune.items()) if n > PAQUET}
    familles = ["employeur_prive", "employeur_public", "employeur_ess"]
    for theme in reg["themes"]:
        # th : thèmes de l'employeur au-delà de ceux de tous les employeurs (son activité, sa catégorie juridique).
        liste = [[r[0], r[1], r[2], r[3], r[4], familles.index(r[6]), int(r[7]) if r[7] else None, r[8], r[9],
                  [x for x in r[10] if x not in reg["employeurs"]["themes"]] or None]
                 for r in emp if theme in r[10]]
        if liste:
            codes = {r[7] for r in liste}
            ecrire(sortie / "cartes" / "employeurs" / f"{theme}.json", {
                "colonnes": ["id", "n", "x", "y", "c", "fam", "t", "a", "e", "th"], "familles": familles,
                "lieux": liste, "paquets": paquets,
                "activites": {k: [activites.get(k), forme_employeur(reg, k)] for k in sorted(c for c in codes if c)}})
    # Fiches détaillées, par commune : organismes et gares dans `<code>.json`, employeurs en paquets au besoin.
    for code in sorted(set(fiches) | set(fiches_gares) | set(fiches_emp)):
        n = paquets.get(code, 1)
        lieux_emp = fiches_emp.get(code, {})
        ecrire(sortie / "cartes" / "acteurs" / f"{code}.json", {
            "organismes": fiches.get(code, {}) | fiches_gares.get(code, {}),
            "employeurs": lieux_emp if n == 1 else {}})
        for k in range(n if n > 1 else 0):
            ecrire(sortie / "cartes" / "acteurs" / f"{code}-{k}.json",
                   {"employeurs": {s: x for s, x in lieux_emp.items() if paquet(s, n) == k}})
    return {"organismes": len(org), "gares": len(gar), "employeurs": len(emp)}
