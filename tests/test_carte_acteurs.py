"""Lieux du thème sur la carte d'accueil (demande de T du 18 novembre au soir) : organismes publics, gares et
établissements employeurs, chacun rattaché à ses thèmes par le registre, posé à sa vraie position ou pas du tout."""

import json
import re

from proto import carte_acteurs as a
from proto.config import CONFIG
from proto.etat_des_lieux import TRANCHES

REG = a.registre()


def lire(chemin):
    return json.loads((CONFIG.sorties / "site" / "cartes" / chemin).read_text(encoding="utf-8"))


def test_registre_coherent_et_sans_code_de_regle():
    # Chaque type a une famille, une forme, un ressort et des thèmes déclarés ; sa mission se lit en clair.
    for nom, t in {**REG["types"], "gare": REG["gares"]}.items():
        assert t["famille"] in REG["familles"], nom
        assert t["forme"] in REG["formes"], nom
        assert t["ressort"] in REG["ressorts"], nom
        assert t["themes"] and set(t["themes"]) <= set(REG["themes"]), nom
        assert t["mission"] and not re.search(r"\bRG\d", t["mission"]), nom
    e = REG["employeurs"]
    assert not re.search(r"\bRG\d", e["mission"])
    assert set(e["sections"]) <= set(REG["formes"])
    assert {e["tranche_de_loin"], e["tranche_communes"]} <= set(TRANCHES)
    assert int(e["tranche_communes"]) < int(e["tranche_de_loin"])
    for liste in [*e["themes_par_activite"].values(), *e["themes_par_categorie"].values()]:
        assert set(liste) <= set(REG["themes"])
    # Le socle croît avec le ressort : la commune n'en a pas, la région le plus haut.
    socles = [REG["ressorts"][r]["socle"] for r in ("commune", "epci", "departement", "region")]
    assert socles == sorted(socles) and socles[0] == 0


def test_forme_famille_et_themes_d_un_employeur():
    assert a.section_naf("49.31Z") == "H" and a.section_naf("01.11Z") == "A" and a.section_naf(None) is None
    assert a.forme_employeur(REG, "49.31Z") == "entrepot" and a.forme_employeur(REG, "86.10Z") == "soin"
    assert a.forme_employeur(REG, None) == "bureau"
    # Personne morale de droit public (catégorie 7), économie sociale et solidaire, sinon privé.
    assert a.famille_employeur("7361", None) == "employeur_public"
    assert a.famille_employeur("9220", "O") == "employeur_ess"
    assert a.famille_employeur("5710", "N") == "employeur_prive"
    # Tout employeur relève de l'économie ; son activité ou sa catégorie l'ajoute à d'autres thèmes, dans l'ordre du
    # registre : une crèche, un transporteur, un bailleur social.
    assert a.themes_employeur(REG, "88.91A", "9220") == ["population", "cohesion", "economie"]
    assert a.themes_employeur(REG, "49.31Z", "5710") == ["economie", "services"]
    assert a.themes_employeur(REG, "68.20A", "5546") == ["economie", "logement"]


def test_de_loin_d_apres_la_tranche_jamais_devinee():
    assert a.de_loin(REG, "21") and a.de_loin(REG, "53")
    assert not a.de_loin(REG, "12") and not a.de_loin(REG, "NN") and not a.de_loin(REG, None)
    assert a.paquet("30000000100011", 1) == 0 and a.paquet("30000000100011", 3) == 30000000100011 % 3


def test_perimetre_d_apres_l_annuaire_ou_le_ressort():
    epci_de = {"21425": "200000001"}
    arr = {"21425": "212", "21001": "212", "21002": "211"}
    assert a._perimetre("bassin", "21425", ["21425", "21426"], epci_de, arr) == {
        "codes": ["21425", "21426"], "origine": "annuaire"}
    assert a._perimetre("commune", "21425", [], epci_de, arr) == {"codes": ["21425"], "origine": "ressort"}
    assert a._perimetre("epci", "21425", [], epci_de, arr) == {"epci": "200000001", "origine": "ressort"}
    assert a._perimetre("arrondissement", "21425", [], epci_de, arr)["codes"] == ["21001", "21425"]
    assert a._perimetre("departements", "21425", [], epci_de, arr)["departement"] is True
    # Un ressort que l'annuaire ne publie pas (quelques communes autour du lieu) : rien n'est tracé.
    assert a._perimetre("bassin", "21425", ["21425"], epci_de, arr) == {"origine": "non_publie"}


