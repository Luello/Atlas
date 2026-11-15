"""Nuances politiques des élus et des conseils municipaux (demande de T du 15 novembre).

La nuance est celle que le ministère de l'Intérieur attribue à une liste ou à un candidat lors de l'élection :
jamais déduite d'un nom de liste ni d'une étiquette. Un élu du Répertoire national des élus est rattaché à sa nuance
par son prénom, son nom et son territoire (commune, intercommunalité, circonscription, département) ; sans
correspondance unique, il reste sans nuance, et le site le dit. Le libellé affiché est celui des fichiers du ministère.
La famille (gauche, droite…) ne sert qu'à choisir une couleur ; elle vient de `contrats/nuances.yaml`, à valider par T.
Aucun classement : une nuance est un contexte, jamais un critère de comparaison entre territoires.
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import yaml

from .fichiers import lire_texte

FICHIER = Path(__file__).resolve().parent.parent / "contrats" / "nuances.yaml"
NON_ATTRIBUEE = "non_attribuee"


def cle(prenom: str | None, nom: str | None) -> str:
    """Prénom et nom comparables d'un fichier à l'autre : sans accents, en capitales, tirets et apostrophes en blancs.

    Les chiffres sont gardés : deux noms qui ne diffèrent que par eux restent deux personnes."""
    t = unicodedata.normalize("NFKD", f"{prenom or ''} {nom or ''}")
    t = "".join(ch for ch in t if not unicodedata.combining(ch)).upper()
    return " ".join(re.sub(r"[^A-Z0-9]", " ", t).split())


def grille(chemin: Path = FICHIER) -> dict:
    return yaml.safe_load(lire_texte(chemin))


def _a(con, table: str) -> bool:
    return bool(con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name = ?",
                            [table]).fetchone()[0])


def _unique(nuances: set[str]) -> str | None:
    return next(iter(nuances)) if len(nuances) == 1 else None


class Nuances:
    """Nuances lues dans les fichiers du ministère ; `None` quand la source n'est pas chargée."""

    def __init__(self, con, departement: str, passage: dict[str, str] | None = None, chemin: Path = FICHIER):
        g = grille(chemin)
        self.familles: dict = g["familles"]
        self.famille_de: dict = g["codes"]
        self.libelles_grille: dict = g.get("libelles", {})  # nuances sans libellé dans les fichiers chargés
        self.libelles: dict[str, str] = {}
        for table, c, lib in (("brut_S335", "Code nuance de liste", "Nuance de liste"),
                              ("brut_S338", "Code nuance", "Nuance du candidat")):
            if _a(con, table):
                for code, texte in con.execute(
                    f'SELECT DISTINCT "{c}", "{lib}" FROM {table} WHERE coalesce("{c}", \'\') <> \'\' ORDER BY 1, 2'
                ).fetchall():
                    self.libelles.setdefault(code.strip(), (texte or "").strip())
        passage = passage or {}
        # Conseillers municipaux élus en 2026, aux deux tours : {commune: {clé: {nuances}}} (« » : non attribuée).
        self.municipales_chargees = any(_a(con, t) for t in ("brut_S333", "brut_S334"))
        self.municipaux: dict[str, dict[str, set[str]]] = {}
        for table in ("brut_S333", "brut_S334"):
            if not _a(con, table):
                continue
            for commune, nom, prenom, nuance in con.execute(
                f"SELECT CODCOM, NOMPSN, PREPSN, CODE_NUANCE_DE_LISTE FROM {table} WHERE CODCOM LIKE ?",
                [f"{departement}%"],
            ).fetchall():
                c = str(commune).strip().zfill(5)
                c = passage.get(c, c)
                self.municipaux.setdefault(c, {}).setdefault(cle(prenom, nom), set()).add((nuance or "").strip())
        # Députés élus au second tour de 2024 : {circonscription: {clé: nuance}}.
        self.legislatives_chargees = _a(con, "brut_S336")
        self.deputes: dict[str, dict[str, str]] = {}
        if self.legislatives_chargees:
            for k in range(1, 5):
                for circo, nuance, nom, prenom in con.execute(
                    f'SELECT "Code circonscription législative", "Nuance candidat {k}", "Nom candidat {k}", '
                    f'"Prénom candidat {k}" FROM brut_S336 WHERE coalesce("Elu {k}", \'\') <> \'\' '
                    f'AND "Code circonscription législative" LIKE ?', [f"{departement}%"]
                ).fetchall():
                    self.deputes.setdefault(str(circo).strip(), {})[cle(prenom, nom)] = (nuance or "").strip()
        # Sénateurs élus en 2026 (série 2) : {clé: nuance}.
        self.senatoriales_chargees = _a(con, "brut_S337")
        self.senateurs: dict[str, str] = {}
        self.senateurs_elus: list[tuple[str, str]] = []  # (prénom, nom), dans l'ordre alphabétique des noms
        if self.senatoriales_chargees:
            for nom, prenom, nuance in con.execute(
                "SELECT NOMPSN, PREPSN, CODE_NUA FROM brut_S337 WHERE ltrim(CODDPT, '0') = ltrim(?, '0') "
                "ORDER BY NOMPSN, PREPSN",
                [departement],
            ).fetchall():
                self.senateurs[cle(prenom, nom)] = (nuance or "").strip()
                self.senateurs_elus.append((prenom or "", nom or ""))

    # ------------------------------------------------------------------ rattachements
    def municipal(self, commune: str, prenom: str, nom: str) -> str | None:
        """Nuance de la liste sur laquelle l'élu a été élu en 2026 ; « » si non attribuée ; None si introuvable."""
        return _unique(self.municipaux.get(commune, {}).get(cle(prenom, nom), set()))

    def intercommunal(self, communes: list[str], prenom: str, nom: str) -> str | None:
        """Élu communautaire : sa nuance municipale, s'il n'est conseiller que dans une commune membre."""
        k = cle(prenom, nom)
        trouves = [self.municipaux[c][k] for c in communes if k in self.municipaux.get(c, {})]
        return _unique(trouves[0]) if len(trouves) == 1 else None

    def depute(self, circonscription: str, prenom: str, nom: str) -> str | None:
        return self.deputes.get(circonscription, {}).get(cle(prenom, nom))

    def senateur(self, prenom: str, nom: str) -> str | None:
        return self.senateurs.get(cle(prenom, nom))

    def majorite(self, commune: str) -> dict | None:
        """Nuance la plus représentée parmi les conseillers municipaux élus en 2026 ; None à égalité ou sans élu."""
        elus = self.municipaux.get(commune)
        if not elus:
            return None
        compte: dict[str, int] = {}
        for nuances in elus.values():
            for n in nuances:
                compte[n] = compte.get(n, 0) + 1
        haut = max(compte.values())
        premiers = sorted(n for n, v in compte.items() if v == haut)
        if len(premiers) > 1:
            return None
        return {**self.decrire(premiers[0]), "elus": haut, "total": sum(compte.values())}

    # ------------------------------------------------------------------ présentation
    def decrire(self, code: str | None) -> dict:
        """{nuance, libelle, famille, couleur} ; une nuance vide se dit « nuance non attribuée »."""
        if code is None:
            return {"nuance": None, "libelle": None, "famille": None, "famille_libelle": None, "couleur": None}
        famille = NON_ATTRIBUEE if code == "" else self.famille_de.get(code)
        libelle = ("Nuance non attribuée" if code == ""
                   else self.libelles.get(code) or self.libelles_grille.get(code) or code)
        f = self.familles.get(famille) or {}
        return {"nuance": code, "libelle": libelle, "famille": famille, "famille_libelle": f.get("libelle"),
                "couleur": f.get("couleur")}
