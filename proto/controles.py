"""Contrôles des hypothèses H1, H3 et H4, consignés dans `donnees/sorties/controles.yaml`.

H1  deux exécutions donnent les mêmes empreintes de résultats (voir `empreintes.py`)
H3  la géographie versionnée tient : totaux recalculés = totaux publiés ; codes non rattachés comptés
H4  au moins 95 % des communes ont un groupe de comparaison d'au moins 30 membres
"""

from __future__ import annotations

import duckdb
import yaml

from .chargement import _colonne, colonnes, existe, table_brute
from .config import CONFIG
from .entrepot import q
from .fichiers import ecrire_texte

# Total publié par l'INSEE (Insee Flash Bourgogne-Franche-Comté n° 231, décembre 2025) :
# populations de référence 2023, en vigueur au 1er janvier 2026.
TOTAUX_PUBLIES = {("region", "27"): 2_802_670}


def controle_h3(con: duckdb.DuckDBPyConnection) -> dict:
    resultats = []
    for (niveau, code), attendu in TOTAUX_PUBLIES.items():
        calcule = con.execute(f"SELECT sum(population) FROM ref_communes WHERE {niveau} = ?", [code]).fetchone()[0]
        resultats.append({"territoire": f"{niveau} {code}", "publie": attendu, "recalcule": int(calcule or 0),
                          "conforme": int(calcule or 0) == attendu})
    # Totaux départementaux publiés dans le jeu Melodi des populations de référence, s'il est chargé.
    t = table_brute("S024")
    if existe(con, t):
        cols = colonnes(con, t)
        geo_obj, tp = _colonne(cols, "GEO_OBJECT"), _colonne(cols, "TIME_PERIOD")
        filtres = " AND ".join(f"p.{q(_colonne(cols, k))} = '{v}'" for k, v in
                               {"POPREF_MEASURE": "PMUN"}.items() if _colonne(cols, k))
        if geo_obj and tp and filtres:
            lignes = con.execute(f"""
                SELECT p.GEO, TRY_CAST(p.OBS_VALUE AS BIGINT), s.total FROM {t} p
                JOIN (SELECT departement, sum(population) AS total FROM ref_communes GROUP BY 1) s
                  ON s.departement = p.GEO
                WHERE p.{q(geo_obj)} = 'DEP' AND {filtres} AND p.{q(tp)} = '2023'""").fetchall()
            for geo, publie, calcule in lignes:
                resultats.append({"territoire": f"departement {geo}", "publie": publie, "recalcule": int(calcule or 0),
                                  "conforme": int(publie or 0) == int(calcule or 0)})
            # Série antérieure : les communes, rattachées au millésime 2026, redonnent le total publié.
            lignes = con.execute(f"""
                SELECT p.GEO, TRY_CAST(p.OBS_VALUE AS BIGINT), s.total FROM {t} p
                JOIN (SELECT r.departement, sum(TRY_CAST(p.OBS_VALUE AS BIGINT)) AS total
                      FROM {t} p JOIN ref_communes r ON r.code = p.GEO
                      WHERE p.{q(geo_obj)} = 'COM' AND {filtres} AND p.{q(tp)} = '2017' GROUP BY 1) s
                  ON s.departement = p.GEO
                WHERE p.{q(geo_obj)} = 'DEP' AND {filtres} AND p.{q(tp)} = '2017'""").fetchall()
            for geo, publie, calcule in lignes:
                resultats.append({"territoire": f"departement {geo} (2017)", "publie": publie,
                                  "recalcule": int(calcule or 0), "conforme": int(publie or 0) == int(calcule or 0)})
    passage = None
    if existe(con, "controle_passage_S209"):
        n, ex = con.execute("SELECT non_rattaches, exemples FROM controle_passage_S209").fetchone()
        passage = {"source": "S209", "lignes_non_rattachees": n, "exemples": ex}
    return {
        "hypothese": "H3",
        "totaux": resultats,
        "conforme": all(r["conforme"] for r in resultats),
        "rattachement": passage,
    }


def controle_h4(con: duckdb.DuckDBPyConnection, cfg=CONFIG) -> dict:
    lignes = con.execute("""
        SELECT v.indicateur, count(*) AS diffusees,
               count(c.portee) AS avec_groupe, count(*) FILTER (c.portee = 'région') AS groupe_regional
        FROM valeurs v
        JOIN ref_communes r ON r.code = v.code AND r.departement = ?
        LEFT JOIN comparaisons c ON c.code = v.code AND c.indicateur = v.indicateur
        WHERE v.type = 'commune' AND v.comparable AND v.etat IN ('valeur', 'zero')
        GROUP BY 1 ORDER BY 1""", [cfg.departement_pilote]).fetchall()
    detail = []
    for ind, n, avec, reg in lignes:
        part = avec / n if n else None
        detail.append({"indicateur": ind, "communes_diffusees": n, "avec_groupe_30": avec,
                       "part": round(part, 4) if part is not None else None, "groupe_regional": reg,
                       "conforme": part is not None and part >= 0.95})
    return {"hypothese": "H4", "cible": "au moins 95 % des communes ont un groupe d'au moins 30 membres",
            "detail": detail, "conforme": bool(detail) and all(d["conforme"] for d in detail),
            "reste_a_faire": "relecture des points d'attention de 20 communes par un expert de la Côte-d'Or"}


def controler(con: duckdb.DuckDBPyConnection, cfg=CONFIG) -> dict:
    rapport = {"H3": controle_h3(con), "H4": controle_h4(con, cfg)}
    cfg.sorties.mkdir(parents=True, exist_ok=True)
    ecrire_texte(cfg.sorties / "controles.yaml", yaml.safe_dump(rapport, allow_unicode=True, sort_keys=False))
    return rapport
