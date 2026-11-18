"""Ce que chaque collectivité dépense, fonction par fonction (balances comptables de la DGFiP, S353) : lecture des codes
de fonction, dépenses réelles, état des lieux et chaînes des politiques publiques."""

import json

import pytest

from proto.acquisition import ErreurAcquisition
from proto.config import CONFIG
from proto.finances import Balances, code_fonction, depense_reelle, dernier_jeu, fonctions_du_plan

METROPOLE, MONTBARDOIS = "242100410", "242101491"
PREFIXE = "balances-comptables-des-collectivites-et-des-etablissements-publics-locaux-avec-la-presentation-croisee-" \
          "nature-fonction-"


def test_dernier_exercice_publie():
    ids = [f"{PREFIXE}2024", f"{PREFIXE}2025", "balances-comptables-des-communes-en-2025",
           "balances-comptables-des-collectivites-et-des-epl-avec-fonction-2023", f"{PREFIXE}2025-bis"]
    assert dernier_jeu(ids, PREFIXE) == (f"{PREFIXE}2025", "2025")
    assert dernier_jeu(["autre"], PREFIXE) is None


def test_code_de_fonction_vote_par_nature_ou_par_fonction():
    assert code_fonction("425") == "425" and code_fonction("01") == "01" and code_fonction(" 0 ") == "0"
    # Vote par fonction : dernier chiffre du chapitre (900 à 908, 930 à 938), puis la suite.
    assert code_fonction("93311") == "311" and code_fonction("90020") == "020" and code_fonction("9023") == "23"
    assert code_fonction("9305") == "05"
    # Chapitres sans fonction (opérations financières, impôts, transferts) et fonction en réserve.
    assert [code_fonction(c) for c in ("926", "943", "95", "939", "", None)] == [None] * 6


def test_depense_reelle_sans_ordre_ni_atteneuation():
    assert depense_reelle(0, "1000.0", "200.0", "30.0", "0") == 770.0  # charge, moins l'ordre et l'atténuation
    assert depense_reelle(1, "300", "100", "50", "0") == 200.0  # équipement : débit hors ordre seul
    assert depense_reelle(0, None, "", "", None) == 0.0


def _plan(chapitre_930: str) -> bytes:
    fonctions = ["Services généraux", "Sécurité", "Enseignement", "Culture", "Santé", "Aménagement", "Action économique",
                 "Environnement", "Transports"]
    ref = "".join(f'<RefFonc Code="{k}" Libelle="{lib}"/>' for k, lib in enumerate(fonctions))
    ref += '<RefFonc Code="022" Libelle="Information" Supprime="1"/>'
    chap = "".join(f'<Chapitre Code="90{k}" Libelle="{lib}"/><Chapitre Code="93{k}" Libelle="{lib}"/>'
                   for k, lib in enumerate(fonctions) if k)
    chap += f'<Chapitre Code="900" Libelle="Services généraux"/><Chapitre Code="930" Libelle="{chapitre_930}"/>'
    return f'<?xml version="1.0" encoding="ISO-8859-1"?><Plan>{ref}{chap}</Plan>'.encode("iso-8859-1")


def test_nomenclature_tiree_du_plan_de_comptes_et_controlee():
    lignes = fonctions_du_plan(_plan("  Services   généraux "))
    assert ["0", "Services généraux", ""] in lignes and ["022", "Information", "1"] in lignes
    # Si un chapitre du vote par fonction ne porte plus le libellé de sa fonction, la lecture par chapitre n'est plus sûre.
    with pytest.raises(ErreurAcquisition, match="chapitre 930"):
        fonctions_du_plan(_plan("Autre chose"))


# ---------------------------------------------------------------- sur la chaîne synthétique


def test_depenses_par_grande_fonction(chaine):
    b = Balances(chaine)
    assert b.exercice == "2025" and b.siren_de("region") == "200053726" and b.siren_de("departement") == "222100018"
    dijon = "212102310"
    # Ni le budget annexe de l'eau, ni la provision, ni la dotation d'ordre, ni le compte de bilan ; l'atténuation
    # vient en moins des charges.
    assert [(k, round(f), round(e)) for k, _, f, e in b.grandes_fonctions(dijon)] == [
        ("0", 990, 0), ("2", 500, 300), ("8", 100, 0), ("01", 50, 0)]
    assert b.grandes_fonctions(dijon)[3][1] == "Opérations non ventilables"
    # La région vote par fonction : chapitres lus comme des fonctions, intérêts hors fonction.
    region = b.grandes_fonctions("200053726")
    assert [(k, lib, round(f), round(e)) for k, lib, f, e in region] == [
        ("8", "Transports", 5000, 1500), (None, "Sans fonction indiquée", 70, 0)]
    assert [(k, round(f), round(e)) for k, _, f, e in b.detail(METROPOLE, "8")] == [("82", 2000, 0), ("84", 0, 700)]
    assert b.pour(METROPOLE, ["731", "732", "733", "734"]) == []  # l'eau de la métropole est en budget annexe
    assert not b.a("212104250")  # Montbard n'y figure pas


