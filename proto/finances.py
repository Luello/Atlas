"""Ce que chaque collectivité dépense, fonction par fonction (lot « Ce qui finance », balances comptables de la DGFiP).

Source : les balances comptables des collectivités et des établissements publics locaux avec la présentation croisée
nature-fonction, publiées chaque année par la DGFiP sur data.economie.gouv.fr (Licence Ouverte 2.0) ; le dernier
exercice publié, budgets que la DGFiP rattache au département (NDEPT). N'y figurent que les budgets pour lesquels au
moins un code de fonction a été renseigné (notice de la DGFiP) : constaté le 18 novembre 2026 sur l'exercice 2025, en
Côte-d'Or, 17 communes, les 19 intercommunalités, le département, la région et des syndicats ; pas les plus petites
communes.

Fonctions : nomenclature fonctionnelle M57 de l'exercice, lue dans le plan de comptes développé que la DGFiP diffuse
avec les normes budgétaires (TOTEM, odm-budgetaire.org) : codes et libellés officiels, jamais écrits ici. Un budget voté
par fonction (la région) porte ses fonctions dans les chapitres 900 à 908 (investissement) et 930 à 938
(fonctionnement), dont le plan de comptes donne les libellés des neuf fonctions : la fonction est le dernier chiffre du
chapitre suivi des chiffres qui viennent après (« 93311 » : fonction 311). Les autres chapitres en 9 (impôts,
opérations financières, transferts entre sections) ne relèvent d'aucune fonction. Un code absent de la nomenclature de
l'exercice (créé ou supprimé en cours de route) prend le libellé du plus long de ses débuts qui y figure.

Montants : dépenses réelles, c'est-à-dire opérations budgétaires nettes des annulations (OBNETDEB) moins les opérations
d'ordre (OOBDEB), qui ne donnent lieu à aucun décaissement (structure du fichier publiée par la DGFiP).
- Fonctionnement : comptes de la classe 6, moins leurs crédits réels (atténuations de charges, comme les
  remboursements sur rémunérations), sans les dotations aux provisions (comptes 68). C'est le périmètre de l'agrégat
  « Dépenses de fonctionnement » de l'OFGL (S151), déjà montré : constaté à l'euro près sur Dijon en 2025
  (179 751 499 €), si bien que la répartition par fonction tombe sur le total publié à côté.
- Équipement : débits réels des comptes 20 (dont les subventions d'équipement versées, 204), 21 et 23.
Budget principal seul : un service tenu en budget annexe (transports, eau, assainissement, lotissements…) n'y est pas.
Le classement par fonction est celui que la collectivité a fait elle-même.
"""

from __future__ import annotations

import csv
import re
import xml.etree.ElementTree as ET
from collections import defaultdict

import requests

from .config import CONFIG

# Champs lus dans les balances, et eux seuls (aucun n'est personnel : ce sont des budgets publics).
CHAMPS = ["exer", "ident", "lbudg", "insee", "cbudg", "ctype", "cstyp", "nomen", "siren", "categ", "fonction", "compte",
          "obnetdeb", "oobdeb", "obnetcre", "oobcre"]
EQUIPEMENT = ("20", "21", "23")
PROVISIONS = "68"
NON_VENTILABLE = "01"
SANS_FONCTION = "Sans fonction indiquée"
BUDGET_PRINCIPAL = "1"
TYPES = {"101": "commune", "201": "departement", "301": "region", "401": "epci", "402": "epci", "403": "epci",
         "405": "epci"}


def _espaces(texte: str | None) -> str:
    return " ".join((texte or "").split())


