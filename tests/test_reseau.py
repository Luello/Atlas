"""Réseau des acteurs (fenêtre « Acteurs ») : registre contenus/reseau.yaml et relations tirées des chaînes."""

import yaml

from proto import reseau
from proto.config import CONFIG
from proto.fichiers import lire_texte

REG = reseau.registre()
POLITIQUES = yaml.safe_load(lire_texte(CONFIG.racine / "contenus" / "politiques.yaml"))["politiques"]


def test_registre_coherent():
    for k, t in REG["types"].items():
        assert t["famille"] in REG["familles"], k
        assert t["libelle"] and not t["libelle"].endswith("."), k
    assert set(REG["certitudes"]) == {"registre", "droit", "declare", "deduit", "incertain"}
    assert set(REG["profondeurs"]) == {"direct", "cles", "chemin"}
    for m in REG["manques"]:
        assert m["famille"] in REG["familles"] and m["pieces"]
    ids = [c["id"] for c in REG["circuits"]]
    assert len(ids) == len(set(ids))
    for c in REG["circuits"]:
        assert set(c["echelles"]) <= reseau.ECHELLES_CIRCUITS, c["id"]
        assert set(c.get("politiques") or []) <= set(POLITIQUES), c["id"]
        assert c.get("porteur") in (None, "auto", *POLITIQUES), c["id"]
        for e in c["etapes"]:
            assert e["qui"] in REG["roles"], (c["id"], e["qui"])
            assert e["nature"] in REG["natures"], (c["id"], e["nature"])
            assert e["fait"].endswith(".") and e["fondement"], (c["id"], e["fait"])
            if s := e.get("seuil"):
                assert s.get("population") or s.get("commune"), c["id"]
                assert s["dessous"] and s["dessus"], c["id"]
            assert e["qui"] != "porteur" or c.get("porteur"), c["id"]


def _territoire(type_="commune"):
    soi = "c:21001" if type_ == "commune" else "g:200000001"
    controle = [{"acteur": "prefecture", "fondement": "article L. 2131-1", "source": "droit", "texte": "Légalité."},
                {"acteur": "drfip", "fondement": "article L. 1617-2", "source": "droit", "texte": "Comptes."}]
    return {
        "territoire": {"type": type_, "code": "21001" if type_ == "commune" else "200000001", "nom": "Exemple"},
        "acteurs": {},
        "liens": {
            "soi": {"acteur": soi, "personnes": [{"fonction": "Maire", "nom": "Jeanne MARTIN", "source": "S301"}]},
            "groupements": [
                {"acteur": "g:200000001", "fiscalite_propre": True, "par": [], "sieges": 3, "source": "S342",
                 "personnes": [{"fonction": "Président", "nom": "Paul DURAND", "source": "S302"}]},
                {"acteur": "g:200000002", "fiscalite_propre": False, "par": ["g:200000001"], "sieges": None,
                 "source": "S342"},
                {"acteur": "g:200000003", "fiscalite_propre": False, "par": [], "sieges": 1, "source": "S342"},
            ] if type_ == "commune" else [],
            "collectivites": [{"acteur": "departement", "personnes": []}, {"acteur": "region", "personnes": []}],
            "etat": controle,
            "sans_tutelle": {"texte": "Aucune tutelle.", "fondement": "article 72 de la Constitution"},
            "rapport": {"texte": "Rapport annuel.", "fondement": "article L. 5211-39"} if type_ == "commune" else None,
        },
        "politiques": [
            {"id": "eau", "titre": "Eau", "carte": {"exercent": ["g:200000002", "g:200000003"],
                                                     "pivots": ["g:200000001", "g:200000002", "g:200000003"],
                                                     "emboites": [["g:200000002", "g:200000003"]]},
             "chaine": {"competent": [{"acteur": "g:200000002", "source": "S342", "texte": "Porte."},
                                      {"acteur": "g:200000003", "source": "S342", "texte": "Porte."},
                                      {"acteur": "g:200000001", "source": "S342", "texte": "Déclare aussi."}],
                        "controle": controle, "decide": [], "finance": [],
                        "met_en_oeuvre": [{"acteurs": ["u:1", "g:200000002"], "source": "S347", "texte": "1."}]}},
            {"id": "mobilite", "titre": "Mobilité", "carte": {"exercent": [], "emboites": []},
             "chaine": {"competent": [{"acteur": "region", "source": "droit", "fondement": "article L. 1231-1",
                                       "texte": "La région l'exerce."}],
                        "controle": [], "decide": [],
                        "finance": [{"acteur": "region", "source": "S354", "texte": "0,15 %."}],
                        "met_en_oeuvre": [{"source": "S355", "texte": "Arrêts.", "reseau": "Réseau A",
                                           "aom": "Conseil régional", "transporteurs": ["Transports X"]}]}},
            {"id": "urbanisme", "titre": "Urbanisme", "carte": {"exercent": []},
             "chaine": {"competent": [{"acteur": soi, "source": "droit", "texte": "Elle-même."},
                                      {"acteur": "g:200000001", "source": "S342", "texte": "Une autre compétence."}],
                        "controle": [],
                        "decide": [], "finance": [], "met_en_oeuvre": []}},
        ],
    }


def _rel(res, de, vers, type_):
    return [r for r in res["relations"] if r["de"] == de and r["vers"] == vers and r["type"] == type_]


