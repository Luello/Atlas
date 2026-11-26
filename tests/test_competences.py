"""Qui tient la compétence, commune par commune (demande de T du 20 novembre) : qui exerce la compétence quand plusieurs
groupements la déclarent, couleurs qui distinguent toujours deux structures voisines, et publication sur les sources
synthétiques."""

import json

from proto import competences, politiques
from proto.config import CONFIG

METROPOLE, MONTBARDOIS = "242100410", "242101491"


# ---------------------------------------------------------------- couleurs


def _propre(voisins, couleur):
    return all(couleur[a] != couleur[b] for a in voisins for b in voisins[a])


def test_deux_structures_voisines_n_ont_jamais_la_meme_couleur():
    # Une roue : un centre relié à un anneau de six ; puis une grille de 5 × 5 (quatre voisins chacun).
    roue = {0: set(range(1, 7))} | {i: {0, (i % 6) + 1, ((i - 2) % 6) + 1} for i in range(1, 7)}
    grille = {(x, y): {(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                       if 0 <= x + dx < 5 and 0 <= y + dy < 5} for x in range(5) for y in range(5)}
    ids = {s: i for i, s in enumerate(sorted(grille))}
    grille = {ids[s]: {ids[v] for v in vs} for s, vs in grille.items()}
    for g in (roue, grille):
        c = competences.colorier(g, {s: 1 for s in g})
        assert set(c) == set(g) and _propre(g, c)
        assert max(c.values()) < competences.TEINTES  # quatre teintes suffisent : pas de hachure
        assert competences.colorier(g, {s: 1 for s in g}) == c  # même entrée, mêmes couleurs (H1)


def test_au_dela_de_quatre_teintes_la_hachure():
    clique = {i: set(range(6)) - {i} for i in range(6)}
    c = competences.colorier(clique, {i: 1 for i in clique})
    assert sorted(c.values()) == list(range(6)) and _propre(clique, c)


# ---------------------------------------------------------------- qui exerce


class _Registre:
    """Le strict nécessaire du registre des groupements : natures, qui est membre de qui, syndicats à la carte."""

    def __init__(self, natures: dict[str, str], dans: dict[str, set[str]], a_la_carte=frozenset()):
        self.groupes = {s: {"nature_juridique": n} for s, n in natures.items()}
        self.dans, self.carte = dans, a_la_carte

    def groupements_dans(self, s):
        return frozenset(self.dans.get(s, ()))

    def a_la_carte(self, s):
        return s in self.carte


def _exercice(registre, porteurs, loi=(), defaut=()):
    c = politiques.Chaines.__new__(politiques.Chaines)
    c.r = registre
    return c._exercice(list(porteurs), list(loi), list(defaut))


def test_le_syndicat_exerce_pour_l_intercommunalite_qui_en_est_membre():
    x = _exercice(_Registre({"CC": "CC", "SM": "SMF"}, {"SM": {"CC"}}), ["CC", "SM"])
    assert x["exercent"] == ["g:SM"] and x["transferts"] == [["g:CC", "g:SM"]]
    assert "incertain" not in x and "emboites" not in x and x["loi"] == []


def test_syndicats_emboites_les_deux_restent():
    # Un syndicat membre d'un autre peut ne lui avoir confié que la production : le registre ne le dit pas.
    x = _exercice(_Registre({"SI": "SIVU", "SM": "SMF"}, {"SM": {"SI"}}), ["SI", "SM"])
    assert x["exercent"] == ["g:SI", "g:SM"] and x["emboites"] == [["g:SI", "g:SM"]] and "transferts" not in x


def test_syndicat_a_la_carte_les_deux_restent_et_l_incertitude_est_dite():
    x = _exercice(_Registre({"CC": "CC", "SM": "SMF"}, {"SM": {"CC"}}, {"SM"}), ["CC", "SM"])
    assert x["exercent"] == ["g:CC", "g:SM"] and x["incertain"] is True and x["emboites"] == [["g:CC", "g:SM"]]


def test_syndicats_de_bassin_qui_se_partagent_une_intercommunalite():
    # La communauté de communes est membre de deux syndicats de bassin : chacun l'exerce sur sa part, le registre ne
    # dit pas laquelle ; les deux restent.
    x = _exercice(_Registre({"B1": "SMF", "B2": "SMF", "CC": "CC"}, {"B1": {"CC"}, "B2": {"CC"}}), ["B1", "B2", "CC"])
    assert x["exercent"] == ["g:B1", "g:B2"]


def test_par_la_loi_et_la_commune_elle_meme():
    assert _exercice(_Registre({"CC": "CC"}, {}), ["CC"], loi=["CC"]) == {"exercent": ["g:CC"], "loi": ["g:CC"]}
    assert _exercice(_Registre({}, {}), [], defaut=["c:21001"]) == {"exercent": ["c:21001"], "loi": ["c:21001"]}


# ---------------------------------------------------------------- carte du département


def _commune(code, exercent, loi=(), acteurs=None, **autres):
    carte = {"pivots": list(exercent), "exercent": list(exercent), "loi": list(loi)} | autres
    competent = [{"acteur": a, "source": "droit", "fondement": "article L. 1"} for a in loi]
    return {"territoire": {"type": "commune", "code": code}, "acteurs": acteurs or {},
            "politiques": [{"id": "eau", "carte": carte, "chaine": {"competent": competent}}]}


def test_carte_d_une_politique_commune_par_commune():
    commun = {"g:A": {"nom": "SIVU A", "nature": "SIVU", "contact": {"telephone": "x"}},
              "g:B": {"nom": "CC B", "nature": "CC", "page": {"type": "epci", "slug": "b"}},
              "g:C": {"nom": "SM C", "nature": "SMF", "a_la_carte": True}}
    territoires = {
        ("commune", "21001"): _commune("21001", ["g:A"]),
        ("commune", "21002"): _commune("21002", ["g:B"], loi=["g:B"]),
        ("commune", "21003"): _commune("21003", ["g:B", "g:C"], incertain=True, transferts=[["g:B", "g:C"]]),
        ("commune", "21004"): _commune("21004", ["c:21004"], loi=["c:21004"]),
        ("commune", "21005"): _commune("21005", []),
        ("epci", "B"): {"politiques": []},
    }
    reg = {"politiques": {"eau": {"titre": "Eau", "pivot_court": "eau potable"}}}
    voisins = {"21001": {"21002"}, "21002": {"21001", "21003"}, "21003": {"21002", "21004"}}
    x = competences.construire(territoires, commun, reg, voisins)
    assert x["communes"] == ["21001", "21002", "21003", "21004", "21005"]
    noms = [p["nom"] for p in x["porteurs"]]
    assert noms == ["La commune elle-même", "SIVU A", "CC B", "SM C"]
    # Rien de ce que l'acteur publie ailleurs (contact) ; la page de l'intercommunalité, le syndicat à la carte.
    assert x["porteurs"][2]["page"] == {"type": "epci", "slug": "b"} and x["porteurs"][3]["a_la_carte"] is True
    assert all(set(p) <= {"id", "nom", "nature", "page", "a_la_carte"} for p in x["porteurs"])
    p = x["politiques"][0]
    assert p["par_commune"] == [1, 2, [2, 3], 0, None]
    assert p["loi"] == [1, 3] and p["fondements"] == {"0": "article L. 1", "2": "article L. 1"}
    assert p["transferts"] == [[2, 3]] and p["incertaines"] == [2]
    couleur = {int(k): v for k, v in p["couleurs"].items()}
    assert set(couleur) == {1, 2, 3}  # la commune elle-même a sa hachure, sans teinte
    # A et B tiennent seules deux communes qui se touchent ; C ne tient seule aucune commune, mais garde une couleur
    # pour la légende.
    assert couleur[1] != couleur[2]
    assert x["methode"] and not any("RG" in m for m in x["methode"])


def test_publication_sur_les_sources_synthetiques(chaine):
    x = json.loads((CONFIG.sorties / "site" / "cartes" / "competences.json").read_text(encoding="utf-8"))
    ids = [p["id"] for p in x["porteurs"]]
    eau = next(p for p in x["politiques"] if p["id"] == "eau")
    ici = dict(zip(x["communes"], eau["par_commune"], strict=True))
    assert ids[ici["21425"]] == "g:200099991"  # Montbard : le SIVU des eaux
    assert ids[ici["21231"]] == f"g:{METROPOLE}"  # Dijon : la métropole
    eco = next(p for p in x["politiques"] if p["id"] == "economie")
    i = x["communes"].index("21425")
    assert ids[dict(zip(x["communes"], eco["par_commune"], strict=True))["21425"]] == f"g:{MONTBARDOIS}"
    assert i in eco["loi"] and "L. 5214-16" in eco["fondements"][str(ids.index(f"g:{MONTBARDOIS}"))]
    texte = json.dumps(x, ensure_ascii=False)
    assert "telephone" not in texte and "courriel" not in texte  # aucun contact, encore moins d'une personne (RG31)
