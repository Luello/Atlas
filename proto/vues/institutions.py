"""Vues détaillées : finances locales, contexte territorial."""

from __future__ import annotations

import json

from ..acquisition import contrat
from ..chargement import _colonne, colonnes, existe, filtre_ofgl
from ..config import CONFIG
from ..entrepot import q
from ..fichiers import lire_texte
from ..formats import formater
from .base import (
    Portee,
    Territoire,
    _a_colonnes,
    _par_commune,
    _vers_communes,
    additionner,
    courbe,
    empilees,
    grille,
    vue_absente,
)

AGREGATS = [
    ("depenses_fonctionnement", "Dépenses de fonctionnement"),
    ("recettes_fonctionnement", "Recettes de fonctionnement"),
    ("epargne_brute", "Épargne brute"),
]


# ------------------------------------------------------------------------- finances


def vues_finances(con, p: Portee) -> dict:
    sortie: dict = {}
    communes = comptes_communes(con, p)
    propres = {niveau: lire_comptes(con, sid, champ) for niveau, (sid, champ) in COMPTES.items()}
    if communes is not None or any(x is not None for x in propres.values()):
        for t in p.tous:
            vues = vues_comptes(t, p, communes, propres)
            if vues:
                sortie.setdefault(t.cle, []).extend(vues)
    for cle, vues in vues_taux(con, p).items():
        sortie.setdefault(cle, []).extend(vues)
    if _a_colonnes(con, "brut_S209", "code_2026", "subvention", "dispositif", "intitule"):
        rows = con.execute(
            """SELECT code_2026, exercice, dispositif, trim(intitule),
                                     TRY_CAST(replace(subvention, ',', '.') AS DOUBLE),
                                     TRY_CAST(replace(cout_ht, ',', '.') AS DOUBLE)
                              FROM brut_S209 WHERE left(code_2026, 2) = ?
                              ORDER BY exercice DESC, 5 DESC, 4""",
            [p.departement.code],
        ).fetchall()
        for t in p.tous:
            codes = set(p.communes_de(t))
            lignes = [r for r in rows if r[0] in codes and r[4] is not None]
            if not lignes:
                sortie.setdefault(t.cle, []).append(
                    vue_absente(
                        "subventions",
                        "Subventions d'investissement de l'État",
                        "zero",
                        "Aucune subvention DETR, DSIL, DPV ou DSID n'est enregistrée pour ce territoire.",
                        "S209",
                    )
                )
                continue
            annees = sorted({r[1] for r in lignes})
            disp = sorted({r[2] for r in lignes})
            cats = [(x, [sum(r[4] for r in lignes if r[1] == a and r[2] == x) for a in annees]) for x in disp]
            total = sum(r[4] for r in lignes)
            vues = [
                empilees(
                    "subventions",
                    "Subventions d'investissement de l'État",
                    "S209",
                    "€",
                    annees,
                    cats,
                    f"{formater(total)} € attribués de {annees[0]} à {annees[-1]}, pour {formater(len(lignes))} projets.",
                    ["Bénéficiaires communaux : les subventions versées à une intercommunalité n'ont pas de code commune."],
                )
            ]
            if t.type == "commune":
                vues.append(
                    {
                        "id": "projets",
                        "type": "projets",
                        "titre": "Projets subventionnés",
                        "source": "S209",
                        "periode": f"{annees[0]}-{annees[-1]}",
                        "lecture": None,
                        "notes": [],
                        "lignes": [
                            {
                                "annee": r[1],
                                "dispositif": r[2],
                                "intitule": r[3],
                                "subvention_texte": formater(r[4]),
                                "cout_texte": formater(r[5]),
                            }
                            for r in lignes
                        ],
                    }
                )
            sortie.setdefault(t.cle, []).extend(vues)
    return sortie


# ------------------------------------------------------------------------- comptes (S151, S369, S370)

# Comptes propres des groupements à fiscalité propre et du département : source et champ qui porte le code du budget.
COMPTES = {"epci": ("S369", "siren_epci"), "departement": ("S370", "departement")}
CLES_COMPTES = [*(k for k, _ in AGREGATS), "encours_dette"]
LIBELLES_COMPTES = dict(AGREGATS) | {"encours_dette": "Encours de dette"}
DE_LA_STRUCTURE = {"commune": "de la commune", "epci": "de l'intercommunalité", "departement": "du département"}
TITRE_MOYENS = "Les moyens de chaque structure"
NOTE_INCALCULABLE = ("« Non calculable » : le compte {an} d'au moins une des structures additionnées n'est pas encore "
                     "dans le fichier de l'OFGL.")
