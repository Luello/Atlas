"""Vues détaillées : emploi, flux domicile-travail, tourisme, agriculture, numérique."""

from __future__ import annotations

import datetime as dt
import re

from ..acquisition import lire_verrou
from ..config import CONFIG
from ..formats import formater
from ..indicateurs import nombre
from .base import (
    Portee,
    Territoire,
    _a_colonnes,
    _millesime_url,
    _num,
    _par_commune,
    _refs,
    _vers_communes,
    cellule,
    courbe,
    derniere_periode,
    empilees,
    grille,
    libelles_metadonnees,
    melodi,
    repartition,
    vue_absente,
)

DESTINATIONS = [
    ("hab", "Habitat"),
    ("act", "Activité"),
    ("mix", "Mixte"),
    ("rou", "Routes"),
    ("fer", "Voies ferrées"),
    ("inc", "Destination inconnue"),
]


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


CHAMP_URSSAF = (
    "Champ de l'Urssaf : établissements employeurs du secteur privé relevant du régime général, salariés comptés au "
    "31 décembre là où ils travaillent. Les salariés agricoles, affiliés à la MSA, et les agents des employeurs publics "
    "n'y figurent pas ; les intérimaires sont comptés dans l'agence qui les emploie."
)
RUPTURES_URSSAF = (
    "Deux changements de méthode du producteur (passage à la déclaration sociale nominative, puis apprentis comptés) "
    "peuvent déplacer les niveaux d'une année à l'autre : la fiche de la source en donne le détail."
)


def _annees_urssaf(con) -> list[int]:
    """Années publiées, lues dans le nom des colonnes du fichier (aucune année écrite en dur)."""
    cols = {r[0] for r in con.execute("DESCRIBE brut_S358").fetchall()}
    return sorted(int(m.group(1)) for c in cols if (m := re.fullmatch(r"effectifs_salaries_(\d{4})", c))
                  and f"nombre_d_etablissements_{m.group(1)}" in cols)


def _libelle_secteur(brut: str) -> tuple[str, str]:
    """« C5 autres produits industriels » → ("C5", "Autres produits industriels") : le libellé du producteur, avec
    une majuscule initiale."""
    code, _, lib = str(brut).strip().partition(" ")
    lib = lib.strip() or code
    return code, lib[:1].upper() + lib[1:]


def vues_salaries(con, p: Portee) -> dict:
    """Urssaf (S358) : salariés et établissements employeurs du secteur privé, au 31 décembre de chaque année
    publiée, et ce qui a changé par grand secteur (nomenclature en 17 postes, dans son ordre, jamais classés).

    Une case vide du fichier dit qu'aucun établissement de cette activité n'employait dans la commune : elle compte
    pour zéro. Une commune absente du fichier n'a pas de vue (rien n'est déduit). Le détail par secteur suit la règle
    des répartitions : sous le seuil de diffusion, il n'est pas publié."""
    if not _a_colonnes(con, "brut_S358", "code_commune", "secteur_na17"):
        return {}
    annees = _annees_urssaf(con)
    if len(annees) < 2:
        return {}
    champs = ", ".join(f'"effectifs_salaries_{a}", "nombre_d_etablissements_{a}"' for a in annees)
    lignes = _vers_communes(con, _par_commune(con, f"SELECT code_commune, secteur_na17, {champs} FROM brut_S358"))
    secteurs: dict[str, str] = {}
    for ls in lignes.values():
        for r in ls:
            code, lib = _libelle_secteur(r[0])
            secteurs.setdefault(code, lib)
    ordre = sorted(secteurs)  # ordre de la nomenclature (C1… RU), pas des valeurs
    n = len(annees)
    # Repères : la première année, cinq ans avant la dernière, l'année d'avant (s'ils diffèrent de la dernière).
    reperes = sorted({annees[0], *(a for a in (annees[-1] - 5, annees[-1] - 1) if a in annees)} - {annees[-1]})
    seuil = CONFIG.denominateur_non_diffusion
    sortie: dict = {}
    for t in p.tous:
        sal = {c: [0.0] * n for c in ordre}
        etab = [0.0] * n
        vus = False
        for c in p.communes_de(t):
            for r in lignes.get(c, []):
                vus = True
                code = _libelle_secteur(r[0])[0]
                for i in range(n):
                    sal[code][i] += _num(r[1 + 2 * i]) or 0
                    etab[i] += _num(r[2 + 2 * i]) or 0
        if not vus:
            continue
        total = [sum(sal[c][i] for c in ordre) for i in range(n)]
        a0, a1 = annees[0], annees[-1]
        vues = [
            courbe("salaries_prives", "Salariés du secteur privé", "S358", "salariés",
                   [{"nom": "Salariés du secteur privé", "points": list(zip(annees, total, strict=True))}],
                   f"{formater(total[-1])} salariés du secteur privé au 31 décembre {a1}, "
                   f"contre {formater(total[0])} fin {a0} ({formater(total[-1] - total[0], signe=True)}).",
                   [CHAMP_URSSAF, RUPTURES_URSSAF]),
            courbe("etablissements_employeurs", "Établissements employeurs du secteur privé", "S358", "établissements",
                   [{"nom": "Établissements employeurs", "points": list(zip(annees, etab, strict=True))}],
                   f"{formater(etab[-1])} établissements employeurs fin {a1}, contre {formater(etab[0])} fin {a0}.",
                   ["Un établissement compte s'il a versé des salaires en fin d'année, même sans salarié au "
                    "31 décembre.", CHAMP_URSSAF]),
        ]
        if total[-1] < seuil:
            vues.append(vue_absente("salaries_secteurs", "Salariés du secteur privé par secteur", "non_diffuse_maille",
                                    f"Moins de {seuil} salariés : le détail par secteur n'est pas publié.", "S358"))
        else:
            idx = [annees.index(a) for a in [*reperes, a1]]
            gardes = [c for c in ordre if any(sal[c][i] for i in idx)]
            ref = reperes[0]
            vues.append({
                "id": "salaries_secteurs", "type": "ecarts", "titre": "Salariés du secteur privé par secteur",
                "source": "S358", "unite": "salariés", "periode": f"{a0}-{a1}",
                "lecture": f"{formater(total[-1])} salariés fin {a1} : "
                           f"{formater(total[-1] - total[annees.index(ref)], signe=True)} depuis fin {ref}, "
                           f"{formater(total[-1] - total[-2], signe=True)} en un an.",
                "notes": ["Secteurs dans l'ordre de la nomenclature d'activités (17 postes), pas selon leur taille. "
                          "L'agriculture n'y est pas : ses salariés relèvent de la MSA.", RUPTURES_URSSAF],
                "annees": [*reperes, a1],
                "lignes": [{"code": c, "libelle": secteurs[c], "valeurs": [sal[c][i] for i in idx],
                            "textes": [formater(sal[c][i]) for i in idx]} for c in gardes],
                "total": {"valeurs": [total[i] for i in idx], "textes": [formater(total[i]) for i in idx]},
            })
        sortie[t.cle] = vues
    return sortie


