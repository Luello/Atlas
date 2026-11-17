
"""Vues détaillées par thème : mêmes règles que les indicateurs (secret, petits effectifs, aucun classement)."""

import json
import re

from proto import approfondissement as a
from proto import cartographie as k
from proto.config import CONFIG
from proto.publication import histogramme, resume, synthese_themes, texte_calcul


def lire(chemin):
    return json.loads((CONFIG.sorties / "site" / chemin).read_text(encoding="utf-8"))


def test_quinze_themes_du_registre_avec_une_adresse_stable():
    assert len(a.THEMES) == 16
    assert a.slug_theme("Équipements et services") == "equipements-et-services"
    assert a.slug_theme("Démographie") == "demographie"


def test_repartition_non_publiee_sous_vingt_cas():
    v = a.repartition("x", "X", "S065", "2023", [("a", "A"), ("b", "B")], {"a": 12, "b": 7}, [])
    assert v["type"] == "etat" and v["etat"] == "non_diffuse_maille"


def test_repartition_signale_les_petits_effectifs_et_compare_aux_references():
    v = a.repartition(
        "x", "X", "S065", "2023", [("a", "A"), ("b", "B")], {"a": 600, "b": 150}, [("Côte-d'Or", {"a": 500, "b": 500})]
    )
    assert [ligne["fiabilite"] for ligne in v["lignes"]] == ["A", "C"]
    assert v["lignes"][0]["mesure"] == 80.0 and v["lignes"][0]["refs"][0]["mesure"] == 50.0
    assert "moins de 200" in v["notes"][0]
    assert v["lecture"].startswith("A : 80,0")


def test_somme_de_communes_refusee_si_une_commune_manque():
    assert a.additionner({"a": 1.0, "b": 2.0}, ["a", "b"]) == 3.0
    assert a.additionner({"a": 1.0}, ["a", "b"]) is None


def test_un_secret_reste_un_trou_dans_la_courbe():
    v = a.courbe(
        "x", "X", "S066", "logements", [{"nom": "N", "points": [(2024, 12.0), (2025, None)], "absent": "secret"}], "Lecture."
    )
    assert v["series"][0]["points"][1] == [2025, None, "secret"]


def test_filosofi_distingue_le_secret_de_la_valeur_non_publiee():
    assert a.absence_filosofi({("MED_SL",): (None, "secret")}, "x", "X", "MED_SL")["etat"] == "secret"
    assert a.absence_filosofi({("MED_SL",): (None, None)}, "x", "X", "MED_SL")["etat"] == "non_diffuse_maille"


def test_resume_compose_par_modeles_sans_repeter_l_evolution():
    def bloc(i, position=None):
        comp = {"position": position} if position else None
        return {
            "id": i,
            "phrase": f"Phrase {i}.",
            "portrait": True,
            "comparaison": comp,
            "libelle": i,
            "valeur_texte": "1",
            "unite": "%",
        }

    texte = resume([bloc("D01"), bloc("D02", "plus faible"), bloc("R01", "plus élevée")], True)
    assert texte == ["Phrase D01.", "Phrase D02.", "R01 : 1 %, au-dessus de la moitié centrale des communes semblables."]


def test_histogramme_compte_toutes_les_communes_sans_les_nommer():
    h = histogramme([float(x) for x in range(100)], 0)
    assert sum(c["n"] for c in h) == 100 and set(h[0]) == {"de", "a", "n"}
    assert histogramme([1.0], 0) == []


def test_synthese_annonce_les_themes_sans_donnees():
    bloc = {
        "id": "D01",
        "theme": "Démographie",
        "portrait": True,
        "libelle": "P",
        "unite": "h",
        "etat": "valeur",
        "valeur_texte": "1",
    }
    themes = {
        t["slug"]: t
        for t in synthese_themes(
            [bloc], {"attention": [{"indicateur": "D01"}], "forts": []}, {}, {"E01": {"theme": "Emploi et économie"}}
        )
    }
    assert themes["demographie"]["disponible"] and themes["demographie"]["attention"] == 1
    assert not themes["emploi-et-economie"]["disponible"] and themes["emploi-et-economie"]["a_venir"] == 1


def test_calcul_ecrit_d_apres_le_registre():
    assert "6 ans" in texte_calcul({"calcul": {"type": "evolution", "ecart": 6}}, {})


def test_publication_des_themes_et_du_catalogue(chaine):
    meta = lire("meta.json")
    assert len(meta["themes"]) == 16 and sum(t["disponible"] for t in meta["themes"]) == 16
    catalogue = lire("catalogue.json")
    assert len(catalogue) == 61 and sum(e["calcule"] for e in catalogue) == 43
    vues = lire("themes/communes/21425-montbard.json")
    assert "logement" in vues
    assert "demographie" in lire("themes/departement.json")


def test_fiche_indicateur_par_ordre_alphabetique_sans_classement(chaine):
    fiche = next(e for e in lire("catalogue.json") if e["id"] == "R01")
    valeurs = lire(f"indicateurs/{fiche['slug']}.json")["valeurs"]
    assert len(valeurs) == 698
    assert not any(k in valeurs[0] for k in ("rang", "classement"))


def test_recherche_couvre_territoires_themes_et_indicateurs(chaine):
    types = {e["t"] for e in lire("recherche.json")}
    assert {"commune", "epci", "theme", "indicateur"} <= types


def carre(x, y, c=0.1):
    return {"type": "Polygon", "coordinates": [[[x, y], [x + c, y], [x + c, y + c], [x, y + c], [x, y]]]}


def test_lambert93_retrouve_un_point_connu():
    x, y = k.lambert93(3.0, 46.5)  # origine de la projection
    assert round(x) == 700000 and round(y) == 6600000


def test_fond_tire_contour_et_limites_des_frontieres_partagees():
    fond = k.construire_fond(
        {"a": carre(5.0, 47.0), "b": carre(5.1, 47.0), "c": carre(5.2, 47.0)}, {"a": "e1", "b": "e1", "c": "e2"}, 300
    )
    assert set(fond["communes"]) == {"a", "b", "c"} and fond["departement"]
    assert fond["epci"].count("M") == 1  # une seule limite : entre b et c, pas entre a et b