NOTE_BUDGETS = "Budgets principaux, en euros courants."
NOTE_PROPRE = ("Budget principal {de} : ses budgets annexes (eau, assainissement, déchets…) n'y sont pas, ni les "
               "budgets {des_communes}.")
NOTE_MOYENS = [
    "Budgets principaux, en milliers d'euros courants : les budgets annexes (eau, assainissement, déchets…) n'y sont "
    "pas.",
    "Aucune colonne n'additionne deux niveaux : les sommes versées par l'un à l'autre (attributions de compensation, "
    "subventions) seraient comptées deux fois.",
]
NOTE_ADDITIONNEES = "« Additionnées » : la somme des budgets d'un même niveau."


def comptes_communes(con, p: Portee) -> dict | None:
    """Comptes des communes du département (S151, budget principal) : {agrégat: {exercice: {commune: montant}}}.
    Plusieurs budgets principaux d'une commune actuelle (avant une fusion) sont additionnés."""
    if not existe(con, "brut_S151"):
        return None
    c = contrat("S151")
    par_libelle = {a["libelle"]: k for k, a in c["agregats"].items()}
    champs = json.loads(lire_texte(CONFIG.brutes / "S151" / "champs.json"))
    cols = colonnes(con, "brut_S151")
    code_c, ex_c, agr_c, mt_c = (q(_colonne(cols, champs[k])) for k in ("code_commune", "exercice", "agregat", "montant"))
    rows = con.execute(
        f"""SELECT {code_c}, {ex_c}, {agr_c}, sum(TRY_CAST({mt_c} AS DOUBLE)) FROM brut_S151
            WHERE {filtre_ofgl(c, cols)} AND left({code_c}, 2) = ? GROUP BY 1, 2, 3""",
        [p.departement.code],
    ).fetchall()
    d: dict = {}
    for code, ex, agr, m in rows:
        if agr in par_libelle:
            d.setdefault(par_libelle[agr], {}).setdefault(int(str(ex)[:4]), {})[code] = m
    return d


def lire_comptes(con, sid: str, champ: str) -> dict | None:
    """Comptes propres (S369, S370, budget principal) : {code: {agrégat: {exercice: montant}}} ; None si la source
    n'est pas chargée. Deux valeurs pour un même budget, exercice et agrégat : aucune n'est retenue (la vérification
    du chargement le signale), pour ne pas en choisir une au hasard."""
    table = f"brut_{sid}"
    chemin = CONFIG.brutes / sid / "champs.json"
    if not existe(con, table) or not chemin.exists():
        return None
    c = contrat(sid)
    par_libelle = {a["libelle"]: k for k, a in c["agregats"].items()}
    champs = json.loads(lire_texte(chemin))
    cols = colonnes(con, table)
    code_c, ex_c, agr_c, mt_c = (q(_colonne(cols, champs[k])) for k in (champ, "exercice", "agregat", "montant"))
    rows = con.execute(
        f"SELECT {code_c}, left({ex_c}, 4), {agr_c}, TRY_CAST({mt_c} AS DOUBLE), count(*) OVER (PARTITION BY "
        f"{code_c}, left({ex_c}, 4), {agr_c}) FROM {table} WHERE {filtre_ofgl(c, cols)}"
    ).fetchall()
    d: dict = {}
    for code, ex, agr, m, n in rows:
        if agr in par_libelle and code:
            d.setdefault(str(code), {}).setdefault(par_libelle[agr], {})[int(ex)] = m if n == 1 else None
    return d


def _somme_communes(communes: dict, codes: list[str]) -> dict:
    """Comptes des communes additionnés, exercice par exercice ; incalculable si une commune manque."""
    return {k: {a: additionner(par_commune, codes) for a, par_commune in communes.get(k, {}).items()}
            for k in CLES_COMPTES}


