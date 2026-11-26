"""Politiques publiques lues par acteur (demande de T du 16 novembre) : qui est compétent, qui décide, qui met en œuvre,
qui finance, qui contrôle, et qui déclare chercher à peser ; provenance de chaque donnée."""

import csv
import io
import json
import zipfile

import yaml

from proto import gouvernance as g
from proto.config import CONFIG
from proto.fichiers import lire_texte

METROPOLE, MONTBARDOIS = "242100410", "242101491"


def lire(chemin):
    return json.loads((CONFIG.sorties / "site" / chemin).read_text(encoding="utf-8"))


def texte(chemin) -> str:
    return (CONFIG.sorties / "site" / chemin).read_text(encoding="utf-8")


def fichier_acteurs(dossier: str, code: str) -> dict:
    for p in sorted((CONFIG.sorties / "site" / "acteurs" / dossier).glob("*.json")):
        x = json.loads(p.read_text(encoding="utf-8"))
        if x["territoire"]["code"] == code:
            return x
    raise AssertionError(f"pas de fichier d'acteurs pour {dossier} {code}")


def politique(x: dict, ident: str) -> dict:
    return next(p for p in x["politiques"] if p["id"] == ident)


# ---------------------------------------------------------------- provenance


def test_chaque_source_a_une_et_une_seule_famille_de_provenance():
    contrats = yaml.safe_load(lire_texte(CONFIG.racine / "contrats" / "sources.yaml"))
    prov = yaml.safe_load(lire_texte(CONFIG.racine / "contenus" / "provenances.yaml"))
    ids = [s for liste in prov["sources"].values() for s in liste]
    assert len(ids) == len(set(ids)), "une source rangée dans deux familles"
    assert set(ids) == {c["id"] for c in contrats["sources"]}, "source sans famille, ou famille d'une source inconnue"
    assert set(prov["sources"]) <= set(prov["familles"])
    for f in prov["familles"].values():
        assert f["libelle"] and f["explication"] and f["signe"]
    # Un producteur n'appartient qu'à une famille : la marque se retrouve à partir du producteur cité.
    de = {s: f for f, liste in prov["sources"].items() for s in liste}
    par_producteur: dict[str, set] = {}
    for c in contrats["sources"]:
        par_producteur.setdefault(c["producteur"], set()).add(de[c["id"]])
    assert all(len(v) == 1 for v in par_producteur.values()), {k: v for k, v in par_producteur.items() if len(v) > 1}


def test_meta_publie_la_famille_de_chaque_source(chaine):
    meta = lire("meta.json")
    assert set(meta["provenances"]) >= {"statistique", "administratif", "declaratif", "local", "contribution", "droit"}
    assert meta["sources"]["S001"]["famille"] == "statistique"
    assert meta["sources"]["S342"]["famille"] == "administratif"
    assert meta["sources"]["S345"]["famille"] == "declaratif"


# ---------------------------------------------------------------- registres


def test_banatic_reconnait_les_communes_nouvelles_par_la_table_de_passage():
    tete = [*g.GROUPEMENT, *g.MEMBRE, g.PREMIERE_COMPETENCE, "Autre compétence", g.FIN_COMPETENCES]
    vide = {k: "" for k in tete}

    def ligne(siren, departement, membre, competence):
        x = vide | {"N° SIREN": siren, "Nom du groupement": f"G{siren}", "Département": departement,
                    "Siren membre": membre, "Catégorie des membres du groupement": "commune",
                    g.PREMIERE_COMPETENCE: competence, "Autre compétence": "NON"}
        return [x[k] for k in tete]

    lignes = [tete,
              ligne("200000001", "71 - Saône-et-Loire", "200088029", "OUI"),  # commune nouvelle de la Côte-d'Or
              ligne("200000002", "71 - Saône-et-Loire", "217100010", "OUI"),  # commune de Saône-et-Loire
              ligne("200000003", "21 - Côte-d'Or", "212100010", "NON")]  # siège dans le département
    sans_table = {r[0] for r in g.extraire_banatic(lignes, "21")["groupements"]}
    avec_table = {r[0] for r in g.extraire_banatic(lignes, "21", {"200088029", "212100010"})["groupements"]}
    assert sans_table == {"200000003"}  # le préfixe seul manque la commune nouvelle
    assert avec_table == {"200000001", "200000003"}
    sortie = g.extraire_banatic(lignes, "21", {"200088029", "212100010"})
    assert ["200000001", g.PREMIERE_COMPETENCE] in sortie["competences"]
    assert not any(c[0] == "200000003" for c in sortie["competences"])


