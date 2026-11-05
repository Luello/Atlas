"""Publication des fiches au format JSON, lues par le site statique.

Aucune date d'exécution n'entre dans les fichiers publiés : deux exécutions sur les mêmes sources
produisent des fichiers identiques octet pour octet (hypothèse H1). La date d'exécution figure seulement
dans le manifeste ; la date de mise à jour affichée est celle de la dernière acquisition d'un contenu
nouveau, lue dans le verrou des sources.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import duckdb
import yaml

from .acquisition import charger_contrats, lire_verrou
from .comparaison import libelle_tranche
from .config import CONFIG
from .fichiers import ecrire_texte
from .geographie import slug
from .indicateurs import NIVEAUX_GRILLE, definitions
from .regles import MOTS_FIABILITE, PHRASES_ETAT

ESPACE_FINE = " "


def formater(v: float | None, decimales: int = 0, signe: bool = False) -> str | None:
    """Nombre à la française : espace fine insécable, virgule décimale, vrai signe moins (U+2212) ;
    `signe` ajoute « + » aux évolutions positives."""
    if v is None:
        return None
    texte = f"{abs(v):,.{decimales}f}".replace(",", "X").replace(".", ",").replace("X", ESPACE_FINE)
    nul = float(texte.replace(ESPACE_FINE, "").replace(",", ".")) == 0
    if v < 0 and not nul:
        return "\u2212" + texte
    return ("+" + texte) if (signe and v > 0 and not nul) else texte


def ecrire(chemin: Path, donnees) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    ecrire_texte(chemin, json.dumps(donnees, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


def _dict(con, sql, params=None) -> list[dict]:
    cur = con.execute(sql, params or [])
    noms = [d[0] for d in cur.description]
    return [dict(zip(noms, r, strict=True)) for r in cur.fetchall()]


def sources_publiees(contrats: dict, verrou: dict) -> dict[str, dict]:
    sortie = {}
    for c in contrats["sources"]:
        v = verrou.get(c["id"], {})
        sortie[c["id"]] = {
            "id": c["id"], "nom": c["nom"], "producteur": c["producteur"], "licence": c["licence"],
            "fichiers": [f["url"] for f in v.get("fichiers", [])],
        }
    return sortie


def phrase(modele: str, territoire: str, valeur_texte: str | None, periode: str | None) -> str | None:
    """Phrase de lecture ; {debut} et {fin} viennent de la période réelle des données, jamais d'une date écrite en dur."""
    if not valeur_texte:
        return None
    debut, _, fin = (periode or "").partition("-")
    fin = fin or debut
    periode_texte = f"en {debut}" if fin == debut else f"de {debut} à {fin}"
    return modele.format(territoire=territoire, valeur=valeur_texte, debut=debut, fin=fin, periode_texte=periode_texte)


# Socle fixe du portrait (Spécifications, § 3), identifiants du registre V1. La population porte son évolution.
SOCLE_PORTRAIT = ["D01", "C01", "R01", "E01", "L02", "F01", "Q02", "S01", "C02"]


def portrait(blocs: list[dict], attention: list[dict], v1: dict, maximum: int = 12) -> list[dict]:
    """Douze cartes au plus : le socle, dans un ordre fixe, puis deux au plus issues des points d'attention."""
    par_id = {b["id"]: b for b in blocs}

    def carte(ind: str) -> dict:
        b = par_id.get(ind)
        if b is None:  # indicateur du socle que le prototype ne calcule pas encore
            d = v1.get(ind, {})
            return {"id": ind, "libelle": d.get("libelle", ind), "unite": d.get("unite"), "etat": "pas_encore_disponible",
                    "valeur_texte": None, "evolution_texte": None, "ancre": False}
        evo = par_id.get("D02") if ind == "D01" else None
        return {"id": ind, "libelle": b["libelle"], "unite": b["unite"], "etat": b["etat"],
                "valeur_texte": b["valeur_texte"], "ancre": True,
                "evolution_texte": f"{evo['valeur_texte']} {evo['unite']}" if evo and evo["valeur_texte"] else None}

    cartes = [carte(i) for i in SOCLE_PORTRAIT]
    for p in attention:
        if len(cartes) >= min(maximum, len(SOCLE_PORTRAIT) + 2):
            break
        if p["indicateur"] not in SOCLE_PORTRAIT and p["indicateur"] not in {c["id"] for c in cartes}:
            cartes.append(carte(p["indicateur"]) | {"complementaire": True})
    return cartes


