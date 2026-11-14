"""Vues détaillées par thème : séries et répartitions tirées des fichiers déjà acquis.

Le registre des indicateurs décrit les valeurs comparées entre communes ; ces vues n'y ajoutent aucun
indicateur. Elles montrent ce que les mêmes fichiers disent de plus sur un territoire : l'évolution dans le
temps et le détail d'une valeur. Elles suivent les mêmes règles : valeur du producteur reprise telle quelle,
secret repris tel quel (RG42), non-diffusion sous 20 cas (RG16), fiabilité selon l'effectif (RG41), libellés
des métadonnées du producteur, phrases par modèles (RG30), aucune liste classée par valeur (RG20).

Les années viennent des données, jamais d'une date écrite en dur. Une vue dont le fichier ou les colonnes
manquent n'est pas produite : le thème affiche alors ce qui reste.
"""

from __future__ import annotations

import csv
import json
import re
import unicodedata
from dataclasses import dataclass

import duckdb

from . import acteurs, anticiper
from .acquisition import contrat, lire_verrou
from .anomalies import ruptures
from .chargement import _colonne, colonnes, existe, filtre_ofgl, lire_tableur
from .config import CONFIG
from .entrepot import q
from .fichiers import lire_texte
from .formats import formater
from .indicateurs import nombre
from .regles import MOTS_FIABILITE, fiabilite_recensement

# Thèmes du registre V1 dans son ordre, chacun avec la question à laquelle sa page répond.
THEMES = [
    ("Démographie", "Combien sont les habitants, et comment la population évolue-t-elle ?"),
    ("Revenus et social", "De quoi vivent les ménages, et quels écarts de niveau de vie ?"),
    ("Emploi et économie", "Quels emplois et quelle activité sur le territoire ?"),
    ("Logement", "Quel parc de logements, pour quels occupants ?"),
    ("Foncier", "Quels espaces ont été consommés, et pour quoi ?"),
    ("Équipements et services", "Quels services trouve-t-on sur place ?"),
    ("Santé", "Quel accès aux soins de proximité ?"),
    ("Éducation", "Quelle offre scolaire et quelle réussite ?"),
    ("Sécurité", "Quels faits de délinquance enregistrés ?"),
    ("Environnement et risques", "À quels risques et quelles évolutions du climat faire face ?"),
    ("Énergie", "Quelles consommations et quelles productions d'énergie ?"),
    ("Mobilités", "Comment se déplace-t-on ?"),
    ("Numérique", "Quelle couverture en très haut débit ?"),
    ("Finances locales", "Quels moyens et quelles marges pour la collectivité ?"),
    ("Contexte territorial", "Dans quels ensembles le territoire s'inscrit-il ?"),
    ("Acteurs et gouvernance", "Qui décide sur le territoire, et avec quels dispositifs ?"),
]
OBJET_MELODI = {"commune": "COM", "epci": "EPCI", "departement": "DEP"}
TRANCHES_AGE = [
    ("Moins de 15 ans", 0, 15),
    ("15 à 29 ans", 15, 30),
    ("30 à 44 ans", 30, 45),
    ("45 à 59 ans", 45, 60),
    ("60 à 74 ans", 60, 75),
    ("75 ans ou plus", 75, 101),
]
TOTAUX_LOGEMENT = ("TDW", "L_STAY", "CARS", "CARPARK", "NOR", "TSH", "BUILD_END", "NRG_SRC")
# Découpages des résidences principales. Ne pas mêler les modalités qui se recouvrent (Locataire, C_GE1, Y_LT2021…).
DECOUPAGES_LOGEMENT = [
    (
        "statut",
        "Statut d'occupation",
        "TSH",
        ["100", "211", "221", "212_222", "300"],
        {
            "211": "Locataire du parc privé (vide)",
            "221": "Locataire du parc social (vide)",
            "212_222": "Locataire d'un meublé",
        },
    ),
    ("pieces", "Taille des logements", "NOR", ["R1", "R2", "R3", "R4", "R_GE5"], {}),
    (
        "anciennete",
        "Époque de construction",
        "BUILD_END",
        ["Y_LT1919", "Y1919T1945", "Y1946T1970", "Y1971T1990", "Y1991T2005", "Y2006TAAAA"],
        {"Y2006TAAAA": "Depuis 2006"},
    ),
    (
        "chauffage",
        "Énergie de chauffage",
        "NRG_SRC",
        ["TOWN_GAS", "ELC", "OIL", "BOT_GAS", "OTH"],
        {
            "TOWN_GAS": "Gaz de ville ou réseau de chaleur",
            "ELC": "Électricité",
            "OIL": "Fioul",
            "BOT_GAS": "Gaz en bouteilles ou en citerne",
            "OTH": "Autres (bois, solaire, géothermie…)",
        },
    ),
    ("emmenagement", "Ancienneté d'emménagement", "L_STAY", ["Y_LT2", "Y2T4", "Y5T9", "Y10T19", "Y20T29", "Y_GE30"], {}),
    (
        "voitures",
        "Voitures des ménages",
        "CARS",
        ["C0", "C1", "C_GE2"],
        {"C0": "Aucune voiture", "C1": "Une voiture", "C_GE2": "Deux voitures ou plus"},
    ),
]
DESTINATIONS = [
    ("hab", "Habitat"),
    ("act", "Activité"),
    ("mix", "Mixte"),
    ("rou", "Routes"),
    ("fer", "Voies ferrées"),
    ("inc", "Destination inconnue"),
]
REVENU = [
    ("S_EI_DI", "Revenus d'activité"),
    ("S_RET_PEN_DI", "Retraites et pensions"),
    ("S_INC_ASS_DI", "Revenus du patrimoine"),
    ("S_SOC_BEN_DI", "Prestations sociales"),
    ("S_DIR_TAX_DI", "Impôts directs"),
]
AGREGATS = [
    ("depenses_fonctionnement", "Dépenses de fonctionnement"),
    ("recettes_fonctionnement", "Recettes de fonctionnement"),
    ("epargne_brute", "Épargne brute"),
]


def slug_theme(theme: str) -> str:
    t = unicodedata.normalize("NFD", theme).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


@dataclass(frozen=True)
class Territoire:
    type: str
    code: str
    nom: str

    @property
    def cle(self) -> tuple[str, str]:
        return (self.type, self.code)


@dataclass
class Portee:
    """Territoires à publier, le département pilote servant de référence."""

    communes: list[Territoire]
    epci: list[Territoire]
    departement: Territoire
    membres: dict[str, list[str]]  # code d'EPCI -> codes de ses communes
    population: dict[tuple[str, str], float]

    @property
    def tous(self) -> list[Territoire]:
        return [*self.communes, *self.epci, self.departement]

    def communes_de(self, t: Territoire) -> list[str]:
        if t.type == "commune":
            return [t.code]
        if t.type == "epci":
            return self.membres[t.code]
        return [c.code for c in self.communes]


def portee(con: duckdb.DuckDBPyConnection, cfg=CONFIG) -> Portee:
    dep = cfg.departement_pilote
    lignes = con.execute(
        "SELECT code, nom, epci, population FROM ref_communes WHERE departement = ? ORDER BY code", [dep]
    ).fetchall()
    communes = [Territoire("commune", c, n) for c, n, _, _ in lignes]
    codes_epci = sorted({e for _, _, e, _ in lignes if e})
    noms = dict(con.execute("SELECT code, nom FROM ref_epci").fetchall())
    membres = {e: [c for c, _, x, _ in lignes if x == e] for e in codes_epci}
    population = {("commune", c): p or 0 for c, _, _, p in lignes}
    population |= dict((("epci", e), sum(population["commune", c] for c in m)) for e, m in membres.items())
    population["departement", dep] = sum(population["commune", c] for c, *_ in lignes)
    nom_dep = con.execute("SELECT nom FROM ref_departements WHERE code = ?", [dep]).fetchone()[0]
    return Portee(
        communes,
        [Territoire("epci", e, noms[e]) for e in codes_epci],
        Territoire("departement", dep, nom_dep),
        membres,
        population,
    )


# ------------------------------------------------------------------------- lecture


def libelles_metadonnees(sid: str, dimension: str, cfg=CONFIG) -> dict[str, str]:
    """Libellés des modalités, lus dans le fichier de métadonnées du producteur."""
    sortie: dict[str, str] = {}
    for chemin in sorted((cfg.brutes / sid).glob("*_metadata.csv")):
        with open(chemin, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter=";"):
                if r["COD_VAR"] == dimension:
                    sortie[r["COD_MOD"]] = r["LIB_MOD"]
    return sortie


def _a_colonnes(con, table: str, *noms: str) -> bool:
    if not existe(con, table):
        return False
    presentes = {c.upper() for c in colonnes(con, table)}
    return all(n.upper() in presentes for n in noms)


def _filtre(filtres: dict) -> str:
    morceaux = []
    for dim, mod in filtres.items():
        liste = mod if isinstance(mod, list | tuple) else [mod]
        morceaux.append(f'"{dim}" IN ({", ".join(repr(str(m)) for m in liste)})')
    return " AND ".join(morceaux) or "TRUE"


def melodi(con, table: str, p: Portee, filtres: dict, par: list[str], conf: bool = False) -> dict:
    """Valeurs d'un jeu Melodi pour les territoires publiés et pour la France :
    {(type, code): {(modalités de `par`): valeur, ou None si le producteur ne la diffuse pas}}."""
    # Selon les jeux, le pays est « F » (France) ou seulement « FM » (France métropolitaine).
    cibles = [(OBJET_MELODI[t.type], t.code, t.type) for t in p.tous] + [
        ("FRANCE", "F", "france"),
        ("FRANCE", "FM", "france"),
    ]
    con.execute("CREATE OR REPLACE TEMP TABLE _cibles (objet VARCHAR, geo VARCHAR, type VARCHAR)")
    con.executemany("INSERT INTO _cibles VALUES (?,?,?)", cibles)
    choix = ", ".join(f't."{d}"' for d in par)
    secret = "CONF_STATUS" if conf else "NULL"
    lignes = con.execute(f"""SELECT c.type, c.geo, {choix}, TRY_CAST(t.OBS_VALUE AS DOUBLE), {secret}
                             FROM {table} t JOIN _cibles c ON c.objet = t.GEO_OBJECT AND c.geo = t.GEO
                             WHERE {_filtre(filtres)}""").fetchall()
    sortie: dict = {}
    for ligne in lignes:
        typ, geo, *cles, val, st = ligne
        sortie.setdefault((typ, geo), {})[tuple(cles)] = (None, "secret") if st == "C" else (val, None)
    return sortie


def derniere_periode(con, table: str) -> str:
    return con.execute(f"SELECT max(TIME_PERIOD) FROM {table}").fetchone()[0]


def additionner(valeurs: dict[str, float | None], codes: list[str]) -> float | None:
    """Somme de communes ; incalculable dès qu'une commune manque, pour ne pas publier un total partiel."""
    vals = [valeurs.get(c) for c in codes]
    return None if any(v is None for v in vals) else sum(vals)


# ------------------------------------------------------------------------- mise en forme des vues


def vue_absente(ident: str, titre: str, etat: str, raison: str, source: str) -> dict:
    return {"id": ident, "type": "etat", "titre": titre, "etat": etat, "raison": raison, "source": source}


def fiabilite_effectif(effectif: float) -> str:
    return fiabilite_recensement(effectif) or "A"


def repartition(
    ident: str,
    titre: str,
    source: str,
    periode: str,
    cats: list[tuple[str, str]],
    valeurs: dict,
    refs: list[tuple[str, dict]],
    total: float | None = None,
    unite: str = "logements",
    recensement: bool = True,
) -> dict:
    """Répartition en parts, comparée aux références. Sous 20 cas, rien n'est publié (RG16)."""
    somme = total if total is not None else sum(v for k, _ in cats if (v := valeurs.get(k)) is not None)
    if somme < CONFIG.denominateur_non_diffusion:
        return vue_absente(
            ident,
            titre,
            "non_diffuse_maille",
            f"Moins de {CONFIG.denominateur_non_diffusion} cas : le détail n'est pas publié.",
            source,
        )
    lignes, indicatifs = [], 0
    for cle, libelle in cats:
        v = valeurs.get(cle)
        if v is None:
            continue
        ligne = {
            "libelle": libelle,
            "valeur": round(v, 1),
            "valeur_texte": formater(v),
            "mesure": round(v / somme * 100, 1),
            "mesure_texte": formater(v / somme * 100, 1),
            "refs": [],
        }
        if recensement:
            ligne["fiabilite"] = fiabilite_effectif(v)
            ligne["fiabilite_mot"] = MOTS_FIABILITE[ligne["fiabilite"]]
            indicatifs += ligne["fiabilite"] == "C"
        for nom, ref in refs:
            s = sum(x for k, _ in cats if (x := ref.get(k)) is not None)
            if s and ref.get(cle) is not None:
                ligne["refs"].append(
                    {"nom": nom, "mesure": round(ref[cle] / s * 100, 1), "mesure_texte": formater(ref[cle] / s * 100, 1)}
                )
        lignes.append(ligne)
    if not lignes:
        return vue_absente(
            ident, titre, "hors_couverture", "Ce territoire n'apparaît pas dans le fichier du producteur.", source
        )
    grande = max(lignes, key=lambda x: x["mesure"])
    ref = next(iter(grande["refs"]), None)
    lecture = f"{grande['libelle']} : {grande['mesure_texte']} %"
    lecture += f", contre {ref['mesure_texte']} % pour {ref['nom']}." if ref else "."
    notes = []
    if indicatifs:
        verbe = "reposent" if indicatifs > 1 else "repose"
        notes.append(
            f"{indicatifs} valeur{'s' if indicatifs > 1 else ''} sur {len(lignes)} {verbe} sur moins de "
            "200 logements ou personnes : ordre de grandeur seulement."
        )
    return {
        "id": ident,
        "type": "repartition",
        "titre": titre,
        "source": source,
        "periode": periode,
        "unite": "%",
        "unite_valeur": unite,
        "lecture": lecture,
        "lignes": lignes,
        "notes": notes,
        "total_texte": formater(somme),
        "references": [n for n, _ in refs],
    }


def courbe(
    ident: str,
    titre: str,
    source: str,
    unite: str,
    series: list[dict],
    lecture: str,
    notes: list[str] | None = None,
    decimales: int = 0,
) -> dict:
    annees = sorted({x for s in series for x, _ in s["points"]})
    return {
        "id": ident,
        "type": "courbe",
        "titre": titre,
        "source": source,
        "unite": unite,
        "lecture": lecture,
        "notes": notes or [],
        "periode": f"{annees[0]}-{annees[-1]}" if annees else None,
        "annees": annees,
        "series": [
            {
                "nom": s["nom"],
                "points": [
                    [x, None if y is None else round(y, 3), formater(y, decimales) if y is not None else s.get("absent")]
                    for x, y in s["points"]
                ],
            }
            for s in series
        ],
    }


def empilees(
    ident: str,
    titre: str,
    source: str,
    unite: str,
    periodes: list[str],
    cats: list[tuple[str, list[float]]],
    lecture: str,
    notes: list[str] | None = None,
    decimales: int = 0,
) -> dict:
    cats = [(n, v) for n, v in cats if any(x for x in v)]
    return {
        "id": ident,
        "type": "empilees",
        "titre": titre,
        "source": source,
        "unite": unite,
        "lecture": lecture,
        "notes": notes or [],
        "periode": f"{periodes[0]}-{periodes[-1]}",
        "periodes": periodes,
        "categories": [
            {"libelle": n, "valeurs": [round(x, 3) for x in v], "textes": [formater(x, decimales) for x in v]}
            for n, v in cats
        ],
        "totaux": [formater(sum(v[i] for _, v in cats), decimales) for i in range(len(periodes))],
    }


# ------------------------------------------------------------------------- démographie