def _zip_hatvp() -> zipfile.ZipFile:
    vues = {
        "1_informations_generales.csv": [
            ["representants_id", "denomination", "identifiant_national", "code_postal", "site_web",
             "date_premiere_publication", "label_categorie_organisation"],
            ["1", "Fédération des transporteurs", "111", "21000", "https://f.exemple.fr", "02/09/2025",
             "Organisation professionnelle"],
            ["2", "DUPONT Jean", "", "21000", "", "01/01/2024", "Travailleur indépendant"],
            ["3", "Syndicat parisien", "333", "75001", "", "01/01/2024", "Syndicat"]],
        "9_secteurs_activites.csv": [["representants_id", "secteur_activite"], ["1", "Transports"]],
        "6_niveaux_intervention.csv": [["representants_id", "niveau_intervention"], ["1", "Local"]],
        "15_exercices.csv": [["exercices_id", "representants_id"], ["E1", "1"], ["E2", "2"], ["E3", "3"]],
        "8_objets_activites.csv": [
            ["activite_id", "exercices_id", "date_publication_activite", "objet_activite"],
            ["A1", "E1", "01/03/2025", "Desserte  des zones   d'activité"], ["A2", "E2", "01/03/2025", "x"],
            ["A3", "E3", "01/03/2025", "y"]],
        "7_domaines_intervention.csv": [["activite_id", "domaines_intervention_actions_menees"],
                                        ["A1", "Transport de voyageurs"], ["A1", "Transports, logistique"]],
        "14_observations.csv": [["activite_id", "action_representation_interet_id"], ["A1", "X1"]],
        "13_ministeres_aai_api.csv": [["action_representation_interet_id", "responsable_public",
                                       "departement_ministeriel"],
                                      ["X1", "Élu ou membre de cabinet d'une collectivité territoriale", ""]],
        "10_dirigeants.csv": [["representants_id", "nom", "prenom"], ["1", "MARTIN", "Claire"]],
    }
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w") as z:
        for nom, lignes in vues.items():
            s = io.StringIO()
            csv.writer(s, delimiter=";", lineterminator="\n").writerows(lignes)
            z.writestr(f"Vues_Separees/{nom}", s.getvalue())
    return zipfile.ZipFile(io.BytesIO(tampon.getvalue()))


def test_hatvp_garde_les_organisations_du_departement_sans_aucune_personne():
    sortie = g.extraire_hatvp(_zip_hatvp(), "21")
    assert [r[0] for r in sortie["representants"]] == ["1"]  # ni le travailleur indépendant ni Paris
    r = sortie["representants"][0]
    assert r[1] == "Fédération des transporteurs" and r[5] == "2025-09-02"
    assert sortie["activites"] == [["1", "A1", "2025-03-01", "Desserte des zones d'activité",
                                    "Transport de voyageurs | Transports, logistique",
                                    "Élu ou membre de cabinet d'une collectivité territoriale"]]
    tout = json.dumps(sortie, ensure_ascii=False)
    assert "MARTIN" not in tout and "Claire" not in tout and "DUPONT" not in tout


# ---------------------------------------------------------------- chaînes d'acteurs publiées


