"""Naissances (S028), décès (S367) et solde naturel de chaque année, sur un entrepôt fictif en mémoire."""

import re
import shutil
import subprocess
from pathlib import Path

import duckdb
import pytest

from proto.publication import serie_de_vue
from proto.vues import societe
from proto.vues.base import Portee, Territoire, barres_annuelles

RACINE = Path(__file__).resolve().parent.parent
PORTEE = Portee(
    communes=[Territoire("commune", "99001", "A"), Territoire("commune", "99002", "B"),
              Territoire("commune", "99003", "C")],
    epci=[Territoire("epci", "E1", "Communauté")],
    departement=Territoire("departement", "99", "Département"),
    membres={"E1": ["99001", "99002", "99003"]},
    population={},
)
ANNEES = [2008, 2009, 2010, 2011]


def _entrepot(naissances: dict[str, list], deces: dict[str, list] | None) -> duckdb.DuckDBPyConnection:
    """{code: une valeur par année de ANNEES, None si l'année est absente du fichier}."""
    con = duckdb.connect()
    objets = {"E1": "EPCI", "99": "DEP"}
    for table, mesure, valeurs in (("brut_S028", "LVB", naissances), ("brut_S367", "DTH", deces)):
        if valeurs is None:
            continue
        con.execute(f"CREATE TABLE {table} (GEO VARCHAR, GEO_OBJECT VARCHAR, TIME_PERIOD VARCHAR, EC_MEASURE VARCHAR, "
                    "OBS_VALUE VARCHAR)")
        for code, vals in valeurs.items():
            for a, v in zip(ANNEES, vals, strict=True):
                if v is not None:
                    con.execute(f"INSERT INTO {table} VALUES (?, ?, ?, ?, ?)",
                                [code, objets.get(code, "COM"), str(a), mesure, str(v)])
    return con


def _vues(con):
    return {cle: {v["id"]: v for v in vues} for cle, vues in societe.vues_etat_civil(con, PORTEE).items()}


def test_naissances_et_deces_sur_une_seule_echelle_et_solde_de_chaque_annee():
    v = _vues(_entrepot({"99001": [30, 28, 20, 18], "E1": [60, 50, 40, 30]},
                        {"99001": [20, 25, 24, 25], "E1": [50, 50, 45, 50]}))
    n = v["commune", "99001"]["naissances"]
    assert [s["nom"] for s in n["series"]] == ["Naissances domiciliées", "Décès domiciliés"]
    assert n["lecture"] == "18 naissances et 25 décès en 2011, contre 30 naissances et 20 décès en 2008."
    s = v["commune", "99001"]["solde_naturel"]
    assert s["type"] == "barres_annuelles"
    assert s["annees"] == ANNEES and s["valeurs"] == [10, 3, -4, -7]
    assert s["textes"] == ["+10", "+3", "−4", "−7"]
    assert [(d["nom"], d["textes"][0]) for d in s["details"]] == [("Naissances", "30"), ("Décès", "20")]
    assert s["lecture"] == ("En 2011 : 18 naissances et 25 décès, soit un solde naturel de −7. "
                            "Plus de décès que de naissances chaque année depuis 2010.")
    assert "De 2008 à 2011 : 96 naissances et 94 décès, soit un solde naturel de +2 sur la période." in s["notes"]
    # La précaution sur les petits nombres n'est dite qu'à une commune.
    assert societe.PEU_D_EVENEMENTS in s["notes"]
    assert societe.PEU_D_EVENEMENTS not in v["epci", "E1"]["solde_naturel"]["notes"]


