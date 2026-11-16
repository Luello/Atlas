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

    noms = dict(con.execute("SELECT code, nom FROM ref_communes WHERE departement = '21'").fetchall())
    epci = dict(con.execute("SELECT code, epci FROM ref_communes WHERE departement = '21'").fetchall())
    synthetique.generer(dossier_donnees / "brutes", communes, anciens, noms, epci)
    cli.etape_charger(con)
    cli.etape_verifier(con)
    cli.etape_calculer(con)
    publication.publier(con)
    return con


def pytest_collection_modifyitems(items) -> None:
    """Les tests qui exécutent la chaîne sur les sources synthétiques sont marqués « chaine » : la version courte
    (`python taches.py tests-rapides`) les écarte."""
    for item in items:
        if {"chaine", "dossier_donnees"} & set(getattr(item, "fixturenames", ())):
            item.add_marker(pytest.mark.chaine)
