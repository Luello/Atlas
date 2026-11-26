"""Vie économique des entreprises : sphères de l'économie (Flores, S371) et procédures collectives (BODACC, S372), sur
des entrepôts fictifs en mémoire."""

import json
import re
import shutil
import subprocess

import duckdb
import pytest
import yaml

from proto import procedures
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


# ---------------------------------------------------------------- lecture du BODACC


@pytest.mark.parametrize(("texte", "iso"), [
    ("2017-12-01", "2017-12-01"),
    ("4 décembre 2009", "2009-12-04"),
    ("1er\xa0juillet\xa02008", "2008-07-01"),
    ("23\xa0juin\xa02009", "2009-06-23"),
    ("4 d\ufffdcembre 2009", "2009-12-04"),  # accents perdus par le producteur
    ("15 ao\ufffdt 2011", "2011-08-15"),
    ("3 f\ufffdvrier 2012", "2012-02-03"),
    ("31 février 2020", ""),  # date impossible : jamais devinée
    ("2020-02-30", ""),
    ("décembre 2009", ""),
    ("", ""),
    (None, ""),
])
def test_date_du_jugement(texte, iso):
    assert procedures.date_du_jugement(texte) == iso


def test_siren_du_registre():
    assert procedures.siren_du_registre("422 188 854,422188854") == "422188854"
    assert procedures.siren_du_registre("983816539") == "983816539"
    assert procedures.siren_du_registre("") == "" and procedures.siren_du_registre(None) == ""
    assert procedures.siren_du_registre("12345678901234") == ""  # un numéro SIRET n'est pas pris pour un SIREN


def test_la_reduction_ne_garde_aucun_nom():
    jugement = {"type": "initial", "famille": "Jugement d'ouverture", "nature": "Jugement d'ouverture de liquidation "
                "judiciaire", "date": "17 novembre 2026", "complementJugement": "Mandataire : Maître Untel, pour M. "
                "Dupont Jean"}
    texte = ("\ufeffid;dateparution;typeavis;registre;jugement\n"
             f"B2;2026-11-25;annonce;\"983 816 539,983816539\";\"{json.dumps(jugement).replace(chr(34), chr(34) * 2)}\"\n"
             "A1;2026-11-24;rectificatif;;\n"
             "C3;2026-11-23;annonce;;pas du json\n")
    lignes = procedures.reduire(texte)
    assert procedures.COLONNES == ["identifiant", "parution", "type_avis", "siren", "famille", "nature",
                                   "date_jugement"]
    assert lignes == [
        ["A1", "2026-11-24", "rectificatif", "", "", "", ""],
        ["B2", "2026-11-25", "annonce", "983816539", "Jugement d'ouverture",
         "Jugement d'ouverture de liquidation judiciaire", "2026-11-17"],
        ["C3", "2026-11-23", "annonce", "", "", "", ""],
    ]
    assert "Dupont" not in repr(lignes) and "Untel" not in repr(lignes)
    assert "commercant" not in procedures.CHAMPS_LUS and "listepersonnes" not in procedures.CHAMPS_LUS


# ---------------------------------------------------------------- procédures collectives

OUVERTURE = "Jugement d'ouverture"
LJ = "Jugement d'ouverture de liquidation judiciaire"
RJ = "Jugement d'ouverture d'une proc\ufffddure de redressement judiciaire"  # accent perdu, comme dans le fichier
SV = "Jugement d'ouverture d'une procédure de sauvegarde"


