"""Synthèses par enjeu : quelques indicateurs de thèmes différents, lus ensemble pour une même question.

Chaque ligne est une phrase par modèle (RG30) qui situe la valeur dans son groupe de communes semblables, sans note ni
classement (RG20). Une valeur absente ou non comparée est dite absente, jamais remplacée. Modèles provisoires, rédigés
le 13 novembre 2026, à valider par T.
"""

from __future__ import annotations

# (identifiant, titre, question, indicateurs)
ENJEUX = [
    ("vieillissement", "Vieillissement et accès aux soins",
     "La population âgée peut-elle être soignée et accompagnée près de chez elle ?", ["D04", "D05", "D07", "S01"]),
    ("precarite_energetique", "Précarité énergétique",
     "Des logements énergivores occupés par des ménages modestes ?", ["L06", "R01", "R02", "NR1"]),
    ("fragilites_sociales", "Fragilités sociales",
     "Où se concentrent les situations de pauvreté et d'isolement ?", ["R02", "R05", "D08", "ED2"]),
    ("attractivite", "Attractivité résidentielle",
     "Le territoire attire-t-il de nouveaux habitants, et peut-il les loger ?", ["D03M", "L03", "L05", "L02"]),
    ("mobilite", "Dépendance à la voiture",
     "Peut-on vivre et travailler ici sans voiture ?", ["M01", "M02", "E06", "Q01"]),
]

POSITIONS = {
    "plus élevée": "au-dessus de la moitié centrale des communes semblables",
    "plus faible": "au-dessous de la moitié centrale des communes semblables",
    "proche": "dans la moitié centrale des communes semblables",
}


def _ligne(b: dict) -> dict:
    """Une phrase par indicateur : valeur, unité et position dans le groupe, ou l'état quand il n'y a pas de valeur."""
    if b["etat"] not in ("valeur", "zero"):
        return {"id": b["id"], "theme": b["theme_slug"], "ecart": False, "compare": False, "connue": False,
                "texte": f"{b['libelle']} : pas de valeur publiée pour ce territoire."}
    comp = b.get("comparaison")
    unite = f" {b['unite']}" if b["unite"] and b["unite"] != "%" else (" %" if b["unite"] == "%" else "")
    texte = f"{b['libelle']} : {b['valeur_texte']}{unite}"
    position = comp.get("position") if comp else None
    if position in POSITIONS:
        texte += f", {POSITIONS[position]}"
    return {"id": b["id"], "theme": b["theme_slug"], "ecart": position in ("plus élevée", "plus faible"),
            "compare": position in POSITIONS, "connue": True, "texte": texte + "."}


def enjeux(blocs: list[dict]) -> list[dict]:
    par_id = {b["id"]: b for b in blocs}
    sortie = []
    for ident, titre, question, ids in ENJEUX:
        lignes = [_ligne(par_id[i]) for i in ids if i in par_id]
        if sum(x["connue"] for x in lignes) < 2:  # un seul repère ne fait pas une synthèse
            continue
        comparees = sum(x["compare"] for x in lignes)
        ecarts = sum(x["ecart"] for x in lignes)
        if not comparees:
            bilan = "Ces valeurs ne sont pas comparées à des territoires semblables à cette échelle."
        elif ecarts:
            bilan = (f"{ecarts} repère{'s' if ecarts > 1 else ''} sur {comparees} s'écarte{'nt' if ecarts > 1 else ''} "
                     "des communes semblables.")
        else:
            bilan = f"Les {comparees} repères comparés sont dans la moitié centrale des communes semblables."
        sortie.append({"id": ident, "titre": titre, "question": question, "lignes": lignes, "bilan": bilan})
    return sortie
