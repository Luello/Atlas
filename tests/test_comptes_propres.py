"""Comptes propres des intercommunalités et du département (S369, S370), sur un entrepôt fictif en mémoire."""

import json
import re
import shutil
import subprocess

import duckdb
import pytest
import yaml

from proto import acquisition
from proto.chargement import verifier_comptes_propres
from proto.config import RACINE
from proto.vues import institutions as i
from proto.vues.base import Portee, Territoire

PORTEE = Portee(
    communes=[Territoire("commune", c, n) for c, n in (("99001", "A"), ("99002", "B"), ("99003", "C"), ("99004", "D"))],
    epci=[Territoire("epci", "E1", "Communauté"), Territoire("epci", "E2", "Ailleurs")],
    departement=Territoire("departement", "99", "Département"),
    membres={"E1": ["99001", "99002", "99003"], "E2": ["99004"]},
    population={},
)
AGREGATS = {"Dépenses de fonctionnement": 1.0, "Recettes de fonctionnement": 1.2, "Epargne brute": 0.2,
            "Encours de dette": 0.5}


def _table(con, nom: str, entetes: list[str], lignes: list[list]) -> None:
    con.execute(f"CREATE TABLE {nom} ({', '.join(f'{e} VARCHAR' for e in entetes)})")
    for x in lignes:
        con.execute(f"INSERT INTO {nom} VALUES ({', '.join('?' * len(entetes))})", [str(v) for v in x])


def _budgets(code: str, base: float, annees=("2024", "2025"), budget="Budget principal") -> list[list]:
    return [[a, code, budget, agr, base * k * (1 + 0.1 * n)]
            for n, a in enumerate(annees) for agr, k in AGREGATS.items()]


def _entrepot(tmp_path, monkeypatch, propres: bool = True, doublon: bool = False) -> duckdb.DuckDBPyConnection:
    monkeypatch.setenv("PROTO_DONNEES", str(tmp_path))
    con = duckdb.connect()
    entete = ["exer", "code", "type_de_budget", "agregat", "montant"]
    champs = {"exercice": "exer", "agregat": "agregat", "montant": "montant"}
    communes = [x for c in ("99001", "99002", "99003", "99004") for x in _budgets(c, 1000.0)]
    _table(con, "brut_S151", entete, [*communes, *_budgets("99001", 7.0, budget="Budget annexe")])
    (tmp_path / "brutes" / "S151").mkdir(parents=True)
    (tmp_path / "brutes" / "S151" / "champs.json").write_text(json.dumps(champs | {"code_commune": "code"}),
                                                                encoding="utf-8")
    if propres:
        epci = [*_budgets("E1", 100_000.0), *_budgets("E3", 50_000.0), *_budgets("E1", 9.0, budget="Budget annexe")]
        if doublon:
            epci.append(["2025", "E1", "Budget principal", "Epargne brute", "1"])
        _table(con, "brut_S369", entete, epci)
        _table(con, "brut_S370", entete, _budgets("99", 5_000_000.0))
        for sid, cle in (("S369", "siren_epci"), ("S370", "departement")):
            (tmp_path / "brutes" / sid).mkdir(parents=True)
            (tmp_path / "brutes" / sid / "champs.json").write_text(json.dumps(champs | {cle: "code"}), encoding="utf-8")
    return con


def _vues(con):
    """Les espaces fines insécables des nombres deviennent des espaces, pour la lisibilité des attentes."""
    texte = json.dumps({"|".join(k): x for k, x in i.vues_finances(con, PORTEE).items()}, ensure_ascii=False)
    vues = json.loads(texte.replace("\u202f", " "))
    return {tuple(cle.split("|")): {v["id"]: v for v in x} for cle, x in vues.items()}


def test_intercommunalite_son_budget_et_ses_communes_a_part(tmp_path, monkeypatch):
    v = _vues(_entrepot(tmp_path, monkeypatch))
    e = v["epci", "E1"]
    assert list(e) == ["fonctionnement", "dette", "fonctionnement_communes", "moyens"]
    f = e["fonctionnement"]
    assert f["source"] == "S369" and f["structure"] == "epci"
    assert f["titre"] == "Dépenses, recettes et épargne de l'intercommunalité"
    assert [p[1] for p in f["series"][0]["points"]] == [100_000.0, 110_000.0]  # budget annexe jamais lu
    assert f["lecture"] == "110 000 € de dépenses de fonctionnement en 2025."
    assert any("budgets annexes" in n and "de ses communes" in n for n in f["notes"])
    assert e["dette"]["titre"] == "Encours de dette de l'intercommunalité" and e["dette"]["source"] == "S369"
    c = e["fonctionnement_communes"]
    assert c["source"] == "S151" and [p[1] for p in c["series"][0]["points"]] == [3000.0, 3300.0]
    assert c["titre"] == "Dépenses, recettes et épargne de ses communes, additionnées"


