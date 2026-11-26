"""Questions de chaque grand thème de la carte d'accueil (demande de T du 19 novembre 2026).

Registre `contenus/sous-themes.yaml`, proposition à valider par T : chaque grand thème est découpé en trois ou quatre
questions, et chaque question décide de la couche de la carte, des lieux posés (rangés par rôle), des zones du plan,
des constats de « L'essentiel » et de la politique publique dont la chaîne d'acteurs est lue.

Publication : `cartes/questions.json`, le registre tel quel, sans les couches, séries, types ou zones absents des
fichiers publiés (une source non chargée ne laisse pas une question pointer vers rien). Les constats sont composés par
le site à partir des valeurs publiées (modèles de phrases, RG30). Le registre donne aussi la mesure clé de chaque grand
thème (`jauges`), montrée dans le bandeau de situation au-dessus de la carte (demande de T du 19 novembre au soir).
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from .config import CONFIG
from .fichiers import lire_texte

TRANCHES_ORDRE = ["00", "01", "02", "03", "11", "12", "21", "22", "31", "32", "41", "42", "51", "52", "53"]


def registre(chemin: Path | None = None) -> dict:
    return yaml.safe_load(lire_texte(chemin or CONFIG.racine / "contenus" / "sous-themes.yaml"))


def references(reg: dict) -> dict[str, set]:
    """Tout ce que le registre nomme : couches, séries, types d'organismes, natures de zones, politiques, thèmes
    d'employeurs, tranches."""
    r = {k: set() for k in ("couches", "series", "organismes", "zones", "politiques", "themes_employeurs", "tranches")}
    r["couches"] |= set(reg.get("lectures", {}))
    acteurs = reg.get("acteurs", {})
    r["organismes"] |= set(acteurs.get("ignores", []))
    for types in acteurs.get("cles", {}).values():
        r["organismes"] |= set(types)
    r["tranches"] |= set(reg.get("seuils_carte", {}).values())
    for dim, questions in reg["themes"].items():
        for q in questions:
            r["couches"] |= set(q["couches"])
            r["series"] |= set(q.get("series", []))
            r["politiques"] |= set(q.get("politiques", []))
            for g in q.get("lieux", []):
                r["organismes"] |= set(g.get("organismes", []))
                r["zones"] |= set(g.get("zones", []))
                e = g.get("employeurs")
                if e is not None:
                    r["themes_employeurs"].add(e.get("theme", dim))
                    r["tranches"] |= {e[k] for k in ("tranche_min", "tranche_max") if k in e}
    return r


def publier(sortie: Path, ecrire, reg: dict | None = None) -> dict:
    """`cartes/questions.json` : les questions de chaque thème, réduites à ce qui est publié."""
    reg = reg or registre()
    cartes = sortie / "cartes"
    couches = {p.stem for p in (cartes / "couches").glob("*.json")}
    series = {p.stem for p in (sortie / "series").glob("*.json")}
    plan = cartes / "plan.json"
    natures = set(json.loads(lire_texte(plan))["natures"]) if plan.exists() else set()
    employeurs = {p.stem for p in (cartes / "employeurs").glob("*.json")}
    themes = {}
    for dim, questions in reg["themes"].items():
        sortie_dim = []
        for q in questions:
            lieux = []
            for g in q.get("lieux", []):
                g = dict(g)
                if "zones" in g:
                    g["zones"] = [z for z in g["zones"] if z in natures]
                    if not g["zones"]:
                        del g["zones"]
                e = g.get("employeurs")
                if e is not None:
                    e = {"theme": dim} | e
                    if e["theme"] in employeurs:
                        g["employeurs"] = e
                    else:
                        del g["employeurs"]
                if any(k in g for k in ("organismes", "employeurs", "zones", "gares", "monuments")):
                    lieux.append(g)
            sortie_dim.append({**{k: v for k, v in q.items() if k not in ("couches", "series", "lieux")},
                               "couches": [c for c in q["couches"] if c in couches],
                               "series": [s for s in q.get("series", []) if s in series],
                               "lieux": lieux})
        themes[dim] = sortie_dim
    x = {"seuils_carte": {k: int(v) for k, v in reg["seuils_carte"].items()},
         "lectures": {k: v for k, v in reg["lectures"].items() if k in couches}, "themes": themes,
         "jauges": dict(reg.get("jauges", {})), "acteurs": reg.get("acteurs", {})}
    ecrire(cartes / "questions.json", x)
    return x
