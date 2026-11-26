"""Réseau des acteurs d'un territoire, pour la fenêtre « Acteurs » de la carte (demande de T du 20 novembre 2026).

Une relation relie deux acteurs : qui (`de`) fait quoi (`type`) envers qui (`vers`), pour quelles politiques, avec sa
source (un identifiant de source, ou « droit » et l'article qui la fonde) et son degré de certitude (`registre`,
`droit`, `declare`, `deduit`, `incertain` ; contenus/reseau.yaml). Les relations sont tirées des chaînes d'acteurs
déjà publiées (proto/politiques.py), sans rien y ajouter : une relation qu'aucune source ne montre n'est pas tracée.

Les circuits de décision du registre sont résolus pour le territoire : quels acteurs tiennent chaque rôle (l'assemblée,
le préfet, la structure qui porte la compétence…). Le département n'en a pas encore : ses articles sont propres.
"""

from __future__ import annotations

import re
import unicodedata

import yaml

from .config import CONFIG
from .fichiers import lire_texte

ECHELLES_CIRCUITS = {"commune", "epci"}
CONTROLES = {"prefecture": "controle_legalite", "crc": "controle_comptes", "drfip": "comptable"}


def registre(cfg=CONFIG) -> dict:
    return yaml.safe_load(lire_texte(cfg.racine / "contenus" / "reseau.yaml"))


def id_personne(nom: str) -> str:
    """Identifiant stable d'une personne citée par son nom (élu d'un répertoire public)."""
    t = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode().lower()
    return "p:" + "-".join(re.findall(r"[a-z0-9]+", t))


def id_nomme(prefixe: str, nom: str) -> str:
    """Identifiant d'un acteur nommé par une source sans fiche ici (réseau, transporteur)."""
    return "x:" + prefixe + ":" + id_personne(nom)[2:]


class _Reseau:
    def __init__(self, focal: str):
        self.focal = focal
        self.relations: list[dict] = []
        self.personnes: dict[str, dict] = {}
        self.nommes: dict[str, dict] = {}
        self._vus: set[tuple] = set()

    def lier(self, de: str, vers: str, type_: str, source: str, certitude: str, *, politiques=(), texte=None,
             fondement=None) -> None:
        if not de or not vers or de == vers:
            return
        cle = (de, vers, type_, tuple(politiques), texte)
        if cle in self._vus:
            return
        self._vus.add(cle)
        r = {"de": de, "vers": vers, "type": type_, "source": source, "certitude": certitude,
             "politiques": list(politiques)}
        if texte:
            r["texte"] = texte
        if fondement:
            r["fondement"] = fondement
        self.relations.append(r)

    def personne(self, p: dict, institution: str) -> None:
        if not p or not p.get("nom"):
            return
        pid = id_personne(p["nom"])
        self.personnes.setdefault(pid, {"nom": p["nom"], "fonctions": []})
        x = self.personnes[pid]
        f = {"fonction": p.get("fonction"), "acteur": institution, "source": p.get("source")}
        if f not in x["fonctions"]:
            x["fonctions"].append(f)
        if p.get("hatvp"):
            x["hatvp"] = p["hatvp"]
        self.lier(pid, institution, "preside", p.get("source") or "droit", "registre",
                  texte=p.get("fonction"))


def _certitude_exercice(g: str, pol: dict, a_la_carte: set[str]) -> str:
    """Un groupement qui déclare une compétence de la politique : le registre le dit (`registre`), sauf s'il déclare la
    compétence pivot sans l'exercer d'après la règle d'exercice du prototype, parce qu'il l'a confiée à un syndicat dont
    il est membre (`deduit`), ou si le registre ne permet pas de trancher (syndicat à la carte, emboîtés : `incertain`)."""
    carte = pol.get("carte") or {}
    if g in a_la_carte or any(g in paire for paire in carte.get("emboites") or []):
        return "incertain"
    # La règle d'exercice n'est appliquée qu'aux communes et aux intercommunalités (`exercent`) ; à l'échelle du
    # département, la carte ne dit que qui déclare la compétence pivot, ce que le registre publie tel quel.
    if "exercent" in carte and g in (carte.get("pivots") or []) and g not in carte["exercent"]:
        return "deduit"
    return "registre"


