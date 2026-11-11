"""Détecteurs d'anomalies : chaque valeur surprenante est signalée avec son explication la plus probable.

Un détecteur ne corrige rien et ne masque rien : la valeur et son état restent ceux que les règles ont donnés. Il dit ce
qui étonne et pourquoi, pour que l'agent sache quoi vérifier et que T puisse trancher. Une seule exception : quand la
raison affichée est fausse (une capacité de désendettement « sous 20 cas » alors que l'épargne est négative), l'explication
du détecteur la remplace. L'état de la valeur, lui, ne change pas.

Les seuils de détection sont dans la configuration et marqués provisoires : ce sont des seuils statistiques, qui relèvent
de T. Les explications sont des modèles de phrases (RG30) ; aucune ne classe les communes (RG20).
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass

import duckdb

from .config import CONFIG
from .formats import formater

# Indicateurs dont le numérateur est une partie du dénominateur : une part hors de 0 à 100 % est impossible.
PARTS = {"D04", "D07", "D08", "ED2", "L01S", "L01V", "L02", "L04", "M01", "M02", "N01", "R02"}
# Rapports dont le dénominateur doit être positif pour avoir un sens.
# Seulement des montants : pour un effectif (D05), zéro est bien « moins de 20 cas » et la raison affichée est juste.
DENOMINATEUR_POSITIF = {"FI2": "les recettes de fonctionnement", "FI3": "l'épargne brute"}


@dataclass(frozen=True)
class Detecteur:
    code: str
    nom: str
    principe: str


DETECTEURS = [
    Detecteur(
        "denominateur_negatif",
        "Dénominateur négatif ou nul",
        "Un rapport dont le dénominateur est négatif ou nul n'a pas de sens ; la raison affichée le dit.",
    ),
    Detecteur(
        "epargne_negative",
        "Épargne brute négative",
        "Les dépenses de fonctionnement dépassent les recettes : la commune puise dans ses réserves ou emprunte.",
    ),
    Detecteur(
        "duree_extreme",
        "Durée de désendettement très longue",
        "Plus de {duree} ans d'épargne pour rembourser la dette : l'épargne est presque nulle, la valeur est fragile.",
    ),
    Detecteur(
        "part_impossible",
        "Part hors de 0 à 100 %",
        "Une partie ne peut dépasser son tout : le numérateur et le dénominateur ne viennent pas du même champ.",
    ),
    Detecteur(
        "valeur_isolee",
        "Valeur isolée",
        "La valeur s'écarte de plus de {k} écarts absolus médians des communes du département ; l'explication la plus "
        "probable est donnée (petit effectif, commune fusionnée), sinon une vérification auprès du producteur.",
    ),
    Detecteur(
        "ecart_sources",
        "Écart entre deux sources",
        "La population de référence et le recensement détaillé diffèrent de plus de {ecart} % pour la même année.",
    ),
    Detecteur(
        "rupture_serie",
        "Rupture dans une série",
        "Une variation de plus de {rupture} % d'une observation à la suivante, souvent liée à une fusion de communes.",
    ),
]


def principes(cfg=CONFIG) -> list[dict]:
    """Ce que fait chaque détecteur, avec ses seuils effectifs (affiché dans la page des contrôles)."""
    valeurs = {
        "duree": cfg.anomalie_duree_max,
        "k": cfg.anomalie_ecarts_mad,
        "ecart": cfg.anomalie_ecart_sources_pct,
        "rupture": cfg.anomalie_rupture_pct,
    }
    return [{"code": d.code, "nom": d.nom, "principe": d.principe.format(**valeurs)} for d in DETECTEURS]


def _ajouter(sortie: list, code: str, indicateur: str, detecteur: str, niveau: str, texte: str, remplace: bool = False):
    sortie.append((code, indicateur, detecteur, niveau, texte, remplace))


def detecter(con: duckdb.DuckDBPyConnection, definitions: dict[str, dict], cfg=CONFIG) -> int:
    """Remplit la table `anomalies` (code, indicateur, detecteur, niveau, texte, remplace_raison) pour les communes
    du département pilote. `niveau` : « attention » si la valeur affichée est trompeuse sans explication, « info » sinon."""
    dep = cfg.departement_pilote
    lignes = con.execute(
        """
        SELECT v.code, v.indicateur, v.valeur, v.numerateur, v.denominateur, v.effectif, v.etat
        FROM valeurs v JOIN ref_communes r ON r.code = v.code AND r.departement = ?
        WHERE v.type = 'commune'""",
        [dep],
    ).fetchall()
    fusionnees = {
        r[0]: r[1]
        for r in con.execute(
            """
        SELECT a.code_actuel, count(*) FROM ref_anciennes a JOIN ref_communes r ON r.code = a.code_actuel
        WHERE r.departement = ? GROUP BY 1""",
            [dep],
        ).fetchall()
    }
    # Niveau de la grille de densité (1 et 2 : centres urbains) ; vide si la grille n'est pas chargée.
    urbaines = (
        {r[0] for r in con.execute("SELECT code FROM ref_grille WHERE niveau7 IN ('1', '2')").fetchall()}
        if con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name = 'ref_grille'").fetchone()[0]
        else set()
    )
    sortie: list = []
    par_ind: dict[str, list] = {}
    for code, ind, v, num, den, eff, etat in lignes:
        d = definitions.get(ind, {})
        diffusee = etat in ("valeur", "zero")
        if ind in DENOMINATEUR_POSITIF and den is not None and den <= 0:
            texte = (
                f"Le calcul divise par {DENOMINATEUR_POSITIF[ind]}, qui vaut ici {formater(den)} € : "
                "le résultat n'aurait pas de sens."
            )
            if ind == "FI3":
                texte += " Une épargne négative ne rembourse aucune dette."
            _ajouter(sortie, code, ind, "denominateur_negatif", "attention", texte, remplace=not diffusee)
        if ind == "FI2" and diffusee and v is not None and v < 0:
            _ajouter(
                sortie,
                code,
                ind,
                "epargne_negative",
                "info",
                f"Épargne brute négative ({formater(num)} €) : les dépenses de fonctionnement dépassent les recettes.",
            )
        if ind == "FI3" and diffusee and v is not None and v > cfg.anomalie_duree_max:
            _ajouter(
                sortie,
                code,
                ind,
                "duree_extreme",
                "attention",
                f"{formater(v, 0)} années : l'épargne brute ({formater(den)} €) est presque nulle face à la dette "
                f"({formater(num)} €). La valeur change fortement d'une année à l'autre.",
            )
        if ind in PARTS and diffusee and v is not None and not 0 <= v <= 100:
            _ajouter(
                sortie,
                code,
                ind,
                "part_impossible",
                "attention",
                f"Part de {formater(v, 1)} % : impossible pour une partie d'un tout. À signaler au producteur.",
            )
        # Les effectifs (hectares, montants) grandissent avec la commune : un grand nombre n'y est pas une anomalie.
        if diffusee and v is not None and d.get("comparable") and d.get("agregation") not in ("categorie", "somme"):
            par_ind.setdefault(ind, []).append((code, v, num, den, eff))
    # Valeurs isolées : écart à la médiane du département, mesuré en écarts absolus médians (robuste aux extrêmes).
    for ind, liste in par_ind.items():
        valeurs = [x[1] for x in liste]
        if len(valeurs) < 30:
            continue
        med = statistics.median(valeurs)
        mad = statistics.median(abs(x - med) for x in valeurs) * 1.4826
        if not mad:
            continue
        d = definitions[ind]
        par_habitant = d["calcul"]["type"] == "par_habitant"
        for code, v, num, den, eff in liste:
            if abs(v - med) / mad <= cfg.anomalie_ecarts_mad:
                continue
            sens = "au-dessus" if v > med else "au-dessous"
            texte = (
                f"{formater(v, d['decimales'])} {d['unite']}, très {sens} de la plupart des communes du département "
                f"(médiane {formater(med, d['decimales'])})."
            )
            petit = (eff is not None and eff < cfg.rp_prudence) or (
                not par_habitant
                and d.get("agregation") == "ratio"
                and den is not None
                and 0 < den < cfg.denominateur_declassement
            )
            if par_habitant and den is not None and den < cfg.rp_confiance:
                texte += (
                    f" Explication probable : petite commune ({formater(den)} habitants), où une dépense ou un "
                    "équipement pèse lourd rapporté à la population."
                )
            elif ind == "E03" and v > med:
                texte += (
                    " Explication probable : pôle d'emploi, qui accueille bien plus d'emplois que d'actifs résidents "
                    "(zone d'activité, grand établissement) ; les actifs viennent d'autres communes."
                )
            elif ind == "FI3" and num is not None and den:
                texte += (
                    f" Explication probable : épargne brute faible ({formater(den)} €) au regard de la dette "
                    f"({formater(num)} €)."
                )
            elif code in urbaines and ((ind == "M02" and v > med) or (ind == "M01" and v < med)):
                texte += (
                    " Explication probable : centre urbain, où les transports en commun et les services proches "
                    "rendent la voiture moins nécessaire."
                )
            elif petit:
                texte += " Explication probable : la valeur repose sur très peu de cas."
            elif code in fusionnees:
                texte += (" Explication probable : commune nouvelle, issue d'une fusion ; les sources peuvent "
                          "la décrire différemment.")
            else:
                texte += " Aucune cause évidente dans les données : à vérifier auprès du producteur."
            _ajouter(sortie, code, ind, "valeur_isolee", "info", texte)
    # Écart entre la population de référence et le recensement détaillé (même millésime).
    pops = dict(con.execute("SELECT code, population FROM ref_communes WHERE departement = ?", [dep]).fetchall())
    for code, den in con.execute(
        """SELECT v.code, v.denominateur FROM valeurs v JOIN ref_communes r ON r.code = v.code
                                    AND r.departement = ? WHERE v.type = 'commune' AND v.indicateur = 'D04'
                                    AND v.denominateur IS NOT NULL""",
        [dep],
    ).fetchall():
        ref = pops.get(code)
        if ref and abs(den - ref) / ref * 100 > cfg.anomalie_ecart_sources_pct:
            _ajouter(
                sortie,
                code,
                "D04",
                "ecart_sources",
                "info",
                f"Le recensement détaillé compte {formater(den)} habitants, la population de référence {formater(ref)} : "
                "les deux ne mesurent pas exactement le même champ (personnes comptées à part, arrondis de pondération).",
            )
    con.execute("DROP TABLE IF EXISTS anomalies")
    con.execute("""CREATE TABLE anomalies (code VARCHAR, indicateur VARCHAR, detecteur VARCHAR, niveau VARCHAR,
                   texte VARCHAR, remplace_raison BOOLEAN)""")
    if sortie:
        con.executemany("INSERT INTO anomalies VALUES (?,?,?,?,?,?)", sorted(sortie))
    return len(sortie)


def ruptures(points: list[tuple[int, float | None]], fusion: bool, cfg=CONFIG) -> list[str]:
    """Alertes d'une série : variation brutale entre deux observations, avec l'explication la plus probable."""
    alertes = []
    connus = [(a, v) for a, v in points if v is not None]
    for (a0, v0), (a1, v1) in zip(connus, connus[1:], strict=False):
        if v0 and abs(v1 - v0) / abs(v0) * 100 > cfg.anomalie_rupture_pct:
            texte = f"Variation de {formater((v1 - v0) / abs(v0) * 100, 0, True)} % entre {a0} et {a1}."
            texte += (
                " Explication probable : fusion de communes, la série additionne les communes d'origine."
                if fusion
                else " Aucune fusion connue : à vérifier."
            )
            alertes.append(texte)
    return alertes