def test_relations_d_une_commune():
    x = _territoire()
    res = reseau.construire(x, REG, a_la_carte={"g:200000003"},
                            subventions={"c:21001": {"nombre": 2, "dispositifs": ["DETR"], "periode": "2023-2024"}},
                            ta="ta")
    assert res["focal"] == "c:21001"
    # Gouvernance : membre directement (avec ses délégués), ou par un autre groupement.
    assert _rel(res, "c:21001", "g:200000001", "membre")[0]["texte"] == "y désigne 3 délégués"
    assert _rel(res, "c:21001", "g:200000003", "membre")[0]["texte"] == "y désigne 1 délégué"
    assert _rel(res, "g:200000001", "g:200000002", "membre")[0]["certitude"] == "registre"
    assert not _rel(res, "c:21001", "g:200000002", "membre")
    # Compétence : certitude selon la règle d'exercice ; emboîtés et à la carte restent incertains.
    assert _rel(res, "g:200000002", "c:21001", "exerce_pour")[0]["certitude"] == "incertain"
    assert _rel(res, "g:200000003", "c:21001", "exerce_pour")[0]["certitude"] == "incertain"
    assert [r["certitude"] for r in _rel(res, "g:200000001", "c:21001", "exerce_pour")
            if r["politiques"] == ["eau"]] == ["deduit"]
    # Une autre compétence de la politique que la compétence pivot : le registre le dit tel quel.
    assert [r["certitude"] for r in _rel(res, "g:200000001", "c:21001", "exerce_pour")
            if r["politiques"] == ["urbanisme"]] == ["registre"]
    m = _rel(res, "region", "c:21001", "exerce_pour")[0]
    assert m["certitude"] == "droit" and m["fondement"] == "article L. 1231-1" and m["politiques"] == ["mobilite"]
    # Pas de relation d'un territoire vers lui-même.
    assert not [r for r in res["relations"] if r["de"] == r["vers"]]
    # Contrôle : la loi, pour le territoire et pour les structures qui exercent ; jamais deviné pour la région.
    assert _rel(res, "prefecture", "c:21001", "controle_legalite")[0]["certitude"] == "droit"
    assert _rel(res, "prefecture", "g:200000002", "controle_legalite")[0]["politiques"] == ["eau"]
    assert not _rel(res, "prefecture", "region", "controle_legalite")
    assert _rel(res, "g:200000001", "c:21001", "rend_compte")
    assert _rel(res, "departement", "c:21001", "competences_propres")[0]["source"] == "droit"
    # Personnes : celles des répertoires, chacune avec ses fonctions.
    maire = res["personnes"]["p:jeanne-martin"]
    assert maire["fonctions"][0]["acteur"] == "c:21001"
    assert _rel(res, "p:paul-durand", "g:200000001", "preside")
    # Argent, contrat, présence.
    assert _rel(res, "region", "c:21001", "percoit")[0]["source"] == "S354"
    assert _rel(res, "prefecture", "c:21001", "subventionne")[0]["texte"] == \
        "2 projets aidés par l'État (DETR), 2023-2024."
    tr = _rel(res, "x:transporteur:transports-x", "x:reseau:reseau-a", "exploite")[0]
    assert tr["certitude"] == "declare"
    assert res["nommes"]["x:reseau:reseau-a"]["aom"] == "Conseil régional"
    assert _rel(res, "u:1", "c:21001", "present")
    assert not _rel(res, "g:200000002", "c:21001", "present")
    # Chaque relation a une source et une certitude connues du registre.
    for r in res["relations"]:
        assert r["type"] in REG["types"] and r["certitude"] in REG["certitudes"] and r["source"], r


def test_circuits():
    res = reseau.construire(_territoire(), REG, ta="ta")
    c = {x["id"]: x for x in res["circuits"]}
    assert set(c) == {r["id"] for r in REG["circuits"]}
    assert c["transfert"]["acteurs"]["epci"] == ["g:200000001"]
    assert c["deliberation"]["acteurs"]["ta"] == ["ta"]
    # La structure qui porte le plan local d'urbanisme : la commune elle-même quand la loi la désigne.
    assert c["plu"]["porteurs"] == {"urbanisme": ["c:21001"]}
    assert c["delegation"]["porteurs"]["eau"] == ["g:200000002", "g:200000003"]
    assert c["delegation"]["porteurs"]["mobilite"] == ["region"]
    assert c["delegation"]["operateurs"] == {"mobilite": ["x:transporteur:transports-x"]}
    # Sans intercommunalité, pas de transfert ; le département n'a pas encore de circuit.
    sans = _territoire()
    sans["liens"]["groupements"] = []
    assert "transfert" not in {x["id"] for x in reseau.construire(sans, REG)["circuits"]}
    dep = _territoire()
    dep["territoire"]["type"], dep["liens"] = "departement", None
    d = reseau.construire(dep, REG)
    assert d["focal"] == "departement" and d["circuits"] == []
    assert _rel(d, "region", "departement", "competences_propres")


def test_certitude_au_departement():
    # Au département, la carte ne dit que qui déclare la compétence pivot : pas de règle d'exercice, donc le registre.
    dep = _territoire()
    dep["territoire"]["type"], dep["liens"] = "departement", None
    eau = dep["politiques"][0]
    eau["carte"] = {"pivots": ["g:200000001"]}
    d = reseau.construire(dep, REG)
    assert [r["certitude"] for r in _rel(d, "g:200000001", "departement", "exerce_pour")
            if r["politiques"] == ["eau"]] == ["registre"]