def _courbes(ident: str, titre: str, titre_dette: str | None, source: str, valeurs: dict, notes: list[str],
             structure: str | None = None) -> list[dict]:
    """Dépenses, recettes et épargne en trois traits ; encours de dette à part (une seule échelle par graphique)."""
    annees = sorted({a for x in valeurs.values() for a in x})
    series = [{"nom": lib, "points": [(a, valeurs.get(k, {}).get(a)) for a in annees]} for k, lib in AGREGATS]
    connus = [x for x in series[0]["points"] if x[1] is not None]
    if not connus:
        return []
    v = courbe(ident, titre, source, "€", series,
               f"{formater(connus[-1][1])} € de dépenses de fonctionnement en {connus[-1][0]}.", notes)
    if structure:
        v["structure"] = structure  # budget propre d'une intercommunalité ou du département (fiche ancrée)
    vues = [v]
    dette = [(a, valeurs.get("encours_dette", {}).get(a)) for a in annees]
    d = [x for x in dette if x[1] is not None]
    if titre_dette and d:
        vues.append(courbe("dette", titre_dette, source, "€", [{"nom": "Encours de dette", "points": dette}],
                           f"{formater(d[-1][1])} € d'encours de dette fin {d[-1][0]}, "
                           f"contre {formater(d[0][1])} € fin {d[0][0]}.", list(notes)))
    return vues


def _pluriel(n: int, mot: str) -> str:
    return f"{formater(n)} {mot}{'s' if n > 1 else ''}"


def vues_comptes(t: Territoire, p: Portee, communes: dict | None, propres: dict) -> list[dict]:
    """La commune : ses comptes. L'intercommunalité et le département : leurs comptes propres (S369, S370), et à part
    ceux de leurs communes additionnés ; sans comptes propres chargés, la seule somme des communes, dite comme telle.
    Puis « Les moyens de chaque structure », côte à côte, sans rien additionner d'un niveau à l'autre."""
    de = DE_LA_STRUCTURE[t.type]
    codes = p.communes_de(t)
    somme = _somme_communes(communes, codes) if communes is not None else None
    vues: list[dict] = []
    if t.type == "commune":
        if somme:
            vues += _courbes("fonctionnement", "Dépenses, recettes et épargne", "Encours de dette", "S151", somme,
                             [NOTE_BUDGETS])
    elif propres.get(t.type) is None:
        if somme:
            vues += _courbes("fonctionnement", "Dépenses, recettes et épargne", "Encours de dette", "S151", somme,
                             [NOTE_BUDGETS, f"Somme des budgets communaux : le budget propre {de} n'y figure pas."])
    else:
        sid = COMPTES[t.type][0]
        des_communes = "de ses communes" if t.type == "epci" else "des communes et des intercommunalités"
        propre = propres[t.type].get(t.code)
        courbes = _courbes("fonctionnement", f"Dépenses, recettes et épargne {de}", f"Encours de dette {de}", sid,
                           propre or {}, [NOTE_BUDGETS, NOTE_PROPRE.format(de=de, des_communes=des_communes)], t.type)
        if courbes:
            vues += courbes
        else:
            raison = ("Les comptes de ce groupement ne sont pas dans le fichier de l'OFGL téléchargé, réduit aux "
                      "groupements dont le siège est dans le département." if t.type == "epci"
                      else "Les comptes du département ne sont pas dans le fichier de l'OFGL téléchargé.")
            vues.append(vue_absente("fonctionnement", f"Dépenses, recettes et épargne {de}", "pas_encore_disponible",
                                    raison, sid))
        if somme:
            qui = "de ses communes" if t.type == "epci" else "des communes du département"
            vues += _courbes("fonctionnement_communes", f"Dépenses, recettes et épargne {qui}, additionnées", None,
                             "S151", somme, [NOTE_BUDGETS, f"Somme des budgets communaux : le budget propre {de} est "
                                             "à part."])
    moyens = grille_moyens(t, p, communes, propres)
    if moyens:
        vues.append(moyens)
    return vues


def _au(valeurs: dict | None, an: int) -> dict:
    return {k: (valeurs or {}).get(k, {}).get(an) for k in CLES_COMPTES}


def _somme_epcis(epcis: dict) -> dict:
    """Comptes des intercommunalités du fichier additionnés, exercice par exercice ; incalculable si l'une manque."""
    annees = {a for x in epcis.values() for par_annee in x.values() for a in par_annee}
    return {k: {a: additionner({e: (x.get(k) or {}).get(a) for e, x in epcis.items()}, list(epcis)) for a in annees}
            for k in CLES_COMPTES}