def vues_demographie(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S024", "POPREF_MEASURE", "TIME_PERIOD"):
        rows = con.execute("""SELECT GEO_OBJECT, GEO, TIME_PERIOD, POPREF_MEASURE, TRY_CAST(OBS_VALUE AS DOUBLE)
                              FROM brut_S024 WHERE GEO_OBJECT IN ('COM', 'DEP')""").fetchall()
        com: dict[str, dict[int, float]] = {}
        for obj, geo, an, _, val in rows:
            com.setdefault(f"{obj}|{geo}", {})[int(an)] = val
        annees = sorted({a for d in com.values() for a in d})
        for t in p.tous:
            if t.type == "epci":
                pts = [
                    (a, additionner({c: com.get(f"COM|{c}", {}).get(a) for c in p.membres[t.code]}, p.membres[t.code]))
                    for a in annees
                ]
            else:
                d = com.get(f"{OBJET_MELODI[t.type]}|{t.code}", {})
                pts = [(a, d.get(a)) for a in annees]
            pts = [(a, v) for a, v in pts if v is not None]
            if len(pts) < 2:
                continue
            a0, v0, a1, v1 = pts[0][0], pts[0][1], pts[-1][0], pts[-1][1]
            sens = "passe" if v0 != v1 else "reste"
            lecture = f"La population {sens} de {formater(v0)} habitants en {a0} à {formater(v1)} en {a1}."
            pic = max(pts, key=lambda x: x[1])
            if pic[0] not in (a0, a1):
                lecture += f" Son plus haut niveau : {formater(pic[1])} habitants en {pic[0]}."
            sortie.setdefault(t.cle, []).append(
                courbe(
                    "population",
                    "Population depuis les premiers recensements",
                    "S024",
                    "habitants",
                    [{"nom": t.nom, "points": pts}],
                    lecture,
                    [
                        f"Géographie au 1er janvier {CONFIG.millesime_geo} : les communes fusionnées sont additionnées "
                        "sur toute la période. Population sans doubles comptes pour les premiers recensements, "
                        "population municipale ensuite."
                    ],
                )
            )
    if _a_colonnes(con, "brut_S023", "AGE", "SEX"):
        modalites = [f"Y{a}" for a in range(100)] + ["Y_GE100"]
        annee = derniere_periode(con, "brut_S023")
        d = melodi(con, "brut_S023", p, {"SEX": "_T", "AGE": modalites, "TIME_PERIOD": annee}, ["AGE"])

        def tranches(valeurs: dict) -> dict:
            sortie_t = {}
            for lib, a, b in TRANCHES_AGE:
                codes = [(f"Y{x}",) for x in range(a, min(b, 100))] + ([("Y_GE100",)] if b > 100 else [])
                sortie_t[lib] = sum(valeurs[k][0] or 0 for k in codes if k in valeurs)
            return sortie_t

        par_terr = {k: tranches(v) for k, v in d.items()}
        cats = [(lib, lib) for lib, _, _ in TRANCHES_AGE]
        fr = par_terr.get(("france", "F"), {})
        dep = par_terr.get(p.departement.cle, {})
        for t in p.tous:
            v = par_terr.get(t.cle)
            if not v:
                continue
            refs = [("France", fr)] if t.type == "departement" else [(p.departement.nom, dep), ("France", fr)]
            sortie.setdefault(t.cle, []).append(
                repartition("ages", "Structure par âge", "S023", annee, cats, v, refs, unite="habitants")
            )
    return sortie


# ------------------------------------------------------------------------- revenus


def absence_filosofi(v: dict, ident: str, titre: str, mesure: str) -> dict:
    """Le secret (CONF_STATUS = C) n'est dit que lorsque le producteur le déclare ; sinon la valeur n'est pas diffusée."""
    if v.get((mesure,), (None, None))[1] == "secret":
        return vue_absente(
            ident, titre, "secret", "Le producteur protège ces valeurs (secret statistique ou fiscal).", "S033"
        )
    return vue_absente(ident, titre, "non_diffuse_maille", "L'INSEE ne publie pas ce détail à cette échelle.", "S033")


def vues_revenus(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S033", "FILOSOFI_MEASURE", "CONF_STATUS"):
        return {}
    annee = derniere_periode(con, "brut_S033")
    d = melodi(con, "brut_S033", p, {"TIME_PERIOD": annee}, ["FILOSOFI_MEASURE"], conf=True)
    sortie: dict = {}
    bornes = [
        ("D1_SL", "1 sur 10 vit avec moins de"),
        ("Q1_SL", "1 sur 4 vit avec moins de"),
        ("MED_SL", "Médiane"),
        ("Q3_SL", "1 sur 4 vit avec plus de"),
        ("D9_SL", "1 sur 10 vit avec plus de"),
    ]

    def ligne_intervalle(nom: str, v: dict) -> dict | None:
        vals = {k: v.get((k,), (None, None))[0] for k, _ in bornes}
        if any(x is None for x in vals.values()):
            return None
        return {
            "nom": nom,
            "bornes": [{"cle": k, "libelle": lib, "valeur": vals[k], "texte": formater(vals[k])} for k, lib in bornes],
        }

    fr = d.get(("france", "FM"), {})  # ce jeu ne couvre que la France métropolitaine
    metro = "France métropolitaine"
    dep = d.get(p.departement.cle, {})
    for t in p.tous:
        v = d.get(t.cle, {})
        vues = []
        ici = ligne_intervalle(t.nom, v)
        if ici:
            lignes = [
                ici,
                *[
                    x
                    for x in (
                        ligne_intervalle(p.departement.nom, dep) if t.type != "departement" else None,
                        ligne_intervalle(metro, fr),
                    )
                    if x
                ],
            ]
            med = ici["bornes"][2]["texte"]
            rapport = v.get(("IR_D9_D1_SL",), (None, None))[0]
            lecture = f"La moitié des habitants vit avec moins de {med} € par an et par unité de consommation."
            if rapport is not None:
                lecture += (
                    f" Les 10 % les plus aisés disposent d'au moins {formater(rapport, 1)} fois "
                    "le niveau de vie maximal des 10 % les plus modestes."
                )
            vues.append(
                {
                    "id": "niveaux",
                    "type": "intervalles",
                    "titre": "Écarts de niveau de vie",
                    "source": "S033",
                    "periode": annee,
                    "unite": "€ par an",
                    "lecture": lecture,
                    "lignes": lignes,
                    "notes": [],
                }
            )
        else:
            mediane = v.get(("MED_SL",), (None, None))[0]
            if mediane is not None:  # sans déciles publiés, la médiane reste comparable au département et à la France
                refs = ([(p.departement.nom, dep)] if t.type != "departement" else []) + [(metro, fr)]
                lignes = [{"libelle": t.nom, "mesure": mediane, "mesure_texte": formater(mediane), "refs": []}]
                lignes += [
                    {"libelle": n, "mesure": r[("MED_SL",)][0], "mesure_texte": formater(r[("MED_SL",)][0]), "refs": []}
                    for n, r in refs
                    if r.get(("MED_SL",), (None, None))[0] is not None
                ]
                vues.append(
                    {
                        "id": "niveaux",
                        "type": "repartition",
                        "titre": "Niveau de vie médian",
                        "source": "S033",
                        "periode": annee,
                        "unite": "€ par an",
                        "unite_valeur": None,
                        "total_texte": None,
                        "references": [],
                        "lignes": lignes,
                        "lecture": f"La moitié des habitants vit avec moins de {formater(mediane)} € par an "
                        "et par unité de consommation.",
                        "notes": ["L'INSEE ne publie pas les déciles à cette échelle : seule la médiane est disponible."],
                    }
                )
            else:
                vues.append(absence_filosofi(v, "niveaux", "Écarts de niveau de vie", "MED_SL"))
        part = {k: v.get((k,), (None, None))[0] for k, _ in REVENU}
        if all(x is not None for x in part.values()):
            lignes = []
            for k, lib in REVENU:
                refs = [
                    {
                        "nom": n,
                        "mesure": r.get((k,), (None, None))[0],
                        "mesure_texte": formater(r.get((k,), (None, None))[0], 1),
                    }
                    for n, r in ([(p.departement.nom, dep)] if t.type != "departement" else []) + [(metro, fr)]
                    if r.get((k,), (None, None))[0] is not None
                ]
                lignes.append({"libelle": lib, "mesure": part[k], "mesure_texte": formater(part[k], 1), "refs": refs})
            vues.append(
                {
                    "id": "composition",
                    "type": "repartition",
                    "titre": "Composition du revenu disponible",
                    "source": "S033",
                    "periode": annee,
                    "unite": "%",
                    "lecture": f"Les revenus d'activité représentent {lignes[0]['mesure_texte']} % "
                    f"du revenu disponible, les retraites et pensions {lignes[1]['mesure_texte']} %.",
                    "lignes": lignes,
                    "notes": ["Les impôts directs viennent en déduction : la somme des parts positives dépasse 100 %."],
                    "references": [
                        n for n, _ in ([(p.departement.nom, 0)] if t.type != "departement" else []) + [(metro, 0)]
                    ],
                    "unite_valeur": None,
                    "total_texte": None,
                }
            )
        else:
            vues.append(absence_filosofi(v, "composition", "Composition du revenu disponible", "S_EI_DI"))
        sortie[t.cle] = vues
    return sortie


# ------------------------------------------------------------------------- logement


def vues_logement(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S065", "OCS", *TOTAUX_LOGEMENT):
        base = {d: "_T" for d in TOTAUX_LOGEMENT} | {"RP_MEASURE": "DWELLINGS"}
        cat = melodi(con, "brut_S065", p, base | {"OCS": ["DW_MAIN", "DW_SEC_DW_OCC", "DW_VAC"]}, ["OCS", "TIME_PERIOD"])
        periodes = sorted({k[1] for v in cat.values() for k in v})
        noms = [
            ("DW_MAIN", "Résidences principales"),
            ("DW_SEC_DW_OCC", "Résidences secondaires"),
            ("DW_VAC", "Logements vacants"),
        ]
        for t in p.tous:
            v = cat.get(t.cle)
            if not v:
                continue
            series = [(lib, [v.get((k, a), (0, None))[0] or 0 for a in periodes]) for k, lib in noms]
            t0, t1 = sum(s[1][0] for s in series), sum(s[1][-1] for s in series)
            sortie.setdefault(t.cle, []).append(
                empilees(
                    "parc",
                    "Évolution du parc de logements",
                    "S065",
                    "logements",
                    periodes,
                    series,
                    f"Le parc compte {formater(t1)} logements en {periodes[-1]}, contre {formater(t0)} en {periodes[0]}.",
                )
            )

        def decoupe(ident, titre, dim, codes, noms_cours, ocs, labels):
            f = {k: v for k, v in base.items() if k != dim} | {dim: codes, "OCS": ocs, "TIME_PERIOD": periodes[-1]}
            d = melodi(con, "brut_S065", p, f, [dim])
            cats = [(c, noms_cours.get(c) or labels.get(c, c)) for c in codes]
            fr = {k[0]: x[0] for k, x in d.get(("france", "F"), {}).items()}
            dep = {k[0]: x[0] for k, x in d.get(p.departement.cle, {}).items()}
            for t in p.tous:
                v = {k[0]: x[0] for k, x in d.get(t.cle, {}).items()}
                if not v:
                    continue
                refs = [("France", fr)] if t.type == "departement" else [(p.departement.nom, dep), ("France", fr)]
                sortie.setdefault(t.cle, []).append(repartition(ident, titre, "S065", periodes[-1], cats, v, refs))

        decoupe(
            "types",
            "Maisons et appartements",
            "TDW",
            ["1", "2", "3T6"],
            {"3T6": "Autres logements"},
            "_T",
            libelles_metadonnees("S065", "TDW"),
        )
        for ident, titre, dim, codes, noms_cours in DECOUPAGES_LOGEMENT:
            decoupe(ident, titre, dim, codes, noms_cours, "DW_MAIN", libelles_metadonnees("S065", dim))
    if existe(con, "brut_S066"):
        cols = colonnes(con, "brut_S066")
        annees = sorted(int(m.group(1)) for c in cols if (m := re.fullmatch(r"pp_vacant_plus_2ans_(\d{2})", c)))
        if annees:
            noms_col = ", ".join(f'"pp_vacant_plus_2ans_{a}"' for a in annees)
            d = {r[0]: r[1:] for r in con.execute(f"SELECT CODGEO_26, {noms_col} FROM brut_S066").fetchall()}
            for t in p.communes:
                ligne = d.get(t.code)
                if not ligne:
                    continue
                pts = [
                    (2000 + a, None if str(x).strip().lower() == "s" else float(x))
                    for a, x in zip(annees, ligne, strict=True)
                ]
                connus = [(a, v) for a, v in pts if v is not None]
                if len(connus) < 2:
                    sortie.setdefault(t.cle, []).append(
                        vue_absente(
                            "vacance",
                            "Logements vacants depuis plus de deux ans",
                            "secret",
                            "Moins de 11 logements vacants : le producteur protège ces valeurs "
                            "(secret statistique et fiscal).",
                            "S066",
                        )
                    )
                    continue
                notes = (
                    ["Une année sous le seuil de 11 logements reste secrète : elle apparaît comme un trou dans la courbe."]
                    if len(connus) < len(pts)
                    else []
                )
                sortie.setdefault(t.cle, []).append(
                    courbe(
                        "vacance",
                        "Logements vacants depuis plus de deux ans",
                        "S066",
                        "logements",
                        [{"nom": t.nom, "points": pts, "absent": "secret"}],
                        f"{formater(connus[-1][1])} logements privés sont vacants depuis plus de deux ans "
                        f"en {connus[-1][0]}, "
                        f"contre {formater(connus[0][1])} en {connus[0][0]}.",
                        notes,
                    )
                )
            raison = (
                "Le secret des petites communes empêche d'additionner cette série : "
                "la valeur de chaque commune reste visible sur sa fiche."
            )
            for t in [*p.epci, p.departement]:
                sortie.setdefault(t.cle, []).append(
                    vue_absente("vacance", "Logements vacants depuis plus de deux ans", "non_diffuse_maille", raison, "S066")
                )
    return sortie


# ------------------------------------------------------------------------- foncier


def vues_foncier(con, p: Portee) -> dict:
    if not existe(con, "brut_S077"):
        return {}
    cols = set(colonnes(con, "brut_S077"))
    debuts = [a for a in range(11, 40) if f"art{a}hab{a + 1}" in cols and f"naf{a}art{a + 1}" in cols]
    if not debuts:
        return {}
    noms = [f"art{a}{d}{a + 1}" for a in debuts for d, _ in DESTINATIONS]
    choix = ", ".join(f'coalesce(TRY_CAST("{n}" AS DOUBLE), 0)' for n in noms)
    lignes = (
        con.execute(f"SELECT idcom, {choix}, TRY_CAST(surfcom2025 AS DOUBLE) FROM brut_S077").fetchall()
        if "surfcom2025" in cols
        else []
    )
    par_com = {str(r[0]).zfill(5): (r[1:-1], r[-1]) for r in lignes}
    periodes = [str(2000 + a + 1) for a in debuts]
    sortie: dict = {}
    for t in p.tous:
        codes = [c for c in p.communes_de(t) if c in par_com]
        if len(codes) != len(p.communes_de(t)):
            continue
        cumul = [sum(par_com[c][0][i] for c in codes) / 10_000 for i in range(len(noms))]  # fichier en m²
        n = len(DESTINATIONS)
        cats = [(lib, [cumul[y * n + i] for y in range(len(debuts))]) for i, (_, lib) in enumerate(DESTINATIONS)]
        total = sum(cumul)
        surface = sum(par_com[c][1] or 0 for c in codes) / 10_000
        grande = max(cats, key=lambda x: sum(x[1]))
        lecture = (
            f"{formater(total, 1)} hectares consommés entre le 1er janvier {2000 + debuts[0]} et le 1er janvier "
            f"{2000 + debuts[-1] + 1}, surtout pour : {grande[0].lower()} ({formater(sum(grande[1]), 1)} ha)."
        )
        vues = [
            empilees(
                "flux",
                "Consommation d'espaces par année et par destination",
                "S077",
                "hectares",
                periodes,
                cats,
                lecture,
                ["Chaque année va du 1er janvier de l'année précédente au 1er janvier indiqué."],
                2,
            )
        ]
        if surface and total:
            lignes_r = [
                {
                    "libelle": lib,
                    "valeur": round(sum(v), 2),
                    "valeur_texte": formater(sum(v), 1),
                    "mesure": round(sum(v) / total * 100, 1),
                    "mesure_texte": formater(sum(v) / total * 100, 1),
                    "refs": [],
                }
                for lib, v in cats
                if sum(v)
            ]
            vues.append(
                {
                    "id": "destinations",
                    "type": "repartition",
                    "titre": "À quoi ces espaces ont servi",
                    "source": "S077",
                    "periode": f"{2000 + debuts[0]}-{2000 + debuts[-1] + 1}",
                    "unite": "%",
                    "unite_valeur": "hectares",
                    "lecture": f"Ces surfaces représentent {formater(total / surface * 100, 2)} % "
                    "de la superficie du territoire.",
                    "lignes": lignes_r,
                    "notes": [],
                    "references": [],
                    "total_texte": formater(total, 1),
                }
            )
        sortie[t.cle] = vues
    return sortie


# ------------------------------------------------------------------------- équipements


def vues_equipements(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S085", "FACILITY_DOM", "FACILITY_SDOM", "FACILITY_TYPE"):
        return {}
    annee = con.execute("SELECT max(TIME_PERIOD) FROM brut_S085").fetchone()[0]
    doms = libelles_metadonnees("S085", "FACILITY_DOM")
    sdoms = libelles_metadonnees("S085", "FACILITY_SDOM")
    types = libelles_metadonnees("S085", "FACILITY_TYPE")
    totaux = melodi(
        con, "brut_S085", p, {"FACILITY_SDOM": "_T", "FACILITY_TYPE": "_T", "TIME_PERIOD": annee}, ["FACILITY_DOM"]
    )
    detail = melodi(con, "brut_S085", p, {"TIME_PERIOD": annee}, ["FACILITY_DOM", "FACILITY_SDOM", "FACILITY_TYPE"])
    cles = contrat("S085").get("equipements_cles") or {}
    noms_cles = {v["FACILITY_TYPE"]: k for k, v in cles.items()}
    pop_dep = p.population[p.departement.cle]
    ref = {k[0]: x[0] for k, x in totaux.get(p.departement.cle, {}).items()}
    ordre = sorted(k for k in doms if k != "_T")
    sortie: dict = {}
    for t in p.tous:
        pop = p.population.get(t.cle) or 0
        tot = {k[0]: x[0] for k, x in totaux.get(t.cle, {}).items()}
        lignes = []
        for dom in ordre:
            n = tot.get(dom) or 0
            taux = n / pop * 1000 if pop else None
            lig = {
                "libelle": doms[dom],
                "valeur": n,
                "valeur_texte": formater(n),
                "mesure": round(taux, 2) if taux is not None else 0,
                "mesure_texte": formater(taux, 1),
                "refs": [],
            }
            if t.type != "departement" and ref.get(dom):
                x = ref[dom] / pop_dep * 1000
                lig["refs"].append({"nom": p.departement.nom, "mesure": round(x, 2), "mesure_texte": formater(x, 1)})
            lignes.append(lig)
        d = detail.get(t.cle, {})
        presents = {k[2]: x[0] for k, x in d.items() if k[2] != "_T" and x[0]}
        quotidien = [
            {
                "libelle": types.get(c, c),
                "valeur": presents.get(c, 0),
                "valeur_texte": formater(presents.get(c, 0)),
                "present": c in presents,
            }
            for c in noms_cles
        ]
        groupes: dict = {}
        for (_, sd, ty), x in d.items():
            if ty != "_T" and sd != "_T" and x[0]:
                groupes.setdefault(sd, []).append(
                    {"code": ty, "libelle": types.get(ty, ty), "n": x[0], "valeur_texte": formater(x[0])}
                )
        liste = [
            {
                "code": sd,
                "domaine": sd[0],
                "libelle": sdoms.get(sd, sd),
                "types": sorted(groupes[sd], key=lambda e: e["libelle"]),
                "total_texte": formater(sum(e["n"] for e in groupes[sd])),
            }
            for sd in sorted(groupes)
        ]
        total = sum(tot.get(dom) or 0 for dom in ordre)
        absents = [q["libelle"].lower() for q in quotidien if not q["present"]]
        sortie[t.cle] = [
            {
                "id": "quotidien",
                "type": "presence",
                "titre": "Équipements du quotidien",
                "source": "S085",
                "periode": annee,
                "notes": [],
                "lecture": "Tous sont présents sur le territoire."
                if not absents
                else f"Absents du territoire : {', '.join(absents)}.",
                "lignes": quotidien,
            },
            {
                "id": "domaines",
                "type": "repartition",
                "titre": "Équipements par domaine",
                "source": "S085",
                "periode": annee,
                "unite": "pour 1 000 habitants",
                "unite_valeur": "équipements",
                "notes": [],
                "total_texte": formater(total),
                "lecture": f"{formater(total)} équipements et services recensés.",
                "lignes": lignes,
                "references": [p.departement.nom] if t.type != "departement" else [],
            },
            {
                "id": "liste",
                "type": "liste",
                "titre": "Tout ce qui est recensé ici",
                "source": "S085",
                "periode": annee,
                "notes": [],
                "lecture": None,
                "groupes": liste,
            },
        ]
    return sortie


# ------------------------------------------------------------------------- santé


def apl_series(chemin, feuilles: list[str]) -> dict[str, dict]:
    """APL par millésime et par commune : (valeur tous âges, restreintes, population standardisée)."""
    sortie: dict[str, dict] = {}
    for feuille in feuilles:
        motifs = {
            "code": ["^Code commune INSEE$"],
            "tous": ["^APL aux médecins généralistes$"],
            "m65": [r"^APL aux médecins généralistes de 65 ans"],
            "m62": [r"^APL aux médecins généralistes de 62 ans"],
            "m60": [r"^APL aux médecins généralistes de 60 ans"],
            "poids": ["^Population standardisée"],
        }
        res, lignes = lire_tableur(chemin, motifs, feuille)
        d = {}
        for ligne in lignes:
            code = ligne[res["code"]]
            if code and re.fullmatch(r"\d[\dAB]\d{3}", str(code)):
                d[str(code)] = {k: ligne[res[k]] for k in ("tous", "m65", "m62", "m60", "poids")}
        sortie[feuille[-4:]] = d
    return sortie


def vues_sante(con, p: Portee, cfg=CONFIG) -> dict:
    fichiers = list((cfg.brutes / "S096").glob("*.xlsx"))
    sortie: dict = {}
    if fichiers:
        from openpyxl import load_workbook

        wb = load_workbook(fichiers[0], read_only=True)
        feuilles = sorted(n for n in wb.sheetnames if re.fullmatch(r"APL 20\d{2}", n))
        wb.close()
        try:
            apl = apl_series(fichiers[0], feuilles)
        except ValueError:  # feuille de forme inattendue : pas de série plutôt qu'une série fausse
            apl = {}
        annees = sorted(apl)

        def ponderee(codes: list[str], annee: str, cle: str = "tous") -> float | None:
            lignes = [apl[annee][c] for c in codes if c in apl[annee] and apl[annee][c][cle] is not None]
            poids = sum(x["poids"] or 0 for x in lignes)
            return sum(x[cle] * (x["poids"] or 0) for x in lignes) / poids if poids else None

        ref_dep = {a: ponderee(p.communes_de(p.departement), a) for a in annees}
        ref_fr = {a: ponderee(list(apl[a]), a) for a in annees}
        for t in p.tous:
            codes = p.communes_de(t)
            pts = [(int(a), ponderee(codes, a)) for a in annees]
            if not annees or pts[-1][1] is None:
                continue
            series = [{"nom": t.nom, "points": pts}]
            if t.type != "departement":
                series.append({"nom": p.departement.nom, "points": [(int(a), ref_dep[a]) for a in annees]})
            series.append({"nom": "France", "points": [(int(a), ref_fr[a]) for a in annees]})
            notes = (
                ["Moyenne pondérée par la population standardisée, comme le recommande la DREES."]
                if t.type != "commune"
                else []
            )
            vues = [
                courbe(
                    "apl",
                    "Accessibilité aux médecins généralistes",
                    "S096",
                    "consultations par an et par habitant",
                    series,
                    f"{formater(pts[-1][1], 1)} consultations accessibles par an et par habitant en {pts[-1][0]}, "
                    f"contre {formater(pts[0][1], 1)} en {pts[0][0]}.",
                    notes,
                    1,
                )
            ]
            dern = annees[-1]
            lignes = []
            for cle, lib in (
                ("tous", "Tous les médecins"),
                ("m65", "Médecins de 65 ans ou moins"),
                ("m62", "Médecins de 62 ans ou moins"),
                ("m60", "Médecins de 60 ans ou moins"),
            ):
                v = ponderee(codes, dern, cle)
                if v is not None:
                    lignes.append({"libelle": lib, "mesure": round(v, 2), "mesure_texte": formater(v, 1), "refs": []})
            if len(lignes) == 4:
                vues.append(
                    {
                        "id": "relais",
                        "type": "repartition",
                        "titre": "Si les médecins les plus âgés cessaient leur activité",
                        "source": "S096",
                        "periode": dern,
                        "unite": "consultations",
                        "unite_valeur": None,
                        "total_texte": None,
                        "lecture": f"Sans les médecins de plus de 60 ans, l'accès passerait de {lignes[0]['mesure_texte']} "
                        f"à {lignes[3]['mesure_texte']} consultations par an et par habitant.",
                        "lignes": lignes,
                        "notes": [],
                        "references": [],
                    }
                )
            sortie[t.cle] = vues
    if _a_colonnes(con, "brut_S085", "FACILITY_DOM", "FACILITY_SDOM", "FACILITY_TYPE"):
        for t, vues in vues_equipements(con, p).items():
            liste = next(v for v in vues if v["id"] == "liste")
            sante = [g for g in liste["groupes"] if g["domaine"] == "D"]
            sortie.setdefault(t, []).append(
                {**liste, "id": "soins", "titre": "Professionnels et établissements présents", "groupes": sante}
            )
    return sortie


# ------------------------------------------------------------------------- finances


def vues_finances(con, p: Portee) -> dict:
    sortie: dict = {}
    if existe(con, "brut_S151"):
        libs = {k: contrat("S151")["agregats"][k]["libelle"] for k, _ in AGREGATS}
        libs["encours_dette"] = contrat("S151")["agregats"]["encours_dette"]["libelle"]
        champs = json.loads(lire_texte(CONFIG.brutes / "S151" / "champs.json"))
        cols = colonnes(con, "brut_S151")
        noms = ("code_commune", "exercice", "agregat", "montant")
        code_c, ex_c, agr_c, mt_c = (q(_colonne(cols, champs[k])) for k in noms)
        rows = con.execute(
            f"""SELECT {code_c}, {ex_c}, {agr_c}, sum(TRY_CAST({mt_c} AS DOUBLE)) FROM brut_S151
                WHERE {filtre_ofgl(contrat("S151"), cols)} AND left({code_c}, 2) = ? GROUP BY 1, 2, 3""",
            [p.departement.code],
        ).fetchall()
        d: dict = {}
        for code, ex, agr, m in rows:
            d.setdefault(agr, {}).setdefault(ex, {})[code] = m
        annees = sorted({e for a in d.values() for e in a})
        for t in p.tous:
            codes = p.communes_de(t)

            def serie(cle, codes=codes):
                return [(int(a), additionner(d.get(libs[cle], {}).get(a, {}), codes)) for a in annees]

            series = [{"nom": lib, "points": serie(k)} for k, lib in AGREGATS]
            dette = serie("encours_dette")
            if not any(y is not None for _, y in series[0]["points"]):
                continue
            notes = ["Budgets principaux, en euros courants."]
            if t.type != "commune":
                notes.append("Somme des budgets communaux : le budget propre de l'intercommunalité n'y figure pas.")
            derniere = next((x for x in reversed(series[0]["points"]) if x[1] is not None), None)
            sortie.setdefault(t.cle, []).append(
                courbe(
                    "fonctionnement",
                    "Dépenses, recettes et épargne",
                    "S151",
                    "€",
                    series,
                    f"{formater(derniere[1])} € de dépenses de fonctionnement en {derniere[0]}.",
                    notes,
                )
            )
            connus = [(a, y) for a, y in dette if y is not None]
            if connus:
                sortie[t.cle].append(
                    courbe(
                        "dette",
                        "Encours de dette",
                        "S151",
                        "€",
                        [{"nom": "Encours de dette", "points": dette}],
                        f"{formater(connus[-1][1])} € d'encours de dette fin {connus[-1][0]}, "
                        f"contre {formater(connus[0][1])} € fin {connus[0][0]}.",
                        list(notes),
                    )
                )
    if _a_colonnes(con, "brut_S209", "code_2026", "subvention", "dispositif", "intitule"):
        rows = con.execute(
            """SELECT code_2026, exercice, dispositif, trim(intitule),
                                     TRY_CAST(replace(subvention, ',', '.') AS DOUBLE),
                                     TRY_CAST(replace(cout_ht, ',', '.') AS DOUBLE)
                              FROM brut_S209 WHERE left(code_2026, 2) = ?
                              ORDER BY exercice DESC, 5 DESC, 4""",
            [p.departement.code],
        ).fetchall()
        for t in p.tous:
            codes = set(p.communes_de(t))
            lignes = [r for r in rows if r[0] in codes and r[4] is not None]
            if not lignes:
                sortie.setdefault(t.cle, []).append(
                    vue_absente(
                        "subventions",
                        "Subventions d'investissement de l'État",
                        "zero",
                        "Aucune subvention DETR, DSIL, DPV ou DSID n'est enregistrée pour ce territoire.",
                        "S209",
                    )
                )
                continue
            annees = sorted({r[1] for r in lignes})
            disp = sorted({r[2] for r in lignes})
            cats = [(x, [sum(r[4] for r in lignes if r[1] == a and r[2] == x) for a in annees]) for x in disp]
            total = sum(r[4] for r in lignes)
            vues = [
                empilees(
                    "subventions",
                    "Subventions d'investissement de l'État",
                    "S209",
                    "€",
                    annees,
                    cats,
                    f"{formater(total)} € attribués de {annees[0]} à {annees[-1]}, pour {formater(len(lignes))} projets.",
                    ["Bénéficiaires communaux : les subventions versées à une intercommunalité n'ont pas de code commune."],
                )
            ]
            if t.type == "commune":
                vues.append(
                    {
                        "id": "projets",
                        "type": "projets",
                        "titre": "Projets subventionnés",
                        "source": "S209",
                        "periode": f"{annees[0]}-{annees[-1]}",
                        "lecture": None,
                        "notes": [],
                        "lignes": [
                            {
                                "annee": r[1],
                                "dispositif": r[2],
                                "intitule": r[3],
                                "subvention_texte": formater(r[4]),
                                "cout_texte": formater(r[5]),
                            }
                            for r in lignes
                        ],
                    }
                )
            sortie.setdefault(t.cle, []).extend(vues)
    return sortie


# ------------------------------------------------------------------------- contexte


def vues_contexte(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S077", "scot", "libaav2020", "littoral", "montagne_urba", "abc"):
        return {}
    d = {
        str(r[0]).zfill(5): r[1:]
        for r in con.execute("SELECT idcom, scot, libaav2020, littoral, montagne_urba, abc FROM brut_S077").fetchall()
    }
    sortie: dict = {}
    for t in p.communes:
        ligne = d.get(t.code)
        if not ligne:
            continue
        scot, aav, littoral, montagne, abc = ligne
        faits = [
            ("Schéma de cohérence territoriale", scot or "Aucun"),
            ("Aire d'attraction de la ville", aav),
            ("Zone du logement (ABC)", abc),
            ("Loi littoral", "Non concernée" if littoral in (None, "NC") else "Concernée"),
            ("Loi montagne", "Non concernée" if montagne in (None, "out") else "Concernée"),
        ]
        sortie[t.cle] = [
            {
                "id": "zonages",
                "type": "faits",
                "titre": "Zonages et appartenances",
                "source": "S077",
                "lecture": None,
                "periode": None,
                "notes": [],
                "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits if b],
            }
        ]
    return sortie


RP = (
    f"Recensement : fiable à partir de {CONFIG.rp_confiance} personnes ou logements, à interpréter avec prudence de "
    f"{CONFIG.rp_prudence} à {CONFIG.rp_confiance - 1}, indicatif en dessous ; rien sous "
    f"{CONFIG.denominateur_non_diffusion} cas."
)
DECOUPE = "toutes les autres dimensions du fichier prises à leur total ; parts sur la somme des catégories montrées."
METHODES_VUES = {
    "population": [
        "Populations municipales historiques de l'INSEE, une valeur par recensement ; sans doubles comptes pour "
        "les premiers recensements.",
        "Intercommunalité : somme des communes, seulement si aucune ne manque.",
    ],
    "ages": [
        "Effectifs par âge détaillé du recensement, additionnés en six tranches.",
        "Parts sur la population des six tranches.",
        RP,
    ],
    "niveaux": [
        "Déciles, quartiles et médiane du niveau de vie publiés par l'INSEE (Filosofi), repris tels quels.",
        "Là où l'INSEE ne les publie pas, rien n'est estimé.",
    ],
    "composition": ["Parts du revenu disponible publiées par l'INSEE ; les impôts directs viennent en déduction."],
    "parc": ["Logements du recensement par catégorie, " + DECOUPE, "Années : celles des recensements du fichier."],
    "types": ["Tous les logements, par type ; " + DECOUPE, RP],
    "vacance": [
        "Logements privés vacants depuis plus de deux ans (LOVAC), une colonne par année du fichier.",
        "Moins de 11 logements : le producteur protège la valeur ; la courbe s'interrompt.",
        "Pas de série intercommunale : le secret de petites communes empêche d'additionner.",
    ],
    "flux": [
        "Colonnes de flux par destination du fichier du Cerema, converties de m² en hectares.",
        "Le total de chaque année redonne le flux total du fichier.",
    ],
    "destinations": [
        "Flux de toute la période additionnés par destination ; part de la superficie d'après la surface "
        "communale du même fichier."
    ],
    "quotidien": [
        "Présence des cinq types d'équipements retenus dans le contrat de la source (base permanente des équipements)."
    ],
    "domaines": [
        "Total par domaine de la base permanente des équipements, rapporté à la population municipale × 1 000.",
        "Département : même calcul sur ses totaux.",
    ],
    "liste": ["Types d'équipements présents et leur nombre, libellés de la nomenclature de l'INSEE."],
    "soins": ["Équipements du domaine santé et action sociale, libellés de la nomenclature de l'INSEE."],
    "apl": [
        "Accessibilité tous âges de médecins, une valeur par feuille du classeur de la DREES.",
        "Intercommunalité, département et France : moyenne pondérée par la population standardisée, comme le recommande "
        "la DREES.",
    ],
    "relais": ["Colonnes de la DREES qui ne comptent que les médecins de 65, 62 ou 60 ans ou moins, dernière feuille."],
    "fonctionnement": [
        "Agrégats de l'OFGL, budget principal seul (choix provisoire), en euros courants.",
        "Intercommunalité et département : somme des budgets communaux.",
    ],
    "dette": ["Agrégat « Encours de dette » de l'OFGL, budget principal seul (choix provisoire)."],
    "subventions": [
        "Projets du fichier de la DGCL rattachés au code commune actuel, additionnés par dispositif et par année."
    ],
    "projets": ["Lignes du fichier de la DGCL pour cette commune, de la plus récente à la plus ancienne."],
    "zonages": [
        "Colonnes du fichier du Cerema : schéma de cohérence territoriale, aire d'attraction, zone ABC, lois "
        "littoral et montagne."
    ],
}
METHODES_VUES |= {
    "emplois": [
        "Emplois au lieu de travail et actifs occupés résidents, 15 ans ou plus, aux années de recensement du fichier.",
        "Leur rapport est l'indicateur de concentration d'emploi.",
    ],
    "activite": [
        "Population de 15 à 64 ans selon le statut d'activité du recensement ; parts sur la somme des statuts.",
        RP,
    ],
    "lieu_travail": ["Actifs occupés de 15 ans ou plus selon le lieu de travail ; moyens de transport à leur total.", RP],
    "transport": [
        "Actifs occupés de 15 ans ou plus selon le moyen de transport principal ; lieu de travail à son total.",
        RP,
    ],
    "secteurs": ["Effectifs salariés présents au 31 décembre, par grand secteur (Flores) ; employeurs publics compris."],
    "taille": ["Établissements selon leur nombre de salariés, y compris ceux sans salarié (Flores)."],
    "creations": [
        "Nouvelles entreprises (unités légales) par secteur et par année (Sirene) ; plus de cinq secteurs : "
        "les moins fournis sont regroupés dans le graphique, le tableau garde tout."
    ],
}
for _cle in ("statut", "pieces", "anciennete", "chauffage", "emmenagement", "voitures"):
    METHODES_VUES[_cle] = ["Résidences principales ; " + DECOUPE, RP]
METHODES_VUES |= {
    "naissances": ["Naissances vivantes de mères domiciliées dans le territoire, par année (état civil)."],
    "personnes_seules": [
        "Personnes vivant seules dans une résidence principale, par tranche d'âge ; le fichier n'a pas de total.",
        RP,
    ],
    "familles": [
        "Familles par type, quel que soit le nombre d'enfants. Exploitation complémentaire du recensement : "
        "rien n'est publié sous 2 000 habitants.",
        RP,
    ],
    "diplomes": ["Personnes de 15 ans ou plus selon le diplôme le plus élevé ; niveaux qui ne se recouvrent pas.", RP],
    "catnat": [
        "Arrêtés interministériels de catastrophe naturelle (base GASPAR), comptés une fois par commune et par péril.",
        "Une intercommunalité additionne les reconnaissances de ses communes.",
    ],
    "sru": ["Inventaire SRU du ministère, repris tel quel. Une commune non soumise à la loi n'a pas d'inventaire."],
    "secteurs_energie": [
        "Consommations annuelles par secteur publiées par les gestionnaires de réseaux (Agence ORE), dernière année.",
        "Une consommation secrète reste secrète ; une somme qui en contient une n'est pas calculée.",
    ],
    "residentiel": ["Électricité et gaz du secteur résidentiel, par année ; une année avec une ligne secrète est un trou."],
    "filieres": [
        "Puissance maximale installée des installations renouvelables du registre, pompage-turbinage exclu.",
        "Les installations que le registre ne rattache à aucune commune ne sont pas comptées.",
    ],
    "fibre": ["Locaux à desservir et locaux raccordables en fibre jusqu'à l'abonné, dernier trimestre publié par l'Arcep."],
    "construction": ["Logements autorisés et commencés en date réelle (Sitadel), par année, tous types de logements."],
    "prix": ["Statistiques DVF d'Etalab : prix médian au m² et nombre de ventes sur toute la période disponible."],
    "soldes": [
        "Naissances et décès cumulés entre les deux derniers recensements, publiés par l'INSEE ; le solde migratoire "
        "apparent est la variation de la population moins le solde naturel.",
    ],
    "delinquance": [
        "Base communale du ministère de l'Intérieur, trois dernières années, selon le lieu de commission des faits.",
        "Les valeurs non diffusées par le ministère restent non diffusées ; une somme qui en contient une n'est pas "
        "calculée.",
        "Taux pour 1 000 habitants publié par le ministère, sans recalcul.",
    ],
    "autres_soignants": ["Indicateur d'accessibilité potentielle localisée de la DREES (dernier millésime) aux "
                         "infirmiers, masseurs-kinésithérapeutes, chirurgiens-dentistes et sages-femmes."],
    "hebergement_touristique": ["Capacités d'hébergement touristique de l'INSEE au 1er janvier : établissements et "
                                "chambres, emplacements ou lits selon le type d'hébergement."],
    "lieux_de_travail": ["Actifs occupés de 15 ans ou plus qui habitent le territoire, selon la commune où ils "
                         "travaillent (base des flux de mobilité de l'INSEE), regroupés par zone.",
                         "Les communes de destination ne sont pas listées par nombre d'actifs : aucun classement."],
    "origine_des_actifs": ["Actifs occupés qui travaillent dans le territoire, selon leur commune de résidence, "
                           "regroupés par zone."],
    "categories_sociales": ["Personnes de 15 ans ou plus selon leur catégorie socioprofessionnelle, retraités et "
                            "autres inactifs compris. Exploitation complémentaire du recensement : rien n'est publié "
                            "sous 2 000 habitants.", RP],
    "executif_communal": ["Maire et adjoints du Répertoire national des élus (ministère de l'Intérieur), avec la date "
                          "de début de leur fonction. Ni âge, ni profession, ni nuance politique."],
    "executif_intercommunal": ["Président et vice-présidents du conseil communautaire, d'après le Répertoire national des "
                               "élus ; certaines intercommunalités n'y ont pas encore leurs fonctions."],
    "conseillers_departementaux": ["Conseillers départementaux du ou des cantons de la commune (table du ministère de "
                                   "l'Intérieur, communes rattachées au code officiel 2026)."],
    "parlementaires": ["Député de la ou des circonscriptions de la commune, sénateurs du département, d'après le "
                       "Répertoire national des élus."],
    "dispositifs": ["Petites villes de demain et France services (ANCT), Action cœur de ville (Banque des Territoires), "
                    "par commune bénéficiaire ou d'implantation."],
    "aire_attraction": ["Zonage en aires d'attraction des villes 2020 de l'INSEE, communes au 1er janvier 2026."],
    "tranches_rfr": [
        "Foyers fiscaux par tranche de revenu fiscal de référence (IRCOM de la DGFiP), dernier millésime publié.",
        "La DGFiP ne détaille par tranche que les communes assez peuplées ; une tranche secrète rend le détail "
        "secret.",
    ],
    "ecoles": [
        "Élèves des écoles publiques et privées sous contrat à la dernière rentrée, par secteur.",
        "Commune de l'école lue dans l'annuaire de l'Éducation nationale par le numéro de l'école : le fichier des "
        "effectifs ne donne que le code postal. Une école absente de l'annuaire n'est pas comptée.",
    ],
    "friches": [
        "Sites de Cartofriches par statut : sans projet, avec projet, potentielle (issue d'une base nationale, non "
        "confirmée), reconvertie.",
        "Surface : unité foncière du site, en hectares ; un site sans surface publiée n'est pas compté dans la somme.",
    ],
    "risques_majeurs": [
        "Risques recensés commune par commune par le dossier départemental des risques majeurs (base GASPAR).",
        "Un risque est précisé par ses formes quand le dossier les donne (crue lente, coulée de boue…).",
    ],
    "agriculture": [
        "Orientation technico-économique de la commune en 12 postes : la production qui fait au moins les deux tiers "
        "de la production brute standard de ses exploitations ; sinon « exploitations non classées ».",
        "Part des chefs d'exploitation et coexploitants de 55 ans ou plus, et part de la surface agricole utilisée "
        "irriguée au moins une fois dans l'année, telles que publiées.",
        "Une valeur absente du fichier est un secret statistique d'Agreste, jamais un zéro. Une commune issue d'une "
        "fusion après le recensement n'a pas de part calculable : les effectifs ne sont pas publiés.",
    ],
    "orientations_agricoles": [
        "Communes du territoire comptées selon leur orientation agricole dominante, sans pondération par la surface.",
    ],
    "surface_agricole": [
        "Surface agricole utilisée des exploitations ayant leur siège dans l'intercommunalité, par type de culture ; "
        "les sous-catégories (« dont ») n'épuisent pas leur catégorie.",
        "Part de la surface : hectares de la culture rapportés à la surface agricole utilisée totale.",
    ],
    "cours_d_eau": [
        "Cours d'eau ou tronçons nommés qui traversent la commune, avec leur état écologique (cinq classes).",
        "Pour une intercommunalité ou le département, chaque cours d'eau compte une fois.",
    ],
    "projections": [
        "Projections Omphale 2022 de l'INSEE pour le département : scénario central, et scénarios de population "
        "basse et haute, qui encadrent les autres.",
        "Aucune projection n'est estimée pour une commune ou une intercommunalité.",
    ],
    "ages_projetes": [
        "Effectifs projetés par sexe et âge quinquennal (scénario central), regroupés en quatre âges et rapportés à la "
        "population projetée de la même année.",
    ],
    "populations_legales": [
        "Populations légales de l'INSEE, telles que publiées : municipale, comptée à part, totale.",
    ],
    "climat_futur": [
        "Aucune projection n'est calculée ici : la page renvoie vers le service de Météo-France.",
    ],
}


def vues_emploi(con, p: Portee) -> dict:
    sortie: dict = {}
    fr_cle = ("france", "F")

    def refs_de(t, d):
        dep = {k[0]: x[0] for k, x in d.get(p.departement.cle, {}).items()}
        fr = {k[0]: x[0] for k, x in d.get(fr_cle, {}).items()}
        return [("France", fr)] if t.type == "departement" else [(p.departement.nom, dep), ("France", fr)]

    if _a_colonnes(con, "brut_S027", "WKTIME") and _a_colonnes(con, "brut_S029", "EDUC"):
        lt = melodi(
            con,
            "brut_S027",
            p,
            {"RP_MEASURE": "NBEMP", "EMPSTA_ENQ": "1", "AGE": "Y_GE15", "SEX": "_T", "WKTIME": "_T", "EMPFORM": "_T"},
            ["TIME_PERIOD"],
        )
        lr = melodi(
            con,
            "brut_S029",
            p,
            {"RP_MEASURE": "POP", "EMPSTA_ENQ": "1", "AGE": "Y_GE15", "SEX": "_T", "EDUC": "_T"},
            ["TIME_PERIOD"],
        )
        for t in p.tous:
            a, b = lt.get(t.cle, {}), lr.get(t.cle, {})
            annees = sorted({k[0] for k in a} & {k[0] for k in b})
            if len(annees) < 2:
                continue
            series = [
                {"nom": "Emplois sur place", "points": [(int(x), a[(x,)][0]) for x in annees]},
                {"nom": "Actifs occupés résidents", "points": [(int(x), b[(x,)][0]) for x in annees]},
            ]
            e1, r1 = series[0]["points"][-1][1], series[1]["points"][-1][1]
            lecture = (
                f"{formater(e1)} emplois sur place pour {formater(r1)} actifs occupés résidents en {annees[-1]}."
                if e1 is not None and r1 is not None
                else ""
            )
            sortie.setdefault(t.cle, []).append(courbe("emplois", "Emplois et actifs", "S027", "personnes", series, lecture))
        statuts = [
            ("1", "Actifs occupés"),
            ("2", "Chômeurs"),
            ("31", "Retraités"),
            ("33", "Élèves et étudiants"),
            ("35T36", "Autres inactifs"),
        ]
        annee = derniere_periode(con, "brut_S029")
        d = melodi(
            con,
            "brut_S029",
            p,
            {
                "RP_MEASURE": "POP",
                "AGE": "Y15T64",
                "SEX": "_T",
                "EDUC": "_T",
                "EMPSTA_ENQ": [c for c, _ in statuts],
                "TIME_PERIOD": annee,
            },
            ["EMPSTA_ENQ"],
        )
        for t in p.tous:
            v = {k[0]: x[0] for k, x in d.get(t.cle, {}).items()}
            if v:
                sortie.setdefault(t.cle, []).append(
                    repartition(
                        "activite", "Activité des 15 à 64 ans", "S029", annee, statuts, v, refs_de(t, d), unite="personnes"
                    )
                )
    if _a_colonnes(con, "brut_S026", "WORK_AREA", "TRANS"):
        annee = derniere_periode(con, "brut_S026")
        base = {"RP_MEASURE": "POP", "EMPSTA_ENQ": "1", "AGE": "Y_GE15", "TIME_PERIOD": annee}
        lieux = [
            ("10", "Dans la commune"),
            ("21", "Ailleurs dans le département"),
            ("22", "Dans un autre département de la région"),
            ("23", "Dans une autre région de métropole"),
            ("24T30", "Hors de métropole"),
        ]
        moyens = [
            ("5", "Voiture, camion"),
            ("6", "Transports en commun"),
            ("2", "Marche à pied"),
            ("3", "Vélo"),
            ("4", "Deux-roues motorisé"),
            ("1", "Pas de transport"),
        ]
        d1 = melodi(con, "brut_S026", p, base | {"TRANS": "_T", "WORK_AREA": [c for c, _ in lieux]}, ["WORK_AREA"])
        d2 = melodi(con, "brut_S026", p, base | {"WORK_AREA": "_T", "TRANS": [c for c, _ in moyens]}, ["TRANS"])
        for t in p.tous:
            v1 = {k[0]: x[0] for k, x in d1.get(t.cle, {}).items()}
            v2 = {k[0]: x[0] for k, x in d2.get(t.cle, {}).items()}
            if v1:
                sortie.setdefault(t.cle, []).append(
                    repartition(
                        "lieu_travail",
                        "Où travaillent les actifs qui habitent ici",
                        "S026",
                        annee,
                        lieux,
                        v1,
                        refs_de(t, d1),
                        unite="actifs",
                    )
                )
            if v2:
                sortie.setdefault(t.cle, []).append(
                    repartition(
                        "transport", "Comment ils vont travailler", "S026", annee, moyens, v2, refs_de(t, d2), unite="actifs"
                    )
                )
    if _a_colonnes(con, "brut_S042", "ACTIVITY", "NUMBER_EMPL"):
        annee = derniere_periode(con, "brut_S042")
        secteurs_lib = libelles_metadonnees("S042", "ACTIVITY")
        tailles_lib = libelles_metadonnees("S042", "NUMBER_EMPL")
        secteurs = sorted(k for k in secteurs_lib if k != "_T")
        tailles = ["E0", "E1T4", "E5T9", "E10T19", "E20T49", "E50T99", "E100T199", "E200T499", "E_GE500"]
        base = {"LEGAL_FORM_WITH_PUBLIC": "1T9X7", "TIME_PERIOD": annee}
        d1 = melodi(
            con,
            "brut_S042",
            p,
            base | {"FLORES_MEASURE": "EMPL3112", "NUMBER_EMPL": "_T", "ACTIVITY": secteurs},
            ["ACTIVITY"],
        )
        d2 = melodi(
            con,
            "brut_S042",
            p,
            base | {"FLORES_MEASURE": "UNIT_LOC", "ACTIVITY": "_T", "NUMBER_EMPL": tailles},
            ["NUMBER_EMPL"],
        )
        for t in p.tous:
            v1 = {k[0]: x[0] for k, x in d1.get(t.cle, {}).items() if x[0]}
            v2 = {k[0]: x[0] for k, x in d2.get(t.cle, {}).items()}
            if v1:
                sortie.setdefault(t.cle, []).append(
                    repartition(
                        "secteurs",
                        "Salariés par secteur d'activité",
                        "S042",
                        annee,
                        [(k, secteurs_lib.get(k, k)) for k in secteurs if k in v1],
                        v1,
                        refs_de(t, d1),
                        unite="salariés",
                        recensement=False,
                    )
                )
            if v2:
                sortie.setdefault(t.cle, []).append(
                    repartition(
                        "taille",
                        "Établissements selon leur nombre de salariés",
                        "S042",
                        annee,
                        [(k, tailles_lib.get(k, k)) for k in tailles],
                        v2,
                        refs_de(t, d2),
                        unite="établissements",
                        recensement=False,
                    )
                )
    if _a_colonnes(con, "brut_S049", "SIDE_MEASURE", "LEGAL_FORM"):
        activites_lib = libelles_metadonnees("S049", "ACTIVITY")
        activites = sorted(k for k in activites_lib if k != "_T")
        d = melodi(
            con,
            "brut_S049",
            p,
            {"SIDE_MEASURE": "BURE", "LEGAL_FORM": "_T", "ACTIVITY": activites},
            ["ACTIVITY", "TIME_PERIOD"],
        )
        for t in p.tous:
            v = d.get(t.cle, {})
            annees = sorted({k[1] for k in v})
            if not annees:
                continue
            cats = [(activites_lib.get(a, a), [v.get((a, x), (0, None))[0] or 0 for x in annees]) for a in activites]
            total = sum(sum(c[1]) for c in cats)
            dernier = sum(c[1][-1] for c in cats)
            sortie.setdefault(t.cle, []).append(
                empilees(
                    "creations",
                    "Créations d'entreprises par secteur",
                    "S049",
                    "créations",
                    annees,
                    cats,
                    f"{formater(dernier)} entreprises créées en {annees[-1]}, {formater(total)} depuis {annees[0]}.",
                )
            )
    return sortie


# ------------------------------------------------------------------------- ménages, diplômes, risques, logement social,
# délinquance


def grille(ident: str, titre: str, source: str, periode: str | None, entetes: list[str], lignes: list[dict],
           lecture: str | None, notes: list[str] | None = None) -> dict:
    """Tableau à double entrée ; chaque cellule porte son texte et son état (une valeur non diffusée reste dite)."""
    return {"id": ident, "type": "grille", "titre": titre, "source": source, "periode": periode, "lecture": lecture,
            "notes": notes or [], "entetes": entetes, "lignes": lignes}


def cellule(v: float | None, etat: str = "valeur", decimales: int = 0) -> dict:
    if v is None:
        return {"texte": {"non_diffuse": "non diffusé", "incalculable": "non calculable"}.get(etat, "—"), "etat": etat}
    return {"texte": formater(v, decimales), "etat": "valeur"}


def date_fr(iso: str | None) -> str:
    if not iso or len(iso) < 10:
        return "—"
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}"


def _refs(p: Portee, t: Territoire, d: dict) -> list[tuple[str, dict]]:
    dep = {k[0]: x[0] for k, x in d.get(p.departement.cle, {}).items()}
    fr = {k[0]: x[0] for k, x in d.get(("france", "F"), {}).items()} or {
        k[0]: x[0] for k, x in d.get(("france", "FM"), {}).items()
    }
    return [("France", fr)] if t.type == "departement" else [(p.departement.nom, dep), ("France", fr)]


def _repartitions(con, p: Portee, sortie: dict, table: str, sid: str, ident: str, titre: str, filtres: dict,
                  dim: str, cats: list[tuple[str, str]], unite: str) -> None:
    annee = derniere_periode(con, table)
    d = melodi(con, table, p, filtres | {dim: [c for c, _ in cats], "TIME_PERIOD": annee}, [dim])
    for t in p.tous:
        v = {k[0]: x[0] for k, x in d.get(t.cle, {}).items()}
        if v:
            sortie.setdefault(t.cle, []).append(
                repartition(ident, titre, sid, annee, cats, v, _refs(p, t, d), unite=unite)
            )


def vues_demographie_menages(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S028", "EC_MEASURE"):
        d = melodi(con, "brut_S028", p, {"EC_MEASURE": "LVB"}, ["TIME_PERIOD"])
        for t in p.tous:
            v = d.get(t.cle, {})
            annees = sorted(k[0] for k in v)
            if len(annees) < 2:
                continue
            pts = [(int(a), v[(a,)][0]) for a in annees]
            (a0, v0), (a1, v1) = pts[0], pts[-1]
            lecture = f"{formater(v1)} naissances en {a1}, contre {formater(v0)} en {a0}." if None not in (v0, v1) else ""
            sortie.setdefault(t.cle, []).append(
                courbe("naissances", "Naissances domiciliées", "S028", "naissances", [{"nom": t.nom, "points": pts}],
                       lecture)
            )
    if _a_colonnes(con, "brut_S030", "NOC", "AGE"):
        ages = [("Y15T24", "15 à 24 ans"), ("Y25T39", "25 à 39 ans"), ("Y40T54", "40 à 54 ans"),
                ("Y55T64", "55 à 64 ans"), ("Y65T79", "65 à 79 ans"), ("Y_GE80", "80 ans ou plus")]
        _repartitions(con, p, sortie, "brut_S030", "S030", "personnes_seules", "Personnes vivant seules, par âge",
                      {"RP_MEASURE": "ONEPERS", "NOC": "P1", "OCS": "DW_MAIN", "COUPLE": "_T", "CIVIL_STATUS": "_T"},
                      "AGE", ages, "personnes")
    if _a_colonnes(con, "brut_S032", "TFN", "NCH"):
        types = [("21", "Couple sans enfant"), ("22", "Couple avec enfant"), ("12", "Mère seule avec enfant"),
                 ("11", "Père seul avec enfant")]
        _repartitions(con, p, sortie, "brut_S032", "S032", "familles", "Types de familles",
                      {"RP_MEASURE": "NBFAM", "NCH": "_T"}, "TFN", types, "familles")
    return sortie


CATEGORIES_SOCIALES = [
    ("1", "Agriculteurs exploitants"), ("2", "Artisans, commerçants et chefs d'entreprise"),
    ("3", "Cadres et professions intellectuelles supérieures"), ("4", "Professions intermédiaires"),
    ("5", "Employés"), ("6", "Ouvriers"), ("7", "Retraités"), ("9", "Autres inactifs"),
]


def vues_categories_sociales(con, p: Portee) -> dict:
    """Population de 15 ans ou plus par catégorie socioprofessionnelle (exploitation complémentaire du recensement)."""
    sortie: dict = {}
    if _a_colonnes(con, "brut_S313", "PCS", "AGE"):
        _repartitions(con, p, sortie, "brut_S313", "S313", "categories_sociales",
                      "Population de 15 ans ou plus par catégorie socioprofessionnelle",
                      {"RP_MEASURE": "POP", "SEX": "_T", "AGE": "Y_GE15"}, "PCS", CATEGORIES_SOCIALES, "personnes")
    return sortie


def vues_education(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S111", "EDUC"):
        niveaux = [("001T100_RP", "Aucun diplôme ou certificat d'études"), ("200_RP", "Brevet des collèges"),
                   ("300_RP", "CAP, BEP"), ("350T351_RP", "Baccalauréat"), ("500_RP", "Bac + 2"),
                   ("600_RP", "Bac + 3 ou + 4"), ("700_RP", "Bac + 5 ou plus")]
        _repartitions(con, p, sortie, "brut_S111", "S111", "diplomes", "Diplôme le plus élevé des 15 ans ou plus",
                      {"RP_MEASURE": "POP", "AGE": "Y_GE15", "SEX": "_T"}, "EDUC", niveaux, "personnes")
    return sortie


def vues_risques(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S116", "id_gaspar", "lib_risque_jo"):
        return {}
    debut, fin = con.execute("SELECT min(left(date_signature_arrete, 4)), max(left(date_signature_arrete, 4)) "
                             "FROM brut_S116").fetchone()
    par: dict[str, dict[str, tuple[int, str]]] = {}
    for code, peril, n, dernier in con.execute(
        """SELECT lpad(code_commune, 5, '0'), lib_risque_jo, count(DISTINCT id_gaspar), max(left(date_debut, 10))
           FROM brut_S116 GROUP BY 1, 2"""
    ).fetchall():
        par.setdefault(code, {})[peril] = (n, dernier)
    sortie: dict = {}
    for t in p.tous:
        commune = t.type == "commune"
        cumul: dict[str, list] = {}
        for c in p.communes_de(t):
            for peril, (n, dernier) in par.get(c, {}).items():
                x = cumul.setdefault(peril, [0, ""])
                x[0] += n
                x[1] = max(x[1], dernier or "")
        if not cumul:
            sortie[t.cle] = [{"id": "catnat", "type": "faits", "titre": "Catastrophes naturelles reconnues",
                              "source": "S116", "periode": f"{debut}-{fin}", "notes": [], "lignes": [],
                              "lecture": f"Aucun arrêté de catastrophe naturelle n'a reconnu ce territoire de {debut} "
                                         f"à {fin}."}]
            continue
        ordre = sorted(cumul.items(), key=lambda kv: (-kv[1][0], kv[0]))
        entetes = ["Péril", "Arrêtés" if commune else "Reconnaissances communales", "Début du dernier épisode"]
        rangs = [{"libelle": peril, "cellules": [cellule(n), {"texte": date_fr(d), "etat": "valeur"}]}
                 for peril, (n, d) in ordre]
        total = sum(n for _, (n, _) in ordre)
        lecture = (f"{formater(total)} {'arrêtés' if commune else 'reconnaissances communales'} de {debut} à {fin} ; "
                   f"le péril le plus fréquent : {ordre[0][0].lower()}.")
        notes = [] if commune else ["Un même arrêté compte autant de fois qu'il reconnaît de communes du territoire."]
        sortie[t.cle] = [grille("catnat", "Catastrophes naturelles reconnues", "S116", f"{debut}-{fin}", entetes,
                                rangs, lecture, notes)]
    return sortie


SRU_FAITS = [
    ("Taux_cible_commune", "Taux à atteindre"),
    ("commune_deficitaire_au_01-01-2025", "Commune déficitaire"),
    ("Commune_carencee_2023_2025", "Commune carencée"),
    ("Commune_exemptee_2026_2028", "Commune exemptée"),
]


def fait_sru(brut) -> str:
    """« 22,14% » devient « 22,14 % », « 1 » et « 0 » deviennent « Oui » et « Non » ; un autre texte reste tel quel."""
    t = str(brut).strip()
    if t in ("0", "1"):
        return "Oui" if t == "1" else "Non"
    if t.endswith("%") and (x := nombre(t[:-1])) is not None:
        return f"{formater(x, 2 if round(x) != x else 0)} %"
    return t


def vues_logement_social(con, p: Portee) -> dict:
    if not existe(con, "brut_S075"):
        return {}
    cols = colonnes(con, "brut_S075")
    taux = next((c for c in cols if c.startswith("Taux_SRU")), None)
    if not taux or "Code_INSEE_commune" not in cols:
        return {}
    m = re.search(r"(20\d{2})", taux)
    autres = [(c, lib) for c, lib in SRU_FAITS if c in cols]
    choix = "".join(", " + q(c) for c, _ in autres)
    d = {
        str(r[0]).strip().zfill(5): r[1:]
        for r in con.execute(f"SELECT Code_INSEE_commune, {q(taux)}{choix} FROM brut_S075").fetchall()
        if r[0]
    }
    sortie: dict = {}
    for t in p.communes:
        ligne = d.get(t.code)
        if not ligne:
            continue
        faits = [("Taux de logements sociaux", ligne[0])] + [
            (lib, v) for (_, lib), v in zip(autres, ligne[1:], strict=True)
        ]
        sortie[t.cle] = [{"id": "sru", "type": "faits", "titre": "Obligations de la loi SRU", "source": "S075",
                          "periode": m.group(1) if m else None, "notes": [], "lecture": None,
                          "lignes": [{"libelle": a, "valeur_texte": fait_sru(b)} for a, b in faits
                                     if b and str(b).strip()]}]
    return sortie


def vues_securite(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S112", "indicateur", "est_diffuse", "CODGEO_2026"):
        return {}
    annees = [r[0] for r in con.execute("SELECT DISTINCT annee FROM brut_S112 ORDER BY 1 DESC LIMIT 3").fetchall()][::-1]
    if not annees:
        return {}
    con.execute("CREATE OR REPLACE TEMP TABLE _communes (code VARCHAR)")
    con.executemany("INSERT INTO _communes VALUES (?)", [[c.code] for c in p.communes])
    val: dict = {}
    unites: dict[str, str] = {}
    for code, annee, ind, unite, n, tx, diff in con.execute(
        f"""SELECT lpad(CODGEO_2026, 5, '0'), annee, indicateur, unite_de_compte, nombre, taux_pour_mille, est_diffuse
            FROM brut_S112 JOIN _communes ON code = lpad(CODGEO_2026, 5, '0')
            WHERE annee IN ({", ".join(repr(a) for a in annees)})"""
    ).fetchall():
        unites[ind] = unite
        val[code, annee, ind] = (nombre(n), nombre(tx)) if diff == "diff" else (None, None)
    indicateurs = sorted(unites)
    sortie: dict = {}
    for t in p.tous:
        membres = p.communes_de(t)
        if not any(k[0] in membres for k in val):
            continue
        commune = t.type == "commune"
        rangs = []
        for ind in indicateurs:
            cells = []
            for a in annees:
                vals = [val.get((c, a, ind)) for c in membres]
                if any(x is not None and x[0] is None for x in vals):
                    cells.append(cellule(None, "non_diffuse" if commune else "incalculable"))
                elif all(x is None for x in vals):
                    cells.append(cellule(None, "absent"))
                else:
                    cells.append(cellule(sum(x[0] for x in vals if x is not None)))
            if commune:
                x = val.get((t.code, annees[-1], ind))
                cells.append(cellule(x[1], decimales=1) if x and x[1] is not None
                             else cellule(None, "non_diffuse" if x else "absent"))
            rangs.append({"libelle": ind, "precision": unites[ind], "cellules": cells})
        if not commune and all(c["etat"] != "valeur" for r in rangs for c in r["cellules"]):
            sortie[t.cle] = [vue_absente(
                "delinquance", "Faits de délinquance enregistrés", "non_diffuse_maille",
                "Dans chaque catégorie, au moins une commune a une valeur que le ministère ne diffuse pas : additionner "
                "les autres donnerait un total incomplet. Les valeurs de chaque commune restent sur sa fiche.", "S112")]
            continue
        entetes = ["Catégorie", *annees] + ([f"Pour 1 000 habitants en {annees[-1]}"] if commune else [])
        notes = ["« Non diffusé » : le ministère ne publie pas les petits nombres d'une commune ; la valeur n'est pas "
                 "nulle pour autant."]
        if not commune:
            notes.append("« Non calculable » : au moins une commune a une valeur non diffusée, la somme serait "
                         "incomplète.")
        lecture = ("Faits enregistrés par la police et la gendarmerie là où ils ont été commis. Ils ne mesurent pas "
                   "toute la délinquance, seulement ce qui a été déclaré ou constaté.")
        sortie[t.cle] = [grille("delinquance", "Faits de délinquance enregistrés", "S112", f"{annees[0]}-{annees[-1]}",
                                entetes, rangs, lecture, notes)]
    return sortie

# ------------------------------------------------------------------------- énergie, numérique, construction, prix,
# soldes démographiques


def _num(x) -> float | None:
    return nombre(x) if x is not None else None


def _par_commune(con, sql: str, params: list | None = None) -> dict:
    """{code commune: [lignes]} pour une requête dont la première colonne est le code."""
    sortie: dict = {}
    for r in con.execute(sql, params or []).fetchall():
        if r[0]:
            sortie.setdefault(str(r[0]).strip().zfill(5), []).append(r[1:])
    return sortie


SECTEURS = [("RESIDENTIEL", "Résidentiel"), ("TERTIAIRE", "Tertiaire"), ("INDUSTRIE", "Industrie"),
            ("AGRICULTURE", "Agriculture"), ("INCONNU", "Secteur non renseigné")]
FILIERES = [("SOLAI", "Solaire"), ("EOLIE", "Éolien"), ("HYDLQ", "Hydraulique"), ("BIOEN", "Bioénergies"),
            ("GEOTH", "Géothermie"), ("MARIN", "Énergies marines")]


def vues_energie(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S133", "annee", "CODE GRAND SECTEUR"):
        conso = '"Conso totale (MWh)"'
        annees = [r[0] for r in con.execute(
            f"SELECT DISTINCT annee FROM brut_S133 WHERE TRY_CAST({conso} AS DOUBLE) IS NOT NULL ORDER BY 1").fetchall()]
        derniere = annees[-1]
        # (code, année, filière, secteur) -> (somme publiée, lignes secrètes)
        lignes = _par_commune(con, f"""SELECT "Code Commune", annee, FILIERE, "CODE GRAND SECTEUR",
                                              sum(TRY_CAST({conso} AS DOUBLE)),
                                              count(*) FILTER (WHERE TRY_CAST({conso} AS DOUBLE) IS NULL)
                                       FROM brut_S133 GROUP BY 1, 2, 3, 4""")
        for t in p.tous:
            membres = p.communes_de(t)
            if not any(c in lignes for c in membres):
                continue
            commune = t.type == "commune"
            cumul: dict = {}
            for c in membres:
                for an, fil, sect, v, secrets in lignes.get(c, []):
                    x = cumul.setdefault((an, fil, sect), [0.0, 0])
                    x[0] += v or 0
                    x[1] += secrets
            rangs = []
            for sect, lib in SECTEURS:
                cells = []
                for fil in ("Electricité", "Gaz"):
                    x = cumul.get((derniere, fil, sect))
                    if x is None:
                        cells.append({"texte": "—", "etat": "absent"})
                    elif x[1]:
                        cells.append({"texte": "secret" if commune else "non calculable",
                                      "etat": "secret" if commune else "incalculable"})
                    else:
                        cells.append(cellule(x[0]))
                if any(c["etat"] == "valeur" for c in cells) or any(c["etat"] in ("secret", "incalculable") for c in cells):
                    rangs.append({"libelle": lib, "cellules": cells})
            notes = ["« Secret » : le gestionnaire de réseau ne publie pas une consommation qui porte sur trop peu de "
                     "sites ; elle n'est pas nulle pour autant."]
            if not commune:
                notes.append("« Non calculable » : au moins une commune a une valeur secrète dans ce secteur.")
            sortie.setdefault(t.cle, []).append(grille(
                "secteurs_energie", "Consommation par secteur, en MWh", "S133", derniere,
                ["Secteur", "Électricité", "Gaz"], rangs,
                "Consommations relevées par les gestionnaires de réseaux, sans le fioul, le bois ni les autres énergies.",
                notes))
            depuis = str(contrat("S133").get("series_comparables_depuis") or annees[0])
            pts = []
            for an in [a for a in annees if a >= depuis]:
                vals = [cumul.get((an, fil, "RESIDENTIEL")) for fil in ("Electricité", "Gaz")]
                vals = [v for v in vals if v is not None]
                pts.append((int(an), None if not vals or any(v[1] for v in vals) else sum(v[0] for v in vals)))
            connus = [(a, v) for a, v in pts if v is not None]
            if len(connus) >= 2:
                sortie[t.cle].append(courbe(
                    "residentiel", "Consommation des logements, électricité et gaz", "S133", "MWh",
                    [{"nom": t.nom, "points": pts, "absent": "secret"}],
                    f"{formater(connus[-1][1])} MWh en {connus[-1][0]}, contre {formater(connus[0][1])} en "
                    f"{connus[0][0]}.",
                    [f"La série commence en {depuis} : cette année-là, les gestionnaires de réseaux ont changé la "
                     "répartition des sites entre secteurs, et les années antérieures ne se comparent pas."]))
    if _a_colonnes(con, "brut_S135", "codefiliere", "puismaxinstallee"):
        fin = con.execute("SELECT max(left(datemiseenservice_date, 4)) FROM brut_S135").fetchone()[0]
        lignes = _par_commune(con, """SELECT codeinseecommune, codefiliere, sum(TRY_CAST(puismaxinstallee AS DOUBLE)),
                                             sum(TRY_CAST(nbinstallations AS DOUBLE))
                                      FROM brut_S135 WHERE coalesce(codetechnologie, '') <> 'PPG.T' GROUP BY 1, 2""")
        dep = {}
        for c in p.communes_de(p.departement):
            for fil, kw, _ in lignes.get(c, []):
                dep[fil] = dep.get(fil, 0) + (kw or 0) / 1000
        for t in p.tous:
            v: dict = {}
            installations = 0.0
            for c in p.communes_de(t):
                for fil, kw, nb in lignes.get(c, []):
                    if fil in dict(FILIERES):
                        v[fil] = v.get(fil, 0) + (kw or 0) / 1000
                        installations += nb or 0
            if not any(v.values()):
                sortie.setdefault(t.cle, []).append({
                    "id": "filieres", "type": "faits", "titre": "Production d'électricité renouvelable par filière",
                    "source": "S135", "periode": fin, "notes": [], "lignes": [],
                    "lecture": f"Aucune installation de production d'électricité renouvelable raccordée fin {fin}."})
                continue
            vue = repartition("filieres", "Production d'électricité renouvelable par filière", "S135", fin,
                              FILIERES, v, [] if t.type == "departement" else [(p.departement.nom, dep)],
                              unite="MW", recensement=False)
            if vue["type"] == "repartition":
                for ligne in vue["lignes"]:
                    ligne["valeur_texte"] = formater(ligne["valeur"], 2)
                vue["total_texte"] = formater(sum(v.values()), 2)
                vue["notes"].append(f"{formater(installations)} installations, petites installations de toiture "
                                    "comprises (regroupées par commune par les gestionnaires).")
            elif vue["type"] == "etat":  # sous 20 « cas » : ici des mégawatts, pas des cas ; on donne les faits
                vue = {"id": "filieres", "type": "faits", "titre": "Production d'électricité renouvelable par filière",
                       "source": "S135", "periode": fin, "notes": [], "lecture": None,
                       "lignes": [{"libelle": lib, "valeur_texte": f"{formater(v[k], 2)} MW"}
                                  for k, lib in FILIERES if v.get(k)]}
            sortie.setdefault(t.cle, []).append(vue)
    return sortie


def vues_numerique(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S148", "INSEE_COM", "Locaux", "ftth"):
        return {}
    lignes = _par_commune(con, "SELECT INSEE_COM, Locaux, ftth, zone, oi FROM brut_S148")
    zones = {"ZTD": "Zone très dense", "zipri": "Zone d'initiative privée",
             "zipu": "Zone d'initiative publique (réseau des collectivités)"}
    sortie: dict = {}
    for t in p.tous:
        loc = raccord = 0.0
        vus = 0
        zone = oi = None
        for c in p.communes_de(t):
            for lo, ft, zo, o in lignes.get(c, []):
                loc += _num(lo) or 0
                raccord += _num(ft) or 0
                vus += 1
                zone, oi = zo, o
        if not vus:
            continue
        faits = [("Locaux à desservir", formater(loc)), ("Locaux raccordables à la fibre", formater(raccord)),
                 ("Locaux restant à raccorder", formater(max(loc - raccord, 0)))]
        if t.type == "commune":
            faits += [("Zone de déploiement", zones.get(str(zone), zone)), ("Opérateurs d'infrastructure", oi)]
        sortie[t.cle] = [{"id": "fibre", "type": "faits", "titre": "Raccordement à la fibre", "source": "S148",
                          "periode": None, "notes": [], "lecture": None,
                          "lignes": [{"libelle": a, "valeur_texte": str(b)} for a, b in faits if b]}]
    return sortie


def vues_construction(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S068", "COMM", "LOG_COM"):
        lignes = _par_commune(con, """SELECT COMM, ANNEE, TRY_CAST(LOG_AUT AS DOUBLE), TRY_CAST(LOG_COM AS DOUBLE)
                                      FROM brut_S068""")
        passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
        par: dict = {}
        for c, ls in lignes.items():
            par.setdefault(passage.get(c, c), []).extend(ls)
        annees = sorted({a for ls in par.values() for a, *_ in ls})
        for t in p.tous:
            aut: dict = {}
            com: dict = {}
            for c in p.communes_de(t):
                for an, la, lc in par.get(c, []):
                    if la is not None:
                        aut[an] = aut.get(an, 0) + la
                    if lc is not None:
                        com[an] = com.get(an, 0) + lc
            if not aut:
                continue
            series = [{"nom": "Logements autorisés", "points": [(int(a), aut.get(a)) for a in annees],
                       "absent": "pas encore connu"},
                      {"nom": "Logements commencés", "points": [(int(a), com.get(a)) for a in annees],
                       "absent": "pas encore connu"}]
            dernier = max((a for a in annees if a in com), default=None)
            lecture = (f"{formater(com[dernier])} logements commencés et {formater(aut.get(dernier, 0))} autorisés en "
                       f"{dernier}." if dernier else "")
            sortie.setdefault(t.cle, []).append(courbe(
                "construction", "Logements autorisés et commencés", "S068", "logements", series, lecture,
                ["La dernière année n'a pas encore ses mises en chantier : elles sont connues avec retard."]
                if dernier and dernier != annees[-1] else []))
    if _a_colonnes(con, "brut_S069", "code_geo", "med_prix_m2_whole_maison"):
        d = {r[0]: r[1:] for r in con.execute(
            """SELECT code_geo, med_prix_m2_whole_maison, nb_ventes_whole_maison, med_prix_m2_whole_appartement,
                      nb_ventes_whole_appartement FROM brut_S069 WHERE echelle_geo = 'commune'""").fetchall()}
        for t in p.communes:
            x = d.get(t.code)
            if not x:
                continue
            faits = []
            for lib, ventes_lib, prix, ventes in (("maisons", "Ventes de maisons", x[0], x[1]),
                                                  ("appartements", "Ventes d'appartements", x[2], x[3])):
                n = _num(ventes) or 0
                if n >= CONFIG.denominateur_non_diffusion and _num(prix) is not None:
                    faits.append((f"Prix médian au m², {lib}", f"{formater(_num(prix))} €"))
                faits.append((ventes_lib, formater(n) if n else "aucune"))
            sortie.setdefault(t.cle, []).append({
                "id": "prix", "type": "faits", "titre": "Prix des ventes de logements", "source": "S069",
                "periode": None, "notes": [f"Prix médian non publié sous {CONFIG.denominateur_non_diffusion} ventes."],
                "lecture": None, "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits]})
    return sortie


def vues_soldes(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S025", "RP_MEASURE"):
        return {}
    periodes = [r[0] for r in con.execute("SELECT DISTINCT TIME_PERIOD FROM brut_S025 WHERE RP_MEASURE = 'POP' "
                                          "ORDER BY 1 DESC LIMIT 2").fetchall()]
    if len(periodes) < 2:
        return {}
    fin, debut = periodes
    d = melodi(con, "brut_S025", p, {"RP_MEASURE": ["POP", "BRTH", "DEATH"], "OCS": "_T",
                                     "TIME_PERIOD": [debut, fin]}, ["RP_MEASURE", "TIME_PERIOD"])
    sortie: dict = {}
    for t in p.tous:
        v = {k: x[0] for k, x in d.get(t.cle, {}).items()}
        p1, p2 = v.get(("POP", debut)), v.get(("POP", fin))
        n, m = v.get(("BRTH", fin)), v.get(("DEATH", fin))
        if None in (p1, p2, n, m):
            continue
        naturel, total = n - m, p2 - p1
        faits = [(f"Population en {debut}", formater(p1)), (f"Population en {fin}", formater(p2)),
                 ("Naissances", formater(n)), ("Décès", formater(m)),
                 ("Solde naturel (naissances moins décès)", formater(naturel, 0, True)),
                 ("Solde migratoire apparent (arrivées moins départs)", formater(total - naturel, 0, True))]
        principal = "le solde naturel" if abs(naturel) >= abs(total - naturel) else "les arrivées et les départs"
        sortie[t.cle] = [{"id": "soldes", "type": "faits", "titre": f"Naissances, décès et migrations de {debut} à {fin}",
                          "source": "S025", "periode": f"{debut}-{fin}", "notes": [],
                          "lecture": f"L'évolution de la population s'explique surtout par {principal}.",
                          "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits]}]
    return sortie


# ------------------------------------------------------------------------- écoles, friches, risques majeurs


def _vers_communes(con, lignes: dict) -> dict:
    """Codes d'arrondissement et codes anciens rattachés à la commune de 2026 ; les lignes sont réunies."""
    from .indicateurs import commune_des_arrondissements

    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
    sortie: dict = {}
    for c, ls in lignes.items():
        c = commune_des_arrondissements(c)
        sortie.setdefault(passage.get(c, c), []).extend(ls)
    return sortie


def vues_ecoles(con, p: Portee) -> dict:
    if not (_a_colonnes(con, "brut_S106", "numero_ecole", "nombre_total_eleves")
            and _a_colonnes(con, "brut_S105", "identifiant_de_l_etablissement", "code_commune")):
        return {}
    rentree = con.execute("SELECT max(rentree_scolaire) FROM brut_S106").fetchone()[0]
    lignes = _vers_communes(con, _par_commune(con, """
        SELECT a.code_commune, e.secteur, count(*), sum(TRY_CAST(e.nombre_total_eleves AS DOUBLE))
        FROM brut_S106 e JOIN (SELECT identifiant_de_l_etablissement AS uai, any_value(code_commune) AS code_commune
                               FROM brut_S105 GROUP BY 1) a ON a.uai = e.numero_ecole
        WHERE e.rentree_scolaire = ? GROUP BY 1, 2""", [rentree]))
    sortie: dict = {}
    for t in p.tous:
        cumul: dict = {}
        for c in p.communes_de(t):
            for secteur, n, eleves in lignes.get(c, []):
                cle = "public" if secteur == "PUBLIC" else "prive"
                x = cumul.setdefault(cle, [0, 0.0])
                x[0] += n
                x[1] += eleves or 0
        if not cumul:
            sortie[t.cle] = [{"id": "ecoles", "type": "faits", "titre": "Écoles et élèves", "source": "S106",
                              "periode": rentree, "notes": [], "lignes": [],
                              "lecture": f"Aucune école publique ou privée sous contrat à la rentrée {rentree}."}]
            continue
        pu, pr = cumul.get("public", [0, 0.0]), cumul.get("prive", [0, 0.0])
        faits = [("Écoles publiques", formater(pu[0])), ("Élèves des écoles publiques", formater(pu[1])),
                 ("Écoles privées sous contrat", formater(pr[0])),
                 ("Élèves des écoles privées sous contrat", formater(pr[1]))]
        sortie[t.cle] = [{"id": "ecoles", "type": "faits", "titre": "Écoles et élèves", "source": "S106",
                          "periode": rentree, "notes": [], "lecture": None,
                          "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits]}]
    return sortie


PROFESSIONS_APL = [("infirmiers", "Infirmiers"), ("kinésithérapeutes", "Masseurs-kinésithérapeutes"),
                   ("chirurgiens-dentistes", "Chirurgiens-dentistes"), ("sages-femmes", "Sages-femmes")]


def vues_soignants(con, p: Portee) -> dict:
    """Accessibilité potentielle localisée aux autres professions de santé de proximité (DREES).

    Une intercommunalité ou le département : moyenne des APL communaux pondérée par la population standardisée,
    comme la DREES le prescrit pour agréger l'indicateur."""
    if not _a_colonnes(con, "brut_S315", "apl", "population_standardisee"):
        return {}
    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
    apl: dict[tuple[str, str], list[float]] = {}
    for code, valeur, poids, fichier in con.execute(
        "SELECT code_commune, TRY_CAST(apl AS DOUBLE), TRY_CAST(population_standardisee AS DOUBLE), fichier "
        "FROM brut_S315 WHERE code_commune IS NOT NULL"
    ).fetchall():
        prof = next((k for k, _ in PROFESSIONS_APL if k in fichier), None)
        if prof is None or valeur is None or poids is None:
            continue
        x = apl.setdefault((passage.get(code, code), prof), [0.0, 0.0])
        x[0] += valeur * poids
        x[1] += poids

    def moyenne(codes: list[str], prof: str) -> float | None:
        s = [apl[c, prof] for c in codes if (c, prof) in apl]
        poids = sum(x[1] for x in s)
        return sum(x[0] for x in s) / poids if poids else None

    tout = p.communes_de(p.departement)
    sortie: dict = {}
    for t in p.tous:
        membres = p.communes_de(t)
        rangs = []
        for prof, lib in PROFESSIONS_APL:
            ici = moyenne(membres, prof)
            if ici is None:
                continue
            cells = [cellule(ici, decimales=1)]
            if t.type != "departement":
                cells.append(cellule(moyenne(tout, prof), decimales=1))
            rangs.append({"libelle": lib, "precision": "ETP pour 100 000 habitants", "cellules": cells})
        if not rangs:
            continue
        entetes = ["Profession", "Ce territoire"] + ([p.departement.nom] if t.type != "departement" else [])
        sortie[t.cle] = [grille(
            "autres_soignants", "Accès aux autres professionnels de santé", "S315", "2024", entetes, rangs,
            "Équivalents temps plein accessibles pour 100 000 habitants, compte tenu de la distance et de l'âge de "
            "la population (indicateur d'accessibilité potentielle localisée).",
            [] if t.type == "commune" else ["Moyenne des communes pondérée par leur population standardisée, comme la "
                                            "DREES le prescrit."])]
    return sortie


HEBERGEMENTS = [("I551", "Hôtels", "PLACE", "chambres"), ("I553", "Campings", "PLACE", "emplacements"),
                ("I552B", "Résidences de tourisme", "BEDPLACE", "lits"),
                ("I552A", "Villages vacances et maisons familiales", "BEDPLACE", "lits"),
                ("I552C", "Auberges de jeunesse et centres sportifs", "BEDPLACE", "lits")]


def vues_tourisme(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S316", "ACTIVITY", "TOUR_MEASURE"):
        return {}
    annee = derniere_periode(con, "brut_S316")
    d = melodi(con, "brut_S316", p, {"UNIT_LOC_RANKING": "_T", "L_STAY": "_T", "TIME_PERIOD": annee,
                                     "ACTIVITY": [a for a, *_ in HEBERGEMENTS],
                                     "TOUR_MEASURE": ["UNIT_LOC", "PLACE", "BEDPLACE"]}, ["ACTIVITY", "TOUR_MEASURE"])
    sortie: dict = {}
    for t in p.tous:
        v = {k: x[0] for k, x in d.get(t.cle, {}).items()}
        if not v:
            continue
        rangs = [{"libelle": lib, "precision": unite,
                  "cellules": [cellule(v.get((act, "UNIT_LOC"))), cellule(v.get((act, mesure)))]}
                 for act, lib, mesure, unite in HEBERGEMENTS if v.get((act, "UNIT_LOC"))]  # types absents : omis
        total = sum(v.get((act, "UNIT_LOC")) or 0 for act, *_ in HEBERGEMENTS)
        lecture = (f"{formater(total)} établissements d'hébergement touristique au 1er janvier {annee}."
                   if total else f"Aucun hôtel, camping ni autre hébergement touristique recensé au 1er janvier {annee}.")
        sortie[t.cle] = [grille("hebergement_touristique", "Hébergement touristique", "S316", annee,
                                ["Hébergement", "Établissements", "Capacité"], rangs if total else [], lecture,
                                ["Hors meublés de tourisme et chambres d'hôtes, que l'INSEE ne recense pas ici."])]
    return sortie


def vues_flux(con, p: Portee) -> dict:
    """Où travaillent les actifs qui habitent le territoire, et d'où viennent ceux qui y travaillent, par zone.

    Aucune liste de communes triée par nombre d'actifs (RG20) : les flux sont regroupés en zones emboîtées (la
    commune, son intercommunalité, le département, au-delà)."""
    if not _a_colonnes(con, "brut_S314", "CODGEO", "DCLT"):
        return {}
    from .indicateurs import commune_des_arrondissements

    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
    geo = {c: (e, d) for c, e, d in con.execute("SELECT code, epci, departement FROM ref_communes").fetchall()}
    dep = p.departement.code

    def actuel(code: str) -> str:
        c = commune_des_arrondissements(str(code).strip())
        return passage.get(c, c)

    flux: dict[tuple[str, str], float] = {}
    for o, d, n in con.execute(
        "SELECT CODGEO, DCLT, TRY_CAST(NBFLUX_C20_ACTOCC15P AS DOUBLE) FROM brut_S314 "
        "WHERE left(CODGEO, 2) = ? OR left(DCLT, 2) = ?", [dep, dep]
    ).fetchall():
        k = (actuel(o), actuel(d))
        flux[k] = flux.get(k, 0.0) + (n or 0.0)

    def zone(t: Territoire, autre: str) -> str:
        e, d = geo.get(autre, (None, None))
        if t.type == "commune":
            if autre == t.code:
                return "commune"
            if e and e == geo.get(t.code, (None,))[0]:
                return "epci"
        elif t.type == "epci" and e == t.code:
            return "epci"
        return "departement" if d == dep else "ailleurs"

    libelles = {"commune": "Dans la commune", "epci": "Ailleurs dans l'intercommunalité",
                "departement": "Ailleurs dans le département", "ailleurs": "Hors du département"}
    sortie: dict = {}
    for t in p.tous:
        membres = set(p.communes_de(t))
        sorties: dict[str, float] = {}
        entrees: dict[str, float] = {}
        for (o, d), n in flux.items():
            if o in membres:
                z = "commune" if t.type != "commune" and d in membres else zone(t, d)
                sorties[z] = sorties.get(z, 0.0) + n
            if d in membres:
                z = "commune" if t.type != "commune" and o in membres else zone(t, o)
                entrees[z] = entrees.get(z, 0.0) + n
        if t.type == "epci":
            libs = {"commune": "Dans l'intercommunalité", "departement": "Ailleurs dans le département",
                    "ailleurs": "Hors du département"}
        elif t.type == "departement":
            libs = {"commune": "Dans le département", "ailleurs": "Hors du département"}
        else:
            libs = libelles
        cats = list(libs.items())
        vues = []
        for ident, titre, v in (("lieux_de_travail", "Où travaillent les actifs qui habitent ici", sorties),
                                ("origine_des_actifs", "D'où viennent les actifs qui travaillent ici", entrees)):
            if v:
                vue = repartition(ident, titre, "S314", "2020", cats, v, [], unite="actifs")
                vue.setdefault("notes", []).append("Recensement de 2020 : dernière édition de la base des flux "
                                                   "accessible à une adresse stable.")
                vues.append(vue)
        if vues:
            sortie[t.cle] = vues
    return sortie


TRANCHES_RFR = ["0 à 10 000", "10 001 à 12 000", "12 001 à 15 000", "15 001 à 20 000", "20 001 à 30 000",
                "30 001 à 50 000", "50 001 à 100 000", "+ de 100 000"]


def vues_ircom(con, p: Portee) -> dict:
    """Foyers fiscaux par tranche de revenu fiscal de référence : la DGFiP ne détaille que les communes assez
    peuplées, et ne donne pas ces tranches pour une intercommunalité."""
    if not _a_colonnes(con, "brut_S210", "tranche", "foyers", "code_commune"):
        return {}
    titres = " ".join(f.get("titre", "") for f in lire_verrou().get("S210", {}).get("fichiers", []))
    m = re.search(r"revenus de (\d{4})", titres)
    lignes = _par_commune(con, "SELECT code_commune, tranche, foyers FROM brut_S210 WHERE tranche <> 'Total'")
    sortie: dict = {}
    for t in p.communes:
        ls = dict(lignes.get(t.code, []))
        if not ls:
            continue
        titre = "Foyers fiscaux par tranche de revenu fiscal de référence"
        if any(_num(v) is None for v in ls.values()):
            sortie[t.cle] = [vue_absente("tranches_rfr", titre, "secret",
                                         "La DGFiP couvre au moins une tranche par le secret statistique.", "S210")]
            continue
        cats = [(tr, f"{tr} €") for tr in TRANCHES_RFR if tr in ls]
        vue = repartition("tranches_rfr", titre, "S210", m.group(1) if m else None, cats,
                          {k: _num(v) for k, v in ls.items()}, [], unite="foyers", recensement=False)
        sortie[t.cle] = [vue]
    return sortie


STATUTS_FRICHES = [("friche sans projet", "Friches sans projet"), ("friche avec projet", "Friches avec projet"),
                   ("friche potentielle", "Friches potentielles, à confirmer"),
                   ("friche reconvertie", "Friches reconverties")]


def vues_friches(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S079", "site_statut", "comm_insee"):
        return {}
    lignes = _vers_communes(con, _par_commune(con, """
        SELECT comm_insee, site_statut, count(DISTINCT site_id),
               sum(TRY_CAST(unite_fonciere_surface AS DOUBLE)), count(TRY_CAST(unite_fonciere_surface AS DOUBLE))
        FROM brut_S079 GROUP BY 1, 2"""))
    sortie: dict = {}
    for t in p.tous:
        cumul: dict = {}
        for c in p.communes_de(t):
            for statut, n, m2, connues in lignes.get(c, []):
                x = cumul.setdefault(statut, [0, 0.0, 0])
                x[0] += n
                x[1] += m2 or 0
                x[2] += connues
        if not cumul:
            sortie[t.cle] = [{"id": "friches", "type": "faits", "titre": "Friches recensées dans Cartofriches",
                              "source": "S079", "periode": None, "notes": [], "lignes": [],
                              "lecture": "Aucun site n'est recensé dans Cartofriches. Le recensement dépend des "
                                         "contributions locales : une friche peut exister sans y figurer."}]
            continue
        faits = [(lib, formater(cumul[s][0])) for s, lib in STATUTS_FRICHES if s in cumul]
        actives = [cumul[s] for s, _ in STATUTS_FRICHES[:3] if s in cumul]
        if actives:
            sites, connues = sum(x[0] for x in actives), sum(x[2] for x in actives)
            texte = f"{formater(sum(x[1] for x in actives) / 10000, 1)} ha"
            if connues < sites:
                texte += f" (surface connue pour {formater(connues)} sites sur {formater(sites)})"
            faits.append(("Surface des unités foncières des friches non reconverties", texte))
        sortie[t.cle] = [{"id": "friches", "type": "faits", "titre": "Friches recensées dans Cartofriches",
                          "source": "S079", "periode": None, "lecture": None,
                          "notes": ["Le recensement dépend des contributions locales : une friche peut exister sans "
                                    "y figurer. Une friche potentielle vient d'une base nationale et n'a pas encore "
                                    "été confirmée sur place."],
                          "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits]}]
    return sortie


def vues_risques_majeurs(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S117", "cod_commune", "lib_risque", "num_risque"):
        return {}
    # Les codes à deux chiffres sont les risques ; un code plus long en précise la forme (112 pour l'inondation 11).
    lignes = _vers_communes(con, _par_commune(con, "SELECT DISTINCT cod_commune, num_risque, lib_risque FROM brut_S117"))
    sortie: dict = {}
    for t in p.tous:
        membres = p.communes_de(t)
        if t.type == "commune":
            risques = sorted(set(lignes.get(t.code, [])))
            principaux = [(n, lib) for n, lib in risques if len(n) <= 2 or not n.isdigit()]
            if not principaux:
                sortie[t.cle] = [{"id": "risques_majeurs", "type": "faits", "titre": "Risques majeurs recensés",
                                  "source": "S117", "periode": None, "notes": [], "lignes": [],
                                  "lecture": "La base GASPAR ne recense aucun risque majeur pour cette commune."}]
                continue
            rangs = []
            for n, lib in principaux:
                formes = [f.lower() if f[:3] != "Par" else f[4:] for m, f in risques if m != n and m.startswith(n)]
                rangs.append({"libelle": lib, "valeur_texte": " ; ".join(formes) if formes else "—"})
            sortie[t.cle] = [{"id": "risques_majeurs", "type": "faits", "titre": "Risques majeurs recensés",
                              "source": "S117", "periode": None, "notes": [], "lignes": rangs,
                              "lecture": f"{formater(len(principaux))} risques majeurs recensés par le dossier "
                                         "départemental des risques majeurs."}]
            continue
        compte: dict = {}
        for c in membres:
            for n, lib in set(lignes.get(c, [])):
                if len(n) <= 2 or not n.isdigit():
                    compte[lib] = compte.get(lib, 0) + 1
        if not compte:
            continue
        rangs = [{"libelle": lib, "cellules": [cellule(n), {"texte": f"{formater(100 * n / len(membres))} %",
                                                             "etat": "valeur"}]}
                 for lib, n in sorted(compte.items(), key=lambda kv: (-kv[1], kv[0]))]
        sortie[t.cle] = [grille("risques_majeurs", "Risques majeurs recensés", "S117", None,
                                ["Risque", "Communes concernées", "Part des communes"], rangs,
                                f"{formater(len(membres))} communes ; un risque compte une fois par commune.")]
    return sortie


# ------------------------------------------------------------------------- agriculture, cours d'eau, climat

SANS_EXPLOITATION = "Sans exploitation"
SECRET_AGRESTE = {"texte": "secret statistique", "etat": "secret"}


def _millesime_url(sid: str) -> str | None:
    """Millésime écrit dans l'adresse du jeu (« …-en-2020-… »), lu au verrou : aucune date en dur."""
    for f in lire_verrou().get(sid, {}).get("fichiers", []):
        m = re.search(r"-en-(\d{4})(?:-|/)", f.get("url", ""))
        if m:
            return m.group(1)
    return None


def _une_valeur(lignes: list) -> tuple[str, str | None]:
    """Valeur communale d'un fichier par commune : (« valeur », texte), (« secret », None), (« plusieurs », None)
    quand plusieurs communes du fichier sont devenues une seule, ou (« absente », None)."""
    if not lignes:
        return "absente", None
    if len(lignes) > 1:
        return "plusieurs", None
    v = lignes[0][0]
    return ("valeur", str(v).strip()) if v is not None and str(v).strip() else ("secret", None)


def _part_agricole(lignes: list, sans_exploitation: bool) -> str | None:
    etat, v = _une_valeur(lignes)
    if sans_exploitation:
        return "sans objet, aucune exploitation"
    if etat == "valeur":
        x = nombre(v)
        return f"{formater(x, 0 if x == round(x) else 1)} %" if x is not None else None
    return {"secret": "couverte par le secret statistique",
            "plusieurs": "non calculable (communes fusionnées depuis le recensement)"}.get(etat)


SAU_CULTURES = [
    ("terres_arables", "Terres arables", None),
    ("terres_arables_cereales", "Céréales", "dont"),
    ("terres_arables_oleagineux", "Oléagineux", "dont"),
    ("terres_arables_fourrageres", "Cultures fourragères", "dont"),
    ("cultures_permanentes", "Cultures permanentes", None),
    ("cultures_permanentes_vigne", "Vigne", "dont"),
    ("cultures_permanentes_fruits", "Vergers", "dont"),
    ("herbe", "Surfaces toujours en herbe", None),
]


def vues_agriculture(con, p: Portee) -> dict:
    """Recensement agricole 2020, repris par l'ADEME (TACCT) : orientation, âge des exploitants, irrigation par
    commune ; surface agricole utilisée par type de culture pour l'intercommunalité."""
    if not _a_colonnes(con, "brut_S317", "code_geographique", "otex_12_postes"):
        return {}
    annee = _millesime_url("S317")
    otex = _vers_communes(con, _par_commune(con, "SELECT code_geographique, otex_12_postes FROM brut_S317"))
    age = (_vers_communes(con, _par_commune(con, "SELECT code_geographique, agriculture_part_over_55 FROM brut_S318"))
           if _a_colonnes(con, "brut_S318", "agriculture_part_over_55") else None)
    irr = (_vers_communes(con, _par_commune(con, "SELECT code_geographique, part_irr_SAU_2020 FROM brut_S319"))
           if _a_colonnes(con, "brut_S319", "part_irr_SAU_2020") else None)
    sau = ({r[0]: r[1:] for r in con.execute(
        "SELECT epci, " + ", ".join(f"superficie_sau{'_' + k if k else ''}, exploitation_sau{'_' + k if k else ''}"
                                    for k in [""] + [c for c, *_ in SAU_CULTURES]) + " FROM brut_S320").fetchall()}
           if _a_colonnes(con, "brut_S320", "superficie_sau", "epci") else {})
    note_ademe = ("Résultats communaux du recensement agricole d'Agreste, repris par l'outil TACCT de l'ADEME ; une "
                  "exploitation est rattachée à la commune de son siège.")
    sortie: dict = {}
    for t in p.tous:
        vues = []
        if t.type == "commune":
            etat, lib = _une_valeur(otex.get(t.code, []))
            if etat == "absente":
                continue
            sans = lib == SANS_EXPLOITATION
            orientation = ("aucune exploitation agricole n'a son siège dans la commune" if sans
                           else lib if etat == "valeur" else
                           "non calculable (communes fusionnées depuis le recensement)" if etat == "plusieurs"
                           else "non renseignée")
            faits = [("Orientation agricole dominante", orientation)]
            if age is not None and (x := _part_agricole(age.get(t.code, []), sans)):
                faits.append(("Chefs d'exploitation et coexploitants de 55 ans ou plus", x))
            if irr is not None and (x := _part_agricole(irr.get(t.code, []), sans)):
                faits.append(("Part de la surface agricole irriguée", x))
            vues.append({"id": "agriculture", "type": "faits", "titre": "Agriculture", "source": "S317",
                         "periode": annee, "lecture": None, "notes": [note_ademe],
                         "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits]})
        else:
            compte: dict[str, int] = {}
            for c in p.communes_de(t):
                etat, lib = _une_valeur(otex.get(c, []))
                if etat == "valeur":
                    compte[lib] = compte.get(lib, 0) + 1
            if compte:
                n = sum(compte.values())
                rangs = [{"libelle": lib, "cellules": [cellule(k), {"texte": f"{formater(100 * k / n)} %",
                                                                    "etat": "valeur"}]}
                         for lib, k in sorted(compte.items(), key=lambda kv: (kv[0] == SANS_EXPLOITATION, -kv[1],
                                                                                kv[0]))]
                vues.append(grille("orientations_agricoles", "Orientation agricole dominante des communes", "S317",
                                   annee, ["Orientation", "Communes", "Part des communes"], rangs,
                                   f"{formater(n)} communes classées ; une commune est rattachée à la production qui "
                                   "fait au moins les deux tiers de la production de ses exploitations.",
                                   [note_ademe]))
        if t.type == "epci" and t.code in sau:
            x = sau[t.code]
            total = _num(x[0])
            rangs = []
            for i, (_, lib, dont) in enumerate(SAU_CULTURES, start=1):
                surf, expl = _num(x[2 * i]), _num(x[2 * i + 1])
                rangs.append({"libelle": lib, "precision": dont,
                              "cellules": [cellule(surf) if surf is not None else SECRET_AGRESTE,
                                           ({"texte": f"{formater(100 * surf / total, 1 if surf < total / 100 else 0)} %",
                                             "etat": "valeur"}
                                            if surf is not None and total else SECRET_AGRESTE),
                                           cellule(expl) if expl is not None else SECRET_AGRESTE]})
            lecture = (f"{formater(total)} hectares de surface agricole utilisée, exploités par "
                       f"{formater(_num(x[1]))} exploitations ayant leur siège dans l'intercommunalité."
                       if total is not None and _num(x[1]) is not None else None)
            vues.append(grille("surface_agricole", "Surface agricole utilisée par type de culture", "S320", annee,
                               ["Culture", "Hectares", "Part de la surface", "Exploitations"], rangs, lecture,
                               ["Surfaces des exploitations ayant leur siège dans l'intercommunalité, où qu'elles "
                                "soient situées. Une exploitation compte dans chaque culture qu'elle pratique.",
                                "Une cellule couverte par le secret statistique ne veut pas dire que la culture est "
                                "absente."]))
        if vues:
            sortie[t.cle] = vues
    return sortie


ETATS_ECOLOGIQUES = {"1": "Très bon", "2": "Bon", "3": "Moyen", "4": "Médiocre", "5": "Mauvais", "U": "Non déterminé"}


def vues_cours_d_eau(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S321", "code_geographique", "cours_d_eau", "etat_ecologique"):
        return {}
    lignes = _vers_communes(con, _par_commune(
        con, "SELECT code_geographique, cours_d_eau, etat_ecologique FROM brut_S321 WHERE cours_d_eau IS NOT NULL"))
    notes = ["État écologique évalué par les agences de l'eau pour la directive-cadre sur l'eau, réévalué tous les "
             "six ans ; un cours d'eau sans station de mesure est évalué d'après les pressions qu'il subit.",
             "Le bon état écologique ne dit rien de la baignade, qui relève d'un contrôle sanitaire distinct."]
    sortie: dict = {}
    for t in p.tous:
        if t.type == "commune":
            ls = sorted(set(lignes.get(t.code, [])), key=lambda x: (str(x[0]).lower()))
            if not ls:
                continue
            rangs = [{"libelle": nom[:1].upper() + nom[1:], "valeur_texte": ETATS_ECOLOGIQUES.get(str(e), "—")}
                     for nom, e in ls]
            bons = sum(1 for _, e in ls if str(e) in ("1", "2"))
            sortie[t.cle] = [{"id": "cours_d_eau", "type": "faits", "titre": "État écologique des cours d'eau",
                              "source": "S321", "periode": None, "notes": notes, "lignes": rangs,
                              "lecture": f"{formater(bons)} cours d'eau sur {formater(len(ls))} en bon ou très bon "
                                         "état écologique."}]
            continue
        noms: dict[str, str] = {}
        for c in p.communes_de(t):
            for nom, e in lignes.get(c, []):
                noms.setdefault(nom, str(e))
        if not noms:
            continue
        compte: dict[str, int] = {}
        for e in noms.values():
            compte[e] = compte.get(e, 0) + 1
        rangs = [{"libelle": lib, "cellules": [cellule(compte[k]), {"texte": f"{formater(100 * compte[k] / len(noms))} %",
                                                                     "etat": "valeur"}]}
                 for k, lib in ETATS_ECOLOGIQUES.items() if k in compte]
        sortie[t.cle] = [grille("cours_d_eau", "État écologique des cours d'eau", "S321", None,
                                ["État écologique", "Cours d'eau", "Part des cours d'eau"], rangs,
                                f"{formater(len(noms))} cours d'eau ou tronçons nommés traversent le territoire.",
                                notes)]
    return sortie


CLIMADIAG = "https://meteofrance.com/climadiag-commune"


def vues_climat_futur(con, p: Portee) -> dict:
    """Aucun tableau ouvert par commune : renvoi vers le service de Météo-France (fonction F-EVO-04)."""
    sortie: dict = {}
    for t in p.tous:
        sortie[t.cle] = [{"id": "climat_futur", "type": "faits", "titre": "Climat futur", "source": None,
                          "periode": None, "notes": [], "lignes": [],
                          "lecture": "Les projections de jours très chauds, de sécheresse et de précipitations selon la "
                                     "trajectoire de réchauffement de référence pour l'adaptation ne sont pas encore "
                                     "reprises ici : Météo-France ne les publie par commune que dans son service "
                                     "Climadiag Commune, et en données brutes sur une grille de 8 km.",
                          "lien": {"texte": "Ouvrir Climadiag Commune (Météo-France)", "url": CLIMADIAG}}]
    return sortie


CONSTRUCTEURS = {
    "Démographie": vues_demographie,
    "Revenus et social": vues_revenus,
    "Emploi et économie": vues_emploi,
    "Logement": vues_logement,
    "Foncier": vues_foncier,
    "Équipements et services": vues_equipements,
    "Santé": vues_sante,
    "Finances locales": vues_finances,
    "Contexte territorial": vues_contexte,
    "Éducation": vues_education,
    "Sécurité": vues_securite,
    "Environnement et risques": vues_risques,
    "Énergie": vues_energie,
    "Numérique": vues_numerique,
    "Acteurs et gouvernance": acteurs.vues_acteurs,
}
# Vues ajoutées à un thème déjà construit, et vues déplacées d'un thème à l'autre (par identifiant).
COMPLEMENTS = {
    "Démographie": lambda con, p: _fusion(vues_demographie_menages(con, p), vues_categories_sociales(con, p),
                                          vues_soldes(con, p), anticiper.populations_legales(con, p),
                                          anticiper.vues(con, p)),
    "Logement": lambda con, p: _fusion(vues_logement_social(con, p), vues_construction(con, p)),
    "Emploi et économie": lambda con, p: _fusion(vues_flux(con, p), vues_tourisme(con, p), vues_agriculture(con, p)),
    "Santé": vues_soignants,
    "Éducation": vues_ecoles,
    "Revenus et social": vues_ircom,
    "Foncier": vues_friches,
    "Environnement et risques": lambda con, p: _fusion(vues_risques_majeurs(con, p), vues_cours_d_eau(con, p),
                                                       vues_climat_futur(con, p)),
    "Contexte territorial": acteurs.vues_aire_attraction,
}


def _fusion(*dicts: dict) -> dict:
    sortie: dict = {}
    for d in dicts:
        for k, v in d.items():
            sortie.setdefault(k, []).extend(v)
    return sortie

DEPLACEES = {"voitures": "mobilites", "transport": "mobilites", "lieux_de_travail": "mobilites",
             "origine_des_actifs": "mobilites"}


def calculer_vues(con: duckdb.DuckDBPyConnection, p: Portee) -> dict[tuple[str, str], dict[str, list[dict]]]:
    """{(type, code): {slug du thème: [vues]}}, pour chaque territoire publié."""
    sortie: dict = {t.cle: {} for t in p.tous}
    fusionnees = (
        {r[0] for r in con.execute("SELECT DISTINCT code_actuel FROM ref_anciennes").fetchall()}
        if existe(con, "ref_anciennes")
        else set()
    )
    for theme, construire in CONSTRUCTEURS.items():
        resultat = construire(con, p)
        if theme in COMPLEMENTS:
            for cle, vues in COMPLEMENTS[theme](con, p).items():
                resultat.setdefault(cle, []).extend(vues)
        for cle, vues in resultat.items():
            if cle in sortie:
                for v in vues:
                    v["methode"] = METHODES_VUES.get(v["id"], [])
                    if v["id"] == "population" and v["type"] == "courbe":
                        points = [(x, y) for x, y, _ in v["series"][0]["points"]]
                        v["alertes"] = ruptures(points, cle[0] == "commune" and cle[1] in fusionnees)
                sortie[cle][slug_theme(theme)] = vues
    for themes in sortie.values():
        for slug in list(themes):
            garder = []
            for v in themes[slug]:
                (themes.setdefault(DEPLACEES[v["id"]], []) if v["id"] in DEPLACEES else garder).append(v)
            themes[slug] = garder
    return sortie
