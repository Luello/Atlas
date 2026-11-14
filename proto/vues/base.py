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
from .methodes import DECOUPE, METHODES_VUES, RP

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
    """Millésime écrit dans l'adresse du jeu (« …-en-2020-… »), lu au verrou : aucune date en dur."""
    for f in lire_verrou().get(sid, {}).get("fichiers", []):
        m = re.search(r"-en-(\d{4})(?:-|/)", f.get("url", ""))
        if m:
            return m.group(1)
    return None
