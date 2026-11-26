"""Maquette de la carte tactique (onglet « Territoire »), sur données réelles.

Une planche : « Accueillir une activité économique » sur la CC du Montbardois, à trois échelles (département,
intercommunalité, commune de Montbard). Tout ce que montre la maquette est lu dans les fiches publiées
(`donnees/sorties/site`) et dans l'entrepôt ; ce qui manque est signalé « à charger », jamais inventé.

    python propositions/maquette_carte_tactique.py

écrit `propositions/maquette-carte-tactique.html` à partir du gabarit voisin. La note qui l'accompagne :
`propositions/carte-tactique.md`.
"""

from __future__ import annotations

import json
import math
import re
import sys
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

import duckdb  # noqa: E402
import yaml  # noqa: E402

from proto.cartographie import lambert93  # noqa: E402
from proto.fichiers import ecrire_texte, lire_texte  # noqa: E402

SITE = RACINE / "donnees" / "sorties" / "site"
ENTREPOT = RACINE / "donnees" / "entrepot.duckdb"
GABARIT = Path(__file__).with_name("maquette_carte_tactique.gabarit.html")
SORTIE = Path(__file__).with_name("maquette-carte-tactique.html")

EPCI = "242101491"
COMMUNE = "21425"
# Sièges hors du département : coordonnées géographiques de la ville (WGS84), pour placer l'acteur au bord de la
# carte, du côté de son siège.
VILLES_HORS = {"Besançon": (6.0243, 47.2380)}


def lire_json(chemin: Path):
    return json.loads(lire_texte(chemin))


def cle(nom: str) -> str:
    nom = unicodedata.normalize("NFD", nom.lower())
    return re.sub(r"[^a-z]", "", "".join(c for c in nom if unicodedata.category(c) != "Mn"))