def test_un_zero_publie_est_un_zero_et_une_annee_absente_n_a_pas_de_solde():
    v = _vues(_entrepot({"99001": [0, 4, 2, 3], "99002": [1, None, 2, 2]},
                        {"99001": [0, 0, 5, 3], "99002": [1, 2, 3, 2]}))
    s = v["commune", "99001"]["solde_naturel"]
    assert s["valeurs"] == [0, 4, -3, 0] and s["textes"][0] == "0"
    # « 0 naissance », « 1 naissance » : au singulier ; « décès » ne change pas.
    assert v["commune", "99001"]["naissances"]["lecture"] == ("3 naissances et 3 décès en 2011, contre 0 naissance et "
                                                             "0 décès en 2008.")
    # Solde nul la dernière année : aucune phrase sur une suite d'années.
    assert s["lecture"].endswith("soit un solde naturel de 0.")
    b = v["commune", "99002"]["solde_naturel"]
    assert b["valeurs"] == [0, None, -1, 0] and b["textes"][1] is None
    assert b["details"][0]["textes"][1] is None and b["details"][1]["textes"][1] == "2"
    # Le total de la période n'additionne que les années où les deux nombres sont connus.
    assert any("5 naissances et 6 décès" in n for n in b["notes"])
    assert ("commune", "99003") not in v


def test_meme_sens_sur_toute_la_serie_les_deux_bornes_sont_dites():
    v = _vues(_entrepot({"99001": [30, 28, 30, 31]}, {"99001": [20, 25, 24, 25]}))["commune", "99001"]
    # Rien n'est dit d'avant la première année du fichier.
    assert v["solde_naturel"]["lecture"].endswith("Plus de naissances que de décès chaque année de 2008 à 2011.")


def test_sans_le_fichier_des_deces_la_courbe_des_naissances_reste_seule():
    v = _vues(_entrepot({"99001": [30, 28, 20, 18]}, None))["commune", "99001"]
    assert v["naissances"]["titre"] == "Naissances domiciliées" and v["naissances"]["unite"] == "naissances"
    assert v["naissances"]["lecture"] == "18 naissances en 2011, contre 30 naissances en 2008."
    assert "solde_naturel" not in v
    assert societe.vues_etat_civil(duckdb.connect(), PORTEE) == {}


def test_textes_fixes_sans_date_ni_code():
    for texte in (societe.CHAMP_ETAT_CIVIL, societe.PEU_D_EVENEMENTS):
        assert not re.search(r"\b(19|20)\d{2}\b", texte) and not re.search(r"\bRG\d", texte)


def test_series_de_l_axe_du_temps():
    v = _vues(_entrepot({"99001": [30, 28, 20, 18]}, {"99001": [20, 25, 24, 25]}))["commune", "99001"]
    assert serie_de_vue(v["naissances"], {"serie": "Décès domiciliés"}) == (ANNEES, [20, 25, 24, 25])
    assert serie_de_vue(v["solde_naturel"], {}) == (ANNEES, [10, 3, -4, -7])
    # Sans le fichier des décès, la série des décès n'existe pas : elle n'est pas remplacée par une autre.
    seul = _vues(_entrepot({"99001": [30, 28, 20, 18]}, None))["commune", "99001"]
    assert serie_de_vue(seul["naissances"], {"serie": "Décès domiciliés"}) is None


def test_barres_annuelles_dites_par_le_signe_autant_que_par_la_couleur():
    v = barres_annuelles("x", "X", "S367", "u", "Solde", [(2020, 2.0), (2021, None)], [("A", [1.0, None])], "", "plus",
                         "moins")
    assert v["textes"] == ["+2", None] and v["periode"] == "2020-2021"
    graphiques = RACINE / "site" / "src" / "lib" / "composants"
    composant = (graphiques / "graphiques" / "BarresAnnuelles.svelte").read_text(encoding="utf-8")
    for attendu in ("{vue.plus}", "{vue.moins}", "<Tableau", "aria-label", "{#if v}"):
        assert attendu in composant
    # Le graphique est servi sur la page du thème et dans « L'essentiel » de la carte.
    for fichier in ("Vue.svelte", "SalleDesCartes.svelte"):
        assert "<BarresAnnuelles" in (graphiques / fichier).read_text(encoding="utf-8")


@pytest.mark.skipif(shutil.which("node") is None, reason="Node absent du poste")
def test_axes_negatifs_avec_le_vrai_signe_moins():
    r = subprocess.run([shutil.which("node"), str(RACINE / "tests" / "js" / "texte.mjs"), str(RACINE)],
                       capture_output=True, encoding="utf-8", errors="replace", timeout=60, check=False)
    assert r.returncode == 0, r.stderr