CHAMP_DARES = (
    "Inscrits à France Travail en catégories A, B et C : tenus de chercher un emploi, sans emploi (A) ou ayant "
    "travaillé dans le mois (B : 78 heures ou moins ; C : plus). Ce ne sont pas les chômeurs au sens du BIT : on peut "
    "être inscrit en travaillant, ou chômeur sans être inscrit."
)
ARRONDI_DARES = (
    "Nombres de la Dares arrondis au multiple de 5 dans chaque commune : un zéro peut couvrir un ou deux inscrits, "
    "et sur une petite commune l'évolution tient surtout à l'arrondi. Le total de plusieurs communes additionne ces "
    "arrondis."
)
RUPTURES_DARES = (
    "L'inscription automatique de nouveaux publics (loi pour le plein emploi) et les changements de procédure de "
    "France Travail peuvent déplacer les niveaux d'une année à l'autre : la fiche de la source en donne le détail."
)
AGES_DARES = ["Moins de 25 ans", "De 25 à 49 ans", "50 ans et plus"]  # ordre des âges du producteur


def vues_demandeurs(con, p: Portee) -> dict:
    """Dares et France Travail (S359) : inscrits en catégories A, B, C, moyenne d'un même trimestre chaque année
    publiée (le dernier trimestre présent dans le fichier), et ce qui a changé par tranche d'âge.

    Le total est celui que publie le producteur (ligne « Total »), jamais la somme du détail, arrondi à part. Une
    commune absente du fichier n'a pas de vue. Le détail par âge suit la règle des répartitions : sous le seuil de
    diffusion, il n'est pas publié. Aucun taux : le fichier ne donne pas de dénominateur."""
    if not _a_colonnes(con, "brut_S359", "code_commune", "date", "sexe", "tranche_d_age",
                       "nombre_de_demandeurs_d_emploi"):
        return {}
    periodes = [r[0] for r in con.execute("SELECT DISTINCT date FROM brut_S359").fetchall()
                if r[0] and re.fullmatch(r"\d{4}-T[1-4]", str(r[0]))]
    if not periodes:
        return {}
    trimestre = max(periodes)[-1]
    annees = sorted(int(x[:4]) for x in periodes if x[-1] == trimestre)
    if len(annees) < 2:
        return {}
    lignes = _vers_communes(con, _par_commune(
        con, "SELECT code_commune, date, sexe, tranche_d_age, nombre_de_demandeurs_d_emploi FROM brut_S359 "
             "WHERE coalesce(categorie, 'ABC') = 'ABC'"))
    n = len(annees)
    rang = {a: i for i, a in enumerate(annees)}
    reperes = sorted({annees[0], *(a for a in (annees[-1] - 5, annees[-1] - 1) if a in annees)} - {annees[-1]})
    seuil = CONFIG.denominateur_non_diffusion
    q = f"{trimestre}{'er' if trimestre == '1' else 'e'} trimestre"
    sortie: dict = {}
    for t in p.tous:
        total, femmes = [0.0] * n, [0.0] * n
        ages = {a: [0.0] * n for a in AGES_DARES}
        vus = False
        for c in p.communes_de(t):
            for date, sexe, age, nb in lignes.get(c, []):
                date = str(date)
                if date[-1] != trimestre or int(date[:4]) not in rang:
                    continue
                vus = True
                i, v = rang[int(date[:4])], _num(nb) or 0
                if sexe == "Total" and age == "Total":
                    total[i] += v
                elif sexe == "Total" and age in ages:
                    ages[age][i] += v
                elif sexe == "Femmes" and age == "Total":
                    femmes[i] += v
        if not vus:
            continue
        a0, a1 = annees[0], annees[-1]
        vues = [courbe(
            "demandeurs_emploi", "Inscrits à France Travail (catégories A, B, C)", "S359", "inscrits",
            [{"nom": "Inscrits en catégories A, B, C", "points": list(zip(annees, total, strict=True))}],
            f"{formater(total[-1])} inscrits à France Travail en catégories A, B, C en moyenne au {q} {a1}, "
            f"contre {formater(total[0])} en {a0} ({formater(total[-1] - total[0], signe=True)}).",
            [CHAMP_DARES, ARRONDI_DARES, RUPTURES_DARES])]
        if total[-1] < seuil:
            vues.append(vue_absente("demandeurs_ages", "Inscrits à France Travail par âge", "non_diffuse_maille",
                                    f"Moins de {seuil} inscrits : le détail par âge n'est pas publié.", "S359"))
        else:
            idx = [rang[a] for a in [*reperes, a1]]
            ref = reperes[0]
            vues.append({
                "id": "demandeurs_ages", "type": "ecarts", "titre": "Inscrits à France Travail par âge",
                "source": "S359", "unite": "inscrits", "periode": f"{a0}-{a1}",
                # Même trimestre chaque année : « au 4e trimestre 2025 », « depuis 2015 » (voir `Ecarts.svelte`).
                "moment": {"quand": f"au {q}", "depuis": "", "entete": q[:1].upper() + q[1:]},
                "lecture": f"{formater(total[-1])} inscrits au {q} {a1}, dont {formater(femmes[-1])} femmes : "
                           f"{formater(total[-1] - total[rang[ref]], signe=True)} depuis {ref}, "
                           f"{formater(total[-1] - total[-2], signe=True)} en un an.",
                "notes": ["Tranches d'âge dans leur ordre, pas selon leur taille ; âge atteint à la fin du mois. "
                          "Chaque nombre est arrondi à part : le détail peut ne pas tomber juste sur le total.",
                          CHAMP_DARES, RUPTURES_DARES],
                "annees": [*reperes, a1],
                "lignes": [{"code": str(k), "libelle": a, "valeurs": [ages[a][i] for i in idx],
                            "textes": [formater(ages[a][i]) for i in idx]} for k, a in enumerate(AGES_DARES, 1)],
                "total": {"valeurs": [total[i] for i in idx], "textes": [formater(total[i]) for i in idx]},
            })
        sortie[t.cle] = vues
    return sortie


