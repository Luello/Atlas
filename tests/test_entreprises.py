"""Répertoire SIRENE et répertoire national des associations : réduction au département, rien de personnel (RG31)."""

import io
import zipfile

import duckdb
import pytest
import requests

from proto import entreprises as e
from proto.acquisition import ErreurAcquisition
from proto.fichiers import chemin_sql


def _parquet(con, chemin, colonnes: dict[str, str], lignes: list[tuple]) -> None:
    valeurs = ", ".join("(" + ", ".join("NULL" if v is None else repr(v) for v in ligne) + ")" for ligne in lignes)
    noms = ", ".join(f'"{k}"' for k in colonnes)
    types = ", ".join(f'CAST(x."{k}" AS {t}) AS "{k}"' for k, t in colonnes.items())
    con.execute(f"COPY (SELECT {types} FROM (VALUES {valeurs}) AS x({noms})) TO {chemin_sql(chemin)} (FORMAT parquet)")


@pytest.fixture
def stocks(tmp_path):
    """Stocks miniatures au format des fichiers parquet de l'INSEE, colonnes personnelles comprises."""
    con = duckdb.connect()
    etab = {"siret": "VARCHAR", "siren": "VARCHAR", "codeCommuneEtablissement": "VARCHAR",
            "statutDiffusionEtablissement": "VARCHAR", "etatAdministratifEtablissement": "VARCHAR",
            "dateCreationEtablissement": "DATE", "dateDebut": "DATE", "etablissementSiege": "BOOLEAN",
            "activitePrincipaleEtablissement": "VARCHAR", "nomenclatureActivitePrincipaleEtablissement": "VARCHAR",
            "caractereEmployeurEtablissement": "VARCHAR", "trancheEffectifsEtablissement": "VARCHAR",
            "anneeEffectifsEtablissement": "BIGINT", "enseigne1Etablissement": "VARCHAR",
            "denominationUsuelleEtablissement": "VARCHAR", "coordonneeLambertAbscisseEtablissement": "VARCHAR",
            "coordonneeLambertOrdonneeEtablissement": "VARCHAR"}
    _parquet(con, tmp_path / "etab.parquet", etab, [
        ("11111111100011", "111111111", "21231", "O", "A", "2020-01-01", "2020-01-01", True, "49.31Z", "NAFRev2", "O",
         "11", 2024, "BUS DE LA VILLE", None, "850000.5", "6700000"),
        ("22222222200012", "222222222", "21425", "O", "A", "2021-01-01", "2021-01-01", True, "56.10A", "NAFRev2", "O",
         "01", 2024, "CHEZ JEANNE DUPONT", "JEANNE DUPONT TRAITEUR", "851234", "6701234"),
        ("33333333300013", "333333333", "21231", "P", "A", "2022-01-01", "2022-01-01", True, "62.01Z", "NAFRev2", "N",
         "NN", None, "ENSEIGNE CACHEE", None, "852345", "6702345"),
        ("44444444400014", "444444444", "75056", "O", "A", "2022-01-01", "2022-01-01", True, "49.31Z", "NAFRev2", "O",
         "11", 2024, "HORS DEPARTEMENT", None, None, None),
    ])
    ul = {"siren": "VARCHAR", "statutDiffusionUniteLegale": "VARCHAR", "etatAdministratifUniteLegale": "VARCHAR",
          "categorieJuridiqueUniteLegale": "BIGINT", "denominationUniteLegale": "VARCHAR", "sigleUniteLegale": "VARCHAR",
          "economieSocialeSolidaireUniteLegale": "VARCHAR", "identifiantAssociationUniteLegale": "VARCHAR",
          "categorieEntreprise": "VARCHAR", "caractereEmployeurUniteLegale": "VARCHAR",
          "activitePrincipaleUniteLegale": "VARCHAR", "nomUniteLegale": "VARCHAR", "prenom1UniteLegale": "VARCHAR",
          "sexeUniteLegale": "VARCHAR", "pseudonymeUniteLegale": "VARCHAR"}
    _parquet(con, tmp_path / "ul.parquet", ul, [
        ("111111111", "O", "A", 5710, "TRANSPORTS EXEMPLE", "TE", "N", None, "PME", "O", "49.31Z", None, None, None,
         None),
        ("222222222", "O", "A", 1000, "JEANNE DUPONT TRAITEUR", None, None, None, "PME", "O", "56.10A", "DUPONT",
         "JEANNE", "F", "LA CUISINIERE"),
        ("333333333", "P", "A", 5499, "SOCIETE NON DIFFUSIBLE", "SND", None, None, None, "N", "62.01Z", None, None,
         None, None),
        ("444444444", "O", "A", 5710, "SOCIETE DE PARIS", None, None, None, None, "O", "49.31Z", None, None, None,
         None),
        ("555555555", "O", "A", 5710, "SANS ETABLISSEMENT ICI", None, None, None, None, "O", "49.31Z", None, None,
         None, None),
    ])
    return con, tmp_path / "etab.parquet", tmp_path / "ul.parquet"


