"""Moteur d'applicabilité des obligations (F-OBL-01, F-OBL-02, F-OBL-06) — brouillon du lot 17, non publié.

Règles appliquées :
RG08  pour un seuil réglementaire, la population exigée est celle que déclare l'obligation (population totale en
      vigueur par défaut) ; une autre population n'est jamais substituée en silence
RG17  sept états de donnée : seuls « valeur » et « zéro vrai » permettent de conclure
RG25  une obligation n'est concluante que si son texte a été vérifié (et publiable après double vérification)
RG26  trois résultats : s'applique, ne s'applique pas, à vérifier localement
RG28  mention « information indicative, seul le texte officiel fait foi » et lien vers Légifrance

Le moteur (`evaluer`, `obligations_applicables`, `fiche_obligation`) est pur : il ne lit ni n'écrit rien, et rend le
même résultat pour les mêmes entrées. Les deux fonctions qui touchent au disque (`charger_registre`,
`donnees_entrepot`) sont à part et ne servent qu'aux tests et au document de relecture. Aucune étape de la chaîne
de publication n'appelle ce module.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from .regles import ETATS

S_APPLIQUE = "s_applique"
NE_S_APPLIQUE_PAS = "ne_s_applique_pas"
A_VERIFIER = "a_verifier"
RESULTATS = (S_APPLIQUE, NE_S_APPLIQUE_PAS, A_VERIFIER)
LIBELLES = {
    S_APPLIQUE: "S'applique",
    NE_S_APPLIQUE_PAS: "Ne s'applique pas",
    A_VERIFIER: "À vérifier localement",
}
MENTION = "Information indicative : seul le texte officiel fait foi."
ETATS_CONCLUANTS = ("valeur", "zero")
OPERATEURS = {">=": "au moins", ">": "plus de"}

NOMS_CONCEPTS = {
    "population_totale": "population totale",
    "population_municipale": "population municipale",
    "sru_soumise": "commune soumise au dispositif SRU",
    "sru_exemptee": "commune exemptée du dispositif SRU",
}
RAISONS_ETAT = {
    "secret": "la donnée est couverte par le secret du producteur",
    "non_diffuse_maille": "la donnée n'est pas diffusée à cette échelle",
    "hors_couverture": "le territoire n'est pas couvert par la source",
    "pas_encore_disponible": "la donnée n'est pas encore disponible",
    "sans_objet": "la donnée est sans objet pour ce territoire",
}

CHEMIN_REGISTRE = Path(__file__).resolve().parent.parent / "propositions" / "obligations.yaml"


@dataclass(frozen=True)
class Donnee:
    """Une donnée d'un territoire, avec son état (RG17), son millésime et sa source."""

    concept: str
    valeur: float | str | None
    etat: str
    millesime: str | None = None
    source: str | None = None

    def __post_init__(self) -> None:
        if self.etat not in ETATS:
            raise ValueError(f"État de donnée inconnu : {self.etat}")


@dataclass(frozen=True)
class Justification:
    """Pourquoi ce résultat (F-OBL-02) : donnée, valeur, millésime, seuil, texte."""

    concept_exige: str
    donnee_utilisee: str | None
    valeur: float | str | None
    millesime: str | None
    source: str | None
    seuil: str | None
    reference: str
    article: str
    url: str
    verifie_le: str | None
    raisons: tuple[str, ...]
    mention: str = MENTION


@dataclass(frozen=True)
class Resultat:
    obligation: str
    intitule: str
    resultat: str
    justification: Justification

    @property
    def libelle(self) -> str:
        return LIBELLES[self.resultat]


@dataclass(frozen=True)
class Options:
    """Propositions de règle non validées : vides par défaut, le moteur n'en déduit rien sans elles."""

    minorants: Mapping[str, Sequence[str]] = field(default_factory=dict)
    millesimes_admis: Sequence[str] | None = None


def _nom(concept: str) -> str:
    return NOMS_CONCEPTS.get(concept, concept.replace("_", " "))


def _nombre(v: float | int) -> str:
    entier = int(v) if float(v).is_integer() else v
    return f"{entier:,}".replace(",", " ") if isinstance(entier, int) else str(entier).replace(".", ",")


def texte_seuil(condition: Mapping) -> str | None:
    if condition.get("type") != "seuil":
        return None
    return f"{OPERATEURS[condition['operateur']]} {_nombre(condition['seuil'])} habitants"


def _compare(valeur: float, operateur: str, seuil: float) -> bool:
    if operateur == ">=":
        return valeur >= seuil
    if operateur == ">":
        return valeur > seuil
    raise ValueError(f"Opérateur non prévu : {operateur}")