# ------------------------------------------------------------------------- ouvertures et fermetures (S347)

# Nomenclature agrégée en 10 postes (A10) de la NAF rév. 2, dans son ordre : code, libellé de l'INSEE, divisions.
GRANDS_SECTEURS = [
    ("AZ", "Agriculture, sylviculture et pêche", 1, 3),
    ("BE", "Industrie manufacturière, industries extractives et autres", 5, 39),
    ("FZ", "Construction", 41, 43),
    ("GI", "Commerce de gros et de détail, transports, hébergement et restauration", 45, 56),
    ("JZ", "Information et communication", 58, 63),
    ("KZ", "Activités financières et d'assurance", 64, 66),
    ("LZ", "Activités immobilières", 68, 68),
    ("MN", "Activités spécialisées, scientifiques et techniques et activités de services administratifs et de soutien",
     69, 82),
    ("OQ", "Administration publique, enseignement, santé humaine et action sociale", 84, 88),
    ("RU", "Autres activités de services", 90, 99),
]
NON_CLASSEE = "Activité non renseignée, ou d'une ancienne nomenclature"
# La nomenclature d'activités actuelle (NAF rév. 2) s'applique depuis le 1er janvier 2008 : la série commence là, pour
# que les secteurs se comparent d'une année à l'autre.
DEBUT_NAF_REV2 = 2008
ANNEES_SECTEURS = 5  # le tableau par secteur additionne les cinq dernières années complètes
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre"]
NOTE_DEMENAGEMENT = ("Un établissement qui déménage reçoit un nouveau numéro : il compte comme fermé là où il était et "
                     "comme ouvert là où il s'installe, même dans la même commune.")