def _entrepot(annonces: list[tuple], sieges: list[tuple], parutions=("2008-01-06", "2026-11-25")):
    """Annonce : (identifiant, type, SIREN, famille, nature, date du jugement). Siège : (SIREN, commune, activité,
    nomenclature)."""
    con = duckdb.connect()
    con.execute("CREATE TABLE ref_passage (ancien_code VARCHAR, code VARCHAR)")
    con.execute("INSERT INTO ref_passage VALUES ('99009', '99001')")
    con.execute("CREATE TABLE brut_S372 (identifiant VARCHAR, parution VARCHAR, type_avis VARCHAR, siren VARCHAR, "
                "famille VARCHAR, nature VARCHAR, date_jugement VARCHAR, fichier VARCHAR)")
    con.execute("INSERT INTO brut_S372 VALUES ('Z0', ?, 'annonce', NULL, 'Avis de dépôt', 'x', NULL, 'f'), "
                "('Z1', ?, 'annonce', NULL, 'Avis de dépôt', 'x', NULL, 'f')", list(parutions))
    if annonces:
        con.executemany("INSERT INTO brut_S372 VALUES (?, '2020-01-01', ?, ?, ?, ?, ?, 'f')", annonces)
    con.execute("CREATE TABLE brut_S347 (siren VARCHAR, siege VARCHAR, code_commune VARCHAR, activite VARCHAR, "
                "nomenclature VARCHAR, fichier VARCHAR)")
    con.executemany("INSERT INTO brut_S347 VALUES (?, 'O', ?, ?, ?, 'C:/x/S347/etablissements.csv')", sieges)
    con.execute("INSERT INTO brut_S347 VALUES ('900000000', 'N', '99002', '47.11F', 'NAFRev2', "
                "'C:/x/S347/etablissements.csv')")  # un établissement secondaire n'est pas un siège
    return con


SIEGES = [("100000001", "99001", "43.21A", "NAFRev2"), ("100000002", "99009", "47.11F", "NAFRev2"),
          ("100000003", "99001", "52.1A", "NAFRev1"), ("900000000", "99003", "56.10A", "NAFRev2")]


def _vues(con):
    return {cle: {v["id"]: v for v in x} for cle, x in economie.vues_procedures(con, PORTEE).items()}


def _points(v, i):
    return {a: n for a, n, *_ in v["series"][i]["points"]}


def test_procedures_par_annee_rattachees_au_siege():
    con = _entrepot([
        ("a1", "annonce", "100000001", OUVERTURE, LJ, "2025-03-01"),
        ("a2", "annonce", "100000001", OUVERTURE, LJ, "2025-03-01"),  # même jugement publié deux fois
        ("a3", "rectificatif", "100000001", OUVERTURE, LJ, "2025-03-01"),
        ("a4", "annonce", "100000002", OUVERTURE, RJ, "2025-06-01"),  # siège sous un ancien code de 99001
        ("a5", "annonce", "100000003", OUVERTURE, SV, "2010-01-01"),
        ("a6", "annonce", "100000001", OUVERTURE, "Jugement d'extension de liquidation judiciaire", "2025-04-01"),
        ("a7", "annonce", "100000001", "Jugement de clôture", "Jugement de clôture pour insuffisance d'actif",
         "2025-05-01"),
        ("a8", "annonce", "", OUVERTURE, LJ, "2025-07-01"),  # sans numéro : le département seulement
        ("a9", "annonce", "555555555", OUVERTURE, RJ, "2025-08-01"),  # siège hors du répertoire du département
        ("b1", "annonce", "100000001", OUVERTURE, LJ, "2026-02-01"),  # année incomplète
        ("b2", "annonce", "100000001", OUVERTURE, LJ, "2007-12-20"),  # avant le fichier
        ("b3", "annonce", "100000001", OUVERTURE, LJ, None),  # date illisible : aucune année
    ], SIEGES)
    v = _vues(con)
    a = v["commune", "99001"]["procedures_collectives"]
    assert a["type"] == "courbe" and a["source"] == "S372" and a["periode"] == "2008-2025"
    assert [s["nom"] for s in a["series"]] == ["Procédures collectives ouvertes", "Dont liquidations judiciaires"]
    assert _points(a, 0)[2025] == 2 and _points(a, 1)[2025] == 1 and _points(a, 0)[2010] == 1
    assert sum(_points(a, 0).values()) == 3
    assert a["lecture"] == ("En 2025, 2 procédures collectives ouvertes contre des entreprises dont le siège est ici, "
                            "dont 1 liquidation judiciaire.")
    assert economie.NOTE_PROCEDURES in a["notes"] and economie.NOTE_TAILLE in a["notes"]
    # Le département compte aussi les annonces qu'aucune commune ne porte, et le dit.
    d = v["departement", "99"]["procedures_collectives"]
    assert _points(d, 0)[2025] == 4 and _points(d, 1)[2025] == 2
    assert d["lecture"] == ("En 2025, 4 procédures collectives ouvertes par les tribunaux du département, dont 2 "
                            "liquidations judiciaires.")
    assert any(n.startswith("En 2025, 2 de ces procédures visent des entreprises") for n in d["notes"])
    assert _points(v["epci", "E1"]["procedures_collectives"], 0)[2025] == 2
    # Un établissement secondaire ne rattache pas une procédure ; zéro est une valeur.
    b = v["commune", "99002"]["procedures_collectives"]
    assert _points(b, 0)[2025] == 0
    assert b["lecture"] == "En 2025, aucune procédure collective ouverte contre une entreprise dont le siège est ici."


