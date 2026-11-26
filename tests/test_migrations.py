"""Résidence un an avant le recensement (S368) : d'où viennent les habitants, sur un entrepôt fictif en mémoire."""

import re

import duckdb
import yaml

from proto.config import CONFIG, RACINE
from proto.vues import societe
from proto.vues.base import Portee, Territoire

PORTEE = Portee(
    communes=[Territoire("commune", "99001", "A"), Territoire("commune", "99002", "B"),
              Territoire("commune", "99003", "C")],
    epci=[Territoire("epci", "E1", "Communauté")],
    departement=Territoire("departement", "99", "Département"),
    membres={"E1": ["99001", "99002", "99003"]},
    population={},
)
ZONES = ("11", "12", "21", "22", "23", "24", "25T32")
OBJETS = {"E1": "EPCI", "99": "DEP", "F": "FRANCE"}


def _entrepot(donnees: dict, ages: dict | None = None) -> duckdb.DuckDBPyConnection:
    """donnees : {(code, période): effectifs dans l'ordre de ZONES, None si la ligne manque}."""
    con = duckdb.connect()
    con.execute("CREATE TABLE brut_S368 (GEO VARCHAR, GEO_OBJECT VARCHAR, TIME_PERIOD VARCHAR, RP_MEASURE VARCHAR, "
                "AGE VARCHAR, PREV_RES_AREA VARCHAR, OBS_VALUE VARCHAR)")

    def ajouter(code, periode, age, zone, v):
        if v is not None:
            con.execute("INSERT INTO brut_S368 VALUES (?, ?, ?, 'POP', ?, ?, ?)",
                        [code, OBJETS.get(code, "COM"), periode, age, zone, str(v)])

    for (code, periode), valeurs in donnees.items():
        z = dict(zip(ZONES, valeurs, strict=True))
        for zone, v in z.items():
            ajouter(code, periode, "Y_GE1", zone, v)
        ajouter(code, periode, "Y_GE1", "20_30", sum(z[k] or 0 for k in ZONES[2:]))
        ajouter(code, periode, "Y_GE1", "_T", sum(v or 0 for v in valeurs))
    for (code, periode), tranches in (ages or {}).items():
        for age, v in zip(("Y1T14", "Y15T24", "Y25T54", "Y_GE55"), tranches, strict=True):
            ajouter(code, periode, age, "20_30", v)
    return con


def _vues(con):
    return {cle: {v["id"]: v for v in vues} for cle, vues in societe.vues_migrations(con, PORTEE).items()}


# Même logement, même commune, autre commune du département, autre département, métropole, DOM, hors métropole ou DOM.
A_2023 = [9000, 300, 400, 100, 120, 20, 60]  # 10 000 habitants, 700 venus d'une autre commune
DEP_2023 = [180000, 8000, 7000, 2000, 2400, 100, 500]  # 200 000 habitants, 12 000 d'une autre commune, 5 000 de l'extérieur
FRANCE = [800000, 100000, 60000, 20000, 15000, 1000, 4000]


def test_la_part_est_celle_de_tous_les_habitants_et_le_meme_logement_n_a_pas_de_barre():
    v = _vues(_entrepot({("99001", "2023"): A_2023, ("99", "2023"): DEP_2023, ("F", "2023"): FRANCE}))
    r = v["commune", "99001"]["residence_anterieure"]
    assert [x["libelle"] for x in r["lignes"]] == [
        "Même commune", "Autre commune du département", "Autre département de la région", "Autre région de France",
        "Étranger ou collectivité d'outre-mer"]
    # Métropole et départements d'outre-mer réunis ; le dénominateur est l'ensemble des habitants d'un an ou plus.
    assert [x["mesure"] for x in r["lignes"]] == [3.0, 4.0, 1.0, 1.4, 0.6]
    assert r["references"] == ["Département", "France"]
    assert [x["mesure"] for x in r["lignes"][1]["refs"]] == [3.5, 6.0]
    assert r["notes"][0] == ("En part de l'ensemble des habitants d'un an ou plus ; les autres (90,0 %) vivaient déjà dans "
                             "le même logement.")


def test_phrase_de_la_commune_et_recensement_compare():
    con = _entrepot({("99001", "2023"): A_2023, ("99001", "2017"): [9200, 200, 300, 60, 30, 5, 5],
                     ("99001", "2012"): [9000, 200, 800, 0, 0, 0, 0], ("99", "2023"): DEP_2023})
    r = _vues(con)["commune", "99001"]["residence_anterieure"]
    assert r["lecture"].replace(" ", " ") == (
        "Un an plus tôt, 700 habitants vivaient dans une autre commune (7,0 %, contre 4,1 % au recensement de 2017 et 6,0 % "
        "pour l'ensemble du département), dont 400 dans le département.")
    # La période la plus ancienne n'est jamais lue.
    assert "2012" not in str(r)


def test_moins_de_six_ans_entre_deux_recensements_rien_n_est_compare():
    con = _entrepot({("99001", "2023"): A_2023, ("99001", "2018"): A_2023})
    assert "2018" not in _vues(con)["commune", "99001"]["residence_anterieure"]["lecture"]


def test_petit_effectif_ordre_de_grandeur_sans_comparaison():
    con = _entrepot({("99001", "2023"): [300, 5, 20, 4, 3, 0, 1], ("99001", "2017"): A_2023, ("99", "2023"): DEP_2023})
    r = _vues(con)["commune", "99001"]["residence_anterieure"]
    assert r["lecture"] == ("Un an plus tôt, environ 28 habitants vivaient dans une autre commune (8,4 %) : moins de "
                            f"{CONFIG.rp_prudence} personnes, ordre de grandeur seulement.")
    assert all(x["fiabilite"] == "C" for x in r["lignes"])