# --------------------------------------------------------------------------- fond et projection
def calage(fond: dict, con) -> dict:
    """Retrouve le passage Lambert-93 → unités du fond publié (origine x0, y1 ; échelle) à partir des monuments, dont
    on connaît à la fois les coordonnées géographiques (base Mérimée) et la position sur le fond (lieux.json)."""
    echelle = 1 / fond["metres_par_unite"]
    lieux = lire_json(SITE / "cartes" / "lieux.json")
    pos = {l[0]: (l[6], l[7]) for l in lieux["lieux"] if l[6] is not None}
    rangs = con.execute(
        "select Reference, coordonnees_au_format_WGS84 from brut_S331 "
        "where Departement_format_numerique = '21' and coordonnees_au_format_WGS84 is not null").fetchall()
    x0s, y1s = [], []
    for ref, coord in rangs:
        if ref in pos:
            lat, lon = (float(v) for v in coord.split(","))
            X, Y = lambert93(lon, lat)
            x0s.append(X - pos[ref][0] / echelle)
            y1s.append(Y + pos[ref][1] / echelle)
    x0s.sort(), y1s.sort()
    return {"x0": x0s[len(x0s) // 2], "y1": y1s[len(y1s) // 2], "echelle": echelle, "n": len(x0s)}


def projeter(cal: dict, lon: float, lat: float) -> tuple[float, float]:
    X, Y = lambert93(lon, lat)
    return round((X - cal["x0"]) * cal["echelle"], 1), round((cal["y1"] - Y) * cal["echelle"], 1)


def boite_chemin(d: str) -> tuple[float, float, float, float]:
    """Boîte d'un chemin SVG du fond (coordonnées relatives après un « M » absolu)."""
    xs, ys = [], []
    for sous in re.findall(r"M[^M]+", d):
        nombres = [int(n) for n in re.findall(r"-?\d+", sous)]
        x, y = nombres[0], nombres[1]
        xs.append(x), ys.append(y)
        for i in range(2, len(nombres) - 1, 2):
            x, y = x + nombres[i], y + nombres[i + 1]
            xs.append(x), ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def vue(boites: list[tuple], marge: float = 0.12) -> list[float]:
    x0, y0 = min(b[0] for b in boites), min(b[1] for b in boites)
    x1, y1 = max(b[2] for b in boites), max(b[3] for b in boites)
    w, h = x1 - x0, y1 - y0
    return [round(x0 - w * marge), round(y0 - h * marge), round(w * (1 + 2 * marge)), round(h * (1 + 2 * marge))]


# --------------------------------------------------------------------------- lignes des fiches
def lignes(fiche: dict) -> list[dict]:
    return [dict(l, bloc=b["id"]) for b in fiche.get("etat_des_lieux", []) for l in b["lignes"]]


def ligne(fiche: dict, source: str, motif: str = "") -> dict | None:
    for l in lignes(fiche):
        if l.get("source") == source and motif in l["texte"]:
            return l
    return None


def item(registre: str, l: dict | None, **extra) -> dict | None:
    if not l:
        return None
    sortie = {"registre": registre, "texte": l["texte"], "source": l.get("source"), "periode": l.get("periode")}
    if l.get("liste"):
        sortie["liste"] = [{"nom": x["nom"], "detail": x.get("detail"), "lien": x.get("lien")} for x in l["liste"]]
    if l.get("note"):
        sortie["note"] = l["note"]
    sortie.update(extra)
    return sortie


def a_charger(registre: str, texte: str, source: str) -> dict:
    return {"registre": registre, "texte": texte, "source": None, "a_charger": source}


# --------------------------------------------------------------------------- acteurs
FAMILLES = {
    "Région": "region", "Département": "departement", "Commune": "commune", "Communauté de communes": "epci",
    "Service de l'État": "etat", "Juridiction financière": "etat", "Comptable public (DGFiP)": "etat",
    "Pôle d'équilibre territorial et rural": "syndicat", "Syndicat mixte fermé": "syndicat",
    "Chambre de commerce et d'industrie": "consulaire", "Mission locale": "association",
    "Association déclarée": "association",
}
MONOGRAMMES = {
    "region": "RÉG", "departement": "DÉP", "prefecture": "PRÉF", "drfip": "DGFiP", "crc": "CRC",
    "g:242101491": "CCM", "c:21425": "MTB", "g:200048544": "PETR", "g:200084770": "SESAM", "g:200049922": "SIE",
    "s:c1fb2098-676b-40dc-99c5-d02830c8afa0": "CCI", "s:b653bba9-cb6b-4428-a8ce-b56c5286e77a": "ML",
    "u:444608442": "ENE", "u:444786511": "GRDF", "u:412280737": "SNCF", "dmv": "DMV", "framatome": "FRA",
    "u:381662055": "ML",
}
# Liens entre acteurs que la maquette trace sur la carte quand on sélectionne l'un d'eux. Chacun dit sa nature
# (déclaré dans un registre, ou prévu par la loi) et sa source.
LIENS = [
    ("c:21425", "g:242101491", "membre de", "membre", "declare", "S342"),
    ("g:242101491", "g:200048544", "adhère à (SCoT)", "adhère (SCoT)", "declare", "S342"),
    ("g:242101491", "g:200084770", "adhère à (eau)", "adhère (eau)", "declare", "S342"),
    ("region", "g:242101491", "fixe le régime des aides aux entreprises dans lequel intervient", "régime des aides",
     "legal", "droit"),
    ("prefecture", "g:242101491", "contrôle la légalité des actes de", "légalité", "legal", "droit"),
    ("prefecture", "c:21425", "contrôle la légalité des actes de", "légalité", "legal", "droit"),
    ("crc", "g:242101491", "contrôle les comptes de", "comptes", "legal", "droit"),
    ("crc", "c:21425", "contrôle les comptes de", "comptes", "legal", "droit"),
    ("drfip", "g:242101491", "tient les comptes (comptable public) de", "comptable", "legal", "droit"),
    ("drfip", "c:21425", "tient les comptes (comptable public) de", "comptable", "legal", "droit"),
]


def construire_acteurs(commun: dict, montbard: dict, cc: dict, fond_communes: dict, cal: dict) -> list[dict]:
    noms = {cle(c["n"]): code for code, c in fond_communes.items()}
    tous = dict(commun["acteurs"])
    tous.update(cc["acteurs"])
    tous.update(montbard["acteurs"])
    chaines = {p["id"]: p["chaine"] for p in montbard["politiques"]}
    acteurs: dict[str, dict] = {}

    def acteur(ident: str, nom: str | None = None, nature: str | None = None) -> dict:
        if ident not in acteurs:
            a = tous.get(ident, {})
            nature = nature or a.get("nature", "")
            famille = FAMILLES.get(nature)
            if famille is None:
                famille = "entreprise" if ident.startswith("u:") or ident in ("dmv", "framatome") else "etat"
            if ident in ("u:444608442", "u:444786511", "u:412280737"):
                famille = "operateur"
            contact = a.get("contact") or {}
            ville = None
            m = re.search(r"\b\d{5}\s+(.+)$", contact.get("adresse", ""))
            if m:
                ville = m.group(1).strip()
            elif a.get("detail"):
                ville = a["detail"].rsplit("·", 1)[-1].strip()
            siege = {"ville": ville}
            if ville and cle(ville) in noms:
                code = noms[cle(ville)]
                siege.update(commune=code, x=fond_communes[code]["x"], y=fond_communes[code]["y"], approche=True)
            elif ville in VILLES_HORS:
                x, y = projeter(cal, *VILLES_HORS[ville])
                siege.update(x=x, y=y, approche=True, hors_departement=True)
            acteurs[ident] = {
                "id": ident, "nom": nom or a.get("nom", ident), "nature": nature, "famille": famille,
                "court": MONOGRAMMES.get(ident, (nom or a.get("nom", "?"))[:3].upper()), "siege": siege,
                "contact": {k: v for k, v in contact.items() if k in ("adresse", "telephone", "site", "fiche", "courriel",
                                                                     "entreprise", "organigramme")},
                "roles": [], "personnes": [], "perimetre": [c for c in a.get("communes", []) if c in fond_communes],
                "membre_de": [], "page": a.get("page"),
            }
        return acteurs[ident]

    def role(ident: str, r: str, texte: str, source: str | None, fondement: str | None = None, politique: str = "",
             registre_muet: bool = False, periode: str | None = None) -> None:
        a = acteur(ident)
        a["roles"].append({"role": r, "texte": texte, "source": source, "fondement": fondement, "politique": politique,
                           "periode": periode, "registre_muet": registre_muet})

    def depuis_chaine(politique: str, garder) -> None:
        for r, elements in chaines[politique].items():
            for el in elements:
                ids = el.get("acteurs") or ([el["acteur"]] if el.get("acteur") else [])
                for ident in ids:
                    if not garder(ident, r, el):
                        continue
                    role(ident, r, el["texte"], el.get("source"), el.get("fondement"), politique,
                         periode=el.get("periode"))
                    for p in el.get("personnes") or []:
                        a = acteurs[ident]
                        if all(q["nom"] != p["nom"] for q in a["personnes"]):
                            a["personnes"].append(p)

    titre = {p["id"]: p["titre"] for p in montbard["politiques"]}
    # La compétence elle-même : la loi la donne à la communauté de communes ; le registre des groupements ne la
    # déclare pas pour ce territoire (défaut signalé dans la note, section 11).
    role("g:242101491", "competent",
         "Exerce de plein droit les actions de développement économique et la création, l'aménagement, l'entretien et "
         "la gestion des zones d'activité.", "droit", "article L. 5214-16 du code général des collectivités "
         "territoriales", "economie", registre_muet=True)
    soi = cc["liens"]["soi"]
    role("g:242101491", "decide", soi["texte"], soi["source"], politique="economie")
    depuis_chaine("economie", lambda i, r, el: i in ("region", "drfip", "s:c1fb2098-676b-40dc-99c5-d02830c8afa0",
                                                     "u:381662055"))
    depuis_chaine("urbanisme", lambda i, r, el: i in ("c:21425", "g:200048544", "prefecture") and r != "met_en_oeuvre")
    depuis_chaine("mobilite", lambda i, r, el: (i == "departement" and r in ("competent", "decide"))
                  or (i == "u:412280737"))
    depuis_chaine("eau", lambda i, r, el: i == "g:200084770" and r in ("competent", "decide"))
    depuis_chaine("energie", lambda i, r, el: i in ("g:200049922", "u:444786511"))
    for ident in ("crc",):
        for el in montbard["liens"]["etat"]:
            if el["acteur"] == ident:
                role(ident, "controle", el["texte"], el["source"], el.get("fondement"), "economie")
    # Enedis : présent dans l'intercommunalité (établissement à Fain-lès-Montbard).
    role("u:444608442", "met_en_oeuvre", "Distribution d'électricité : établissement actif sur le territoire.", "S347",
         politique="energie")
    # Les deux premiers employeurs de la commune, nommés par le répertoire SIRENE (personnes morales).
    employeurs = ligne(montbard_fiche, "S347")
    for e in (employeurs or {}).get("liste", [])[:2]:
        ident = "dmv" if e["nom"].startswith("DMV") else "framatome" if e["nom"].startswith("FRAMATOME") else None
        if ident:
            a = acteur(ident, nom=e["nom"], nature="Entreprise")
            a["contact"] = {"entreprise": e["lien"]}
            a["siege"] = {"ville": "Montbard", "commune": COMMUNE, "x": fond_communes[COMMUNE]["x"],
                          "y": fond_communes[COMMUNE]["y"], "approche": True}
            role(ident, "met_en_oeuvre", f"Employeur de la commune : {e['detail']}.", "S347", politique="economie")
    # Appartenances déclarées au registre des groupements.
    for g in cc["liens"]["groupements"] + montbard["liens"]["groupements"]:
        for parent in g.get("par") or []:
            if g["acteur"] in acteurs and parent in acteurs and parent not in acteurs[g["acteur"]]["membre_de"]:
                acteurs[g["acteur"]].setdefault("adherents", [])
                if parent not in acteurs[g["acteur"]]["adherents"]:
                    acteurs[g["acteur"]]["adherents"].append(parent)
    acteurs["c:21425"]["membre_de"].append("g:242101491")
    for a in acteurs.values():
        a["politiques"] = sorted({titre.get(r["politique"], "") for r in a["roles"]} - {""})
    return list(acteurs.values())


# --------------------------------------------------------------------------- situation par échelle
def situation_commune(f: dict, acteurs_mb: dict) -> list[dict]:
    pol = {p["id"]: p["chaine"] for p in acteurs_mb["politiques"]}
    transports = [el for el in pol["mobilite"]["met_en_oeuvre"] if el.get("source") == "S355"]
    s = [
        item("reperes", ligne(f, "S027")), item("reperes", ligne(f, "S026")), item("reperes", ligne(f, "S042")),
        item("reperes", ligne(f, "S049")),
        item("terrain", ligne(f, "S079")), item("terrain", ligne(f, "S077", "consommés")),
        *[item("terrain", el) for el in transports],
        item("regles", {"texte": next(el["texte"] for el in pol["urbanisme"]["competent"]
                                      if el.get("acteur") == "c:21425"), "source": "droit"}),
        item("regles", ligne(f, "S077", "cohérence")), item("regles", ligne(f, "S117")), item("regles", ligne(f, "S116")),
        a_charger("regles", "Zonage du plan local d'urbanisme et servitudes d'utilité publique.",
                  "Géoportail de l'urbanisme"),
        a_charger("regles", "Contours des zones inondables et du plan de prévention des risques.", "Géorisques"),
        a_charger("regles", "Abords des monuments historiques (500 m ou périmètre délimité).", "Atlas des patrimoines"),
        item("projets", ligne(f, "S209")), item("projets", ligne(f, "S352")),
        item("leviers", ligne(f, "S309", "Petites villes")), item("leviers", ligne(f, "S354")),
        a_charger("leviers", "Zonages qui ouvrent des droits : France Ruralités Revitalisation, opération de "
                  "revitalisation de territoire.", "Zonages de l'ANCT"),
    ]
    # Rapprochement : ce qui se rencontre dans la commune, posé côte à côte, sans conclusion.
    friches, risques = ligne(f, "S079"), ligne(f, "S117")
    employeurs = ligne(f, "S347")
    gare = next((el for el in transports if "gare" in el["texte"]), None)
    morceaux, sources = [], []
    if friches and not friches["texte"].startswith("Aucune"):
        m = re.search(r": (\d+) \(([^)]+)\)", friches["texte"])
        morceaux.append(f"des friches potentielles ({m.group(1)} sites, {m.group(2)}, à confirmer)" if m else
                        "des friches potentielles")
        sources.append("S079")
    if risques and "inondation" in risques["texte"]:
        morceaux.append("un risque d'inondation recensé"), sources.append("S117")
    if gare:
        morceaux.append("une gare desservie par le TGV et le TER"), sources.append("S355")
    m = employeurs and re.search(r"dont ([\d  ]+) employeurs", employeurs["texte"])
    if m:
        morceaux.append(f"{m.group(1)} établissements employeurs"), sources.append("S347")
    if len(morceaux) >= 2:
        s.append({"registre": "rapprochements", "source": " · ".join(sources),
                  "texte": f"Dans la commune se rencontrent : {', '.join(morceaux)}. Leurs positions exactes restent à "
                           f"charger : la maquette ne dit pas s'ils se touchent."})
    return [x for x in s if x]


def situation_epci(f: dict, communes: dict[str, dict]) -> list[dict]:
    poles, friches, inondation = [], [], []
    for code, fc in communes.items():
        l = ligne(fc, "S027")
        m = l and re.match(r"([\d  ]+) emplois sur place pour ([\d  ]+) actifs", l["texte"])
        if m and int(re.sub(r"\D", "", m.group(1))) > int(re.sub(r"\D", "", m.group(2))):
            poles.append(fc["nom"])
        l = ligne(fc, "S079")
        if l and not l["texte"].startswith("Aucune"):
            friches.append(fc["nom"])
        l = ligne(fc, "S117")
        if l and "inondation" in l["texte"]:
            inondation.append(fc["nom"])
    cle_tri = lambda n: cle(n)  # noqa: E731
    poles.sort(key=cle_tri), friches.sort(key=cle_tri), inondation.sort(key=cle_tri)
    periode_emploi = (ligne(f, "S027") or {}).get("periode")
    s = [
        item("reperes", ligne(f, "S027")), item("reperes", ligne(f, "S042")), item("reperes", ligne(f, "S049")),
        {"registre": "reperes", "source": "S027", "periode": periode_emploi,
         "texte": f"Communes où les emplois sur place dépassent les actifs occupés qui y habitent : "
                  f"{', '.join(poles)} (liste alphabétique)."} if poles else None,
        item("terrain", ligne(f, "S079")), item("terrain", ligne(f, "S077", "consommés")),
        item("terrain", ligne(f, "S355")),
        item("regles", ligne(f, "S117")), item("regles", ligne(f, "S116")),
        a_charger("regles", "Document d'orientation du SCoT : zones d'activité prévues et enveloppes foncières.",
                  "Géoportail de l'urbanisme"),
        item("projets", ligne(f, "S209")), item("projets", ligne(f, "S352")),
        item("leviers", ligne(f, "S354")),
    ]
    rapprochement = sorted(set(friches) & set(inondation), key=cle_tri)
    if rapprochement:
        s.append({"registre": "rapprochements", "source": "S079 · S117",
                  "texte": f"Communes qui comptent à la fois des friches potentielles et un risque d'inondation recensé : "
                           f"{', '.join(rapprochement)}. La position des friches et des zones inondables reste à charger : "
                           f"on ne sait pas encore si elles se touchent."})
    return [x for x in s if x]


def situation_departement(con, commun: dict, acteurs_mb: dict, n_epci: int) -> list[dict]:
    zones = con.execute("select count(distinct siren_groupement) from brut_S342 "
                        "where competence ilike '%zones d''activit%'").fetchone()[0]
    eco = {r: els for r, els in next(p["chaine"] for p in acteurs_mb["politiques"] if p["id"] == "economie").items()}
    region_finance = next((el for el in eco["finance"] if el.get("acteur") == "region"), None)
    s = [
        {"registre": "acteurs", "source": "droit",
         "texte": "Chaque communauté de communes ou d'agglomération exerce de plein droit le développement économique "
                  "et les zones d'activité (articles L. 5214-16 et L. 5216-5 du code général des collectivités "
                  "territoriales) ; la métropole aussi (article L. 5217-2)."},
        {"registre": "acteurs", "source": "S342", "alerte": True,
         "texte": f"Le registre des groupements ne déclare la compétence « zones d'activité » que pour {zones} "
                  f"groupements, sur les {n_epci} intercommunalités du fond de carte : il est incomplet pour cette "
                  f"politique."},
        item("acteurs", next(el for el in eco["competent"] if el.get("acteur") == "region")),
        item("leviers", region_finance),
        {"registre": "reperes", "source": None, "lien": "Lire le territoire",
         "texte": "Espaces consommés pour l'activité, emplois et établissements par intercommunalité : à lire dans "
                  "« Lire le territoire », couche par couche, face à la valeur du département."},
        a_charger("regles", "Schéma régional d'aménagement (SRADDET) : règles sur la sobriété foncière.",
                  "document approuvé, publié par la région"),
    ]
    return [x for x in s if x]


# --------------------------------------------------------------------------- horloge
DATE = re.compile(r"(\d{2})/(\d{2})/(\d{4})")


def horloge(f_mb: dict, f_cc: dict, acteurs_mb: dict, aujourdhui: str) -> list[dict]:
    ev = []
    for f, qui in ((f_mb, "c:21425"), (f_cc, "g:242101491")):
        l = ligne(f, "S352")
        for x in (l or {}).get("liste", []):
            m = DATE.search(x.get("detail") or "")
            if m:
                ev.append({"date": f"{m.group(3)}-{m.group(2)}-{m.group(1)}", "libelle": x["nom"],
                           "detail": x["detail"], "registre": "projets", "source": "S352", "acteur": qui})
            fin = re.search(r"au (\d{1,2})(?:er)? (\w+) (\d{4})", x["nom"])
            mois = {"janvier": 1, "février": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7, "août": 8,
                    "septembre": 9, "octobre": 10, "novembre": 11, "décembre": 12}
            if fin and fin.group(2) in mois:
                ev.append({"date": f"{fin.group(3)}-{mois[fin.group(2)]:02d}-{int(fin.group(1)):02d}",
                           "libelle": f"Fin du marché : {x['nom']}", "registre": "echeances", "source": "S352",
                           "acteur": qui, "detail": "date de fin écrite dans l'intitulé du marché"})
        l = ligne(f, "S209")
        for x in (l or {}).get("liste", []):
            an = re.match(r"(\d{4})", x.get("detail") or "")
            if an:
                ev.append({"date": f"{an.group(1)}-07-01", "annee_seule": True, "libelle": x["nom"],
                           "detail": x["detail"], "registre": "projets", "source": "S209", "acteur": qui})
    l = ligne(f_mb, "S309", "Petites villes")
    m = l and DATE.search(l["texte"])
    if m:
        ev.append({"date": f"{m.group(3)}-{m.group(2)}-{m.group(1)}", "libelle": "Petites villes de demain : convention",
                   "detail": l["texte"], "registre": "leviers", "source": "S309", "acteur": "c:21425"})
    for el in next(p["chaine"] for p in acteurs_mb["politiques"] if p["id"] == "mobilite")["finance"]:
        m = el.get("source") == "S354" and re.search(r"depuis le 1er (\w+) (\d{4})", el["texte"])
        if m:
            ev.append({"date": f"{m.group(2)}-01-01", "libelle": "Versement mobilité régional et rural",
                       "detail": el["texte"], "registre": "leviers", "source": "S354", "acteur": "region"})
    for p in acteurs_mb["politiques"]:
        for els in p["chaine"].values():
            for el in els:
                for per in el.get("personnes") or []:
                    if per.get("depuis"):
                        ev.append({"date": per["depuis"], "libelle": f"{per['fonction']} : {per['nom']}",
                                   "registre": "acteurs", "source": per["source"], "acteur": el.get("acteur")})
    vus, sortie = set(), []
    for e in sorted(ev, key=lambda e: (e["date"], e["libelle"])):
        if (e["date"], e["libelle"]) not in vus:
            vus.add((e["date"], e["libelle"]))
            sortie.append(e)
    return sortie


# --------------------------------------------------------------------------- assemblage
def main() -> None:
    global montbard_fiche
    con = duckdb.connect(str(ENTREPOT), read_only=True)
    fond = lire_json(SITE / "cartes" / "fond.json")
    cal = calage(fond, con)
    communes_fond = {c["c"]: c for c in fond["communes"]}
    commun = lire_json(SITE / "acteurs" / "commun.json")
    a_mb = lire_json(SITE / "acteurs" / "communes" / "21425-montbard.json")
    a_cc = lire_json(SITE / "acteurs" / "intercommunalites" / "242101491-cc-du-montbardois.json")
    montbard_fiche = lire_json(SITE / "communes" / "21425-montbard.json")
    cc_fiche = lire_json(SITE / "intercommunalites" / "242101491-cc-du-montbardois.json")
    membres = commun["acteurs"]["g:242101491"]["communes"]
    index = {p.name.split("-")[0]: p for p in (SITE / "communes").glob("*.json")}
    fiches_cc = {c: lire_json(index[c]) for c in membres}

    acteurs = construire_acteurs(commun, a_mb, a_cc, communes_fond, cal)

    # Fond : contour du département, contours des intercommunalités, communes de la CC (et leurs voisines).
    communes = []
    for code in sorted(communes_fond):
        c = communes_fond[code]
        fc = fiches_cc.get(code)
        if not fc:
            communes.append({"c": code, "n": c["n"], "d": c["d"], "x": c["x"], "y": c["y"], "e": c.get("e")})
            continue
        communes.append({"c": code, "n": c["n"], "d": c["d"], "x": c["x"], "y": c["y"], "e": c.get("e"), "cc": True,
                         "pop": fc["cartouche"].get("population_texte"),
                         "friches": (ligne(fc, "S079") or {}).get("texte"),
                         "risques": (ligne(fc, "S117") or {}).get("texte"),
                         "emploi": (ligne(fc, "S027") or {}).get("texte")})
    vues = {
        "departement": vue([boite_chemin(fond["departement"])], 0.03),
        "epci": vue([boite_chemin(communes_fond[c]["d"]) for c in membres], 0.10),
        "commune": vue([boite_chemin(communes_fond[COMMUNE]["d"])], 0.22),
    }

    # Objets posés sur la carte (terrain, règles, leviers).
    objets = []
    gare = con.execute("select distinct nom, lat, lon from brut_S355 where gare is not null and nom = 'Montbard' "
                       "and lat is not null").fetchone()
    if gare:
        x, y = projeter(cal, float(gare[2]), float(gare[1]))
        objets.append({"id": "gare", "registre": "terrain", "type": "gare", "nom": "Gare de Montbard",
                       "detail": "TGV, Intercités et TER ; arrêts Mobigo à proximité", "source": "S355", "x": x, "y": y,
                       "echelles": ["departement", "epci", "commune"]})
    lieux = lire_json(SITE / "cartes" / "lieux.json")
    for l in lieux["lieux"]:
        if l[5] in membres and l[6] is not None:
            objets.append({"id": l[0], "registre": "terrain", "type": "monument", "nom": l[1],
                           "detail": f"{lieux['protections'].get(str(l[3]), '')} · {l[4] or ''}".strip(" ·"),
                           "source": "S331", "x": l[6], "y": l[7], "echelles": ["epci", "commune"]})
    for c in communes:
        if c.get("cc") and c["friches"] and not c["friches"].startswith("Aucune"):
            objets.append({"id": f"friches-{c['c']}", "registre": "terrain", "type": "friche", "nom": f"Friches · {c['n']}",
                           "detail": c["friches"] + " Position des sites à charger : le signe est au centre de la commune.",
                           "source": "S079", "x": c["x"], "y": c["y"], "approche": True, "echelles": ["epci", "commune"]})
        if c.get("cc") and c["risques"] and "inondation" in c["risques"]:
            objets.append({"id": f"risque-{c['c']}", "registre": "regles", "type": "risque", "nom": f"Risques · {c['n']}",
                           "detail": c["risques"] + " Contours des zones à charger (Géorisques).", "source": "S117",
                           "x": c["x"], "y": c["y"], "approche": True, "echelles": ["epci", "commune"]})
    pvd = ligne(montbard_fiche, "S309", "Petites villes")
    if pvd:
        objets.append({"id": "pvd", "registre": "leviers", "type": "levier", "nom": "Petites villes de demain",
                       "detail": pvd["texte"], "source": "S309", "x": communes_fond[COMMUNE]["x"],
                       "y": communes_fond[COMMUNE]["y"], "approche": True, "echelles": ["epci", "commune"]})

    aujourdhui = montbard_fiche["cartouche"]["mise_a_jour"]
    sources_yaml = yaml.safe_load(lire_texte(RACINE / "contrats" / "sources.yaml"))
    liste_sources = sources_yaml["sources"] if isinstance(sources_yaml, dict) else sources_yaml
    sources = {}
    for s in liste_sources:
        acq = s.get("acquisition") or {}
        lien = f"https://www.data.gouv.fr/fr/datasets/{acq['jeu']}/" if acq.get("mode") == "datagouv" and acq.get(
            "jeu") else None
        sources[s["id"]] = {"nom": s["nom"], "producteur": s.get("producteur", ""), "lien": lien}
    sources["droit"] = {"nom": "La loi (code général des collectivités territoriales et codes voisins)",
                        "producteur": "Légifrance"}

    donnees = {
        "aujourdhui": aujourdhui,
        "perimetre": [{"niveau": "departement", "nom": "Côte-d'Or"}, {"niveau": "epci", "nom": cc_fiche["nom"]},
                      {"niveau": "commune", "nom": montbard_fiche["nom"]}],
        "planches": [
            {"titre": "Accueillir une activité économique", "active": True},
            *[{"titre": t, "active": False} for t in (
                "Mobilité et desserte", "Eau et assainissement", "Écoles et petite enfance", "Vieillir et se soigner",
                "Revitaliser un centre-bourg", "Habiter", "Rivières, inondations et risques", "Énergie et climat",
                "Déchets", "Numérique")]],
        "echelles": [
            {"id": "region", "nom": "Région", "question": "Quels grands équilibres ?", "active": False},
            {"id": "departement", "nom": "Département", "question": "Quels grands équilibres ?", "active": True},
            {"id": "epci", "nom": "Intercommunalité", "question": "Quelles dynamiques et complémentarités ?",
             "active": True},
            {"id": "commune", "nom": "Commune", "question": "Quels enjeux locaux, quelles marges de manœuvre ?",
             "active": True},
            {"id": "secteur", "nom": "Secteur", "question": "Où se concentrent les phénomènes ?", "active": False},
            {"id": "parcelle", "nom": "Parcelle", "question": "Quelle réalité opérationnelle ?", "active": False},
        ],
        "vues": vues,
        "fond": {"departement": fond["departement"], "contours_epci": fond["contours_epci"],
                 "noms_epci": {i["c"]: i["n"] for i in fond["intercommunalites"]}, "epci": EPCI,
                 "communes": communes, "commune": COMMUNE, "metres_par_unite": fond["metres_par_unite"],
                 "dijon": [communes_fond["21231"]["x"], communes_fond["21231"]["y"]]},
        "acteurs": acteurs,
        "liens": [{"de": a, "vers": b, "texte": t, "court": c, "nature": n, "source": s} for a, b, t, c, n, s in LIENS],
        "objets": objets,
        "situation": {
            "departement": situation_departement(con, commun, a_mb, len(fond["contours_epci"])),
            "epci": situation_epci(cc_fiche, fiches_cc),
            "commune": situation_commune(montbard_fiche, a_mb),
        },
        "horloge": horloge(montbard_fiche, cc_fiche, a_mb, aujourdhui),
        "sources": sources,
        "calage": {"monuments": cal["n"]},
    }
    texte = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    gabarit = lire_texte(GABARIT)
    ecrire_texte(SORTIE, gabarit.replace("/*__DONNEES__*/null", texte))
    print(f"{SORTIE.name} : {len(acteurs)} acteurs, {len(objets)} objets, {len(donnees['horloge'])} événements ; "
          f"projection recalée sur {cal['n']} monuments.")


montbard_fiche: dict = {}

if __name__ == "__main__":
    main()