NOTE_CHAMP_SIRENE = ("Tous les établissements inscrits au répertoire SIRENE : entreprises, associations, "
                     "administrations, sociétés civiles, entrepreneurs individuels, avec ou sans salarié. Les créations "
                     "d'entreprises de l'INSEE, ailleurs sur cette page, ne comptent que les entreprises nouvelles.")
NOTE_RETARD = ("Une fermeture déclarée après coup est inscrite à sa date : les dernières années peuvent encore changer "
               "d'un fichier à l'autre. Un établissement fermé sans date inscrite n'est compté dans aucune année.")


def grand_secteur(division: int | None) -> str | None:
    """Code A10 d'une division de la NAF rév. 2 (« 47 » → « GI ») ; None hors nomenclature."""
    if division is None:
        return None
    return next((code for code, _, a, b in GRANDS_SECTEURS if a <= division <= b), None)


def date_du_stock(sid: str = "S347") -> tuple[int, str] | None:
    """Date du stock SIRENE, lue au verrou dans le titre du fichier des établissements (« … - 01 novembre 2026 ») :
    (année, « 1er novembre 2026 »). None si elle n'y est pas : les années complètes ne se déduisent pas."""
    for f in lire_verrou().get(sid, {}).get("fichiers", []):
        if not str(f.get("fichier", "")).endswith("etablissements.csv"):
            continue
        m = re.search(r"(\d{1,2}) (" + "|".join(MOIS) + r") ((?:19|20)\d\d)", f.get("titre", ""))
        if m:
            jour = int(m.group(1))
            return int(m.group(3)), f"{'1er' if jour == 1 else jour} {m.group(2)} {m.group(3)}"
    return None


def _etablissements(n: float, accord: str) -> str:
    return f"{formater(n)} établissement{'s' if n > 1 else ''} {accord}{'s' if n > 1 else ''}"


