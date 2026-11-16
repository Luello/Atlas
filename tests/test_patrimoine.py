"""Lieux clés de la carte : monuments historiques et musées de France, placés à leur vraie position ou pas du tout."""

import json

from proto import cartographie as k
from proto import patrimoine as p
from proto.config import CONFIG


def lire(chemin):
    return json.loads((CONFIG.sorties / "site" / chemin).read_text(encoding="utf-8"))


def test_type_tire_de_la_denomination_sans_rien_inventer():
    assert p.type_lieu("église") == "eglise"
    assert p.type_lieu("château fort") == "chateau"
    assert p.type_lieu("hôtel") == "demeure"  # un hôtel particulier n'est pas un hôpital
    assert p.type_lieu("hôtel-Dieu") == "hopital"
    assert p.type_lieu("croix de cimetière") == "croix"
    assert p.type_lieu("menhir") == "prehistoire"
    assert p.type_lieu("porte de ville") == "porte"
    assert p.type_lieu("parc") == "demeure"  # « parc » ne se lit pas « arc »
    # Dénomination absente : l'appellation, sinon le bâtiment le plus simple, jamais un type plus prestigieux.
    assert p.type_lieu(None, "Abbaye Notre-Dame") == "abbaye"
    assert p.type_lieu(None, "Bâtiment") == "demeure"
    # Plusieurs dénominations : la première compte.
    assert p.type_lieu("château;chapelle") == "chateau"


def test_niveau_de_protection_lu_dans_la_typologie():
    assert p.protection("classé MH") == (2, "Classé monument historique")
    assert p.protection("classé MH partiellement")[0] == 1
    assert p.protection("classé MH partiellement;inscrit MH partiellement;protection totale")[0] == 1
    assert p.protection("inscrit MH") == (0, "Inscrit monument historique")
    assert p.protection("inscrit MH partiellement") == (0, "Inscrit monument historique en partie")
    assert p.protection(None)[0] == -1


def test_coordonnees_latitude_longitude_controlees():
    assert p.coordonnees("47.32,5.04") == (5.04, 47.32)
    assert p.coordonnees("47.321356, 5.042873") == (5.042873, 47.321356)
    assert p.coordonnees("") is None and p.coordonnees(None) is None
    assert p.coordonnees("5.04,47.32") is None  # inversées : hors de la France métropolitaine, refusées
    assert p.coordonnees("47.3") is None and p.coordonnees("a,b") is None


def test_placement_par_code_ou_par_nom_jamais_par_supposition():
    carre = lambda x, y: {"type": "Polygon", "coordinates": [[[x, y], [x + 0.02, y], [x + 0.02, y + 0.02],  # noqa: E731
                                                              [x, y + 0.02], [x, y]]]}
    communes = p.Communes({"21001": carre(4.0, 47.0), "21002": carre(4.02, 47.0)})
    noms = {"21001": "Saint-Agnan", "21002": "Agey"}
    assert p._placer(communes, noms, ["21001"], [], (4.01, 47.01)) == ("21001", "place")
    # Code faux (un code postal), mais le point tombe dans la commune que la notice nomme.
    assert p._placer(communes, noms, ["21300"], ["St Agnan"], (4.01, 47.01)) == ("21001", "place")
    # Point en bordure, chez la voisine, à moins de la tolérance : gardé dans la commune déclarée.
    assert p._placer(communes, noms, ["21001"], [], (4.0201, 47.01)) == ("21001", "place")
    # Point loin de la commune déclarée et nom discordant : non placé.
    assert p._placer(communes, noms, ["21001"], ["Ailleurs"], (4.035, 47.01)) == (None, "hors_commune")
    assert p._placer(communes, noms, ["21001"], [], None) == (None, "sans_coordonnees")
    assert p._placer(communes, noms, [], [], (5.0, 48.0)) == (None, "hors_departement")


def test_superposition_d_un_fond_local_sur_le_fond_general():
    carre = lambda x, y, c: {"type": "Polygon", "coordinates": [[[x, y], [x + c, y], [x + c, y + c], [x, y + c],  # noqa: E731
                                                                 [x, y]]]}
    general = k.cadre({"a": carre(4.0, 47.0, 1.0)}, 2000)
    local = k.cadre({"b": carre(4.5, 47.5, 0.1)}, 640)
    s, tx, ty = k.superposition(local, general)
    assert s == round(general["echelle"] / local["echelle"], 6) and 0 < s < 1
    # Un même lieu, placé dans le fond local puis transformé, tombe à sa place dans le fond général.
    for lon, lat in ((4.5, 47.5), (4.55, 47.57), (4.6, 47.6)):
        x, y = k.lambert93(lon, lat)
        lx, ly = (x - local["x0"]) * local["echelle"], (local["y1"] - y) * local["echelle"]
        gx, gy = (x - general["x0"]) * general["echelle"], (general["y1"] - y) * general["echelle"]
        assert abs(s * lx + tx - gx) < 0.05 and abs(s * ly + ty - gy) < 0.05


