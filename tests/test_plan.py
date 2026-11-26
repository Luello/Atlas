"""Plan sous la commune (demande de T du 19 novembre 2026) : axes et carreaux tirés de la BD TOPO, raccordés,
simplifiés et écrits en entiers relatifs, dans un ordre qui ne dépend que du contenu (H1)."""

import random

from proto import plan

# Fond fictif : 1 unité = 100 m, origine en (800 000 ; 6 700 000) Lambert-93, 100 unités de côté (10 km).
CADRE = {"x0": 800_000, "y1": 6_700_000, "echelle": 0.01, "hauteur": 100}
LARGEUR = 100


def test_douglas_peucker_garde_les_angles():
    droite = [(0, 0), (1, 0.01), (2, 0), (3, -0.01), (4, 0)]
    assert plan.douglas_peucker(droite, 0.5) == [(0, 0), (4, 0)]
    angle = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)]
    assert plan.douglas_peucker(angle, 0.5) == [(0, 0), (2, 0), (2, 2)]
    assert plan.douglas_peucker([(0, 0), (1, 1)], 10) == [(0, 0), (1, 1)]


def test_raccorder_bout_a_bout_mais_pas_au_carrefour():
    a, b = ("1", "A31"), ("1", "A6")
    # Deux tronçons de l'A31 qui se suivent (l'un dessiné à l'envers) ne font qu'un trait.
    sortie = plan.raccorder([(a, [(0, 0), (1, 0)]), (a, [(2, 0), (1, 0)])])
    assert sortie == [(a, [(0, 0), (1, 0), (2, 0)])]
    # Trois tronçons qui se rejoignent en un même point : le carrefour les laisse séparés.
    sortie = plan.raccorder([(a, [(0, 0), (1, 0)]), (a, [(1, 0), (2, 0)]), (a, [(1, 0), (1, 1)])])
    assert len(sortie) == 3
    # Deux routes différentes ne se raccordent jamais, même bout à bout.
    assert len(plan.raccorder([(a, [(0, 0), (1, 0)]), (b, [(1, 0), (2, 0)])])) == 2


def test_chemin_en_entiers_relatifs():
    assert plan.chemin([[(0.4, 0.2), (10.2, 0), (10.4, 0.1), (10, 5)]]) == "M0 0l10 0 0 5"
    # Une seconde ligne part de la fin de la précédente ; une surface se ferme et repart de son premier point.
    assert plan.chemin([[(0, 0), (1, 0)], [(5, 5), (6, 5)]]) == "M0 0l1 0m4 5l1 0"
    assert plan.chemin([[(0, 0), (4, 0), (4, 4)]], ferme=True) == "M0 0l4 0 0 4z"
    assert plan.chemin([[(0, 0), (0.2, 0.1)]]) == ""  # réduite à un point après arrondi : rien


def test_decouper_par_carreau_sans_jour():
    morceaux = plan._decouper([(1, 1), (8, 1), (12, 1), (18, 1)], 10)
    assert [k for k, _ in morceaux] == [(0, 0), (1, 0)]
    # Le segment qui franchit la limite va au carreau de son milieu ; le morceau suivant repart de son extrémité.
    assert morceaux[0][1][-1] == morceaux[1][1][0]


def _donnees():
    """Une autoroute de 30 km d'ouest en est, une rue nommée, un tramway, une rivière, un lac, une zone d'activité,
    un quartier, un lieu-dit et un quartier sans nom."""
    y = 6_695_000

    def ligne(x0, x1, yy=y, pas=1000):
        return [[x, yy] for x in range(x0, x1 + 1, pas)]

    return {
        "routes": [
            ["r1", {"importance": "1", "cpx_numero": "A31"}, "LineString", ligne(790_000, 805_000)],
            ["r2", {"importance": "1", "cpx_numero": "A31"}, "LineString", ligne(805_000, 820_000)],
            ["r3", {"importance": "4", "nom_voie_ban_gauche": "Rue Neuve"}, "LineString",
             [[803_000, 6_694_000], [803_000, 6_694_400]]],
            ["r4", {"importance": "5"}, "LineString", ligne(801_000, 802_000)],
        ],
        "fer": [["f1", {"nature": "Tramway"}, "LineString", ligne(801_000, 804_000, 6_693_000)]],
        "cours": [["c1", {"importance": "3", "toponyme": "L'Ouche"}, "LineString", ligne(800_000, 809_000, 6_698_000)]],
        "plans": [["p1", {"nature": "Lac", "toponyme": "Lac Kir"}, "Polygon",
                   [[[802_000, 6_696_000], [803_000, 6_696_000], [803_000, 6_697_000], [802_000, 6_697_000],
                     [802_000, 6_696_000]]]]],
        "zones": [["z1", {"categorie": "Industriel et commercial", "nature": "Zone industrielle",
                          "toponyme": "Zone de Cap Nord", "insee_commune": "21231"}, "Polygon",
                   [[[806_000, 6_696_000], [807_000, 6_696_000], [807_000, 6_697_000], [806_000, 6_697_000],
                     [806_000, 6_696_000]]]]],
        "habitat": [
            ["h1", {"nature": "Quartier", "toponyme": "Les Grésilles", "importance": "3", "insee_commune": "21231"},
             "Polygon", [[[804_000, 6_694_000], [805_000, 6_694_000], [805_000, 6_695_000], [804_000, 6_694_000]]]],
            ["h2", {"nature": "Lieu-dit habité", "toponyme": "Velars", "importance": None}, "Polygon",
             [[[808_000, 6_696_000], [808_400, 6_696_000], [808_400, 6_696_400], [808_000, 6_696_000]]]],
            ["h3", {"nature": "Quartier", "toponyme": None, "importance": "2"}, "Polygon",
             [[[809_000, 6_696_000], [809_400, 6_696_000], [809_400, 6_696_400], [809_000, 6_696_000]]]],
        ],
    }


