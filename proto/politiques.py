"""Politiques publiques lues par acteur (demande de T du 16 novembre).

Pour une commune, une intercommunalité ou le département, et pour chaque politique de `contenus/politiques.yaml` :
qui est compétent, qui décide, qui met en œuvre, qui finance, qui contrôle, et qui déclare chercher à peser sur la
décision. Chaque fait vient d'un registre national (BANATIC, répertoire national des élus, annuaire de
l'administration, HATVP, subventions de l'État, répertoire SIRENE, répertoire national des associations), d'une règle
de droit écrite avec son fondement, ou d'une pièce locale versée à la main (`contenus/documents_locaux.yaml`). Rien
n'est déduit au-delà : ce que les registres taisent (délégation d'un vice-président, contrat d'un opérateur, budget
voté) est nommé comme pièce locale à verser.

Contacts : ceux des institutions seulement, tels que l'annuaire de l'administration les publie (standard, adresse
générique, site, fiche de Service-public.fr) ; jamais ceux d'une personne (RG31). Le siège d'un syndicat n'est donné
que par son adresse et son site : le registre BANATIC peut y porter le téléphone ou le courriel d'un élu.
Aucun classement (RG20) : les acteurs sont rangés par rôle, puis par ordre alphabétique. Phrases par modèles (RG30).
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter, defaultdict
from functools import cache

import yaml

from . import reseau
from .config import CONFIG
from .fichiers import lire_texte
from .finances import Balances
from .formats import formater
from .mobilite import VERSEMENTS, VersementMobilite
from .transports import TransportsPublics

NATURES = {
    "CC": "Communauté de communes", "CA": "Communauté d'agglomération", "CU": "Communauté urbaine",
    "METRO": "Métropole", "SIVU": "Syndicat intercommunal à vocation unique",
    "SIVOM": "Syndicat intercommunal à vocation multiple", "SMF": "Syndicat mixte fermé",
    "SMO": "Syndicat mixte ouvert", "PETR": "Pôle d'équilibre territorial et rural", "POLEM": "Pôle métropolitain",
}
FISCALITE_PROPRE = {"CC", "CA", "CU", "METRO"}
# Établissements publics de coopération intercommunale : le rapport annuel d'activité leur est dû (L. 5211-39 CGCT).
EPCI_NATURES = FISCALITE_PROPRE | {"SIVU", "SIVOM"}
HATVP = "https://www.hatvp.fr"
# Responsables publics visés par une action d'influence, quand ce sont des élus ou agents locaux.
CIBLES_LOCALES = {"Élu ou membre de cabinet d'une collectivité territoriale", "Agent d’une collectivité territoriale"}
LISTE_SERVICES = 8  # services d'un même type nommés, les autres comptés
LISTE_ENTREPRISES = 8  # personnes morales d'une activité nommées (ordre alphabétique), les autres comptées
LISTE_PROJETS = 8  # projets subventionnés nommés, les autres comptés
ANNUAIRE_ENTREPRISES = "https://annuaire-entreprises.data.gouv.fr/entreprise"
LISTE_ACTIVITES = 2  # dernières activités d'influence citées par organisation
EXEMPLES = 3  # groupements nommés dans la phrase de synthèse
# Acteurs identiques pour tous les territoires du département : publiés une fois, dans le fichier commun.
COMMUNS = {"departement", "region", "prefecture", "crc", "paierie", "drfip", "ta"}


def registre(cfg=CONFIG) -> dict:
    return yaml.safe_load(lire_texte(cfg.racine / "contenus" / "politiques.yaml"))


def documents_locaux(cfg=CONFIG) -> dict:
    return yaml.safe_load(lire_texte(cfg.racine / "contenus" / "documents_locaux.yaml"))


def _a(con, table: str) -> bool:
    return bool(con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name = ?",
                            [table]).fetchone()[0])


def _dict(con, sql: str, params=None) -> list[dict]:
    cur = con.execute(sql, params or [])
    noms = [d[0] for d in cur.description]
    return [dict(zip(noms, r, strict=True)) for r in cur.fetchall()]


def normaliser(texte: str | None) -> str:
    """Minuscules sans accents, apostrophes droites, espaces simples : pour comparer des noms et des intitulés."""
    t = unicodedata.normalize("NFD", (texte or "").replace("’", "'")).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9']+", " ", t).split())


def _premier(valeur: str | None, cle: str = "valeur") -> str | None:
    """Premier élément d'un champ de l'annuaire publié en liste JSON (téléphones, sites, organigrammes)."""
    if not valeur:
        return None
    try:
        x = json.loads(valeur)
    except ValueError:
        return valeur.strip() or None
    if isinstance(x, list):
        x = next((e for e in x if isinstance(e, dict) and e.get(cle)), None)
        return (x or {}).get(cle) or None
    return None


def _adresse_annuaire(valeur: str | None) -> str | None:
    try:
        liste = json.loads(valeur or "[]")
    except ValueError:
        return None
    a = next((x for x in liste if x.get("type_adresse") == "Adresse"), liste[0] if liste else None)
    if not a:
        return None
    rue = ", ".join(x for x in (a.get("complement1"), a.get("numero_voie")) if x)
    return " ".join(x for x in (rue + ("," if rue else ""), a.get("code_postal"), a.get("nom_commune")) if x).strip(", ")


def _site(texte: str | None) -> str | None:
    """Première adresse web d'un champ libre (« http://www.exemple.fr ; ») ; rien si ce n'en est pas une."""
    x = re.split(r"[\s;,]+", (texte or "").strip())[0]
    return x if x.startswith(("http://", "https://")) else None


def _montant(texte: str | None) -> float | None:
    try:
        return float(str(texte).replace(" ", "").replace(",", "."))
    except (TypeError, ValueError):
        return None


def _euros(x: float) -> str:
    return f"{formater(round(x))} €"


def _pluriel(n: int, mot: str, pluriel: str | None = None) -> str:
    return f"{formater(n)} {mot if n <= 1 else (pluriel or mot + 's')}"


def _liste(noms: list[str]) -> str:
    return " et ".join([", ".join(noms[:-1]), noms[-1]]) if len(noms) > 1 else "".join(noms)


def _rang_fonction(f: str) -> int:
    m = re.match(r"^(\d+)", f.strip())
    return 0 if f.lower().startswith(("président", "maire")) else int(m.group(1)) if m else 99


# --------------------------------------------------------------------------- registres chargés une fois


class Registres:
    """Les registres de la gouvernance du département, lus une fois pour tous ses territoires."""

    def __init__(self, con, departement: str, region: str, nom_region: str):
        self.dep, self.region, self.nom_region = departement, region, nom_region
        self.groupes: dict[str, dict] = {}
        self.membres: dict[str, list[dict]] = defaultdict(list)
        self.exerce: dict[str, set[str]] = defaultdict(set)
        self.siren_de: dict[str, str] = {}  # code commune → SIREN
        self.commune_de: dict[str, str] = {}  # SIREN → code commune
        if _a(con, "brut_S342"):
            for r in _dict(con, "SELECT * FROM brut_S342 WHERE fichier LIKE '%groupements.csv'"):
                self.groupes[r["siren"]] = r
            for r in _dict(con, "SELECT * FROM brut_S342 WHERE fichier LIKE '%adhesions.csv' ORDER BY nom_membre"):
                self.membres[r["siren_groupement"]].append(r)
            for s, c in con.execute("SELECT siren_groupement, competence FROM brut_S342 "
                                    "WHERE fichier LIKE '%competences.csv'").fetchall():
                self.exerce[s].add(c.strip())
            for code, siren in con.execute("SELECT code_commune, siren_commune FROM brut_S342 "
                                           "WHERE fichier LIKE '%communes.csv'").fetchall():
                self.siren_de[code] = siren
                self.commune_de[siren] = code
        self.banatic = bool(self.groupes)
        self._elus(con)
        self._annuaire(con)
        self._declarations(con)
        self._influence(con)
        self._subventions(con)
        self._associations(con)
        self.balances = Balances(con)
        self.mobilite = VersementMobilite(con)
        self.transports = TransportsPublics(con)

    # ---------------------------------------------------------------- RNA : associations actives par commune
    def _associations(self, con) -> None:
        self.associations: dict[str, int] = {}
        if _a(con, "brut_S348"):
            # « A » : active, d'après la description des données diffusées par le RNA (D : dissoute, S : supprimée).
            self.associations = dict(con.execute("SELECT code_commune, count(*) FROM brut_S348 WHERE position = 'A' "
                                                 "GROUP BY code_commune").fetchall())

    def etablissements(self, con, activites: set[str], categories: set[str]) -> None:
        """Établissements actifs du répertoire SIRENE dont l'activité (NAF rév. 2) commence par l'un des codes des
        politiques, ou dont l'unité légale est d'une de leurs catégories juridiques ; nomenclatures de l'INSEE."""
        self.sirene: list[dict] = []
        self.libelle_categorie: dict[str, str] = {}
        self.libelle_activite: dict[str, str] = {}
        if not _a(con, "brut_S347") or not (activites or categories):
            return
        self.libelle_categorie = dict(con.execute("SELECT code_categorie, libelle_categorie FROM brut_S347 "
                                                  "WHERE fichier LIKE '%categories_juridiques.csv'").fetchall())
        self.libelle_activite = dict(con.execute("SELECT code_activite, libelle_activite FROM brut_S347 "
                                                 "WHERE fichier LIKE '%activites.csv'").fetchall())
        motif = "^(" + "|".join(re.escape(a) for a in sorted(activites)) + ")" if activites else "^$"
        self.sirene = _dict(con, """
            SELECT e.siret, e.siren, e.code_commune, e.activite, e.employeur, u.categorie_juridique,
                   u.denomination, u.sigle
            FROM brut_S347 e JOIN brut_S347 u ON u.siren = e.siren AND u.fichier LIKE '%unites_legales.csv'
            WHERE e.fichier LIKE '%etablissements.csv' AND e.etat = 'A' AND e.nomenclature = 'NAFRev2'
              AND e.code_commune LIKE ? AND (regexp_matches(e.activite, ?) OR list_contains(?, u.categorie_juridique))
            ORDER BY e.siret""", [f"{self.dep}%", motif, sorted(categories)])

    # ---------------------------------------------------------------- périmètres
    @cache  # noqa: B019 — un objet par publication
    def communes_couvertes(self, siren: str, chemin: frozenset = frozenset()) -> frozenset[str]:
        """Communes du département couvertes par un groupement : ses communes membres, et celles des groupements qui en
        sont membres (une intercommunalité membre d'un syndicat y représente ses communes)."""
        codes: set[str] = set()
        for m in self.membres.get(siren, []):
            s = m["siren_membre"]
            if s in self.commune_de:
                codes.add(self.commune_de[s])
            elif s in self.groupes and s not in chemin and s != siren:
                codes |= self.communes_couvertes(s, chemin | {siren})
        return frozenset(codes)

    @cache  # noqa: B019 — un objet par publication
    def groupements_dans(self, siren: str, chemin: frozenset = frozenset()) -> frozenset[str]:
        """Groupements membres d'un groupement, directement ou par d'autres groupements membres."""
        dans: set[str] = set()
        for m in self.membres.get(siren, []):
            s = m["siren_membre"]
            if s in self.groupes and s not in chemin and s != siren:
                dans |= {s} | self.groupements_dans(s, chemin | {siren})
        return frozenset(dans)

    def a_la_carte(self, siren: str) -> bool:
        return (self.groupes[siren].get("syndicat_a_la_carte") or "").upper() == "OUI"

    def epci_fp_de(self, commune: str) -> str | None:
        """Intercommunalité à fiscalité propre dont la commune est membre directement, d'après le registre."""
        if not hasattr(self, "_epci_fp"):
            self._epci_fp: dict[str, str] = {}
            for s in sorted(self.groupes):
                if self.groupes[s]["nature_juridique"] in FISCALITE_PROPRE:
                    for m in self.membres.get(s, []):
                        if m["siren_membre"] in self.commune_de:
                            self._epci_fp.setdefault(self.commune_de[m["siren_membre"]], s)
        return self._epci_fp.get(commune)

    def par_quel_membre(self, siren: str, commune: str) -> list[str]:
        """Comment une commune appartient à un groupement : directement, ou par les groupements membres qui la couvrent."""
        sc = self.siren_de.get(commune)
        if any(m["siren_membre"] == sc for m in self.membres.get(siren, [])):
            return []
        return sorted(m["siren_membre"] for m in self.membres.get(siren, [])
                      if m["siren_membre"] in self.groupes and commune in self.communes_couvertes(m["siren_membre"]))

    # ---------------------------------------------------------------- élus (répertoire national des élus)
    def _elus(self, con) -> None:
        from .acteurs import _cle_commune

        self.maires: dict[str, dict] = {}
        self.adjoints: Counter = Counter()
        if _a(con, "brut_S301"):
            for code, nom, prenom, f, depuis in con.execute(
                'SELECT "Code de la commune", "Nom de l\'élu", "Prénom de l\'élu", "Libellé de la fonction", '
                '"Date de début de la fonction" FROM brut_S301 WHERE coalesce("Libellé de la fonction", \'\') <> \'\''
            ).fetchall():
                c = _cle_commune(code)
                if f.strip().lower().startswith("maire"):
                    self.maires[c] = {"fonction": "Maire", "prenom": prenom, "nom": nom, "depuis": depuis}
                elif "adjoint" in f.lower():
                    self.adjoints[c] += 1
        self.presidents: dict[str, dict] = {}
        self.vice_presidents: Counter = Counter()
        if _a(con, "brut_S302"):
            for siren, nom, prenom, f, depuis in con.execute(
                'SELECT "N° SIREN", "Nom de l\'élu", "Prénom de l\'élu", "Libellé de la fonction", '
                '"Date de début de la fonction" FROM brut_S302 WHERE coalesce("Libellé de la fonction", \'\') <> \'\''
            ).fetchall():
                s = str(siren).strip()
                if f.lower().startswith("président"):
                    self.presidents[s] = {"fonction": f.strip(), "prenom": prenom, "nom": nom, "depuis": depuis}
                elif "vice" in f.lower():
                    self.vice_presidents[s] += 1
        self.president_dep, self.vp_dep = None, 0
        if _a(con, "brut_S303"):
            for nom, prenom, f in con.execute(
                'SELECT "Nom de l\'élu", "Prénom de l\'élu", "Libellé de la fonction" FROM brut_S303 '
                'WHERE "Code du département" = ? AND coalesce("Libellé de la fonction", \'\') <> \'\'', [self.dep]
            ).fetchall():
                if f.lower().startswith("président"):
                    self.president_dep = {"fonction": f.strip(), "prenom": prenom, "nom": nom, "depuis": None}
                elif "vice" in f.lower():
                    self.vp_dep += 1
        self.president_reg, self.vp_reg = None, 0
        if _a(con, "brut_S343"):
            for nom, prenom, f, depuis in con.execute(
                'SELECT "Nom de l\'élu", "Prénom de l\'élu", "Libellé de la fonction", "Date de début de la fonction" '
                'FROM brut_S343 WHERE "Code de la région" = ? AND coalesce("Libellé de la fonction", \'\') <> \'\'',
                [self.region]
            ).fetchall():
                if f.lower().startswith("président"):
                    self.president_reg = {"fonction": f.strip(), "prenom": prenom, "nom": nom, "depuis": depuis}
                elif "vice" in f.lower():
                    self.vp_reg += 1

    # ---------------------------------------------------------------- annuaire de l'administration
    def _annuaire(self, con) -> None:
        self.services: list[dict] = []
        if not _a(con, "brut_S344"):
            return
        for r in _dict(con, 'SELECT id, nom, "pivot", siren, adresse, telephone, adresse_courriel, site_internet, '
                            'url_service_public, organigramme FROM brut_S344 ORDER BY nom, id'):
            try:
                pivot = json.loads(r["pivot"] or "[]")
            except ValueError:
                pivot = []
            types = [p.get("type_service_local") for p in pivot]
            communes = sorted({c for p in pivot for c in p.get("code_insee_commune") or []})
            self.services.append({
                "id": r["id"], "nom": r["nom"].strip(), "types": types, "communes": communes,
                "siren": (r["siren"] or "").strip() or None,
                "contact": {k: v for k, v in {
                    "adresse": _adresse_annuaire(r["adresse"]), "telephone": _premier(r["telephone"]),
                    "courriel": (r["adresse_courriel"] or "").split(";")[0].strip() or None,
                    "site": _premier(r["site_internet"]), "fiche": r["url_service_public"],
                    "organigramme": _premier(r["organigramme"]),
                }.items() if v},
            })
        self.par_type: dict[str, list[dict]] = defaultdict(list)
        for s in self.services:
            for t in s["types"]:
                self.par_type[t].append(s)

    def service(self, type_: str, siren: str | None = None, commune: str | None = None) -> dict | None:
        """Le service d'un type : celui du SIREN donné, sinon celui de la commune (la mairie principale)."""
        liste = self.par_type.get(type_, [])
        if siren:
            x = [s for s in liste if s["siren"] == siren]
            if x:
                return x[0]
        if commune:
            x = sorted((s for s in liste if commune in s["communes"]), key=lambda s: (len(s["nom"]), s["nom"]))
            return x[0] if x else None
        return None if siren else (liste[0] if liste else None)

    # ---------------------------------------------------------------- HATVP : pages des déclarations
    def _declarations(self, con) -> None:
        self.pages_hatvp: dict[tuple[str, str], set[str]] = defaultdict(set)
        if not _a(con, "brut_S346"):
            return
        for prenom, nom, dep, qualite, url in con.execute(
                "SELECT prenom, nom, departement, qualite, url_dossier FROM brut_S346 "
                "WHERE coalesce(url_dossier, '') <> ''").fetchall():
            if dep == self.dep or (self.nom_region and self.nom_region in (qualite or "")):
                self.pages_hatvp[normaliser(prenom), normaliser(nom)].add(HATVP + url.strip())

    def page_hatvp(self, prenom: str | None, nom: str | None) -> str | None:
        """Page de l'élu sur le site de la HATVP, quand un seul déclarant du département porte ce nom."""
        pages = self.pages_hatvp.get((normaliser(prenom), normaliser(nom)), set())
        return next(iter(pages)) if len(pages) == 1 else None

    # ---------------------------------------------------------------- HATVP : représentants d'intérêts
    def _influence(self, con) -> None:
        self.organisations: dict[str, dict] = {}
        self.activites: list[dict] = []
        if not _a(con, "brut_S345"):
            return
        for r in _dict(con, "SELECT * FROM brut_S345 WHERE fichier LIKE '%representants.csv' ORDER BY denomination"):
            self.organisations[r["representant_id"]] = r
        self.activites = _dict(con, "SELECT representant_id, activite_id, publiee_le, objet, domaines, "
                                    "responsables_vises FROM brut_S345 WHERE fichier LIKE '%activites.csv' "
                                    "ORDER BY publiee_le DESC, activite_id")

    # ---------------------------------------------------------------- subventions de l'État (DETR, DSIL)
    def _subventions(self, con) -> None:
        self.projets: list[dict] = []
        self.periode_projets: str | None = None
        if not _a(con, "brut_S209"):
            return
        # Alias explicites : selon le millésime, l'en-tête dit « Exercice » ou « exercice » (DuckDB lit l'un pour
        # l'autre, mais rend le nom tel que le premier fichier l'écrit).
        self.projets = _dict(con, "SELECT exercice AS exercice, dispositif AS dispositif, "
                                  "beneficiaire_siren AS beneficiaire_siren, beneficiaire_nom AS beneficiaire_nom, "
                                  "intitule AS intitule, subvention AS subvention FROM brut_S209 WHERE beneficiaire_dep = ? "
                                  "ORDER BY exercice DESC, beneficiaire_nom, intitule", [self.dep.zfill(3)])
        annees = sorted({p["exercice"] for p in self.projets if p["exercice"]})
        if annees:
            self.periode_projets = annees[0] if len(annees) == 1 else f"{annees[0]}-{annees[-1]}"


