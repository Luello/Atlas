"""Orchestration FACULTATIVE avec Dagster (ADR-03).

Le prototype tourne sans Dagster (`proto tout`). Ce fichier expose les mêmes étapes comme des actifs
Dagster, pour voir le graphe, l'historique des exécutions et les métadonnées dans l'interface :

    pip install -e ".[orchestration]"
    dagster dev -f orchestration/definitions.py

Chaque actif ouvre l'entrepôt DuckDB, exécute une étape et rend des métadonnées lisibles.
"""


import os

import dagster as dg

from proto import __main__ as cli
from proto import acquisition, controles, empreintes, publication


def _connexion():
    return cli.connexion()


@dg.asset(group_name="acquisition", description="Téléchargement des sources selon contrats/sources.yaml ; "
          "écrit le verrou des empreintes. Ignoré si PROTO_SANS_ACQUISITION=1.")
def sources_brutes(context: dg.AssetExecutionContext) -> dg.MaterializeResult:
    if os.environ.get("PROTO_SANS_ACQUISITION") == "1":
        return dg.MaterializeResult(metadata={"statut": "acquisition ignorée"})
    r = acquisition.acquerir(None, verrouille=os.environ.get("PROTO_VERROUILLE") == "1")
    for sid, erreur in r["_erreurs"].items():
        context.log.warning(f"{sid} : {erreur}")
    return dg.MaterializeResult(metadata={
        "sources_acquises": len([k for k in r if k != "_erreurs"]),
        "sources_en_erreur": dg.MetadataValue.json(r["_erreurs"]),
    })


@dg.asset(deps=[sources_brutes], group_name="entrepot", description="Référentiel géographique et fichiers bruts.")
def entrepot() -> dg.MaterializeResult:
    con = _connexion()
    resultat = cli.etape_charger(con)
    con.close()
    return dg.MaterializeResult(metadata={"chargement": dg.MetadataValue.json(resultat)})


@dg.asset(deps=[entrepot], group_name="entrepot", description="Contrats confrontés aux fichiers réels (table verif).")
def verification(context: dg.AssetExecutionContext) -> dg.MaterializeResult:
    con = _connexion()
    res = cli.etape_verifier(con)
    con.close()
    pas_ok = [f"{r['source']} {r['cle']} : {r['statut']}" for r in res if r["statut"] != "ok"]
    for ligne in pas_ok:
        context.log.warning(ligne)
    return dg.MaterializeResult(metadata={"verifies": len(res), "a_corriger": dg.MetadataValue.json(pas_ok)})


@dg.asset(deps=[verification], group_name="calcul", description="Indicateurs, comparaisons, points signalés.")
def valeurs() -> dg.MaterializeResult:
    con = _connexion()
    bilan = cli.etape_calculer(con)
    con.close()
    return dg.MaterializeResult(metadata={"bilan": dg.MetadataValue.json({k: v["etats"] for k, v in bilan.items()})})


@dg.asset(deps=[valeurs], group_name="publication", description="Fiches JSON du site statique et manifeste (H1).")
def site() -> dg.MaterializeResult:
    con = _connexion()
    publication.publier(con)
    con.close()
    m = empreintes.manifeste({}, {})
    return dg.MaterializeResult(metadata={"empreinte_globale": m["empreinte_globale"], "fichiers": m["fichiers"]})


@dg.asset_check(asset=valeurs, description="H3 : totaux recalculés = totaux publiés.")
def h3_totaux() -> dg.AssetCheckResult:
    con = _connexion()
    r = controles.controle_h3(con)
    con.close()
    ecarts = [t for t in r["totaux"] if not t["conforme"]]
    return dg.AssetCheckResult(passed=not ecarts, metadata={"ecarts": dg.MetadataValue.json(ecarts)})


@dg.asset_check(asset=valeurs, description="H4 : au moins 95 % des communes ont un groupe de comparaison de 30.")
def h4_groupes() -> dg.AssetCheckResult:
    con = _connexion()
    r = controles.controle_h4(con)
    con.close()
    faibles = [d for d in r["detail"] if d["part"] < 0.95]
    return dg.AssetCheckResult(passed=bool(r["detail"]) and not faibles,
                               metadata={"sous_le_seuil": dg.MetadataValue.json(faibles)})


defs = dg.Definitions(
    assets=[sources_brutes, entrepot, verification, valeurs, site],
    asset_checks=[h3_totaux, h4_groupes],
    jobs=[dg.define_asset_job("chaine_complete", selection="*")],
    # DuckDB n'admet qu'un processus écrivain : les étapes s'exécutent l'une après l'autre, dans un seul processus.
    executor=dg.in_process_executor,
)
