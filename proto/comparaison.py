"""Comparaison au groupe de communes semblables (RG18, RG19, RG45) et références (F-CMP-02).

Groupe standard G : même niveau de la grille communale de densité à 7 niveaux et même tranche de
population, dans la même région. Sous 30 valeurs diffusables, le groupe est élargi à la France entière
(même niveau, même tranche). S'il reste sous 30, le repère de position est masqué et la raison affichée.

Position (RG19) : « proche » dans la moitié centrale du groupe (du premier au troisième quartile),
« plus élevée » au-dessus du troisième quartile, « plus faible » sous le premier.
"""

from __future__ import annotations

import bisect

import duckdb

from .config import CONFIG
from .entrepot import inserer


def tranche(population: int | None, bornes: tuple[int, ...] = CONFIG.tranches_population) -> int | None:
    if population is None:
        return None
    return bisect.bisect_right(bornes, population) - 1


def libelle_tranche(i: int, bornes: tuple[int, ...] = CONFIG.tranches_population) -> str:
    def f(n: int) -> str:
        return f"{n:,}".replace(",", " ")
    if i == len(bornes) - 1:
        return f"{f(bornes[i])} habitants et plus"
    if i == 0:
        return f"moins de {f(bornes[1])} habitants"
    return f"de {f(bornes[i])} à {f(bornes[i + 1] - 1)} habitants"


def mot_position(valeur: float, q1: float, q3: float) -> str:
    if valeur > q3:
        return "plus élevée"
    if valeur < q1:
        return "plus faible"
    return "proche"


def preparer_groupes(con: duckdb.DuckDBPyConnection, cfg=CONFIG) -> dict:
    """Attribue à chaque commune sa clé de groupe régionale et nationale."""
    grille = con.execute(
        "SELECT count(*) FROM information_schema.tables WHERE table_name = 'ref_grille'"
    ).fetchone()[0] == 1
    jointure = "LEFT JOIN ref_grille g USING (code)" if grille else ""
    niveau = "g.niveau7" if grille else "NULL"
    lignes = con.execute(f"SELECT c.code, c.region, {niveau}, c.population FROM ref_communes c {jointure}").fetchall()
    con.execute("DROP TABLE IF EXISTS groupes")
    con.execute("""CREATE TABLE groupes (code VARCHAR PRIMARY KEY, region VARCHAR, niveau7 VARCHAR,
                   tranche INTEGER, cle_region VARCHAR, cle_nation VARCHAR)""")
    rows = []
    for code, region, niv, pop in lignes:
        t = tranche(pop, cfg.tranches_population)
        niv = str(niv) if niv is not None else "inconnu"
        rows.append((code, region, niv, t, f"{region}|{niv}|{t}", f"FR|{niv}|{t}"))
    inserer(con, "groupes", rows)
    return {"grille_presente": grille, "communes": len(rows)}


