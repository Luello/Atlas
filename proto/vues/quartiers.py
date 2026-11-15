"""Lecture par quartier (F-FIC-10) : indicateurs du recensement et de Filosofi par IRIS, en tableau et en carte, pour
les communes découpées.

Les IRIS sont des quartiers d'environ 2 000 habitants. Leurs chiffres sont des estimations sur de petits effectifs :
un taux du recensement dont la base compte moins de 20 personnes, logements ou familles n'est pas publié (RG16), et
un taux calculé sur moins de 200 est signalé comme indicatif (RG41). Pour Filosofi, les codes de l'INSEE (« ns »,
« nd », « s ») sont repris tels quels (RG42). Les quartiers sont listés par ordre alphabétique, jamais classés (RG20) ;
la carte montre une répartition entre les quartiers d'une même commune, sans rang.
"""

from __future__ import annotations

import json

from .. import cartographie
from ..chargement import existe
from ..formats import formater
from ..regles import fiabilite_recensement
from .base import Portee, _a_colonnes, grille, libelles_metadonnees

SEUIL_DIFFUSION = 20
LARGEUR_CARTE = 640
# (identifiant, libellé, unité, décimales)
INDICATEURS = [
    ("population", "Population", "habitants", 0),
    ("jeunes", "Moins de 20 ans", "%", 1),
    ("ages", "65 ans ou plus", "%", 1),
    ("chomage", "Chômage des 15-64 ans", "%", 1),
    ("social", "Locataires du parc social", "%", 1),
    ("vacants", "Logements vacants", "%", 1),
    ("monoparentales", "Familles monoparentales", "%", 1),
    ("niveau_vie", "Niveau de vie médian", "€ par an", 0),
    ("pauvrete", "Taux de pauvreté", "%", 1),
]
CODES_FILOSOFI = {"ns": "non significatif", "nd": "non disponible", "s": "secret statistique"}


def _valeurs(con, table: str, colonnes: list[str], filtres: str) -> dict:
    """{(code IRIS, modalités…): valeur} pour les IRIS du département pilote."""
    return {tuple(r[:-1]): r[-1] for r in con.execute(
        f"SELECT GEO, {', '.join(colonnes)}, TRY_CAST(OBS_VALUE AS DOUBLE) FROM {table} "
        f"WHERE GEO_OBJECT = 'IRIS' AND {filtres}").fetchall()}


def _taux(num: float | None, den: float | None) -> dict:
    """{v, etat, indicatif} d'un taux du recensement."""
    if num is None or den is None:
        return {"v": None, "etat": "non_diffuse", "mot": "non disponible"}
    if den < SEUIL_DIFFUSION:
        return {"v": None, "etat": "non_diffuse", "mot": "non diffusé"}
    return {"v": 100 * num / den, "etat": "valeur", "indicatif": fiabilite_recensement(den) == "C"}


def _filosofi(brut: str | None) -> dict:
    texte = (brut or "").strip()
    if texte in CODES_FILOSOFI:
        return {"v": None, "etat": "secret" if texte == "s" else "non_diffuse", "mot": CODES_FILOSOFI[texte]}
    try:
        return {"v": float(texte.replace(",", ".")), "etat": "valeur"}
    except ValueError:
        return {"v": None, "etat": "non_diffuse", "mot": "non disponible"}


def _cellule(x: dict, decimales: int, unite: str) -> dict:
    if x["v"] is None:
        return {"texte": x["mot"], "etat": x["etat"]}
    texte = formater(x["v"], decimales) + (" %" if unite == "%" else " €" if unite.startswith("€") else "")
    return {"texte": texte + (" *" if x.get("indicatif") else ""), "etat": "valeur"}


