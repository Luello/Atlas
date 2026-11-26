"""Établissements et associations du département : qui met en œuvre une politique (demande de T du 16 novembre).

Deux registres nationaux, lus à l'acquisition et réduits au département, comme BANATIC et la HATVP
(`proto/gouvernance.py`) : le fichier national n'est jamais gardé, seules des tables triées, sans horodatage, entrent
au verrou.

- Répertoire SIRENE (INSEE) : établissements dont la commune est dans le département, actifs ou fermés, joints à leur
  unité légale (catégorie juridique, dénomination), avec les nomenclatures de l'INSEE (catégories juridiques,
  activités). Les deux fichiers nationaux (plusieurs Go) sont lus à distance, colonne par colonne, sans être
  téléchargés en entier.
- Répertoire national des associations (ministère de l'Intérieur), extraction « Waldec » : associations dont le siège
  est dans le département. L'archive nationale (400 Mo) est lue à distance : seul le fichier du département est tiré.

Rien de personnel n'est lu (RG31). Côté SIRENE : jamais le nom, les prénoms, le sexe ou le pseudonyme d'une personne
physique ; l'enseigne, la dénomination et la position (coordonnées Lambert-93 publiées par l'INSEE) d'un entrepreneur
individuel, ou d'une unité dont la diffusion est restreinte, sont laissées vides : elles portent souvent le nom de la
personne, ou l'adresse de son domicile. La position des établissements des personnes morales est gardée pour la carte
tactique (décision de T du 18 novembre : géocodage des sièges et des établissements). Côté RNA :
ni l'objet rédigé (texte libre), ni l'adresse de gestion, ni le déclarant, ni la civilité du dirigeant, ni les
observations.

Les tranches d'effectifs sont gardées telles quelles mais pas affichées : leurs libellés ne sont pas publiés dans la
documentation de l'INSEE consultée (le caractère employeur l'est : O = oui, N = non, vide = sans objet).
"""

from __future__ import annotations

import csv
import io
import re
import zipfile
from pathlib import Path

import requests

from .config import CONFIG
from .gouvernance import _ecrire

DATAGOUV = "https://www.data.gouv.fr/api/1"
JEU_SIRENE = "5b7ffc618b4c4169d30727e0"
JEU_RNA = "58e53811c751df03df38f42d"
# Nomenclatures de l'INSEE : catégories juridiques (niveau III) et intitulés de la NAF rév. 2.
CATEGORIES_JURIDIQUES = "https://www.insee.fr/fr/statistiques/fichier/2028129/cj_septembre_2022.xls"
ACTIVITES = "https://www.insee.fr/fr/statistiques/fichier/2120875/int_courts_naf_rev_2.xls"
TITRE_ETABLISSEMENTS = re.compile(r"Fichier StockEtablissement - .*\(format parquet\)")
TITRE_UNITES_LEGALES = re.compile(r"Fichier StockUniteLegale - .*\(format parquet\)")
TITRE_RNA = re.compile(r"^rna_waldec_(\d{8})\.zip$")
ENTREPRENEUR_INDIVIDUEL = "1000"

# Colonnes lues, et elles seules (nom dans le fichier → nom gardé).
ETABLISSEMENT = {
    "siret": "siret", "siren": "siren", "codeCommuneEtablissement": "code_commune",
    "statutDiffusionEtablissement": "diffusion", "etatAdministratifEtablissement": "etat",
    "dateCreationEtablissement": "date_creation", "dateDebut": "date_debut", "etablissementSiege": "siege",
    "activitePrincipaleEtablissement": "activite", "nomenclatureActivitePrincipaleEtablissement": "nomenclature",
    "caractereEmployeurEtablissement": "employeur", "trancheEffectifsEtablissement": "tranche_effectifs",
    "anneeEffectifsEtablissement": "annee_effectifs", "enseigne1Etablissement": "enseigne",
    "denominationUsuelleEtablissement": "denomination_usuelle",
    "coordonneeLambertAbscisseEtablissement": "x_lambert", "coordonneeLambertOrdonneeEtablissement": "y_lambert",
}
# Colonnes d'un établissement gardées seulement pour une personne morale diffusée en entier (voir plus haut).
MASQUEES = ("enseigne", "denomination_usuelle", "x_lambert", "y_lambert")
UNITE_LEGALE = {
    "siren": "siren", "statutDiffusionUniteLegale": "diffusion_ul", "etatAdministratifUniteLegale": "etat_ul",
    "categorieJuridiqueUniteLegale": "categorie_juridique", "denominationUniteLegale": "denomination",
    "sigleUniteLegale": "sigle", "economieSocialeSolidaireUniteLegale": "ess",
    "identifiantAssociationUniteLegale": "identifiant_association", "categorieEntreprise": "categorie_entreprise",
    "caractereEmployeurUniteLegale": "employeur_ul", "activitePrincipaleUniteLegale": "activite_ul",
}
# Colonnes d'une personne physique, jamais lues (vérifié par les tests).
PERSONNELLES = {"nomUniteLegale", "nomUsageUniteLegale", "prenom1UniteLegale", "prenom2UniteLegale",
                "prenom3UniteLegale", "prenom4UniteLegale", "prenomUsuelUniteLegale", "pseudonymeUniteLegale",
                "sexeUniteLegale"}
