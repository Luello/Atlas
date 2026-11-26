"""Établissements ouverts et fermés (répertoire SIRENE, S347), sur un entrepôt fictif en mémoire."""

import re

import duckdb
import pytest
import yaml

from proto.config import CONFIG, RACINE
from proto.vues import economie
from proto.vues.base import Portee, Territoire
from proto.vues.methodes import METHODES_VUES

PORTEE = Portee(
    communes=[Territoire("commune", "99001", "A"), Territoire("commune", "99002", "B"),
              Territoire("commune", "99003", "C")],
    epci=[Territoire("epci", "E1", "Communauté")],
    departement=Territoire("departement", "99", "Département"),
    membres={"E1": ["99001", "99002", "99003"]},
    population={},
)
STOCK = "Sirene : Fichier StockEtablissement - 01 novembre 2026 (format parquet) : 12 lignes"
COLONNES = ["siret", "siren", "code_commune", "etat", "date_creation", "date_debut", "activite", "nomenclature",
            "categorie_juridique", "fichier"]


def _verrou(monkeypatch, titre: str | None = STOCK) -> None:
    fichiers = [] if titre is None else [{"fichier": "S347/etablissements.csv", "titre": titre}]
    monkeypatch.setattr(economie, "lire_verrou", lambda: {"S347": {"fichiers": fichiers}})


def _entrepot(etablissements: list[tuple]) -> duckdb.DuckDBPyConnection:
    """Un établissement : (commune, état, création, début de la dernière période, activité, nomenclature, catégorie
    juridique de son unité légale)."""
    con = duckdb.connect()
    con.execute("CREATE TABLE ref_passage (ancien_code VARCHAR, code VARCHAR)")
    con.execute("INSERT INTO ref_passage VALUES ('99009', '99001')")
    con.execute(f"CREATE TABLE brut_S347 ({', '.join(f'{c} VARCHAR' for c in COLONNES)})")
    for n, (commune, etat, creation, debut, activite, nomenclature, categorie) in enumerate(etablissements):
        siren = f"{n:09d}"
        con.execute("INSERT INTO brut_S347 VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL, ?)",
                    [f"{siren}00011", siren, commune, etat, creation, debut, activite, nomenclature,
                     "C:/x/S347/etablissements.csv"])
        con.execute("INSERT INTO brut_S347 (siren, categorie_juridique, fichier) VALUES (?, ?, ?)",
                    [siren, categorie, "C:/x/S347/unites_legales.csv"])
    return con


def _vues(con):
    return {cle: {v["id"]: v for v in x} for cle, x in economie.vues_ouvertures(con, PORTEE).items()}


def _points(v, i):
    return {a: n for a, n, *_ in v["series"][i]["points"]}


BASE = [
    ("99001", "A", "2025-03-01", "2025-03-01", "47.11F", "NAFRev2", "1000"),  # entrepreneur individuel
    ("99001", "A", "2025-06-01", "2025-06-01", "68.20B", "NAFRev2", "6540"),
    ("99009", "A", "2025-07-01", "2025-07-01", "62.01Z", "NAFRev2", "5710"),  # ancien code de 99001
    ("99001", "F", "2012-01-01", "2025-12-31", "47.11F", "NAFRev2", "5499"),  # fermé en 2025
    ("99001", "F", "2001-01-01", "2010-05-01", "52.1A", "NAFRev1", "5499"),  # fermé en 2010, ancienne nomenclature
    ("99001", "A", "2026-02-01", "2026-02-01", "47.11F", "NAFRev2", "1000"),  # année incomplète : pas comptée
    ("99001", "A", "1990-01-01", "2024-01-01", "47.11F", "NAFRev2", "5499"),  # actif : sa période n'est pas une fermeture
    ("99001", "F", "2007-01-01", "2026-03-01", "47.11F", "NAFRev2", "5499"),  # ouvert avant, fermé l'année en cours
    ("99001", "F", "2015-01-01", "", "47.11F", "NAFRev2", "5499"),  # fermé sans date : aucune année
    ("99002", "A", "2020-01-01", "2020-01-01", "01.11Z", "NAFRev2", "1000"),
]


