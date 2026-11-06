"""Lecture et écriture de fichiers texte, identiques sous Linux, macOS et Windows.

Sous Windows, `open()` et `Path.write_text()` sans paramètre lisent et écrivent dans l'encodage local
(souvent cp1252) et remplacent chaque fin de ligne par « \\r\\n ». Les fichiers produits différeraient
alors d'un système à l'autre, et leurs empreintes aussi (H1). Toute lecture ou écriture de texte passe
donc par ces deux fonctions : UTF-8 et fins de ligne « \\n » partout.
"""

from __future__ import annotations

from pathlib import Path


def lire_texte(chemin: str | Path) -> str:
    with open(chemin, encoding="utf-8", newline="") as f:
        return f.read()


def ecrire_texte(chemin: str | Path, texte: str) -> None:
    Path(chemin).parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)


def chemin_sql(chemin: str | Path) -> str:
    """Chemin de fichier placé dans une requête DuckDB : barres obliques, apostrophes doublées."""
    return "'" + Path(chemin).as_posix().replace("'", "''") + "'"