def colonnes_moyens(t: Territoire, p: Portee, communes: dict | None, propres: dict) -> tuple[str, list] | None:
    """Source de la page et colonnes (en-tête, comptes ou None, nom dans la phrase) : d'abord la structure dont c'est
    la page, puis celles qui agissent sur le même territoire."""
    epcis, dep = propres.get("epci"), propres.get("departement")
    departement = ("Département", (dep or {}).get(p.departement.code), "le département") if dep is not None else None
    if t.type == "commune":
        if communes is None or (epcis is None and dep is None):
            return None
        epci = next((e for e, cs in p.membres.items() if t.code in cs), None)
        cols = [("Commune", _somme_communes(communes, [t.code]), "la commune")]
        if epcis is not None and epci:
            cols.append(("Intercommunalité", epcis.get(epci), "l'intercommunalité"))
        return "S151", [*cols, *([departement] if departement else [])]
    if propres.get(t.type) is None:
        return None
    n = len(p.communes_de(t))
    entete, phrase = ((f"{_pluriel(n, 'commune')}, additionnées",
                       f"{'ses' if t.type == 'epci' else 'les'} {_pluriel(n, 'commune')}, additionnées") if n > 1
                      else ("Sa commune", "sa commune"))
    communes_ = (entete, _somme_communes(communes, p.communes_de(t)), phrase) if communes is not None else None
    if t.type == "epci":
        cols = [("Intercommunalité", propres["epci"].get(t.code), "l'intercommunalité"), communes_, departement]
    else:
        n_e = len(epcis or {})
        inter = (f"{_pluriel(n_e, 'intercommunalité')}, additionnées", _somme_epcis(epcis),
                 f"les {_pluriel(n_e, 'intercommunalité')}, additionnées") if epcis else None
        cols = [("Département", dep.get(t.code), "le département"), inter, communes_]
    return COMPTES[t.type][0], [c for c in cols if c is not None]


def grille_moyens(t: Territoire, p: Portee, communes: dict | None, propres: dict) -> dict | None:
    """Une colonne par structure qui agit sur le territoire, au dernier exercice de celle dont c'est la page. Rien
    n'est montré tant qu'il n'y a qu'une structure à montrer."""
    trouve = colonnes_moyens(t, p, communes, propres)
    if trouve is None:
        return None
    source, cols = trouve
    annees = [a for a, v in (cols[0][1] or {}).get("depenses_fonctionnement", {}).items() if v is not None]
    if not annees or len(cols) < 2:
        return None
    an = max(annees)
    notes = list(NOTE_MOYENS)
    if t.type == "departement" and propres.get("epci"):
        notes.append("Intercommunalités : celles dont le siège est dans le département.")
    manquent = [nom for nom, v, _ in cols[1:] if v is None]
    if manquent:
        notes.append(f"Pas encore disponible pour « {' », « '.join(manquent)} » : ses comptes ne sont pas dans le "
                     "fichier de l'OFGL téléchargé, réduit au département.")
    cols = [(nom, _au(v, an), phrase) for nom, v, phrase in cols if v is not None]
    if len(cols) < 2:
        return None
    if any("additionnées" in nom for nom, _, _ in cols):
        notes.insert(len(NOTE_MOYENS), NOTE_ADDITIONNEES)

    def cellule_(m):
        if m is None:
            return {"texte": "non calculable", "etat": "incalculable"}
        return {"texte": formater(round(m / 1000)), "etat": "valeur"}

    lignes = [{"libelle": LIBELLES_COMPTES[k], **({"precision": "fin d'exercice"} if k == "encours_dette" else {}),
               "cellules": [cellule_(v[k]) for _, v, _ in cols]} for k in CLES_COMPTES]
    if any(v[k] is None for _, v, _ in cols for k in CLES_COMPTES):
        notes.append(NOTE_INCALCULABLE.format(an=an))
    morceaux = [f"{formater(v['depenses_fonctionnement'])} € pour {phrase}" for _, v, phrase in cols
                if v["depenses_fonctionnement"] is not None]
    lecture = f"En {an}, dépenses de fonctionnement des budgets principaux : {' ; '.join(morceaux)}."
    return grille("moyens", TITRE_MOYENS, source, str(an), ["En milliers d'euros", *(n for n, _, _ in cols)], lignes,
                  lecture, notes)


# ------------------------------------------------------------------------- taux votés (S363)

