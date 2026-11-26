"""Taux votés de la fiscalité directe locale (S363), sur un entrepôt fictif en mémoire."""

import re

import duckdb
import yaml

from proto import publication
from proto.config import RACINE
from proto.vues import institutions as i
from proto.vues.base import Portee, Territoire

PORTEE = Portee(
    communes=[Territoire("commune", "99001", "A"), Territoire("commune", "99002", "B"), Territoire("commune", "99003", "C")],
    epci=[Territoire("epci", "E1", "Communauté")],
    departement=Territoire("departement", "99", "Département"),
    membres={"E1": ["99001", "99002", "99003"]},
    population={},
)


def _entrepot(lignes: list[dict], passage: dict | None = None) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute("CREATE TABLE ref_passage (ancien_code VARCHAR, code VARCHAR)")
    for ancien, code in (passage or {}).items():
        con.execute("INSERT INTO ref_passage VALUES (?, ?)", [ancien, code])
    noms = ["exercice", "insee_com", "sirepci", *i.COLONNES_TAUX]
    con.execute(f"CREATE TABLE brut_S363 ({', '.join(f'{n} VARCHAR' for n in noms)})")
    for x in lignes:
        vals = {n: "0.0" for n in i.COLONNES_TAUX} | {"sirepci": "E1", "taux_plein_teom": None, "thsurtaxrstau": None} | x
        con.execute(f"INSERT INTO brut_S363 VALUES ({', '.join('?' * len(noms))})", [vals[n] for n in noms])
    return con


def _ligne(annee, code, bati, epci="2.2", **reste):
    return {"exercice": str(annee), "insee_com": code, "e12vote": bati, "e32vote": epci, **reste}


def _vues(con):
    return {cle: {v["id"]: v for v in vues} for cle, vues in i.vues_taux(con, PORTEE).items()}


def test_chaque_collectivite_montre_son_taux_et_rien_n_est_additionne():
    v = _vues(_entrepot([
        _ligne(2021, "99001", "44.73"), _ligne(2022, "99001", "44.73", "2.43", taux_global_tfb="47.58", e52ggemapi="0.419"),
        _ligne(2021, "99002", "30.0"), _ligne(2022, "99002", "31.5", "2.43")]))
    c = v["commune", "99001"]["taux_foncier_bati"]
    assert c["lecture"] == ("En 2022, A a voté un taux de taxe foncière sur le bâti de 44,73 %, inchangé depuis 2021 ; son "
                            "intercommunalité (Communauté), un taux de 2,43 %, contre 2,20 % en 2021.")
    assert [s["nom"] for s in c["series"]] == [i.SERIE_COMMUNE, i.SERIE_EPCI]
    # L'intercommunalité : son propre taux, et ce que ses communes ont décidé.
    e = v["epci", "E1"]
    assert [p[1] for p in e["taux_foncier_bati"]["series"][0]["points"]] == [2.2, 2.43]
    assert [x["libelle"] for x in e["decisions_taux"]["categories"]] == ["Taux relevé", "Taux inchangé"]
    assert [x["teinte"] for x in e["decisions_taux"]["categories"]] == [0, 4]
    assert e["decisions_taux"]["lecture"] == ("En 2022, 1 commune sur 2 a relevé son taux de taxe foncière sur le bâti ; "
                                              "aucune commune ne l'a abaissé.")
    assert "1 commune sans taux comparable." in e["decisions_taux"]["notes"]
    # Le département n'a pas de taux à lui.
    d = v["departement", "99"]
    assert list(d) == ["decisions_taux"] and i.NOTE_DEPARTEMENT in d["decisions_taux"]["notes"]


def test_tableau_qui_vote_quel_taux():
    v = _vues(_entrepot([_ligne(2021, "99001", "44.73", b12tafnb="10.0"),
                         _ligne(2022, "99001", "45.0", "2.43", taux_global_tfb="47.85", e52ggemapi="0.419", e52="0.1",
                                e52a="0.2", b12tafnb="10.0", thsurtaxrstau="5.0")]))
    g = v["commune", "99001"]["taux_par_collectivite"]
    lignes = {x["libelle"]: x for x in g["lignes"]}
    assert lignes["Commune"]["cellules"][0] == {"texte": "45,00", "etat": "valeur", "evolution": {
        "sens": "hausse", "ecart": "+0,27", "depuis": "2021"}}
    # Depuis un taux nul, aucun écart ; un zéro est dit, jamais remplacé.
    assert lignes["GEMAPI"]["cellules"][0] == {"texte": "0,419", "etat": "valeur"}
    assert lignes["GEMAPI"]["cellules"][1]["texte"] == "0"
    assert lignes["Taxe spéciale d'équipement"]["cellules"][0]["texte"] == "0,30"
    assert lignes["Taxe additionnelle"]["precision"] == "pour la commune"
    assert [c["etat"] for c in lignes["Taxe additionnelle"]["cellules"]] == ["sans_objet", "valeur", "sans_objet"]
    assert "Syndicats" not in lignes
    # Un taux d'ordures ménagères vide n'est jamais un zéro.
    assert lignes["Ordures ménagères (TEOM)"]["cellules"][0] == {"texte": "non renseigné", "etat": "pas_encore_disponible"}
    assert i.NOTE_TEOM_VIDE in g["notes"] and "A majore de 5,00 %" in g["notes"][1]


