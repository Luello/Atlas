"""Nuances politiques : rattachement des élus par nom et territoire, nuance du conseil, couche de la carte."""

import duckdb
import pytest

from proto import cartographie as k
from proto import nuances as n


@pytest.fixture()
def con():
    c = duckdb.connect()
    c.execute("CREATE TABLE brut_S333 (NOMPSN VARCHAR, PREPSN VARCHAR, CODCOM VARCHAR, CODE_NUANCE_DE_LISTE VARCHAR)")
    c.executemany("INSERT INTO brut_S333 VALUES (?, ?, ?, ?)", [
        ("D'ANGELO", "Élodie", "21001", "LDVD"), ("MARTIN", "Paul", "21001", "LDVD"),
        ("DURAND", "Anne", "21001", "LUG"),
        ("PETIT", "Luc", "21002", ""), ("ROUX", "Léa", "21002", ""),
        ("BLANC", "Jean", "21003", "LDVD"), ("NOIR", "Marie", "21003", "LUG"),  # égalité
        ("MARTIN", "Paul", "21005", "LUG"),  # homonyme dans une autre commune
        ("AUTRE", "Dept", "25001", "LRN"),  # hors du département
    ])
    c.execute("CREATE TABLE brut_S334 AS SELECT * FROM brut_S333 WHERE false")
    c.execute("INSERT INTO brut_S334 VALUES ('LEGRAND', 'Hugo', '21004', 'LSOC')")
    c.execute('CREATE TABLE brut_S335 ("Code nuance de liste" VARCHAR, "Nuance de liste" VARCHAR)')
    c.executemany("INSERT INTO brut_S335 VALUES (?, ?)", [("LDVD", "Liste divers droite"),
                                                          ("LUG", "Liste d'union à gauche"), (None, None)])
    colonnes = ", ".join(f'"Nuance candidat {i}" VARCHAR, "Nom candidat {i}" VARCHAR, "Prénom candidat {i}" VARCHAR, '
                         f'"Elu {i}" VARCHAR' for i in range(1, 5))
    c.execute(f'CREATE TABLE brut_S336 ("Code circonscription législative" VARCHAR, {colonnes})')
    c.execute("INSERT INTO brut_S336 VALUES ('2101', 'RN', 'X', 'Y', NULL, 'UG', 'GODARD', 'Océane', 'élu', "
              "NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL)")
    c.execute("CREATE TABLE brut_S337 (NOMPSN VARCHAR, PREPSN VARCHAR, CODE_NUA VARCHAR, CODDPT VARCHAR)")
    c.execute("INSERT INTO brut_S337 VALUES ('HOUPERT', 'Alain', 'LR', '21'), ('AILLEURS', 'Zoé', 'SOC', '25')")
    c.execute('CREATE TABLE brut_S338 ("Code nuance" VARCHAR, "Nuance du candidat" VARCHAR)')
    c.execute("INSERT INTO brut_S338 VALUES ('LR', 'Les Républicains')")
    return c


def test_cle_comparable_d_un_fichier_a_l_autre():
    assert n.cle("Élodie", "D'ANGELO") == n.cle("ELODIE", "d angelo") == "ELODIE D ANGELO"
    assert n.cle("Jean-Marc", "LE  PEN") == "JEAN MARC LE PEN"
    assert n.cle("Prénom1", "NOM0-1") != n.cle("Prénom2", "NOM0-2")  # chiffres gardés : pas de fusion


def test_elu_rattache_a_la_nuance_de_sa_liste(con):
    nu = n.Nuances(con, "21")
    assert nu.municipal("21001", "Elodie", "D’ANGELO".replace("’", "'")) == "LDVD"
    assert nu.municipal("21002", "Luc", "PETIT") == ""  # élu, mais nuance non attribuée par le ministère
    assert nu.municipal("21001", "Inconnu", "PERSONNE") is None
    assert nu.municipal("25001", "Dept", "AUTRE") is None  # autre département : non chargé
    assert nu.municipal("21004", "Hugo", "LEGRAND") == "LSOC"  # élu au second tour


def test_nuance_la_plus_representee_au_conseil_et_egalite(con):
    nu = n.Nuances(con, "21")
    m = nu.majorite("21001")
    assert (m["nuance"], m["elus"], m["total"], m["famille"]) == ("LDVD", 2, 3, "droite")
    assert m["libelle"] == "Liste divers droite" and m["couleur"].startswith("#")
    assert nu.majorite("21002")["famille"] == n.NON_ATTRIBUEE
    assert nu.majorite("21003") is None  # égalité : aucune couleur choisie à la place du ministère
    assert nu.majorite("21999") is None


def test_elu_communautaire_rattache_seulement_sans_ambiguite(con):
    nu = n.Nuances(con, "21")
    assert nu.intercommunal(["21001", "21002"], "Paul", "MARTIN") == "LDVD"
    assert nu.intercommunal(["21001", "21005"], "Paul", "MARTIN") is None  # deux communes : pas de choix


def test_parlementaires(con):
    nu = n.Nuances(con, "21")
    assert nu.depute("2101", "Océane", "GODARD") == "UG"
    assert nu.depute("2101", "Y", "X") is None  # candidat non élu
    assert nu.senateur("Alain", "HOUPERT") == "LR" and nu.senateur("Zoé", "AILLEURS") is None
    assert nu.decrire("UG")["libelle"] == "Union de la gauche"  # grille, faute de fichier de libellés
    assert nu.decrire("LR")["libelle"] == "Les Républicains"


def test_decrire_sans_nuance_et_nuance_hors_grille(con):
    nu = n.Nuances(con, "21")
    assert nu.decrire(None) == {"nuance": None, "libelle": None, "famille": None, "famille_libelle": None,
                                "couleur": None}
    assert nu.decrire("")["libelle"] == "Nuance non attribuée"
    x = nu.decrire("ZZZ")
    assert x["libelle"] == "ZZZ" and x["famille"] is None and x["couleur"] is None


def test_grille_coherente():
    g = n.grille()
    assert set(g["ordre"]) == set(g["familles"])
    assert set(g["codes"].values()) <= set(g["familles"])
    assert all(f["couleur"].startswith("#") for f in g["familles"].values())


def test_couche_de_categories_et_son_apercu():
    g = n.grille()
    cou = k.couche_categories("x", "X", None, "S", "2026", {"a": ("droite", "Liste divers droite (LDVD)"),
                                                            "b": ("gauche", "Liste d'union à gauche (LUG)"),
                                                            "c": None}, g["familles"], g["ordre"])
    assert [c["libelle"] for c in cou["classes"]] == ["Gauche", "Droite"]  # ordre de la grille, familles présentes
    assert cou["valeurs"]["a"] == {"k": 1, "t": "Liste divers droite (LDVD)"}
    assert cou["valeurs"]["c"] == {"m": "Pas encore disponible"} and cou["etats"][0]["n"] == 1
    assert cou["classes"][0]["teinte"] == f"--nuance-gauche, {g['familles']['gauche']['couleur']}"
    fond = {"viewBox": "0 0 10 10", "largeur": 10, "communes": {"a": {"d": "M0 0l1 0 0 1z", "x": 0, "y": 0}},
            "epci": "", "departement": ""}
    assert g["familles"]["droite"]["couleur"] in k.apercu(fond, cou, {}, "X")  # couleur de secours de la teinte