def test_les_moyens_de_chaque_structure_sans_rien_additionner_d_un_niveau_a_l_autre(tmp_path, monkeypatch):
    v = _vues(_entrepot(tmp_path, monkeypatch))
    g = v["epci", "E1"]["moyens"]
    assert g["titre"] == i.TITRE_MOYENS and g["periode"] == "2025" and g["source"] == "S369"
    assert g["entetes"] == ["En milliers d'euros", "Intercommunalité", "3 communes, additionnées", "Département"]
    lignes = {x["libelle"]: x for x in g["lignes"]}
    assert list(lignes) == ["Dépenses de fonctionnement", "Recettes de fonctionnement", "Épargne brute",
                            "Encours de dette"]
    assert [c["texte"] for c in lignes["Dépenses de fonctionnement"]["cellules"]] == ["110", "3", "5 500"]
    assert lignes["Encours de dette"]["precision"] == "fin d'exercice"
    assert g["lecture"] == ("En 2025, dépenses de fonctionnement des budgets principaux : 110 000 € pour "
                            "l'intercommunalité ; 3 300 € pour ses 3 communes, additionnées ; 5 500 000 € pour le "
                            "département.")
    # La commune : elle, son intercommunalité, le département.
    m = v["commune", "99001"]["moyens"]
    assert m["entetes"] == ["En milliers d'euros", "Commune", "Intercommunalité", "Département"]
    assert m["source"] == "S151"
    # « Additionnées » n'est défini que là où une colonne additionne.
    assert i.NOTE_ADDITIONNEES in g["notes"] and i.NOTE_ADDITIONNEES not in m["notes"]
    assert g["notes"][:3] == [*i.NOTE_MOYENS, i.NOTE_ADDITIONNEES]
    # Le département : lui, les intercommunalités du fichier additionnées, les communes additionnées.
    d = v["departement", "99"]
    assert d["fonctionnement"]["source"] == "S370" and d["fonctionnement"]["structure"] == "departement"
    assert d["moyens"]["entetes"] == ["En milliers d'euros", "Département", "2 intercommunalités, additionnées",
                                      "4 communes, additionnées"]
    assert [c["texte"] for c in d["moyens"]["lignes"][0]["cellules"]] == ["5 500", "165", "4"]
    assert "Intercommunalités : celles dont le siège est dans le département." in d["moyens"]["notes"]
    assert not any("Non calculable" in n for n in d["moyens"]["notes"])


def test_somme_non_calculable_dite(tmp_path, monkeypatch):
    con = _entrepot(tmp_path, monkeypatch)
    con.execute("DELETE FROM brut_S151 WHERE code = '99004' AND exer = '2025'")
    d = _vues(con)["departement", "99"]["moyens"]
    assert [c["texte"] for c in d["lignes"][0]["cellules"]] == ["5 500", "165", "non calculable"]
    assert i.NOTE_INCALCULABLE.format(an=2025) in d["notes"]
    assert d["lecture"].endswith("5 500 000 € pour le département ; 165 000 € pour les 2 intercommunalités, additionnées.")


def test_groupement_absent_du_fichier(tmp_path, monkeypatch):
    v = _vues(_entrepot(tmp_path, monkeypatch))
    e = v["epci", "E2"]
    assert e["fonctionnement"]["type"] == "etat" and e["fonctionnement"]["etat"] == "pas_encore_disponible"
    assert "siège est dans le département" in e["fonctionnement"]["raison"]
    assert "moyens" not in e  # aucune colonne pour la structure de la page
    m = v["commune", "99004"]["moyens"]
    assert m["entetes"] == ["En milliers d'euros", "Commune", "Département"]
    assert any(n.startswith("Pas encore disponible pour « Intercommunalité »") for n in m["notes"])