def construire(x: dict, reg: dict, *, a_la_carte: set[str] = frozenset(), subventions: dict | None = None,
               ta: str | None = None) -> dict:
    """Relations, personnes, acteurs nommés et circuits d'un territoire, d'après son fichier d'acteurs `x`
    ({territoire, politiques, acteurs, liens}). `a_la_carte` : groupements à la carte (« g:SIREN ») ;
    `subventions` : {acteur: {nombre, periode, dispositifs}} des projets aidés par l'État ; `ta` : l'identifiant du
    tribunal administratif, s'il est connu."""
    t = x["territoire"]
    liens = x.get("liens")
    focal = (liens or {}).get("soi", {}).get("acteur") or ("departement" if t["type"] == "departement" else None)
    r = _Reseau(focal)
    epci_fp = None

    if liens:
        for p in liens["soi"].get("personnes") or []:
            r.personne(p, focal)
        for c in liens.get("collectivites") or []:
            for p in c.get("personnes") or []:
                r.personne(p, c["acteur"])
            st = liens.get("sans_tutelle") or {}
            r.lier(c["acteur"], focal, "competences_propres", "droit", "droit", texte=st.get("texte"),
                   fondement=st.get("fondement"))
        for g in liens.get("groupements") or []:
            gid = g["acteur"]
            if g.get("fiscalite_propre") and not g.get("par"):
                epci_fp = gid
            if g.get("par"):
                for m in g["par"]:
                    r.lier(m, gid, "membre", g.get("source", "S342"), "registre")
            else:
                sieges = g.get("sieges")
                r.lier(focal, gid, "membre", g.get("source", "S342"), "registre",
                       texte=f"y désigne {sieges} délégué{'s' if sieges > 1 else ''}" if sieges else None)
            for p in g.get("personnes") or []:
                r.personne(p, gid)
        for e in liens.get("etat") or []:
            if e["acteur"] in CONTROLES:
                r.lier(e["acteur"], focal, CONTROLES[e["acteur"]], "droit", "droit", texte=e.get("texte"),
                       fondement=e.get("fondement"))
        if (rap := liens.get("rapport")) and epci_fp:
            r.lier(epci_fp, focal, "rend_compte", "droit", "droit", texte=rap.get("texte"),
                   fondement=rap.get("fondement"))
        if t["type"] == "epci":
            epci_fp = focal
    elif t["type"] == "departement":
        r.lier("region", focal, "competences_propres", "droit", "droit",
               texte="Aucune tutelle d'une collectivité sur une autre : la région exerce ses compétences propres sur "
                     "le territoire du département.",
               fondement="article 72 de la Constitution ; article L. 1111-3 du code général des collectivités "
                         "territoriales")

    for pol in x["politiques"]:
        pid, ch = pol["id"], pol["chaine"]
        for e in ch.get("competent") or []:
            a = e.get("acteur")
            if not a or a == focal:
                continue
            if a.startswith("g:"):
                r.lier(a, focal, "exerce_pour", e.get("source", "S342"), _certitude_exercice(a, pol, a_la_carte),
                       politiques=[pid], texte=e.get("texte"))
            elif e.get("source") == "droit":
                r.lier(a, focal, "exerce_pour", "droit", "droit", politiques=[pid], texte=e.get("texte"),
                       fondement=e.get("fondement"))
        if not liens:  # département : ses élus et ceux de la région, tirés des assemblées qui délibèrent
            for e in ch.get("decide") or []:
                for p in e.get("personnes") or [] if e.get("acteur") else []:
                    r.personne(p, e["acteur"])
        # Contrôle des structures qui exercent la politique : la loi vaut pour les communes et leurs groupements ;
        # pour la région et le département, les articles propres ne sont pas saisis.
        exercent = [a for a in (pol.get("carte") or {}).get("exercent") or [] if a.startswith(("g:", "c:"))]
        for e in ch.get("controle") or []:
            if e.get("acteur") in CONTROLES:
                for a in exercent:
                    r.lier(e["acteur"], a, CONTROLES[e["acteur"]], "droit", "droit", politiques=[pid],
                           fondement=e.get("fondement"))
        for e in ch.get("finance") or []:
            if e.get("source") == "S354" and e.get("acteur"):
                r.lier(e["acteur"], focal, "percoit", "S354", "registre", politiques=[pid], texte=e.get("texte"))
        for e in ch.get("met_en_oeuvre") or []:
            if e.get("source") == "S355" and e.get("reseau"):
                res = id_nomme("reseau", e["reseau"])
                r.nommes.setdefault(res, {"nom": e["reseau"], "nature": "Réseau de transport public",
                                          "aom": e.get("aom"), "source": "S355"})
                r.lier(res, focal, "present", "S355", "registre", politiques=[pid], texte=e.get("texte"))
                for tr in e.get("transporteurs") or []:
                    tid = id_nomme("transporteur", tr)
                    r.nommes.setdefault(tid, {"nom": tr, "nature": "Transporteur nommé dans les horaires",
                                              "source": "S355"})
                    r.lier(tid, res, "exploite", "S355", "declare", politiques=[pid],
                           texte="Nommé comme transporteur dans les horaires publiés ; le contrat n'est pas publié.")
            elif (e.get("acteur") or "").startswith(("s:", "u:")):
                r.lier(e["acteur"], focal, "present", e.get("source") or "S344", "registre", politiques=[pid])
            for a in e.get("acteurs") or []:
                if isinstance(a, str) and a.startswith(("s:", "u:")):
                    r.lier(a, focal, "present", e.get("source") or "S347", "registre", politiques=[pid])

    for a, s in sorted((subventions or {}).items()):
        if s.get("nombre"):
            texte = (f"{s['nombre']} projet{'s' if s['nombre'] > 1 else ''} aidé{'s' if s['nombre'] > 1 else ''} "
                     f"par l'État ({', '.join(s['dispositifs'])})" + (f", {s['periode']}" if s.get("periode") else ""))
            r.lier("prefecture", a, "subventionne", "S209", "registre", texte=texte + ".")

    reseau = {"focal": focal, "relations": r.relations, "personnes": r.personnes, "nommes": r.nommes,
              "circuits": circuits(x, reg, focal, epci_fp, ta, r)}
    return reseau