def _justif(ob: Mapping, raisons: list[str], d: Donnee | None = None, concept_exige: str = "") -> Justification:
    texte = ob.get("texte") or {}
    verif = ob.get("verification") or {}
    return Justification(
        concept_exige=_nom(concept_exige) if concept_exige else "",
        donnee_utilisee=_nom(d.concept) if d else None,
        valeur=d.valeur if d else None,
        millesime=d.millesime if d else None,
        source=d.source if d else None,
        seuil=texte_seuil(ob.get("condition") or {}),
        reference=texte.get("reference", ""),
        article=texte.get("article_seuil", ""),
        url=texte.get("url", ""),
        verifie_le=verif.get("verifie_le"),
        raisons=tuple(raisons),
    )


def _resultat(ob: Mapping, resultat: str, raisons: list[str], d: Donnee | None = None, concept: str = "") -> Resultat:
    assert resultat in RESULTATS
    return Resultat(ob["id"], ob["intitule"], resultat, _justif(ob, raisons, d, concept))


def _donnee_concluante(d: Donnee | None) -> str | None:
    """Raison pour laquelle la donnée ne permet pas de conclure, ou None si elle le permet."""
    if d is None:
        return "la donnée n'est pas disponible"
    if d.etat not in ETATS_CONCLUANTS:
        return RAISONS_ETAT[d.etat]
    if d.valeur is None:
        return "la donnée n'a pas de valeur"
    return None


def _evaluer_seuil(ob: Mapping, donnees: Mapping[str, Donnee], options: Options) -> Resultat:
    cond = ob["condition"]
    concept, operateur, seuil = cond["concept"], cond["operateur"], cond["seuil"]
    locale = cond.get("condition_locale")

    def conclure(d: Donnee, via_minorant: bool) -> Resultat | None:
        if options.millesimes_admis is not None and d.millesime not in options.millesimes_admis:
            return _resultat(ob, A_VERIFIER, [f"Le millésime {d.millesime} n'est pas celui qu'exige le texte."],
                             d, concept)
        franchi = _compare(float(d.valeur), operateur, float(seuil))
        if via_minorant and not franchi:
            return None  # un minorant sous le seuil ne permet pas de conclure
        raisons = []
        if via_minorant:
            raisons.append(f"La {_nom(concept)} n'est pas disponible ; la {_nom(d.concept)} "
                           f"({_nombre(float(d.valeur))}), qui lui est toujours inférieure ou égale, "
                           f"atteint déjà le seuil.")
        if not franchi:
            raisons.append(f"La {_nom(d.concept)} ({_nombre(float(d.valeur))}) n'atteint pas le seuil "
                           f"({texte_seuil(cond)}).")
            return _resultat(ob, NE_S_APPLIQUE_PAS, raisons, d, concept)
        if not via_minorant:
            raisons.append(f"La {_nom(d.concept)} ({_nombre(float(d.valeur))}) atteint le seuil "
                           f"({texte_seuil(cond)}).")
        if locale:
            raisons.append(locale.strip())
            return _resultat(ob, A_VERIFIER, raisons, d, concept)
        return _resultat(ob, S_APPLIQUE, raisons, d, concept)

    d = donnees.get(concept)
    manque = _donnee_concluante(d)
    if manque is None:
        return conclure(d, via_minorant=False)
    if operateur in (">=", ">"):
        for autre in options.minorants.get(concept, ()):
            m = donnees.get(autre)
            if _donnee_concluante(m) is None:
                r = conclure(m, via_minorant=True)
                if r is not None:
                    return r
    return _resultat(ob, A_VERIFIER, [f"Pour la {_nom(concept)}, {manque} : le seuil ne peut pas être comparé."],
                     d, concept)


def _vrai(d: Donnee, attendu: str) -> bool:
    v = d.valeur
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).strip() == str(attendu)


def _evaluer_indicateur(ob: Mapping, donnees: Mapping[str, Donnee]) -> Resultat:
    cond = ob["condition"]
    concept = cond["concept"]
    d = donnees.get(concept)
    manque = _donnee_concluante(d)
    if manque is not None:
        return _resultat(ob, A_VERIFIER, [f"Pour l'information « {_nom(concept)} », {manque}."], d, concept)
    if not _vrai(d, cond["vrai_si"]):
        return _resultat(ob, NE_S_APPLIQUE_PAS, ["La source ne range pas la commune parmi celles qui sont soumises."],
                         d, concept)
    exo = cond.get("exemption")
    if exo:
        e = donnees.get(exo["concept"])
        manque_e = _donnee_concluante(e)
        if manque_e is not None:
            return _resultat(ob, A_VERIFIER, [f"Pour l'information « {_nom(exo['concept'])} », {manque_e}."],
                             d, concept)
        if _vrai(e, exo["vrai_si"]):
            return _resultat(ob, NE_S_APPLIQUE_PAS, [exo["raison"].strip()], e, concept)
    return _resultat(ob, S_APPLIQUE, ["La source range la commune parmi celles qui sont soumises."], d, concept)