def test_organismes_et_gares_poses_a_leur_vraie_position(chaine):
    x = lire("acteurs.json")
    assert x["colonnes"] == ["id", "n", "k", "x", "y", "c", "r"]
    lieux = {r[0]: dict(zip(x["colonnes"], r, strict=True)) for r in x["lieux"]}
    assert lieux["a2"]["c"] == "21231" and lieux["a2"]["k"] == "mairie"
    assert lieux["a3"]["c"] == "21425"
    # France services : les deux communes que l'annuaire lui rattache.
    assert lieux["a10"]["c"] == "21425" and len(lieux["a10"]["r"]) == 2 and "21425" in lieux["a10"]["r"]
    # Sans position (le conseil régional), ou pointé hors de sa commune déclarée (la gendarmerie) : pas posé, compté.
    assert "a6" not in lieux and "a11" not in lieux
    bilan = x["bilan"]["organismes"]
    assert bilan["sans_coordonnees"] >= 1 and bilan["hors_commune"] >= 1
    # Un type hors registre n'est pas posé au hasard : il est compté.
    assert "a7" not in lieux and bilan["types_hors_registre"]["crc"] == 1
    # Gares du département seulement, avec leur commune.
    gares = {i: v for i, v in lieux.items() if v["k"] == "gare"}
    assert {v["c"] for v in gares.values()} == {"21231", "21425"}
    assert all(i.startswith("gare:OCE") for i in gares)
    # Les sources citées sont celles des lieux posés ; les seuils d'affichage viennent du registre.
    assert [s["id"] for s in x["sources"]] == ["S344", "S355", "S347"]
    assert x["employeurs"]["tranche_de_loin"] == 21 and x["employeurs"]["tranche_communes"] == 11
    assert x["types"]["gare"]["source"] == "S355" and x["employeurs"]["source"] == "S347"


def test_employeurs_par_theme(chaine):
    x = lire("acteurs.json")
    assert set(x["employeurs_themes"]) >= {"economie", "population", "cohesion", "services"}
    eco = lire("employeurs/economie.json")
    lignes = {r[0]: dict(zip(eco["colonnes"], r, strict=True)) for r in eco["lieux"]}
    transport, ccas, creche = "30000000100011", "30000000300013", "30000000500015"
    assert {transport, ccas, creche} <= set(lignes)
    familles = {i: eco["familles"][lignes[i]["fam"]] for i in (transport, ccas, creche)}
    assert familles == {transport: "employeur_prive", ccas: "employeur_public", creche: "employeur_ess"}
    assert lignes[transport]["t"] == 41 and lignes[transport]["c"] == "21231"
    assert eco["activites"][lignes[creche]["a"]][1] == "soin"
    # La crèche se lit aussi dans « Population » et « Cohésion » ; le transporteur dans « Services ». La colonne ne
    # porte que ces thèmes ajoutés : l'économie, commune à tous, est dite une fois dans le registre publié.
    assert set(lignes[creche]["th"]) == {"population", "cohesion"} and eco["colonnes"][-1] == "th"
    assert lire("acteurs.json")["employeurs"]["themes"] == ["economie"]
    assert creche in {r[0] for r in lire("employeurs/population.json")["lieux"]}
    assert transport in {r[0] for r in lire("employeurs/services.json")["lieux"]}
    # Sans position publiée par l'INSEE (l'office de l'habitat) : pas posé, compté.
    assert "30000000400014" not in lignes and x["bilan"]["employeurs"]["sans_coordonnees"] >= 1


def test_fiches_detaillees_par_commune(chaine):
    dijon = lire("acteurs/21231.json")
    mairie = dijon["organismes"]["a2"]
    assert mairie["perimetre"] == {"codes": ["21231"], "origine": "ressort"}
    assert mairie["horaires"] and mairie["fiche"].startswith("https://lannuaire.service-public.gouv.fr/")
    assert dijon["organismes"]["a4"]["perimetre"]["departement"] is True  # la préfecture : tout le département
    e = dijon["employeurs"]["30000000100011"]
    assert e["effectif"] == TRANCHES["41"]
    assert e["lien"].endswith("300000001")
    # Les marchés remportés, d'après les données essentielles : l'acheteur nommé, jamais deviné.
    assert e["marches"]["nombre"] == 1 and e["marches"]["derniers"][0]["objet"] == "Exploitation du réseau de bus"
    montbard = lire("acteurs/21425.json")
    assert montbard["organismes"]["a10"]["perimetre"]["origine"] == "annuaire"


def test_rien_de_personnel_dans_les_fichiers_de_la_carte(chaine):
    for f in (CONFIG.sorties / "site" / "cartes").rglob("*.json"):
        if f.parent.name not in ("cartes", "employeurs", "acteurs"):
            continue
        t = f.read_text(encoding="utf-8")
        # Entrepreneur individuel : jamais nommé ni posé ; aucune adresse de courriel de l'annuaire.
        assert "30000000200012" not in t and "contact@exemple.fr" not in t, f