def test_ouverts_et_fermes_par_annee_complete(monkeypatch):
    _verrou(monkeypatch)
    v = _vues(_entrepot(BASE))
    a = v["commune", "99001"]["ouvertures_fermetures"]
    assert a["type"] == "courbe" and a["source"] == "S347" and a["periode"] == "2008-2025"
    assert [s["nom"] for s in a["series"]] == ["Établissements ouverts", "Établissements fermés"]
    ouverts, fermes = _points(a, 0), _points(a, 1)
    assert list(ouverts) == list(range(2008, 2026))
    assert ouverts[2025] == 3 and ouverts[2012] == 1 and ouverts[2015] == 1 and sum(ouverts.values()) == 5
    assert fermes[2025] == 1 and fermes[2010] == 1 and sum(fermes.values()) == 2
    assert a["lecture"] == ("En 2025, 3 établissements ouverts, dont 1 par des entrepreneurs individuels, et 1 fermé : "
                            "2 de plus en activité.")
    assert any("état au 1er novembre 2026" in n for n in a["notes"])
    assert economie.NOTE_DEMENAGEMENT in a["notes"]
    # L'intercommunalité additionne ses communes ; une commune sans aucun établissement n'a pas de vue.
    e = v["epci", "E1"]["ouvertures_fermetures"]
    assert _points(e, 0)[2020] == 1 and _points(e, 0)[2025] == 3
    assert ("commune", "99003") not in v
    # Une année sans ouverture ni fermeture compte pour zéro : le répertoire est exhaustif.
    assert _points(v["commune", "99002"]["ouvertures_fermetures"], 0)[2025] == 0
    assert v["commune", "99002"]["ouvertures_fermetures"]["lecture"] == "En 2025, aucun établissement ouvert ni fermé."
    # Sans entrepreneur individuel parmi les ouverts, pas de « dont » ; autant d'ouverts que de fermés.
    con = _entrepot([("99001", "A", "2025-03-01", "", "47.11F", "NAFRev2", "5710"),
                     ("99001", "F", "2012-01-01", "2025-12-31", "47.11F", "NAFRev2", "5499")])
    assert _vues(con)["commune", "99001"]["ouvertures_fermetures"]["lecture"] == (
        "En 2025, 1 établissement ouvert et 1 fermé : autant d'ouverts que de fermés.")
    con = _entrepot([("99001", "F", "2012-01-01", "2025-12-31", "47.11F", "NAFRev2", "5499")])
    assert _vues(con)["commune", "99001"]["ouvertures_fermetures"]["lecture"] == (
        "En 2025, 0 établissement ouvert et 1 fermé : 1 de moins en activité.")


def test_par_grand_secteur_dans_l_ordre_de_la_nomenclature(monkeypatch):
    _verrou(monkeypatch)
    lignes = [("99001", "A", f"202{i % 5 + 1}-01-01", "", "47.11F", "NAFRev2", "5499") for i in range(10)]
    lignes += [("99001", "F", "2010-01-01", f"202{i % 5 + 1}-06-01", "43.21A", "NAFRev2", "5499") for i in range(6)]
    lignes += [("99001", "A", "2023-01-01", "", "43.21A", "NAFRev2", "5499") for _ in range(2)]
    lignes += [("99001", "A", "2024-01-01", "", "01.11Z", "NAFRev2", "1000"),
               ("99001", "F", "1999-01-01", "2022-01-01", "52.1A", "NAFRev1", "5499"),
               ("99001", "F", "2015-01-01", "2020-01-01", "47.11F", "NAFRev2", "5499")]  # avant les cinq ans
    g = _vues(_entrepot(lignes))["commune", "99001"]["ouvertures_secteurs"]
    assert g["type"] == "grille" and g["periode"] == "2021-2025"
    assert g["entetes"] == ["Grand secteur", "Ouverts", "Fermés", "Solde"]
    assert [(x["libelle"], [c["texte"] for c in x["cellules"]]) for x in g["lignes"]] == [
        ("Agriculture, sylviculture et pêche", ["1", "0", "+1"]),
        ("Construction", ["2", "6", "−4"]),
        ("Commerce de gros et de détail, transports, hébergement et restauration", ["10", "0", "+10"]),
        (economie.NON_CLASSEE, ["0", "1", "−1"]),
        ("Ensemble", ["13", "7", "+6"]),
    ]
    assert g["lecture"] == ("De 2021 à 2025, 13 établissements ouverts et 7 fermés. Plus de fermetures que "
                            "d'ouvertures : Construction.")
    assert any(n.startswith(f"« {economie.NON_CLASSEE} »") for n in g["notes"])


