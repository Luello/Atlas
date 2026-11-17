"""Marchés publics des acheteurs du département : ce qui se construit, pour quoi et avec qui (lot « Ce qui finance »,
demandes de T des 15 et 16 novembre).

Source : les données essentielles de la commande publique (DECP), que chaque acheteur doit publier, dans leur version
consolidée au format tabulaire publiée chaque jour sur data.gouv.fr par Colmo (projet decp.info, code ouvert,
Licence Ouverte 2.0). Les jeux du ministère de l'Économie (data.economie.gouv.fr) ont d'abord été lus : ils ne
comptaient, le 17 novembre, aucun marché de la commune de Dijon notifié depuis 2025, contre 126 dans le fichier
consolidé, qui exploite davantage de plateformes de publication.

Lecture à distance du fichier parquet, colonne par colonne, sans le télécharger en entier. Seules les lignes de
l'attribution initiale sont gardées (`modification_id` = 0) : le montant est celui que l'acheteur déclare à la
notification, sans les avenants ; celui d'un accord-cadre est un maximum, jamais une dépense, et n'est additionné à rien.
Les retraitements du fichier consolidé (montant « rationalisé », anomalies présumées) ne sont pas repris.

Rattachement par le numéro SIRET de l'acheteur : sont lus les marchés des personnes morales de droit public
(catégories juridiques 4 et 7) dont le répertoire SIRENE (S347) situe le siège dans le département — communes,
intercommunalités, syndicats, centres d'action sociale, offices de l'habitat, hôpitaux, département. Un organisme
national qui n'y a qu'un établissement n'en est pas (constaté le 17 novembre : ses marchés étaient les quatre
cinquièmes du total, sans rien dire du territoire).

Titulaires : leur numéro SIRET, et le nom de l'unité légale tiré du répertoire SIRENE national lu à distance, pour une
personne morale dont la diffusion est entière seulement. Le nom de titulaire du fichier consolidé n'est jamais lu : celui
d'un entrepreneur individuel est son nom de personne. Un entrepreneur individuel n'est jamais nommé (RG31), ni une unité
à diffusion restreinte, ni un titulaire sans SIRET (étranger). Aucune colonne personnelle n'est lue.
"""

from __future__ import annotations

import csv
from pathlib import Path

import requests

from .config import CONFIG

TITULAIRES_GARDES = 3  # titulaires décrits d'un même marché (cotraitants), les autres comptés
# Colonnes lues du fichier consolidé (nom dans le fichier → nom gardé), et elles seules.
MARCHE = {
    "uid": "uid", "id": "id", "acheteur_id": "acheteur_siret", "nature": "nature", "techniques": "technique",
    "objet": "objet", "codeCPV": "cpv", "procedure": "procedure", "montant": "montant",
    "dateNotification": "date_notification", "dureeMois": "duree_mois", "formePrix": "forme_prix",
    "offresRecues": "offres_recues", "lieuExecution_code": "lieu_code", "lieuExecution_typeCode": "lieu_type",
    "idAccordCadre": "accord_cadre_id", "sourceDataset": "source_donnees",
}
TITULAIRE_LU = {"titulaire_id": "titulaire", "titulaire_typeIdentifiant": "type_titulaire"}
COLONNES = [*MARCHE.values(), "titulaires",
            *(c for i in range(1, TITULAIRES_GARDES + 1) for c in (f"titulaire_{i}", f"type_titulaire_{i}"))]
TITULAIRE = {
    "siren": "siren", "statutDiffusionUniteLegale": "diffusion_ul", "etatAdministratifUniteLegale": "etat_ul",
    "categorieJuridiqueUniteLegale": "categorie_juridique", "denominationUniteLegale": "denomination",
    "sigleUniteLegale": "sigle", "categorieEntreprise": "categorie_entreprise",
}
VIDES = {"", "None", "null", "NaN", "nan"}


def _texte(v) -> str:
    """Valeur lue → texte sur une ligne ; un nombre entier lu comme décimal (« 36.0 ») perd sa partie décimale."""
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    t = " ".join(str(v).split())
    return "" if t in VIDES else t


def _montant_texte(v) -> str:
    try:
        m = float(v)
    except (TypeError, ValueError):
        return ""
    return str(int(m)) if m.is_integer() else f"{m:.2f}"