def test_communes_fusionnees_et_commune_absente():
    v = _vues(_entrepot([_ligne(2021, "99001", "40.0"), _ligne(2021, "99009", "30.0"), _ligne(2022, "99001", "36.0"),
                         _ligne(2022, "99002", "20.0"), _ligne(2022, "99008", "25.0")],
                        {"99009": "99001", "99008": "99002"}))
    a = v["commune", "99001"]["taux_foncier_bati"]
    assert a["series"][0]["points"] == [[2021, None, "communes fusionnées"], [2022, 36.0, "36,00"]]
    assert "contre" not in a["lecture"]
    assert v["commune", "99002"]["taux_foncier_bati"]["etat"] == "pas_encore_disponible"
    assert v["commune", "99003"]["taux_foncier_bati"]["etat"] == "hors_couverture"


def test_taux_inchange_revenu_au_meme_niveau_et_decimales():
    assert i._depuis([(2021, 10.0), (2022, 10.0)]) == ", inchangé depuis 2021"
    assert i._depuis([(2021, 10.0), (2022, 11.0), (2023, 10.0)]) == ", comme en 2021"
    assert [i.texte_taux(x) for x in (50.28, 0.612, 0.0, 10.0, 0.4185, None)] == [
        "50,28", "0,612", "0", "10,00", "0,4185", None]
    assert i._evolution(0.0, 9.01, 2021) == {} and i._evolution(0.0, 0.0, 2021)["evolution"]["sens"] == "stable"


def test_source_absente_et_textes_fixes_sans_date_ni_code():
    assert i.vues_taux(duckdb.connect(), PORTEE) == {}
    for texte in (i.NOTE_DEBUT, i.NOTE_BASE, i.NOTE_FUSION, i.NOTE_HABITATION, i.NOTE_TEOM, i.NOTE_TEOM_VIDE,
                  i.NOTE_DEPARTEMENT):
        assert not re.search(r"\b(19|20)\d{2}\b", texte) and not re.search(r"\bRG\d", texte)


def test_trois_couches_sans_valeur_additionnee_ni_departementale():
    con = _entrepot([_ligne(2021, "99001", "40.0", "0.612"), _ligne(2022, "99001", "40.0", "1.41"),
                     _ligne(2021, "99002", "30.0", "0.612"), _ligne(2022, "99002", "31.5", "1.41"),
                     _ligne(2021, "99009", "20.0"), _ligne(2022, "99009", "20.0"), _ligne(2022, "99003", "25.0", "1.41")],
                    {"99009": "99003"})
    noms = {c: {} for c in ("99001", "99002", "99003")}
    couches = publication.couches_des_taux(con, noms, dict.fromkeys(noms, "E1"), {"S363": {"producteur": "DGFiP"}},
                                           publication.cartes_reglage(), {})
    communal, evolution, intercommunal = couches
    assert [c["slug"] for c in couches] == ["taux-communal-de-taxe-fonciere-sur-le-bati",
                                            "evolution-du-taux-communal-de-taxe-fonciere-sur-le-bati",
                                            "taux-intercommunal-de-taxe-fonciere-sur-le-bati"]
    assert communal["valeurs"]["99002"]["t"] == "31,50" and intercommunal["valeurs"]["99001"]["t"] == "1,41"
    # La commune où deux anciennes sont réunies n'a pas de couleur ; rien n'est additionné.
    assert communal["valeurs"]["99003"] == {"m": "Non calculable (communes fusionnées)"}
    assert evolution["valeurs"]["99001"]["t"] == "Même taux qu'en 2021 : 40,00 %"
    assert evolution["valeurs"]["99002"]["t"] == "Relevé : 31,50 % en 2022, contre 30,00 % en 2021"
    # Seul le taux intercommunal a une valeur à l'échelle de l'intercommunalité : la sienne ; aucun pour le département.
    assert "epci" not in communal and "epci" not in evolution
    assert intercommunal["epci"]["valeurs"]["E1"]["t"] == "1,41"
    assert not any("departement" in c for c in couches)


def test_question_series_et_un_seul_graphique_compact():
    with open(RACINE / "contenus" / "sous-themes.yaml", encoding="utf-8") as f:
        q = next(x for x in yaml.safe_load(f)["themes"]["institutions"] if x["id"] == "fiscalite")
    assert [v["id"] for v in q["vues"]] == ["taux_foncier_bati", "decisions_taux"]
    with open(RACINE / "contenus" / "dimensions.yaml", encoding="utf-8") as f:
        d = next(x for x in yaml.safe_load(f)["dimensions"] if x["id"] == "institutions")
    assert set(q["couches"]) <= set(d["aplats"])
    regles = {r["id"]: r for r in d["series"]}
    v = i._courbe_taux([{"nom": i.SERIE_COMMUNE, "points": [(2021, 40.0), (2022, 41.0)]},
                        {"nom": i.SERIE_EPCI, "points": [(2021, 1.0), (2022, 1.0)]}], "", [])
    assert publication.serie_de_vue(v, regles["taux-foncier-bati-intercommunalite"]) == ([2021, 2022], [1.0, 1.0])
    code = (RACINE / "site" / "src" / "lib" / "server" / "territoire.js").read_text(encoding="utf-8")
    graphiques = code[code.index("function graphiquesDe("):]
    assert ".slice(0, 1)" in graphiques[: graphiques.index("\n}\n")]
    carte = (RACINE / "site" / "src" / "lib" / "composants" / "SalleDesCartes.svelte").read_text(encoding="utf-8")
    assert "<Courbe vue={g} compact />" in carte and "<Empilees vue={g} compact />" in carte