# Colonnes de la DGFiP, par taxe : ce que vote la commune, ce que vote l'intercommunalité, les syndicats, la GEMAPI, la
# taxe spéciale d'équipement, la taxe additionnelle (foncier non bâti seulement) et le taux global publié.
TAXES = {
    "bati": ("Foncier bâti", {"commune": ["e12vote"], "epci": ["e32vote"], "syndicats": ["e22"],
                              "gemapi": ["e52ggemapi"], "equipement": ["e52", "e52a"], "global": ["taux_global_tfb"]}),
    "non_bati": ("Foncier non bâti", {"commune": ["b12vote"], "epci": ["b32vote"], "syndicats": ["b22"],
                                      "gemapi": ["b52ggemapi"], "equipement": ["b52", "b52a"],
                                      "additionnelle": ["b12tafnb", "b32tafnb"], "global": ["taux_global_tfnb"]}),
    "habitation": ("Habitation", {"commune": ["h12vote"], "epci": ["h32vote"], "syndicats": ["h22"],
                                  "gemapi": ["h52ggemapi"], "equipement": ["h52", "h52a"], "global": ["taux_global_th"]}),
}
COLONNES_TAUX = [*(c for _, parts in TAXES.values() for cols in parts.values() for c in cols), "taux_plein_teom",
                 "thsurtaxrstau"]
SERIE_COMMUNE, SERIE_EPCI = "Taux voté par la commune", "Taux voté par l'intercommunalité"
TITRE_TAUX = "Taxe foncière sur le bâti : taux votés"
NOTE_DEBUT = (
    "La série commence l'année où la part départementale de la taxe foncière sur le bâti est passée aux communes : un taux "
    "communal plus ancien ne se compare pas.")
NOTE_BASE = (
    "Un taux s'applique à la base de chaque bien (sa valeur cadastrale), que ce fichier ne donne pas : deux taux égaux ne "
    "font pas le même impôt.")
NOTE_FUSION = (
    "Après une fusion de communes ou d'intercommunalités, le taux affiché peut différer pendant quelques années de celui de "
    "l'avis d'imposition.")
NOTE_HABITATION = "Habitation : le taux s'applique aux résidences secondaires et aux logements vacants."
NOTE_TEOM = "Ordures ménagères : taux plein, hors zones à tarif spécifique et hors part incitative."
NOTE_TEOM_VIDE = (
    "Ordures ménagères : taux non renseigné par le producteur ; la collecte peut être financée par une redevance, qui n'est "
    "pas dans ce fichier.")
NOTE_DEPARTEMENT = (
    "Le Département ne vote plus de taux de taxe foncière sur le bâti : sa part est passée aux communes l'année où la série "
    "commence.")


def lire_taux(con) -> dict[str, dict[int, dict | None]]:
    """{commune : {exercice : {"siren" : intercommunalité, colonne : taux}}}, dans la géographie de l'année. Un exercice
    vaut None quand plusieurs anciennes communes y sont réunies : un taux ne s'additionne pas et, sans les bases, ne se
    moyenne pas non plus."""
    if not _a_colonnes(con, "brut_S363", "exercice", "insee_com", "sirepci", *COLONNES_TAUX):
        return {}
    champs = ", ".join(f"TRY_CAST({c} AS DOUBLE)" for c in COLONNES_TAUX)
    lus = _vers_communes(con, _par_commune(
        con, f"SELECT insee_com, TRY_CAST(exercice AS INTEGER), sirepci, {champs} FROM brut_S363"))
    sortie: dict = {}
    for code, lignes in lus.items():
        annees = sortie.setdefault(code, {})
        for annee, siren, *vals in lignes:
            annees[annee] = None if annee in annees else {
                "siren": str(siren or ""), **dict(zip(COLONNES_TAUX, vals, strict=True))}
    return sortie


def part_du_taux(ligne: dict | None, taxe: str, part: str) -> float | None:
    """Part d'une taxe dans une commune une année ; None si une de ses colonnes manque (jamais un total partiel)."""
    cols = TAXES[taxe][1].get(part, [])
    vals = [(ligne or {}).get(c) for c in cols]
    return None if not vals or any(v is None for v in vals) else round(sum(vals), 4)


def texte_taux(v: float | None) -> str | None:
    """Un taux avec les décimales du producteur : « 44,73 », « 0,612 » ; deux au moins, quatre au plus, et « 0 »."""
    if v is None:
        return None
    return formater(v, 0 if v == 0 else next((n for n in (2, 3) if round(v, n) == v), 4))


def _evolution(avant: float | None, apres: float | None, depuis) -> dict:
    """Écart signé, en points. Rien depuis un taux nul : le fichier n'explique pas un zéro suivi d'un taux (taxe instituée,
    commune nouvelle), l'écart se lirait comme une hausse votée."""
    if avant is None or apres is None or (avant == 0 and apres != 0):
        return {}
    ecart = round(apres - avant, 4)
    signe = "+" if ecart > 0 else "−" if ecart < 0 else ""
    return {"evolution": {"sens": "hausse" if ecart > 0 else "baisse" if ecart < 0 else "stable",
                          "ecart": signe + texte_taux(abs(ecart)), "depuis": str(depuis)}}