def acheteurs_publics(unites_legales: Path, etablissements: Path) -> list[str]:
    """SIREN des personnes morales de droit public (catégories juridiques 4… et 7…) dont le siège est dans le
    département, d'après le répertoire SIRENE réduit au département (S347), triés. Un organisme national qui n'y a
    qu'un établissement (Office national des forêts, CNRS…) n'en est pas : ses marchés ne disent rien du territoire."""
    with open(etablissements, encoding="utf-8", newline="") as f:
        sieges = {x["siren"] for x in csv.DictReader(f) if x.get("siege") == "O"}
    with open(unites_legales, encoding="utf-8", newline="") as f:
        return sorted({x["siren"] for x in csv.DictReader(f) if (x.get("categorie_juridique") or "")[:1] in ("4", "7")
                       and len(x.get("siren") or "") == 9 and x["siren"] in sieges})


def _siret(v) -> str:
    t = _texte(v)
    return t.zfill(14) if t.isdigit() else t


def cle_marche(x: dict) -> tuple[str, str, str, str]:
    """Un marché : même acheteur, même objet (casse et espaces mis à part), même date de notification, même montant.
    Le fichier consolidé publie des marchés deux fois, par deux plateformes qui n'écrivent pas le même identifiant
    (« 2025VDPN01 » et « 2025VDPN0152 », constaté le 17 novembre pour 1 256 marchés du département), et des
    accords-cadres à plusieurs attributaires en une ligne par titulaire, chacune avec son identifiant. Sans objet
    publié, l'identifiant du fichier consolidé fait foi."""
    objet = " ".join(_texte(x.get("objet")).lower().split())
    return (_siret(x.get("acheteur_id")), objet or "\x1f" + _texte(x.get("uid")),
            _texte(x.get("dateNotification"))[:10], _montant_texte(x.get("montant")))


def regrouper(lignes: list[dict]) -> list[list[str]]:
    """Lignes du fichier consolidé (une par marché et par titulaire) → une ligne par marché (`cle_marche`) aux
    colonnes de `COLONNES` : ses titulaires réunis et triés, les premiers décrits, tous comptés. La description du
    marché est celle de sa première ligne dans l'ordre des identifiants. Un SIRET garde ses 14 chiffres."""
    par_marche: dict[tuple, dict] = {}
    for x in sorted(lignes, key=lambda x: tuple(_texte(x.get(k)) for k in (*MARCHE, *TITULAIRE_LU))):
        if not _texte(x.get("uid")):
            continue
        m = par_marche.setdefault(cle_marche(x), {v: _texte(x.get(k)) for k, v in MARCHE.items()}
                                  | {"_titulaires": []})
        t, typ = _texte(x.get("titulaire_id")), _texte(x.get("titulaire_typeIdentifiant")).upper()
        if typ == "SIRET":
            t = _siret(t)
        if t and (t, typ) not in m["_titulaires"]:
            m["_titulaires"].append((t, typ))
    sortie = []
    for m in sorted(par_marche.values(), key=lambda m: m["uid"]):
        m["montant"] = _montant_texte(m["montant"])
        m["date_notification"] = m["date_notification"][:10]
        m["acheteur_siret"] = _siret(m["acheteur_siret"])
        titulaires = sorted(m.pop("_titulaires"))
        m["titulaires"] = str(len(titulaires))
        for i in range(TITULAIRES_GARDES):
            t, typ = titulaires[i] if i < len(titulaires) else ("", "")
            m[f"titulaire_{i + 1}"], m[f"type_titulaire_{i + 1}"] = t, typ
        sortie.append([m[c] for c in COLONNES])
    return sortie


def extraire_marches(con, parquet: str | Path, sirens: list[str]) -> list[dict]:
    """Lignes de l'attribution initiale (`modification_id` = 0) des marchés dont l'acheteur est l'un des SIREN donnés,
    réduites aux colonnes de `MARCHE` et `TITULAIRE_LU`."""
    from .entreprises import _source

    con.execute("CREATE OR REPLACE TEMP TABLE acheteurs_voulus (siren VARCHAR)")
    con.executemany("INSERT INTO acheteurs_voulus VALUES (?)", [(s,) for s in sirens])
    noms = [*MARCHE, *TITULAIRE_LU]
    curseur = con.execute(f"""
        SELECT {", ".join(f'CAST("{k}" AS VARCHAR)' if k != "montant" else '"montant"' for k in noms)}
        FROM read_parquet({_source(parquet)})
        WHERE left(lpad(CAST("acheteur_id" AS VARCHAR), 14, '0'), 9) IN (SELECT siren FROM acheteurs_voulus)
          AND coalesce(CAST("modification_id" AS VARCHAR), '0') IN ('0', '0.0')""")
    lignes = [dict(zip(noms, r, strict=True)) for r in curseur.fetchall()]
    con.execute("DROP TABLE acheteurs_voulus")
    return lignes