def test_mobilite_de_la_metropole_qui_porte_qui_decide_qui_finance(chaine):
    x = fichier_acteurs("intercommunalites", METROPOLE)
    m = politique(x, "mobilite")
    assert m["resume"].startswith("Dijon Métropole porte la compétence « autorité organisatrice de la mobilité »")
    c = m["chaine"]
    assert set(c) == {"competent", "decide", "met_en_oeuvre", "finance", "controle"}  # l'influence est commune
    premier = c["competent"][0]
    assert premier["acteur"] == f"g:{METROPOLE}" and premier["source"] == "S342"
    assert premier["texte"].startswith("Porte la compétence") and premier["competences"] == [0]
    assert {"region", "departement"} <= {e.get("acteur") for e in c["competent"]}
    # Décide : le conseil métropolitain, son président (répertoire des élus) et le lien vers ses déclarations HATVP.
    conseil = next(e for e in c["decide"] if e.get("acteur") == f"g:{METROPOLE}")
    assert conseil["texte"].startswith("Conseil métropolitain : 84 conseillers")
    president = conseil["personnes"][0]
    assert president["fonction"].startswith("Président") and president["source"] == "S302"
    assert president["hatvp"] == "https://www.hatvp.fr/pages_nominatives/epci0-elu"
    assert any("3 vice-présidents" in x for x in conseil["liens"])
    region = next(e for e in c["decide"] if e.get("acteur") == "region")
    assert region["personnes"][0]["hatvp"] == "https://www.hatvp.fr/pages_nominatives/reg0-elue"
    assert region["texte"] == "Conseil régional ; 2 vice-présidents."
    # Finance : la règle de droit, puis les projets aidés dont l'intitulé évoque la mobilité, et eux seuls.
    assert c["finance"][0]["source"] == "droit" and "Versement mobilité" in c["finance"][0]["texte"]
    aides = next(e for e in c["finance"] if e.get("source") == "S209")
    intitules = [p["intitule"] for p in aides["projets"]]
    assert "Mise en accessibilité de 20 arrêts de bus" in intitules
    assert not any("cimetière" in i for i in intitules)
    # Contrôle : préfecture, chambre régionale des comptes, comptable public, rapport d'activité du groupement.
    assert {"prefecture", "crc", "drfip", f"g:{METROPOLE}"} <= {e.get("acteur") for e in c["controle"]}
    assert all(e["fondement"] for e in c["controle"])


def test_sans_groupement_competent_la_region_exerce_la_mobilite(chaine):
    m = politique(fichier_acteurs("intercommunalites", MONTBARDOIS), "mobilite")
    assert m["resume"] == "Aucun groupement ne la déclare : la région l'exerce."
    premier = m["chaine"]["competent"][0]
    assert premier["acteur"] == "region" and premier["source"] == "droit"
    assert "L. 1231-1" in premier["fondement"]


def test_competence_obligatoire_non_declaree_portee_de_plein_droit_par_l_intercommunalite(chaine):
    # Le registre ne déclare le développement économique ni pour la métropole ni pour le Montbardois : la loi le confie
    # à toute intercommunalité à fiscalité propre (décision de T du 18 novembre, défaut du registre BANATIC).
    m = politique(fichier_acteurs("intercommunalites", MONTBARDOIS), "economie")
    premier = m["chaine"]["competent"][0]
    assert premier["acteur"] == f"g:{MONTBARDOIS}" and premier["source"] == "droit"
    assert premier["fondement"].startswith("article L. 5214-16")
    assert "toute communauté de communes" in premier["texte"]
    assert "aucun groupement" not in m["resume"] and "de plein droit" in m["resume"]
    assert any(e.get("acteur") == f"g:{MONTBARDOIS}" for e in m["chaine"]["decide"])
    assert f"g:{MONTBARDOIS}" in m["carte"]["pivots"]
    metro = politique(fichier_acteurs("intercommunalites", METROPOLE), "economie")["chaine"]["competent"][0]
    assert metro["acteur"] == f"g:{METROPOLE}" and "L. 5217-2" in metro["fondement"]
    commune = politique(fichier_acteurs("communes", "21425"), "economie")["chaine"]["competent"][0]
    assert commune["acteur"] == f"g:{MONTBARDOIS}" and commune["liens"][0].startswith("La commune en est membre")
    # Une compétence que la loi ne rend pas obligatoire garde sa propre règle : la région exerce la mobilité.
    assert politique(fichier_acteurs("intercommunalites", MONTBARDOIS), "mobilite")["chaine"]["competent"][0][
        "acteur"] == "region"