def test_detail_par_secteur_sous_le_seuil_non_publie(monkeypatch):
    _verrou(monkeypatch)
    g = _vues(_entrepot(BASE))["commune", "99002"]["ouvertures_secteurs"]
    assert g["type"] == "etat" and g["etat"] == "non_diffuse_maille"
    assert str(CONFIG.denominateur_non_diffusion) in g["raison"] and "2021 à 2025" in g["raison"]


def test_sans_date_du_stock_rien_n_est_deduit(monkeypatch):
    _verrou(monkeypatch, None)
    assert economie.vues_ouvertures(_entrepot(BASE), PORTEE) == {}
    _verrou(monkeypatch, "Sirene : Fichier StockEtablissement - 01 janvier 2027 (format parquet)")
    assert economie.date_du_stock() == (2027, "1er janvier 2027")
    assert _vues(_entrepot(BASE))["commune", "99001"]["ouvertures_fermetures"]["periode"] == "2008-2026"
    _verrou(monkeypatch, "Sirene : Fichier StockEtablissement - 15 mars 2026 (format parquet)")
    assert economie.date_du_stock() == (2026, "15 mars 2026")


@pytest.mark.parametrize(("division", "code"), [(1, "AZ"), (3, "AZ"), (4, None), (5, "BE"), (39, "BE"), (40, None),
                                                 (41, "FZ"), (56, "GI"), (68, "LZ"), (82, "MN"), (88, "OQ"),
                                                 (99, "RU"), (None, None)])
def test_grands_secteurs_de_la_naf(division, code):
    assert economie.grand_secteur(division) == code


def test_contrats_et_textes_fixes():
    sous_themes = yaml.safe_load((RACINE / "contenus" / "sous-themes.yaml").read_text(encoding="utf-8"))
    question = next(q for qs in sous_themes["themes"].values() for q in qs if q["id"] == "entreprises")
    assert {"theme": "emploi-et-economie", "id": "ouvertures_fermetures"} in question["vues"]
    # Le graphique montre déjà les deux séries : « Dans le temps » ne les répète pas.
    assert not {"etablissements-ouverts", "etablissements-fermes"} & set(question["series"])
    dimensions = (RACINE / "contenus" / "dimensions.yaml").read_text(encoding="utf-8")
    assert "vue: ouvertures_fermetures, serie: Établissements ouverts" in dimensions
    assert METHODES_VUES["ouvertures_fermetures"] and METHODES_VUES["ouvertures_secteurs"]
    textes = [economie.NOTE_DEMENAGEMENT, economie.NOTE_CHAMP_SIRENE, economie.NOTE_RETARD, economie.NON_CLASSEE,
              *METHODES_VUES["ouvertures_fermetures"], *METHODES_VUES["ouvertures_secteurs"]]
    for texte in textes:
        assert not re.search(r"RG\d|(?:19|20)\d\d", texte), texte
    assert [code for code, *_ in economie.GRANDS_SECTEURS] == ["AZ", "BE", "FZ", "GI", "JZ", "KZ", "LZ", "MN", "OQ",
                                                               "RU"]