def _porteurs(pol: dict) -> list[str]:
    """La structure qui exerce une politique : d'après la carte de la compétence, ou la loi à défaut."""
    carte = pol.get("carte") or {}
    if carte.get("exercent"):
        return list(carte["exercent"])
    return [e["acteur"] for e in pol["chaine"].get("competent") or [] if e.get("acteur") and e.get("source") == "droit"][:1]


def circuits(x: dict, reg: dict, focal: str | None, epci_fp: str | None, ta: str | None, r: _Reseau) -> list[dict]:
    """Circuits de décision applicables au territoire, avec les acteurs qui tiennent chaque rôle."""
    t = x["territoire"]
    if t["type"] not in ECHELLES_CIRCUITS or not focal:
        return []
    pols = {p["id"]: p for p in x["politiques"]}
    communs = {"assemblee": [focal], "executif": [focal], "prefecture": ["prefecture"], "crc": ["crc"],
               "comptable": ["drfip"], "ppa": ["prefecture", "region", "departement"]}
    if ta:
        communs["ta"] = [ta]
    if epci_fp:
        communs["epci"] = [epci_fp]
        communs["communes"] = [epci_fp]
    transporteurs = [k for k in r.nommes if k.startswith("x:transporteur:")]
    sortie = []
    for c in reg["circuits"]:
        if t["type"] not in c["echelles"]:
            continue
        if c["id"] == "transfert" and not epci_fp:
            continue
        x_ = {"id": c["id"], "acteurs": dict(communs)}
        porteur = c.get("porteur")
        if porteur:
            cibles = (c.get("politiques") or []) if porteur == "auto" else [porteur]
            x_["porteurs"] = {p: _porteurs(pols[p]) for p in cibles if p in pols}
        if c["id"] == "delegation" and transporteurs:
            x_["operateurs"] = {"mobilite": transporteurs}
        sortie.append(x_)
    return sortie


def definitions(reg: dict) -> dict:
    """Ce qui vaut pour tous les territoires : familles, types, certitudes, profondeurs, rôles, circuits."""
    return {k: reg[k] for k in ("familles", "types", "certitudes", "profondeurs", "manques", "roles", "natures",
                                "circuits")}