def evaluer(ob: Mapping, type_territoire: str, donnees: Mapping[str, Donnee],
            options: Options | None = None) -> Resultat | None:
    """Résultat d'une obligation pour un territoire, ou None si elle ne vise pas ce type de territoire."""
    options = options or Options()
    if type_territoire not in ob.get("territoires", ()):
        return None
    verif = ob.get("verification") or {}
    if verif.get("statut") != "texte_verifie":
        raison = (verif.get("raison") or "").strip()
        return _resultat(ob, A_VERIFIER, ["Le texte de cette obligation n'a pas encore été vérifié."
                                          + (f" {raison}" if raison else "")])
    cond = ob.get("condition") or {}
    genre = cond.get("type")
    if genre == "seuil":
        return _evaluer_seuil(ob, donnees, options)
    if genre == "indicateur":
        return _evaluer_indicateur(ob, donnees)
    if genre == "non_calculable":
        return _resultat(ob, A_VERIFIER, [cond["raison"].strip()])
    raise ValueError(f"Condition non prévue pour {ob.get('id')} : {genre}")


def obligations_applicables(registre: Iterable[Mapping], type_territoire: str, donnees: Mapping[str, Donnee],
                            options: Options | None = None) -> list[Resultat]:
    """F-OBL-01 : toutes les obligations du registre qui visent ce type de territoire, dans l'ordre du registre."""
    return [r for ob in registre if (r := evaluer(ob, type_territoire, donnees, options)) is not None]


def publiable(ob: Mapping) -> bool:
    """RG25 : base légale et seuil vérifiés, datés, et double vérification faite."""
    verif = ob.get("verification") or {}
    return (verif.get("statut") == "texte_verifie" and bool(verif.get("verifie_le"))
            and bool(verif.get("double_verification_le")))


def fiche_obligation(ob: Mapping, resultats: Iterable[Resultat]) -> dict:
    """F-OBL-06 : texte, seuil, périodicité et nombre de territoires par résultat (sans aucun classement)."""
    compte = Counter(r.resultat for r in resultats if r.obligation == ob["id"])
    texte = ob.get("texte") or {}
    return {
        "id": ob["id"],
        "intitule": ob["intitule"],
        "territoires": list(ob.get("territoires", ())),
        "reference": texte.get("reference", ""),
        "article": texte.get("article_seuil", ""),
        "url": texte.get("url", ""),
        "citation": (texte.get("citation") or "").strip(),
        "seuil": texte_seuil(ob.get("condition") or {}),
        "periodicite": (ob.get("periodicite") or "").strip(),
        "nombre": {LIBELLES[k]: compte.get(k, 0) for k in RESULTATS},
        "publiable": publiable(ob),
        "mention": MENTION,
    }


# --- Lecture (hors du moteur pur) ----------------------------------------------------------------------------


def charger_registre(chemin: str | Path = CHEMIN_REGISTRE) -> dict:
    import yaml

    from .fichiers import lire_texte

    return yaml.safe_load(lire_texte(chemin))


def options_proposees(registre: Mapping) -> Options:
    """Les propositions non validées du registre, pour montrer à T ce qu'elles changeraient."""
    p = registre.get("propositions_non_validees") or {}
    return Options(minorants=p.get("minorants") or {},
                   millesimes_admis=(p.get("millesimes_population") or {}).get("admis"))


def donnees_entrepot(con, type_territoire: str, code: str) -> dict[str, Donnee]:
    """Données d'un territoire lues dans l'entrepôt (connexion ouverte en lecture seule par l'appelant).

    La population totale n'est pas dans l'entrepôt : elle n'est jamais remplacée ici par une autre population.
    """
    donnees: dict[str, Donnee] = {}
    ligne = con.execute("SELECT valeur, etat, periode, source FROM valeurs WHERE indicateur = 'D01' "
                        "AND type = ? AND code = ?", [type_territoire, code]).fetchone()
    if ligne:
        donnees["population_municipale"] = Donnee("population_municipale", ligne[0], ligne[1], ligne[2], ligne[3])
    if type_territoire == "commune":
        sru = con.execute('SELECT "Commune_sru_au_01_01_2026", "Commune_exemptee_2026_2028" FROM brut_S075 '
                          "WHERE Code_INSEE_commune = ?", [code]).fetchone()
        if sru:
            donnees["sru_soumise"] = Donnee("sru_soumise", sru[0], "valeur", "2026", "S075")
            donnees["sru_exemptee"] = Donnee("sru_exemptee", sru[1], "valeur", "2026-2028", "S075")
    return donnees
