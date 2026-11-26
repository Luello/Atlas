"""Qui tient la compétence, commune par commune : la carte du mode « qui tient la compétence » (demande de T du
20 novembre ; piste 7 de `propositions/salle-des-cartes-lecture-tactique.md`).

Lue dans les chaînes d'acteurs des communes (`politiques.py`), elles-mêmes tirées du registre des groupements (BANATIC,
S342), et de la loi quand aucun groupement ne déclare la compétence. Pour chaque politique publique du registre
`contenus/politiques.yaml` et chaque commune du département : la ou les structures qui exercent la compétence pivot.

Couleurs : chaque structure reçoit l'une de quatre teintes, de sorte que deux structures voisines n'aient jamais la
même ; au-delà de quatre, la teinte se double d'une hachure. Une couleur ne dit rien d'autre que « une autre
structure » : ni rang ni jugement (RG20). Les noms sont posés sur la carte et dans la légende : la couleur n'est jamais
seule à dire qui.

Publication : `cartes/competences.json`, demandé quand le visiteur ouvre ce mode.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

TEINTES = 4  # teintes du site (`--salle-porteur-0` à `--salle-porteur-3`) ; au-delà, la même teinte hachurée
COMMUNE = 0  # la commune elle-même : hachure propre, sans teinte

METHODE = [
    "D'après le registre des groupements (BANATIC) ; d'après la loi quand aucun groupement ne déclare la compétence.",
    "Une intercommunalité qui déclare la compétence et qui est membre d'un syndicat qui la déclare aussi la lui a "
    "confiée : la carte montre le syndicat, qui l'exerce pour ses communes. Règle du prototype, à valider.",
    "Deux syndicats emboîtés, ou un syndicat à la carte : le registre ne dit pas qui fait quoi (l'un peut produire, "
    "l'autre distribuer) ; les deux structures restent montrées.",
    "Plusieurs structures sur une même commune : teinte grise, plus soutenue avec leur nombre. Le registre dit qu'elles "
    "couvrent toutes la commune, souvent par l'intercommunalité qui en est membre, pas laquelle y agit.",
    "Les couleurs distinguent des structures voisines et ne disent rien d'autre.",
]


def colorier(voisins: dict[int, set[int]], poids: dict[int, int]) -> dict[int, int]:
    """Coloration déterministe (DSatur) : le sommet le plus contraint d'abord ; parmi les couleurs libres, une teinte
    pleine avant une teinte hachurée, puis celle que portent le moins les voisins des voisins, puis la plus petite.
    Deux sommets voisins n'ont jamais la même couleur."""
    ordre = sorted(voisins, key=lambda s: (-poids.get(s, 0), s))
    rang = {s: i for i, s in enumerate(ordre)}
    couleur: dict[int, int] = {}
    while len(couleur) < len(ordre):
        s = max((x for x in ordre if x not in couleur),
                key=lambda x: (len({couleur[v] for v in voisins[x] if v in couleur}), len(voisins[x]), -rang[x]))
        prises = {couleur[v] for v in voisins[s] if v in couleur}
        loin = Counter(couleur[w] for v in voisins[s] for w in voisins[v] if w != s and w in couleur)
        libres = [k for k in range(len(ordre) + 1) if k not in prises]
        couleur[s] = min(libres, key=lambda k: (k >= TEINTES, loin[k], k))
    return couleur