def test_lieux_publies_et_bilan_de_ce_qui_n_est_pas_place(chaine):
    # Les personnes liées à l'édifice ne sont jamais chargées (contrat : colonnes gardées).
    colonnes = [r[0] for r in chaine.execute("DESCRIBE brut_S331").fetchall()]
    assert "Auteur_de_l_edifice" not in colonnes
    lieux = lire("cartes/lieux.json")
    assert lieux["bilan"] == {"monuments": 4, "musees": 2, "places": 3, "sans_coordonnees": 1, "hors_commune": 2,
                              "hors_departement": 0}
    ids = [ligne[lieux["colonnes"].index("id")] for ligne in lieux["lieux"]]
    assert sorted(ids) == ["M9001", "PA21900001", "PA21900002"]
    assert {s["id"] for s in lieux["sources"]} == {"S331", "S332", "S341"}
    # Photo de l'église : vignette copiée dans le site, auteur et licence à part, demandés à l'ouverture d'un lieu.
    photos = lire("cartes/photos-lieux.json")
    assert photos["mentions"] == {"PA21900001": ["Ana Exemple", 0, "Eglise_X.jpg"]}
    assert photos["licences"] == [["CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0"]]
    assert (CONFIG.sorties / "site" / "photos" / "PA21900001.jpg").exists() and "photos" not in lieux
    fond = lire("cartes/fond.json")
    largeur, hauteur = fond["largeur"], fond["hauteur"]
    ix, iy = lieux["colonnes"].index("x"), lieux["colonnes"].index("y")
    assert all(0 <= ligne[ix] <= largeur and 0 <= ligne[iy] <= hauteur for ligne in lieux["lieux"])


def test_fiche_d_une_commune_liste_ses_lieux_par_ordre_alphabetique(chaine):
    pilote = [r[0] for r in chaine.execute(
        "SELECT code FROM ref_communes WHERE departement = '21' ORDER BY code").fetchall()]
    slugs = dict(chaine.execute("SELECT code, slug FROM ref_communes WHERE departement = '21'").fetchall())
    premiere = lire(f"communes/{slugs[pilote[0]]}.json")["patrimoine"]
    assert [x["nom"] for x in premiere["lieux"]] == ["Église Saint-Martin", "Musée municipal"]
    assert premiere["synthese"] == {"classes": 1, "inscrits": 0, "autres": 0, "musees": 1, "non_places": 0}
    eglise = premiere["lieux"][0]
    assert eglise["lien"] == "https://pop.culture.gouv.fr/notice/merimee/PA21900001"
    assert eglise["siecle"] == "12e s., 15e s." and eglise["mise_a_jour"] == "2026-01-15"
    assert lire(f"communes/{slugs[pilote[1]]}.json")["patrimoine"]["lieux"][0]["protection"] == (
        "Inscrit monument historique en partie")
    # Un lieu non placé reste compté dans sa commune, sans position.
    troisieme = lire(f"communes/{slugs[pilote[2]]}.json")["patrimoine"]
    assert troisieme["lieux"] == [] and troisieme["synthese"]["non_places"] == 1
    assert lire(f"communes/{slugs[pilote[5]]}.json")["patrimoine"] is None
    # Le département compte tous ses lieux non placés, y compris le musée qu'aucune commune ne déclare.
    dep = lire("departements/21-cote-d-or.json")["patrimoine"]
    assert dep["synthese"]["non_places"] == 3 and "lieux" not in dep


def test_communes_semblables_par_ordre_alphabetique_et_projets_par_exercice(chaine):
    fiche = lire("communes/21231-dijon.json")
    s = fiche["semblables"]
    if s is None:
        return  # Dijon seule de son groupe dans le département synthétique
    assert [c["nom"] for c in s["communes"]] == sorted(c["nom"] for c in s["communes"])
    assert "21231" not in {c["code"] for c in s["communes"]}
    annees = [int(x["annee"]) for x in s["projets"]]
    assert annees == sorted(annees, reverse=True) and len(s["projets"]) <= 8


def test_carte_des_quartiers_se_pose_sur_le_fond_du_departement(chaine):
    vues = {v["id"]: v for v in lire("themes/communes/21231-dijon.json")["demographie"]}
    s, tx, ty = vues["carte_quartiers"]["transformation"]
    fond = lire("cartes/fond.json")
    # Les quartiers synthétiques (5,0 à 5,05 de longitude, 47,3 de latitude) tombent dans le cadre du département.
    assert 0 < s < 1 and -fond["largeur"] < tx < 2 * fond["largeur"] and -fond["hauteur"] < ty < 2 * fond["hauteur"]


def test_couche_de_densite_datee_comme_la_population(chaine):
    # Première couche de la carte d'accueil : sa période est celle de la population municipale publiée.
    periode = chaine.execute("SELECT max(periode) FROM valeurs WHERE type = 'commune' AND indicateur = 'D01' "
                             "AND etat IN ('valeur', 'zero')").fetchone()[0]
    densite = lire("cartes/couches/densite-de-population.json")
    assert periode and densite["periode"] == periode


def test_echelle_du_fond_en_metres():
    carre = {"type": "Polygon", "coordinates": [[[4.0, 47.0], [5.0, 47.0], [5.0, 47.5], [4.0, 47.5], [4.0, 47.0]]]}
    fond = k.construire_fond({"a": carre}, {"a": None}, 2000)
    # Un degré de longitude vaut environ 76 km à cette latitude : à peu près 38 m par unité sur 2 000 unités.
    assert 36 < fond["metres_par_unite"] < 40
    assert fond["metres_par_unite"] == round(1 / k.cadre({"a": carre}, 2000)["echelle"], 3)