def vues_ouvertures(con, p: Portee) -> dict:
    """Répertoire SIRENE (S347) : établissements ouverts et fermés chaque année complète depuis l'entrée en vigueur
    de la NAF rév. 2, puis par grand secteur sur les cinq dernières années (piste « Créations et cessations », palier 2
    de la note des sources ; proposition du prototype, à valider par T).

    Ouvert : l'année de la date de création de l'établissement. Fermé : l'année du début de sa dernière période au
    répertoire, celle où il est fermé. Les codes communaux anciens sont rattachés à la commune actuelle. Une commune
    sans aucun établissement au répertoire n'a pas de vue ; sinon, une année sans ouverture compte pour zéro (le
    répertoire est exhaustif). Le détail par secteur suit la règle des répartitions : sous le seuil, il n'est pas
    publié."""
    if not _a_colonnes(con, "brut_S347", "code_commune", "etat", "date_creation", "date_debut", "activite",
                       "nomenclature", "fichier"):
        return {}
    stock = date_du_stock()
    if stock is None:
        return {}
    a1 = stock[0] - 1  # dernière année complète : le stock est arrêté en cours d'année
    a0 = DEBUT_NAF_REV2
    if a1 < a0 + 1:
        return {}
    annees = list(range(a0, a1 + 1))
    debut_secteurs = a1 - ANNEES_SECTEURS + 1
    ul = ("LEFT JOIN brut_S347 u ON u.siren = e.siren AND u.fichier LIKE '%unites_legales.csv'"
          if _a_colonnes(con, "brut_S347", "siren", "categorie_juridique") else "")
    ei = "coalesce(u.categorie_juridique = '1000', false)" if ul else "false"
    division = "CASE WHEN e.nomenclature = 'NAFRev2' THEN TRY_CAST(left(e.activite, 2) AS INTEGER) END"
    evenements = _vers_communes(con, _par_commune(con, f"""
        WITH e AS (
            SELECT e.code_commune, e.etat, TRY_CAST(left(e.date_creation, 4) AS INTEGER) AS ouvert,
                   TRY_CAST(left(e.date_debut, 4) AS INTEGER) AS ferme, {division} AS division, {ei} AS ei
            FROM brut_S347 e {ul} WHERE e.fichier LIKE '%etablissements.csv')
        SELECT code_commune, 'ouvert', ouvert, division, ei, count(*) FROM e WHERE ouvert BETWEEN ? AND ?
        GROUP BY ALL
        UNION ALL
        SELECT code_commune, 'ferme', ferme, division, ei, count(*) FROM e WHERE etat = 'F' AND ferme BETWEEN ? AND ?
        GROUP BY ALL""", [a0, a1, a0, a1]))
    presentes = set(_vers_communes(con, _par_commune(
        con, "SELECT DISTINCT code_commune, 1 FROM brut_S347 WHERE fichier LIKE '%etablissements.csv'")))
    seuil = CONFIG.denominateur_non_diffusion
    note_stock = (f"Répertoire SIRENE, état au {stock[1]} : un établissement compte l'année de sa création, à "
                  "l'adresse où il est inscrit, et l'année de sa fermeture.")
    sortie: dict = {}
    for t in p.tous:
        communes = [c for c in p.communes_de(t) if c in presentes]
        if not communes:
            continue
        ouverts = dict.fromkeys(annees, 0)
        fermes = dict.fromkeys(annees, 0)
        par_ei = dict.fromkeys(annees, 0)
        secteurs = {code: [0, 0] for code, *_ in GRANDS_SECTEURS} | {None: [0, 0]}
        for c in communes:
            for genre, annee, div, est_ei, n in evenements.get(c, []):
                (ouverts if genre == "ouvert" else fermes)[annee] += n
                if genre == "ouvert" and est_ei:
                    par_ei[annee] += n
                if annee >= debut_secteurs:
                    secteurs[grand_secteur(div)][0 if genre == "ouvert" else 1] += n
        o, f, e = ouverts[a1], fermes[a1], par_ei[a1]
        dont = f", dont {formater(e)} par des entrepreneurs individuels" if e and o else ""
        solde = o - f
        fin = (f" : {formater(solde)} de plus en activité." if solde > 0 else
               f" : {formater(-solde)} de moins en activité." if solde < 0 else " : autant d'ouverts que de fermés.")
        vues = [courbe(
            "ouvertures_fermetures", "Établissements ouverts et fermés", "S347", "établissements",
            [{"nom": "Établissements ouverts", "points": [(a, ouverts[a]) for a in annees]},
             {"nom": "Établissements fermés", "points": [(a, fermes[a]) for a in annees]}],
            f"En {a1}, aucun établissement ouvert ni fermé." if not o and not f else
            f"En {a1}, {_etablissements(o, 'ouvert')}{dont}{',' if dont else ''} et {formater(f)} "
            f"fermé{'s' if f > 1 else ''}{fin}",
            [note_stock, NOTE_DEMENAGEMENT, NOTE_CHAMP_SIRENE, NOTE_RETARD])]
        titre = "Ouvertures et fermetures par grand secteur"
        total_o = sum(x[0] for x in secteurs.values())
        total_f = sum(x[1] for x in secteurs.values())
        if total_o + total_f < seuil:
            vues.append(vue_absente("ouvertures_secteurs", titre, "non_diffuse_maille",
                                    f"Moins de {seuil} ouvertures et fermetures de {debut_secteurs} à {a1} : le détail "
                                    "par secteur n'est pas publié.", "S347"))
        else:
            libelles = {code: lib for code, lib, *_ in GRANDS_SECTEURS} | {None: NON_CLASSEE}
            gardes = [k for k in libelles if any(secteurs[k])]

            def solde_(x: int) -> dict:
                return {"texte": formater(x, signe=True), "etat": "valeur"}

            lignes = [{"libelle": libelles[k], "cellules": [cellule(secteurs[k][0]), cellule(secteurs[k][1]),
                                                             solde_(secteurs[k][0] - secteurs[k][1])]} for k in gardes]
            lignes.append({"libelle": "Ensemble", "cellules": [cellule(total_o), cellule(total_f),
                                                               solde_(total_o - total_f)]})
            negatifs = [libelles[k] for k in gardes if k is not None and secteurs[k][1] > secteurs[k][0]]
            lecture = (f"De {debut_secteurs} à {a1}, {_etablissements(total_o, 'ouvert')} et {formater(total_f)} "
                       f"fermé{'s' if total_f > 1 else ''}. " +
                       (f"Plus de fermetures que d'ouvertures : {' ; '.join(negatifs)}." if negatifs else
                        "Dans aucun secteur les fermetures ne dépassent les ouvertures."))
            notes = ["Grands secteurs de la nomenclature d'activités (10 postes), dans leur ordre, pas selon leur "
                     "taille ; l'activité est celle de l'établissement à sa dernière inscription.", NOTE_DEMENAGEMENT]
            if None in gardes:
                notes.append(f"« {NON_CLASSEE} » : code d'activité absent, ou établissement fermé encore classé dans "
                             "une nomenclature antérieure.")
            vues.append(grille("ouvertures_secteurs", titre, "S347", f"{debut_secteurs}-{a1}",
                               ["Grand secteur", "Ouverts", "Fermés", "Solde"], lignes, lecture, notes))
        sortie[t.cle] = vues
    return sortie

