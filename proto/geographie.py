"""Référentiel géographique du millésime cible (RG01) et table de passage des anciens codes.

Source : paquet @etalab/decoupage-administratif 6.0.0 (COG 2026, EPCI au 1er janvier 2026,
populations de référence 2023). Une commune déléguée ou associée renvoie à sa commune de
rattachement (`chefLieu`) : c'est la table de passage utilisée pour rattacher les données
publiées dans une géographie antérieure (hypothèse H3).
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import duckdb

from .config import CONFIG
from .entrepot import inserer, q


def dossier_paquet() -> Path:
    candidats = sorted((CONFIG.brutes / "S001").glob("**/data/communes.json"))
    if not candidats:
        raise FileNotFoundError("Référentiel absent : lancer d'abord `proto acquerir --sources S001`.")
    return candidats[0].parent


def slug(texte: str) -> str:
    t = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def charger_referentiel(con: duckdb.DuckDBPyConnection, dossier: Path | None = None) -> dict:
    dossier = dossier or dossier_paquet()
    communes = json.loads((dossier / "communes.json").read_text(encoding="utf-8"))
    epcis = json.loads((dossier / "epci.json").read_text(encoding="utf-8"))
    deps = json.loads((dossier / "departements.json").read_text(encoding="utf-8"))
    regs = json.loads((dossier / "regions.json").read_text(encoding="utf-8"))
    arrs = json.loads((dossier / "arrondissements.json").read_text(encoding="utf-8"))

    commune_epci = {m["code"]: e["code"] for e in epcis for m in e["membres"]}
    actuelles = [c for c in communes if c["type"] == "commune-actuelle"]
    codes_actuels = {c["code"] for c in actuelles}

    con.execute("DROP TABLE IF EXISTS ref_communes")
    con.execute("""CREATE TABLE ref_communes (code VARCHAR PRIMARY KEY, nom VARCHAR, slug VARCHAR,
        departement VARCHAR, region VARCHAR, arrondissement VARCHAR, epci VARCHAR, population BIGINT,
        codes_postaux VARCHAR)""")
    inserer(
        con, "ref_communes",
        [
            (c["code"], c["nom"], f"{c['code']}-{slug(c['nom'])}", c.get("departement"), c.get("region"),
             c.get("arrondissement"), commune_epci.get(c["code"]), c.get("population"),
             " ".join(c.get("codesPostaux", [])))
            for c in actuelles
        ],
    )

    # Anciennes communes (déléguées ou associées) : recherchables, renvoyées vers leur commune actuelle (RG06).
    noms_actuels = {c["code"]: c["nom"] for c in actuelles}
    con.execute("DROP TABLE IF EXISTS ref_anciennes")
    con.execute("CREATE TABLE ref_anciennes (code VARCHAR, nom VARCHAR, type VARCHAR, code_actuel VARCHAR)")
    inserer(con, "ref_anciennes", sorted(
        (c["code"], c["nom"], c["type"], c["chefLieu"]) for c in communes
        if c["type"] in ("commune-deleguee", "commune-associee") and c.get("chefLieu") in codes_actuels
        and c["nom"] != noms_actuels.get(c["chefLieu"])))

    # Table de passage : code actuel -> lui-même ; code délégué ou associé -> commune de rattachement.
    passage = {c["code"]: c["code"] for c in actuelles}
    for c in communes:
        if c["type"] in ("commune-deleguee", "commune-associee") and c.get("chefLieu") in codes_actuels:
            passage.setdefault(c["code"], c["chefLieu"])
    con.execute("DROP TABLE IF EXISTS ref_passage")
    con.execute("CREATE TABLE ref_passage (ancien_code VARCHAR PRIMARY KEY, code VARCHAR)")
    inserer(con, "ref_passage", list(passage.items()))

    con.execute("DROP TABLE IF EXISTS ref_epci")
    con.execute("""CREATE TABLE ref_epci (code VARCHAR PRIMARY KEY, nom VARCHAR, slug VARCHAR, type VARCHAR,
        population BIGINT, nb_communes INTEGER, departements VARCHAR)""")
    lignes = []
    dep_de = {c["code"]: c.get("departement") for c in actuelles}
    # La population de l'EPCI est la somme de ses communes (même millésime, RG10). Le fichier epci.json du paquet
    # porte une population d'un millésime antérieur (Montbard : 4 751 contre 4 639 en 2023) : elle n'est pas reprise.
    pop_de = {c["code"]: c.get("population") or 0 for c in actuelles}
    ecarts = 0
    for e in epcis:
        deps_e = sorted({dep_de.get(m["code"]) for m in e["membres"] if dep_de.get(m["code"])})
        population = sum(pop_de.get(m["code"], 0) for m in e["membres"])
        ecarts += population != e.get("populationMunicipale")
        lignes.append((e["code"], e["nom"], f"{e['code']}-{slug(e['nom'])}", e.get("type"),
                       population, len(e["membres"]), " ".join(deps_e)))
    inserer(con, "ref_epci", lignes)

    for nom, liste in (("ref_departements", deps), ("ref_regions", regs), ("ref_arrondissements", arrs)):
        con.execute(f"DROP TABLE IF EXISTS {nom}")
        con.execute(f"CREATE TABLE {nom} (code VARCHAR PRIMARY KEY, nom VARCHAR, slug VARCHAR)")
        inserer(con, nom,
                [(x["code"], x["nom"], f"{x['code']}-{slug(x['nom'])}") for x in liste])

    return {
        "communes": len(actuelles),
        "codes_passage": len(passage),
        "epci": len(epcis),
        "epci_population_du_paquet_differente": ecarts,
        "population_france": sum(c.get("population") or 0 for c in actuelles),
    }


def rattacher(con: duckdb.DuckDBPyConnection, table: str, colonne: str) -> dict:
    """Ajoute `code_2026` à une table brute et compte les codes non rattachés (contrôle H3)."""
    con.execute(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS code_2026 VARCHAR")
    con.execute(f"""UPDATE {table} t SET code_2026 = p.code FROM ref_passage p
                    WHERE lpad(CAST(t.{q(colonne)} AS VARCHAR), 5, '0') = p.ancien_code""")
    non = con.execute(
        f"SELECT count(*), list(DISTINCT {q(colonne)})[1:10] FROM {table} "
        f"WHERE code_2026 IS NULL AND {q(colonne)} IS NOT NULL AND length(CAST({q(colonne)} AS VARCHAR)) <= 5"
    ).fetchone()
    return {"non_rattaches": non[0], "exemples": non[1]}