def test_lecture_d_une_seule_procedure_et_toutes_liquidations():
    con = _entrepot([("a1", "annonce", "100000001", OUVERTURE, RJ, "2025-03-01")], SIEGES)
    assert _vues(con)["commune", "99001"]["procedures_collectives"]["lecture"] == (
        "En 2025, 1 procédure collective ouverte contre une entreprise dont le siège est ici : un redressement "
        "judiciaire.")
    con = _entrepot([("a1", "annonce", "100000001", OUVERTURE, SV, "2025-03-01")], SIEGES)
    assert _vues(con)["commune", "99001"]["procedures_collectives"]["lecture"].endswith(" : une sauvegarde.")
    con = _entrepot([("a1", "annonce", "100000001", OUVERTURE, LJ, "2025-03-01"),
                     ("a2", "annonce", "100000002", OUVERTURE, LJ, "2025-04-01")], SIEGES)
    assert _vues(con)["commune", "99001"]["procedures_collectives"]["lecture"] == (
        "En 2025, 2 procédures collectives ouvertes contre des entreprises dont le siège est ici, toutes des "
        "liquidations judiciaires.")
    # Sans liquidation : pas de « dont ».
    con = _entrepot([("a1", "annonce", "100000001", OUVERTURE, RJ, "2025-03-01"),
                     ("a2", "annonce", "100000002", OUVERTURE, SV, "2025-04-01")], SIEGES)
    assert _vues(con)["commune", "99001"]["procedures_collectives"]["lecture"] == (
        "En 2025, 2 procédures collectives ouvertes contre des entreprises dont le siège est ici.")


def test_par_grand_secteur_et_par_nature():
    # Treize entreprises du bâtiment en liquidation, six commerces en redressement (siège sous un ancien code), une
    # sauvegarde d'une entreprise classée dans une ancienne nomenclature, une autre avant les cinq ans.
    sieges = [*SIEGES, *((f"2000000{i:02d}", "99001", "43.21A", "NAFRev2") for i in range(13)),
              *((f"3000000{i:02d}", "99009", "47.11F", "NAFRev2") for i in range(6))]
    annonces = [(f"l{i}", "annonce", f"2000000{i:02d}", OUVERTURE, LJ, f"202{i % 5 + 1}-01-01") for i in range(13)]
    annonces += [(f"r{i}", "annonce", f"3000000{i:02d}", OUVERTURE, RJ, f"202{i % 5 + 1}-02-01") for i in range(6)]
    annonces += [("s1", "annonce", "100000003", OUVERTURE, SV, "2023-01-01"),
                 ("s2", "annonce", "100000001", OUVERTURE, SV, "2020-01-01")]
    g = _vues(_entrepot(annonces, sieges))["commune", "99001"]["procedures_secteurs"]
    assert g["type"] == "grille" and g["periode"] == "2021-2025"
    assert g["entetes"] == ["Grand secteur", "Redressements", "Liquidations", "Ensemble"]
    assert [(x["libelle"], [c["texte"] for c in x["cellules"]]) for x in g["lignes"]] == [
        ("Construction", ["0", "13", "13"]),
        ("Commerce de gros et de détail, transports, hébergement et restauration", ["6", "0", "6"]),
        (economie.ACTIVITE_INCONNUE, ["0", "0", "1"]),
        ("Ensemble", ["6", "13", "20"]),
    ]
    assert g["lecture"] == ("De 2021 à 2025, 20 procédures ouvertes : 13 liquidations judiciaires, 6 redressements "
                            "judiciaires et 1 sauvegarde.")
    assert any(n.startswith(f"« {economie.ACTIVITE_INCONNUE} »") for n in g["notes"])
    # Les sauvegardes, sans colonne, comptent dans « Ensemble » : la note le dit.
    assert "« Ensemble » compte aussi les sauvegardes : 1 sauvegarde de 2021 à 2025." in g["notes"]


