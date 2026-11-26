"""Vues détaillées par thème : séries et répartitions tirées des fichiers déjà acquis.

Le registre des indicateurs décrit les valeurs comparées entre communes ; ces vues n'y ajoutent aucun
indicateur. Elles montrent ce que les mêmes fichiers disent de plus sur un territoire : l'évolution dans le
temps et le détail d'une valeur. Elles suivent les mêmes règles : valeur du producteur reprise telle quelle,
secret repris tel quel (RG42), non-diffusion sous 20 cas (RG16), fiabilité selon l'effectif (RG41), libellés
des métadonnées du producteur, phrases par modèles (RG30), aucune liste classée par valeur (RG20).

Les années viennent des données, jamais d'une date écrite en dur. Une vue dont le fichier ou les colonnes
manquent n'est pas produite : le thème affiche alors ce qui reste.

Les vues sont rangées par familles de thèmes dans `proto/vues/` ; ce module les assemble."""

from __future__ import annotations

import duckdb

from . import acteurs, anticiper
from .anomalies import ruptures
from .chargement import existe
from .vues.base import (  # noqa: F401  (réexport : l'ancien module rassemblait tout)
    OBJET_MELODI,
    THEMES,
    Portee,
    Territoire,
    _a_colonnes,
    _filtre,
    _millesime_url,
    _num,
    _par_commune,
    _refs,
    _repartitions,
    _vers_communes,
    additionner,
    cellule,
    courbe,
    date_fr,
    derniere_periode,
    empilees,
    fiabilite_effectif,
    grille,
    libelles_metadonnees,
    melodi,
    portee,
    repartition,
    slug_theme,
    vue_absente,
)
from .vues.economie import (  # noqa: F401  (réexport : l'ancien module rassemblait tout)
    DESTINATIONS,
    HEBERGEMENTS,
    SANS_EXPLOITATION,
    SAU_CULTURES,
    SECRET_AGRESTE,
    _part_agricole,
    _une_valeur,
    vues_agriculture,
    vues_demandeurs,
    vues_emploi,
    vues_flux,
    vues_numerique,
    vues_ouvertures,
    vues_procedures,
    vues_salaries,
    vues_spheres,
    vues_tourisme,
)
from .vues.environnement import (  # noqa: F401  (réexport : l'ancien module rassemblait tout)
    CLIMADIAG,
    ETATS_ECOLOGIQUES,
    FILIERES,
    SECTEURS,
    vues_climat_futur,
    vues_cours_d_eau,
    vues_energie,
    vues_risques,
    vues_risques_majeurs,
)
from .vues.habitat import (  # noqa: F401  (réexport : l'ancien module rassemblait tout)
    DECOUPAGES_LOGEMENT,
    SRU_FAITS,
    STATUTS_FRICHES,
    TOTAUX_LOGEMENT,
    fait_sru,
    vues_construction,
    vues_equipements,
    vues_foncier,
    vues_friches,
    vues_logement,
    vues_logement_social,
    vues_parc_social,
)
from .vues.institutions import (  # noqa: F401  (réexport : l'ancien module rassemblait tout)
    AGREGATS,
    TAXES,
    vues_contexte,
    vues_finances,
    vues_taux,
)
from .vues.methodes import (  # noqa: F401  (réexport : l'ancien module rassemblait tout)
    DECOUPE,
    METHODES_VUES,
    RP,
)
from .vues.quartiers import vues_quartiers
from .vues.societe import (  # noqa: F401  (réexport : l'ancien module rassemblait tout)
    CATEGORIES_SOCIALES,
    PROFESSIONS_APL,
    REVENU,
    TRANCHES_AGE,
    TRANCHES_RFR,
    absence_filosofi,
    apl_series,
    vues_categories_sociales,
    vues_demographie,
    vues_demographie_menages,
    vues_ecoles,
    vues_education,
    vues_etat_civil,
    vues_ircom,
    vues_migrations,
    vues_revenus,
    vues_sante,
    vues_securite,
    vues_soignants,
    vues_soldes,
)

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
    "Démographie": lambda con, p: _fusion(vues_etat_civil(con, p), vues_soldes(con, p), vues_migrations(con, p),
                                          vues_demographie_menages(con, p), vues_categories_sociales(con, p),
                                          anticiper.populations_legales(con, p), vues_quartiers(con, p),
                                          anticiper.vues(con, p)),
    "Logement": lambda con, p: _fusion(vues_logement_social(con, p), vues_parc_social(con, p),
                                       vues_construction(con, p)),
    "Emploi et économie": lambda con, p: _fusion(vues_salaries(con, p), vues_spheres(con, p),
                                                 vues_demandeurs(con, p), vues_ouvertures(con, p),
                                                 vues_procedures(con, p), vues_flux(con, p), vues_tourisme(con, p),
                                                 vues_agriculture(con, p)),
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
