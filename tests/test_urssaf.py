"""Salariés et établissements employeurs du secteur privé (Urssaf, S358), sur un entrepôt fictif en mémoire."""

import re

import duckdb

from proto.config import CONFIG
from proto.vues.base import Portee, Territoire
from proto.vues.economie import vues_salaries

ANNEES = [2015, 2016, 2019, 2020, 2021]


def _entrepot(lignes: list[tuple]) -> duckdb.DuckDBPyConnection:
    """Une ligne : (secteur, commune, [(établissements, salariés) par année ou None si case vide])."""
    con = duckdb.connect()
    con.execute("CREATE TABLE ref_passage (ancien_code VARCHAR, code VARCHAR)")
    con.execute("INSERT INTO ref_passage VALUES ('99009', '99001')")
    champs = [f"nombre_d_etablissements_{a} VARCHAR, effectifs_salaries_{a} VARCHAR" for a in ANNEES]
    con.execute("CREATE TABLE brut_S358 (secteur_na17 VARCHAR, secteur_na38 VARCHAR, code_departement VARCHAR, "
                f"code_epci VARCHAR, code_commune VARCHAR, code_ape VARCHAR, {', '.join(champs)})")
    for secteur, commune, valeurs in lignes:
        cases = []
        for v in valeurs:
            cases += [None, None] if v is None else [str(v[0]), str(v[1])]
        con.execute(f"INSERT INTO brut_S358 VALUES ({', '.join(['?'] * (6 + 2 * len(ANNEES)))})",
                    [secteur, "XX", "99", "E1", commune, "00.00Z", *cases])
    return con


PORTEE = Portee(
    communes=[Territoire("commune", "99001", "A"), Territoire("commune", "99002", "B"),
              Territoire("commune", "99003", "C")],
    epci=[Territoire("epci", "E1", "Communauté")],
    departement=Territoire("departement", "99", "Département"),
    membres={"E1": ["99001", "99002", "99003"]},
    population={},
)


def _vues(con):
    return {cle: {v["id"]: v for v in vues} for cle, vues in vues_salaries(con, PORTEE).items()}


def test_sommes_par_territoire_case_vide_a_zero_et_ancien_code_rattache():
    con = _entrepot([
        ("GZ Commerce", "99001", [(2, 30), (2, 31), (3, 35), (3, 36), (3, 40)]),
        ("C5 autres produits industriels", "99001", [(1, 50), (1, 45), None, (1, 20), (1, 10)]),
        ("FZ Construction", "99009", [None, None, (1, 4), (1, 5), (2, 6)]),  # ancien code de 99001
        ("FZ Construction", "99002", [(1, 3), (1, 3), (1, 3), (1, 3), (1, 3)]),
    ])
    v = _vues(con)
    a = v["commune", "99001"]
    assert [p[1] for p in a["salaries_prives"]["series"][0]["points"]] == [80, 76, 39, 61, 56]
    assert [p[1] for p in a["etablissements_employeurs"]["series"][0]["points"]] == [3, 3, 4, 5, 6]
    epci = v["epci", "E1"]["salaries_prives"]["series"][0]["points"]
    assert [p[1] for p in epci] == [83, 79, 42, 64, 59]
    # Une commune absente du fichier n'a pas de vue : rien n'est déduit.
    assert ("commune", "99003") not in v


def test_secteurs_dans_l_ordre_de_la_nomenclature_avec_trois_reperes():
    con = _entrepot([
        ("GZ Commerce", "99001", [(2, 30), (2, 31), (3, 35), (3, 36), (3, 40)]),
        ("C5 autres produits industriels", "99001", [(1, 50), (1, 45), None, (1, 20), (1, 10)]),
    ])
    e = _vues(con)["commune", "99001"]["salaries_secteurs"]
    assert e["type"] == "ecarts"
    # Repères : la première année, cinq ans avant la dernière (2016) et l'année d'avant ; puis la dernière.
    assert e["annees"] == [2015, 2016, 2020, 2021]
    assert [ligne["code"] for ligne in e["lignes"]] == ["C5", "GZ"]  # ordre des codes, pas des effectifs
    assert e["lignes"][0]["libelle"] == "Autres produits industriels"
    assert e["lignes"][0]["valeurs"] == [50, 45, 20, 10]
    assert e["total"]["valeurs"] == [80, 76, 56, 50]
    assert "depuis fin 2015" in e["lecture"] and "en un an" in e["lecture"]


def test_detail_par_secteur_non_publie_sous_le_seuil():
    con = _entrepot([("FZ Construction", "99002", [(1, 3), (1, 3), (1, 3), (1, 3), (1, 3)])])
    b = _vues(con)["commune", "99002"]
    assert b["salaries_prives"]["type"] == "courbe"
    assert b["salaries_secteurs"]["type"] == "etat"
    assert b["salaries_secteurs"]["etat"] == "non_diffuse_maille"
    assert str(CONFIG.denominateur_non_diffusion) in b["salaries_secteurs"]["raison"]


def test_phrases_sans_code_de_regle_et_notes_du_champ():
    con = _entrepot([("GZ Commerce", "99001", [(2, 30), (2, 31), (3, 35), (3, 36), (3, 40)])])
    for v in _vues(con)["commune", "99001"].values():
        textes = [v.get("lecture") or "", *v.get("notes", [])]
        assert not any(re.search(r"\bRG\d", t) for t in textes)
    notes = " ".join(_vues(con)["commune", "99001"]["salaries_prives"]["notes"])
    assert "MSA" in notes and "régime général" in notes