def test_moins_de_vingt_changements_l_origine_n_est_pas_detaillee_et_un_zero_est_dit():
    v = _vues(_entrepot({("99001", "2023"): [300, 5, 8, 1, 0, 0, 0], ("99002", "2023"): [60, 0, 1, 0, 0, 0, 0],
                         ("99003", "2023"): [40, 0, 0, 0, 0, 0, 0], ("99", "2023"): DEP_2023}))
    a = v["commune", "99001"]["residence_anterieure"]
    assert a["type"] == "faits"
    assert [x["libelle"] for x in a["lignes"]] == ["Même logement", "Autre logement de la commune", "Autre commune"]
    assert a["lignes"][2]["valeur_texte"] == "9 (2,9 %)"
    assert a["notes"][0].startswith(f"Moins de {CONFIG.denominateur_non_diffusion} habitants")
    assert "département" not in str(a["lignes"])
    assert v["commune", "99002"]["residence_anterieure"]["lecture"].startswith(
        "Un an plus tôt, environ 1 habitant vivait dans une autre commune")
    # Un zéro publié est un zéro, jamais un « moins de vingt » ; et aucun âge n'est annoncé pour personne.
    c = v["commune", "99003"]
    assert c["residence_anterieure"]["lecture"] == "Aucun habitant recensé ne vivait dans une autre commune un an plus tôt."
    assert c["residence_anterieure"]["notes"] == [societe.CHAMP_MIGRATIONS]
    assert "arrivants_ages" not in c


def test_moins_de_vingt_habitants_rien_n_est_publie():
    r = _vues(_entrepot({("99001", "2023"): [12, 1, 3, 0, 0, 0, 0]}))["commune", "99001"]["residence_anterieure"]
    assert r["type"] == "etat" and r["etat"] == "non_diffuse_maille" and "lecture" not in r


def test_intercommunalite_et_departement_disent_les_deplacements_internes():
    v = _vues(_entrepot({("E1", "2023"): A_2023, ("99", "2023"): DEP_2023, ("99", "2017"): DEP_2023,
                         ("F", "2023"): FRANCE},
                        {("E1", "2023"): [100, 200, 300, 100], ("99", "2023"): [1000, 4000, 6000, 1000]}))
    e = v["epci", "E1"]["residence_anterieure"]
    assert "dans une autre commune, de l'intercommunalité ou non (7,0 %" in e["lecture"]
    assert societe.DEPLACEMENTS_INTERNES["epci"] in e["notes"]
    d = v["departement", "99"]["residence_anterieure"]
    # Le département est lu par l'extérieur : 5 000 personnes, pas les 12 000 qui ont changé de commune.
    assert d["lecture"].replace(" ", " ") == (
        "Un an plus tôt, 5 000 habitants vivaient hors du département (2,5 %, contre 2,5 % au recensement de 2017 et 4,0 % "
        "pour la France) ; 7 000 vivaient dans une autre commune du département.")
    assert d["references"] == ["France"]
    assert societe.DEPLACEMENTS_INTERNES["departement"] in v["departement", "99"]["arrivants_ages"]["notes"]


def test_age_des_arrivants_et_seuil_de_diffusion():
    v = _vues(_entrepot({("99001", "2023"): A_2023, ("99002", "2023"): [60, 0, 10, 0, 0, 0, 0], ("99", "2023"): DEP_2023},
                        {("99001", "2023"): [70, 350, 210, 70], ("99002", "2023"): [2, 3, 4, 1],
                         ("99", "2023"): [1000, 4000, 6000, 1000]}))
    a = v["commune", "99001"]["arrivants_ages"]
    assert [(x["libelle"], x["mesure"]) for x in a["lignes"]] == [
        ("1 à 14 ans", 10.0), ("15 à 24 ans", 50.0), ("25 à 54 ans", 30.0), ("55 ans ou plus", 10.0)]
    assert a["lecture"] == "15 à 24 ans : 50,0 %, contre 33,3 % pour Département."
    # Sous le seuil de diffusion, l'âge n'est pas publié (RG16) ; la part des habitants, elle, l'est.
    assert v["commune", "99002"]["arrivants_ages"]["etat"] == "non_diffuse_maille"
    assert v["commune", "99002"]["residence_anterieure"]["type"] == "faits"


def test_une_valeur_absente_ne_donne_ni_total_ni_part():
    sans = _entrepot({("99001", "2023"): [9000, None, 400, 100, 120, 20, 60]})
    assert ("commune", "99001") not in _vues(sans)
    assert societe.vues_migrations(duckdb.connect(), PORTEE) == {}


def test_textes_fixes_sans_date_ni_code_et_questions_reliees():
    for texte in (societe.CHAMP_MIGRATIONS, *societe.DEPLACEMENTS_INTERNES.values()):
        assert not re.search(r"\b(19|20)\d{2}\b", texte) and not re.search(r"\bRG\d", texte)
    with open(RACINE / "contenus" / "sous-themes.yaml", encoding="utf-8") as f:
        questions = yaml.safe_load(f)["themes"]["population"]
    # Un graphique compact par question : le solde naturel d'un côté, les arrivées de l'autre.
    assert {q["id"]: [v["id"] for v in q["vues"]] for q in questions if "vues" in q} == {
        "evolution": ["solde_naturel"], "arrivees": ["residence_anterieure"]}
    carte = (RACINE / "site" / "src" / "lib" / "composants" / "SalleDesCartes.svelte").read_text(encoding="utf-8")
    assert "g.type === 'faits' && g.lecture" in carte