def test_syndicat_dont_l_intercommunalite_est_membre_couvre_ses_communes(chaine):
    x = fichier_acteurs("communes", "21425")
    riviere = next(e for e in politique(x, "rivieres")["chaine"]["competent"] if e.get("acteur") == "g:200099992")
    assert riviere["liens"][0] == "La commune en est membre par CC du Montbardois."
    assert any(x.startswith("Syndicat à la carte") for x in riviere["liens"])
    commun = lire("acteurs/commun.json")
    assert "21425" in commun["acteurs"]["g:200099992"]["communes"]


def test_commune_nouvelle_membre_d_un_syndicat_retrouvee_par_son_siren(chaine):
    commun = lire("acteurs/commun.json")
    sivu = commun["acteurs"]["g:200099991"]
    assert len(sivu["communes"]) == 3 and "21425" in sivu["communes"]  # dont la commune au SIREN « 200… »


def test_contacts_institutionnels_seulement(chaine):
    commun = texte("acteurs/commun.json")
    # Le registre des groupements porte parfois le téléphone ou le courriel personnels d'un élu : jamais repris.
    assert "06 00 00 00 00" not in commun and "elu@exemple.fr" not in commun
    sivu = json.loads(commun)["acteurs"]["g:200099991"]
    assert set(sivu["contact"]) <= {"adresse", "site"}
    # Les services de l'État et les collectivités : contact de l'annuaire de l'administration.
    prefecture = json.loads(commun)["acteurs"]["prefecture"]
    assert prefecture["contact"]["telephone"] == "03 80 00 00 00"
    assert prefecture["contact"]["fiche"].startswith("https://lannuaire.service-public.gouv.fr/")


def test_rien_de_personnel_dans_les_fichiers_d_acteurs(chaine):
    for p in (CONFIG.sorties / "site" / "acteurs").rglob("*.json"):
        t = p.read_text(encoding="utf-8")
        assert "photo" not in t, p  # pas de portrait de la HATVP
        assert "1960-01-01" not in t and "1970-01-01" not in t and "Cadre" not in t, p  # ni naissance ni profession


def test_influence_declaree_par_domaine_de_politique(chaine):
    commun = lire("acteurs/commun.json")
    mobilite = commun["influence"]["mobilite"]
    assert [e["acteur"] for e in mobilite] == ["h:R1"]
    assert mobilite[0]["texte"] == ("2 activités déclarées dans ces domaines, dont 1 auprès d'élus ou d'agents de "
                                    "collectivités territoriales.")
    assert mobilite[0]["source"] == "S345"
    assert commun["acteurs"]["h:R1"]["contact"] == {"site": "https://usagers.exemple.fr"}
    assert commun["sources"]["S345"]["famille"] == "declaratif"
    # Pièces locales attendues par rôle : la délégation d'un vice-président se lit dans un arrêté.
    assert "arrete_delegation" in commun["a_verser"]["decide"]
    assert "budget" in commun["a_verser"]["finance"]


def test_un_fichier_par_territoire_et_le_departement(chaine):
    dossier = CONFIG.sorties / "site" / "acteurs"
    assert (dossier / "commun.json").exists()
    assert len(list((dossier / "departements").glob("*.json"))) == 1
    assert len(list((dossier / "intercommunalites").glob("*.json"))) >= 2
    dijon = fichier_acteurs("communes", "21231")
    assert [p["id"] for p in dijon["politiques"]][:2] == ["mobilite", "eau"]
    assert all(p["pieces"] == [] for p in dijon["politiques"])  # aucune pièce locale versée : rien d'inventé