def _cellule_taux(v: float | None, absent: str = "—", etat: str = "sans_objet") -> dict:
    return {"texte": absent, "etat": etat} if v is None else {"texte": texte_taux(v), "etat": "valeur"}


def _depuis(points: list[tuple[int, float | None]]) -> str:
    """« , inchangé depuis 2021 », « , contre 30,55 % en 2021 » : la dernière année connue face à la première."""
    connus = [(a, v) for a, v in points if v is not None]
    if len(connus) < 2:
        return ""
    (a0, v0), (_, v1) = connus[0], connus[-1]
    if v1 != v0:
        return f", contre {texte_taux(v0)} % en {a0}"
    return f", inchangé depuis {a0}" if all(v == v0 for _, v in connus) else f", comme en {a0}"


def _courbe_taux(series: list[dict], lecture: str, notes: list[str]) -> dict:
    vue = courbe("taux_foncier_bati", TITRE_TAUX, "S363", "%", series, lecture, notes, 2)
    for s in vue["series"]:
        s["points"] = [[a, v, texte_taux(v) or texte] for a, v, texte in s["points"]]
    return vue


def _taux_commune(t: Territoire, par_annee: dict, annees: list[int], noms: dict[str, str]) -> list[dict]:
    """D'une commune : la courbe des deux taux votés de foncier bâti, et le tableau « qui vote quel taux »."""
    communaux = [(a, part_du_taux(par_annee.get(a), "bati", "commune")) for a in annees]
    groupement = [(a, part_du_taux(par_annee.get(a), "bati", "epci")) for a in annees]
    derniere = annees[-1]
    ligne = par_annee.get(derniere)
    if ligne is None or communaux[-1][1] is None:
        reunies = derniere in par_annee and ligne is None
        return [vue_absente(
            "taux_foncier_bati", TITRE_TAUX, "pas_encore_disponible" if reunies else "hors_couverture",
            "Plusieurs anciennes communes sont réunies dans celle-ci : leurs taux ne s'additionnent pas." if reunies else
            "Ce territoire n'apparaît pas dans le fichier du producteur.", "S363")]
    nom_epci = noms.get(ligne["siren"])
    lecture = (f"En {derniere}, {t.nom} a voté un taux de taxe foncière sur le bâti de {texte_taux(communaux[-1][1])} %"
               f"{_depuis(communaux)}")
    if groupement[-1][1] is not None:
        lecture += (f" ; son intercommunalité{f' ({nom_epci})' if nom_epci else ''}, un taux de "
                    f"{texte_taux(groupement[-1][1])} %{_depuis(groupement)}")
    absent = "communes fusionnées" if any(x is None for x in par_annee.values()) else None
    vues = [_courbe_taux([{"nom": SERIE_COMMUNE, "points": communaux, "absent": absent},
                          {"nom": SERIE_EPCI, "points": groupement, "absent": absent}], f"{lecture}.",
                         [NOTE_DEBUT, NOTE_BASE])]
    premiere = next(a for a in annees if par_annee.get(a) is not None)
    debut = par_annee[premiere] if premiere != derniere else {}

    def rang(libelle: str, part: str, precision: str | None, suivi: bool = False) -> dict:
        cellules = []
        for taxe in TAXES:
            v = part_du_taux(ligne, taxe, part)
            cellules.append(_cellule_taux(v) | (_evolution(part_du_taux(debut, taxe, part), v, premiere) if suivi else {}))
        return {"libelle": libelle, "precision": precision, "cellules": cellules}

    lignes = [rang("Commune", "commune", None, True), rang("Intercommunalité", "epci", nom_epci, True)]
    if any(part_du_taux(ligne, taxe, "syndicats") for taxe in TAXES):
        lignes.append(rang("Syndicats", "syndicats", None))
    lignes += [
        rang("GEMAPI", "gemapi", "rivières et inondations, pour l'intercommunalité"),
        rang("Taxe spéciale d'équipement", "equipement", "pour un établissement public foncier ou d'aménagement"),
        rang("Taxe additionnelle", "additionnelle", "pour la commune" if ligne["b12tafnb"] else "pour l'intercommunalité"),
        rang("Taux global", "global", "toutes collectivités, publié et arrondi par la DGFiP", True),
    ]
    teom = ligne["taux_plein_teom"]
    lignes.append({"libelle": "Ordures ménagères (TEOM)", "precision": "à part, hors du taux global", "cellules": [
        _cellule_taux(teom, "non renseigné", "pas_encore_disponible")
        | _evolution(debut.get("taux_plein_teom"), teom, premiere), _cellule_taux(None), _cellule_taux(None)]})
    notes = [NOTE_HABITATION, NOTE_TEOM if teom is not None else NOTE_TEOM_VIDE, NOTE_FUSION]
    if ligne["thsurtaxrstau"]:
        notes.insert(1, f"{t.nom} majore de {texte_taux(ligne['thsurtaxrstau'])} % sa part de la taxe d'habitation sur les "
                        "résidences secondaires.")
    ensemble = part_du_taux(ligne, "bati", "global")
    vues.append(grille(
        "taux_par_collectivite", "Qui vote quel taux", "S363", str(derniere),
        ["Taux en %", *(nom for nom, _ in TAXES.values())], lignes, None if ensemble is None else
        "Pour la taxe foncière sur le bâti, le taux global, toutes collectivités additionnées, est de "
        f"{texte_taux(ensemble)} % en {derniere}, dont {texte_taux(communaux[-1][1])} % votés par la commune.", notes))
    return vues