def carte(con, iris: list[str], noms: dict, mesures: dict[str, dict[str, dict]],
          general: dict | None = None) -> dict | None:
    """Fond des quartiers d'une commune et classes de chaque indicateur, établies entre ses quartiers.

    `general` : cadre du fond du département ; la carte porte alors la transformation qui pose ses quartiers à leur
    place sur ce fond (la carte d'accueil s'y rapproche de la commune sans changer de dessin)."""
    if not existe(con, "brut_S330"):
        return None
    contours = {c: json.loads(g) for c, g in con.execute(
        "SELECT code_iris, geometrie FROM brut_S330 WHERE code_iris IN (SELECT unnest(?))", [iris]).fetchall()}
    if len(contours) < 2:
        return None
    fond = cartographie.construire_fond(contours, dict.fromkeys(contours, "commune"), LARGEUR_CARTE)
    couches = []
    for ident, libelle, unite, dec in INDICATEURS:
        if unite == "habitants":  # un effectif ne se cartographie pas en aplat (F-CAR-02) : il reste au tableau
            continue
        vals = {c: mesures[c][ident] for c in contours if c in mesures}
        nums = [x["v"] for x in vals.values() if x["v"] is not None]
        if len(nums) < 4:
            continue
        seuils = cartographie.seuils_quantiles(nums, dec, 4 if len(nums) < 15 else 5)
        noms_classes = cartographie.libelles_classes(seuils, dec, False)
        teintes = [cartographie.SEQUENTIELLE[round(i * 4 / max(len(noms_classes) - 1, 1))]
                   for i in range(len(noms_classes))]
        valeurs = {}
        for c, x in vals.items():
            if x["v"] is None:
                valeurs[c] = {"m": x["mot"]}
            else:
                valeurs[c] = {"k": cartographie.classer(x["v"], seuils),
                              "t": formater(x["v"], dec) + (" %" if unite == "%" else f" {unite}")}
        couches.append({"id": ident, "titre": libelle, "unite": unite,
                        "classes": [{"libelle": n, "teinte": t} for n, t in zip(noms_classes, teintes, strict=True)],
                        "valeurs": valeurs})
    if not couches:
        return None
    transformation = (cartographie.superposition(cartographie.cadre(contours, LARGEUR_CARTE), general)
                      if general else None)
    return {"viewBox": fond["viewBox"], "largeur": fond["largeur"], "hauteur": fond["hauteur"],
            "contour": fond["departement"], "transformation": transformation,
            "quartiers": [{"c": c, "n": noms.get(c, c), "d": g["d"]} for c, g in sorted(fond["communes"].items())],
            "couches": couches}