def test_detail_sous_le_seuil_non_publie():
    g = _vues(_entrepot([("a1", "annonce", "100000001", OUVERTURE, LJ, "2025-03-01")], SIEGES))
    v = g["commune", "99001"]["procedures_secteurs"]
    assert v["type"] == "etat" and v["etat"] == "non_diffuse_maille"
    assert str(CONFIG.denominateur_non_diffusion) in v["raison"] and "2021 à 2025" in v["raison"]


def test_annees_completes_du_fichier():
    con = _entrepot([], SIEGES, ("2008-01-06", "2027-02-27"))
    assert economie.annees_bodacc(con) == (2008, 2025)  # 2026 n'a pas eu deux mois pour paraître
    con = _entrepot([], SIEGES, ("2008-03-01", "2027-03-01"))
    assert economie.annees_bodacc(con) == (2009, 2026)
    assert economie.annees_bodacc(_entrepot([], SIEGES, ("2026-01-02", "2026-05-01"))) is None


# ---------------------------------------------------------------- sphères de l'économie


def _flores(valeurs: dict) -> duckdb.DuckDBPyConnection:
    """{(objet, code): {(sphère, forme, mesure): valeur}} au format Melodi."""
    con = duckdb.connect()
    con.execute("CREATE TABLE brut_S371 (GEO VARCHAR, GEO_OBJECT VARCHAR, ECONOMIC_SPHERE VARCHAR, "
                "LEGAL_FORM_WITH_PUBLIC VARCHAR, FLORES_MEASURE VARCHAR, TIME_PERIOD VARCHAR, OBS_VALUE VARCHAR)")
    for (objet, code), cases in valeurs.items():
        for (sphere, forme, mesure), v in cases.items():
            con.execute("INSERT INTO brut_S371 VALUES (?, ?, ?, ?, ?, '2024', ?)", [code, objet, sphere, forme,
                                                                                  mesure, str(v)])
    return con


def _territoire(pres: int, prod: int, etab_pres: int, etab_prod: int, public: int) -> dict:
    return {("PRESENTIAL", "1T9X7", "EMPL3112"): pres, ("PRODUCTIVE", "1T9X7", "EMPL3112"): prod,
            ("_T", "1T9X7", "EMPL3112"): pres + prod, ("PRESENTIAL", "1T9X7", "UNIT_LOC"): etab_pres,
            ("PRODUCTIVE", "1T9X7", "UNIT_LOC"): etab_prod, ("PRESENTIAL", "1T4", "EMPL3112"): public}


def test_salaries_selon_la_sphere():
    con = _flores({("COM", "99001"): _territoire(150, 50, 12, 3, 40), ("COM", "99002"): _territoire(8, 4, 2, 1, 1),
                   ("EPCI", "E1"): _territoire(158, 54, 14, 4, 41), ("DEP", "99"): _territoire(600, 400, 50, 30, 200),
                   ("FRANCE", "F"): _territoire(6000, 4000, 500, 300, 2000)})
    s = economie.vues_spheres(con, PORTEE)
    v = s["commune", "99001"][0]
    assert v["id"] == "spheres" and v["type"] == "repartition" and v["periode"] == "2024" and v["source"] == "S371"
    assert [(x["libelle"], x["mesure_texte"], [r["mesure_texte"] for r in x["refs"]]) for x in v["lignes"]] == [
        ("Sphère présentielle", "75,0", ["60,0", "60,0"]), ("Sphère productive", "25,0", ["40,0", "40,0"])]
    assert v["lecture"] == "Sphère présentielle : 75,0 %, contre 60,0 % pour Département."
    assert v["notes"][:2] == [economie.NOTE_SPHERES, economie.NOTE_CHAMP_FLORES]
    assert "15 établissements employeurs : 12 dans la sphère présentielle, 3 dans la sphère productive." in v["notes"]
    assert "Dans la sphère présentielle, 40 salariés sur 150 travaillent pour la fonction publique." in v["notes"]
    # Sous le seuil des répartitions, rien n'est publié ; un territoire absent du fichier n'a pas de vue.
    assert s["commune", "99002"][0]["type"] == "etat"
    assert ("commune", "99003") not in s
    assert [r["nom"] for r in s["departement", "99"][0]["lignes"][0]["refs"]] == ["France"]


