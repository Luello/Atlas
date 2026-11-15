"""Lecture par quartier (F-FIC-10) : quelques indicateurs du recensement par IRIS, pour les communes découpées.

Les IRIS sont des quartiers d'environ 2 000 habitants. Leurs chiffres sont des estimations du recensement sur de
petits effectifs : un taux dont la base compte moins de 20 personnes, logements ou familles n'est pas publié (RG16),
et un taux calculé sur moins de 200 est signalé comme indicatif (RG41). Les quartiers sont listés par ordre
alphabétique, jamais classés (RG20).
"""

from __future__ import annotations

from ..formats import formater
from ..regles import fiabilite_recensement
from .base import Portee, _a_colonnes, grille, libelles_metadonnees

SEUIL_DIFFUSION = 20
COLONNES = ["Population", "Moins de 20 ans", "65 ans ou plus", "Chômage des 15-64 ans", "Locataires du parc social",
            "Logements vacants", "Familles monoparentales"]


def _valeurs(con, table: str, colonnes: list[str], filtres: str) -> dict:
    """{(code IRIS, modalités…): valeur} pour les IRIS du département pilote."""
    sortie = {}
    for r in con.execute(
        f"SELECT GEO, {', '.join(colonnes)}, TRY_CAST(OBS_VALUE AS DOUBLE) FROM {table} "
        f"WHERE GEO_OBJECT = 'IRIS' AND {filtres}"
    ).fetchall():
        sortie[tuple(r[:-1])] = r[-1]
    return sortie


def _taux(num: float | None, den: float | None) -> dict:
    if num is None or den is None:
        return {"texte": "—", "etat": "non_diffuse"}
    if den < SEUIL_DIFFUSION:
        return {"texte": "non diffusé", "etat": "non_diffuse"}
    texte = f"{formater(100 * num / den, 1)} %"
    if fiabilite_recensement(den) == "C":  # base de moins de 200 : indicatif
        return {"texte": texte + " *", "etat": "valeur"}
    return {"texte": texte, "etat": "valeur"}


def vues_quartiers(con, p: Portee) -> dict:
    if not all(_a_colonnes(con, t, "GEO", "OBS_VALUE") for t in ("brut_S325", "brut_S326", "brut_S327", "brut_S328")):
        return {}
    dep = p.departement.code
    pop = _valeurs(con, "brut_S325", ["AGE"], f"left(GEO, 2) = '{dep}' AND AGE IN ('_T', 'Y_LT20', 'Y_GE65')")
    log = _valeurs(con, "brut_S326", ["OCS", "TSH"], f"left(GEO, 2) = '{dep}'")
    emp = _valeurs(con, "brut_S327", ["EMPSTA_ENQ"], f"left(GEO, 2) = '{dep}' AND EMPSTA_ENQ IN ('1T2', '2')")
    fam = _valeurs(con, "brut_S328", ["TFN"], f"left(GEO, 2) = '{dep}' AND TFN IN ('_T', '1')")
    noms = libelles_metadonnees("S325", "GEO")
    periode = con.execute("SELECT max(TIME_PERIOD) FROM brut_S325").fetchone()[0]
    par_commune: dict[str, list[str]] = {}
    for (code, age), _v in pop.items():
        if age == "_T":
            par_commune.setdefault(code[:5], []).append(code)

    def ligne(iris: list[str], libelle: str) -> dict:
        def somme(d: dict, *cle) -> float | None:
            vals = [d.get((i, *cle)) for i in iris]
            return None if any(v is None for v in vals) else sum(vals)

        population = somme(pop, "_T")
        cellules = [
            {"texte": formater(round(population)) if population is not None else "—",
             "etat": "valeur" if population is not None else "non_diffuse"},
            _taux(somme(pop, "Y_LT20"), population),
            _taux(somme(pop, "Y_GE65"), population),
            _taux(somme(emp, "2"), somme(emp, "1T2")),
            _taux(somme(log, "DW_MAIN", "221"), somme(log, "DW_MAIN", "_T")),
            _taux(somme(log, "DW_VAC", "_T"), somme(log, "_T", "_T")),
            _taux(somme(fam, "1"), somme(fam, "_T")),
        ]
        return {"libelle": libelle, "cellules": cellules}

    sortie: dict = {}
    for t in p.communes:
        iris = sorted(par_commune.get(t.code, []))
        if len(iris) < 2:
            continue
        lignes = [ligne([i], noms.get(i, i)) for i in sorted(iris, key=lambda i: noms.get(i, i))]
        lignes.append(ligne(iris, f"Ensemble de {t.nom}"))
        sortie[t.cle] = [grille(
            "quartiers", "Par quartier (IRIS)", "S325", periode, ["Quartier"] + COLONNES, lignes,
            f"{formater(len(iris))} quartiers IRIS, par ordre alphabétique ; la dernière ligne réunit la commune.",
            ["Estimations du recensement sur de petits effectifs : à lire avec prudence. « non diffusé » : moins de "
             f"{SEUIL_DIFFUSION} personnes, logements ou familles à la base du taux ; « * » : moins de 200, valeur "
             "indicative.",
             "Chômage au sens du recensement (personnes qui se déclarent au chômage), différent du taux de chômage "
             "localisé de l'INSEE. Locataires du parc social : part des résidences principales. Familles "
             "monoparentales : part des familles.",
             "Un IRIS d'activité ou « divers » (zone d'activités, grand parc) compte peu d'habitants : ses taux sont "
             "souvent non diffusés."])]
    return sortie
