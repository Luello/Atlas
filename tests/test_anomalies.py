"""Détecteurs d'anomalies et description des calculs : ils expliquent, ils ne changent aucune valeur."""

import json

import duckdb

from proto import anomalies, methode
from proto.config import CONFIG

DEFS = {
    "FI3": {"libelle": "Capacité", "unite": "années", "decimales": 1, "agregation": "ratio", "comparable": True,
            "calcul": {"type": "ratio"}},
    "FI2": {"libelle": "Taux", "unite": "%", "decimales": 1, "agregation": "ratio", "comparable": True,
            "calcul": {"type": "ratio"}},
    "L02": {"libelle": "Vacance", "unite": "%", "decimales": 1, "agregation": "ratio", "comparable": True,
            "calcul": {"type": "colonnes_ratio"}},
}


def entrepot(lignes):
    con = duckdb.connect()
    con.execute("CREATE TABLE ref_communes (code VARCHAR, departement VARCHAR, population INTEGER)")
    con.execute("CREATE TABLE ref_anciennes (code VARCHAR, nom VARCHAR, type VARCHAR, code_actuel VARCHAR)")
    con.execute("""CREATE TABLE valeurs (type VARCHAR, code VARCHAR, indicateur VARCHAR, valeur DOUBLE, numerateur DOUBLE,
                   denominateur DOUBLE, effectif DOUBLE, etat VARCHAR)""")
    codes = sorted({x[0] for x in lignes})
    con.executemany("INSERT INTO ref_communes VALUES (?, ?, ?)", [(c, CONFIG.departement_pilote, 500) for c in codes])
    con.executemany("INSERT INTO valeurs VALUES ('commune', ?, ?, ?, ?, ?, NULL, ?)", lignes)
    return con


def test_epargne_negative_explique_la_capacite_sans_changer_son_etat():
    con = entrepot([("21001", "FI3", None, 50000.0, -2000.0, "non_diffuse_maille"),
                    ("21001", "FI2", -1.5, -2000.0, 130000.0, "valeur")])
    anomalies.detecter(con, DEFS)
    lignes = {r[0]: r[1:] for r in con.execute("SELECT detecteur, niveau, remplace_raison, texte FROM anomalies").fetchall()}
    assert lignes["denominateur_negatif"][:2] == ("attention", True)
    assert "épargne brute" in lignes["denominateur_negatif"][2] and "−2" in lignes["denominateur_negatif"][2]
    assert lignes["epargne_negative"][:2] == ("info", False)
    assert con.execute("SELECT etat FROM valeurs WHERE indicateur = 'FI3'").fetchone()[0] == "non_diffuse_maille"


def test_part_impossible_et_valeur_isolee_avec_explication():
    lignes = [(f"21{i:03d}", "L02", 4.0 + (i % 5) * 0.1, 4.0, 100.0, "valeur") for i in range(40)]
    lignes += [("21900", "L02", 140.0, 140.0, 100.0, "valeur"), ("21901", "L02", 40.0, 4.0, 10.0, "valeur")]
    con = entrepot(lignes)
    anomalies.detecter(con, DEFS)
    dets = {(c, d): t for c, d, t in con.execute("SELECT code, detecteur, texte FROM anomalies").fetchall()}
    assert ("21900", "part_impossible") in dets
    assert "très peu de cas" in dets[("21901", "valeur_isolee")]


def test_rupture_de_serie_expliquee_par_une_fusion():
    assert "fusion" in anomalies.ruptures([(2017, 100.0), (2023, 180.0)], True)[0]
    assert anomalies.ruptures([(2017, 100.0), (2023, 105.0)], False) == []


def test_decisions_en_attente_incluent_les_seuils_provisoires():
    decisions = methode.decisions_en_attente({"FI1": {"libelle": "Dépenses"}})
    assert any("population DGF" in d["texte"] for d in decisions)
    assert any("écarts absolus médians" in d["texte"] for d in decisions)


def test_methode_publiee_et_anomalies_sur_les_fiches(chaine):
    site = CONFIG.sorties / "site"
    catalogue = json.loads((site / "catalogue.json").read_text(encoding="utf-8"))
    d04 = next(e for e in catalogue if e["id"] == "D04")
    assert d04["methode"]["calcul"] and d04["methode"]["regles"] and d04["methode"]["choix"]
    assert not any("RG" in t for t in d04["methode"]["regles"])  # les codes de règle restent dans le code
    controles = json.loads((site / "controles.json").read_text(encoding="utf-8"))
    assert controles["detecteurs"] and controles["decisions"]
    fiche = json.loads((site / "communes" / "21425-montbard.json").read_text(encoding="utf-8"))
    assert all("anomalies" in b for b in fiche["indicateurs"])


def test_nombres_publies_stables_aux_derniers_chiffres_pres():
    from proto.publication import stabiliser

    a, b = stabiliser({"v": [9.731202130025535]}), stabiliser({"v": [9.731202130025531]})
    assert a == b and stabiliser(-0.0) == 0.0 and stabiliser(3) == 3


def test_menages_sans_voiture_expliques_par_le_centre_urbain():
    defs = {"M02": {"libelle": "Sans voiture", "unite": "%", "decimales": 1, "agregation": "ratio", "comparable": True,
                    "calcul": {"type": "ratio"}}}
    lignes = [(f"21{i:03d}", "M02", 5.0 + (i % 5) * 0.1, 50.0, 1000.0, "valeur") for i in range(40)]
    lignes += [("21900", "M02", 30.0, 3000.0, 10000.0, "valeur")]
    con = entrepot(lignes)
    con.execute("CREATE TABLE ref_grille (code VARCHAR, niveau7 VARCHAR)")
    con.execute("INSERT INTO ref_grille VALUES ('21900', '1')")
    anomalies.detecter(con, defs)
    texte = con.execute("SELECT texte FROM anomalies WHERE code = '21900'").fetchone()[0]
    assert "centre urbain" in texte