def test_sirene_reduit_au_departement_sans_rien_de_personnel(stocks):
    con, etab, ul = stocks
    sortie = e.extraire_sirene(con, etab, ul, "21")
    etabs = {r[0]: dict(zip(e.ETABLISSEMENT.values(), r, strict=True)) for r in sortie["etablissements"]}
    unites = {r[0]: dict(zip(e.UNITE_LEGALE.values(), r, strict=True)) for r in sortie["unites_legales"]}
    assert set(etabs) == {"11111111100011", "22222222200012", "33333333300013"}  # Paris écarté
    assert set(unites) == {"111111111", "222222222", "333333333"}  # unité sans établissement ici écartée
    # Personne morale diffusible : nommée, catégorie sur quatre chiffres, dates au format ISO.
    assert unites["111111111"]["denomination"] == "TRANSPORTS EXEMPLE" and unites["111111111"]["sigle"] == "TE"
    assert unites["111111111"]["categorie_juridique"] == "5710"
    assert etabs["11111111100011"]["enseigne"] == "BUS DE LA VILLE"
    assert etabs["11111111100011"]["date_creation"] == "2020-01-01" and etabs["11111111100011"]["siege"] == "O"
    assert etabs["11111111100011"]["annee_effectifs"] == "2024"
    # Position d'un établissement de personne morale : gardée (géocodage, décision de T du 18 novembre).
    assert (etabs["11111111100011"]["x_lambert"], etabs["11111111100011"]["y_lambert"]) == ("850000.5", "6700000")
    # Entrepreneur individuel : ni dénomination, ni enseigne, ni dénomination usuelle.
    assert unites["222222222"]["denomination"] == "" and unites["222222222"]["categorie_juridique"] == "1000"
    assert etabs["22222222200012"]["enseigne"] == "" and etabs["22222222200012"]["denomination_usuelle"] == ""
    # Diffusion partielle : rien de nommé.
    assert unites["333333333"]["denomination"] == "" and etabs["33333333300013"]["enseigne"] == ""
    # Ni la position d'un entrepreneur individuel (souvent son domicile), ni celle d'une unité non diffusible.
    assert etabs["22222222200012"]["x_lambert"] == "" and etabs["33333333300013"]["y_lambert"] == ""
    texte = repr(sortie)
    for interdit in ("DUPONT", "JEANNE", "CUISINIERE", "NON DIFFUSIBLE", "CACHEE", "851234", "6701234", "852345"):
        assert interdit not in texte, interdit


def test_sirene_ne_lit_aucune_colonne_personnelle():
    lues = set(e.ETABLISSEMENT) | set(e.UNITE_LEGALE)
    assert not lues & e.PERSONNELLES
    # Les coordonnées ne sont lues que masquées : gardées pour une personne morale diffusée en entier, et elle seule.
    coordonnees = {v for k, v in e.ETABLISSEMENT.items() if "coordonnee" in k.lower()}
    assert coordonnees == {"x_lambert", "y_lambert"} and coordonnees <= set(e.MASQUEES)