def ecrire_csv(chemin, entete: list[str], lignes) -> None:
    """Fichier CSV au séparateur « ; », celui de l'export des balances : les deux fichiers de la source sont lus
    ensemble à l'entrepôt."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, delimiter=";", lineterminator="\n").writerows([entete, *lignes])


# --------------------------------------------------------------------------- acquisition


def dernier_jeu(identifiants: list[str], prefixe: str) -> tuple[str, str] | None:
    """Jeu du dernier exercice parmi ceux dont l'identifiant est le préfixe suivi d'une année (« …-fonction-2025 »)."""
    annees = [(m.group(1), i) for i in identifiants if (m := re.fullmatch(re.escape(prefixe) + r"(\d{4})", i))]
    if not annees:
        return None
    annee, jeu = max(annees)
    return jeu, annee


def fonctions_du_plan(xml: bytes) -> list[list[str]]:
    """Codes et libellés de la nomenclature fonctionnelle d'un plan de comptes TOTEM (« RefFonc »), supprimés compris
    (un budget peut encore les employer). Vérifie que les chapitres du vote par fonction (900 à 908, 930 à 938) portent
    les libellés des neuf fonctions : c'est ce qui permet de les lire comme des fonctions."""
    from .acquisition import ErreurAcquisition

    racine = ET.fromstring(xml)
    lignes, chapitres = [], {}
    for e in racine.iter():
        balise = e.tag.rsplit("}", 1)[-1]
        if balise == "RefFonc" and e.get("Code"):
            lignes.append([e.get("Code"), _espaces(e.get("Libelle")), "1" if e.get("Supprime") == "1" else ""])
        elif balise == "Chapitre" and e.get("Code"):
            chapitres[e.get("Code")] = _espaces(e.get("Libelle"))
    libelles = {c: lib for c, lib, _ in lignes}
    for k in "012345678":
        for chapitre in (f"90{k}", f"93{k}"):
            if chapitres.get(chapitre) != libelles.get(k):
                raise ErreurAcquisition(f"plan de comptes : le chapitre {chapitre} (« {chapitres.get(chapitre)} ») ne "
                                        f"porte pas le libellé de la fonction {k} (« {libelles.get(k)} »).")
    return sorted(lignes)


def acquerir_balances(c: dict, session: requests.Session):
    """Balances du dernier exercice publié, budgets du département, réduites aux champs de `CHAMPS` ; nomenclature
    fonctionnelle du même exercice, tirée du plan de comptes M57 développé."""
    from .acquisition import ErreurAcquisition, Fichier, _get, sha256, telecharger, verifier_lignes

    a = c["acquisition"]
    catalogue = _get(session, f"{a['portail']}/api/explore/v2.1/catalog/datasets",
                     params={"where": 'search(dataset_id, "balances")', "select": "dataset_id", "limit": 100}).json()
    trouve = dernier_jeu([x["dataset_id"] for x in catalogue.get("results", [])], a["prefixe"])
    if not trouve:
        raise ErreurAcquisition(f"aucun jeu « {a['prefixe']}AAAA » sur {a['portail']}.")
    jeu, annee = trouve
    base = f"{a['portail']}/api/explore/v2.1/catalog/datasets/{jeu}"
    ou = f"ndept = '{str(a['filtre_departement']).zfill(3)}'"
    # Ordre fixé (un budget, puis sa fonction et son compte) : le même fichier d'une acquisition à l'autre (H1).
    url = (f"{base}/exports/csv?delimiter=%3B&select={requests.utils.quote(', '.join(CHAMPS))}"
           f"&where={requests.utils.quote(ou)}&order_by={requests.utils.quote('ident, fonction, compte')}")
    dossier = CONFIG.brutes / c["id"]
    dest = dossier / "balances.csv"
    empreinte, taille = telecharger(session, url, dest)
    verifier_lignes(dest, _get(session, f"{base}/records", params={"where": ou, "limit": 0}).json()["total_count"])
    adresse_plan = f"{a['normes']}/{annee}/{a['declinaison']}/planDeCompte.xml"
    fonctions = fonctions_du_plan(_get(session, adresse_plan).content)
    chemin = dossier / "fonctions.csv"
    ecrire_csv(chemin, ["code", "libelle", "supprime"], fonctions)
    return [Fichier(c["id"], dest, url, empreinte, taille, f"{jeu} (exercice {annee})"),
            Fichier(c["id"], chemin, adresse_plan, sha256(chemin), chemin.stat().st_size,
                    f"Nomenclature fonctionnelle {a['declinaison']} {annee} : {len(fonctions)} codes")]


# --------------------------------------------------------------------------- lecture


def code_fonction(brut: str | None) -> str | None:
    """Code de fonction M57 d'une ligne de balance : tel quel pour un budget voté par nature ; pour un budget voté par
    fonction, le dernier chiffre du chapitre (900 à 908, 930 à 938) suivi du reste. None hors de toute fonction."""
    c = (brut or "").strip()
    if not c:
        return None
    if not c.startswith("9"):
        return c
    if len(c) >= 3 and c[1] in "03" and c[2] in "012345678":
        return c[2:]
    return None


