"""Axe « Anticiper » : ce qui vient, d'après les projections officielles de l'INSEE.

Omphale 2022 projette la population des départements et des régions de 2018 à 2070, selon plusieurs scénarios. L'INSEE
n'en publie aucune à la commune ni à l'intercommunalité : le prototype n'en estime pas. Une fiche de commune ou
d'intercommunalité montre la trajectoire de son département, nommée comme telle.

Populations légales (S324) : municipale, comptée à part et totale ; la population totale sert aux seuils
réglementaires.
"""

from __future__ import annotations

import re

from .chargement import existe
from .formats import formater

SCENARIOS = [("scenario_central", "central", "Scénario central"),
             ("population_basse", "basse", "Population basse"),
             ("population_haute", "haute", "Population haute")]
ANNEES_AGES = [2018, 2030, 2040, 2050, 2070]
# Scénarios des âges : le central, et les deux que l'INSEE construit pour encadrer la structure par âge.
SCENARIOS_AGES = [("Central", "central", "Scénario central"), ("Pop_agee", "agee", "Population âgée"),
                  ("Pop_jeune", "jeune", "Population jeune")]
GRAND_AGE = [("75 ans ou plus", 75), ("85 ans ou plus", 85)]
GROUPES_AGES = [("Moins de 20 ans", 0, 20), ("20 à 59 ans", 20, 60), ("60 à 74 ans", 60, 75), ("75 ans ou plus", 75, 200)]


def _colonnes_annees(con, table: str) -> list[int]:
    noms = [r[0] for r in con.execute(f"DESCRIBE {table}").fetchall()]
    return sorted(int(m.group(1)) for c in noms if (m := re.fullmatch(r"POP_(\d{4})", c)))


def scenarios(con, departement: str) -> dict[str, dict]:
    """{clé : {libelle, annees, valeurs}} ; valeurs en habitants (le fichier donne des milliers)."""
    if not existe(con, "brut_S322"):
        return {}
    annees = _colonnes_annees(con, "brut_S322")
    sortie = {}
    for motif, cle, libelle in SCENARIOS:
        ligne = con.execute(
            f"SELECT {', '.join(f'POP_{a}' for a in annees)} FROM brut_S322 WHERE DEP = ? AND fichier LIKE ?",
            [departement, f"%projections_scenario_{motif}.csv"]).fetchone()
        if ligne:
            sortie[cle] = {"libelle": libelle, "annees": annees,
                           "valeurs": [None if v in (None, "") else float(v) * 1000 for v in ligne]}
    return sortie


def _age_minimum(tranche: str) -> int:
    return int(re.match(r"\[(\d+)", tranche).group(1))


def ages(con, nom_departement: str) -> dict | None:
    """Âges projetés par scénario, pour quelques années repères : parts des grands groupes d'âges (scénario central),
    effectifs et parts des 75 et des 85 ans ou plus (trois scénarios)."""
    if not existe(con, "brut_S323"):
        return None
    annees = [a for a in ANNEES_AGES if a in _colonnes_annees(con, "brut_S323")]
    par_scenario = {}
    for motif, cle, libelle in SCENARIOS_AGES:
        lignes = con.execute(
            f"SELECT TRAGE, {', '.join(f'POP_{a}' for a in annees)} FROM brut_S323 WHERE ZONE = ? AND fichier LIKE ?",
            [nom_departement, f"%donnees_det_{motif}.csv"]).fetchall()
        if not lignes:
            continue
        totaux = [sum(float(r[i + 1] or 0) for r in lignes) for i in range(len(annees))]

        def effectifs(bas: int, haut: int = 200, lignes=lignes) -> list[float]:
            return [sum(float(r[i + 1] or 0) for r in lignes if bas <= _age_minimum(r[0]) < haut)
                    for i in range(len(annees))]

        par_scenario[cle] = {
            "libelle": libelle,
            "parts": {lib: [round(100 * e / t, 1) if t else None for e, t in zip(effectifs(bas, haut), totaux,
                                                                                   strict=True)]
                      for lib, bas, haut in GROUPES_AGES},
            "grand_age": {lib: {"effectifs": effectifs(bas),
                                "parts": [round(100 * e / t, 1) if t else None
                                          for e, t in zip(effectifs(bas), totaux, strict=True)]}
                          for lib, bas in GRAND_AGE},
        }
    if "central" not in par_scenario:
        return None
    return {"annees": annees, "parts": par_scenario["central"]["parts"], "scenarios": par_scenario}


