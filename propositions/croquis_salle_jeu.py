"""Croquis de la salle des cartes en lecture tactique, à discuter avec T (demande du 19 novembre au soir).

    python propositions/croquis_salle_jeu.py

écrit `propositions/croquis-salle-jeu.html` à partir du gabarit voisin. Toutes les valeurs, tous les noms et toutes les
dates de la scène sont lus dans les fichiers publiés (`donnees/sorties/site`) : fiche et acteurs de Dijon, compétences
de chaque commune de la Côte-d'Or, fond de carte, glossaire. La note qui l'accompagne :
`propositions/salle-des-cartes-lecture-tactique.md`.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from html import escape
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(ICI))

from croquis_carte_tactique import points  # noqa: E402

from proto.fichiers import ecrire_texte, lire_texte  # noqa: E402

SITE = RACINE / "donnees" / "sorties" / "site"
GABARIT = ICI / "croquis_salle_jeu.gabarit.html"
SORTIE = ICI / "croquis-salle-jeu.html"

COMMUNE = "21231"
EPCI = "242100410"
SUIVIS = ["21231", EPCI, "21425"]
POLITIQUE = "eau"
MARGE = 0.35  # voisines gardées autour de l'intercommunalité, en part de sa taille
CARTE = (84, 102, 796, 658)  # position et taille de la carte sur la scène
FICHE = (520, 200)  # point d'attache de la fiche
JAUGES = [  # mesure clé de chaque grand thème : proposition, à choisir avec T
    ("Population et âges", "D02"),
    ("Cohésion sociale et solidarités", "R02"),
    ("Économie, emploi et agriculture", "E03"),
    ("Logement et habitat", "L01V"),
    ("Services, santé et mobilités", "S01"),
    ("Environnement, foncier et énergie", "F01"),
    ("Institutions, finances et démocratie", "FI2"),
]
THEME_ACTIF = "Environnement, foncier et énergie"
POSITIONS = {
    "plus élevée": ("au-dessus de la moitié centrale des", "▲"),
    "plus faible": ("au-dessous de la moitié centrale des", "▼"),
    "proche": ("dans la moitié centrale des", "●"),
}
ROLES = [("competent", "Compétence"), ("decide", "Décision"), ("finance", "Financement"),
         ("met_en_oeuvre", "Sur le terrain"), ("controle", "Contrôle")]
COULEURS = ["#7fa7cf", "#d9a066", "#93b98a", "#c49bc4", "#e0c36a", "#8fc1bd", "#d48f8f", "#a9a3d6", "#b7b08a"]
AUTRES = "#ddd6c8"


def lire(chemin: str) -> dict | list:
    return json.loads(lire_texte(SITE / chemin))


def un(motif: str) -> dict:
    fichiers = sorted(SITE.glob(motif))
    if len(fichiers) != 1:
        raise SystemExit(f"{motif} : {len(fichiers)} fichiers")
    return json.loads(lire_texte(fichiers[0]))


def e(texte) -> str:
    return escape(str(texte), quote=True)


def avec_unite(ind: dict) -> str:
    u = ind.get("unite") or ""
    return f"{ind['valeur_texte']} %" if u == "%" else f"{ind['valeur_texte']} {u}".strip()


def position(ind: dict) -> tuple[str, str]:
    co = ind.get("comparaison") or {}
    return POSITIONS.get(co.get("position"), ("sans comparaison publiée avec les", "·"))


def bande(ind: dict) -> str:
    """Bande de la jauge : la moitié centrale du groupe en gris, la médiane en trait fin, la valeur en trait épais."""
    co = ind.get("comparaison")
    if not co or ind.get("valeur") is None:
        return '<svg viewBox="0 0 160 10"></svg>'
    v, q1, q3, med = ind["valeur"], co["q1"], co["q3"], co["mediane"]
    pad = (q3 - q1) * 0.6 or 1
    lo, hi = min(q1, v) - pad, max(q3, v) + pad

    def x(t):
        return round(160 * (t - lo) / (hi - lo), 1)

    return (f'<svg viewBox="0 0 160 10" preserveAspectRatio="none"><rect x="0" y="4" width="160" height="2" fill="#e6e0d4"/>'
            f'<rect x="{x(q1)}" y="2" width="{x(q3) - x(q1)}" height="6" fill="#c9c2b4"/>'
            f'<rect x="{x(med) - .5}" y="1" width="1" height="8" fill="#8a94a0"/>'
            f'<rect x="{x(v) - 1.5}" y="0" width="3" height="10" fill="#1d2733"/></svg>')


def nom_acteur(cle: str, locaux: dict, communs: dict) -> str:
    return (communs.get(cle) or locaux.get(cle) or {}).get("nom", cle)


def premier_avec_acteur(liste: list) -> dict | None:
    return next((x for x in liste or [] if x.get("acteur")), None)


def raccourcir(texte: str, n: int) -> str:
    return texte if len(texte) <= n else texte[: n - 1].rstrip() + "…"


def main() -> None:
    fiche = un(f"communes/{COMMUNE}-*.json")
    acteurs = un(f"acteurs/communes/{COMMUNE}-*.json")
    communs = lire("acteurs/commun.json")["acteurs"]
    locaux = acteurs["acteurs"]
    glossaire = {g["terme"]: g["definition"] for g in lire("glossaire.json")}
    ind = {i["id"]: i for i in fiche["indicateurs"]}
    sections = {s["id"]: s for s in fiche["etat_des_lieux"]}
    lignes = {ligne["source"]: ligne for ligne in sections["finances"]["lignes"] if ligne.get("source")}
    lignes_dette = [ligne for ligne in sections["finances"]["lignes"] if ligne.get("source") == "S151"]
    politique = next(p for p in acteurs["politiques"] if p["id"] == POLITIQUE)
    pivot = politique["pivot"]
    epci_fiche = un(f"intercommunalites/{EPCI}-*.json")
    groupement = next(g for g in acteurs["liens"]["groupements"] if g["acteur"] == f"g:{EPCI}")
    decide_epci = next(x for p in acteurs["politiques"] for x in p["chaine"].get("decide", [])
                       if x.get("acteur") == f"g:{EPCI}")
    conseillers = re.search(r"(\d+) conseillers", decide_epci["texte"]).group(1)
    v = {"NOM": fiche["nom"], "POPULATION": ind["D01"]["valeur_texte"], "EPCI_NOM": epci_fiche["nom"],
         "SIEGES": groupement["sieges"], "CONSEILLERS": conseillers, "POLITIQUE_TITRE": politique["titre"], "PIVOT": pivot}

    # 1. Bandeau de situation
    jauges = []
    for theme, cle in JAUGES:
        i = ind[cle]
        mot, signe = position(i)
        jauges.append(f'<div class="jauge{" on" if theme == THEME_ACTIF else ""}"><div class="t">{e(theme)}</div>'
                      f'<div class="v">{e(avec_unite(i))}</div>{bande(i)}'
                      f'<div class="pos">{signe} {e(mot.split(" de la moitié")[0])} · {e(i["libelle"])}</div></div>')
    v["BANDEAU"] = "".join(jauges)

    # 7. Qui porte la compétence, commune par commune
    porteurs: dict[str, str] = {}
    for f in SITE.glob("acteurs/communes/*.json"):
        a = json.loads(lire_texte(f))
        p = next((p for p in a["politiques"] if p["id"] == POLITIQUE), None)
        x = premier_avec_acteur(p["chaine"].get("competent") if p else [])
        porteurs[a["territoire"]["code"]] = x["acteur"] if x else ""
    soi = sum(1 for c, k in porteurs.items() if k == f"c:{c}")
    groupements = {k for k in porteurs.values() if k.startswith("g:")}
    confie = sum(1 for k in porteurs.values() if k.startswith("g:"))
    v["RESUME_DEPARTEMENT"] = e(
        f"En Côte-d'Or, {len(groupements)} groupements portent le {pivot} pour {confie} communes ; "
        f"{soi} communes le gardent elles-mêmes. Sur la carte, chaque commune prend la couleur de qui le porte.")

    fond = lire("cartes/fond.json")
    membres = [c for c in fond["communes"] if c.get("e") == EPCI]
    pts = [p for c in membres for p in points(c["d"])]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    mx, my = MARGE * (x1 - x0), MARGE * (y1 - y0)
    vx0, vx1, vy0, vy1 = x0 - mx, x1 + mx, y0 - my, y1 + my
    _, _, lw, lh = CARTE
    if (vx1 - vx0) / (vy1 - vy0) < lw / lh:  # élargir la vue au format de la carte
        d = (vy1 - vy0) * lw / lh - (vx1 - vx0)
        vx0, vx1 = vx0 - d / 2, vx1 + d / 2
    else:
        d = (vx1 - vx0) * lh / lw - (vy1 - vy0)
        vy0, vy1 = vy0 - d / 2, vy1 + d / 2
    vues = [c for c in fond["communes"] if any(vx0 <= a <= vx1 and vy0 <= b <= vy1 for a, b in points(c["d"]))]
    compte = Counter(porteurs.get(c["c"], "") for c in vues if porteurs.get(c["c"], "").startswith("g:"))
    rangs = [k for k, _ in compte.most_common(len(COULEURS))]
    couleur = {k: COULEURS[i] for i, k in enumerate(rangs)}

    def teinte(c):
        k = porteurs.get(c["c"], "")
        if k == f"c:{c['c']}":
            return "url(#soi)"
        return couleur.get(k, AUTRES) if k else "url(#inconnu)"

    chemins = "".join(f'<path class="c" d="{c["d"]}" fill="{teinte(c)}"><title>{e(c["n"])}</title></path>' for c in vues)
    ici = next(c for c in membres if c["c"] == COMMUNE)
    v["CARTE"] = (
        f'<svg viewBox="{vx0:.0f} {vy0:.0f} {vx1 - vx0:.0f} {vy1 - vy0:.0f}" preserveAspectRatio="xMidYMid slice">'
        '<defs><pattern id="soi" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<rect width="6" height="6" fill="#fff"/><rect width="2.4" height="6" fill="#1d2733" opacity=".55"/></pattern>'
        '<pattern id="inconnu" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
        '<rect width="6" height="6" fill="#f1ece2"/><rect width="1" height="6" fill="#8a94a0"/></pattern></defs>'
        f'{chemins}<path class="epci" d="{fond["contours_epci"][EPCI]}"/><path class="ici" d="{ici["d"]}"/></svg>')
    nb_soi = sum(1 for c in vues if porteurs.get(c["c"]) == f"c:{c['c']}")
    nb_autres = sum(n for k, n in compte.items() if k not in couleur)
    legende = [f'<div class="l"><i style="background:{couleur[k]}"></i><span>{e(nom_acteur(k, locaux, communs))}</span>'
               f'<em>{compte[k]}</em></div>' for k in rangs]
    if nb_autres:
        legende.append(f'<div class="l"><i style="background:{AUTRES}"></i><span>Autres groupements</span>'
                       f'<em>{nb_autres}</em></div>')
    if nb_soi:
        legende.append(f'<div class="l"><i style="background:repeating-linear-gradient(45deg,#1d2733aa 0 2px,#fff 2px 5px)">'
                       f'</i><span>La commune elle-même</span><em>{nb_soi}</em></div>')
    v["LEGENDE"] = "".join(legende) + ('<div class="l" style="color:#5f6b78">Nombre de communes de la vue · '
                                       'source BANATIC (S342)</div>')

    kx = lw / (vx1 - vx0)
    sx, sy = CARTE[0] + (float(ici["x"]) - vx0) * kx, CARTE[1] + (float(ici["y"]) - vy0) * kx
    v["ETIQUETTES"] = (
        f'<span class="etiquette" style="left:{sx:.0f}px;top:{sy:.0f}px">{e(fiche["nom"])}</span>'
        '<svg class="zone" style="left:0;top:0;pointer-events:none" width="1280" height="800">'
        f'<path d="M{sx + 26:.0f} {sy:.0f} L{FICHE[0]} {FICHE[1]}" stroke="#1d2733" stroke-width="1.4" '
        'stroke-dasharray="4 3" fill="none"/>'
        f'<circle cx="{sx + 26:.0f}" cy="{sy:.0f}" r="3.5" fill="#1d2733"/></svg>')

    # 3. Fiche d'acteur : ce qu'elle tient, ses moyens
    tient = []
    for p in acteurs["politiques"]:
        x = premier_avec_acteur(p["chaine"].get("competent"))
        if not x:
            continue
        if x["acteur"] == f"c:{COMMUNE}":
            tient.append(f'<span>{e(p["titre"])}</span><span class="soi">la commune</span>')
        else:
            tient.append(f'<span>{e(p["titre"])}</span><span>{e(nom_acteur(x["acteur"], locaux, communs))}</span>')
    v["TIENT"] = "".join(tient)

    def moyen(i, survol=False):
        mot, signe = position(i)
        return (f'<div class="moyen{" survol" if survol else ""}">'
                f'<span class="{"souligne" if survol else ""}">{e(i["libelle"])}</span><b>{e(avec_unite(i))}</b>'
                f'<span class="pos">{signe} {e(mot)} communes semblables · {e(i["periode"])}</span></div>')

    s353 = re.search(r"([\d  ]+ €) de fonctionnement et ([\d  ]+ €) d'équipement", lignes["S353"]["texte"])
    vm = lignes["S354"]["liste"][0]
    moyens = [moyen(ind["FI2"], True), moyen(ind["FI3"]),
              f'<div class="moyen"><span>Dette</span><b></b><span class="pos">{e(lignes_dette[-1]["texte"])}</span></div>',
              f'<div class="moyen"><span>Dépenses {e(lignes["S353"]["periode"])}</span>'
              f'<b>{e(s353.group(2).strip())} d\'équipement</b>'
              f'<span class="pos">{e(s353.group(1).strip())} de fonctionnement</span></div>',
              f'<div class="moyen"><span>Aides de l\'État à l\'investissement</span><b>{e(avec_unite(ind["FI5"]))}</b>'
              f'<span class="pos">{e(raccourcir(lignes["S209"]["texte"].split(". ")[0], 90))} · '
              f'{e(ind["FI5"]["periode"])}</span></div>',
              f'<div class="moyen"><span>{e(vm["nom"])}</span><b>{e(vm["detail"].split(" depuis")[0])}</b></div>']
    v["MOYENS"] = "".join(moyens)

    # 4. Infobulles : définition, calcul, position, repères, source ; puis le groupe de comparaison
    fi2 = ind["FI2"]
    co = fi2["comparaison"]
    v.update({
        "FI2_LIBELLE": e(fi2["libelle"]), "FI2_PERIODE": e(fi2["periode"]),
        "FI2_DEFINITION": e(glossaire[fi2["libelle"]]),
        "FI2_CALCUL": e(next(ligne["texte"] for ligne in lignes_dette if ligne["periode"] == fi2["periode"])),
        "FI2_VALEUR": e(avec_unite(fi2)), "FI2_POSITION": e(position(fi2)[0]),
        "FI2_REPERES": e(" ; ".join(f'{r["nom"]} {r["valeur_texte"]}' for r in fi2["references"][:2])),
        "FI2_SOURCE": e(f'{fi2["source"]["producteur"]} ({fi2["source"]["id"]})'),
        "GROUPE": e(co["groupe"]), "GROUPE_TAILLE": e(co["taille"]), "GROUPE_CHIFFRES": e(co["texte_equivalent"]),
    })

    # 8. La chaîne de la politique, rôle par rôle
    chaine = []
    for cle, mot in ROLES:
        x = (politique["chaine"].get(cle) or [None])[0]
        if not x:
            continue
        qui = nom_acteur(x["acteur"], locaux, communs) + " : " if x.get("acteur") else ""
        fond_txt = f'<div class="f">{e(x["fondement"])}</div>' if x.get("fondement") else ""
        chaine.append(f'<span class="r">{mot}</span><span>{e(raccourcir(qui + x["texte"], 170))}{fond_txt}</span>')
    v["CHAINE"] = "".join(chaine)

    # 5. Suivis
    suivis = []
    for code in SUIVIS:
        f = un(f"intercommunalites/{code}-*.json") if code == EPCI else un(f"communes/{code}-*.json")
        d01 = next(i for i in f["indicateurs"] if i["id"] == "D01")
        d02 = next(i for i in f["indicateurs"] if i["id"] == "D02")
        genre = "intercommunalité" if code == EPCI else "commune"
        suivis.append(f'<div class="suivi"><span class="p">⚑</span><span>{e(f["nom"])} <em>{genre}</em></span>'
                      f'<em>{e(d01["valeur_texte"])} hab. · {e(avec_unite(d02))}</em></div>')
    v["SUIVIS"] = "".join(suivis)

    # 6. Journal : les événements datés des fichiers publiés
    evts = []
    for it in lignes["S352"]["liste"][:3]:
        m = re.search(r"notifié le (\S+)", it["detail"])
        montant = it["detail"].split(" · ")[-1]
        nom = re.sub(r"^VILLE DE DIJON - ", "", it["nom"])
        evts.append((m.group(1) if m else "", f"Marché notifié : {nom} ({montant})"))
    president = decide_epci["personnes"][0]
    d = president["depuis"].split("-")
    evts.append((f"{d[2]}/{d[1]}/{d[0]}", f"{epci_fiche['nom']} : début du mandat de la présidence du conseil"))
    vmr = lignes["S354"]["liste"][1]
    quand = vmr["detail"].split("depuis le ")[-1].split(" · ")[0]
    evts.append((quand, f"{vmr['nom']} : {vmr['detail'].split(' depuis')[0]}"))
    for it in lignes["S209"]["liste"][:2]:
        an, genre, montant = it["detail"].split(" · ")
        evts.append((an, f"{genre} : {it['nom']} ({montant})"))
    v["JOURNAL"] = "".join(f'<span class="evt"><time>{e(t)}</time>{e(raccourcir(x, 80))}</span>' for t, x in evts)

    s = lire_texte(GABARIT)
    brut = {"BANDEAU", "CARTE", "ETIQUETTES", "LEGENDE", "TIENT", "MOYENS", "CHAINE", "SUIVIS", "JOURNAL",
            "RESUME_DEPARTEMENT"}
    for cle, val in v.items():
        s = s.replace(f"@@{cle}@@", str(val) if cle in brut or cle.startswith(("FI2_", "GROUPE")) else e(val))
    restes = re.findall(r"@@\w+@@", s)
    if restes:
        raise SystemExit(f"marques non remplacées : {sorted(set(restes))}")
    ecrire_texte(SORTIE, s)
    print(SORTIE.relative_to(RACINE), f"{len(vues)} communes dessinées, {len(groupements)} groupements,",
          f"{soi} communes seules, {len(s) // 1024} Ko")


if __name__ == "__main__":
    main()