def test_doublon_jamais_choisi_au_hasard(tmp_path, monkeypatch):
    con = _entrepot(tmp_path, monkeypatch, doublon=True)
    v = _vues(con)
    epargne = v["epci", "E1"]["fonctionnement"]["series"][2]["points"]
    assert [x[:2] for x in epargne] == [[2024, 20_000.0], [2025, None]]
    c = acquisition.contrat("S369")
    r = {x["cle"]: x for x in verifier_comptes_propres(con, c, "brut_S369", ["exer", "code", "type_de_budget",
                                                                            "agregat", "montant"])}
    assert r["epargne_brute"]["statut"] == "ambigu" and r["depenses_fonctionnement"]["statut"] == "ok"
    assert r["depenses_fonctionnement"]["detail"] == "présent, 2 groupements"


def test_sans_comptes_propres_la_somme_des_communes_dite_comme_telle(tmp_path, monkeypatch):
    v = _vues(_entrepot(tmp_path, monkeypatch, propres=False))
    for cle, de in ((("epci", "E1")), "de l'intercommunalité"), ((("departement", "99")), "du département"):
        f = v[cle]["fonctionnement"]
        assert f["source"] == "S151" and "structure" not in f
        assert f"Somme des budgets communaux : le budget propre {de} n'y figure pas." in f["notes"]
        assert "moyens" not in v[cle] and "fonctionnement_communes" not in v[cle]
    assert "moyens" not in v["commune", "99001"]
    assert [p[1] for p in v["commune", "99001"]["fonctionnement"]["series"][0]["points"]] == [1000.0, 1100.0]


def test_export_reduit_au_departement(tmp_path, monkeypatch):
    monkeypatch.setenv("PROTO_DONNEES", str(tmp_path))
    urls = []

    class Json:
        def __init__(self, j):
            self.j = j

        def json(self):
            return self.j

    meta = {"fields": [{"name": n, "label": n} for n in ("exer", "epci_code", "dep_code", "agregat", "montant")]}
    monkeypatch.setattr(acquisition, "_get", lambda _s, url, **kw: (urls.append((url, kw)), Json(
        meta if url.endswith("ofgl-base-gfp") else {"total_count": 0}))[1])

    def telecharger(_s, url, dest):
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text("exer;epci_code\n", encoding="utf-8")
        return "h", 1

    monkeypatch.setattr(acquisition, "telecharger", telecharger)
    acquisition.acquerir_ods(acquisition.contrat("S369"), None)
    where = next(kw["params"]["where"] for _, kw in urls if kw.get("params"))
    assert where.endswith('AND dep_code = "21"') and where.startswith("agregat IN (")
    champs = json.loads((tmp_path / "brutes" / "S369" / "champs.json").read_text(encoding="utf-8"))
    assert champs["siren_epci"] == "epci_code"


def test_contrats_et_textes_fixes():
    contrats = {c["id"]: c for c in yaml.safe_load((RACINE / "contrats" / "sources.yaml").read_text(
        encoding="utf-8"))["sources"]}
    for sid in ("S369", "S370"):
        c = contrats[sid]
        assert c["licence"] == "Licence Ouverte 2.0" and c["acquisition"]["restreindre_au_departement"]
        assert set(c["agregats"]) == set(i.CLES_COMPTES)
    # Phrases et notes : ni code de règle, ni année écrite en dur.
    for texte in (i.NOTE_PROPRE, i.NOTE_BUDGETS, *i.NOTE_MOYENS, i.TITRE_MOYENS, i.NOTE_INCALCULABLE):
        assert not re.search(r"RG\d|\b20\d\d\b", texte)
    provenances = (RACINE / "contenus" / "provenances.yaml").read_text(encoding="utf-8")
    assert "S369, S370" in provenances


@pytest.mark.skipif(shutil.which("node") is None, reason="Node absent du poste")
def test_fiche_ancree_lit_le_budget_propre():
    r = subprocess.run([shutil.which("node"), str(RACINE / "tests" / "js" / "budget_propre.mjs"), str(RACINE)],
                       capture_output=True, encoding="utf-8", errors="replace", timeout=60, check=False)
    assert r.returncode == 0, r.stderr
    salle = (RACINE / "site" / "src" / "lib" / "composants" / "SalleDesCartes.svelte").read_text(encoding="utf-8")
    assert "C.budget.lignes" in salle and "ne sont pas encore chargés" not in salle
    plan = (RACINE / "site" / "src" / "lib" / "server" / "territoire.js").read_text(encoding="utf-8")
    assert "['finances-locales', 'moyens']" in plan and "budget: budgetPropre(vues, meta)" in plan
