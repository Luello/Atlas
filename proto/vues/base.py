"""Socle des vues détaillées : thèmes, territoires publiés, lecture des jeux et mise en forme des vues."""

from __future__ import annotations

import csv
import re
import unicodedata
from dataclasses import dataclass

import duckdb

from ..acquisition import lire_verrou
from ..chargement import colonnes, existe
from ..config import CONFIG
from ..formats import formater
from ..indicateurs import nombre
from ..regles import MOTS_FIABILITE, fiabilite_recensement

# Thèmes du registre V1 dans son ordre, chacun avec la question à laquelle sa page répond.
THEMES = [
    ("Démographie", "Combien d'habitants, de quels âges, et comment la population évolue-t-elle ?"),
    ("Revenus et social", "De quoi vivent les ménages, et qui est en situation de fragilité ?"),
    ("Emploi et économie", "Quels emplois et quelles activités, agriculture comprise, font vivre le territoire ?"),
    ("Logement", "Le parc de logements répond-il aux besoins des habitants ?"),
    ("Foncier", "Combien d'espaces ont été consommés, pour quoi, et quelles friches restent à reconvertir ?"),
    ("Équipements et services", "Quels services de proximité les habitants trouvent-ils sur place ?"),
    ("Santé", "Les habitants accèdent-ils aux soins de proximité ?"),
    ("Éducation", "Quelle offre scolaire, quels élèves, et quels niveaux de diplôme ?"),
    ("Sécurité", "Quels faits de délinquance sont enregistrés, et comment évoluent-ils ?"),
    ("Environnement et risques",
     "À quels risques naturels et technologiques le territoire est-il exposé, et dans quel état sont ses eaux ?"),
    ("Énergie", "Combien d'énergie consomme-t-on, et quelle part est produite sur le territoire ?"),
    ("Mobilités", "Comment les habitants se déplacent-ils au quotidien ?"),
    ("Numérique", "Le territoire est-il raccordé au très haut débit ?"),
    ("Finances locales", "Quelles ressources, quelles charges et quelles marges de manœuvre pour la collectivité ?"),
    ("Contexte territorial", "Dans quels ensembles et quels zonages le territoire s'inscrit-il ?"),
    ("Acteurs et gouvernance", "Qui décide sur le territoire, et avec quels dispositifs ?"),
]
OBJET_MELODI = {"commune": "COM", "epci": "EPCI", "departement": "DEP"}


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
    sans_barre: tuple[str, ...] = (),
) -> dict:
    """Répartition en parts, comparée aux références. Sous 20 cas, rien n'est publié (RG16). Une catégorie `sans_barre`
    compte dans le total et dans les parts, sans avoir sa ligne (elle est dite dans le texte)."""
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
        if v is None or cle in sans_barre:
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
    cats: list[tuple],
    lecture: str,
    notes: list[str] | None = None,
    decimales: int = 0,
) -> dict:
    """Barres empilées. `cats` : (libellé, une valeur par période), et au besoin le rang de sa couleur, pour qu'une
    catégorie garde la sienne sur toutes les fiches, même quand une autre, toute à zéro, n'y figure pas."""
    cats = [c for c in cats if any(x for x in c[1])]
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
            | ({"teinte": teinte[0]} if teinte else {})
            for n, v, *teinte in cats
        ],
        "totaux": [formater(sum(c[1][i] for c in cats), decimales) for i in range(len(periodes))],
    }


def barres_annuelles(
    ident: str,
    titre: str,
    source: str,
    unite: str,
    mesure: str,
    points: list[tuple[int, float | None]],
    details: list[tuple[str, list[float | None]]],
    lecture: str,
    plus: str,
    moins: str,
    notes: list[str] | None = None,
    decimales: int = 0,
) -> dict:
    """Un solde par année, au-dessus ou au-dessous de zéro. `details` : ce qui compose le solde, sur les mêmes années ;
    `plus` et `moins` : le sens de chaque côté, écrit dans la légende (la couleur ne le porte jamais seule)."""
    annees = [a for a, _ in points]
    return {
        "id": ident,
        "type": "barres_annuelles",
        "titre": titre,
        "source": source,
        "unite": unite,
        "mesure": mesure,
        "lecture": lecture,
        "notes": notes or [],
        "periode": f"{annees[0]}-{annees[-1]}" if annees else None,
        "annees": annees,
        "valeurs": [None if v is None else round(v, 3) for _, v in points],
        "textes": [formater(v, decimales, True) for _, v in points],
        "details": [{"nom": n, "textes": [formater(v, decimales) for v in vals]} for n, vals in details],
        "plus": plus,
        "moins": moins,
    }


# ------------------------------------------------------------------------- ménages, diplômes, risques, logement social,
# délinquance


def grille(ident: str, titre: str, source: str, periode: str | None, entetes: list[str], lignes: list[dict],
           lecture: str | None, notes: list[str] | None = None) -> dict:
    """Tableau à double entrée ; chaque cellule porte son texte et son état (une valeur non diffusée reste dite)."""
    return {"id": ident, "type": "grille", "titre": titre, "source": source, "periode": periode, "lecture": lecture,
            "notes": notes or [], "entetes": entetes, "lignes": lignes}


def marquer_evolutions(cellules: list[dict], valeurs: list[float | None], reperes: list, decimales: int = 0) -> None:
    """Ajoute à chaque cellule d'une suite d'années son évolution depuis la précédente : sens et écart signé, en
    valeur absolue (un pourcentage sur de petits nombres grossirait les écarts). Rien si l'une des deux manque : une
    valeur non diffusée n'est jamais comparée. Le sens ne dit pas si c'est bien ou mal, seulement si ça monte."""
    for i in range(1, len(valeurs)):
        avant, apres = valeurs[i - 1], valeurs[i]
        if avant is None or apres is None:
            continue
        ecart = round(apres - avant, decimales)
        cellules[i]["evolution"] = {
            "sens": "hausse" if ecart > 0 else "baisse" if ecart < 0 else "stable",
            "ecart": formater(ecart, decimales, signe=True),
            "depuis": str(reperes[i - 1]),
        }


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


# ------------------------------------------------------------------------- écoles, friches, risques majeurs


def _vers_communes(con, lignes: dict) -> dict:
    """Codes d'arrondissement et codes anciens rattachés à la commune de 2026 ; les lignes sont réunies."""
    from ..indicateurs import commune_des_arrondissements

    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
    sortie: dict = {}
    for c, ls in lignes.items():
        c = commune_des_arrondissements(c)
        sortie.setdefault(passage.get(c, c), []).extend(ls)
    return sortie


def _millesime_url(sid: str) -> str | None:
    """Millésime écrit dans l'adresse du jeu (« …-en-2020-… », ou « millesime=2025-01 » de l'API DiDo du SDES), lu
    au verrou : aucune date en dur."""
    for f in lire_verrou().get(sid, {}).get("fichiers", []):
        m = re.search(r"-en-(\d{4})(?:-|/)|[?&]millesime=(\d{4})-", f.get("url", ""))
        if m:
            return m.group(1) or m.group(2)
    return None