def test_construire_axes_carreaux_et_index(monkeypatch):
    donnees = _donnees()
    monkeypatch.setattr(plan, "lire_couche", lambda source, nom: donnees.get(nom, []))
    x = plan.construire(CADRE, LARGEUR)
    axes, carreaux, index = x["axes"], x["carreaux"], x["index"]
    # L'autoroute, raccordée et simplifiée en un seul trait droit, porte son numéro sur le fond seulement.
    assert axes["routes"]["1"].startswith("M") and "m" not in axes["routes"]["1"] and axes["routes"]["2"] == ""
    assert axes["numeros"] and all(n[0] == "A31" and n[3] == 1 for n in axes["numeros"])
    assert all(0 <= n[1] <= LARGEUR * plan.ECHELLE and 0 <= n[2] <= 100 * plan.ECHELLE for n in axes["numeros"])
    assert axes["eau"] and [r[0] for r in axes["rivieres"]] == ["L'Ouche"]
    # Rue nommée, tramway, lac et zone dans les carreaux ; une route d'importance 5 n'est pas retenue.
    tout = "".join(c["routes"]["4"] for c in carreaux.values())
    assert tout and not "".join(c["routes"]["3"] for c in carreaux.values())
    assert [n[0] for c in carreaux.values() for n in c["noms"]] == ["Rue Neuve"]
    assert any(c["tram"] for c in carreaux.values())
    lacs = [p for c in carreaux.values() for p in c["plans"]]
    assert len(lacs) == 1 and lacs[0][1] == "Lac Kir" and lacs[0][4] == 100.0  # 1 km² = 100 ha
    zones = [z for c in carreaux.values() for z in c["zones"]]
    assert len(zones) == 1
    cat, nat, nom, _, _, ha, d, commune = zones[0]
    assert index["categories"][cat] == "Industriel et commercial" and index["natures"][nat] == "Zone industrielle"
    assert (nom, ha, commune) == ("Zone de Cap Nord", 100.0, "21231") and d.endswith("z")
    # Les quartiers et lieux-dits nommés, avec leur nature et leur importance (6 quand la BD TOPO n'en donne pas) ;
    # un objet sans nom n'est pas retenu.
    lieux = sorted(lieu for c in carreaux.values() for lieu in c["lieux"])
    assert index["habitats"] == ["Lieu-dit habité", "Quartier"]
    assert [(n, index["habitats"][k], i) for n, _, _, k, i in lieux] == [("Les Grésilles", "Quartier", 3),
                                                                         ("Velars", "Lieu-dit habité", 6)]
    assert all(0 <= x <= LARGEUR * plan.ECHELLE and 0 <= y <= 100 * plan.ECHELLE for _, x, y, _, _ in lieux)
    assert index["carreaux"] == sorted(carreaux) and index["echelle"] == 1 / plan.ECHELLE


def test_construire_ne_depend_pas_de_l_ordre_de_lecture(monkeypatch):
    donnees = _donnees()
    monkeypatch.setattr(plan, "lire_couche", lambda source, nom: donnees.get(nom, []))
    avant = plan.construire(CADRE, LARGEUR)
    melange = {k: random.Random(7).sample(v, len(v)) for k, v in donnees.items()}
    monkeypatch.setattr(plan, "lire_couche", lambda source, nom: melange.get(nom, []))
    assert plan.construire(CADRE, LARGEUR) == avant


def test_sans_source_chargee_rien_n_est_publie(monkeypatch, tmp_path):
    monkeypatch.setattr(plan, "lire_couche", lambda source, nom: [])
    ecrits = []
    assert plan.publier_plan(tmp_path, CADRE, LARGEUR, {}, lambda chemin, donnees: ecrits.append(chemin)) is None
    assert ecrits == []


def test_verification_du_plan_couche_par_couche(monkeypatch, tmp_path):
    monkeypatch.setenv("PROTO_DONNEES", str(tmp_path))
    contrat = {"id": "S356", "acquisition": {"couches": [{"nom": "routes"}, {"nom": "zones"}]}}
    assert plan.verifier_plan(contrat) == ("absent", "couche routes non acquise")
    dossier = tmp_path / "brutes" / "S356"
    dossier.mkdir(parents=True)
    (dossier / "routes.jsonl").write_text('["r1",{},"LineString",[[0,0],[1,1]]]\n', encoding="utf-8")
    (dossier / "zones.jsonl").write_text("", encoding="utf-8")
    statut, detail = plan.verifier_plan(contrat)
    assert statut == "ambigu" and "zones" in detail  # une couche vide : filtre ou type du contrat à revoir
    (dossier / "zones.jsonl").write_text('["z1",{},"Polygon",[[[0,0],[1,0],[1,1],[0,0]]]]\n', encoding="utf-8")
    assert plan.verifier_plan(contrat) == ("ok", "objets : routes 1, zones 1")
