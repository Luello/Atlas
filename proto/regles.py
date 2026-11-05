"""Règles de gestion appliquées à chaque valeur : états de donnée et fiabilité.

RG16  seuils propres au service sur le dénominateur (non-diffusion sous 20, déclassement sous 100)
RG17  sept états de donnée, jamais de case vide ni de zéro à la place d'un secret
RG22  niveaux de fiabilité A, B, C, affichés en trois mots
RG41  recensement : A dès 500, B de 200 à 499, C sous 200 ; exploitation complémentaire masquée
      sous 2 000 habitants (conseils d'utilisation de l'INSEE)
RG42  secret des producteurs repris tel quel, jamais recalculé

Les fonctions de ce module sont pures : elles ne lisent aucun fichier et se testent seules.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .config import CONFIG

ETATS = (
    "valeur",
    "zero",
    "secret",
    "non_diffuse_maille",
    "hors_couverture",
    "pas_encore_disponible",
    "sans_objet",
)
NIVEAUX = ("A", "B", "C")
MOTS_FIABILITE = {"A": "Fiable", "B": "À interpréter avec prudence", "C": "Indicatif"}
PHRASES_ETAT = {
    "zero": "Aucun cas recensé.",
    "secret": "Non diffusé pour protéger la vie privée : trop peu de ménages ou de logements.",
    "non_diffuse_maille": "Trop peu de cas pour publier une valeur sûre à cette échelle.",
    "hors_couverture": "Cette source ne couvre pas ce territoire.",
    "pas_encore_disponible": "Pas encore disponible.",
    "sans_objet": "Sans objet pour ce territoire.",
}


@dataclass
class Evaluation:
    etat: str
    fiabilite: str | None
    raisons: list[str] = field(default_factory=list)

    @property
    def diffusable(self) -> bool:
        return self.etat in ("valeur", "zero")


def degrader(niveau: str, crans: int = 1) -> str:
    return NIVEAUX[min(NIVEAUX.index(niveau) + crans, len(NIVEAUX) - 1)]


def pire(*niveaux: str) -> str:
    return max(niveaux, key=NIVEAUX.index)


def fiabilite_recensement(effectif: float | None, cfg=CONFIG) -> str | None:
    """RG41 : niveau imposé par l'effectif sur lequel repose une valeur du recensement."""
    if effectif is None:
        return None
    if effectif >= cfg.rp_confiance:
        return "A"
    if effectif >= cfg.rp_prudence:
        return "B"
    return "C"


def evaluer(
    valeur: float | None,
    *,
    fiabilite_base: str = "A",
    denominateur: float | None = None,
    effectif_rp: float | None = None,
    exploitation: str | None = None,
    population: float | None = None,
    secret_source: bool = False,
    disponible: bool = True,
    raison_indisponible: str | None = None,
    sans_objet: bool = False,
    cfg=CONFIG,
) -> Evaluation:
    if not disponible:
        return Evaluation("pas_encore_disponible", None, [raison_indisponible or "source non encore intégrée"])
    if sans_objet:
        return Evaluation("sans_objet", None, [])
    if secret_source:
        return Evaluation("secret", None, ["Le producteur ne publie pas cette valeur (secret statistique ou fiscal)."])
    if exploitation == "complementaire" and population is not None and population < cfg.rp_complementaire_min_habitants:
        return Evaluation(
            "non_diffuse_maille", None,
            [f"L'INSEE ne publie pas ce chiffre pour les territoires de moins de "
             f"{cfg.rp_complementaire_min_habitants:,} habitants.".replace(",", "\u202f")],
        )
    if denominateur is not None and denominateur < cfg.denominateur_non_diffusion:
        return Evaluation("non_diffuse_maille", None,
                          [f"Moins de {cfg.denominateur_non_diffusion} cas : la valeur n'est pas publiée."])
    if valeur is None:
        return Evaluation("hors_couverture", None, ["Ce territoire n'apparaît pas dans le fichier du producteur."])

    niveau = fiabilite_base
    raisons: list[str] = []
    if denominateur is not None and denominateur < cfg.denominateur_declassement:
        niveau = degrader(niveau)
        raisons.append(f"Moins de {cfg.denominateur_declassement} cas : "
                       "la valeur peut varier fortement d'une année à l'autre.")
    rp = fiabilite_recensement(effectif_rp, cfg)
    if rp is not None and rp != "A":
        niveau = pire(niveau, rp)
        seuil = cfg.rp_prudence if rp == "C" else cfg.rp_confiance
        raisons.append(f"Moins de {seuil} personnes ou logements recensés : la valeur repose sur un petit effectif.")
    return Evaluation("zero" if valeur == 0 else "valeur", niveau, raisons)
