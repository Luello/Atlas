"""Questions de chaque grand thème (demande de T du 19 novembre 2026) : un registre qui ne nomme que des couches, des
types de lieux, des politiques et des tranches connus, des lectures sans code de règle ni date écrite en dur, et une
publication réduite à ce qui est réellement publié."""

import json
import re

import yaml

from proto import carte_acteurs, politiques, sous_themes
from proto.config import CONFIG
from proto.etat_des_lieux import TRANCHES
from proto.fichiers import ecrire_texte, lire_texte

REG = sous_themes.registre()
DIMENSIONS = [d["id"] for d in yaml.safe_load(lire_texte(CONFIG.racine / "contenus" / "dimensions.yaml"))["dimensions"]]
CODE_REGLE = re.compile(r"\bRG\d")
ANNEE = re.compile(r"\b(19|20)\d\d\b")


def _textes(reg):
    for q in (q for qs in reg["themes"].values() for q in qs):
        yield from (q["nom"], q["question"])
        for g in q.get("lieux", []):
            yield from (g["role"], g["pourquoi"])
    for lec in reg["lectures"].values():
        yield from (lec[k] for k in ("dessus", "dessous") if k in lec)


def test_chaque_theme_a_ses_questions_et_chaque_question_sa_couche():
    assert list(REG["themes"]) == DIMENSIONS
    for dim, questions in REG["themes"].items():
        ids = [q["id"] for q in questions]
        assert len(ids) == len(set(ids)), dim
        assert 1 <= len(questions) <= 5, dim
        for q in questions:
            assert q["nom"].endswith("?") and q["question"].endswith("?"), q["id"]
            assert q["couches"], q["id"]  # la première est celle que la carte ouvre


def test_references_connues_du_registre_des_acteurs_et_des_politiques():
    r = sous_themes.references(REG)
    acteurs = carte_acteurs.registre()
    assert r["organismes"] <= set(acteurs["types"]), r["organismes"] - set(acteurs["types"])
    assert r["politiques"] <= set(politiques.registre()["politiques"])
    assert r["themes_employeurs"] <= set(DIMENSIONS)
    assert r["tranches"] <= set(TRANCHES) - {"NN"}
    for q in (q for qs in REG["themes"].values() for q in qs):
        for g in q.get("lieux", []):
            assert any(k in g for k in ("organismes", "employeurs", "zones", "gares", "monuments")), g["role"]
            e = g.get("employeurs") or {}
            assert all(re.fullmatch(r"\d\d(\.\d{1,2}[A-Z]?)?", a) for a in e.get("activites", [])), g["role"]
            if "tranche_min" in e and "tranche_max" in e:
                assert int(e["tranche_min"]) <= int(e["tranche_max"]), g["role"]


def test_seuils_de_la_carte_du_plus_loin_au_plus_pres():
    s = REG["seuils_carte"]
    assert {s["loin"], s["communes"], s["rues"]} <= set(TRANCHES)
    assert int(s["loin"]) > int(s["communes"]) > int(s["rues"])


def test_une_jauge_par_theme_sur_un_indicateur_compare():
    """Bandeau de situation : une mesure clé par grand thème, indicateur de la fiche que l'on compare aux communes
    semblables (sinon la jauge n'aurait pas de bande)."""
    indicateurs = {i["id"]: i for i in yaml.safe_load(
        lire_texte(CONFIG.racine / "registres" / "indicateurs_prototype.yaml"))["indicateurs"]}
    assert list(REG["jauges"]) == DIMENSIONS
    for dim, ident in REG["jauges"].items():
        assert ident in indicateurs, (dim, ident)
        assert indicateurs[ident].get("comparable") is True, (dim, ident)


def test_lectures_par_modele_sans_code_de_regle_ni_date():
    for slug, lec in REG["lectures"].items():
        assert isinstance(lec["seuil"], (int, float)), slug
        assert "dessus" in lec or "dessous" in lec, slug
        for k in ("dessus", "dessous"):
            if k in lec:
                # Seul le nom du territoire est substitué ; le reste est un modèle de phrase fixe.
                assert set(re.findall(r"\{(\w+)\}", lec[k])) <= {"nom"}, slug
    for t in _textes(REG):
        assert not CODE_REGLE.search(t), t
        assert not ANNEE.search(t), t