def construire(territoires: dict, commun: dict, reg: dict, voisins: dict[str, set[str]]) -> dict:
    """La carte de chaque politique : pour chaque commune, l'indice de la structure qui exerce la compétence (une
    liste s'il y en a plusieurs, rien si aucune n'est connue)."""
    communes = sorted(code for type_, code in territoires if type_ == "commune")
    porteurs: list[dict] = [{"id": "commune", "nom": "La commune elle-même", "nature": "Commune"}]
    rang: dict[str, int] = {}

    def porteur(ident: str, locaux: dict) -> int:
        if ident.startswith("c:"):
            return COMMUNE
        if ident not in rang:
            a = commun.get(ident) or locaux[ident]
            p = {"id": ident, "nom": a["nom"], "nature": a["nature"]}
            if a.get("page"):
                p["page"] = a["page"]
            if a.get("a_la_carte"):
                p["a_la_carte"] = True
            rang[ident] = len(porteurs)
            porteurs.append(p)
        return rang[ident]

    sortie = []
    for ident, pol in reg["politiques"].items():
        par_commune: list = []
        loi: list[int] = []
        incertaines: list[int] = []
        transferts: set[tuple[int, int]] = set()
        emboites: set[tuple[int, int]] = set()
        fondements: dict[int, str] = {}
        for i, code in enumerate(communes):
            x = territoires[("commune", code)]
            p = next((p for p in x["politiques"] if p["id"] == ident), None)
            carte = p["carte"] if p else {}
            ici = list(dict.fromkeys(porteur(a, x["acteurs"]) for a in carte.get("exercent", [])))
            par_commune.append(ici[0] if len(ici) == 1 else (ici or None))
            if ici and set(carte.get("exercent", [])) <= set(carte.get("loi", [])):
                loi.append(i)
            if carte.get("incertain"):
                incertaines.append(i)
            for a, b in carte.get("transferts", []):
                transferts.add((porteur(a, x["acteurs"]), porteur(b, x["acteurs"])))
            for a, b in carte.get("emboites", []):
                emboites.add((porteur(a, x["acteurs"]), porteur(b, x["acteurs"])))
            for e in p["chaine"]["competent"] if p else []:
                if e.get("source") == "droit" and e.get("acteur") in carte.get("loi", []) and e.get("fondement"):
                    fondements.setdefault(porteur(e["acteur"], x["acteurs"]), e["fondement"])
        # Voisinage des structures : deux structures sont voisines si deux de leurs communes se touchent. Seules
        # comptent les communes qu'une structure tient seule : une commune partagée n'en prend pas la couleur (elle est
        # teintée selon le nombre de structures, et chacune se souligne depuis la légende).
        seule = {communes[i]: v for i, v in enumerate(par_commune) if isinstance(v, int) and v != COMMUNE}
        graphe: dict[int, set[int]] = defaultdict(set)
        poids: Counter = Counter(seule.values())
        for code, k in seule.items():
            graphe[k] |= {seule[v] for v in voisins.get(code, ()) if v in seule and seule[v] != k}
        for v in par_commune:  # une structure qui ne tient aucune commune seule garde une couleur
            for k in v if isinstance(v, list) else []:
                if k != COMMUNE:
                    poids.setdefault(k, 0)
        couleurs = colorier({k: graphe[k] for k in poids}, poids)
        x = {"id": ident, "titre": pol["titre"], "pivot": pol["pivot_court"], "par_commune": par_commune,
             "couleurs": {str(k): v for k, v in sorted(couleurs.items())}}
        if loi:
            x["loi"] = loi
        if fondements:
            x["fondements"] = {str(k): v for k, v in sorted(fondements.items())}
        if transferts:
            x["transferts"] = sorted([a, b] for a, b in transferts)
        if emboites:
            x["emboites"] = sorted([a, b] for a, b in emboites)
        if incertaines:
            x["incertaines"] = incertaines
        sortie.append(x)
    return {"communes": communes, "porteurs": porteurs, "politiques": sortie, "teintes": TEINTES,
            "source": "S342", "methode": METHODE}


def publier(con, sortie: Path, ecrire, territoires: dict, commun: dict, reg: dict) -> dict:
    """`cartes/competences.json` ; les voisinages viennent de la table des communes voisines."""
    voisins: dict[str, set[str]] = defaultdict(set)
    if con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name = 'ref_voisins'").fetchone()[0]:
        for code, v in con.execute("SELECT code, voisin FROM ref_voisins").fetchall():
            voisins[code].add(v)
            voisins[v].add(code)
    x = construire(territoires, commun, reg, voisins)
    ecrire(sortie / "cartes" / "competences.json", x)
    return x