def sirens_titulaires(lignes: list[list[str]]) -> list[str]:
    i = {c: k for k, c in enumerate(COLONNES)}
    return sorted({x[i[f"titulaire_{n}"]][:9] for x in lignes for n in range(1, TITULAIRES_GARDES + 1)
                   if x[i[f"type_titulaire_{n}"]] == "SIRET" and len(x[i[f"titulaire_{n}"]]) == 14})


def extraire_titulaires(con, unites_legales: str | Path, sirens: list[str]) -> list[list[str]]:
    """Unités légales des titulaires, réduites aux colonnes de `TITULAIRE` ; la dénomination et le sigle d'un
    entrepreneur individuel, ou d'une unité à diffusion restreinte, sont laissés vides."""
    from .entreprises import ENTREPRENEUR_INDIVIDUEL, _source

    con.execute("CREATE OR REPLACE TEMP TABLE titulaires_voulus (siren VARCHAR)")
    con.executemany("INSERT INTO titulaires_voulus VALUES (?)", [(s,) for s in sirens])
    colonnes = ", ".join(
        f'lpad(CAST("{k}" AS VARCHAR), 4, \'0\') AS {v}' if v == "categorie_juridique" else
        f'CAST("{k}" AS VARCHAR) AS {v}' for k, v in TITULAIRE.items())
    lignes = con.execute(f"""
        WITH u AS (SELECT {colonnes} FROM read_parquet({_source(unites_legales)})
                   WHERE CAST("siren" AS VARCHAR) IN (SELECT siren FROM titulaires_voulus))
        SELECT {", ".join(
            f"CASE WHEN diffusion_ul = 'O' AND categorie_juridique <> '{ENTREPRENEUR_INDIVIDUEL}' THEN {v} END"
            if v in ("denomination", "sigle") else v for v in TITULAIRE.values())}
        FROM u ORDER BY siren""").fetchall()
    con.execute("DROP TABLE titulaires_voulus")
    return [[_texte(v) for v in r] for r in lignes]


def acquerir_decp(c: dict, session: requests.Session):
    """Marchés des acheteurs publics du département, lus dans le fichier consolidé ; unités légales de leurs
    titulaires (SIRENE national). Les deux fichiers distants sont lus sans être téléchargés en entier."""
    import duckdb

    from .acquisition import ErreurAcquisition, Fichier, _get, sha256
    from .entreprises import DATAGOUV, JEU_SIRENE, TITRE_UNITES_LEGALES, _ressource
    from .gouvernance import _ecrire

    a = c["acquisition"]
    ul_departement = CONFIG.brutes / a["acheteurs"] / "unites_legales.csv"
    etab_departement = CONFIG.brutes / a["acheteurs"] / "etablissements.csv"
    if not ul_departement.exists() or not etab_departement.exists():
        raise ErreurAcquisition(f"acquérir d'abord {a['acheteurs']} (répertoire SIRENE du département) : la liste des "
                                "acheteurs publics en vient.")
    sirens = acheteurs_publics(ul_departement, etab_departement)
    decp = next((r for r in _get(session, f"{DATAGOUV}/datasets/{a['jeu']}/").json()["resources"]
                 if r["title"].strip() == a["ressource"]), None)
    if not decp:
        raise ErreurAcquisition(f"ressource « {a['ressource']} » absente du jeu {a['jeu']} sur data.gouv.fr.")
    ul = _ressource(_get(session, f"{DATAGOUV}/datasets/{JEU_SIRENE}/").json(), TITRE_UNITES_LEGALES)
    con = duckdb.connect()
    con.execute("INSTALL httpfs")
    con.execute("LOAD httpfs")
    lignes = regrouper(extraire_marches(con, decp["url"], sirens))
    titulaires = extraire_titulaires(con, ul["url"], sirens_titulaires(lignes))
    con.close()
    dossier = CONFIG.brutes / c["id"]
    sortie = []
    for nom, entete, contenu, adresse, titre in (
            ("marches", COLONNES, lignes, decp["url"],
             f"Marchés de {len(sirens)} acheteurs publics du département : {len(lignes)} lignes"),
            ("titulaires", list(TITULAIRE.values()), titulaires, ul["url"],
             f"{ul['title']} : {len(titulaires)} titulaires")):
        chemin = dossier / f"{nom}.csv"
        _ecrire(chemin, entete, contenu)
        sortie.append(Fichier(c["id"], chemin, adresse, sha256(chemin), chemin.stat().st_size, titre))
    return sortie