# Colonnes gardées du fichier Waldec (nom dans le fichier → nom gardé).
ASSOCIATION = {"id": "identifiant", "siret": "siret", "rup_mi": "utilite_publique", "date_creat": "date_creation",
               "date_decla": "date_declaration", "date_disso": "date_dissolution", "nature": "nature",
               "groupement": "groupement", "titre": "titre", "objet_social1": "objet_social1",
               "objet_social2": "objet_social2", "adrs_codeinsee": "code_commune", "position": "position"}
SANS_DATE = "0001-01-01"  # valeur du RNA pour une date absente (pas de dissolution)


def _texte(v) -> str:
    return "" if v is None else " ".join(str(v).split())


# --------------------------------------------------------------------------- SIRENE


def _source(x: str | Path) -> str:
    """Fichier parquet placé dans une requête : adresse distante, ou chemin local (tests)."""
    from .fichiers import chemin_sql

    return "'" + x.replace("'", "''") + "'" if isinstance(x, str) and x.startswith("http") else chemin_sql(x)


def extraire_sirene(con, etablissements: str | Path, unites_legales: str | Path,
                    departement: str) -> dict[str, list[list]]:
    """Établissements dont la commune est dans le département (actifs ou fermés) et leurs unités légales, réduits aux
    colonnes de `ETABLISSEMENT` et `UNITE_LEGALE`. Le nom d'usage d'un entrepreneur individuel, ou d'une unité à
    diffusion restreinte, n'est pas gardé."""
    e_cols = ", ".join(f'CAST("{k}" AS VARCHAR) AS {v}' for k, v in ETABLISSEMENT.items()
                       if v != "siege" and v not in MASQUEES)
    bruts = ", ".join(f'CAST("{k}" AS VARCHAR) AS {v}_brute' for k, v in ETABLISSEMENT.items() if v in MASQUEES)
    # La catégorie juridique est un entier dans le fichier parquet : remise sur quatre chiffres, comme la nomenclature.
    u_cols = ", ".join(f'lpad(CAST("{k}" AS VARCHAR), 4, \'0\') AS {v}' if v == "categorie_juridique"
                       else f'CAST("{k}" AS VARCHAR) AS {v}' for k, v in UNITE_LEGALE.items()
                       if v not in ("denomination", "sigle"))
    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE sirene_et AS
        SELECT {e_cols}, CASE WHEN "etablissementSiege" THEN 'O' ELSE 'N' END AS siege, {bruts}
        FROM read_parquet({_source(etablissements)})
        WHERE "codeCommuneEtablissement" LIKE '{departement}%'""")
    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE sirene_ul AS
        SELECT {u_cols}, "denominationUniteLegale" AS denomination_brute, "sigleUniteLegale" AS sigle_brut
        FROM read_parquet({_source(unites_legales)})
        WHERE CAST("siren" AS VARCHAR) IN (SELECT siren FROM sirene_et)""")
    # Nommer seulement une personne morale dont la diffusion est entière (catégorie 1000 : entrepreneur individuel).
    nommable_ul = (f"(u.diffusion_ul = 'O' AND u.categorie_juridique IS NOT NULL "
                   f"AND u.categorie_juridique <> '{ENTREPRENEUR_INDIVIDUEL}')")
    unites = con.execute(f"""
        SELECT {", ".join(f"u.{v}" if v not in ("denomination", "sigle") else
                          f"CASE WHEN {nommable_ul} THEN u.{v}_brut{'e' if v == 'denomination' else ''} END"
                          for v in UNITE_LEGALE.values())}
        FROM sirene_ul u""").fetchall()
    etablissements_ = con.execute(f"""
        SELECT {", ".join(f"e.{v}" if v not in MASQUEES else
                          f"CASE WHEN {nommable_ul} AND e.diffusion = 'O' THEN e.{v}_brute END"
                          for v in ETABLISSEMENT.values())}
        FROM sirene_et e LEFT JOIN sirene_ul u USING (siren)""").fetchall()
    con.execute("DROP TABLE sirene_ul")
    con.execute("DROP TABLE sirene_et")
    return {"etablissements": [[_texte(v) for v in r] for r in etablissements_],
            "unites_legales": [[_texte(v) for v in r] for r in unites]}


