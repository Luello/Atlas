"""« Lire le territoire » (demande de T du 17 novembre) : toutes les couches avec leur origine, la valeur du
département en repère, et les couches tirées des registres administratifs (SIRENE, RNA, Mérimée)."""

import json

import yaml

from proto.config import CONFIG
from proto.etat_des_lieux import _marche
from proto.fichiers import lire_texte
from proto.publication import annee_du_fichier, compter_par_territoire, famille_de_producteur


def lire(chemin):
    return json.loads((CONFIG.sorties / "site" / chemin).read_text(encoding="utf-8"))


def test_famille_d_une_couche_par_son_premier_producteur():
    par = {"INSEE": "statistique", "INSEE, DGCL ; empaquetage Etalab": "statistique", "Cerema": "administratif"}
    assert famille_de_producteur(par, "INSEE") == "statistique"
    # Une couche calculée cite plusieurs producteurs : celui de la mesure, cité d'abord, compte.
    assert famille_de_producteur(par, "INSEE, DGCL ; empaquetage Etalab ; Cerema") == "statistique"
    assert famille_de_producteur(par, "Cerema, d'après les observatoires") == "administratif"
    assert famille_de_producteur(par, "Producteur inconnu") is None and famille_de_producteur(par, None) is None


def test_une_entree_sur_plusieurs_communes_compte_une_fois_pour_l_ensemble():
    noms = {"21231": "Dijon", "21166": "Chenôve", "21425": "Montbard", "21001": "Agencourt"}
    epci_de = {"21231": "E1", "21166": "E1", "21425": "E2"}
    # Un immeuble sur Dijon et Chenôve (même intercommunalité), un autre à Montbard sous son ancien code, un hors
    # du département, un sans commune.
    comptes = [("21231;21166", 1), ("21231", 2), ("21999", 1), ("89024", 1), (None, 1)]
    effectifs, par_epci, total = compter_par_territoire(comptes, noms, epci_de, {"21999": "21425"})
    assert effectifs == {"21231": 3, "21166": 1, "21425": 1, "21001": 0}
    assert par_epci == {"E1": 3, "E2": 1} and total == 4
    # Un code lu comme un nombre perd son zéro de tête : il est rétabli.
    assert compter_par_territoire([("1004", 1)], {"01004": "Ambérieu"}, {}, {})[0] == {"01004": 1}


def test_periode_d_un_registre_sans_annee_dans_son_titre():
    verrou = {"S348": {"acquis_le": "2026-11-15T15:54:17Z", "fichiers": [{"titre": "rna_waldec_20261001.zip"}]},
              "S331": {"acquis_le": "2026-11-15T15:54:17Z", "fichiers": [{"titre": "liste-des-immeubles.csv"}]}}
    assert annee_du_fichier("S348", verrou) == "2026"
    assert annee_du_fichier("S331", verrou) == "2026"
    assert annee_du_fichier("S999", verrou) is None


def test_un_marche_sans_titulaire_publie_le_dit():
    m = {"objet": "Travaux", "titulaires": [], "nombre_titulaires": 0, "montant": None, "accord_cadre": False,
         "date": "2025-01-02"}
    assert _marche(m)["detail"] == "notifié le 02/01/2025 · titulaire non publié"


def test_couches_avec_leur_origine(chaine):
    familles = set(yaml.safe_load(lire_texte(CONFIG.racine / "contenus" / "provenances.yaml"))["familles"])
    couches = {c["slug"]: c for c in lire("cartes/couches.json")}
    assert all(c["famille"] in familles | {None} for c in couches.values())
    assert couches["densite-de-population"]["famille"] == "statistique"
    # L'index de « Lire le territoire » porte l'origine de chaque couche, pour les regrouper et les filtrer.
    aplats = [c for d in lire("analyse.json")["dimensions"] for c in d["aplats"]]
    assert aplats and all("famille" in c for c in aplats)
    assert {c["famille"] for c in aplats} >= {"statistique", "administratif"}


def test_valeur_du_departement_en_repere(chaine):
    densite = lire("cartes/couches/densite-de-population.json")
    assert densite["departement"]["v"] > 0 and densite["departement"]["t"]
    # Une part recalculée sur l'ensemble des communes tombe entre la plus petite et la plus grande.
    sol = lire("cartes/couches/part-des-terres-agricoles.json")
    valeurs = [v["v"] for v in sol["valeurs"].values() if "v" in v]
    assert min(valeurs) <= sol["departement"]["v"] <= max(valeurs)


def test_couches_des_registres(chaine):
    associations = lire("cartes/couches/associations-actives-pour-1-000-habitants.json")
    assert associations["famille"] == "administratif" and associations["rapport"]
    # Trois associations actives à Dijon (une dissoute, jamais comptée) ; une à Montbard, au singulier.
    assert associations["valeurs"]["21231"]["o"] == "3 associations actives"
    assert associations["valeurs"]["21425"]["o"] == "1 association active"
    assert associations["epci"]["valeurs"] and associations["departement"]["t"]
    sirene = lire("cartes/couches/etablissements-inscrits-au-repertoire-sirene-pour-1-000-habitants.json")
    # Quatre établissements actifs à Dijon ; à Montbard, l'établissement fermé n'est pas compté.
    assert sirene["valeurs"]["21231"]["o"] == "4 établissements actifs"
    assert sirene["valeurs"]["21425"]["o"] == "1 établissement actif"
    monuments = lire("cartes/couches/immeubles-proteges-au-titre-des-monuments-historiques.json")
    # Un effectif laissé tel quel : pas de taux, le département additionne ses communes.
    assert "rapport" not in monuments
    total = sum(v["v"] for v in monuments["valeurs"].values() if "v" in v)
    assert total > 0 and monuments["departement"]["v"] == total
    # Les trois couches entrent dans les dimensions de « Lire le territoire ».
    slugs = {c["slug"] for d in lire("analyse.json")["dimensions"] for c in d["aplats"]}
    assert {associations["slug"], sirene["slug"], monuments["slug"]} <= slugs


