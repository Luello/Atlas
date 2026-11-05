import pytest

from proto.acquisition import ErreurAcquisition, champs_ods, charger_contrats, choisir_ressources, url_csv_melodi


def test_contrats_lisibles_et_complets():
    contrats = charger_contrats()
    ids = [s["id"] for s in contrats["sources"]]
    assert len(ids) == len(set(ids))
    for s in contrats["sources"]:
        assert {"nom", "producteur", "licence", "acquisition"} <= set(s)
        assert s["acquisition"]["mode"] in {"npm", "url", "melodi", "datagouv", "ods"}


def test_choix_de_ressource_unique_ou_erreur_explicite():
    ressources = [
        {"title": "LOVAC par commune 2026", "format": "csv", "url": "a"},
        {"title": "LOVAC par département 2026", "format": "csv", "url": "b"},
        {"title": "Dictionnaire", "format": "csv", "url": "c"},
    ]
    assert choisir_ressources(ressources, {"titre": "(?i)commune", "format": "csv"})[0]["url"] == "a"
    assert len(choisir_ressources(ressources, {"titre": ".*", "format": "csv", "toutes": True})) == 3
    with pytest.raises(ErreurAcquisition, match="Ressources du jeu"):
        choisir_ressources(ressources, {"titre": "LOVAC", "format": "csv"})


def test_melodi_un_seul_csv_francais():
    meta = {"product": [{"format": "CSV", "language": "FR", "accessURL": "u1"},
                        {"format": "XLSX", "language": "FR", "accessURL": "u2"}]}
    assert url_csv_melodi(meta) == "u1"
    with pytest.raises(ErreurAcquisition):
        url_csv_melodi({"product": []})


def test_champs_ods_par_libelle():
    meta = {"fields": [{"name": "exer", "label": "Exercice"}, {"name": "com_code", "label": "Code Insee 2024 Commune"},
                       {"name": "agregat", "label": "Agrégat"}, {"name": "montant", "label": "Montant"}]}
    regles = charger_contrats()
    regles = next(s for s in regles["sources"] if s["id"] == "S151")["acquisition"]["champs"]
    regles = {k: v for k, v in regles.items() if k != "departement"}
    assert champs_ods(meta, regles) == {"exercice": "exer", "code_commune": "com_code", "agregat": "agregat",
                                        "montant": "montant"}