def categories_juridiques(contenu: bytes) -> list[list[str]]:
    """Classeur de l'INSEE (feuille « Niveau III ») → [code, libellé]."""
    import xlrd

    feuille = xlrd.open_workbook(file_contents=contenu).sheet_by_name("Niveau III")
    lignes = [[_texte(v) for v in feuille.row_values(i)[:2]] for i in range(feuille.nrows)]
    debut = next(i for i, r in enumerate(lignes) if r == ["Code", "Libellé"]) + 1
    return [r for r in lignes[debut:] if re.fullmatch(r"\d{4}", r[0]) and r[1]]


def activites(contenu: bytes) -> list[list[str]]:
    """Intitulés de la NAF rév. 2 (sections, divisions, groupes, classes, sous-classes) → [code, libellé, niveau]."""
    import xlrd

    feuille = xlrd.open_workbook(file_contents=contenu).sheet_by_index(0)
    sortie = []
    for i in range(1, feuille.nrows):
        code, libelle = (_texte(v) for v in feuille.row_values(i)[1:3])
        if not code or not libelle:
            continue
        if code.startswith("SECTION "):
            sortie.append([code.removeprefix("SECTION "), libelle, "section"])
        elif re.fullmatch(r"\d{2}", code):
            sortie.append([code, libelle, "division"])
        elif re.fullmatch(r"\d{2}\.\d", code):
            sortie.append([code, libelle, "groupe"])
        elif re.fullmatch(r"\d{2}\.\d{2}", code):
            sortie.append([code, libelle, "classe"])
        elif re.fullmatch(r"\d{2}\.\d{2}[A-Z]", code):
            sortie.append([code, libelle, "sous-classe"])
    return sortie


def _ressource(meta: dict, motif: re.Pattern) -> dict:
    trouvees = [r for r in meta["resources"] if motif.search(r["title"].strip())]
    if len(trouvees) != 1:
        from .acquisition import ErreurAcquisition

        raise ErreurAcquisition(f"{len(trouvees)} ressource(s) « {motif.pattern} » dans le jeu {meta.get('id')} "
                                "(une seule attendue) : vérifier les titres sur data.gouv.fr.")
    return trouvees[0]


def acquerir_sirene(c: dict, session: requests.Session):
    """Stocks du mois (établissements, unités légales) lus à distance et réduits au département ; nomenclatures."""
    import duckdb

    from .acquisition import Fichier, _get, sha256

    dossier = CONFIG.brutes / c["id"]
    departement = c["acquisition"]["departement"]
    meta = _get(session, f"{DATAGOUV}/datasets/{JEU_SIRENE}/").json()
    etab, ul = _ressource(meta, TITRE_ETABLISSEMENTS), _ressource(meta, TITRE_UNITES_LEGALES)
    con = duckdb.connect()
    con.execute("INSTALL httpfs")
    con.execute("LOAD httpfs")
    tables = extraire_sirene(con, etab["url"], ul["url"], departement)
    con.close()
    tables["categories_juridiques"] = categories_juridiques(_get(session, CATEGORIES_JURIDIQUES).content)
    tables["activites"] = activites(_get(session, ACTIVITES).content)
    entetes = {"etablissements": list(ETABLISSEMENT.values()), "unites_legales": list(UNITE_LEGALE.values()),
               "categories_juridiques": ["code_categorie", "libelle_categorie"],
               "activites": ["code_activite", "libelle_activite", "niveau_activite"]}
    adresses = {"etablissements": etab["url"], "unites_legales": ul["url"],
                "categories_juridiques": CATEGORIES_JURIDIQUES, "activites": ACTIVITES}
    titres = {"etablissements": etab["title"], "unites_legales": ul["title"]}
    fichiers = []
    for nom, lignes in tables.items():
        chemin = dossier / f"{nom}.csv"
        _ecrire(chemin, entetes[nom], lignes)
        fichiers.append(Fichier(c["id"], chemin, adresses[nom], sha256(chemin), chemin.stat().st_size,
                                f"{titres.get(nom, nom)} : {len(lignes)} lignes"))
    return fichiers


