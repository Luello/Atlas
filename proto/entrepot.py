"""Insertion rapide de lignes Python dans DuckDB, sans dépendance à pandas ni à Arrow.

`executemany` insère ligne à ligne et devient lent au-delà de quelques milliers de lignes : on passe
par un fichier CSV temporaire relu par `read_csv`, avec les types de la table cible.
"""

from __future__ import annotations

import csv
import os
import tempfile

import duckdb

from .fichiers import chemin_sql

NUL = "\\N"


def inserer(con: duckdb.DuckDBPyConnection, table: str, lignes: list[tuple]) -> int:
    if not lignes:
        return 0
    schema = con.execute(f"DESCRIBE {table}").fetchall()
    colonnes = {nom: type_ for nom, type_, *_ in schema}
    fd, chemin = tempfile.mkstemp(suffix=".csv")
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
            for ligne in lignes:
                w.writerow([NUL if v is None else ("true" if v is True else "false" if v is False else v) for v in ligne])
        types = ", ".join(f"'{nom}': '{t}'" for nom, t in colonnes.items())
        con.execute(
            f"INSERT INTO {table} SELECT * FROM read_csv({chemin_sql(chemin)}, delim = '\\t', header = false, "
            f"nullstr = '{NUL}', quote = '\"', escape = '\"', columns = {{{types}}})"
        )
    finally:
        os.unlink(chemin)
    return len(lignes)


def q(nom: str) -> str:
    """Identifiant SQL entre guillemets : les en-têtes des producteurs contiennent espaces, accents et chiffres."""
    return '"' + str(nom).replace('"', '""') + '"'
