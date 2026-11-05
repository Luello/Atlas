"""Manifeste d'exécution et comparaison de deux exécutions (hypothèse H1).

Le manifeste liste l'empreinte SHA-256 de chaque fichier publié, une empreinte globale, l'empreinte du
verrou des sources et la durée de chaque étape. Deux exécutions sont reproductibles si leurs
empreintes globales sont égales.
"""

from __future__ import annotations

import hashlib
import json
import platform
from datetime import UTC, datetime
from pathlib import Path

import duckdb

from .acquisition import sha256
from .config import CONFIG
from .fichiers import ecrire_texte


def empreintes(dossier: Path) -> dict[str, str]:
    return {str(p.relative_to(dossier)): sha256(p) for p in sorted(dossier.rglob("*")) if p.is_file()}


def empreinte_verrou(chemin: Path) -> str | None:
    """Empreinte du contenu utile du verrou : adresses et empreintes des fichiers, sans la date d'acquisition."""
    if not chemin.exists():
        return None
    import yaml

    verrou = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
    utile = {sid: sorted((f["url"], f["sha256"]) for f in v.get("fichiers", [])) for sid, v in verrou.items()}
    return hashlib.sha256(json.dumps(utile, sort_keys=True).encode()).hexdigest()


def manifeste(durees: dict[str, float], bilan: dict, cfg=CONFIG) -> dict:
    site = cfg.sorties / "site"
    fichiers = empreintes(site) if site.exists() else {}
    globale = hashlib.sha256("".join(f"{k}:{v}\n" for k, v in fichiers.items()).encode()).hexdigest()
    m = {
        "execute_le": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "empreinte_globale": globale,
        "fichiers": len(fichiers),
        "octets": sum((site / k).stat().st_size for k in fichiers),
        "verrou": empreinte_verrou(cfg.verrou),
        "durees_secondes": {k: round(v, 2) for k, v in durees.items()},
        "environnement": {"python": platform.python_version(), "duckdb": duckdb.__version__,
                          "systeme": platform.platform()},
        "bilan_indicateurs": bilan,
        "empreintes": fichiers,
    }
    cfg.sorties.mkdir(parents=True, exist_ok=True)
    horodate = m["execute_le"].replace(":", "").replace("-", "")
    for nom in ("manifeste.json", f"manifeste-{horodate}.json"):
        ecrire_texte(cfg.sorties / nom, json.dumps(m, ensure_ascii=False, indent=1))
    return m


def comparer_executions(a: Path, b: Path) -> dict:
    ma, mb = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (a, b))
    differents = sorted(k for k in set(ma["empreintes"]) | set(mb["empreintes"])
                        if ma["empreintes"].get(k) != mb["empreintes"].get(k))
    return {
        "reproductible": ma["empreinte_globale"] == mb["empreinte_globale"],
        "meme_verrou": ma["verrou"] == mb["verrou"],
        "fichiers_differents": differents[:50],
        "nombre_differents": len(differents),
        "durees": {"a": ma["durees_secondes"], "b": mb["durees_secondes"]},
    }