def resume(scen: dict, age: dict | None, nom: str) -> dict | None:
    """Quelques repères, en phrases composées par modèle (RG30)."""
    central = scen.get("central")
    if not central:
        return None
    a = central["annees"]
    v = dict(zip(a, central["valeurs"], strict=True))
    reperes = [x for x in (2030, 2050, 2070) if x in v]
    phrases = [f"{nom} : {formater(v[a[0]])} habitants en {a[0]}, "
               + ", ".join(f"{formater(v[x])} en {x}" for x in reperes) + " dans le scénario central de l'INSEE."]
    basse, haute = scen.get("basse"), scen.get("haute")
    if basse and haute and reperes:
        fin = reperes[-1]
        i = a.index(fin)
        phrases.append(f"En {fin}, de {formater(basse['valeurs'][i])} à {formater(haute['valeurs'][i])} habitants "
                       "selon les scénarios de population basse et haute.")
    if age:
        vieux = age["parts"]["75 ans ou plus"]
        phrases.append(f"Part des 75 ans ou plus : {formater(vieux[0], 1)} % en {age['annees'][0]}, "
                       f"{formater(vieux[-1], 1)} % en {age['annees'][-1]} (scénario central).")
        sc = age.get("scenarios", {})
        if 2050 in age["annees"] and {"central", "agee", "jeune"} <= set(sc):
            i = age["annees"].index(2050)
            eff = {k: sc[k]["grand_age"]["85 ans ou plus"]["effectifs"][i] for k in ("central", "agee", "jeune")}
            bas, haut = sorted((eff["agee"], eff["jeune"]))
            phrases.append(f"Personnes de 85 ans ou plus en 2050 : {_nombre(eff['central'], -1)} dans le scénario "
                           f"central, de {_nombre(bas, -1)} à {_nombre(haut, -1)} selon les scénarios de population "
                           "jeune et âgée.")
    return {"departement": nom, "phrases": phrases}


NOTE_ECHELLE = ("L'INSEE ne projette la population qu'au département et à la région : aucune projection n'est "
                "estimée pour la commune ou l'intercommunalité.")


def vues(con, p) -> dict:
    """Vues « Projections » du thème Démographie, identiques pour tous les territoires du département."""
    from .vues.base import courbe, grille

    dep = p.departement
    scen = scenarios(con, dep.code)
    sortie: dict = {}
    if not scen:
        return sortie
    age = ages(con, dep.nom)
    lecture = " ".join(resume(scen, age, dep.nom)["phrases"])
    v_proj = courbe("projections", f"Projections de population : {dep.nom}", "S322", "habitants",
                    [{"nom": s["libelle"], "points": list(zip(s["annees"], s["valeurs"], strict=True))}
                     for s in scen.values()], lecture, [NOTE_ECHELLE, "Omphale 2022 ; population au 1er janvier, "
                                                        "arrondie au millier par l'INSEE."])
    vues_dep = [v_proj]
    if age and len(age.get("scenarios", {})) == 3:
        vues_dep.append(vieillissement(age, dep.nom))
    if age:
        lignes = [{"libelle": lib, "cellules": [{"texte": f"{formater(x, 1)} %" if x is not None else "—",
                                                  "etat": "valeur" if x is not None else "non_diffuse"}
                                                 for x in parts]}
                  for lib, parts in age["parts"].items()]
        vues_dep.append(grille("ages_projetes", f"Âges de la population projetés : {dep.nom}", "S323", None,
                               ["Âge"] + [str(a) for a in age["annees"]], lignes,
                               "Répartition de la population par grands groupes d'âges, scénario central.",
                               [NOTE_ECHELLE]))
    for t in p.tous:
        sortie[t.cle] = [dict(v) for v in vues_dep]
    return sortie