# ------------------------------------------------------------------------- sphères de l'économie (S371)

SPHERES = [("PRESENTIAL", "Sphère présentielle"), ("PRODUCTIVE", "Sphère productive")]
NOTE_SPHERES = ("Sphère présentielle : les activités tournées vers les besoins des personnes présentes sur le "
                "territoire, qu'elles y habitent ou y soient de passage. Sphère productive : les autres, qui produisent "
                "surtout des biens consommés ailleurs, ou des services rendus surtout aux entreprises de cette sphère. "
                "Classement de l'INSEE, d'après l'activité de chaque établissement.")
NOTE_CHAMP_FLORES = ("Établissements qui ont employé au moins un salarié dans l'année et sont actifs fin décembre, hors "
                     "défense et particuliers employeurs ; salariés présents la dernière semaine de décembre, fonction "
                     "publique comprise.")


def vues_spheres(con, p: Portee) -> dict:
    """Flores (S371) : salariés selon la sphère de l'économie, présentielle ou productive, comparés au département et
    à la France, avec le nombre d'établissements employeurs de chacune et la part de la fonction publique (« types de
    marché » de la demande de T du 15 novembre ; proposition du prototype, à valider par T)."""
    if not _a_colonnes(con, "brut_S371", "ECONOMIC_SPHERE", "FLORES_MEASURE", "LEGAL_FORM_WITH_PUBLIC"):
        return {}
    annee = derniere_periode(con, "brut_S371")
    base = {"ECONOMIC_SPHERE": [c for c, _ in SPHERES], "TIME_PERIOD": annee}

    def lire(mesure: str, forme: str) -> dict:
        return melodi(con, "brut_S371", p, base | {"FLORES_MEASURE": mesure, "LEGAL_FORM_WITH_PUBLIC": forme},
                      ["ECONOMIC_SPHERE"])

    salaries, etablissements, publics = lire("EMPL3112", "1T9X7"), lire("UNIT_LOC", "1T9X7"), lire("EMPL3112", "1T4")
    sortie: dict = {}
    for t in p.tous:
        v = {k[0]: x[0] for k, x in salaries.get(t.cle, {}).items()}
        if not v:
            continue
        vue = repartition("spheres", "Salariés selon la sphère de l'économie", "S371", annee, SPHERES, v,
                          _refs(p, t, salaries), unite="salariés", recensement=False)
        if vue["type"] == "repartition":
            notes = [NOTE_SPHERES, NOTE_CHAMP_FLORES]
            e = {k[0]: x[0] for k, x in etablissements.get(t.cle, {}).items()}
            pres, prod = e.get("PRESENTIAL"), e.get("PRODUCTIVE")
            if pres is not None and prod is not None:
                notes.append(f"{_etablissements(pres + prod, 'employeur')} : {formater(pres)} dans la sphère "
                             f"présentielle, {formater(prod)} dans la sphère productive.")
            fp = {k[0]: x[0] for k, x in publics.get(t.cle, {}).items()}.get("PRESENTIAL")
            if fp is not None and v.get("PRESENTIAL"):
                notes.append(f"Dans la sphère présentielle, {formater(fp)} salarié{'s' if fp > 1 else ''} sur "
                             f"{formater(v['PRESENTIAL'])} travaille{'nt' if fp > 1 else ''} pour la fonction "
                             "publique.")
            vue["notes"] = notes + vue["notes"]
        sortie[t.cle] = [vue]
    return sortie


# ------------------------------------------------------------------------- procédures collectives (S372)

# Nature, au singulier, au pluriel, et avec son article.
PROCEDURES = [("sauvegarde", "sauvegarde", "sauvegardes", "une sauvegarde"),
              ("redressement", "redressement judiciaire", "redressements judiciaires", "un redressement judiciaire"),
              ("liquidation", "liquidation judiciaire", "liquidations judiciaires", "une liquidation judiciaire")]
ACTIVITE_INCONNUE = "Activité non connue"
NOTE_PROCEDURES = ("Jugements d'ouverture publiés au BODACC : sauvegarde (difficultés, avant toute cessation des "
                   "paiements), redressement judiciaire (cessation des paiements, redressement possible), liquidation "
                   "judiciaire (cessation des paiements, redressement manifestement impossible). Une liquidation "
                   "prononcée au cours d'un redressement n'ouvre pas une nouvelle procédure : elle n'est pas comptée "
                   "une seconde fois, ni l'extension d'une procédure à une autre personne.")
NOTE_SIEGE = ("Une procédure compte l'année du jugement, à la commune où l'entreprise a son siège d'après le "
              "répertoire SIRENE ; aucun nom n'est repris.")
NOTE_TAILLE = "Le nombre de procédures suit aussi celui des entreprises du territoire : ce n'est pas un taux."
NOTE_PARUTION = ("Une année n'est comptée qu'une fois parues les annonces de ses jugements, publiés quelques semaines "
                 "plus tard.")