def _fiche(motif):
    p = next((CONFIG.sorties / "site" / "communes").glob(motif))
    return json.loads(p.read_text(encoding="utf-8"))


def _finances(fiche):
    return next(s for s in fiche["etat_des_lieux"] if s["id"] == "finances")["lignes"]


def test_depenses_par_fonction_dans_l_etat_des_lieux(chaine):
    ligne = next(x for x in _finances(_fiche("21231-*.json")) if x["source"] == "S353")
    assert ligne["texte"] == ("En 2025, dépenses réelles du budget principal de la commune : 1 640 € de "
                              "fonctionnement et 300 € d'équipement. Par fonction (nomenclature M57) :")
    assert ligne["periode"] == "2025" and "Budget principal seul" in ligne["note"]
    # Dans l'ordre de la nomenclature, jamais un classement ; la part de chaque fonction dans le total.
    assert [(x["nom"], x["detail"]) for x in ligne["liste"]] == [
        ("Services généraux", "990 € de fonctionnement · 51 % du total"),
        ("Enseignement, formation professionnelle et apprentissage",
         "500 € de fonctionnement · 300 € d'équipement · 41 % du total"),
        ("Transports", "100 € de fonctionnement · 5 % du total"),
        ("Opérations non ventilables", "50 € de fonctionnement · 3 % du total")]
    montbard = [x for x in _finances(_fiche("21425-*.json")) if x["source"] == "S353"]
    assert [x["texte"] for x in montbard] == [
        "Pas de répartition des dépenses de la commune par fonction dans les balances publiées par la DGFiP : seuls y "
        "figurent les budgets qui en renseignent une."]


def _politique(dossier, code, ident):
    for p in sorted((CONFIG.sorties / "site" / "acteurs" / dossier).glob("*.json")):
        x = json.loads(p.read_text(encoding="utf-8"))
        if x["territoire"]["code"] == code:
            return next(q for q in x["politiques"] if q["id"] == ident)["chaine"]
    raise AssertionError(code)


def test_ce_que_depensent_les_collectivites_competentes(chaine):
    finance = _politique("communes", "21231", "mobilite")["finance"]
    par = {e.get("acteur"): e for e in finance if e.get("source") == "S353"}
    assert set(par) == {f"g:{METROPOLE}", "region", "departement"}
    m = par[f"g:{METROPOLE}"]
    assert m["texte"].startswith("Dépenses réelles de 2025 classées dans les fonctions de cette politique, pour tout "
                                 "son territoire : 2 000 € de fonctionnement et 700 € d'équipement")
    assert m["liens"] == ["Transports publics de voyageurs : 2 000 € de fonctionnement, 0 € d'équipement.",
                          "Voirie : 0 € de fonctionnement, 700 € d'équipement."]
    assert "5 000 € de fonctionnement et 1 500 € d'équipement" in par["region"]["texte"]
    assert not any("pas encore chargées" in (e.get("texte") or "") and "balances" in e["texte"] for e in finance)
    # L'eau de la métropole est en budget annexe : rien au budget principal, et c'est dit.
    eau = {e.get("acteur"): e for e in _politique("communes", "21231", "eau")["finance"] if e.get("source") == "S353"}
    assert eau[f"g:{METROPOLE}"]["texte"].startswith("Aucune dépense classée en 2025 dans les fonctions de cette "
                                                      "politique (« Politique de l'eau », « Eau potable »")
    # Un syndicat absent des balances est nommé, sans montant.
    eau_montbard = _politique("communes", "21425", "eau")["finance"]
    absent = next(e for e in eau_montbard if e.get("source") == "S353" and not e.get("acteur"))
    assert absent["texte"].startswith("Pas de répartition par fonction dans les balances publiées par la DGFiP pour "
                                      "SIVU des eaux du Montbardois")
    dechets = {e.get("acteur"): e for e in _politique("communes", "21425", "dechets")["finance"]
               if e.get("source") == "S353"}
    assert "80 € de fonctionnement" in dechets[f"g:{MONTBARDOIS}"]["texte"]