def _nombre(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def _section(compte: str) -> int | None:
    """0 : fonctionnement (classe 6, hors dotations aux provisions 68) ; 1 : équipement (comptes 20, 21, 23)."""
    if compte.startswith("6") and not compte.startswith(PROVISIONS):
        return 0
    return 1 if compte.startswith(EQUIPEMENT) else None


def depense_reelle(section: int, debit, ordre_debit, credit, ordre_credit) -> float:
    """Dépense réelle d'une ligne : débit hors ordre ; en fonctionnement, moins le crédit hors ordre (atténuations)."""
    montant = _nombre(debit) - _nombre(ordre_debit)
    return montant - (_nombre(credit) - _nombre(ordre_credit)) if section == 0 else montant


class Balances:
    """Dépenses réelles des budgets principaux du département, par SIREN et par fonction M57."""

    def __init__(self, con):
        from .chargement import existe

        self.exercice: str | None = None
        self.libelles: dict[str, str] = {}
        self.noms: dict[str, str] = {}
        self.types: dict[str, str] = {}  # « commune », « epci », « departement », « region »
        self.depenses: dict[str, dict[str | None, list[float]]] = {}
        if not existe(con, "brut_S353"):
            return
        self.libelles = dict(con.execute("SELECT code, libelle FROM brut_S353 WHERE fichier LIKE '%fonctions.csv'")
                             .fetchall())
        lignes = con.execute(
            "SELECT siren, lbudg, ctype, exer, fonction, compte, obnetdeb, oobdeb, obnetcre, oobcre FROM brut_S353 "
            "WHERE fichier LIKE '%balances.csv' AND cbudg = ? ORDER BY siren, fonction, compte",
            [BUDGET_PRINCIPAL]).fetchall()
        exercices = set()
        for siren, nom, ctype, exer, fonction, compte, *montants in lignes:
            exercices.add(exer)
            self.noms.setdefault(siren, _espaces(nom))
            if ctype in TYPES:
                self.types.setdefault(siren, TYPES[ctype])
            s = _section(compte or "")
            if s is None:
                continue
            v = self.depenses.setdefault(siren, {}).setdefault(code_fonction(fonction), [0.0, 0.0])
            v[s] += depense_reelle(s, *montants)
        self.exercice = max(exercices) if exercices else None

    def a(self, siren: str | None) -> bool:
        return bool(siren) and siren in self.depenses

    def siren_de(self, type_: str) -> str | None:
        """SIREN du département ou de la région dans les balances (un seul budget principal de chaque)."""
        return next((s for s, t in sorted(self.types.items()) if t == type_), None)

    def libelle(self, code: str | None) -> str:
        """Libellé officiel du code ; à défaut, celui du plus long de ses débuts qui figure dans la nomenclature."""
        if code is None:
            return SANS_FONCTION
        for n in range(len(code), 0, -1):
            if code[:n] in self.libelles:
                return self.libelles[code[:n]]
        return code

    def grandes_fonctions(self, siren: str) -> list[tuple[str | None, str, float, float]]:
        """Dépenses par grande fonction (premier chiffre), dans l'ordre de la nomenclature ; les opérations non
        ventilables (01, intérêts de la dette notamment) à part, puis ce qui n'a pas de fonction."""
        par: dict[str | None, list[float]] = defaultdict(lambda: [0.0, 0.0])
        for code, (f, e) in self.depenses.get(siren, {}).items():
            cle = None if code is None else NON_VENTILABLE if code.startswith(NON_VENTILABLE) else code[0]
            par[cle][0] += f
            par[cle][1] += e
        ordre = sorted(k for k in par if k not in (None, NON_VENTILABLE))
        ordre += [k for k in (NON_VENTILABLE, None) if k in par]
        return [(k, self.libelle(k), par[k][0], par[k][1]) for k in ordre if round(par[k][0]) or round(par[k][1])]

    def pour(self, siren: str, codes: list[str]) -> list[tuple[str, str, float, float]]:
        """Dépenses classées dans les fonctions données (un code compte avec toutes ses subdivisions), une ligne par
        code demandé, dans l'ordre donné ; les codes sans dépense sont omis."""
        par = {k: [0.0, 0.0] for k in codes}
        for code, (f, e) in self.depenses.get(siren, {}).items():
            k = next((k for k in codes if code and code.startswith(k)), None)
            if k:
                par[k][0] += f
                par[k][1] += e
        return [(k, self.libelle(k), f, e) for k, (f, e) in par.items() if round(f) or round(e)]

    def detail(self, siren: str, code: str) -> list[tuple[str, str, float, float]]:
        """Dépenses d'une fonction réparties entre ses subdivisions du niveau suivant (« 8 » : 81, 82, 84…), dans
        l'ordre de la nomenclature ; ce qui est classé à la fonction même, sans subdivision, garde son code."""
        par: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
        for c, (f, e) in self.depenses.get(siren, {}).items():
            if c and c.startswith(code):
                k = c[:len(code) + 1]
                par[k][0] += f
                par[k][1] += e
        return [(k, self.libelle(k), f, e) for k, (f, e) in sorted(par.items()) if round(f) or round(e)]


