"""Outils spécialisés (F-FIC-07) : liens « Aller plus loin » publiés sur le portrait des territoires."""

import json

import pytest

from proto import publication
from proto.config import CONFIG

CODES = {"commune": "21425", "epci": "242101491", "departement": "21"}
FICHES = {"commune": "communes/21425-montbard.json",
          "epci": "intercommunalites/242101491-cc-du-montbardois.json",
          "departement": "departements/21-cote-d-or.json"}


def verifier_liens(liens: list[dict], outils: list[dict], niveau: str, code: str) -> None:
    par_id = {o["id"]: o for o in outils}
    assert liens, f"aucun outil pour le niveau {niveau}"
    for lien in liens:
        assert lien["url"].startswith("https://"), lien
        assert "{" not in lien["url"] and "}" not in lien["url"], lien
        modele = (par_id[lien["id"]].get("adresses") or {}).get(niveau)
        assert lien["prerempli"] is bool(modele)
        if modele:
            assert code in lien["url"] and lien["url"] == modele.replace("{code}", code)
        else:
            assert lien["url"] == par_id[lien["id"]]["accueil"]
    # Ordre du fichier, jamais un classement.
    ordre = [o["id"] for o in outils if niveau in o["niveaux"]]
    assert [lien["id"] for lien in liens] == ordre


def test_fichier_des_outils_bien_forme():
    outils = publication.charger_outils()
    ids = [o["id"] for o in outils]
    assert len(ids) == len(set(ids))
    for o in outils:
        assert o["nom"] and o["organisme"] and o["usage"] and o["verifie_le"]
        assert o["accueil"].startswith("https://") and "{" not in o["accueil"]
        assert set(o["niveaux"]) <= set(publication.NIVEAUX_OUTILS)
        for niveau, modele in (o.get("adresses") or {}).items():
            assert niveau in o["niveaux"]
            assert modele.startswith("https://") and modele.count("{code}") == 1
            assert "{" not in modele.replace("{code}", "")


@pytest.mark.parametrize("niveau", list(CODES))
def test_liens_avec_le_code_substitue(niveau):
    outils = publication.charger_outils()
    verifier_liens(publication.liens_outils(outils, niveau, CODES[niveau]), outils, niveau, CODES[niveau])


def test_modele_mal_forme_refuse():
    outils = [{"id": "x", "nom": "X", "organisme": "O", "usage": "u", "accueil": "https://exemple.fr/",
               "niveaux": ["commune"], "adresses": {"commune": "https://exemple.fr/{insee}"}}]
    with pytest.raises(ValueError):
        publication.liens_outils(outils, "commune", "21425")
    outils[0]["adresses"]["commune"] = "http://exemple.fr/{code}"
    with pytest.raises(ValueError):
        publication.liens_outils(outils, "commune", "21425")


@pytest.mark.parametrize("niveau", list(CODES))
def test_liens_publies_dans_les_fiches(chaine, niveau):
    fiche = json.loads((CONFIG.sorties / "site" / FICHES[niveau]).read_text(encoding="utf-8"))
    verifier_liens(fiche["outils"], publication.charger_outils(), niveau, CODES[niveau])
    assert any(lien["prerempli"] for lien in fiche["outils"])