def _nombre(v: float, decimales: int) -> str:
    """Effectif arrondi à la dizaine (décimales -1), comme le publie l'INSEE ; sinon nombre à la française."""
    return formater(round(v, -1), 0) if decimales == -1 else formater(v, decimales)


NOTE_INCERTITUDE = ("Des hypothèses de l'INSEE sur la fécondité, l'espérance de vie et les migrations, pas une "
                    "prévision ; l'incertitude grandit avec l'horizon, surtout au-delà de 2050. Les personnes qui "
                    "auront 75 ans en 2050 sont déjà nées : c'est la partie la plus sûre de ces projections.")


def vieillissement(age: dict, nom: str) -> dict:
    """Le grand âge en éventail : effectifs et parts des 75 et 85 ans ou plus, scénario central, entre les scénarios
    « population jeune » et « population âgée »."""
    from .vues.base import grille

    sc = age["scenarios"]
    lignes = []
    for lib, _ in GRAND_AGE:
        for mesure, unite, dec in (("effectifs", "personnes", -1), ("parts", "%", 1)):
            cellules = []
            for i, _a in enumerate(age["annees"]):
                c = sc["central"]["grand_age"][lib][mesure][i]
                autres = sorted(sc[k]["grand_age"][lib][mesure][i] for k in ("agee", "jeune"))
                suffixe = " %" if unite == "%" else ""
                texte = f"{_nombre(c, dec)}{suffixe}"
                if i and autres[0] != autres[1]:
                    texte += f" ({_nombre(autres[0], dec)} à {_nombre(autres[1], dec)}{suffixe})"
                cellules.append({"texte": texte, "etat": "valeur"})
            lignes.append({"libelle": lib, "precision": "effectif" if mesure == "effectifs" else "part de la population",
                           "cellules": cellules})
    return grille("vieillissement", f"Grand âge projeté : {nom}", "S323", None,
                  ["Âge"] + [str(a) for a in age["annees"]], lignes,
                  "Scénario central ; entre parenthèses, de l'un à l'autre des scénarios « population jeune » et "
                  "« population âgée », que l'INSEE construit pour encadrer la structure par âge.",
                  [NOTE_INCERTITUDE, NOTE_ECHELLE, "Effectifs arrondis à la dizaine."])


def populations_legales(con, p) -> dict:
    """Populations légales d'une commune : municipale, comptée à part, totale, et à quoi sert chacune."""
    if not existe(con, "brut_S324"):
        return {}
    millesime = con.execute("SELECT max(TIME_PERIOD) FROM brut_S324").fetchone()[0]
    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
    valeurs: dict[str, dict[str, float]] = {}
    for geo, mesure, v in con.execute(
        "SELECT GEO, POPREF_MEASURE, TRY_CAST(OBS_VALUE AS DOUBLE) FROM brut_S324 "
        "WHERE GEO_OBJECT = 'COM' AND TIME_PERIOD = ?", [millesime]
    ).fetchall():
        valeurs.setdefault(passage.get(geo, geo), {})[mesure] = v
    sortie: dict = {}
    for t in p.communes:
        x = valeurs.get(t.code)
        if not x or x.get("PTOT") is None:
            continue
        lignes = [{"libelle": "Population municipale", "valeur_texte": formater(x.get("PMUN"))},
                  {"libelle": "Population comptée à part", "valeur_texte": formater(x.get("PCAP"))},
                  {"libelle": "Population totale", "valeur_texte": formater(x.get("PTOT"))}]
        sortie[t.cle] = [{"id": "populations_legales", "type": "faits", "titre": "Populations légales",
                          "source": "S324", "periode": millesime, "lecture": None, "lignes": lignes,
                          "notes": ["La population municipale sert aux statistiques ; la population totale, qui "
                                    "ajoute les personnes comptées à part (étudiants, internes, personnes en "
                                    "communauté ailleurs), sert aux seuils réglementaires."]}]
    return sortie
