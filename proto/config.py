"""Paramètres du prototype. Tout ce qui change un résultat est ici ou dans les contrats, jamais en dur ailleurs."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Config:
    racine: Path = RACINE
    # Territoire pilote : les fiches sont produites pour ce département ; les comparaisons portent sur la France.
    departement_pilote: str = "21"
    # Millésime de la géographie cible (RG01) : toute valeur est rattachée aux communes de ce millésime.
    millesime_geo: int = 2026
    # Tranches de population du groupe de comparaison standard (RG18). Bornes inférieures incluses.
    tranches_population: tuple[int, ...] = (0, 200, 500, 2000, 3500, 10000, 50000)
    # Taille minimale d'un groupe de comparaison avant élargissement national (RG18) et masquage du repère (RG45).
    taille_min_groupe: int = 30
    # Seuils propres au service (RG16) et conseils de l'INSEE pour le recensement (RG41).
    denominateur_non_diffusion: int = 20
    denominateur_declassement: int = 100
    rp_confiance: int = 500
    rp_prudence: int = 200
    rp_complementaire_min_habitants: int = 2000
    # Points signalés : trois au plus de chaque famille (composant PointsSignales).
    max_points: int = 3
    # Détecteurs d'anomalies : seuils PROVISOIRES, à valider par T (seuils statistiques). Ils ne changent aucune valeur ni
    # aucun état ; ils décident seulement quand une explication est ajoutée.
    anomalie_ecarts_mad: float = 6.0  # valeur isolée au-delà de 6 écarts absolus médians de la médiane départementale
    anomalie_duree_max: int = 100  # capacité de désendettement au-delà d'un siècle
    anomalie_ecart_sources_pct: float = 5.0  # écart entre population de référence et recensement détaillé
    anomalie_rupture_pct: float = 30.0  # variation entre deux observations successives d'une série de population
    dossiers: dict = field(default_factory=dict)

    @property
    def donnees(self) -> Path:
        return Path(os.environ.get("PROTO_DONNEES", self.racine / "donnees"))

    @property
    def brutes(self) -> Path:
        return self.donnees / "brutes"

    @property
    def sorties(self) -> Path:
        return self.donnees / "sorties"

    @property
    def entrepot(self) -> Path:
        return self.donnees / "entrepot.duckdb"

    @property
    def verrou(self) -> Path:
        # Le verrou fige les adresses et empreintes réellement téléchargées (H1).
        return self.racine / "contrats" / "sources.lock.yaml"

    @property
    def contrats(self) -> Path:
        return self.racine / "contrats" / "sources.yaml"

    @property
    def indicateurs(self) -> Path:
        return self.racine / "registres" / "indicateurs_prototype.yaml"


CONFIG = Config()