def test_contour_propre_de_chaque_intercommunalite_sans_ses_limites_internes():
    fond = k.construire_fond(
        {"a": carre(5.0, 47.0), "b": carre(5.1, 47.0), "c": carre(5.2, 47.0)}, {"a": "e1", "b": "e1", "c": "e2"}, 300
    )
    assert set(fond["contours_epci"]) == {"e1", "e2"}

    def cotes(d):  # nombre de segments de chaque anneau du chemin
        return [len(m.split("l")[1].replace("-", " -").split()) // 2 for m in d.split("M")[1:]]

    # e1 réunit a et b : un seul anneau, ses 6 côtés extérieurs, sans la frontière entre a et b.
    assert cotes(fond["contours_epci"]["e1"]) == [6]
    assert cotes(fond["contours_epci"]["e2"]) == [4]


def test_un_secret_n_a_jamais_la_couleur_d_une_valeur():
    c = k.couche(
        "x",
        "X",
        "T",
        "%",
        "S",
        "2023",
        1,
        {"a": (1.0, "valeur"), "b": (2.0, "valeur"), "c": (None, "secret"), "d": (0.0, "zero")},
    )
    assert "k" not in c["valeurs"]["c"] and c["valeurs"]["c"]["m"] == "Secret statistique"
    assert "k" in c["valeurs"]["d"] and c["etats"] == [{"mot": "Secret statistique", "n": 1}]
    assert sum(x["n"] for x in c["classes"]) == 3


def test_classes_sans_seuil_en_double_et_seuils_imposes():
    assert k.seuils_quantiles([1.0] * 50 + [2.0] * 50, 0) == [2.0]
    c = k.couche("x", "X", "T", "h", "S", None, 1, {"a": (5.0, "valeur"), "b": (150.0, "valeur")}, seuils=[10, 20, 40, 100])
    assert c["valeurs"]["a"]["k"] == 0 and c["valeurs"]["b"]["k"] == 4 and len(c["classes"]) == 5


def test_premier_secteur_secret_seulement_quand_le_producteur_le_dit():
    """Flores : K et W disent que des secteurs sont regroupés, ce n'est pas un secret ; une valeur absente sans statut
    reste sans donnée ; un zéro est un effectif, sous le seuil de non-diffusion comme les autres."""
    from proto.publication import MOTS_ETAT_SECRET, SECTEURS_REGROUPES, etat_secteur

    fam = {"AZ": "productif", "GZ": "marchand", "OQ": "public"}
    b = {"_T": 40, "AZ": 10, "GZ": 20, "OQ": 10}
    assert etat_secteur(b, {"A"}, fam, 20) == (True, None)
    assert etat_secteur({**b, "GZ": None}, {"A", "K"}, fam, 20) == (False, SECTEURS_REGROUPES)
    assert etat_secteur({**b, "GZ": None}, {"A", "S"}, fam, 20) == (False, MOTS_ETAT_SECRET)
    assert etat_secteur({**b, "GZ": None}, {"A"}, fam, 20) == (False, None)
    assert etat_secteur({"_T": 0, "AZ": 0}, {"A"}, fam, 20) == (False, "Moins de 20 salariés")
    assert etat_secteur(None, set(), fam, 20) == (False, None)


def test_un_effectif_rapporte_garde_ses_etats_et_ne_devine_aucun_taux():
    from proto.publication import rapporter

    r = rapporter({"a": (12.0, "valeur"), "b": (0.0, "zero"), "c": (None, "secret"), "d": (3.0, "valeur")},
                  {"a": 4000, "b": 150, "c": 900}, 1000)
    assert r["a"] == (3.0, "valeur") and r["b"] == (0.0, "zero") and r["c"] == (None, "secret")
    assert r["d"] == (None, "pas_encore_disponible")  # sans population connue : pas de taux
    assert k.etaler(["1", "2", "3", "4", "5"], 2) == ["1", "5"] and k.etaler(["1", "2", "3", "4", "5"], 3) == ["1", "3", "5"]
    # Beaucoup de zéros : ils forment leur classe, les autres valeurs se partagent les suivantes.
    lignes = {str(i): (0.0, "zero") for i in range(60)} | {f"p{i}": (float(i + 1), "valeur") for i in range(40)}
    c = k.couche("x", "X", "T", "sites", "S", None, 0, lignes)
    assert c["classes"][0]["libelle"] == "0" and c["classes"][0]["n"] == 60 and len(c["classes"]) == 5
    assert c["valeurs"]["p0"]["k"] == 1 and c["valeurs"]["p39"]["k"] == 4


def test_cartes_toujours_en_aplats_avec_une_rampe_par_mode(chaine):
    """Demandes de T du 16 novembre : jamais de cercles, un effectif rapporté, une palette par mode de lecture."""
    import yaml

    from proto.fichiers import lire_texte

    couches = {c["slug"]: c for c in lire("cartes/couches.json")}
    assert all(c["mode"] == "aplats" for c in couches.values())
    assert all(not d["symboles"] for d in lire("analyse.json")["dimensions"])
    # Créations d'entreprises pour 1 000 habitants : effectif × 1 000 ÷ population municipale, l'effectif au survol.
    cre = lire("cartes/couches/creations-d-entreprises-pour-1-000-habitants.json")
    assert cre["rapport"] and cre["unite"] == "créations pour 1 000 habitants" and "Taux calculé" in cre["methode"][0]
    montbard = lire("communes/21425-montbard.json")
    e05 = next(b for b in montbard["indicateurs"] if b["id"] == "E05")
    v = cre["valeurs"]["21425"]
    assert v["o"].endswith("créations") and abs(v["v"] - e05["valeur"] * 1000 / montbard["cartouche"]["population"]) < 0.01
    # Chaque mode a sa rampe, avec sa couleur de secours ; les variables signées restent divergentes.
    palettes = yaml.safe_load(lire_texte(CONFIG.racine / "contenus" / "cartes.yaml"))["palettes"]
    assert couches["creations-d-entreprises-pour-1-000-habitants"]["classes"][-1]["teinte"] == (
        f"--carte-economie-5, {palettes['economie'][-1]}")
    assert couches["taux-de-pauvrete"]["classes"][0]["teinte"].startswith("--carte-cohesion-1, #")
    # Une rampe par mode : sept familles de teintes, quel que soit le nombre de classes d'une couche.
    modes = {re.match(r"--carte-([a-z]+)-\d", c["classes"][-1]["teinte"]).group(1) for c in couches.values()
             if not c.get("categories") and c["classes"][-1]["teinte"].startswith("--carte-")}
    assert modes == set(palettes)
    for s in ("evolution-annuelle-moyenne-de-la-population", "variation-annuelle-de-la-population-due-au-solde-naturel"):
        assert couches[s]["classes"][0]["teinte"] == "--donnees-div-moins-2"


def test_cartes_publiees(chaine):
    assert len(lire("cartes/fond.json")["communes"]) == 698
    couches = lire("cartes/couches.json")
    assert len(couches) >= 15 and not any("valeurs" in c for c in couches)
    assert (CONFIG.sorties / "site" / "cartes" / "apercus" / "situation.svg").exists()
    assert lire("communes/21425-montbard.json")["situation"]["x"] >= 0


def test_chaque_vue_et_chaque_carte_citent_leur_source(chaine):
    sources = lire("meta.json")["sources"]
    for fichier in ("themes/communes/21425-montbard.json", "themes/departement.json"):
        for vues in lire(fichier).values():
            # Une vue sans donnée calculée (renvoi vers un service extérieur) n'a pas de source mais un lien.
            assert all(v["source"] in sources or (v["source"] is None and v.get("lien")) for v in vues)
    assert all(c["source"] for c in lire("cartes/couches.json"))


def test_emploi_rapport_entre_deux_jeux_a_la_meme_annee(chaine):
    lt, lr = chaine.execute("""SELECT (SELECT OBS_VALUE FROM brut_S027 WHERE GEO = '21425'),
                                      (SELECT OBS_VALUE FROM brut_S029 WHERE GEO = '21425')""").fetchone()
    v = chaine.execute(
        "SELECT valeur FROM valeurs WHERE type = 'commune' AND code = '21425' AND indicateur = 'E03'"
    ).fetchone()[0]
    assert abs(v - float(lt) / float(lr) * 100) < 1e-6
    e04 = chaine.execute(
        "SELECT valeur FROM valeurs WHERE type = 'commune' AND code = '21425' AND indicateur = 'E04'"
    ).fetchone()[0]
    assert e04 == float(chaine.execute("SELECT sum(OBS_VALUE::DOUBLE) FROM brut_S042 WHERE GEO = '21425'").fetchone()[0])


def test_vues_du_lot_menages_risques_securite(chaine):
    vues = lire("themes/communes/21425-montbard.json")
    # Les vues sur la voiture vont au thème Mobilités, plus à Logement ni à Emploi.
    assert {"voitures", "transport"} <= {v["id"] for v in vues["mobilites"]}
    assert not {"voitures", "transport"} & {v["id"] for t in ("logement", "emploi-et-economie") for v in vues[t]}
    assert {"naissances", "personnes_seules", "familles"} <= {v["id"] for v in vues["demographie"]}
    assert vues["education"][0]["id"] == "diplomes"
    # Sécurité : un tableau sans chiffre clé ; « ndiff » est dit, jamais remplacé par zéro.
    grille = vues["securite"][0]
    assert grille["type"] == "grille" and all(v["methode"] for v in vues["securite"])
    etats = {c["etat"] for ligne in grille["lignes"] for c in ligne["cellules"]}
    assert etats <= {"valeur", "non_diffuse", "absent"}
    # Département : une somme qui contient une valeur non diffusée n'est pas calculée.
    dep = lire("themes/departement.json")["securite"][0]
    if dep["type"] == "grille":
        cellules = [c for ligne in dep["lignes"] for c in ligne["cellules"]]
        assert all(c["etat"] in ("valeur", "incalculable", "absent") for c in cellules)
        assert any(c["etat"] == "incalculable" for c in cellules)
    else:
        assert dep["etat"] == "non_diffuse_maille"
    dep = lire("themes/departement.json")
    assert dep["environnement-et-risques"][0]["id"] == "catnat"
    assert "securite" in {t["slug"] for t in lire("meta.json")["themes"] if t["disponible"]}


def test_faits_sru_lisibles():
    from proto.approfondissement import fait_sru
    assert fait_sru("22,14%") == "22,14 %" and fait_sru("25%") == "25 %"
    assert fait_sru("1") == "Oui" and fait_sru("0") == "Non"
    assert fait_sru(">25%") == ">25%" and fait_sru("Entrée au dispositif") == "Entrée au dispositif"


def test_vues_energie_numerique_construction(chaine):
    vues = lire("themes/communes/21425-montbard.json")
    energie = {v["id"]: v for v in vues["energie"]}
    assert {"secteurs_energie", "residentiel", "filieres"} <= set(energie)
    # La ligne agricole secrète reste « secret » ; elle n'est ni zéro ni additionnée.
    agri = next(r for r in energie["secteurs_energie"]["lignes"] if r["libelle"] == "Agriculture")
    assert agri["cellules"][0]["etat"] == "secret"
    assert vues["numerique"][0]["id"] == "fibre"
    assert {"construction", "prix"} <= {v["id"] for v in vues["logement"]}
    soldes = next(v for v in vues["demographie"] if v["id"] == "soldes")
    assert soldes["periode"] == "2017-2023" and "s'explique surtout" in soldes["lecture"]
    dep = lire("themes/departement.json")
    agri = next(r for r in dep["energie"][0]["lignes"] if r["libelle"] == "Agriculture")
    assert agri["cellules"][0]["etat"] == "incalculable"


def test_vues_ecoles_friches_risques_majeurs(chaine):
    vues = lire("themes/communes/21231-dijon.json")
    ecoles = next(v for v in vues["education"] if v["id"] == "ecoles")
    assert ecoles["periode"] == "2025" and ecoles["lignes"][0]["libelle"] == "Écoles publiques"
    friches = next(v for v in vues["foncier"] if v["id"] == "friches")
    libelles = [ligne["libelle"] for ligne in friches["lignes"]]
    assert "Friches reconverties" in libelles and any("surface connue pour" in ligne["valeur_texte"]
                                                      for ligne in friches["lignes"])
    risques = next(v for v in vues["environnement-et-risques"] if v["id"] == "risques_majeurs")
    inondation = next(r for r in risques["lignes"] if r["libelle"] == "Inondation")
    assert inondation["valeur_texte"] == "une crue à débordement lent de cours d'eau"
    dep = lire("themes/departement.json")
    grille = next(v for v in dep["environnement-et-risques"] if v["id"] == "risques_majeurs")
    assert grille["type"] == "grille" and grille["entetes"][1] == "Communes concernées"


def test_tranches_de_revenu_fiscal_par_commune(chaine):
    revenus = {v["id"]: v for v in lire("themes/communes/21231-dijon.json")["revenus-et-social"]}
    tranches = revenus["tranches_rfr"]
    assert tranches["type"] == "repartition" and tranches["lignes"][0]["libelle"] == "0 à 10 000 €"
    # Pas de tranches pour une intercommunalité : la DGFiP ne les publie pas à cette échelle.
    epci = lire("themes/intercommunalites/242100410-dijon-metropole.json")
    assert "tranches_rfr" not in {v["id"] for v in epci.get("revenus-et-social", [])}


def test_theme_acteurs_et_gouvernance(chaine):
    acteurs = {v["id"]: v for v in lire("themes/communes/21425-montbard.json")["acteurs-et-gouvernance"]}
    # Maire d'abord, puis les adjoints dans leur ordre ; aucune colonne personnelle chargée.
    assert [ligne["libelle"] for ligne in acteurs["executif_communal"]["lignes"]] == [
        "Maire", "1er adjoint au Maire", "2ème adjoint au Maire"]
    colonnes = {r[0] for r in chaine.execute("DESCRIBE brut_S301").fetchall()}
    assert not colonnes & {"Date de naissance", "Code sexe", "Code nationalité",
                           "Libellé de la catégorie socio-professionnelle"}
    # Cohérence d'échelle (demande de T du 17 novembre) : la commune montre ses délégués au conseil communautaire,
    # pas l'exécutif de l'intercommunalité, qui reste sur la page de celle-ci.
    assert "executif_intercommunal" not in acteurs
    delegues = acteurs["delegues_communautaires"]
    assert delegues["titre"].endswith("CC du Montbardois")
    assert [ligne["libelle"] for ligne in delegues["lignes"]] == ["Conseillers communautaires"]
    assert delegues["lignes"][0]["valeur_texte"].count("EPCI") == 2
    # Le répertoire ne renseigne pas les fonctions du Montbardois : la page de l'intercommunalité le dit.
    montbardois = {v["id"]: v for v in lire("themes/intercommunalites/242101491-cc-du-montbardois.json")[
        "acteurs-et-gouvernance"]}
    assert "ne renseigne pas" in montbardois["executif_intercommunal"]["lecture"]
    dispositifs = {ligne["libelle"]: ligne["valeur_texte"] for ligne in acteurs["dispositifs"]["lignes"]}
    assert dispositifs["Petites villes de demain"] == "oui, convention signée le 18/06/2021"
    # Dijon : deux cantons et deux circonscriptions ; Dijon Métropole : président puis vice-présidents dans l'ordre.
    dijon = {v["id"]: v for v in lire("themes/communes/21231-dijon.json")["acteurs-et-gouvernance"]}
    assert len(dijon["conseillers_departementaux"]["lignes"]) == 2
    metropole = {v["id"]: v for v in lire("themes/intercommunalites/242100410-dijon-metropole.json")[
        "acteurs-et-gouvernance"]}
    assert [ligne["libelle"][:3] for ligne in metropole["executif_intercommunal"]["lignes"]] == ["Pré", "1er", "2em", "10e"]
    # Les délégués de Dijon : ceux qui ont une fonction au conseil d'abord, dans l'ordre du conseil, puis les autres.
    assert [ligne["libelle"][:3] for ligne in dijon["delegues_communautaires"]["lignes"]] == [
        "Pré", "1er", "2em", "10e", "Con"]
    contexte = {v["id"]: v for v in lire("themes/communes/21425-montbard.json")["contexte-territorial"]}
    assert contexte["aire_attraction"]["lignes"][-1]["valeur_texte"] == "Commune-centre du pôle"


def test_sieges_d_une_commune_sans_delegue_nomme(chaine):
    """Le répertoire des élus ne nomme pas les conseillers communautaires de toutes les communes : la fiche dit le
    nombre de sièges du registre des groupements, et, sous 1 000 habitants, la règle de droit, sans nommer personne."""
    vides = []
    for p in sorted((CONFIG.sorties / "site" / "themes" / "communes").glob("*.json")):
        vues = json.loads(p.read_text(encoding="utf-8")).get("acteurs-et-gouvernance", [])
        v = next((x for x in vues if x["id"] == "delegues_communautaires"), None)
        if v and not v["lignes"]:
            vides.append(v["lecture"])
    assert vides and all(x.startswith("Le Répertoire national des élus ne nomme pas") for x in vides)
    assert any("lui attribue 1 siège au conseil." in x for x in vides)
    assert any("L. 273-11 du code électoral" in x for x in vides)


def test_nuances_des_elus_dans_qui_decide_et_sur_la_carte(chaine):
    """Demande de T du 15 novembre : la nuance attribuée par le ministère, avec sa couleur de famille."""
    for sid in ("S333", "S334", "S336", "S337"):
        colonnes = {r[0] for r in chaine.execute(f"DESCRIBE brut_{sid}").fetchall()}
        assert not colonnes & {"DATNAIPSN", "SEXPSN", "CODPRO", "Voix 1"}  # rien de personnel au-delà du nom
    montbard = {v["id"]: v for v in lire("themes/communes/21425-montbard.json")["acteurs-et-gouvernance"]}
    maire = montbard["executif_communal"]["lignes"][0]["personnes"][0]
    assert (maire["nuance"], maire["libelle"], maire["famille"]) == ("LDVD", "Liste divers droite", "droite")
    m = montbard["executif_communal"]["majorite"]
    assert (m["nuance"], m["elus"], m["total"]) == ("LDVD", 3, 4)
    dijon = {v["id"]: v for v in lire("themes/communes/21231-dijon.json")["acteurs-et-gouvernance"]}
    deputes = {ligne["libelle"]: ligne["personnes"] for ligne in dijon["parlementaires"]["lignes"]
               if ligne.get("personnes")}
    nuances = {p["nom"]: p["nuance"] for ps in deputes.values() for p in ps}
    # 1re circonscription : élue au second tour, nuance retrouvée ; 4e : pourvue au premier tour, non retrouvée.
    assert nuances[next(k for k in nuances if "DEP2101" in k.upper())] == "UG"
    assert nuances[next(k for k in nuances if "DEP2104" in k.upper())] is None
    # Les sénateurs sont élus par le département entier : sur sa page, pas sur celle d'une commune.
    assert not any("SENA" in k.upper() for k in nuances)
    assert not any("nomme encore" in n for n in dijon["parlementaires"]["notes"])
    departement = {v["id"]: v for v in lire("themes/departement.json")["acteurs-et-gouvernance"]}
    senateurs = {p["nom"]: p["nuance"] for ligne in departement["parlementaires"]["lignes"]
                 for p in ligne.get("personnes") or []}
    assert senateurs[next(k for k in senateurs if "SENA" in k.upper())] == "LR"
    # Le répertoire n'a pas encore pris en compte les sénatoriales : l'écart est dit, aucun nom n'est remplacé.
    assert senateurs[next(k for k in senateurs if "ANCIEN" in k.upper())] is None
    ecart = next(n for n in departement["parlementaires"]["notes"] if "nomme encore" in n)
    assert "ANCIEN" in ecart.upper() and "NOUVEAU" in ecart.upper() and "SENA" in ecart.upper()
    assert ecart.endswith("qui n'en fait pas partie.")
    # Élus communautaires : aucun n'est conseiller municipal dans les fichiers, donc aucune nuance devinée.
    metropole = lire("themes/intercommunalites/242100410-dijon-metropole.json")["acteurs-et-gouvernance"]
    metropole = next(v for v in metropole if v["id"] == "executif_intercommunal")["lignes"]
    assert all(p["nuance"] is None for ligne in metropole for p in ligne.get("personnes", []))
    couche = lire("cartes/couches/nuance-du-conseil-municipal.json")
    assert couche["categories"] and couche["unite"] == ""
    familles = [c["libelle"] for c in couche["classes"]]
    assert {"Gauche", "Droite"} <= set(familles)
    assert couche["valeurs"]["21425"]["t"] == "Liste divers droite (LDVD) · 3 élus sur 4"
    assert couche["valeurs"]["21231"]["k"] == familles.index("Gauche")


def test_qui_vit_ici_en_phrases_par_modeles(chaine):
    fiche = lire("communes/21231-dijon.json")
    phrases = fiche["qui_vit_ici"]
    assert any("ont 60 ans ou plus" in p for p in phrases)
    # Les données synthétiques n'ont pas de répartition par statut d'occupation : pas de phrase inventée.
    assert not any("propriétaires" in p for p in phrases)
    assert any(p.startswith("Parmi les 15 ans ou plus, 30,0 % sont retraités") for p in phrases)
    assert phrases[-1] == "Commune-centre du pôle de l'aire d'attraction de Dijon."
    # Une répartition absente ne donne pas de phrase, et aucune phrase ne cite de date écrite en dur.
    assert not any(re.search(r"\b(19|20)\d\d\b", p) for p in phrases)


def test_flux_domicile_travail_par_zone_sans_classement(chaine):
    mobilites = {v["id"]: v for v in lire("themes/communes/21425-montbard.json")["mobilites"]}
    lieux = mobilites["lieux_de_travail"]
    parts = {ligne["libelle"]: ligne["mesure"] for ligne in lieux["lignes"]}
    assert parts["Dans la commune"] == 50.0 and parts["Hors du département"] == 10.0
    # Aucune commune de destination citée : les flux sont regroupés par zone (RG20).
    assert not any("Dijon" in ligne["libelle"] for ligne in lieux["lignes"])
    dijon = {v["id"]: v for v in lire("themes/communes/21231-dijon.json")["mobilites"]}
    assert dijon["origine_des_actifs"]["lignes"][0]["libelle"] == "Dans la commune"
    assert any(p.endswith("habitent ailleurs.") for p in lire("communes/21231-dijon.json")["qui_vit_ici"])


def test_autres_soignants_et_hebergement_touristique(chaine):
    sante = {v["id"]: v for v in lire("themes/communes/21231-dijon.json")["sante"]}
    soignants = sante["autres_soignants"]
    infirmiers = next(r for r in soignants["lignes"] if r["libelle"] == "Infirmiers")
    assert infirmiers["cellules"][0]["texte"] == "200,0" and soignants["entetes"][-1] == "Côte-d'Or"
    emploi = {v["id"]: v for v in lire("themes/communes/21231-dijon.json")["emploi-et-economie"]}
    tourisme = emploi["hebergement_touristique"]
    assert [r["libelle"] for r in tourisme["lignes"]] == ["Hôtels", "Campings"]
    assert tourisme["lignes"][0]["cellules"][1]["texte"] == "300"
    # Une commune sans hébergement : la lecture le dit, sans tableau de zéros.
    vues = lire("themes/communes/21001-agencourt.json").get("emploi-et-economie", [])
    vide = next(v for v in vues if v["id"] == "hebergement_touristique")
    assert not vide["lignes"] and vide["lecture"].startswith("Aucun hôtel")


def test_agriculture_secret_et_absence_distingues(chaine):
    montbard = {v["id"]: v for v in lire("themes/communes/21425-montbard.json")["emploi-et-economie"]}
    faits = {f["libelle"]: f["valeur_texte"] for f in montbard["agriculture"]["lignes"]}
    assert faits["Orientation agricole dominante"] == "Grandes cultures"
    # Cellule vide : secret d'Agreste, jamais un zéro ; 2.5 au point décimal devient « 2,5 % ».
    assert faits["Chefs d'exploitation et coexploitants de 55 ans ou plus"] == "couverte par le secret statistique"
    assert faits["Part de la surface agricole irriguée"] == "2,5 %"
    assert montbard["agriculture"]["periode"] == "2020"  # lu dans l'adresse du jeu, au verrou
    dijon = {v["id"]: v for v in lire("themes/communes/21231-dijon.json")["emploi-et-economie"]}
    faits = {f["libelle"]: f["valeur_texte"] for f in dijon["agriculture"]["lignes"]}
    assert faits["Orientation agricole dominante"].startswith("aucune exploitation")
    assert faits["Part de la surface agricole irriguée"] == "sans objet, aucune exploitation"
    # Code sans zéro initial dans le fichier : rétabli.
    agencourt = {v["id"]: v for v in lire("themes/communes/21001-agencourt.json")["emploi-et-economie"]}
    assert agencourt["agriculture"]["lignes"][0]["valeur_texte"] == "Viticulture"
    metropole = {v["id"]: v for v in lire("themes/intercommunalites/242100410-dijon-metropole.json")["emploi-et-economie"]}
    sau = {r["libelle"]: r["cellules"] for r in metropole["surface_agricole"]["lignes"]}
    assert sau["Céréales"][0]["etat"] == "secret" and sau["Terres arables"][1]["texte"] == "89 %"
    assert sau["Vergers"][1]["texte"] == "0,3 %"
    dep = {v["id"]: v for v in lire("themes/departement.json")["emploi-et-economie"]}
    orient = {r["libelle"]: r["cellules"][0]["texte"] for r in dep["orientations_agricoles"]["lignes"]}
    assert orient["Sans exploitation"] == "1" and dep["orientations_agricoles"]["lignes"][-1]["libelle"] == (
        "Sans exploitation")


def test_cours_d_eau_et_renvoi_climat(chaine):
    env = {v["id"]: v for v in lire("themes/communes/21425-montbard.json")["environnement-et-risques"]}
    assert [r["libelle"] for r in env["cours_d_eau"]["lignes"]] == ["Canal de Bourgogne", "La Brenne"]
    assert env["cours_d_eau"]["lecture"].startswith("1 cours d'eau sur 2")
    assert env["climat_futur"]["lien"]["url"].startswith("https://meteofrance.com/")
    dep = {v["id"]: v for v in lire("themes/departement.json")["environnement-et-risques"]}
    # Le canal traverse deux communes : il compte une fois.
    assert dep["cours_d_eau"]["lecture"].startswith("2 cours d'eau")


def test_communes_voisines_publiees_par_ordre_alphabetique(chaine):
    fiche = lire("communes/21001-agencourt.json")
    voisines = fiche["voisines"]
    assert voisines and [v["nom"] for v in voisines] == sorted(v["nom"] for v in voisines)
    # La voisine de l'Yonne est nommée avec son département, sans lien : elle n'a pas de fiche.
    yonne = [v for v in voisines if v["departement"]]
    assert len(yonne) == 1 and yonne[0]["departement"] == "Yonne" and yonne[0]["slug"] is None
    assert all(v["slug"] for v in voisines if not v["departement"])


def test_fiche_du_departement(chaine):
    fiche = lire("departements/21-cote-d-or.json")
    blocs = {b["id"]: b for b in fiche["indicateurs"]}
    population = sum(c["p"] or 0 for c in lire("index.json") if c["t"] == "commune")
    assert blocs["D01"]["valeur"] == population == fiche["cartouche"]["population"]
    assert blocs["D01"]["periode"] and blocs["D01"]["phrase"].startswith("Côte-d'Or")
    # Un indicateur non additionnable n'a pas de valeur départementale inventée.
    assert blocs["R01"]["etat"] == "non_diffuse_maille"
    noms = [e["nom"] for e in fiche["intercommunalites"]]
    assert noms == sorted(noms) and len(noms) == fiche["cartouche"]["nb_epci"]
    assert lire("communes/21425-montbard.json")["fil"][2]["slug"] == "21-cote-d-or"
    assert "demographie" in lire("themes/departements/21-cote-d-or.json")


def test_fiche_de_source_et_glossaire(chaine):
    s = lire("sources/s317.json")
    assert s["producteur"].startswith("ADEME") and s["page"] == "https://www.data.gouv.fr/datasets/6a4f65b1a179383dd8839e15/"
    assert any(v["titre"] == "Agriculture" for v in s["vues"])
    # Rien d'interne : ni motifs de colonnes ni options de lecture.
    assert not {"colonnes", "lecture", "acquisition"} & set(s)
    d01 = lire("sources/s001.json")
    assert any(i["id"] == "D01" and i["slug"] for i in d01["indicateurs"])
    termes = [t["terme"] for t in lire("glossaire.json")]
    assert "Secret statistique" in termes and len(termes) == len(set(termes))
    assert all(t["producteur"] and t["definition"] for t in lire("glossaire.json"))


def test_espace_analyse_par_dimensions(chaine):
    analyse = lire("analyse.json")
    couches = {c["slug"]: c for c in lire("cartes/couches.json")}
    assert [d["id"] for d in analyse["dimensions"]][:2] == ["population", "cohesion"]
    for d in analyse["dimensions"]:
        assert d["question"].endswith("?") and d["metiers"] and d["usages"]
        # Une couche publiée existe ; un aplat est une couche en aplats, un cercle une couche en symboles.
        assert all(c["slug"] in couches and c["mode"] == "aplats" for c in d["aplats"])
        assert all(c["slug"] in couches and c["mode"] == "symboles" for c in d["symboles"])
    assert {a["id"] for a in analyse["axes"]} == {"temps", "echelle", "comparaison"}


def test_dimensions_couvrent_toutes_les_couches():
    """Le modèle des dimensions nomme chaque couche une fois au plus, et seulement dans un mode."""
    import yaml

    from proto.fichiers import lire_texte

    modele = yaml.safe_load(lire_texte(CONFIG.racine / "contenus" / "dimensions.yaml"))
    noms = [s for d in modele["dimensions"] for k in ("aplats", "symboles") for s in d[k]]
    assert len(noms) == len(set(noms))


def test_couches_a_l_echelle_intercommunale(chaine):
    fond = lire("cartes/fond.json")
    epci = {e["c"] for e in fond["intercommunalites"]}
    assert epci and all(c["e"] in epci for c in fond["communes"] if c["e"])
    vieux = lire("cartes/couches/part-des-75-ans-ou-plus.json")
    # Valeurs d'intercommunalité recalculées, classées entre intercommunalités seulement.
    assert set(vieux["epci"]["valeurs"]) <= epci and sum(c["n"] for c in vieux["epci"]["classes"]) <= len(epci)
    # Un indicateur non additionnable n'a pas de volet intercommunal : aucune moyenne inventée.
    assert "epci" not in lire("cartes/couches/niveau-de-vie-median.json")


def test_series_de_l_axe_du_temps(chaine):
    analyse = lire("analyse.json")
    population = next(d for d in analyse["dimensions"] if d["id"] == "population")
    assert population["series"][0]["id"] == "population" and population["series"][0]["carte"]
    s = lire("series/population.json")
    # Mêmes années pour tous les territoires ; communes, intercommunalités et département.
    assert all(len(v) == len(s["annees"]) for v in s["valeurs"].values())
    assert "21425" in s["valeurs"] and "21" in s["valeurs"] and any(len(c) == 9 for c in s["valeurs"])
    assert s["annees"] == sorted(s["annees"])


def test_somme_des_categories_jamais_partielle():
    from proto.publication import serie_de_vue

    v = {"type": "empilees", "periodes": ["2020", "2021"],
         "categories": [{"valeurs": [1.0, None]}, {"valeurs": [2.0, 3.0]}]}
    assert serie_de_vue(v, {"somme": True}) == ([2020, 2021], [3.0, None])
    c = {"type": "courbe", "series": [{"nom": "A", "points": [[2020, 5.0, "5"]]}]}
    assert serie_de_vue(c, {"serie": "B"}) is None and serie_de_vue(c, {}) == ([2020], [5.0])


def test_anticiper_projections_du_departement_et_populations_legales(chaine):
    vues = {v["id"]: v for v in lire("themes/communes/21425-montbard.json")["demographie"]}
    proj = vues["projections"]
    # Le département seulement, nommé ; trois scénarios ; valeurs en habitants (le fichier donne des milliers).
    assert "Côte-d'Or" in proj["titre"] and len(proj["series"]) == 3
    assert proj["series"][0]["points"][0][1] == 533000
    assert any("aucune projection" in n.lower() for n in proj["notes"])
    ages = vues["ages_projetes"]
    vieux = next(r for r in ages["lignes"] if r["libelle"] == "75 ans ou plus")
    assert float(vieux["cellules"][-1]["texte"].split()[0].replace(",", ".")) > float(
        vieux["cellules"][0]["texte"].split()[0].replace(",", "."))
    legales = {f["libelle"]: f["valeur_texte"] for f in vues["populations_legales"]["lignes"]}
    assert legales["Population totale"] != legales["Population municipale"]
    anticiper = lire("analyse.json")["anticiper"]
    assert anticiper["departement"] == "Côte-d'Or" and len(anticiper["phrases"]) == 4


def test_chaque_theme_a_une_famille_et_une_seule():
    import yaml

    from proto.fichiers import lire_texte

    modele = yaml.safe_load(lire_texte(CONFIG.racine / "contenus" / "dimensions.yaml"))
    ranges = [th for d in modele["dimensions"] for th in d["themes"]]
    assert sorted(ranges) == sorted(t for t, _ in a.THEMES)


def test_grand_age_en_eventail(chaine):
    vues = {v["id"]: v for v in lire("themes/communes/21425-montbard.json")["demographie"]}
    v = vues["vieillissement"]
    # Quatre lignes (75 et 85 ans ou plus, effectifs et parts) ; l'année de départ sans éventail, les suivantes avec.
    assert [r["libelle"] for r in v["lignes"]] == ["75 ans ou plus"] * 2 + ["85 ans ou plus"] * 2
    premiere, derniere = v["lignes"][0]["cellules"][0]["texte"], v["lignes"][0]["cellules"][-1]["texte"]
    assert "(" not in premiere and " à " in derniere
    assert any("pas une prévision" in n for n in v["notes"])
    assert "Côte-d'Or" in v["titre"]


def test_lecture_par_quartier(chaine):
    vues = {v["id"]: v for v in lire("themes/communes/21231-dijon.json")["demographie"]}
    q = vues["quartiers"]
    noms = [r["libelle"] for r in q["lignes"]]
    # Ordre alphabétique des quartiers (aucun classement), puis la commune entière.
    assert noms == ["Centre", "Gare", "Nord", "Sud", "Zone d'activités", "Ensemble de Dijon"]
    centre = q["lignes"][0]["cellules"]
    assert centre[0]["texte"] == "2\u202f000" and centre[1]["texte"] == "20,0 %"
    # Moins de 20 habitants à la base : non diffusé, jamais un taux sur trois personnes.
    zone = q["lignes"][4]["cellules"]
    assert zone[1]["texte"] == "non diffusé" and zone[1]["etat"] == "non_diffuse"
    # Filosofi : code de l'INSEE repris tel quel ; la ligne de la commune n'a pas de niveau de vie additionné.
    assert q["entetes"][-2:] == ["Niveau de vie médian", "Taux de pauvreté"]
    assert zone[-1]["texte"] == "non significatif" and centre[-2]["texte"] == "20 000 €"
    assert q["lignes"][-1]["cellules"][-1]["texte"] == "—"
    c = vues["carte_quartiers"]
    assert len(c["quartiers"]) == 5 and "population" not in {k["id"] for k in c["couches"]}
    # Un secret ou une valeur non diffusée n'a pas de classe : jamais la couleur d'une valeur.
    pauvrete = next(k for k in c["couches"] if k["id"] == "pauvrete") if any(
        k["id"] == "pauvrete" for k in c["couches"]) else None
    assert pauvrete is None or "k" not in pauvrete["valeurs"]["212319801"]
    assert all(c["texte"] == "non diffusé" for c in zone[1:7])
    assert "quartiers" not in {v["id"] for v in lire("themes/communes/21425-montbard.json")["demographie"]}


def test_plans_des_kits_designent_des_indicateurs_et_des_vues_existants():
    """Les plans des kits (ABS, ROB) ne nomment que des indicateurs du registre et des vues connues."""
    import yaml

    from proto.fichiers import lire_texte

    code = lire_texte(CONFIG.racine / "site" / "src" / "lib" / "server" / "territoire.js")
    plan = code[code.index("const PLAN_ABS") : code.index("function partiesDuPlan")]
    registre = yaml.safe_load(lire_texte(CONFIG.racine / "registres" / "indicateurs_prototype.yaml"))
    connus = {i["id"] for i in registre["indicateurs"]}
    ids = set(re.findall(r"'([A-Z]{1,2}\d{2}[A-Z]?)'", plan))
    assert ids and ids <= connus, ids - connus
    vues = re.findall(r"\['([a-z-]+)', '([a-z_]+)'\]", plan)
    assert vues and all(v in a.METHODES_VUES for _, v in vues)


def test_carte_d_accueil_garde_ses_gestes_rapides():
    """H2 (INP) : pas de transition de couleur sur les contours, couche, onglet et lieux posés après l'image du geste."""
    from proto.fichiers import lire_texte

    code = lire_texte(CONFIG.racine / "site" / "src" / "lib" / "composants" / "SalleDesCartes.svelte")
    style = code[code.index("<style"):]
    regle = style[style.index(".salle__communes path {"):]
    regle = regle[: regle.index("}")]
    assert "transition" not in regle or "fill" not in regle.split("transition", 1)[1]
    script = code[: code.index("</script>", code.index("<script>"))]
    assert script.count("await apresImage()") == 1 and script.count("apresImage().then(") == 2
    # Carte et légende suivent la couche dessinée, pas la couche choisie : un seul recoloriage par geste.
    assert "vueCouche.mode === 'symboles'" in script and "couche.mode" not in script.replace("vueCouche.mode", "")
    # Demande de T : la molette zoome dans la carte sans touche Ctrl ; les lieux se cachent d'un bouton ou de la touche L.
    molette = script[script.index("function molette("):]
    molette = molette[: molette.index("\n\t}\n")]
    assert "ctrlKey" not in molette and "preventDefault()" in molette
    assert 'class="salle__bouton-lieux"' in code and "aria-pressed={voirLieux}" in code
    assert "ev.key === 'l'" in script and "basculerLieux()" in script


def test_photos_des_lieux_servies_par_le_site_avec_auteur_et_licence():
    """Demande de T : la photo principale d'un lieu, servie par le site lui-même (aucun appel d'un navigateur à un
    service tiers), toujours avec son auteur, sa licence et le lien vers sa page sur Wikimedia Commons."""
    from proto.fichiers import lire_texte

    code = lire_texte(CONFIG.racine / "site" / "src" / "lib" / "composants" / "SalleDesCartes.svelte")
    figure = code[code.index('<figure class="salle__photo">'):]
    figure = figure[: figure.index("</figure>")]
    assert "resolve('/photos/[ref].jpg'" in figure and "wikimedia.org" not in figure
    assert "Photo : {ph[0]}" in figure and 'rel="license external noopener"' in figure and "photos.page" in figure
    route = lire_texte(CONFIG.racine / "site" / "src" / "routes" / "photos" / "[ref].jpg" / "+server.js")
    assert "prerender = true" in route and "image/jpeg" in route
    # Les mentions ne sont demandées qu'à l'ouverture d'un lieu, pas avec le fond de carte (H2).
    script = code[: code.index("</script>", code.index("<script>"))]
    choisir = script[script.index("function choisirLieu("):]
    assert "demander('photos'" in choisir[: choisir.index("\n\t}\n")] and script.count("demander('photos'") == 1


def test_questions_des_themes_sans_prediction_du_climat():
    """Chaque thème pose une question ; aucune ne promet d'évolution du climat (pas de prédiction pour l'instant)."""
    for _, question in a.THEMES:
        assert question.endswith("?") and "climat" not in question.lower()


def test_tendances_d_une_annee_a_l_autre():
    """Sens et écart signé depuis l'année précédente ; rien quand l'une des deux valeurs manque."""
    from proto.vues.base import cellule, marquer_evolutions

    valeurs = [372, 395, None, 400, 400]
    cellules = [cellule(v) if v is not None else cellule(None, "non_diffuse") for v in valeurs]
    marquer_evolutions(cellules, valeurs, [2021, 2022, 2023, 2024, 2025])
    assert "evolution" not in cellules[0]
    assert cellules[1]["evolution"] == {"sens": "hausse", "ecart": "+23", "depuis": "2021"}
    assert "evolution" not in cellules[2] and "evolution" not in cellules[3]
    assert cellules[4]["evolution"]["sens"] == "stable"
    cellules = [cellule(v) for v in (10, 7)]
    marquer_evolutions(cellules, [10, 7], ["2024", "2025"])
    assert cellules[1]["evolution"]["ecart"] == "−3" and cellules[1]["evolution"]["sens"] == "baisse"
