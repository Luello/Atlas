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