def comparer(con: duckdb.DuckDBPyConnection, cfg=CONFIG) -> None:
    """Calcule, pour chaque commune et chaque indicateur comparable, la position dans son groupe.

    Le groupe retenu est régional s'il compte au moins `taille_min_groupe` valeurs diffusables,
    national sinon ; en dessous, la commune n'a pas de repère (RG45)."""
    n = cfg.taille_min_groupe
    con.execute("DROP TABLE IF EXISTS comparaisons")
    con.execute(f"""
        CREATE TABLE comparaisons AS
        WITH v AS (
            SELECT v.indicateur, v.code, v.valeur, g.cle_region, g.cle_nation,
                   count(*) OVER (PARTITION BY v.indicateur, g.cle_region) AS n_region,
                   count(*) OVER (PARTITION BY v.indicateur, g.cle_nation) AS n_nation
            FROM valeurs v JOIN groupes g ON g.code = v.code
            WHERE v.type = 'commune' AND v.etat IN ('valeur', 'zero') AND v.comparable
        ),
        choix AS (
            SELECT *, CASE WHEN n_region >= {n} THEN 'région' WHEN n_nation >= {n} THEN 'France' END AS portee,
                      CASE WHEN n_region >= {n} THEN cle_region WHEN n_nation >= {n} THEN cle_nation END AS cle
            FROM v
        ),
        -- Les statistiques d'un groupe se calculent sur tous ses membres, quelle que soit la portée
        -- retenue pour chacun : on les calcule donc sur les deux partitions puis on choisit.
        stats_r AS (
            SELECT indicateur, cle_region AS cle, quantile_cont(valeur, 0.25) AS q1, median(valeur) AS mediane,
                   quantile_cont(valeur, 0.75) AS q3, count(*) AS taille FROM v GROUP BY ALL
        ),
        stats_n AS (
            SELECT indicateur, cle_nation AS cle, quantile_cont(valeur, 0.25) AS q1, median(valeur) AS mediane,
                   quantile_cont(valeur, 0.75) AS q3, count(*) AS taille FROM v GROUP BY ALL
        ),
        rangs AS (
            SELECT indicateur, code,
                   (rank() OVER (PARTITION BY indicateur, cle_region ORDER BY valeur) - 1
                    + 0.5 * count(*) OVER (PARTITION BY indicateur, cle_region, valeur)) / n_region AS rang_r,
                   (rank() OVER (PARTITION BY indicateur, cle_nation ORDER BY valeur) - 1
                    + 0.5 * count(*) OVER (PARTITION BY indicateur, cle_nation, valeur)) / n_nation AS rang_n
            FROM v
        )
        SELECT c.indicateur, c.code, c.valeur, c.portee,
               CASE c.portee WHEN 'région' THEN sr.taille WHEN 'France' THEN sn.taille END AS taille,
               CASE c.portee WHEN 'région' THEN sr.q1 WHEN 'France' THEN sn.q1 END AS q1,
               CASE c.portee WHEN 'région' THEN sr.mediane WHEN 'France' THEN sn.mediane END AS mediane,
               CASE c.portee WHEN 'région' THEN sr.q3 WHEN 'France' THEN sn.q3 END AS q3,
               CASE c.portee WHEN 'région' THEN r.rang_r WHEN 'France' THEN r.rang_n END AS rang
        FROM choix c
        JOIN rangs r USING (indicateur, code)
        LEFT JOIN stats_r sr ON sr.indicateur = c.indicateur AND sr.cle = c.cle_region
        LEFT JOIN stats_n sn ON sn.indicateur = c.indicateur AND sn.cle = c.cle_nation
    """)
    con.execute("""
        ALTER TABLE comparaisons ADD COLUMN position VARCHAR;
        UPDATE comparaisons SET position = CASE
            WHEN q1 IS NULL THEN NULL
            WHEN valeur > q3 THEN 'plus élevée' WHEN valeur < q1 THEN 'plus faible' ELSE 'proche' END;
    """)


def references(con: duckdb.DuckDBPyConnection) -> None:
    """Valeurs de référence (EPCI, département, région, France) recalculées depuis les numérateurs et
    dénominateurs (RG10) ; jamais de moyenne de valeurs communales ni de médiane agrégée.
    La couverture (communes dont la valeur entre dans le calcul / communes du territoire) est conservée :
    une référence calculée sans les communes sous secret le dit."""
    con.execute("DROP TABLE IF EXISTS references_terr")
    con.execute("""
        CREATE TABLE references_terr AS
        WITH base AS (
            SELECT v.indicateur, v.numerateur, v.denominateur, v.facteur, v.ecart, v.agregation,
                   c.epci, c.departement, c.region
            FROM valeurs v JOIN ref_communes c ON c.code = v.code
            WHERE v.type = 'commune' AND v.agregation IN ('ratio', 'somme', 'evolution')
              AND v.etat <> 'pas_encore_disponible'
        ),
        niveaux AS (
            SELECT 'epci' AS niveau, epci AS code, * FROM base WHERE epci IS NOT NULL
            UNION ALL SELECT 'departement', departement, * FROM base
            UNION ALL SELECT 'region', region, * FROM base
            UNION ALL SELECT 'france', 'FR', * FROM base
        )
        SELECT indicateur, niveau, code, any_value(agregation) AS agregation,
               sum(numerateur) AS num, sum(denominateur) AS den, any_value(facteur) AS facteur,
               any_value(ecart) AS ecart, count(numerateur) AS couvertes, count(*) AS communes
        FROM niveaux GROUP BY indicateur, niveau, code
    """)
    con.execute("""ALTER TABLE references_terr ADD COLUMN valeur DOUBLE;
                   UPDATE references_terr SET valeur = CASE
                       WHEN agregation = 'somme' THEN num
                       WHEN agregation = 'ratio' AND den > 0 THEN num / den * facteur
                       WHEN agregation = 'evolution' AND den > 0 THEN (power(num / den, 1.0 / ecart) - 1) * 100
                   END""")