# ---------------------------------------------------------------- chaîne complète, sur le jeu synthétique


def _publie(chemin: str) -> dict:
    return {v["id"]: v for v in json.loads((CONFIG.sorties / "site" / chemin).read_text(encoding="utf-8"))[
        "emploi-et-economie"]}


def test_vues_publiees_par_la_chaine(chaine):
    dijon = _publie("themes/communes/21231-dijon.json")
    assert dijon["spheres"]["type"] == "repartition", dijon["spheres"]
    assert dijon["spheres"]["lignes"][0]["mesure_texte"] == "75,0"
    p = dijon["procedures_collectives"]
    assert p["periode"] == "2008-2025"
    assert p["lecture"] == ("En 2025, 1 procédure collective ouverte contre une entreprise dont le siège est ici : une "
                            "liquidation judiciaire.")
    assert dijon["procedures_secteurs"]["type"] == "etat"
    dep = _publie("themes/departement.json")["procedures_collectives"]
    assert dep["lecture"] == ("En 2025, 2 procédures collectives ouvertes par les tribunaux du département, toutes "
                              "des liquidations judiciaires.")
    serie = json.loads((CONFIG.sorties / "site" / "series" / "procedures-collectives.json").read_text(
        encoding="utf-8"))
    assert serie["valeurs"]["21231"][serie["annees"].index(2024)] == 1


@pytest.mark.skipif(shutil.which("node") is None, reason="Node absent du poste")
def test_dans_le_temps_accorde_les_nombres_entiers():
    r = subprocess.run([shutil.which("node"), str(RACINE / "tests" / "js" / "evolution_series.mjs"), str(RACINE)],
                       capture_output=True, encoding="utf-8", errors="replace", timeout=60, check=False)
    assert r.returncode == 0, r.stderr


# ---------------------------------------------------------------- contrats


def test_contrats_et_textes_fixes():
    sous_themes = yaml.safe_load((RACINE / "contenus" / "sous-themes.yaml").read_text(encoding="utf-8"))
    questions = {q["id"]: q for qs in sous_themes["themes"].values() for q in qs}
    assert "procedures-collectives" in questions["entreprises"]["series"]
    assert "salaries-selon-la-sphere-de-l-economie-sphere-presentielle" in questions["emploi"]["couches"]
    dimensions = (RACINE / "contenus" / "dimensions.yaml").read_text(encoding="utf-8")
    assert "vue: spheres, sauf: [Sphère productive]" in dimensions
    assert "vue: procedures_collectives" in dimensions
    for cle in ("spheres", "procedures_collectives", "procedures_secteurs"):
        assert METHODES_VUES[cle], cle
    contrats = yaml.safe_load((RACINE / "contrats" / "sources.yaml").read_text(encoding="utf-8"))
    par_id = {c["id"]: c for c in contrats["sources"]}
    assert par_id["S371"]["acquisition"] == {"mode": "melodi", "jeu": "DS_FLORES_ECONOMIC_SPHERE",
                                             "charger_seulement": {"GEO_OBJECT": ["COM", "EPCI", "DEP", "FRANCE"]}}
    assert par_id["S372"]["acquisition"]["mode"] == "bodacc"
    textes = [economie.NOTE_SPHERES, economie.NOTE_CHAMP_FLORES, economie.NOTE_PROCEDURES, economie.NOTE_SIEGE,
              economie.NOTE_TAILLE, economie.NOTE_PARUTION, economie.ACTIVITE_INCONNUE,
              *(METHODES_VUES[c] for c in ("spheres", "procedures_collectives", "procedures_secteurs"))]
    for texte in textes:
        for t in texte if isinstance(texte, list) else [texte]:
            assert not re.search(r"RG\d|(?:19|20)\d\d", t), t