ENTETE_WALDEC = ("id;id_ex;siret;rup_mi;gestion;date_creat;date_decla;date_publi;date_disso;nature;groupement;titre;"
                 "titre_court;objet;objet_social1;objet_social2;adrs_complement;adrs_numvoie;adrs_repetition;"
                 "adrs_typevoie;adrs_libvoie;adrs_distrib;adrs_codeinsee;adrs_codepostal;adrs_libcommune;"
                 "adrg_declarant;adrg_complemid;adrg_complemgeo;adrg_libvoie;adrg_distrib;adrg_codepostal;"
                 "adrg_achemine;adrg_pays;dir_civilite;siteweb;publiweb;observation;position;maj_time")


def _ligne(ident, codeinsee, titre, disso="0001-01-01", position="A", declarant="", objet="") -> str:
    valeurs = [ident, "", "", "", "211P", "2001-02-03", "2020-01-01", "2001-03-01", disso, "D", "S", titre, "", objet,
               "006000", "", "", "1", "", "RUE", "DU PONT", "", codeinsee, "21000", "DIJON", declarant, "", "",
               "", "", "", "", "", "PM", "", "", "observation libre", position, "2024-01-01 10:00:00"]
    return ";".join(f'"{v}"' for v in valeurs)


def test_rna_garde_le_departement_et_des_colonnes_sures():
    texte = "\n".join([
        ENTETE_WALDEC,
        _ligne("W211000001", "21231", "COMITE   DES\nFETES", declarant="MONSIEUR JEAN MARTIN", objet="Réunir les amis"),
        _ligne("W211000002", "21425", "CLUB DISSOUS", disso="2019-06-01", position="D"),
        _ligne("W211000003", "71270", "SIEGE HORS DEPARTEMENT"),
        _ligne("W211000004", "", "SANS COMMUNE"),
    ])
    lignes = e.extraire_rna(texte, "21")
    par_id = {r[0]: dict(zip(e.ASSOCIATION.values(), r, strict=True)) for r in lignes}
    assert set(par_id) == {"W211000001", "W211000002"}
    assert par_id["W211000001"]["titre"] == "COMITE DES FETES"  # espaces et retours normalisés
    assert par_id["W211000001"]["date_dissolution"] == ""  # « 0001-01-01 » : pas de dissolution
    assert par_id["W211000002"]["date_dissolution"] == "2019-06-01" and par_id["W211000002"]["position"] == "D"
    texte_sortie = repr(lignes)
    for interdit in ("MARTIN", "Réunir", "observation libre", "PM", "DU PONT"):
        assert interdit not in texte_sortie, interdit


class _Reponse:
    def __init__(self, statut: int, contenu: bytes = b"", total: int = 0, debut: int = 0):
        self.status_code, self.content = statut, contenu
        self.headers = {"content-range": f"bytes {debut}-{debut + len(contenu) - 1}/{total}"} if statut == 206 else {}


class _Session:
    """Serveur qui répond « 503 » une fois sur deux, comme celui du RNA le 16 novembre."""

    def __init__(self, donnees: bytes):
        self.donnees, self.appels = donnees, 0

    def get(self, url, timeout=None, headers=None):
        self.appels += 1
        if self.appels % 2:
            return _Reponse(503)
        debut, fin = (int(x) for x in headers["Range"].removeprefix("bytes=").split("-"))
        return _Reponse(206, self.donnees[debut:fin + 1], len(self.donnees), debut)


def test_archive_distante_reprend_apres_une_erreur_passagere():
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w") as z:
        z.writestr("rna_waldec_20261001_dpt_21.csv", "id;titre\n1;A\n")
        z.writestr("rna_waldec_20261001_dpt_75.csv", "x" * 5000)
    session = _Session(tampon.getvalue())
    archive = e.ArchiveDistante(session, "https://exemple.invalid/rna.zip", pause=0)
    with zipfile.ZipFile(io.BufferedReader(archive, 1 << 12)) as z:
        assert z.read("rna_waldec_20261001_dpt_21.csv") == b"id;titre\n1;A\n"
    assert session.appels > 2


def test_archive_distante_echoue_en_clair_si_le_serveur_ne_repond_jamais():
    class Muette:
        def get(self, url, timeout=None, headers=None):
            raise requests.ConnectionError("injoignable")

    with pytest.raises(ErreurAcquisition, match="octets 0 à 1023"):
        e.ArchiveDistante(Muette(), "https://exemple.invalid/rna.zip", pause=0)