def bloc_indicateur(d: dict, v: dict | None, comp: dict | None, refs: list[dict], territoire: str,
                    source: dict, groupe_libelle: str | None) -> dict:
    etat = v["etat"] if v else "pas_encore_disponible"
    raisons = json.loads(v["raisons"]) if v and v["raisons"] else []
    detail_technique = None
    if etat == "pas_encore_disponible":
        # Le détail technique (contrat, clé, fichier) reste dans les données ; la fiche dit la raison en clair.
        detail_technique, raisons = raisons, [
            f"La source « {source['nom']} » ({source['producteur']}) n'est pas encore intégrée."]
    valeur_texte = None
    if v and etat in ("valeur", "zero"):
        signe = d["agregation"] == "evolution"
        valeur_texte = v["texte"] if d["agregation"] == "categorie" else formater(v["valeur"], d["decimales"], signe)
    bloc = {
        "id": d["id"], "theme": d["theme"], "libelle": d["libelle"], "unite": d["unite"],
        "portrait": bool(d.get("portrait")), "etat": etat,
        "valeur": v["valeur"] if v and etat in ("valeur", "zero") and d["agregation"] != "categorie" else None,
        "valeur_texte": valeur_texte, "periode": v["periode"] if v else None,
        "fiabilite": v["fiabilite"] if v else None,
        "fiabilite_mot": MOTS_FIABILITE.get(v["fiabilite"]) if v and v["fiabilite"] else None,
        "raisons": raisons,
        "detail_technique": detail_technique,
        "phrase": phrase(d["phrase"], territoire, valeur_texte, v["periode"] if v else None),
        "phrase_etat": PHRASES_ETAT.get(etat),
        "source": source,
        "references": refs,
        "comparaison": None,
    }
    if comp and comp.get("portee"):
        q = {k: formater(comp[k], d["decimales"], d["agregation"] == "evolution") for k in ("q1", "mediane", "q3")}
        bloc["comparaison"] = {
            "portee": comp["portee"], "taille": comp["taille"], "position": comp["position"],
            "q1": comp["q1"], "mediane": comp["mediane"], "q3": comp["q3"],
            "groupe": groupe_libelle,
            "texte_equivalent": (f"Valeur {valeur_texte} ; médiane du groupe {q['mediane']} ; "
                                 f"moitié centrale de {q['q1']} à {q['q3']}"),
        }
    elif d.get("comparable") and etat in ("valeur", "zero"):
        bloc["comparaison_masquee"] = (f"Moins de {CONFIG.taille_min_groupe} communes semblables ont une valeur "
                                       "diffusée : pas de repère de position.")
    return bloc


