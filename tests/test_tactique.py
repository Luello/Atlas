"""Carte tactique de l'onglet « Territoire » (proto/tactique.py ; demandes de T des 17 et 18 novembre, décision 42) :
un fichier par territoire, six registres reliés entre eux, chaque élément avec sa source ou ce qui manque."""

import json

from proto import tactique
from proto.config import CONFIG

MONTBARDOIS = "242101491"
REGISTRES = ["territoire", "acteurs", "regles", "moyens", "projets", "calendrier"]


def lire(chemin: str) -> dict:
    return json.loads((CONFIG.sorties / "site" / chemin).read_text(encoding="utf-8"))


def test_monogramme_garde_le_sigle_en_tete():
    assert tactique.monogramme(f"g:{MONTBARDOIS}", "CC du Montbardois") == "CCM"
    assert tactique.monogramme("c:21425", "Montbard") == "MON"
    assert tactique.monogramme("region", "Région Bourgogne-Franche-Comté") == "RÉG"


def test_fondement_mene_a_une_recherche_legifrance_sans_identifiant_devine():
    lien = tactique.lien_legifrance("article L. 5214-16 du code général des collectivités territoriales")
    assert lien == "https://www.legifrance.gouv.fr/search/all?query=L.%205214-16"
    assert tactique.lien_legifrance("la loi") is None and tactique.lien_legifrance(None) is None


def test_cadre_de_vue_avec_sa_marge():
    assert tactique.cadre_vue([(0, 0, 100, 50), (50, 20, 120, 60)], 0.1) == [-12, -6, 144, 72]


def test_siege_au_centre_de_sa_commune_meme_sans_source_declaree():
    from types import SimpleNamespace

    pos = SimpleNamespace(annuaire={}, etablissements={}, groupements={}, mairie={}, code_de_siren={},
                          centre=lambda code: (10.0, 20.0) if code == "21425" else None)
    siege = tactique.siege_acteur("x:1", {"communes": ["21425"], "sources": []}, pos, ["21425"])
    assert siege == {"x": 10.0, "y": 20.0, "precision": "commune", "commune": "21425", "source": None}
    assert tactique.siege_acteur("x:1", {"communes": ["21425", "21154"]}, pos, ["21425"]) is None


def test_un_fichier_tactique_par_territoire(chaine):
    site = CONFIG.sorties / "site"
    for dossier in ("communes", "intercommunalites", "departements"):
        assert len(list((site / "tactique" / dossier).glob("*.json"))) == len(list((site / dossier).glob("*.json")))
    x = lire("tactique/communes/21425-montbard.json")
    assert [r["id"] for r in x["registres"]] == REGISTRES
    assert set(x["planches"]) == {"economie", "mobilite"}
    assert x["territoire"]["epci"]["nom"] == "CC du Montbardois"
    assert x["politiques"]["eau"] == "Eau et assainissement"


def test_elements_sources_et_relies_dans_les_deux_sens(chaine):
    for chemin in ("tactique/communes/21425-montbard.json", f"tactique/intercommunalites/{MONTBARDOIS}"
                   "-cc-du-montbardois.json", "tactique/departements/21-cote-d-or.json"):
        x = lire(chemin)
        for p in x["planches"].values():
            elements = {e["id"]: e for e in p["elements"]}
            lieux = {lieu["id"]: lieu for lieu in p["lieux"]}
            for e in p["elements"]:
                assert e["registre"] in [*REGISTRES, "rapprochements"], e
                assert e["source"] or e.get("a_charger"), e  # sa source, ou ce qui manque : jamais rien
                for c in e["liens"]:
                    if c in elements:
                        assert e["id"] in elements[c]["liens"], (chemin, e["id"], c)
                    if c.startswith("l:"):
                        assert e["id"] in lieux[c]["liens"], (chemin, e["id"], c)
            for lieu in p["lieux"]:
                assert lieu["liens"] and all(x in elements for x in lieu["liens"]), lieu
            for a in p["pieces"]:
                assert a in x["acteurs"], a
            for lien in p["liens"]:
                assert {lien["de"], lien["vers"]} <= set(x["acteurs"]) and lien["nature"] in ("declare", "legal")
            assert p["calendrier"] == sorted(p["calendrier"], key=lambda v: (v["date"], v["texte"]))


def test_competence_portee_de_plein_droit_sur_la_planche(chaine):
    # Défaut du registre des groupements corrigé (18 novembre) : la communauté de communes porte le développement
    # économique de plein droit, et la planche le dit avec la loi pour source.
    x = lire("tactique/communes/21425-montbard.json")
    p = x["planches"]["economie"]
    competent = next(e for e in p["elements"] if e.get("role") == "competent")
    assert competent["acteurs"] == [f"g:{MONTBARDOIS}"] and competent["source"] == "droit"
    assert competent["lien"].startswith("https://www.legifrance.gouv.fr/")
    assert "competent" in p["pieces"][f"g:{MONTBARDOIS}"]["roles"]
    assert x["acteurs"][f"g:{MONTBARDOIS}"]["famille"] == "epci"
    # Le fondement est rangé une fois dans les règles, relié à l'élément qu'il fonde.
    regle = next(e for e in p["elements"] if e["registre"] == "regles" and e.get("nature") == "fondement"
                 and competent["id"] in e["liens"])
    assert regle["source"] == "droit"


def test_departement_resume_les_politiques_voisines(chaine):
    # À l'échelle du département, l'eau ou l'énergie ne posent pas des dizaines de syndicats sur la planche économique :
    # une ligne dit combien d'acteurs y tiennent un rôle.
    p = lire("tactique/departements/21-cote-d-or.json")["planches"]["economie"]
    voisines = [e for e in p["elements"] if e["registre"] == "acteurs" and e.get("politique") not in (None, "economie")]
    assert voisines and all(e.get("nature") == "resume" for e in voisines)
    assert all("se posent sur la carte de chaque intercommunalité" in e["texte"] for e in voisines)


def test_rien_de_personnel_sur_la_carte(chaine):
    # Établissements placés : personnes morales seulement (RG31) ; les élus par leur fonction, sans photo de personne.
    for f in (CONFIG.sorties / "site" / "tactique").rglob("*.json"):
        t = f.read_text(encoding="utf-8")
        assert "30000000200012" not in t and "300000002" not in t, f  # entrepreneur individuel : jamais nommé ni placé
        x = json.loads(t)
        for a in x["acteurs"].values():
            assert "photo" not in a or a["famille"] in ("region", "departement", "commune", "epci", "etat"), a
        for p in x["planches"].values():
            for e in p["elements"]:
                for per in e.get("personnes") or []:
                    assert set(per) <= {"fonction", "nom", "source", "depuis", "hatvp"}, per
