"""Marchés publics (lot « Ce qui finance ») : acheteurs publics du département, lecture du fichier consolidé des
données essentielles de la commande publique, un marché par ligne, titulaires sans rien de personnel, puis l'état des
lieux."""

import csv
import json

import duckdb

from proto import marches
from proto.config import CONFIG
from proto.etat_des_lieux import categorie_cpv
from proto.fichiers import chemin_sql


def test_acheteurs_publics_du_departement(tmp_path):
    ul, etab = tmp_path / "unites_legales.csv", tmp_path / "etablissements.csv"
    with open(ul, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([
            ["siren", "categorie_juridique"], ["212102313", "7210"], ["300000004", "4140"], ["300000001", "5710"],
            ["300000002", "1000"], ["222100018", "7220"], ["12345", "7210"], ["180089013", "7389"]])
    # Le CNRS n'a ici qu'un établissement secondaire : ce n'est pas un acheteur du département.
    with open(etab, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([
            ["siret", "siren", "siege"], ["21210231300011", "212102313", "O"], ["30000000400014", "300000004", "O"],
            ["30000000100011", "300000001", "O"], ["22210001800019", "222100018", "O"], ["12345", "12345", "O"],
            ["18008901300099", "180089013", "N"]])
    assert marches.acheteurs_publics(ul, etab) == ["212102313", "222100018", "300000004"]


def _parquet_decp(chemin):
    """Fichier consolidé réduit : un marché à deux titulaires (deux lignes), modifié par un avenant (ligne écartée),
    un marché d'un autre acheteur, et le nom de titulaire du fichier, jamais lu."""
    con = duckdb.connect()
    con.execute(f"""COPY (SELECT * FROM (VALUES
        ('21210231300011M1452', 'M1', '21210231300011', 'Marché', 'Accord-cadre', 'Voirie', '45233140-2',
         'Appel d''offres ouvert', 85000.0, DATE '2025-03-01', 24, 'Unitaire', 3, '21000', 'Code postal', NULL,
         'plateforme', '30000000200012', 'SIRET', 'DUPONT Jeanne', 0),
        ('21210231300011M1452', 'M1', '21210231300011', 'Marché', 'Accord-cadre', 'Voirie', '45233140-2',
         'Appel d''offres ouvert', 85000.0, DATE '2025-03-01', 24, 'Unitaire', 3, '21000', 'Code postal', NULL,
         'plateforme', 'BE0123456789', 'TVA', 'SOCIETE BELGE', 0),
        ('21210231300011M1452', 'M1', '21210231300011', 'Marché', 'Accord-cadre', 'Voirie', '45233140-2',
         'Appel d''offres ouvert', 99000.0, DATE '2025-09-01', 30, 'Unitaire', 3, '21000', 'Code postal', NULL,
         'plateforme', '30000000200012', 'SIRET', 'DUPONT Jeanne', 1),
        ('99999999900011X301', 'X', '99999999900011', 'Marché', NULL, 'Hors sujet', '30213100-6',
         'Procédure adaptée', 1.0, DATE '2024-01-01', 1, NULL, NULL, NULL, NULL, NULL, 'plateforme',
         '30000000100011', 'SIRET', 'X', 0))
        AS t(uid, id, acheteur_id, nature, techniques, objet, "codeCPV", procedure, montant, "dateNotification",
             "dureeMois", "formePrix", "offresRecues", "lieuExecution_code", "lieuExecution_typeCode", "idAccordCadre",
             "sourceDataset", titulaire_id, "titulaire_typeIdentifiant", titulaire_nom, modification_id))
        TO {chemin_sql(chemin)} (FORMAT parquet)""")


def test_un_marche_par_ligne_a_l_attribution(tmp_path):
    _parquet_decp(tmp_path / "decp.parquet")
    lues = marches.extraire_marches(duckdb.connect(), tmp_path / "decp.parquet", ["212102313"])
    # L'avenant (modification 1) et l'autre acheteur sont écartés ; le nom de titulaire du fichier n'est pas lu.
    assert len(lues) == 2 and "DUPONT" not in json.dumps(lues, default=str)
    lignes = marches.regrouper(lues)
    i = {c: k for k, c in enumerate(marches.COLONNES)}
    assert len(lignes) == 1
    m = lignes[0]
    assert (m[i["montant"]], m[i["date_notification"]], m[i["duree_mois"]], m[i["technique"]]) == (
        "85000", "2025-03-01", "24", "Accord-cadre")
    assert (m[i["titulaires"]], m[i["titulaire_1"]], m[i["type_titulaire_1"]], m[i["titulaire_2"]],
            m[i["type_titulaire_2"]], m[i["titulaire_3"]]) == ("2", "30000000200012", "SIRET", "BE0123456789", "TVA", "")
    assert marches.sirens_titulaires(lignes) == ["300000002"]
    # Un SIRET lu comme nombre retrouve ses 14 chiffres ; un montant décimal est gardé au centime.
    x = marches.regrouper([{"uid": "u", "acheteur_id": 5600000000048, "montant": 121621.9,
                            "titulaire_id": 5600000000048, "titulaire_typeIdentifiant": "siret"}])[0]
    assert (x[i["acheteur_siret"]], x[i["titulaire_1"]], x[i["type_titulaire_1"]], x[i["montant"]]) == (
        "05600000000048", "05600000000048", "SIRET", "121621.90")


def test_titulaires_sans_rien_de_personnel(tmp_path):
    parquet = tmp_path / "StockUniteLegale.parquet"
    con = duckdb.connect()
    con.execute(f"""COPY (SELECT * FROM (VALUES
        ('300000001', 'O', 'A', 5710, 'TRANSPORTS EXEMPLE', 'TE', 'ETI', NULL, NULL),
        ('300000002', 'O', 'A', 1000, NULL, NULL, 'PME', 'DUPONT', 'Jeanne'),
        ('300000006', 'P', 'A', 5499, 'SARL DISCRETE', NULL, 'PME', NULL, NULL),
        ('999999999', 'O', 'A', 5710, 'HORS SUJET', NULL, 'GE', NULL, NULL))
        AS t(siren, "statutDiffusionUniteLegale", "etatAdministratifUniteLegale", "categorieJuridiqueUniteLegale",
             "denominationUniteLegale", "sigleUniteLegale", "categorieEntreprise", "nomUniteLegale",
             "prenom1UniteLegale")) TO {chemin_sql(parquet)} (FORMAT parquet)""")
    lignes = marches.extraire_titulaires(con, parquet, ["300000001", "300000002", "300000006"])
    assert lignes == [["300000001", "O", "A", "5710", "TRANSPORTS EXEMPLE", "TE", "ETI"],
                      ["300000002", "O", "A", "1000", "", "", "PME"],
                      ["300000006", "P", "A", "5499", "", "", "PME"]]
    assert "DUPONT" not in json.dumps(lignes) and "Jeanne" not in json.dumps(lignes)


def test_categorie_par_division_cpv():
    assert [categorie_cpv(c) for c in ("45233140-2", "30213100-6", "48000000-8", "60112000-6", "", None)] == [
        "travaux", "fournitures", "fournitures", "services", None, None]


def _commune(nom):
    return json.loads((CONFIG.sorties / "site" / "communes" / nom).read_text(encoding="utf-8"))


def _finances(fiche):
    return next(s for s in fiche["etat_des_lieux"] if s["id"] == "finances")["lignes"]


def test_marches_dans_l_etat_des_lieux(chaine):
    dijon = next(p for p in (CONFIG.sorties / "site" / "communes").glob("21231-*.json"))
    lignes = [x for x in _finances(_commune(dijon.name)) if x["source"] == "S352"]
    assert len(lignes) == 1
    m = lignes[0]
    assert m["texte"].startswith("3 marchés publics notifiés par la commune, de 2023 à 2025 : 1 de travaux, "
                                 "1 de services, 1 de fournitures (d'après le code CPV).")
    # L'entrepreneur individuel a lui aussi son établissement à Dijon : deux marchés sur trois.
    assert "Pour 2 d'entre eux, un titulaire au moins a son établissement dans le département." in m["texte"]
    assert m["periode"] == "2023-2025"
    # Les derniers notifiés d'abord ; l'entrepreneur individuel n'est jamais nommé ; un accord-cadre déclare un maximum.
    assert [x["nom"] for x in m["liste"]] == ["Réfection de la voirie rue Exemple", "Exploitation du réseau de bus",
                                             "Ordinateurs portables"]
    assert m["liste"][0]["detail"] == "notifié le 01/03/2025 · titulaire : un entrepreneur individuel · 85 000 €"
    assert m["liste"][0].get("lien") is None
    assert m["liste"][1]["detail"].endswith("titulaire : TRANSPORTS URBAINS EXEMPLE · 1 500 000 € au plus "
                                            "(accord-cadre)")
    assert m["liste"][1]["lien"].endswith("/300000001")
    assert "une entreprise sans numéro SIRET" in m["liste"][2]["detail"]
    assert "accord-cadre est un maximum" in m["note"]
    montbard = next(p for p in (CONFIG.sorties / "site" / "communes").glob("21425-*.json"))
    assert [x["texte"] for x in _finances(_commune(montbard.name)) if x["source"] == "S352"] == [
        "Aucun marché de la commune dans les données essentielles de la commande publique."]


def test_marches_d_une_intercommunalite(chaine):
    chemin = next((CONFIG.sorties / "site" / "intercommunalites").glob("242100410-*.json"))
    epci = json.loads(chemin.read_text(encoding="utf-8"))
    m = next(x for x in _finances(epci) if x["source"] == "S352")
    assert m["texte"].startswith("1 marché public notifié par l'intercommunalité, en 2024 : 1 de travaux")
    # Quatre titulaires, trois décrits : tous comptés.
    assert m["liste"][0]["detail"] == ("notifié le 15/06/2024 · titulaire : BTP NATIONAL EXEMPLE (BNE) et "
                                       "3 cotitulaires · 3 200 000 €")