def publier(con: duckdb.DuckDBPyConnection, cfg=CONFIG) -> dict:
    defs = definitions()
    contrats = charger_contrats()
    verrou = lire_verrou()
    sources = sources_publiees(contrats, verrou)
    # Date de mise à jour des fiches : dernière acquisition d'un contenu nouveau, lue dans le verrou (RG23, H1).
    integre_le = max((v.get("acquis_le", "")[:10] for v in verrou.values()), default=None) or None
    v1 = {d["id"]: d for d in yaml.safe_load((cfg.indicateurs.parent / "indicateurs_v1.yaml")
                                              .read_text(encoding="utf-8"))["indicateurs"]}
    dep = cfg.departement_pilote
    sortie = cfg.sorties / "site"
    if sortie.exists():
        shutil.rmtree(sortie)

    noms = {
        "region": dict(con.execute("SELECT code, nom FROM ref_regions").fetchall()),
        "departement": dict(con.execute("SELECT code, nom FROM ref_departements").fetchall()),
        "arrondissement": dict(con.execute("SELECT code, nom FROM ref_arrondissements").fetchall()),
        "epci": {r["code"]: r for r in _dict(con, "SELECT * FROM ref_epci")},
    }
    communes = _dict(con, "SELECT * FROM ref_communes WHERE departement = ? ORDER BY nom", [dep])
    codes = [c["code"] for c in communes]
    epci_codes = sorted({c["epci"] for c in communes if c["epci"]})

    valeurs = {}
    for r in _dict(con, "SELECT * FROM valeurs WHERE (type = 'commune' AND code IN (SELECT unnest(?))) "
                        "OR (type = 'epci' AND code IN (SELECT unnest(?)))", [codes, epci_codes]):
        valeurs[(r["type"], r["code"], r["indicateur"])] = r
    comps = {(r["code"], r["indicateur"]): r
             for r in _dict(con, "SELECT * FROM comparaisons WHERE code IN (SELECT unnest(?))", [codes])}
    refs = {}
    for r in _dict(con, "SELECT * FROM references_terr WHERE valeur IS NOT NULL"):
        refs[(r["indicateur"], r["niveau"], r["code"])] = r["valeur"]
    groupes = {r["code"]: r for r in _dict(con, "SELECT * FROM groupes WHERE code IN (SELECT unnest(?))", [codes])}
    anciennes = {}
    for code, nom, typ, actuel in con.execute("SELECT code, nom, type, code_actuel FROM ref_anciennes "
                                              "WHERE code_actuel IN (SELECT unnest(?)) ORDER BY nom", [codes]).fetchall():
        anciennes.setdefault(actuel, []).append({"code": code, "nom": nom,
                                                 "type": "déléguée" if typ == "commune-deleguee" else "associée"})
    tailles = dict(con.execute("SELECT cle_region, count(*) FROM groupes GROUP BY 1").fetchall())
    tailles |= dict(con.execute("SELECT cle_nation, count(*) FROM groupes GROUP BY 1").fetchall())
    valeurs_c01 = {r[0]: r[1] for r in con.execute(
        "SELECT code, texte FROM valeurs WHERE type = 'commune' AND indicateur = 'C01' AND etat = 'valeur' "
        "AND code IN (SELECT unnest(?))", [codes]).fetchall()}
    groupes_publies = {}
    points = {}
    for r in _dict(con, "SELECT * FROM points WHERE code IN (SELECT unnest(?)) ORDER BY code, famille, intensite DESC",
                   [codes]):
        points.setdefault(r["code"], {"attention": [], "forts": []})[
            "attention" if r["famille"] == "attention" else "forts"].append(
            {"indicateur": r["indicateur"], "texte": r["texte"], "regle": r["regle"]})

    def references_pour(ind: str, d: dict, epci: str | None, departement: str, region: str) -> list[dict]:
        liste = []
        for niveau, code, nom in (("epci", epci, noms["epci"].get(epci, {}).get("nom") if epci else None),
                                  ("departement", departement, noms["departement"].get(departement)),
                                  ("region", region, noms["region"].get(region)), ("france", "FR", "France")):
            val = refs.get((ind, niveau, code))
            if code and val is not None:
                liste.append({"niveau": niveau, "nom": nom, "valeur": val,
                              "valeur_texte": formater(val, d["decimales"], d["agregation"] == "evolution")})
        return liste

    def fil(c: dict | None, epci: str | None, region: str, departement: str) -> list[dict]:
        etapes = [{"niveau": "france", "nom": "France"},
                  {"niveau": "region", "nom": noms["region"].get(region)},
                  {"niveau": "departement", "nom": noms["departement"].get(departement)}]
        if epci:
            e = noms["epci"][epci]
            etapes.append({"niveau": "epci", "nom": e["nom"], "slug": e["slug"]})
        if c:
            etapes.append({"niveau": "commune", "nom": c["nom"], "slug": c["slug"]})
        return etapes

    index = []
    for c in communes:
        g = groupes.get(c["code"], {})
        region_nom = noms["region"].get(c["region"])
        niveau = NIVEAUX_GRILLE.get(str(g.get("niveau7")), None)
        groupe_libelle = None
        if g:
            morceaux = [libelle_tranche(g["tranche"]) if g.get("tranche") is not None else None,
                        niveau.lower() if niveau else None]
            groupe_libelle = "Communes " + ", ".join(m for m in morceaux if m)
        blocs = []
        for ind, d in defs.items():
            comp = comps.get((c["code"], ind))
            portee = comp.get("portee") if comp else None
            gl = f"{groupe_libelle}, {region_nom if portee == 'région' else 'France entière'}" if groupe_libelle else None
            blocs.append(bloc_indicateur(d, valeurs.get(("commune", c["code"], ind)), comp,
                                         references_pour(ind, d, c["epci"], c["departement"], c["region"]),
                                         c["nom"], sources.get(d["source"]), gl))
        e = noms["epci"].get(c["epci"]) if c["epci"] else None
        # Groupe dont on liste les membres : régional s'il compte au moins 30 communes, national sinon (RG18).
        groupe_lien = None
        if g:
            cle = g["cle_region"] if tailles.get(g["cle_region"], 0) >= cfg.taille_min_groupe else g["cle_nation"]
            portee_g = "région" if cle == g["cle_region"] else "France"
            groupe_lien = "groupe-" + slug(cle.replace("|", "-").replace("None", "nd"))
            if groupe_lien not in groupes_publies:
                groupes_publies[groupe_lien] = {"cle": cle, "libelle": f"{groupe_libelle}, "
                                                f"{region_nom if portee_g == 'région' else 'France entière'}",
                                                "portee": portee_g}
        fiche = {
            "type": "commune", "code": c["code"], "nom": c["nom"], "slug": c["slug"],
            "cartouche": {
                "surtitre": " · ".join(x for x in ("Commune", noms["departement"].get(c["departement"]),
                                                    e["nom"] if e else None) if x),
                "population": c["population"], "population_texte": formater(c["population"]),
                "population_millesime": "2023",
                "arrondissement": noms["arrondissement"].get(c["arrondissement"]),
                "codes_postaux": c["codes_postaux"].split(),
                "niveau_densite": valeurs_c01.get(c["code"]),
                "mise_a_jour": integre_le,
                "anciennes": anciennes.get(c["code"], []),
            },
            "fil": fil(c, c["epci"], c["region"], c["departement"]),
            "epci": {"code": e["code"], "nom": e["nom"], "slug": e["slug"]} if e else None,
            "groupe": groupe_libelle,
            "groupe_lien": groupe_lien,
            "groupe_taille": tailles.get(groupes_publies[groupe_lien]["cle"]) if groupe_lien else None,
            "indicateurs": blocs,
            "portrait": portrait(blocs, points.get(c["code"], {}).get("attention", []), v1),
            "points": points.get(c["code"], {"attention": [], "forts": []}),
        }
        ecrire(sortie / "communes" / f"{c['slug']}.json", fiche)
        index.append({"t": "commune", "c": c["code"], "n": c["nom"], "s": c["slug"], "p": c["population"],
                      "e": e["nom"] if e else None, "cp": c["codes_postaux"]})
        for a in anciennes.get(c["code"], []):  # RG06 : recherchables, renvoyées vers la commune actuelle
            index.append({"t": "ancienne", "c": a["code"], "n": a["nom"], "s": c["slug"], "a": c["nom"],
                          "p": c["population"], "e": e["nom"] if e else None, "cp": c["codes_postaux"]})

    for code in epci_codes:
        e = noms["epci"][code]
        membres = _dict(con, "SELECT code, nom, slug, population, departement FROM ref_communes WHERE epci = ? "
                             "ORDER BY nom", [code])
        dep_e = membres[0]["departement"] if membres else dep
        reg_e = con.execute("SELECT region FROM ref_departements d JOIN ref_communes c ON c.departement = d.code "
                            "WHERE c.epci = ? LIMIT 1", [code]).fetchone()
        blocs = [bloc_indicateur(d, valeurs.get(("epci", code, ind)), None,
                                 references_pour(ind, d, None, dep_e, reg_e[0] if reg_e else None),
                                 e["nom"], sources.get(d["source"]), None)
                 for ind, d in defs.items()]
        fiche = {
            "type": "epci", "code": code, "nom": e["nom"], "slug": e["slug"],
            "cartouche": {"surtitre": " · ".join(x for x in ("Intercommunalité", e["type"]) if x),
                          "population": e["population"], "population_texte": formater(e["population"]),
                          "population_millesime": "2023", "nb_communes": e["nb_communes"],
                          "a_cheval": len(e["departements"].split()) > 1, "departements": e["departements"].split()},
            "fil": fil(None, code, reg_e[0] if reg_e else None, dep_e),
            "indicateurs": blocs,
            # Ordre alphabétique : aucune liste publique n'est classée par valeur (RG20).
            "communes": [{"code": m["code"], "nom": m["nom"], "slug": m["slug"] if m["departement"] == dep else None,
                          "population_texte": formater(m["population"])} for m in membres],
        }
        ecrire(sortie / "intercommunalites" / f"{e['slug']}.json", fiche)
        index.append({"t": "epci", "c": code, "n": e["nom"], "s": e["slug"], "p": e["population"], "e": None, "cp": ""})

    for gslug, info in groupes_publies.items():
        champ = "cle_region" if info["portee"] == "région" else "cle_nation"
        membres = _dict(con, f"""SELECT c.code, c.nom, c.slug, c.departement FROM groupes g
                                 JOIN ref_communes c ON c.code = g.code WHERE g.{champ} = ? ORDER BY c.nom""",
                        [info["cle"]])
        # Ordre alphabétique et aucune valeur : la liste dit qui compose le groupe, jamais un classement (RG20).
        ecrire(sortie / "groupes" / f"{gslug}.json", {
            "slug": gslug, "libelle": info["libelle"], "portee": info["portee"], "taille": len(membres),
            "membres": [{"code": m["code"], "nom": m["nom"], "departement": m["departement"],
                         "slug": m["slug"] if m["departement"] == dep else None} for m in membres]})

    ecrire(sortie / "index.json", sorted(index, key=lambda x: (x["t"], x["n"])))
    ecrire(sortie / "meta.json", {
        "departement": {"code": dep, "nom": noms["departement"].get(dep)},
        "indicateurs": [{k: d[k] for k in ("id", "theme", "libelle", "unite", "source")} for d in defs.values()],
        "sources": sources,
        "geographie": f"COG au 1er janvier {cfg.millesime_geo}",
        "mise_a_jour": integre_le,
    })
    return {"communes": len(communes), "intercommunalites": len(epci_codes)}