def annees_bodacc(con) -> tuple[int, int] | None:
    """(première, dernière) années complètes : la première année de parution si elle commence en janvier, la dernière
    année dont les jugements ont eu deux mois pour paraître. None sans annonce."""
    debut, fin = con.execute("SELECT min(parution), max(parution) FROM brut_S372").fetchone()
    try:
        debut, fin = dt.date.fromisoformat(str(debut)[:10]), dt.date.fromisoformat(str(fin)[:10])
    except ValueError:
        return None
    a0 = debut.year + (0 if debut.month == 1 else 1)
    a1 = fin.year - (1 if fin.month >= 3 else 2)
    return (a0, a1) if a1 > a0 else None


def _compte(n: float, singulier: str, pluriel: str) -> str:
    return f"{formater(n)} {pluriel if n > 1 else singulier}"


def vues_procedures(con, p: Portee) -> dict:
    """BODACC (S372) : procédures collectives ouvertes chaque année complète, puis par grand secteur et par nature sur
    les cinq dernières (demande de T du 15 novembre, lot 12 ; nombres seulement, décision 23 ; proposition du
    prototype, à valider par T).

    Un jugement d'ouverture compte une fois : une annonce rectifiée ou parue deux fois pour la même entreprise, le même
    jour et la même nature ne compte pas deux fois. L'entreprise est rattachée à la commune de son siège par son numéro
    SIREN (répertoire SIRENE) ; une annonce sans numéro, ou d'une entreprise absente du répertoire du département, ne
    compte que pour le département. Le détail par secteur suit la règle des répartitions."""
    if not _a_colonnes(con, "brut_S372", "type_avis", "siren", "famille", "nature", "date_jugement") or \
            not _a_colonnes(con, "brut_S347", "siren", "siege", "code_commune", "activite", "nomenclature"):
        return {}
    bornes = annees_bodacc(con)
    if bornes is None:
        return {}
    a0, a1 = bornes
    annees = list(range(a0, a1 + 1))
    debut_secteurs = a1 - ANNEES_SECTEURS + 1
    lignes = con.execute("""
        WITH o AS (
            SELECT DISTINCT coalesce(nullif(siren, ''), identifiant) AS cle, nullif(siren, '') AS siren,
                   TRY_CAST(left(date_jugement, 4) AS INTEGER) AS annee, date_jugement,
                   CASE WHEN regexp_matches(lower(nature), 'extension') THEN NULL
                        WHEN regexp_matches(lower(nature), 'liquidation judiciaire') THEN 'liquidation'
                        WHEN regexp_matches(lower(nature), 'redressement judiciaire') THEN 'redressement'
                        WHEN regexp_matches(lower(nature), 'sauvegarde') THEN 'sauvegarde' END AS genre
            FROM brut_S372
            WHERE type_avis = 'annonce' AND regexp_matches(lower(famille), '^jugement d.ouverture$')),
        s AS (
            SELECT siren, min(code_commune) AS code_commune,
                   min(CASE WHEN nomenclature = 'NAFRev2' THEN TRY_CAST(left(activite, 2) AS INTEGER) END) AS division
            FROM brut_S347 WHERE fichier LIKE '%etablissements.csv' AND siege = 'O' GROUP BY siren)
        SELECT s.code_commune, o.genre, o.annee, s.division, count(*)
        FROM o LEFT JOIN s ON s.siren = o.siren
        WHERE o.genre IS NOT NULL AND o.annee BETWEEN ? AND ?
        GROUP BY ALL""", [a0, a1]).fetchall()
    rattachees: dict = {}
    hors = []
    for commune, *reste in lignes:
        if commune:
            rattachees.setdefault(str(commune).strip().zfill(5), []).append(tuple(reste))
        else:
            hors.append(tuple(reste))
    rattachees = _vers_communes(con, rattachees)
    presentes = set(_vers_communes(con, _par_commune(
        con, "SELECT DISTINCT code_commune, 1 FROM brut_S347 WHERE fichier LIKE '%etablissements.csv'")))
    seuil = CONFIG.denominateur_non_diffusion
    libelles = {code: lib for code, lib, *_ in GRANDS_SECTEURS} | {None: ACTIVITE_INCONNUE}
    genres = [g for g, *_ in PROCEDURES]
    sortie: dict = {}
    for t in p.tous:
        communes = [c for c in p.communes_de(t) if c in presentes]
        if not communes:
            continue
        evenements = [x for c in communes for x in rattachees.get(c, [])]
        if t.type == "departement":
            evenements += hors
        total = dict.fromkeys(annees, 0)
        liquidations = dict.fromkeys(annees, 0)
        secteurs = {k: dict.fromkeys(genres, 0) for k in libelles}
        for genre, annee, division, n in evenements:
            total[annee] += n
            if genre == "liquidation":
                liquidations[annee] += n
            if annee >= debut_secteurs:
                secteurs[grand_secteur(division)][genre] += n
        n, lj = total[a1], liquidations[a1]
        ici = ("par les tribunaux du département" if t.type == "departement" else
               f"contre {'des entreprises' if n > 1 else 'une entreprise'} dont le siège est ici")
        if not n:
            lecture = f"En {a1}, aucune procédure collective ouverte {ici}."
        elif n == 1:
            nature = next(art for g, *_, art in PROCEDURES if any(x[0] == g and x[1] == a1 for x in evenements))
            lecture = f"En {a1}, 1 procédure collective ouverte {ici} : {nature}."
        else:
            dont = (", toutes des liquidations judiciaires" if lj == n else
                    f", dont {_compte(lj, 'liquidation judiciaire', 'liquidations judiciaires')}" if lj else "")
            lecture = f"En {a1}, {formater(n)} procédures collectives ouvertes {ici}{dont}."
        notes = [NOTE_PROCEDURES, NOTE_SIEGE, NOTE_TAILLE, NOTE_PARUTION]
        if t.type == "departement":
            sans = sum(x[-1] for x in hors if x[1] == a1)
            if sans:
                visent, comptent = (("visent des entreprises", "elles ne comptent") if sans > 1 else
                                    ("vise une entreprise", "elle ne compte"))
                notes.append(f"En {a1}, {formater(sans)} de ces procédures {visent} que le répertoire du département "
                             "ne permet pas de situer (annonce sans numéro SIREN, ou siège ailleurs) : "
                             f"{comptent} que pour le département.")
        vues = [courbe("procedures_collectives", "Procédures collectives ouvertes", "S372", "procédures",
                       [{"nom": "Procédures collectives ouvertes", "points": [(a, total[a]) for a in annees]},
                        {"nom": "Dont liquidations judiciaires", "points": [(a, liquidations[a]) for a in annees]}],
                       lecture, notes)]
        titre = "Procédures collectives par grand secteur"
        par_genre = {g: sum(s[g] for s in secteurs.values()) for g in genres}
        ensemble = sum(par_genre.values())
        if ensemble < seuil:
            vues.append(vue_absente("procedures_secteurs", titre, "non_diffuse_maille",
                                    f"Moins de {seuil} procédures ouvertes de {debut_secteurs} à {a1} : le détail par "
                                    "secteur n'est pas publié.", "S372"))
        else:
            # Les sauvegardes, rares, n'ont pas de colonne : elles comptent dans « Ensemble » et la note le dit. Le
            # tableau garde quatre colonnes, comme celui des ouvertures, sans défiler dans sa carte.
            colonnes = ["redressement", "liquidation"]
            gardes = [k for k in libelles if any(secteurs[k].values())]
            lignes_g = [{"libelle": libelles[k], "cellules": [*(cellule(secteurs[k][g]) for g in colonnes),
                                                               cellule(sum(secteurs[k].values()))]} for k in gardes]
            lignes_g.append({"libelle": "Ensemble",
                             "cellules": [*(cellule(par_genre[g]) for g in colonnes), cellule(ensemble)]})
            detail = [_compte(par_genre[g], s, pl) for g, s, pl, _ in reversed(PROCEDURES)]
            lecture_g = (f"De {debut_secteurs} à {a1}, {formater(ensemble)} procédures ouvertes : "
                         f"{detail[0]}, {detail[1]} et {detail[2]}.")
            notes_g = ["Grands secteurs de la nomenclature d'activités (10 postes), dans leur ordre, pas selon leur "
                       "taille ; l'activité est celle du siège de l'entreprise au répertoire SIRENE.", NOTE_TAILLE]
            if par_genre["sauvegarde"]:
                notes_g.append(f"« Ensemble » compte aussi les sauvegardes : "
                               f"{_compte(par_genre['sauvegarde'], 'sauvegarde', 'sauvegardes')} de {debut_secteurs} "
                               f"à {a1}.")
            if None in gardes:
                notes_g.append(f"« {ACTIVITE_INCONNUE} » : annonce sans numéro SIREN, entreprise absente du "
                               "répertoire du département, ou activité d'une ancienne nomenclature.")
            vues.append(grille("procedures_secteurs", titre, "S372", f"{debut_secteurs}-{a1}",
                               ["Grand secteur", "Redressements", "Liquidations", "Ensemble"],
                               lignes_g, lecture_g, notes_g))
        sortie[t.cle] = vues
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
    from ..indicateurs import commune_des_arrondissements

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


# ------------------------------------------------------------------------- agriculture, cours d'eau, climat

SANS_EXPLOITATION = "Sans exploitation"
SECRET_AGRESTE = {"texte": "secret statistique", "etat": "secret"}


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
