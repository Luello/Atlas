"""Points d'attention et points forts (composant PointsSignales, règle V-POS du catalogue).

V-POS : la valeur se situe dans le décile le plus défavorable (point d'attention) ou le plus favorable
(point fort) du groupe de communes semblables. Seuls les indicateurs dont le sens est connu
(hausse favorable ou défavorable) peuvent produire un point ; un indicateur « neutre » n'en produit jamais.
Vocabulaire fixe : « point d'attention », jamais « alerte » ; trois points au plus par famille.

Les règles V-EVO et V-SEUIL ne sont pas activées dans le prototype : leurs seuils d'usage restent à
valider avec les référents (voir le registre des indicateurs).
"""

from __future__ import annotations

import duckdb

from .config import CONFIG
from .entrepot import inserer


def points(con: duckdb.DuckDBPyConnection, definitions: dict[str, dict], cfg=CONFIG) -> None:
    sens = {k: d.get("sens", "neutre") for k, d in definitions.items()}
    lignes = con.execute(
        "SELECT code, indicateur, rang, taille, portee FROM comparaisons WHERE rang IS NOT NULL"
    ).fetchall()
    con.execute("DROP TABLE IF EXISTS points")
    con.execute("""CREATE TABLE points (code VARCHAR, indicateur VARCHAR, famille VARCHAR, texte VARCHAR,
                   regle VARCHAR, intensite DOUBLE)""")
    retenus = []
    for code, ind, rang, taille, portee in lignes:
        s = sens.get(ind, "neutre")
        if s == "neutre" or ind not in definitions:
            continue
        haut = rang >= 0.9
        bas = rang <= 0.1
        if not (haut or bas):
            continue
        defavorable = (haut and s == "hausse_defavorable") or (bas and s == "hausse_favorable")
        famille = "attention" if defavorable else "fort"
        cote = "élevés" if haut else "faibles"
        groupe = "communes semblables de la région" if portee == "région" else "communes semblables de France"
        texte = f"{definitions[ind]['libelle']} : parmi les 10 % les plus {cote} des {groupe} ({taille} communes)"
        retenus.append((code, ind, famille, texte, "V-POS", abs(rang - 0.5)))
    # À intensité égale, l'indicateur départage : la sélection ne dépend plus de l'ordre des lignes (H1).
    retenus.sort(key=lambda r: (r[0], r[2], -r[5], r[1]))
    garde, compte = [], {}
    for r in retenus:
        cle = (r[0], r[2])
        compte[cle] = compte.get(cle, 0) + 1
        if compte[cle] <= cfg.max_points:
            garde.append(r)
    if garde:
        inserer(con, "points", garde)