# --------------------------------------------------------------------------- une politique, un territoire


def _texte_couverture(n: int, total: int, type_: str) -> str:
    if type_ == "commune":
        return "pour la commune"
    if n == total:
        return f"pour {'les' if total > 1 else 'la'} {_pluriel(total, 'commune')} du territoire"
    return f"pour {formater(n)} des {_pluriel(total, 'commune')}"


class Chaines:
    """Chaînes d'acteurs de chaque politique pour les territoires d'une portée (communes, intercommunalités,
    département)."""

    def __init__(self, con, p, cfg=CONFIG):
        self.p = p
        self.reg = registre(cfg)
        self.docs = documents_locaux(cfg)
        dep = p.departement.code
        region = con.execute("SELECT any_value(region) FROM ref_communes WHERE departement = ?", [dep]).fetchone()[0]
        nom_region = con.execute("SELECT nom FROM ref_regions WHERE code = ?", [region]).fetchone()
        self.nom_region = nom_region[0] if nom_region else None
        self.r = Registres(con, dep, region, self.nom_region)
        politiques_ = self.reg["politiques"].values()
        self.r.etablissements(con, {a for pol in politiques_ for a in pol.get("activites", [])},
                              {c.split("/")[0] for pol in politiques_ for c in pol.get("categories", [])})
        self.par_siren: dict[str, list[dict]] = defaultdict(list)
        for e in self.r.sirene:
            self.par_siren[e["siren"]].append(e)
        self.operateurs = {k: self._indexer(pol) for k, pol in self.reg["politiques"].items()}
        self.slugs = {("commune", c): s for c, s in con.execute(
            "SELECT code, slug FROM ref_communes WHERE departement = ?", [dep]).fetchall()}
        self.slugs |= {("epci", c): s for c, s in con.execute("SELECT code, slug FROM ref_epci").fetchall()}
        self.slugs[("departement", dep)] = con.execute("SELECT slug FROM ref_departements WHERE code = ?",
                                                       [dep]).fetchone()[0]
        self.noms_communes = dict(con.execute("SELECT code, nom FROM ref_communes WHERE departement = ?",
                                              [dep]).fetchall())
        motifs = {}
        for k, pol in self.reg["politiques"].items():
            mots = sorted({normaliser(m) for m in pol.get("mots_projets", [])}, key=len, reverse=True)
            motifs[k] = re.compile(r"\b(" + "|".join(re.escape(m) for m in mots) + r")\b") if mots else None
        self.motifs = motifs
        self.communs: dict[str, dict] = {}
        self.reseau_reg = reseau.registre(cfg)
        self.a_la_carte = {f"g:{s}" for s in self.r.groupes if self.r.a_la_carte(s)}
        self.projets_par_siren: dict[str, list[dict]] = defaultdict(list)
        for x in self.r.projets:
            if x.get("beneficiaire_siren"):
                self.projets_par_siren[str(x["beneficiaire_siren"]).strip()].append(x)

    def _retenir(self, a: dict, acteurs: dict) -> str:
        """Un acteur cité : dans le fichier du territoire, ou dans le fichier commun s'il vaut pour tout le département."""
        commun = a["id"] in COMMUNS or a["id"].startswith(("g:", "h:"))  # groupements : un périmètre, une fiche
        (self.communs if commun else acteurs).setdefault(a["id"], a)
        return a["id"]

    def _acteur(self, cle: str, acteurs: dict) -> dict:
        return acteurs.get(cle) or self.communs[cle]

    # ---------------------------------------------------------------- acteurs
    def _acteur_groupement(self, siren: str) -> dict:
        g = self.r.groupes[siren]
        nature = NATURES.get(g["nature_juridique"], g["nature_juridique"])
        a = {"id": f"g:{siren}", "nom": g["nom"], "nature": nature, "sources": ["S342"],
             "communes": sorted(self.r.communes_couvertes(siren))}
        service = self.r.service("epci", siren=siren) if g["nature_juridique"] in FISCALITE_PROPRE else None
        if service:
            a["contact"], a["sources"] = service["contact"], ["S342", "S344"]
        else:
            siege = ", ".join(x for x in (g.get("adresse"), " ".join(y for y in (g.get("code_postal"), g.get("ville"))
                                                                     if y)) if x)
            a["contact"] = {k: v for k, v in {"adresse": siege or None, "site": g.get("site_internet") or None}.items()
                            if v}
        page = self.slugs.get(("epci", siren))
        if page:
            a["page"] = {"type": "epci", "slug": page}
        if (g.get("syndicat_a_la_carte") or "").upper() == "OUI":
            a["a_la_carte"] = True
        return a

    def _acteur_commune(self, code: str) -> dict:
        a = {"id": f"c:{code}", "nom": self.noms_communes.get(code, code), "nature": "Commune", "sources": [],
             "communes": [code], "page": {"type": "commune", "slug": self.slugs.get(("commune", code))}}
        mairie = self.r.service("mairie", siren=self.r.siren_de.get(code), commune=code)
        if mairie:
            a["contact"], a["sources"] = mairie["contact"], ["S344"]
        return a

    def _acteur_collectivite(self, cle: str) -> dict:
        dep = self.p.departement
        if cle == "departement":
            s = self.r.service("cg")
            return {"id": "departement", "nom": f"Département ({dep.nom})", "nature": "Département",
                    "tout": True, "contact": s["contact"] if s else {}, "sources": ["S344"] if s else [],
                    "page": {"type": "departement", "slug": self.slugs[("departement", dep.code)]}}
        if cle == "region":
            s = self.r.service("cr")
            return {"id": "region", "nom": f"Région {self.nom_region}" if self.nom_region else "Région",
                    "nature": "Région", "tout": True, "contact": s["contact"] if s else {},
                    "sources": ["S344"] if s else []}
        if cle == "prefecture":
            s = self.r.service("prefecture")
            return {"id": "prefecture", "nom": s["nom"] if s else "Préfecture", "nature": "Service de l'État",
                    "tout": True, "contact": s["contact"] if s else {}, "sources": ["S344"] if s else []}
        if cle == "crc":
            s = self.r.service("crc")
            return {"id": "crc", "nom": s["nom"] if s else "Chambre régionale des comptes",
                    "nature": "Juridiction financière", "tout": True, "contact": s["contact"] if s else {},
                    "sources": ["S344"] if s else []}
        if cle == "paierie":
            s = self.r.service("paierie_departementale")
            return {"id": "paierie", "nom": s["nom"] if s else "Paierie départementale",
                    "nature": "Comptable public (DGFiP)", "tout": True, "contact": s["contact"] if s else {},
                    "sources": ["S344"] if s else []}
        if cle == "ta":
            s = self.r.service("ta")
            return {"id": "ta", "nom": s["nom"] if s else "Tribunal administratif", "nature": "Juridiction administrative",
                    "tout": True, "contact": s["contact"] if s else {}, "sources": ["S344"] if s else []}
        if cle == "drfip":
            s = self.r.service("dr_fip") or self.r.service("dd_fip")
            return {"id": "drfip", "nom": s["nom"] if s else "Direction des finances publiques",
                    "nature": "Comptable public (DGFiP)", "tout": True, "contact": s["contact"] if s else {},
                    "sources": ["S344"] if s else []}
        raise KeyError(cle)

    # ---------------------------------------------------------------- établissements (SIRENE)
    def _indexer(self, pol: dict) -> dict[str, dict[str, list[dict]]]:
        """Établissements actifs d'une politique, par commune : organismes de ses catégories juridiques (« 4140/68 » :
        catégorie et début d'activité), puis établissements de ses activités."""
        regles = [(c.split("/")[0], c.split("/")[1] if "/" in c else "") for c in pol.get("categories", [])]
        activites = tuple(pol.get("activites", []))
        publics: dict[str, list[dict]] = defaultdict(list)
        secteur: dict[str, list[dict]] = defaultdict(list)
        for e in self.r.sirene:
            cj, act = e["categorie_juridique"] or "", e["activite"] or ""
            if any(cj == c and act.startswith(p) for c, p in regles):
                publics[e["code_commune"]].append(e)
            elif activites and act.startswith(activites):
                secteur[e["code_commune"]].append(e)
        return {"publics": publics, "secteur": secteur}

    def _activite(self, code: str) -> str:
        libelle = self.r.libelle_activite.get(code)
        return f"{libelle[0].lower()}{libelle[1:]} ({code})" if libelle else code

    def _unite(self, siren: str, ensemble_t: set[str], retenir) -> str:
        """Acteur d'une unité légale du répertoire, d'après ses établissements actifs retenus sur le territoire ; un
        groupement ou une commune garde sa propre fiche."""
        r = self.r
        if siren in r.groupes:
            return retenir(self._acteur_groupement(siren))
        if siren in r.commune_de:
            return retenir(self._acteur_commune(r.commune_de[siren]))
        liste = [x for x in self.par_siren[siren] if x["code_commune"] in ensemble_t]
        e = liste[0]
        communes = sorted({x["code_commune"] for x in liste if x["code_commune"] in self.noms_communes})
        lieux = [self.noms_communes[c] for c in communes]
        autres = _pluriel(len(lieux) - 2, "autre commune", "autres communes")
        ou = _liste(lieux) if len(lieux) <= 3 else f"{', '.join(lieux[:2])} et {autres}"
        detail = " ; ".join(self._activite(a) for a in sorted({x["activite"] for x in liste})) + (f" · {ou}" if ou else "")
        return retenir({"id": f"u:{siren}", "nom": e["denomination"] + (f" ({e['sigle']})" if e.get("sigle") else ""),
                        "nature": r.libelle_categorie.get(e["categorie_juridique"] or "", "Personne morale"),
                        "communes": communes, "detail": detail,
                        "contact": {"entreprise": f"{ANNUAIRE_ENTREPRISES}/{siren}"}, "sources": ["S347"]})

    def _operateurs(self, ident: str, pol: dict, communes_t: list[str], retenir) -> list[dict]:
        """« Met en œuvre » d'après le répertoire SIRENE : organismes publics ou parapublics propres à la politique, puis
        établissements de ses activités. Personnes morales nommées par ordre alphabétique (RG20), jamais un
        entrepreneur individuel (RG31) ; les autres établissements sont comptés."""
        if not self.r.sirene and not self.r.libelle_activite:
            return []
        index = self.operateurs[ident]
        ensemble_t = set(communes_t)
        sortie = []
        publics = [e for c in communes_t for e in index["publics"].get(c, [])]
        if publics:
            unites = sorted({e["siren"] for e in publics})
            nommables = sorted({e["siren"] for e in publics if e["denomination"]},
                               key=lambda s: (self.par_siren[s][0]["denomination"], s))
            nommes = [self._unite(s, ensemble_t, retenir) for s in nommables[:LISTE_ENTREPRISES]]
            reste = len(unites) - len(nommes)
            categories = sorted({self.r.libelle_categorie.get(e["categorie_juridique"], e["categorie_juridique"])
                                 for e in publics})
            sortie.append({
                "texte": "Organismes publics ou parapublics propres à cette politique : "
                         f"{_pluriel(len(unites), 'organisme')} avec au moins un établissement actif sur ce territoire"
                         + (f" ({formater(reste)} autres non nommés ici)." if reste else "."),
                "acteurs": nommes, "liens": [f"Catégories juridiques : {'; '.join(categories)}."], "source": "S347"})
        activites = pol.get("activites", [])
        if activites:
            etabs = [e for c in communes_t for e in index["secteur"].get(c, [])]
            employeurs = [e for e in etabs if e["employeur"] == "O"]
            nommables = sorted({e["siren"] for e in employeurs if e["denomination"]},
                               key=lambda s: (self.par_siren[s][0]["denomination"], s))
            nommes = [self._unite(s, ensemble_t, retenir) for s in nommables[:LISTE_ENTREPRISES]]
            reste = len(nommables) - len(nommes)
            libelles = "; ".join(self._activite(a) for a in activites)
            if etabs:
                texte = (f"Établissements actifs dont l'activité principale relève de cette politique : "
                         f"{_pluriel(len(etabs), 'établissement')}, dont {_pluriel(len(employeurs), 'employeur')}.")
            else:
                texte = "Aucun établissement actif dans les activités de cette politique sur ce territoire."
            liens = [f"Activités retenues : {libelles}."]
            if etabs:
                liens.append("Nommées : les personnes morales employeuses"
                             + (f", dont {formater(reste)} non citées ici" if reste else "")
                             + " ; les entrepreneurs individuels sont comptés, jamais nommés.")
                liens.append("Le répertoire dit l'activité principale déclarée, pas pour qui l'établissement travaille : "
                             "un opérateur de la collectivité (délégation de service public, marché) se confirme par le "
                             "contrat (pièce locale).")
            sortie.append({"texte": texte, "acteurs": nommes, "liens": liens, "source": "S347"})
        return sortie

    def _tissu_associatif(self, communes_t: list[str]) -> dict | None:
        """Associations actives dont le siège est sur le territoire (répertoire national des associations)."""
        if not self.r.associations:
            return None
        n = sum(self.r.associations.get(c, 0) for c in communes_t)
        return {"texte": f"Associations : {_pluriel(n, 'association active', 'associations actives')} "
                         f"{'ont' if n > 1 else 'a'} leur siège sur ce territoire.",
                "liens": ["Le répertoire classe l'objet de chacune dans une nomenclature nationale dont les libellés ne "
                          "sont pas encore chargés : elles ne sont pas réparties par politique.",
                          "Les associations sans déclaration depuis 2009 n'y figurent pas avec leur commune : elles ne "
                          "sont pas comptées."],
                "source": "S348"}

    # ---------------------------------------------------------------- élus
    def _personne(self, e: dict | None, source: str) -> dict | None:
        if not e:
            return None
        nom = f"{(e.get('prenom') or '').strip()} {(e.get('nom') or '').strip()}".strip()
        x = {"fonction": e["fonction"], "nom": nom, "source": source}
        if e.get("depuis"):
            x["depuis"] = str(e["depuis"])[:10]
        page = self.r.page_hatvp(e.get("prenom"), e.get("nom"))
        if page:
            x["hatvp"] = page
        return x

    # ---------------------------------------------------------------- une chaîne
    def chaine(self, t, ident: str, pol: dict, acteurs: dict) -> dict:
        r = self.r
        communes_t = self.p.communes_de(t)
        total = len(communes_t)
        ensemble_t = set(communes_t)
        competences = [c.strip() for c in pol["competences"]]
        pivot = competences[0]
        chaine: dict[str, list[dict]] = {k: [] for k in self.reg["roles"]}

        def retenir(a: dict) -> str:
            return self._retenir(a, acteurs)

        # ------------------------------------------------ compétent
        porteurs = []  # (siren, communes couvertes ici, compétences exercées dans la politique)
        for s in sorted(r.groupes, key=lambda x: (r.groupes[x]["nom"], x)):
            exercees = [c for c in competences if c in r.exerce.get(s, set())]
            if not exercees:
                continue
            ici = r.communes_couvertes(s) & ensemble_t
            if ici:
                porteurs.append((s, ici, exercees))
        pivots = [x for x in porteurs if pivot in x[2]]
        autres = [x for x in porteurs if pivot not in x[2]]
        couvertes = set().union(*(x[1] for x in pivots)) if pivots else set()
        sans = sorted(ensemble_t - couvertes)
        # Compétence obligatoire des intercommunalités à fiscalité propre que le registre ne déclare pas : la loi la
        # confie à l'intercommunalité dont la commune est membre (décision de T du 18 novembre).
        par_la_loi: list[tuple[str, set]] = []
        if sans and pol.get("obligatoire_epci"):
            loi: dict[str, set] = defaultdict(set)
            for c in sans:
                s = r.epci_fp_de(c)
                if s and r.groupes[s]["nature_juridique"] in pol["obligatoire_epci"]:
                    loi[s].add(c)
            par_la_loi = [(s, loi[s]) for s in sorted(loi, key=lambda x: (r.groupes[x]["nom"], x))]
            sans = sorted(set(sans) - set().union(*loi.values())) if loi else sans

        def element_groupement(s: str, ici: set, exercees: list[str], est_pivot: bool) -> dict:
            a = retenir(self._acteur_groupement(s))
            g = r.groupes[s]
            debut = (f"Porte la compétence « {pol['pivot_court']} »" if est_pivot
                     else f"Exerce {_pluriel(len(exercees), 'compétence')} de cette politique")
            e = {"acteur": a, "texte": f"{debut} {_texte_couverture(len(ici), total, t.type)}.",
                 "competences": [competences.index(c) for c in exercees], "source": "S342"}
            liens = []
            if t.type == "commune":
                par = r.par_quel_membre(s, t.code)
                if par:
                    liens.append("La commune en est membre par " + _liste([r.groupes[x]["nom"] for x in par]) + ".")
                else:
                    d = next((m.get("delegues_membre") for m in r.membres[s]
                              if m["siren_membre"] == r.siren_de.get(t.code)), None)
                    liens.append("La commune en est membre directement"
                                 + (f" et y désigne {_pluriel(int(d), 'délégué')}." if d and d.isdigit() else "."))
            elif t.type == "epci" and s != t.code:
                if any(m["siren_membre"] == t.code for m in r.membres[s]):
                    liens.append("L'intercommunalité en est membre et y représente ses communes.")
            hors = sum(1 for m in r.membres[s] if m.get("categorie_membre") == "commune"
                       and m["siren_membre"] not in r.commune_de)
            if hors:
                liens.append(f"Compte aussi {_pluriel(hors, 'commune')} hors du département parmi ses membres.")
            if (g.get("syndicat_a_la_carte") or "").upper() == "OUI":
                liens.append("Syndicat à la carte : chaque membre choisit les compétences qu'il lui transfère ; le "
                             "registre ne dit pas lesquelles, membre par membre.")
            e["liens"] = liens
            return e

        for s, ici, exercees in pivots:
            chaine["competent"].append(element_groupement(s, ici, exercees, True))
        for s, ici in par_la_loi:
            e = element_groupement(s, ici, [], True)
            nj = r.groupes[s]["nature_juridique"]
            e.update({"texte": f"Porte de plein droit la compétence « {pol['pivot_court']} » "
                               f"{_texte_couverture(len(ici), total, t.type)} : la loi la confie à toute "
                               f"{NATURES[nj][0].lower() + NATURES[nj][1:]}, même si le registre des groupements ne "
                               f"la déclare pas pour elle.",
                      "fondement": pol["obligatoire_epci"][nj], "source": "droit", "sources": ["S342"],
                      "competences": []})
            chaine["competent"].append(e)
        defaut = pol.get("sans_groupement")
        porteurs_defaut: list[str] = []
        if sans and defaut:
            if defaut["acteur"] == "commune":
                if t.type == "commune":
                    porteurs_defaut = [retenir(self._acteur_commune(t.code))]
                    cible = porteurs_defaut[0]
                else:
                    cible = retenir({"id": "communes", "nom": "Les communes", "nature": "Communes",
                                     "communes": sans, "sources": []})
            else:
                cible = retenir(self._acteur_collectivite(defaut["acteur"]))
                porteurs_defaut = [cible]
            texte = defaut["texte"]
            if t.type != "commune" and len(sans) < total:
                texte += f" Cas de {_pluriel(len(sans), 'commune')} sur {formater(total)}."
            chaine["competent"].append({"acteur": cible, "texte": texte, "fondement": defaut["fondement"],
                                        "source": "droit", "communes": sans if t.type != "commune" else None})
        elif sans and not pivots and not par_la_loi:
            chaine["competent"].append({"texte": f"Aucun groupement de ce territoire ne déclare la compétence « "
                                                 f"{pol['pivot_court']} » dans le registre des groupements.",
                                        "source": "S342"})
        for s, ici, exercees in autres:
            chaine["competent"].append(element_groupement(s, ici, exercees, False))
        for x in pol.get("aussi", []):
            chaine["competent"].append({"acteur": retenir(self._acteur_collectivite(x["acteur"])), "texte": x["texte"],
                                        "fondement": x["fondement"], "source": "droit"})

        # ------------------------------------------------ décide
        decideurs = [s for s, _, _ in pivots] + [s for s, _ in par_la_loi if s not in {p[0] for p in pivots}]
        syndicats_resumes = 0
        for s in decideurs:
            g = r.groupes[s]
            nj = g["nature_juridique"]
            if t.type == "departement" and nj not in FISCALITE_PROPRE:
                syndicats_resumes += 1
                continue
            membres, delegues = g.get("nombre_membres"), g.get("nombre_delegues")
            if nj in FISCALITE_PROPRE:
                instance = "Conseil métropolitain" if nj == "METRO" else "Conseil communautaire"
                texte = f"{instance}" + (f" : {_pluriel(int(delegues), 'conseiller')} pour "
                                          f"{_pluriel(int(membres), 'commune')} membres." if delegues and membres
                                          else ".")
                personnes = [x for x in [self._personne(r.presidents.get(s), "S302")] if x]
                vp = r.vice_presidents.get(s, 0)
                suite = []
                if vp:
                    suite.append(f"{_pluriel(vp, 'vice-président')} ; la délégation de chacun, dont celle qui couvre "
                                 f"cette politique, est fixée par arrêté du président (pièce locale).")
                if not personnes:
                    suite.append("Le répertoire national des élus ne renseigne pas le président de cette "
                                 "intercommunalité à la date de son extraction.")
                chaine["decide"].append({"acteur": f"g:{s}", "texte": texte, "personnes": personnes, "liens": suite,
                                         "source": "S302", "sources": ["S342", "S302"]})
            else:
                texte = "Comité syndical" + (f" : {_pluriel(int(delegues), 'délégué')} désignés par ses "
                                             f"{_pluriel(int(membres), 'membre')}." if delegues and membres else ".")
                chaine["decide"].append({"acteur": f"g:{s}", "texte": texte, "source": "S342", "liens": [
                    "Le président est élu par le comité syndical ; le registre des groupements le nomme, le prototype "
                    "ne reprend pas ce nom (hors répertoire national des élus).",
                    "Les délégués de chaque membre sont désignés par délibération (pièce locale)."]})
        if syndicats_resumes:
            chaine["decide"].append({"texte": f"{_pluriel(syndicats_resumes, 'syndicat')} "
                                              f"{'portent' if syndicats_resumes > 1 else 'porte'} aussi la compétence "
                                              f"pivot : chacun décide en comité syndical, avec les délégués de ses "
                                              f"membres.", "source": "S342"})
        for cle in porteurs_defaut:
            chaine["decide"].append(self._assemblee(cle))
        if sans and defaut and defaut["acteur"] == "commune" and t.type != "commune":
            chaine["decide"].append({"acteur": "communes", "texte": "Chaque conseil municipal, présidé par le maire.",
                                     "source": "droit"})
        for x in pol.get("aussi", []):
            if x["acteur"] not in porteurs_defaut:
                chaine["decide"].append(self._assemblee(x["acteur"]))

        # ------------------------------------------------ met en œuvre
        for s in decideurs:
            a = self._acteur(f"g:{s}", acteurs)
            if t.type == "departement" and r.groupes[s]["nature_juridique"] not in FISCALITE_PROPRE:
                continue  # les syndicats du département : leur fiche dans « Compétent » suffit
            if a.get("contact"):
                chaine["met_en_oeuvre"].append({"acteur": a["id"], "texte": "Services du groupement : contact "
                                                "institutionnel du siège.", "source": a["sources"][-1]})
        for cle in porteurs_defaut:
            a = self._acteur(cle, acteurs)
            if a.get("contact"):
                chaine["met_en_oeuvre"].append({"acteur": cle, "texte": "Services de la collectivité : contact "
                                                "institutionnel.", "source": "S344"})
        libelles = self.reg.get("services_annuaire", {})
        for type_ in pol.get("services", []):
            ici = [s for s in r.par_type.get(type_, []) if set(s["communes"]) & ensemble_t]
            if not ici:
                continue
            nommes = []
            for s in ici[:LISTE_SERVICES]:
                nommes.append(retenir({"id": f"s:{s['id']}", "nom": s["nom"],
                                       "nature": libelles.get(type_, type_), "contact": s["contact"],
                                       "communes": [c for c in s["communes"] if c in self.noms_communes],
                                       "sources": ["S344"]}))
            reste = len(ici) - len(nommes)
            chaine["met_en_oeuvre"].append({
                "texte": f"{libelles.get(type_, type_)} : {_pluriel(len(ici), 'service')} au service de ce territoire"
                         + (f" ({formater(reste)} autres non nommés ici)." if reste else "."),
                "acteurs": nommes, "source": "S344"})
        if pol.get("transports_publics"):
            chaine["met_en_oeuvre"].extend(self._reseaux(t, communes_t))
        chaine["met_en_oeuvre"].extend(self._operateurs(ident, pol, communes_t, retenir))
        tissu = self._tissu_associatif(communes_t)
        if tissu:
            chaine["met_en_oeuvre"].append(tissu)
        chaine["met_en_oeuvre"].append({"texte": "Contrats qui lient la collectivité à ses opérateurs : ses marchés "
                                                 "publics sont dans l'état des lieux de son territoire (onglet "
                                                 "Situation) ; délégations de service public et conventions pas "
                                                 "encore chargées.", "etat": "pas_encore", "source": None})

        # ------------------------------------------------ finance
        for x in pol.get("financements", []):
            chaine["finance"].append({"texte": x["texte"], "fondement": x["fondement"], "source": "droit"})
        if pol.get("versement_mobilite"):
            chaine["finance"].extend(self._versements(t, communes_t, retenir))
        motif = self.motifs.get(ident)
        if motif and r.projets:
            beneficiaires = {s for s, _, _ in porteurs} | {r.siren_de[c] for c in communes_t if c in r.siren_de}
            if t.type == "epci":
                beneficiaires.add(t.code)
            if t.type == "departement":
                projets = [x for x in r.projets if motif.search(normaliser(x["intitule"]))]
            else:
                projets = [x for x in r.projets if x["beneficiaire_siren"] in beneficiaires
                           and motif.search(normaliser(x["intitule"]))]
            if projets:
                somme = sum(_montant(x["subvention"]) or 0 for x in projets)
                chaine["finance"].append({
                    "texte": f"Subventions d'investissement de l'État (DETR, DSIL) à des projets dont l'intitulé "
                             f"évoque cette politique : {_pluriel(len(projets), 'projet')}, {_euros(somme)} au total.",
                    "projets": [{"exercice": x["exercice"], "dispositif": x["dispositif"],
                                 "beneficiaire": x["beneficiaire_nom"], "intitule": " ".join(x["intitule"].split()),
                                 "montant": _euros(_montant(x["subvention"]) or 0)}
                                for x in projets[:LISTE_PROJETS]],
                    "reste": max(0, len(projets) - LISTE_PROJETS), "periode": r.periode_projets,
                    "note": "Rattachement par les mots de l'intitulé (" + ", ".join(pol["mots_projets"][:6])
                            + "…) : une aide à la lecture, un projet peut relever de la politique sans les employer.",
                    "source": "S209"})
        chaine["finance"].extend(self._depenses(pol, decideurs, porteurs_defaut, acteurs, retenir))
        if not r.balances.exercice:
            chaine["finance"].append({"texte": "Budgets et comptes des collectivités : à lire dans leurs documents "
                                               "budgétaires (pièce locale) ; balances comptables de la DGFiP pas "
                                               "encore chargées.", "etat": "pas_encore", "source": None})

        # ------------------------------------------------ contrôle
        controles = [f"g:{s}" for s in decideurs] + porteurs_defaut
        noms_controles = [self._acteur(k, acteurs)["nom"] for k in controles][:EXEMPLES]
        for x in self.reg["controle"]:
            if x["acteur"] == "groupement":
                epci = [s for s in decideurs if r.groupes[s]["nature_juridique"] in EPCI_NATURES]
                for s in epci:
                    chaine["controle"].append({"acteur": f"g:{s}", "texte": x["role"] + ".",
                                               "fondement": x["fondement"], "source": "droit"})
                continue
            if x["acteur"] == "comptable":
                cle = "paierie" if porteurs_defaut == ["departement"] else "drfip"
                texte = x["role"] + (". Le comptable de chaque collectivité est un service de gestion comptable de la "
                                     "DGFiP ; l'annuaire ne dit pas lequel tient quels comptes."
                                     if cle == "drfip" else ".")
                chaine["controle"].append({"acteur": retenir(self._acteur_collectivite(cle)), "texte": texte,
                                           "fondement": x["fondement"], "source": "droit"})
                continue
            if controles:
                chaine["controle"].append({"acteur": retenir(self._acteur_collectivite(x["acteur"])),
                                           "texte": x["role"] + (f" : {_liste(noms_controles)}"
                                                                 + (" et les autres porteurs." if len(controles)
                                                                    > EXEMPLES else ".") if noms_controles else "."),
                                           "fondement": x["fondement"], "source": "droit"})

        del chaine["influence"]  # la même pour tout le département : dans le fichier commun
        carte = {"pivots": [f"g:{s}" for s, _, _ in pivots] + [f"g:{s}" for s, _ in par_la_loi]
                 + (porteurs_defaut if sans else [])}
        if t.type == "commune":
            carte |= self._exercice([s for s, _, _ in pivots] + [s for s, _ in par_la_loi], [s for s, _ in par_la_loi],
                                    porteurs_defaut if sans else [])
        return {"id": ident, "titre": pol["titre"], "pivot": pol["pivot_court"],
                "resume": self._resume(t, pol, pivots, sans, defaut, total, par_la_loi),
                "chaine": chaine, "carte": carte}

    def _exercice(self, porteurs: list[str], par_la_loi: list[str], defaut: list[str]) -> dict:
        """Qui exerce la compétence pivot sur une commune, pour la carte « qui tient la compétence » (demande de T du
        20 novembre). Règle du prototype, à valider par T : quand une intercommunalité à fiscalité propre qui la déclare
        est membre d'un syndicat qui la déclare aussi, c'est le syndicat qui l'exerce sur ses communes (elle s'y
        substitue à ses communes membres). Entre deux syndicats emboîtés, ou avec un syndicat à la carte, le registre
        ne dit pas qui fait quoi : les deux restent, et la carte le dit. Plusieurs structures peuvent rester (par
        exemple des syndicats de bassin qui se partagent une intercommunalité) : la carte le dit, sans en choisir une."""
        r = self.r
        dans = {a: sorted(b for b in porteurs if b != a and a in r.groupements_dans(b)) for a in porteurs}
        # Seule une intercommunalité à fiscalité propre se substitue à ses communes dans un syndicat ; un syndicat
        # membre d'un autre peut ne lui avoir confié qu'une part (la production, pas la distribution) : les deux restent.
        fp = {a for a in porteurs if r.groupes[a]["nature_juridique"] in FISCALITE_PROPRE}
        confiee = {a: [b for b in dans[a] if not r.a_la_carte(b)] if a in fp else [] for a in porteurs}
        exercent = [a for a in porteurs if not confiee[a]]
        x = {"exercent": [f"g:{s}" for s in exercent] + list(defaut),
             "loi": [f"g:{s}" for s in par_la_loi] + list(defaut)}
        transferts = [[f"g:{a}", f"g:{b}"] for a in porteurs for b in confiee[a]]
        if transferts:
            x["transferts"] = transferts
        emboites = [[f"g:{a}", f"g:{b}"] for a in porteurs for b in dans[a] if b not in confiee[a]]
        if emboites:
            x["emboites"] = emboites
        if any(dans[a] and any(r.a_la_carte(b) for b in dans[a]) for a in porteurs):
            x["incertain"] = True
        return x

    def _reseaux(self, t, communes: list[str]) -> list[dict]:
        """Réseaux de transport public qui ont des arrêts sur le territoire, d'après les horaires publiés : lignes,
        autorité organisatrice et transporteur tels que la fiche du jeu et le fichier des horaires les nomment. Le
        réseau n'est rattaché à aucun acteur : ni l'autorité organisatrice ni le transporteur ne sont des fiches ici."""
        tp = self.r.transports
        if not tp.reseaux:
            return []
        reseaux = tp.presents(communes)
        commune = t.type == "commune"
        if not reseaux:
            return [{"source": "S355", "periode": tp.annees(list(tp.reseaux)), "texte": (
                f"Aucun arrêt de transport public régulier sur ce territoire, d'après les horaires publiés sur "
                f"transport.data.gouv.fr par les réseaux {tp.tous()}."), "note": tp.note(sorted(tp.reseaux, key=tp.nom))}]
        sortie = []
        for res in reseaux:
            r = tp.reseaux[res]
            liens = [f"Horaires publiés sur transport.data.gouv.fr, valables {p}." if (p := tp.periode(res))
                     else "Horaires publiés sur transport.data.gouv.fr."]
            if tp.par_gare(res):
                gares = tp.gares_en_mots(res, communes)
                sortie.append({"source": "S355", "periode": tp.annees([res]), "note": tp.note([res]), "texte": (
                    f"{tp.nom(res)} : {_pluriel(len(gares), 'gare ou arrêt', 'gares ou arrêts')} sur ce territoire "
                    f"({_liste([g for g, _ in gares])})."), "liens": [f"{g} : {d}." for g, d in gares] + liens,
                    "reseau": tp.nom(res), "aom": r["aom"] or None})
                continue
            desservies = tp.desservies(res, communes)
            lignes = set().union(*(tp.ici[c][res]["lignes"] for c in desservies))
            ou = "sur la commune" if commune else (f"dans {formater(len(desservies))} des "
                                                   f"{_pluriel(len(communes), 'commune')} de ce territoire")
            texte = f"{tp.designation(res)} : arrêts {ou}, {tp.lignes_en_mots(res, lignes)}."
            if r["aom"]:
                liens.insert(0, f"Autorité organisatrice : {r['aom']}.")
            if tr := tp.transporteurs(res, lignes):
                liens.insert(1 if r["aom"] else 0, f"Transporteur nommé dans les horaires : {_liste(tr)}.")
            sortie.append({"source": "S355", "periode": tp.annees([res]), "texte": texte, "liens": liens,
                           "note": tp.note([res]), "reseau": tp.nom(res), "aom": r["aom"] or None,
                           "transporteurs": list(tr or [])})
        return sortie

    def _versements(self, t, communes: list[str], retenir) -> list[dict]:
        """Taux du versement mobilité en vigueur sur le territoire, d'après la table de l'URSSAF. La table ne nomme pas
        qui a voté le versement local : il n'est rattaché à aucune collectivité ; le versement régional et rural, que
        la loi confie au conseil régional, l'est à la région."""
        v = self.r.mobilite
        if not v.reference:
            return []
        commune = t.type == "commune"
        if not any(v.a(c) for c in communes):
            return [{"source": "S354", "periode": v.periode, "texte": (
                f"{'La commune ne figure pas' if commune else 'Aucune commune de ce territoire ne figure'} dans la table "
                "des taux du versement mobilité publiée par l'URSSAF.")}]
        ensemble = "ses communes du département" if t.type == "epci" else "ses communes"
        lieu = "sur la commune" if commune else "sur ce territoire"
        sortie = []
        for i, (_, nom) in enumerate(VERSEMENTS):
            if i == 1 and not v.present(communes, i):
                continue
            if commune:
                taux = v.taux(communes[0], i)
                detail = taux.en_mots(" ; ") if taux else None
            else:
                detail = v.resume(communes, self.noms_communes, i, ensemble)
            if not detail:
                continue
            e = {"source": "S354", "periode": v.periode, "note": v.note()}
            if i == 2:
                e |= {"acteur": retenir(self._acteur_collectivite("region")),
                      "texte": f"{nom}, voté par le conseil régional, {lieu} : {detail}."}
            else:
                e["texte"] = f"{nom} {lieu} : {detail}."
            sortie.append(e)
        return sortie

    def _depenses(self, pol: dict, decideurs: list[str], porteurs_defaut: list[str], acteurs: dict,
                  retenir) -> list[dict]:
        """Ce que chaque collectivité compétente a dépensé dans les fonctions M57 de la politique (`fonctions` du
        registre), d'après les balances de la DGFiP : groupements qui portent la compétence pivot, collectivité qui
        l'exerce à défaut, collectivités qui interviennent de droit. Le montant vaut pour tout le territoire de la
        collectivité, budget principal seul ; une collectivité absente des balances est nommée, rien n'est estimé."""
        b = self.r.balances
        codes = [str(c) for c in pol.get("fonctions", [])]
        if not b.exercice or not codes:
            return []
        candidats = [(f"g:{s}", s) for s in decideurs]
        for cle in [*porteurs_defaut, *(x["acteur"] for x in pol.get("aussi", []))]:
            if cle.startswith("c:"):
                candidats.append((cle, self.r.siren_de.get(cle[2:])))
            elif cle in ("departement", "region"):
                candidats.append((retenir(self._acteur_collectivite(cle)), b.siren_de(cle)))
        fonctions = _liste([f"« {b.libelle(c)} »" for c in codes])
        sortie, absents, vus = [], [], set()
        for cle, siren in candidats:
            if cle in vus:
                continue
            vus.add(cle)
            if not b.a(siren):
                absents.append(self._acteur(cle, acteurs)["nom"])
                continue
            lignes = b.pour(siren, codes)
            portee = "" if cle.startswith("c:") else ", pour tout son territoire"
            if not lignes:
                sortie.append({"acteur": cle, "source": "S353", "periode": b.exercice, "texte": (
                    f"Aucune dépense classée en {b.exercice} dans les fonctions de cette politique ({fonctions}) au "
                    "budget principal : un service tenu en budget annexe n'y figure pas.")})
                continue
            f, e = sum(x[2] for x in lignes), sum(x[3] for x in lignes)
            # Le détail : par fonction demandée, ou, pour une seule, par ses subdivisions (« Transports » : voirie…).
            details = lignes if len(lignes) > 1 else b.detail(siren, lignes[0][0])
            sortie.append({"acteur": cle, "source": "S353", "periode": b.exercice, "texte": (
                f"Dépenses réelles de {b.exercice} classées dans les fonctions de cette politique{portee} : "
                f"{_euros(f)} de fonctionnement et {_euros(e)} d'équipement (budget principal ; un service tenu en "
                "budget annexe n'y figure pas)."),
                "liens": [f"{lib} : {_euros(x)} de fonctionnement, {_euros(y)} d'équipement." for _, lib, x, y in details]
                if len(details) > 1 else []})
        if absents:
            sortie.append({"source": "S353", "periode": b.exercice, "texte": (
                f"Pas de répartition par fonction dans les balances publiées par la DGFiP pour {_liste(absents)} : "
                "seuls y figurent les budgets qui en renseignent une.")})
        return sortie

    def influence(self, pol: dict) -> list[dict]:
        """Organisations établies dans le département qui déclarent à la HATVP des activités dans les domaines de la
        politique ; le répertoire ne dit pas quelle collectivité est visée, seulement la catégorie de responsables."""
        r = self.r
        domaines = set(pol.get("domaines_hatvp", []))
        par_org: dict[str, list[dict]] = defaultdict(list)
        for x in r.activites:
            if domaines & set((x["domaines"] or "").split(" | ")):
                par_org[x["representant_id"]].append(x)
        sortie = []
        for rid in sorted(par_org, key=lambda k: (r.organisations.get(k, {}).get("denomination") or "", k)):
            o = r.organisations.get(rid)
            if not o:
                continue
            liste = par_org[rid]
            locales = sum(1 for x in liste if CIBLES_LOCALES & set((x["responsables_vises"] or "").split(" | ")))
            site = _site(o.get("site_web"))
            a = self._retenir({"id": f"h:{rid}", "nom": o["denomination"],
                               "nature": o.get("categorie") or "Organisation",
                               "contact": {"site": site} if site else {}, "sources": ["S345"], "tout": True}, {})
            sortie.append({
                "acteur": a,
                "texte": f"{_pluriel(len(liste), 'activité déclarée', 'activités déclarées')} dans ces domaines"
                         + (f", dont {formater(locales)} auprès d'élus ou d'agents de collectivités territoriales."
                            if locales else "."),
                "activites": [{"date": x["publiee_le"], "objet": x["objet"]} for x in liste[:LISTE_ACTIVITES]],
                "source": "S345"})
        return sortie

    def commun(self) -> dict:
        """Ce qui vaut pour tous les territoires du département : rôles, types de pièces locales, organisations qui
        déclarent des actions d'influence, collectivités et services de l'État cités. À appeler après les
        territoires, dont il réunit les acteurs communs."""
        influence = {k: self.influence(pol) for k, pol in self.reg["politiques"].items()}
        roles = list(self.reg["roles"])
        # Liste et non dictionnaire : les clés des fichiers publiés sont triées, l'ordre de la chaîne compte.
        return {"roles": [{"id": k, **v} for k, v in self.reg["roles"].items()],
                "politiques": {k: {"titre": pol["titre"], "pivot": pol["pivot_court"],
                                   "competences": [c.strip() for c in pol["competences"]]}
                               for k, pol in self.reg["politiques"].items()},
                "types_documents": {k: {"titre": d["titre"], "apporte": d["apporte"], "ou": d["ou"]}
                                    for k, d in self.docs["types"].items()},
                "a_verser": {role: [k for k, d in self.docs["types"].items() if role in d["roles"]]
                             for role in roles},
                "influence": influence, "acteurs": dict(sorted(self.communs.items())),
                "reseau": reseau.definitions(self.reseau_reg),
                "periode_projets": self.r.periode_projets}

    def _assemblee(self, cle: str) -> dict:
        r = self.r
        if cle.startswith("c:"):
            code = cle[2:]
            maire = self._personne(r.maires.get(code), "S301")
            adj = r.adjoints.get(code, 0)
            return {"acteur": cle, "texte": "Conseil municipal, présidé par le maire"
                    + (f" ; {_pluriel(adj, 'adjoint')}." if adj else "."),
                    "personnes": [maire] if maire else [], "source": "S301",
                    "liens": ["Les délégations des adjoints sont fixées par arrêté du maire (pièce locale)."]}
        if cle == "departement":
            p = self._personne(r.president_dep, "S303")
            return {"acteur": cle, "texte": "Conseil départemental" + (f" ; {_pluriel(r.vp_dep, 'vice-président')}."
                                                                      if r.vp_dep else "."),
                    "personnes": [p] if p else [], "source": "S303"}
        if cle == "region":
            p = self._personne(r.president_reg, "S343")
            return {"acteur": cle, "texte": "Conseil régional" + (f" ; {_pluriel(r.vp_reg, 'vice-président')}."
                                                                  if r.vp_reg else "."),
                    "personnes": [p] if p else [], "source": "S343"}
        return {"acteur": cle, "texte": "", "source": None}

    def _resume(self, t, pol, pivots, sans, defaut, total, par_la_loi=()) -> str:
        """Phrase de synthèse (RG30) : qui porte la compétence pivot, et sur quelle part du territoire."""
        nom = pol["pivot_court"]
        noms = [self.r.groupes[s]["nom"] for s, _, _ in pivots]
        if len(pivots) == 1 and not sans and not par_la_loi:
            return f"{noms[0]} porte la compétence « {nom} » {_texte_couverture(total, total, t.type)}."
        morceaux = []
        if par_la_loi:
            loi = [self.r.groupes[s]["nom"] for s, _ in par_la_loi]
            cites = _liste(loi[:EXEMPLES] + ([f"{formater(len(loi) - EXEMPLES)} autres"] if len(loi) > EXEMPLES
                                            else []))
            morceaux.append(f"{cites} {'portent' if len(loi) > 1 else 'porte'} de plein droit la compétence « {nom} », "
                            f"que la loi confie à toute intercommunalité à fiscalité propre, même si le registre des "
                            f"groupements ne la déclare pas")
        if pivots:
            cites = _liste(noms[:EXEMPLES] + ([f"{formater(len(noms) - EXEMPLES)} autres"] if len(noms) > EXEMPLES
                                              else []))
            morceaux.append(f"{_pluriel(len(pivots), 'groupement')} {'portent' if len(pivots) > 1 else 'porte'} la "
                            f"compétence « {nom} » : {cites}")
        if sans:
            if defaut:
                qui = {"commune": "la commune l'exerce" if t.type == "commune" else "chaque commune l'exerce",
                       "region": "la région l'exerce", "departement": "le département l'exerce"}[defaut["acteur"]]
                morceaux.append((f"pour {_pluriel(len(sans), 'commune')}, " if t.type != "commune" and pivots else "")
                                + f"aucun groupement ne la déclare : {qui}")
            else:
                morceaux.append(f"aucun groupement ne la déclare pour {_pluriel(len(sans), 'commune')}"
                                if t.type != "commune" else "aucun groupement ne la déclare pour la commune")
        texte = " ; ".join(morceaux) + "."
        return texte[0].upper() + texte[1:]

    # ---------------------------------------------------------------- schéma des liens d'un territoire
    def liens(self, t, acteurs: dict) -> dict | None:
        """Ce qui lie une commune (ou une intercommunalité) aux autres niveaux, d'après les registres et le droit
        (demande de T du 17 novembre) : les groupements dont elle est membre, directement (avec ses sièges) ou par un
        autre groupement, et les politiques dont ils exercent une compétence ; le département et la région, sans
        tutelle sur elle ; les services de l'État qui contrôlent ses actes et tiennent ses comptes. Rien de déduit."""
        r = self.r
        if not r.banatic or t.type == "departement":
            return None
        soi = r.siren_de.get(t.code) if t.type == "commune" else t.code
        groupements = []
        for s in sorted(r.groupes, key=lambda x: (r.groupes[x]["nom"], x)):
            if s == soi:
                continue
            direct = next((m for m in r.membres.get(s, []) if soi and m["siren_membre"] == soi), None)
            par = [] if direct or t.type != "commune" else r.par_quel_membre(s, t.code)
            if not direct and not par:
                continue
            g = r.groupes[s]
            politiques_g = [pol["titre"] for pol in self.reg["politiques"].values()
                            if any(c.strip() in r.exerce.get(s, set()) for c in pol["competences"])]
            sieges = (direct or {}).get("delegues_membre")
            x = {"acteur": self._retenir(self._acteur_groupement(s), acteurs),
                 "fiscalite_propre": g["nature_juridique"] in FISCALITE_PROPRE,
                 "sieges": int(sieges) if sieges and str(sieges).isdigit() else None,
                 "par": [f"g:{m}" for m in par],
                 "competences": len(r.exerce.get(s, set())), "politiques": politiques_g, "source": "S342"}
            if g["nature_juridique"] in FISCALITE_PROPRE:
                president = self._personne(r.presidents.get(s), "S302")
                if president:
                    x["personnes"] = [president]
            groupements.append(x)
        # L'intercommunalité à fiscalité propre d'abord, puis les syndicats directs, puis ceux qui couvrent par un autre.
        groupements.sort(key=lambda x: (not x["fiscalite_propre"], bool(x["par"])))
        if t.type == "commune":
            soi_ = {"acteur": self._retenir(self._acteur_commune(t.code), acteurs), **{
                k: v for k, v in self._assemblee(f"c:{t.code}").items() if k in ("texte", "personnes", "source")}}
        else:
            president = self._personne(r.presidents.get(t.code), "S302")
            g = r.groupes.get(t.code, {})
            membres, delegues = g.get("nombre_membres"), g.get("nombre_delegues")
            instance = "Conseil métropolitain" if g.get("nature_juridique") == "METRO" else "Conseil communautaire"
            soi_ = {"acteur": f"g:{t.code}" if t.code in r.groupes else None,
                    "texte": instance + (f" : {_pluriel(int(delegues), 'conseiller')} pour "
                                                        f"{_pluriel(int(membres), 'commune')} membres."
                                                        if delegues and membres else "."),
                    "personnes": [president] if president else [], "source": "S302"}
            if t.code in r.groupes:
                self._retenir(self._acteur_groupement(t.code), acteurs)
        collectivites = [{**self._assemblee(cle), "acteur": self._retenir(self._acteur_collectivite(cle), acteurs)}
                         for cle in ("departement", "region")]
        etat = []
        for x in self.reg["controle"]:
            if x["acteur"] == "groupement":
                continue
            cle = "drfip" if x["acteur"] == "comptable" else x["acteur"]
            etat.append({"acteur": self._retenir(self._acteur_collectivite(cle), acteurs), "texte": x["role"] + ".",
                         "fondement": x["fondement"], "source": "droit"})
        rapport = next((x for x in self.reg["controle"] if x["acteur"] == "groupement"), None)
        return {"soi": soi_, "groupements": groupements, "collectivites": collectivites, "etat": etat,
                "sans_tutelle": {"texte": "Aucune tutelle d'une collectivité sur une autre : le département et la "
                                          "région exercent leurs compétences propres sur le territoire "
                                          + ("de la commune." if t.type == "commune" else "de ses communes."),
                                 "fondement": "article 72 de la Constitution ; article L. 1111-3 du code général des "
                                              "collectivités territoriales", "source": "droit"},
                "rapport": {"texte": rapport["role"] + ".", "fondement": rapport["fondement"], "source": "droit"}
                if rapport and t.type == "commune" else None}

    # ---------------------------------------------------------------- un territoire
    def territoire(self, t) -> dict:
        acteurs: dict[str, dict] = {}
        politiques = [self.chaine(t, k, pol, acteurs) for k, pol in self.reg["politiques"].items()]
        liens = self.liens(t, acteurs)
        code = t.code
        pieces = [x for x in self.docs.get("pieces") or [] if str(x.get("territoire")) == code]
        for pol in politiques:
            pol["pieces"] = [x for x in pieces if pol["id"] in (x.get("politiques") or [])]
        sources = sorted({s for a in acteurs.values() for s in a.get("sources", [])}
                         | {e["source"] for pol in politiques for role in pol["chaine"].values() for e in role
                            if e.get("source") and e["source"] != "droit"})
        if liens:
            sources = sorted(set(sources) | {"S342", "S302"} | {s for a in acteurs.values() for s in a.get("sources", [])})
        x = {"territoire": {"type": t.type, "code": t.code, "nom": t.nom},
             "politiques": politiques, "acteurs": acteurs, "sources": sources, "liens": liens}
        # Fenêtre « Acteurs » : relations typées et circuits de décision (contenus/reseau.yaml).
        ta = self._retenir(self._acteur_collectivite("ta"), acteurs) if self.r.service("ta") else None
        x["reseau"] = reseau.construire(x, self.reseau_reg, a_la_carte=self.a_la_carte,
                                        subventions=self._subventions_par_acteur(t, liens), ta=ta)
        if any(r["source"] == "S209" for r in x["reseau"]["relations"]):
            x["sources"] = sorted(set(x["sources"]) | {"S209"})
        return x

    def _subventions_par_acteur(self, t, liens: dict | None) -> dict:
        """Projets aidés par l'État (DETR, DSIL) dont le territoire ou un de ses groupements est bénéficiaire."""
        ids = []
        if t.type == "commune" and self.r.siren_de.get(t.code):
            ids.append((f"c:{t.code}", self.r.siren_de[t.code]))
        elif t.type == "epci":
            ids.append((f"g:{t.code}", t.code))
        ids += [(g["acteur"], g["acteur"][2:]) for g in (liens or {}).get("groupements") or []]
        sortie = {}
        for a, siren in ids:
            projets = self.projets_par_siren.get(siren) or []
            if projets:
                annees = sorted({str(p["exercice"]) for p in projets if p.get("exercice")})
                sortie[a] = {"nombre": len(projets),
                             "dispositifs": sorted({p["dispositif"] for p in projets if p.get("dispositif")}),
                             "periode": (annees[0] if len(annees) == 1 else f"{annees[0]}-{annees[-1]}") if annees else None}
        return sortie


def chaines_politiques(con, p, cfg=CONFIG) -> tuple[dict, dict | None]:
    """({(type, code): chaînes d'acteurs du territoire}, fichier commun) ; rien sans le registre des groupements."""
    c = Chaines(con, p, cfg)
    if not c.r.banatic:
        return {}, None
    territoires = {t.cle: c.territoire(t) for t in p.tous}
    return territoires, c.commun()