def taux_des_epci(taux: dict) -> dict[str, dict[int, dict]]:
    """{SIREN : {exercice : {taxe : taux voté, "gemapi" : …}}}, lus sur les communes du groupement ; le taux n'est rendu
    que si toutes portent le même (c'est le cas de toutes les intercommunalités du département)."""
    lus: dict = {}
    for par_annee in taux.values():
        for annee, ligne in par_annee.items():
            if not ligne or not ligne["siren"]:
                continue
            cible = lus.setdefault(ligne["siren"], {}).setdefault(annee, {})
            for taxe in TAXES:
                cible.setdefault(taxe, set()).add(part_du_taux(ligne, taxe, "epci"))
            cible.setdefault("gemapi", set()).add(part_du_taux(ligne, "bati", "gemapi"))
    return {siren: {a: {k: next(iter(v)) if len(v) == 1 else None for k, v in x.items()} for a, x in par_annee.items()}
            for siren, par_annee in lus.items()}


def _taux_epci(t: Territoire, propres: dict[int, dict], annees: list[int]) -> list[dict]:
    """Taux votés par une intercommunalité : les siens, jamais une somme ni une moyenne de ceux de ses communes."""
    points = [(a, propres.get(a, {}).get("bati")) for a in annees]
    connus = [(a, v) for a, v in points if v is not None]
    if not connus:
        return []
    lecture = (f"En {connus[-1][0]}, {t.nom} a voté un taux de taxe foncière sur le bâti de {texte_taux(connus[-1][1])} %"
               f"{_depuis(points)}. Il s'ajoute au taux de chaque commune.")
    vues = [_courbe_taux([{"nom": SERIE_EPCI, "points": points}], lecture, [NOTE_BASE])]
    lignes = []
    for cle, libelle in [*((k, nom) for k, (nom, _) in TAXES.items()), ("gemapi", "GEMAPI, sur le foncier bâti")]:
        vals = [propres.get(a, {}).get(cle) for a in annees]
        if all(v is None for v in vals):
            continue
        cellules = [_cellule_taux(v) for v in vals]
        for i in range(1, len(vals)):
            cellules[i] |= _evolution(vals[i - 1], vals[i], annees[i - 1])
        lignes.append({"libelle": libelle, "precision": None, "cellules": cellules})
    vues.append(grille("taux_intercommunaux", "Taux votés par l'intercommunalité", "S363", f"{annees[0]}-{annees[-1]}",
                       ["Taux en %", *map(str, annees)], lignes, None, [NOTE_HABITATION, NOTE_FUSION]))
    return vues


def _communes_qui(n: int, seule: str, plusieurs: str, aucune: str, total: int | None = None) -> str:
    sur = f" sur {formater(total)}" if total is not None else ""
    if n == 0:
        return f"aucune commune{sur} {aucune}"
    return f"{formater(n)} commune{sur} {seule}" if n == 1 else f"{formater(n)} communes{sur} {plusieurs}"


