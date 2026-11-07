"""Interface en ligne de commande : `python -m proto <commande>` ou `proto <commande>`.

  acquerir [--sources S023 S066] [--verrouille]   télécharger les sources et mettre à jour le verrou
  charger                                         référentiel + fichiers bruts dans l'entrepôt DuckDB
  verifier                                        confronter les contrats aux fichiers réels
  calculer                                        indicateurs, comparaisons, points signalés, contrôles
  publier                                         fiches JSON pour le site statique
  tout [--verrouille]                             les cinq étapes, avec manifeste d'exécution
  sources --chercher MOT [MOT…]                   chercher un jeu dans le catalogue Melodi de l'INSEE
  comparer MANIFESTE_A MANIFESTE_B                comparer deux exécutions (H1)
  relecture                                       classeur de relecture experte des points signalés (H4)
"""

from __future__ import annotations

import argparse
import json
import sys
import time

import duckdb
import yaml

from . import (
    acquisition,
    anomalies,
    chargement,
    comparaison,
    controles,
    empreintes,
    geographie,
    indicateurs,
    publication,
    relecture,
    vigilance,
)
from .config import CONFIG


def connexion() -> duckdb.DuckDBPyConnection:
    CONFIG.donnees.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(CONFIG.entrepot))


def etape_charger(con) -> dict:
    ref = geographie.charger_referentiel(con)
    brut = chargement.charger_sources(con)
    return {"referentiel": ref, "sources": brut}


def etape_verifier(con) -> list[dict]:
    res = chargement.verifier(con)
    indicateurs.charger_grille(con)
    return res


def etape_calculer(con) -> dict:
    bilan = indicateurs.calculer(con)
    comparaison.preparer_groupes(con)
    comparaison.comparer(con)
    vigilance.points(con, indicateurs.definitions())
    controles.controler(con)
    anomalies.detecter(con, indicateurs.definitions())
    return bilan


def afficher(titre: str, contenu) -> None:
    print(f"\n== {titre}")
    print(yaml.safe_dump(contenu, allow_unicode=True, sort_keys=False, width=140) if not isinstance(contenu, str)
          else contenu)


def main(argv: list[str] | None = None) -> int:
    # Sous Windows, une sortie redirigée (fichier, tube, Claude Code) est en cp1252 : « → » ou « − » la feraient échouer.
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="proto", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sous = p.add_subparsers(dest="commande", required=True)
    a = sous.add_parser("acquerir")
    a.add_argument("--sources", nargs="*")
    a.add_argument("--verrouille", action="store_true")
    for nom in ("charger", "verifier", "calculer", "publier", "relecture"):
        sous.add_parser(nom)
    t = sous.add_parser("tout")
    t.add_argument("--verrouille", action="store_true")
    t.add_argument("--sans-acquisition", action="store_true", help="réutiliser les fichiers déjà téléchargés")
    s = sous.add_parser("sources")
    s.add_argument("--chercher", nargs="+", required=True)
    c = sous.add_parser("comparer")
    c.add_argument("a")
    c.add_argument("b")
    args = p.parse_args(argv)

    if args.commande == "sources":
        for ident, titre in acquisition.chercher_melodi(args.chercher):
            print(f"{ident}\t{titre}")
        return 0
    if args.commande == "comparer":
        afficher("Comparaison des exécutions", empreintes.comparer_executions(args.a, args.b))
        return 0
    if args.commande == "acquerir":
        r = acquisition.acquerir(args.sources, args.verrouille)
        afficher("Acquisition", {k: [f.titre or f.url for f in v] for k, v in r.items() if k != "_erreurs"})
        if r["_erreurs"]:
            afficher("Sources en erreur (détail dans donnees/rapport_acquisition.yaml)", r["_erreurs"])
        return 0

    con = connexion()
    if args.commande == "charger":
        afficher("Chargement", etape_charger(con))
    elif args.commande == "verifier":
        res = etape_verifier(con)
        afficher("Vérification des contrats", [f"{r['source']} {r['cle']} : {r['statut']} — {r['detail']}"[:240]
                                               for r in res])
    elif args.commande == "calculer":
        afficher("Calcul", etape_calculer(con))
        afficher("Contrôles", json.loads(json.dumps(controles.controler(con), default=str)))
    elif args.commande == "relecture":
        afficher("Relecture experte", str(relecture.produire(con)))
    elif args.commande == "publier":
        afficher("Publication", publication.publier(con))
    elif args.commande == "tout":
        durees, debut = {}, time.perf_counter()
        if not args.sans_acquisition:
            r = acquisition.acquerir(None, args.verrouille)
            if r["_erreurs"]:
                afficher("Sources en erreur", r["_erreurs"])
            durees["acquerir"] = time.perf_counter() - debut
        for nom, fonction in (("charger", etape_charger), ("verifier", etape_verifier),
                              ("calculer", etape_calculer), ("publier", publication.publier)):
            t0 = time.perf_counter()
            resultat = fonction(con)
            durees[nom] = time.perf_counter() - t0
            if nom == "calculer":
                bilan = resultat
        m = empreintes.manifeste(durees, bilan)
        afficher("Exécution", {"empreinte_globale": m["empreinte_globale"], "fichiers": m["fichiers"],
                               "octets": m["octets"], "durees_secondes": m["durees_secondes"]})
        afficher("Indicateurs", {k: v["etats"] | ({"raison": v["raison"][:160]} if v["raison"] else {})
                                 for k, v in bilan.items()})
    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
