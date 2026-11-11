"""Cohérence des registres et des contrats (exécuté par l'intégration continue).

Vérifie : identifiants uniques ; références croisées (fonction -> module et règles, hypothèse -> modules,
indicateur -> source sous contrat) ; phrases de lecture sans date écrite en dur ; champs obligatoires
des indicateurs du prototype. Sort avec le code 1 et la liste des écarts si un contrôle échoue.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
REG = RACINE / "registres"


def elements(nom: str) -> list[dict]:
    return yaml.safe_load((REG / f"{nom}.yaml").read_text(encoding="utf-8"))["elements"]


def main() -> int:
    ecarts: list[str] = []
    registres = {n: elements(n) for n in ("fonctions", "regles", "decisions", "hypotheses", "exigences", "modules")}
    ids = {}
    for nom, liste in registres.items():
        vus = [e["id"] for e in liste]
        doublons = sorted({i for i in vus if vus.count(i) > 1})
        if doublons:
            ecarts.append(f"{nom} : identifiants en double {doublons}")
        ids[nom] = set(vus)

    for f in registres["fonctions"]:
        if f.get("module") and f["module"] not in ids["modules"]:
            ecarts.append(f"{f['id']} : module inconnu {f['module']}")
        for rg in str(f.get("regles") or "").split():
            if rg not in ids["regles"]:
                ecarts.append(f"{f['id']} : règle inconnue {rg}")
    for h in registres["hypotheses"]:
        for m in str(h.get("modules") or "").split():
            if m not in ids["modules"] and m != "Tous":
                ecarts.append(f"{h['id']} : module inconnu {m}")

    contrats = yaml.safe_load((RACINE / "contrats" / "sources.yaml").read_text(encoding="utf-8"))
    sources = {s["id"] for s in contrats["sources"]}
    indicateurs = yaml.safe_load((REG / "indicateurs_prototype.yaml").read_text(encoding="utf-8"))["indicateurs"]
    obligatoires = {"id", "theme", "libelle", "unite", "calcul", "source", "agregation", "comparable", "sens",
                    "fiabilite_base", "decimales", "phrase"}
    vus = [i["id"] for i in indicateurs]
    if len(vus) != len(set(vus)):
        ecarts.append("indicateurs du prototype : identifiants en double")
    for i in indicateurs:
        manque = obligatoires - set(i)
        if manque:
            ecarts.append(f"{i['id']} : champs manquants {sorted(manque)}")
        if i.get("source") not in sources:
            ecarts.append(f"{i['id']} : source sans contrat {i.get('source')}")
        if i.get("fiabilite_base") not in ("A", "B", "C"):
            ecarts.append(f"{i['id']} : fiabilité de base invalide")
        if re.search(r"depuis (19|20)\d\d", i.get("phrase", "") + " " + i.get("libelle", "")):
            ecarts.append(f"{i['id']} : date écrite en dur ; utiliser {{debut}} ou {{periode_texte}}")

    # Le prototype est un sous-ensemble du registre V1 : mêmes thèmes (L01S et L01V déclinent L01, D03N et D03M
    # déclinent D03).
    v1 = yaml.safe_load((REG / "indicateurs_v1.yaml").read_text(encoding="utf-8"))["indicateurs"]
    themes_v1 = {i["id"]: i["theme"] for i in v1}
    for i in indicateurs:
        ref = themes_v1.get(i["id"]) or themes_v1.get(i["id"].rstrip("SVNMI"))
        if ref is None:
            ecarts.append(f"{i['id']} : absent du registre V1")
        elif ref != i.get("theme"):
            ecarts.append(f"{i['id']} : thème « {i.get('theme')} » au lieu de « {ref} » (registre V1)")

    total = sum(len(v) for v in registres.values()) + len(indicateurs)
    if ecarts:
        print(f"Registres : {len(ecarts)} écart(s)")
        print("\n".join(f"  - {e}" for e in ecarts))
        return 1
    print(f"Registres cohérents : {total} éléments, {len(sources)} sources sous contrat.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