def vues_quartiers(con, p: Portee) -> dict:
    if not all(_a_colonnes(con, t, "GEO", "OBS_VALUE") for t in ("brut_S325", "brut_S326", "brut_S327", "brut_S328")):
        return {}
    dep = p.departement.code
    pop = _valeurs(con, "brut_S325", ["AGE"], f"left(GEO, 2) = '{dep}' AND AGE IN ('_T', 'Y_LT20', 'Y_GE65')")
    log = _valeurs(con, "brut_S326", ["OCS", "TSH"], f"left(GEO, 2) = '{dep}'")
    emp = _valeurs(con, "brut_S327", ["EMPSTA_ENQ"], f"left(GEO, 2) = '{dep}' AND EMPSTA_ENQ IN ('1T2', '2')")
    fam = _valeurs(con, "brut_S328", ["TFN"], f"left(GEO, 2) = '{dep}' AND TFN IN ('_T', '1')")
    filo = ({r[0]: (r[1], r[2]) for r in con.execute(
        "SELECT IRIS, DISP_MED21, DISP_TP6021 FROM brut_S329 WHERE left(IRIS, 2) = ?", [dep]).fetchall()}
            if _a_colonnes(con, "brut_S329", "IRIS", "DISP_MED21", "DISP_TP6021") else {})
    noms = libelles_metadonnees("S325", "GEO")
    periode = con.execute("SELECT max(TIME_PERIOD) FROM brut_S325").fetchone()[0]
    general = (cartographie.cadre({c: json.loads(g) for c, g in con.execute(
        "SELECT code, geometrie FROM brut_S002").fetchall()}) if existe(con, "brut_S002") else None)
    par_commune: dict[str, list[str]] = {}
    for (code, age), _v in pop.items():
        if age == "_T":
            par_commune.setdefault(code[:5], []).append(code)

    def mesures(iris: list[str]) -> dict[str, dict]:
        def somme(d: dict, *cle) -> float | None:
            vals = [d.get((i, *cle)) for i in iris]
            return None if any(v is None for v in vals) else sum(vals)

        population = somme(pop, "_T")
        m = {
            "population": ({"v": round(population), "etat": "valeur"} if population is not None
                           else {"v": None, "etat": "non_diffuse", "mot": "non disponible"}),
            "jeunes": _taux(somme(pop, "Y_LT20"), population),
            "ages": _taux(somme(pop, "Y_GE65"), population),
            "chomage": _taux(somme(emp, "2"), somme(emp, "1T2")),
            "social": _taux(somme(log, "DW_MAIN", "221"), somme(log, "DW_MAIN", "_T")),
            "vacants": _taux(somme(log, "DW_VAC", "_T"), somme(log, "_T", "_T")),
            "monoparentales": _taux(somme(fam, "1"), somme(fam, "_T")),
        }
        if len(iris) == 1 and filo:
            med, tp = filo.get(iris[0], (None, None))
            m["niveau_vie"], m["pauvrete"] = _filosofi(med), _filosofi(tp)
        return m

    sortie: dict = {}
    for t in p.communes:
        iris = sorted(par_commune.get(t.code, []))
        if len(iris) < 2:
            continue
        par_iris = {i: mesures([i]) for i in iris}
        ensemble = mesures(iris)
        colonnes = [x for x in INDICATEURS if x[0] in ensemble or any(x[0] in m for m in par_iris.values())]

        def ligne(libelle: str, m: dict, cols=colonnes) -> dict:
            return {"libelle": libelle,
                    "cellules": [_cellule(m[i], d, u) if i in m else {"texte": "—", "etat": "non_diffuse"}
                                 for i, _, u, d in cols]}

        lignes = [ligne(noms.get(i, i), par_iris[i]) for i in sorted(iris, key=lambda i: noms.get(i, i))]
        lignes.append(ligne(f"Ensemble de {t.nom}", ensemble))
        notes = ["Estimations sur de petits effectifs : à lire avec prudence. « non diffusé » : moins de "
                 f"{SEUIL_DIFFUSION} personnes, logements ou familles à la base du taux ; « * » : moins de 200, valeur "
                 "indicative.",
                 "Chômage au sens du recensement (personnes qui se déclarent au chômage), différent du taux de chômage "
                 "localisé de l'INSEE. Locataires du parc social : part des résidences principales. Familles "
                 "monoparentales : part des familles."]
        if filo:
            notes.append("Niveau de vie médian et taux de pauvreté : Filosofi (INSEE), revenus disponibles ; codes de "
                         "l'INSEE repris tels quels (non significatif, non disponible, secret). La ligne de la "
                         "commune n'en a pas : ces valeurs ne s'additionnent pas d'un quartier à l'autre.")
        vues = [grille("quartiers", "Par quartier (IRIS)", "S325", periode, ["Quartier"] + [c[1] for c in colonnes],
                       lignes, f"{formater(len(iris))} quartiers IRIS, par ordre alphabétique ; la dernière ligne "
                       "réunit la commune.", notes)]
        fond = carte(con, iris, noms, par_iris, general)
        if fond:
            vues.append({"id": "carte_quartiers", "type": "carte_quartiers", "titre": "Carte des quartiers",
                         "source": "S330", "periode": None, "lecture": None,
                         "notes": ["Classes établies entre les quartiers de la commune : une couleur ne se compare pas "
                                   "d'une commune à l'autre. Hachures : valeur non diffusée ou secrète.",
                                   "Valeurs du tableau ci-dessus ; contours IGN et INSEE."], **fond})
        sortie[t.cle] = vues
    return sortie