# ------------------------------------------------- répartitions des vues détaillées, en couches


def test_part_d_une_ligne_dans_la_vue_d_un_territoire():
    from proto.publication import part_dans_la_vue

    vue = {"type": "repartition", "lignes": [{"libelle": "Maison", "mesure": 61.5}, {"libelle": "Autres", "mesure": 0}]}
    assert part_dans_la_vue(vue, "Maison") == (61.5, "valeur")
    assert part_dans_la_vue(vue, "Autres") == (0, "zero")
    # Une ligne absente d'une vue publiée n'est pas un zéro.
    assert part_dans_la_vue(vue, "Appartement") == (None, "pas_encore_disponible")
    # Une vue non publiée garde son état, avec sa raison en clair quand elle est courte.
    absente = {"type": "etat", "etat": "non_diffuse_maille", "raison": "Moins de 20 cas : le détail n'est pas publié."}
    assert part_dans_la_vue(absente, "Maison") == (None, "Moins de 20 cas")
    assert part_dans_la_vue({"type": "etat", "etat": "secret", "raison": "…"}, "Maison") == (None, "secret")
    assert part_dans_la_vue(None, "Maison") == (None, "hors_couverture")


def _vue(chemin, theme, ident):
    return next((v for v in lire(chemin).get(theme, []) if v["id"] == ident), None)


CSP = "Population de 15 ans ou plus par catégorie socioprofessionnelle"


def test_repartitions_des_vues_detaillees_en_couches(chaine):
    couches = lire("cartes/couches.json")
    slugs = [c["slug"] for c in couches]
    assert len(slugs) == len(set(slugs)) and len({c["titre"] for c in couches}) == len(couches)
    csp = [c for c in couches if c.get("repartition", {}).get("vue") == "categories_sociales"]
    vue = _vue("themes/communes/21231-dijon.json", "demographie", "categories_sociales")
    # Une couche par ligne, dans l'ordre de la vue.
    assert [c["repartition"]["ligne"] for c in csp] == [x["libelle"] for x in vue["lignes"]]
    cadres = next(c for c in csp if c["repartition"]["ligne"].startswith("Cadres"))
    ligne = next(x for x in vue["lignes"] if x["libelle"].startswith("Cadres"))
    couche = lire(f"cartes/couches/{cadres['slug']}.json")
    assert couche["titre"] == f"{CSP} : cadres et professions intellectuelles supérieures"
    assert couche["unite"] == "% des personnes" and couche["famille"] == "statistique" and couche["theme"] == "Démographie"
    # Les valeurs mêmes des fiches : la commune, et l'intercommunalité ou le département quand leur fiche la publie.
    assert couche["valeurs"]["21231"]["v"] == ligne["mesure"]
    assert couche["valeurs"]["21231"]["o"].startswith(ligne["valeur_texte"] + " personne")
    metropole = next((CONFIG.sorties / "site" / "themes" / "intercommunalites").glob("242100410-*.json"))
    v_epci = _vue(f"themes/intercommunalites/{metropole.name}", "demographie", "categories_sociales")
    if v_epci and v_epci["type"] == "repartition":
        attendu = next(x["mesure"] for x in v_epci["lignes"] if x["libelle"] == ligne["libelle"])
        assert couche["epci"]["valeurs"]["242100410"]["v"] == attendu
    v_dep = _vue("themes/departement.json", "demographie", "categories_sociales")
    if v_dep and v_dep["type"] == "repartition":
        assert couche["departement"]["v"] == next(x["mesure"] for x in v_dep["lignes"] if x["libelle"] == ligne["libelle"])
    else:
        assert "departement" not in couche  # aucune valeur du département devinée
    # Une commune dont la fiche ne publie pas la vue : son état, jamais une part devinée.
    for chemin in sorted((CONFIG.sorties / "site" / "themes" / "communes").glob("*.json")):
        v = _vue(f"themes/communes/{chemin.name}", "demographie", "categories_sociales")
        if v and v["type"] == "etat":
            assert "v" not in couche["valeurs"][chemin.name[:5]] and couche["valeurs"][chemin.name[:5]]["m"]
    # Une ligne déjà cartographiée par un indicateur du registre n'est pas reprise.
    assert not any(c["titre"] == "Structure par âge : 75 ans ou plus" for c in couches)
    assert any(c["titre"] == "Structure par âge : moins de 15 ans" for c in couches)
    assert not any(c["titre"] == "Comment ils vont travailler : voiture, camion" for c in couches)


def test_repartitions_dans_l_index_de_lire_le_territoire(chaine):
    population = next(d for d in lire("analyse.json")["dimensions"] if d["id"] == "population")
    groupes = {g["titre"]: g["couches"] for g in population["repartitions"]}
    assert CSP in groupes and "Structure par âge" in groupes
    assert all(c["ligne"] and c["famille"] for c in groupes[CSP])
    # Hors des aplats : une répartition n'est chargée que si on la choisit.
    assert not {c["slug"] for c in groupes[CSP]} & {c["slug"] for c in population["aplats"]}