def _decisions(t: Territoire, taux: dict, codes: list[str], annees: list[int]) -> list[dict]:
    """Ce que les communes ont fait de leur taux : relevé, abaissé, gardé. Des nombres de communes, jamais leurs noms."""
    def compter(avant: int, apres: int) -> dict[str, int]:
        n = {"releve": 0, "abaisse": 0, "garde": 0}
        for c in codes:
            v0, v1 = (part_du_taux(taux.get(c, {}).get(a), "bati", "commune") for a in (avant, apres))
            if v0 is not None and v1 is not None:
                n["releve" if v1 > v0 else "abaisse" if v1 < v0 else "garde"] += 1
        return n

    suites = [(a, compter(annees[i], a)) for i, a in enumerate(annees[1:])]
    if not suites or not sum(suites[-1][1].values()):
        return []
    annee, n = suites[-1]
    total = sum(n.values())
    taxe = "taux de taxe foncière sur le bâti"
    lecture = (f"En {annee}, "
               + _communes_qui(n["releve"], f"a relevé son {taxe}", f"ont relevé leur {taxe}", f"n'a relevé son {taxe}",
                               total)
               + " ; " + _communes_qui(n["abaisse"], "l'a abaissé", "l'ont abaissé", "ne l'a abaissé") + ".")
    if len(annees) > 2:
        x = compter(annees[0], annee)
        lecture += (f" Face à {annees[0]} : {formater(x['releve'])} en hausse, {formater(x['abaisse'])} en baisse, "
                    f"{formater(x['garde'])} au même taux.")
    notes = ["Nombre de communes selon que leur taux est plus haut, plus bas ou le même que l'année précédente."]
    if t.type == "departement":
        notes.append(NOTE_DEPARTEMENT)
    absentes = len(codes) - total
    if absentes:
        notes.append(f"{formater(absentes)} commune{'s' if absentes > 1 else ''} sans taux comparable.")
    return [empilees("decisions_taux", "Taux communaux de taxe foncière sur le bâti : relevés, abaissés, inchangés", "S363",
                     "communes", [str(a) for a, _ in suites],
                     [("Taux relevé", [x["releve"] for _, x in suites], 0),
                      ("Taux abaissé", [x["abaisse"] for _, x in suites], 1),
                      ("Taux inchangé", [x["garde"] for _, x in suites], 4)], lecture, notes)]


def vues_taux(con, p: Portee) -> dict:
    """Taux votés de la fiscalité directe locale (S363). Un taux ne s'additionne pas d'un territoire à l'autre : la commune
    et l'intercommunalité montrent chacune le leur ; l'intercommunalité et le département, ce qu'ont décidé leurs
    communes."""
    taux = lire_taux(con)
    annees = sorted({a for par_annee in taux.values() for a in par_annee})
    if not annees:
        return {}
    noms = {e.code: e.nom for e in p.epci}
    propres = taux_des_epci(taux)
    sortie: dict = {}
    for t in p.tous:
        if t.type == "commune":
            vues = _taux_commune(t, taux.get(t.code, {}), annees, noms)
        else:
            vues = _taux_epci(t, propres.get(t.code, {}), annees) if t.type == "epci" else []
            vues += _decisions(t, taux, p.communes_de(t), annees)
        if vues:
            sortie[t.cle] = vues
    return sortie


# ------------------------------------------------------------------------- contexte


def vues_contexte(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S077", "scot", "libaav2020", "littoral", "montagne_urba", "abc"):
        return {}
    d = {
        str(r[0]).zfill(5): r[1:]
        for r in con.execute("SELECT idcom, scot, libaav2020, littoral, montagne_urba, abc FROM brut_S077").fetchall()
    }
    sortie: dict = {}
    for t in p.communes:
        ligne = d.get(t.code)
        if not ligne:
            continue
        scot, aav, littoral, montagne, abc = ligne
        faits = [
            ("Schéma de cohérence territoriale", scot or "Aucun"),
            ("Aire d'attraction de la ville", aav),
            ("Zone du logement (ABC)", abc),
            ("Loi littoral", "Non concernée" if littoral in (None, "NC") else "Concernée"),
            ("Loi montagne", "Non concernée" if montagne in (None, "out") else "Concernée"),
        ]
        sortie[t.cle] = [
            {
                "id": "zonages",
                "type": "faits",
                "titre": "Zonages et appartenances",
                "source": "S077",
                "lecture": None,
                "periode": None,
                "notes": [],
                "lignes": [{"libelle": a, "valeur_texte": b} for a, b in faits if b],
            }
        ]
    return sortie