def test_publication_reduite_a_ce_qui_est_publie(tmp_path):
    sortie = tmp_path / "site"
    for chemin in ("cartes/couches/a.json", "cartes/couches/b.json", "series/s.json", "cartes/employeurs/economie.json"):
        ecrire_texte(sortie / chemin, "{}")
    ecrire_texte(sortie / "cartes" / "plan.json", json.dumps({"natures": ["Usine", "Zone industrielle"]}))
    reg = {
        "seuils_carte": {"loin": "32", "communes": "21", "rues": "11"},
        "lectures": {"a": {"seuil": 0, "dessus": "{nom} gagne."}, "absente": {"seuil": 0, "dessus": "x"}},
        "themes": {"economie": [{
            "id": "emploi", "nom": "Qui ?", "question": "Qui ?", "couches": ["absente", "a", "b"],
            "series": ["s", "inconnue"], "politiques": ["economie"],
            "lieux": [
                {"role": "Grands", "pourquoi": "p", "employeurs": {"tranche_min": "32"}},
                {"role": "Ailleurs", "pourquoi": "p", "employeurs": {"theme": "logement"}},
                {"role": "Zones", "pourquoi": "p", "zones": ["Usine", "Carrière"]},
                {"role": "Rien", "pourquoi": "p", "zones": ["Carrière"]},
            ],
        }]},
    }
    ecrits = {}
    x = sous_themes.publier(sortie, lambda chemin, donnees: ecrits.__setitem__(chemin, donnees), reg)
    assert ecrits == {sortie / "cartes" / "questions.json": x}
    q = x["themes"]["economie"][0]
    assert q["couches"] == ["a", "b"] and q["series"] == ["s"] and q["politiques"] == ["economie"]
    # Le thème des employeurs est celui de la question par défaut ; un fichier absent retire le rôle, comme une zone
    # dont aucune nature n'est publiée.
    assert [g["role"] for g in q["lieux"]] == ["Grands", "Zones"]
    assert q["lieux"][0]["employeurs"] == {"theme": "economie", "tranche_min": "32"}
    assert q["lieux"][1]["zones"] == ["Usine"]
    assert x["seuils_carte"] == {"loin": 32, "communes": 21, "rues": 11}
    assert list(x["lectures"]) == ["a"]
    assert x["jauges"] == {}  # registre sans jauges : bandeau vide, sans erreur
    reg["jauges"] = {"economie": "E03"}
    assert sous_themes.publier(sortie, lambda chemin, donnees: None, reg)["jauges"] == {"economie": "E03"}
    del reg["jauges"]
    # Le registre lui-même n'est pas modifié par la publication.
    assert reg["themes"]["economie"][0]["lieux"][1]["employeurs"] == {"theme": "logement"}


def test_acteurs_par_theme_une_seule_grammaire():
    # Fenêtre « Acteurs » liée au thème : six rangées pour tous les thèmes, des familles d'organismes qui y mènent, des
    # acteurs clés nommés par type de l'annuaire, pour chaque thème et seulement eux.
    reg = sous_themes.registre()
    a = reg["acteurs"]
    rangees = [r["id"] for r in a["rangees"]]
    assert rangees == ["decident", "etat", "services", "professions", "terrain", "societe"]
    for r in a["rangees"]:
        assert r["titre"] and not r["titre"].endswith(".") and r["explication"].endswith(".")
    acteurs = yaml.safe_load(lire_texte(CONFIG.racine / "contenus" / "acteurs-carte.yaml"))
    familles = set(acteurs["familles"])
    assert set(a["familles"]) <= familles and set(a["familles"].values()) <= set(rangees)
    assert set(a["cles"]) == set(reg["themes"])
    for m in a["medias"]["activites"]:
        assert re.fullmatch(r"\d\d\.\d\d[A-Z]", m), m


def test_series_et_graphiques_des_questions_designent_ce_que_la_chaine_construit():
    """Une série nommée par une question est déclarée dans les dimensions ; un graphique (`vues`) désigne une vue
    détaillée connue (sa méthode est écrite) d'un thème construit."""
    from proto.approfondissement import CONSTRUCTEURS
    from proto.vues.base import slug_theme
    from proto.vues.methodes import METHODES_VUES

    modele = yaml.safe_load(lire_texte(CONFIG.racine / "contenus" / "dimensions.yaml"))
    series = {s["id"] for d in modele["dimensions"] for s in d.get("series", [])}
    themes = {slug_theme(t) for t in CONSTRUCTEURS}
    for q in (q for qs in REG["themes"].values() for q in qs):
        assert set(q.get("series", [])) <= series, q["id"]
        for v in q.get("vues", []):
            assert v["theme"] in themes and v["id"] in METHODES_VUES, (q["id"], v)
