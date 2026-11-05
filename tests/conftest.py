from __future__ import annotations

import shutil
from pathlib import Path

import duckdb
import pytest

RACINE = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def dossier_donnees(tmp_path_factory) -> Path:
    """Dossier de données isolé, avec le référentiel réel (S001) et des sources synthétiques."""
    import os

    d = tmp_path_factory.mktemp("donnees")
    os.environ["PROTO_DONNEES"] = str(d)
    reel = RACINE / "donnees" / "brutes" / "S001"
    if reel.exists():
        shutil.copytree(reel, d / "brutes" / "S001")
    else:
        from proto import acquisition  # en intégration continue : téléchargement figé par son intégrité

        acquisition.acquerir(["S001"])
    return d


@pytest.fixture(scope="session")
def chaine(dossier_donnees) -> duckdb.DuckDBPyConnection:
    """Exécute toute la chaîne sur les sources synthétiques et rend la connexion à l'entrepôt."""
    from proto import __main__ as cli
    from proto import geographie, publication

    con = duckdb.connect(str(dossier_donnees / "entrepot.duckdb"))
    geographie.charger_referentiel(con)
    communes = con.execute("SELECT code, population, departement FROM ref_communes").fetchall()
    anciens = [r[0] for r in con.execute(
        "SELECT ancien_code FROM ref_passage WHERE ancien_code <> code ORDER BY 1 LIMIT 200").fetchall()]
    from tests import synthetique

    synthetique.generer(dossier_donnees / "brutes", communes, anciens)
    cli.etape_charger(con)
    cli.etape_verifier(con)
    cli.etape_calculer(con)
    publication.publier(con)
    return con