def test_schema_des_liens_d_une_commune_et_d_une_intercommunalite(chaine):
    """Demande de T du 17 novembre : ce qui lie un territoire aux autres niveaux, d'après les registres et le droit,
    sans typologie d'acteurs. Montbard : son intercommunalité (avec ses sièges), le syndicat des eaux dont elle est
    membre directement, le syndicat de rivière par l'intercommunalité ; le département et la région sans tutelle ;
    l'État qui contrôle et paie."""
    liens = fichier_acteurs("communes", "21425")["liens"]
    assert liens["soi"]["acteur"] == "c:21425" and liens["soi"]["personnes"][0]["fonction"] == "Maire"
    assert liens["groupements"][0]["acteur"] == f"g:{MONTBARDOIS}"
    g = {e["acteur"]: e for e in liens["groupements"]}
    assert g[f"g:{MONTBARDOIS}"]["fiscalite_propre"] and g[f"g:{MONTBARDOIS}"]["sieges"] == 1
    assert g["g:200099991"]["sieges"] == 2 and g["g:200099991"]["par"] == []
    assert "Eau et assainissement" in g["g:200099991"]["politiques"]
    assert g["g:200099992"]["par"] == [f"g:{MONTBARDOIS}"] and g["g:200099992"]["sieges"] is None
    assert [c["acteur"] for c in liens["collectivites"]] == ["departement", "region"]
    assert [e["acteur"] for e in liens["etat"]] == ["prefecture", "crc", "drfip"]
    assert all(e["fondement"] for e in liens["etat"])
    assert "L. 1111-3" in liens["sans_tutelle"]["fondement"] and "L. 5211-39" in liens["rapport"]["fondement"]
    # Chaque acteur cité a sa fiche, dans le fichier du territoire ou dans le fichier commun.
    commun = lire("acteurs/commun.json")
    x = fichier_acteurs("communes", "21425")
    cites = [liens["soi"]["acteur"], *g, *(c["acteur"] for c in liens["collectivites"]),
             *(e["acteur"] for e in liens["etat"])]
    assert all(a in x["acteurs"] or a in commun["acteurs"] for a in cites)
    # Une intercommunalité : son conseil, les syndicats dont elle est membre ; pas de rapport à elle-même.
    epci = fichier_acteurs("intercommunalites", METROPOLE)["liens"]
    assert epci["soi"]["texte"].startswith("Conseil métropolitain") and epci["rapport"] is None
    assert [e["acteur"] for e in epci["groupements"]] == ["g:200099992"]
    assert epci["groupements"][0]["sieges"] == 5
    # Le département n'a pas de schéma : il n'appartient à aucun groupement de ce registre.
    assert fichier_acteurs("departements", "21")["liens"] is None


def test_blasons_des_communes_avec_auteur_et_licence_servis_par_le_site(chaine):
    """Le blason de Dijon est copié dans le site et cité avec son auteur et sa licence ; une commune hors du
    département n'est pas publiée ; aucun blason ni logo pour les autres acteurs."""
    b = lire("acteurs/commun.json")["blasons"]
    assert b["source"] == "S357"
    assert set(b["mentions"]) == {"21231"}
    auteur, i, page = b["mentions"]["21231"]
    assert auteur == "Ana Exemple" and b["licences"][i][0] == "CC BY-SA 4.0" and page == "Blason_X.svg"
    assert (CONFIG.sorties / "site" / "blasons" / "21231.png").exists()
    assert not (CONFIG.sorties / "site" / "blasons" / "75056.png").exists()
    assert "S357" in lire("acteurs/commun.json")["sources"]