# --------------------------------------------------------------------------- RNA


ESSAIS_PARTIELS = 12  # le serveur du RNA répond « 503 » à une requête sur deux environ (constaté le 16 novembre)


class ArchiveDistante(io.RawIOBase):
    """Archive lue par requêtes partielles (« Range ») : seul le fichier du département est téléchargé. Chaque morceau
    est redemandé tant que le serveur répond une erreur passagère ; un morceau incomplet n'est jamais accepté."""

    def __init__(self, session: requests.Session, url: str, pause: float = 2.0):
        self.session, self.url, self.pos, self.pause = session, url, 0, pause
        r = self._partie(0, 1023)
        self.taille = int(re.search(r"/(\d+)$", r.headers["content-range"]).group(1))

    def _partie(self, debut: int, fin: int) -> requests.Response:
        import time

        from .acquisition import ErreurAcquisition

        derniere = None
        for essai in range(ESSAIS_PARTIELS):
            try:
                r = self.session.get(self.url, timeout=120, headers={"Range": f"bytes={debut}-{fin}",
                                                                      "Accept-Encoding": "identity"})
                if r.status_code == 206 and re.search(r"/(\d+)$", r.headers.get("content-range", "")) \
                        and len(r.content) == fin - debut + 1:
                    return r
                derniere = f"statut {r.status_code}, {len(r.content)} octets"
                if r.status_code < 500 and r.status_code != 429 and r.status_code != 206:
                    break  # erreur définitive : inutile d'insister
            except requests.RequestException as e:
                derniere = str(e)
            time.sleep(min(self.pause * (essai + 1), 10))
        raise ErreurAcquisition(f"{self.url} : octets {debut} à {fin} non reçus ({derniere}) ; le serveur doit "
                                "servir des lectures partielles.")

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, decalage: int, origine: int = 0) -> int:
        self.pos = {0: 0, 1: self.pos, 2: self.taille}[origine] + decalage
        return self.pos

    def readinto(self, b) -> int:
        if self.pos >= self.taille:
            return 0
        fin = min(self.pos + len(b), self.taille) - 1
        r = self._partie(self.pos, fin)
        n = len(r.content)
        b[:n] = r.content
        self.pos += n
        return n


def extraire_rna(texte: str, departement: str) -> list[list[str]]:
    """Fichier Waldec d'un département → associations dont le siège est dans le département, colonnes de
    `ASSOCIATION` seulement (titre aux espaces normalisés ; date absente « 0001-01-01 » laissée vide)."""
    sortie = []
    for r in csv.DictReader(io.StringIO(texte), delimiter=";"):
        code = (r.get("adrs_codeinsee") or "").strip()
        if not (code.startswith(departement) and len(code) == 5):
            continue
        ligne = [_texte(r.get(k)) for k in ASSOCIATION]
        sortie.append(["" if v == SANS_DATE else v for v in ligne])
    return sortie


def acquerir_rna(c: dict, session: requests.Session):
    """Dernière extraction Waldec du répertoire : fichier du département seulement, lu dans l'archive à distance."""
    from .acquisition import ErreurAcquisition, Fichier, _get, sha256

    dossier = CONFIG.brutes / c["id"]
    departement = c["acquisition"]["departement"]
    meta = _get(session, f"{DATAGOUV}/datasets/{JEU_RNA}/").json()
    dates = sorted((m.group(1), r["url"]) for r in meta["resources"] if (m := TITRE_RNA.match(r["title"].strip())))
    if not dates:
        raise ErreurAcquisition(f"Aucune extraction « rna_waldec_AAAAMMJJ.zip » dans le jeu {JEU_RNA}.")
    date, url = dates[-1]
    membre = f"rna_waldec_{date}_dpt_{departement}.csv"
    with zipfile.ZipFile(io.BufferedReader(ArchiveDistante(session, url), 1 << 20)) as z:
        noms = [n for n in z.namelist() if Path(n).name == membre]
        if len(noms) != 1:
            raise ErreurAcquisition(f"{url} : pas de fichier {membre} dans l'archive.")
        texte = z.read(noms[0]).decode("utf-8-sig")
    lignes = extraire_rna(texte, departement)
    chemin = dossier / "associations.csv"
    _ecrire(chemin, list(ASSOCIATION.values()), lignes)
    return [Fichier(c["id"], chemin, url, sha256(chemin), chemin.stat().st_size,
                    f"{membre} : {len(lignes)} associations")]
