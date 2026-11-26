"""Publication des fiches au format JSON, lues par le site statique.

Aucune date d'exécution n'entre dans les fichiers publiés : deux exécutions sur les mêmes sources
produisent des fichiers identiques octet pour octet (hypothèse H1). La date d'exécution figure seulement
dans le manifeste ; la date de mise à jour affichée est celle de la dernière acquisition d'un contenu
nouveau, lue dans le verrou des sources.
"""

from __future__ import annotations

import json
import re
import shutil
from collections import Counter
from pathlib import Path

import duckdb
import yaml

from . import anomalies as detecteurs
from . import (
    anticiper,
    approfondissement,
    blasons,
    calques,
    carte_acteurs,
    cartographie,
    competences,
    enjeux,
    etat_des_lieux,
    methode,
    nuances,
    patrimoine,
    photos,
    plan,
    politiques,
    sous_themes,
)
from .acquisition import charger_contrats, lire_verrou
from .chargement import colonnes, existe
from .comparaison import libelle_tranche
from .config import CONFIG
from .fichiers import ecrire_texte, lire_texte
from .formats import formater
from .geographie import slug
from .indicateurs import NIVEAUX_GRILLE, definitions
from .regles import MOTS_FIABILITE, PHRASES_ETAT


def stabiliser(x):
    """Arrondit les nombres décimaux à 9 décimales : une somme calculée en parallèle peut varier sur ses derniers
    chiffres d'une exécution à l'autre, ce qui changerait les empreintes (H1) sans rien changer de lisible."""
    if isinstance(x, float):
        return round(x, 9) + 0.0
    if isinstance(x, dict):
        return {k: stabiliser(v) for k, v in x.items()}
    if isinstance(x, list | tuple):
        return [stabiliser(v) for v in x]
    return x


def ecrire(chemin: Path, donnees) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    ecrire_texte(chemin, json.dumps(stabiliser(donnees), ensure_ascii=False, sort_keys=True, separators=(",", ":")))


def _dict(con, sql, params=None) -> list[dict]:
    cur = con.execute(sql, params or [])
    noms = [d[0] for d in cur.description]
    return [dict(zip(noms, r, strict=True)) for r in cur.fetchall()]


def provenances(cfg=CONFIG) -> dict:
    """Familles de provenance (statistique publique, donnée administrative, déclaration…) et famille de chaque source
    (`contenus/provenances.yaml`)."""
    d = yaml.safe_load(lire_texte(cfg.racine / "contenus" / "provenances.yaml"))
    return {"familles": d["familles"], "de": {s: f for f, ids in d["sources"].items() for s in ids}}


def sources_publiees(contrats: dict, verrou: dict, familles: dict[str, str] | None = None) -> dict[str, dict]:
    sortie = {}
    for c in contrats["sources"]:
        v = verrou.get(c["id"], {})
        sortie[c["id"]] = {
            "id": c["id"], "nom": c["nom"], "producteur": c["producteur"], "licence": c["licence"],
            "fichiers": [f["url"] for f in v.get("fichiers", [])],
        } | ({"famille": familles[c["id"]]} if familles and c["id"] in familles else {})
    return sortie


def publier_acteurs(con, sortie: Path, portee, sources: dict, prov: dict, slugs: dict,
                    verrou: dict | None = None) -> dict:
    """Politiques lues par acteur : un fichier par territoire, demandé à l'ouverture de l'onglet « Acteurs », et un
    fichier commun (rôles, organisations, collectivités et services de l'État), demandé une fois."""
    territoires, commun = politiques.chaines_politiques(con, portee)
    if not commun:
        return {"territoires": 0}
    dossiers = {"commune": "communes", "epci": "intercommunalites", "departement": "departements"}
    # Blasons des communes (Wikimedia Commons), chacun avec son auteur et sa licence ; ni blason ni logo pour les
    # autres acteurs (droits vérifiés : propositions/blasons-et-logos.md).
    armoiries = blasons.publier(sortie, [t.code for t in portee.communes])
    utilisees = sorted({s for x in territoires.values() for s in x["sources"]} | {"S345"}
                       | {s for a in commun["acteurs"].values() for s in a.get("sources", [])}
                       | ({armoiries["source"]} if armoiries else set()))
    # Actualité de chaque source (fenêtre « Acteurs ») : date de la dernière acquisition, lue dans le verrou.
    commun["sources"] = {s: {"producteur": sources[s]["producteur"], "nom": sources[s]["nom"],
                             "famille": prov["de"].get(s), "licence": sources[s].get("licence"),
                             "acquis_le": ((verrou or {}).get(s, {}).get("acquis_le") or "")[:10] or None}
                         for s in utilisees if s in sources}
    commun["familles"] = prov["familles"]
    if armoiries:
        commun["blasons"] = armoiries
    ecrire(sortie / "acteurs" / "commun.json", commun)
    for (type_, code), x in territoires.items():
        ecrire(sortie / "acteurs" / dossiers[type_] / f"{slugs[type_, code]}.json", x)
    # Mode « qui tient la compétence » de la carte d'accueil : qui exerce chaque compétence, commune par commune.
    competences.publier(con, sortie, ecrire, territoires, commun["acteurs"], politiques.registre())
    return {"territoires": len(territoires)}


def page_du_jeu(acq: dict) -> str | None:
    """Adresse publique du jeu chez son diffuseur, déduite du contrat ; None quand le contrat ne la donne pas."""
    mode, jeu = acq.get("mode"), acq.get("jeu")
    if mode == "datagouv" and jeu:
        return f"https://www.data.gouv.fr/datasets/{jeu}/"
    if mode == "melodi" and jeu:
        return f"https://catalogue-donnees.insee.fr/fr/catalogue/recherche/{jeu}"
    if mode == "ods" and jeu:
        return f"{acq['portail'].rstrip('/')}/explore/dataset/{jeu}/"
    if mode == "datafair" and jeu:
        return f"{acq['portail'].rstrip('/')}/datasets/{jeu}"
    if mode == "npm":
        return f"https://www.npmjs.com/package/{acq['paquet']}"
    # Une adresse d'export (filtrée, colonnes choisies) n'est pas une page à lire : le contrat peut nommer la page.
    return acq.get("page") or acq.get("url")


def fiches_sources(contrats: dict, verrou: dict, defs: dict, catalogue: list[dict],
                   vues: dict) -> dict[str, dict]:
    """Une fiche par source (F-QUA-03), tirée du contrat et du verrou : d'où vient la donnée, sous quelle licence,
    quand elle a été téléchargée, et ce qu'elle alimente. Rien d'interne (motifs, options de lecture)."""
    slugs = {e["id"]: e["slug"] for e in catalogue}
    usages: dict[str, set] = {}
    for themes in vues.values():
        for slug_theme, liste in themes.items():
            for v in liste:
                if v.get("source"):
                    usages.setdefault(v["source"], set()).add((slug_theme, v["titre"]))
    sortie = {}
    for c in contrats["sources"]:
        v = verrou.get(c["id"], {})
        sortie[c["id"]] = {
            "id": c["id"], "nom": c["nom"], "producteur": c["producteur"], "licence": c["licence"],
            "geographie": c.get("geographie"), "secret": c.get("secret"),
            # Limites et ruptures du producteur, et ce que le prototype écarte (année incohérente) :
            # les notes des vues y renvoient.
            "precision": c.get("precision"),
            "verifiee": not c.get("a_verifier") and bool(c.get("verifie_le")),
            "verifie_le": str(c["verifie_le"]) if c.get("verifie_le") else None,
            "page": page_du_jeu(c.get("acquisition", {})),
            "acquis_le": (v.get("acquis_le") or "")[:10] or None,
            "fichiers": [{"titre": f.get("titre") or f["fichier"].split("/")[-1], "url": f.get("url"),
                          "taille": f.get("taille"), "sha256": f.get("sha256")} for f in v.get("fichiers", [])],
            "indicateurs": [{"id": i, "libelle": d["libelle"], "slug": slugs.get(i)}
                            for i, d in defs.items() if d["source"] == c["id"]],
            "vues": [{"theme": t, "titre": titre} for t, titre in sorted(usages.get(c["id"], set()))],
        }
    return sortie


def phrase(modele: str, territoire: str, valeur_texte: str | None, periode: str | None) -> str | None:
    """Phrase de lecture ; {debut} et {fin} viennent de la période réelle des données, jamais d'une date écrite en dur."""
    if not valeur_texte:
        return None
    debut, _, fin = (periode or "").partition("-")
    fin = fin or debut
    periode_texte = f"en {debut}" if fin == debut else f"de {debut} à {fin}"
    return modele.format(territoire=territoire, valeur=valeur_texte, debut=debut, fin=fin, periode_texte=periode_texte)


# Socle fixe du portrait (Spécifications, § 3), identifiants du registre V1. La population porte son évolution.
SOCLE_PORTRAIT = ["D01", "C01", "R01", "E01", "L02", "F01", "Q02", "S01", "C02"]


def portrait(blocs: list[dict], attention: list[dict], v1: dict, maximum: int = 12) -> list[dict]:
    """Douze cartes au plus : le socle, dans un ordre fixe, puis deux au plus issues des points d'attention."""
    par_id = {b["id"]: b for b in blocs}

    def carte(ind: str) -> dict:
        b = par_id.get(ind)
        if b is None:  # indicateur du socle que le prototype ne calcule pas encore
            d = v1.get(ind, {})
            return {"id": ind, "libelle": d.get("libelle", ind), "unite": d.get("unite"), "etat": "pas_encore_disponible",
                    "valeur_texte": None, "evolution_texte": None, "ancre": False}
        evo = par_id.get("D02") if ind == "D01" else None
        return {"id": ind, "libelle": b["libelle"], "unite": b["unite"], "etat": b["etat"],
                "valeur_texte": b["valeur_texte"], "ancre": True,
                "evolution_texte": f"{evo['valeur_texte']} {evo['unite']}" if evo and evo["valeur_texte"] else None}

    cartes = [carte(i) for i in SOCLE_PORTRAIT]
    for p in attention:
        if len(cartes) >= min(maximum, len(SOCLE_PORTRAIT) + 2):
            break
        if p["indicateur"] not in SOCLE_PORTRAIT and p["indicateur"] not in {c["id"] for c in cartes}:
            cartes.append(carte(p["indicateur"]) | {"complementaire": True})
    return cartes


def bloc_indicateur(d: dict, v: dict | None, comp: dict | None, refs: list[dict], territoire: str,
                    source: dict, groupe_libelle: str | None) -> dict:
    etat = v["etat"] if v else "pas_encore_disponible"
    raisons = json.loads(v["raisons"]) if v and v["raisons"] else []
    detail_technique = None
    if etat == "pas_encore_disponible":
        # Le détail technique (contrat, clé, fichier) reste dans les données ; la fiche dit la raison en clair.
        detail_technique, raisons = raisons, [
            f"La source « {source['nom']} » ({source['producteur']}) n'est pas encore intégrée."]
    valeur_texte = None
    if v and etat in ("valeur", "zero"):
        signe = d["agregation"] == "evolution"
        valeur_texte = v["texte"] if d["agregation"] == "categorie" else formater(v["valeur"], d["decimales"], signe)
    bloc = {
        "id": d["id"], "theme": d["theme"], "libelle": d["libelle"], "unite": d["unite"],
        "fiche": slug(f"{d['id']}-{d['libelle']}"), "theme_slug": approfondissement.slug_theme(d["theme"]),
        "portrait": bool(d.get("portrait")), "etat": etat,
        "valeur": v["valeur"] if v and etat in ("valeur", "zero") and d["agregation"] != "categorie" else None,
        "valeur_texte": valeur_texte, "periode": v["periode"] if v else None,
        "fiabilite": v["fiabilite"] if v else None,
        "fiabilite_mot": MOTS_FIABILITE.get(v["fiabilite"]) if v and v["fiabilite"] else None,
        "raisons": raisons,
        "detail_technique": detail_technique,
        "phrase": phrase(d["phrase"], territoire, valeur_texte, v["periode"] if v else None),
        "phrase_etat": PHRASES_ETAT.get(etat),
        "source": source,
        "references": refs,
        "comparaison": None,
    }
    if comp and comp.get("portee"):
        q = {k: formater(comp[k], d["decimales"], d["agregation"] == "evolution") for k in ("q1", "mediane", "q3")}
        bloc["comparaison"] = {
            "portee": comp["portee"], "taille": comp["taille"], "position": comp["position"],
            "q1": comp["q1"], "mediane": comp["mediane"], "q3": comp["q3"],
            "groupe": groupe_libelle,
            "texte_equivalent": (f"Valeur {valeur_texte} ; médiane du groupe {q['mediane']} ; "
                                 f"moitié centrale de {q['q1']} à {q['q3']}"),
        }
    elif d.get("comparable") and etat in ("valeur", "zero"):
        bloc["comparaison_masquee"] = (f"Moins de {CONFIG.taille_min_groupe} communes semblables ont une valeur "
                                       "diffusée : pas de repère de position.")
    return bloc


# Indicateurs V1 sans calcul propre dans le prototype, mais lisibles dans une vue détaillée de la page thème.
VISIBLES_DANS = {"L01": "logement", "D03": "demographie"}
# Écarts connus entre le calcul du prototype et la définition cible : ils sont dits, pas corrigés (décision de T).
ECARTS_DEFINITION = {
    "FI1": "La définition cible rapporte les dépenses à la population DGF ; ce prototype utilise la population municipale.",
    "Q01": "La définition cible compte les types d'équipements par gamme ; "
           "ce prototype compte les équipements pour 1 000 habitants.",
    "L02": "Le fichier n'a pas de parc de la dernière année : les vacants sont rapportés au parc de l'année précédente.",
}
MOTS_ETAT = {"valeur": "Valeur", "zero": "Zéro", "secret": "Secret statistique", "non_diffuse_maille": "Non diffusé",
             "hors_couverture": "Hors du champ", "pas_encore_disponible": "Pas encore disponible",
             "sans_objet": "Sans objet"}


def resume(blocs: list[dict], comparee: bool) -> list[str]:
    """Présentation du territoire, en phrases par modèles (RG30) : d'abord ce qu'il est, puis ce qui le distingue."""
    par_id = {b["id"]: b for b in blocs}
    phrases = [par_id[i]["phrase"] for i in ("D01", "D02") if i in par_id and par_id[i]["phrase"]]
    if comparee:
        ecarts = [b for b in blocs if b.get("portrait") and b["comparaison"] and b["id"] != "D02"
                  and b["comparaison"]["position"] != "proche"]
        for b in ecarts[:3]:
            sens = "au-dessus" if b["comparaison"]["position"] == "plus élevée" else "au-dessous"
            phrases.append(f"{b['libelle']} : {b['valeur_texte']} {b['unite']}, {sens} de la moitié centrale "
                           "des communes semblables.")
    return phrases


def qui_vit_ici(vues: dict[str, list[dict]]) -> list[str]:
    """« Qui vit ici » : la composition sociale en phrases par modèles (RG30), tirées des répartitions des thèmes et
    comparées à la première référence (le département). Une répartition absente ou non diffusée ne donne pas de phrase."""

    def rep(slug: str, ident: str) -> dict | None:
        return next((v for v in vues.get(slug, []) if v["id"] == ident and v["type"] == "repartition"), None)

    def part(v: dict, libelles: tuple[str, ...]) -> tuple[float, float | None]:
        lignes = [x for x in v["lignes"] if x["libelle"].startswith(libelles)]
        ici = sum(x["mesure"] for x in lignes)
        refs = [x["refs"][0]["mesure"] for x in lignes if x["refs"]]
        return ici, (sum(refs) if len(refs) == len(lignes) and refs else None)

    def contre(ref: float | None, v: dict) -> str:
        return f", contre {formater(ref, 1)} % en {v['references'][0]}" if ref is not None and v["references"] else ""

    phrases = []
    if v := rep("demographie", "ages"):
        ici, ref = part(v, ("60 à 74", "75 ans"))
        phrases.append(f"{formater(ici, 1)} % des habitants ont 60 ans ou plus{contre(ref, v)}.")
    if v := rep("demographie", "categories_sociales"):
        actives = [x for x in v["lignes"] if not x["libelle"].startswith(("Retraités", "Autres inactifs"))]
        retraites, ref = part(v, ("Retraités",))
        phrase = f"Parmi les 15 ans ou plus, {formater(retraites, 1)} % sont retraités{contre(ref, v)}"
        if actives:
            m = max(actives, key=lambda x: x["mesure"])
            phrase += f" ; la catégorie active la plus nombreuse : {m['libelle'].lower()} ({m['mesure_texte']} %)"
        phrases.append(phrase + ".")
    if v := rep("logement", "statut"):
        ici, ref = part(v, ("Propriétaire",))
        social, _ = part(v, ("Locataire du parc social",))
        phrases.append(f"{formater(ici, 1)} % des ménages sont propriétaires de leur logement{contre(ref, v)}, "
                       f"{formater(social, 1)} % locataires d'un logement social.")
    if v := rep("logement", "emmenagement"):
        ici, ref = part(v, ("Moins de 2 ans", "De 2 à 4 ans"))
        phrases.append(f"{formater(ici, 1)} % des ménages ont emménagé depuis moins de cinq ans{contre(ref, v)}.")
    if v := next((x for x in vues.get("mobilites", []) if x["id"] == "origine_des_actifs"
                  and x["type"] == "repartition"), None):
        sur_place = v["lignes"][0]["mesure"] if v["lignes"][0]["libelle"].startswith("Dans") else 0.0
        phrases.append(f"{v['total_texte']} actifs travaillent ici, dont {formater(100 - sur_place, 1)} % habitent "
                       "ailleurs.")
    aire = next((v for v in vues.get("contexte-territorial", []) if v["id"] == "aire_attraction"), None)
    if aire and aire["lignes"]:
        faits = {x["libelle"]: x["valeur_texte"] for x in aire["lignes"]}
        nom_aire = faits.get("Aire d'attraction")
        if nom_aire:
            phrases.append(f"{faits['Position']} de l'aire d'attraction de {nom_aire}.")
        elif "Position" in faits:
            phrases.append(f"{faits['Position']}.")
    return phrases


def synthese_themes(blocs: list[dict], points: dict | None, vues: dict[str, list[dict]], v1: dict) -> list[dict]:
    """Une entrée par thème, pour orienter depuis le portrait : ses chiffres, ses points signalés, sa première lecture."""
    attention = {p["indicateur"] for p in (points or {}).get("attention", [])}
    forts = {p["indicateur"] for p in (points or {}).get("forts", [])}
    sortie = []
    for theme, question in approfondissement.THEMES:
        s = approfondissement.slug_theme(theme)
        liste = sorted((b for b in blocs if b["theme"] == theme), key=lambda b: not b["portrait"])
        lecture = next((v["lecture"] for v in vues.get(s, []) if v.get("lecture")), None)
        sortie.append({
            "theme": theme, "slug": s, "question": question, "disponible": bool(liste) or bool(vues.get(s)),
            "a_venir": sum(1 for d in v1.values() if d["theme"] == theme) if not liste else 0,
            "cartes": [{k: b[k] for k in ("id", "libelle", "unite", "etat", "valeur_texte")} for b in liste[:2]],
            "attention": sum(1 for b in liste if b["id"] in attention),
            "forts": sum(1 for b in liste if b["id"] in forts),
            "lecture": lecture,
        })
    return sortie


def non_dit(blocs: list[dict]) -> list[dict]:
    """Ce que la fiche ne dit pas : les indicateurs sans valeur publiée, avec leur raison, par état."""
    return [{"id": b["id"], "libelle": b["libelle"], "etat": MOTS_ETAT.get(b["etat"], b["etat"]),
             "raison": b["raisons"][0] if b["raisons"] else b["phrase_etat"]}
            for b in blocs if b["etat"] not in ("valeur", "zero")]


def texte_calcul(d: dict, defs: dict) -> str:
    """Le calcul réellement appliqué par le prototype, écrit d'après son registre."""
    c = d["calcul"]
    t = c["type"]
    if t == "ratio":
        num, den = (c[k].replace("_", " ") for k in ("numerateur", "denominateur"))
        return f"Rapport de deux mesures de la source : {num} sur {den}, multiplié par {c['facteur']}."
    if t == "evolution":
        return f"Taux annuel moyen entre deux années distantes de {c['ecart']} ans."
    if t == "par_habitant":
        return f"Mesure de la source rapportée à la population municipale, multipliée par {c['facteur']}."
    return {"referentiel_population": "Population municipale du référentiel géographique.",
            "valeur": "Valeur publiée par le producteur, reprise telle quelle.",
            "colonne_valeur": "Valeur publiée par le producteur, reprise telle quelle.",
            "colonnes_ratio": "Rapport de deux colonnes du fichier du producteur.",
            "somme_colonnes": "Somme des flux annuels du fichier du producteur.",
            "somme_subventions": "Somme des subventions attribuées, projet par projet.",
            "categorie": "Catégorie attribuée par le producteur."}.get(t, "")


def histogramme(valeurs: list[float], decimales: int, cases: int = 12) -> list[dict]:
    """Répartition des communes par tranches de valeur : elle montre la forme, jamais qui est où (RG20)."""
    if len(valeurs) < 2:
        return []
    tri = sorted(valeurs)
    bas, haut = tri[0], tri[int(0.98 * (len(tri) - 1))]  # les valeurs extrêmes rejoignent la dernière tranche
    if haut <= bas:
        return []
    pas = (haut - bas) / cases
    compte = [0] * cases
    for v in tri:
        compte[min(int((v - bas) / pas), cases - 1)] += 1
    return [{"de": formater(bas + i * pas, decimales), "a": formater(bas + (i + 1) * pas, decimales), "n": n}
            for i, n in enumerate(compte)]


def texte_valeur(d: dict, v: float | None, t: str | None) -> str | None:
    if d["agregation"] == "categorie":
        return t
    return formater(v, d["decimales"], d["agregation"] == "evolution")


def ligne_epci(d: dict, e: dict, valeur: tuple | None) -> dict:
    diffusee = valeur is not None and valeur[1] in ("valeur", "zero")
    return {"n": e["nom"], "s": e["slug"], "t": texte_valeur(d, valeur[0], None) if diffusee else None,
            "m": None if diffusee else MOTS_ETAT.get(valeur[1] if valeur else "hors_couverture", "")}


NIVEAUX_OUTILS = ("commune", "epci", "departement")


def charger_outils(cfg=CONFIG) -> list[dict]:
    """Outils spécialisés (F-FIC-07), lus dans le brouillon `contenus/outils.yaml`."""
    return yaml.safe_load(lire_texte(cfg.racine / "contenus" / "outils.yaml"))["outils"]


def liens_outils(outils: list[dict], niveau: str, code: str) -> list[dict]:
    """Liens « Aller plus loin » d'un territoire, dans l'ordre du fichier (aucun classement).

    Une adresse vérifiée reçoit le code du territoire à la place de `{code}` ; sans adresse vérifiée pour ce niveau,
    le lien mène à l'accueil de l'outil et la fiche dit qu'il faut y choisir le territoire. Une adresse qui garderait
    une accolade après substitution est une erreur du fichier : la publication s'arrête plutôt que de la publier.
    """
    if niveau not in NIVEAUX_OUTILS:
        raise ValueError(f"niveau inconnu pour les outils : {niveau}")
    liens = []
    for o in outils:
        if niveau not in o["niveaux"]:
            continue
        modele = (o.get("adresses") or {}).get(niveau)
        url = modele.replace("{code}", str(code)) if modele else o["accueil"]
        if "{" in url or "}" in url or not url.startswith("https://"):
            raise ValueError(f"adresse d'outil mal formée pour {o['id']} ({niveau}) : {url}")
        liens.append({"id": o["id"], "nom": o["nom"], "organisme": o["organisme"],
                      "usage": " ".join(o["usage"].split()), "url": url, "prerempli": bool(modele)})
    return liens


def publier_catalogue(con, sortie: Path, defs: dict, v1: dict, sources: dict, epci_noms: dict, communes: list[dict],
                      cfg=CONFIG, methodes: dict | None = None, alertes: dict | None = None) -> list[dict]:
    """Catalogue des indicateurs (calculés et attendus) et fiche de chacun : définition, calcul, valeurs par commune."""
    entrees = []
    references = dict(con.execute("SELECT indicateur || '|' || niveau, valeur FROM references_terr "
                                  "WHERE niveau IN ('departement', 'france') AND (niveau = 'france' OR code = ?)",
                                  [cfg.departement_pilote]).fetchall())
    ids = list(dict.fromkeys([*v1, *defs]))
    ordre_themes = [t for t, _ in approfondissement.THEMES]
    ids.sort(key=lambda i: ordre_themes.index((v1.get(i) or defs[i])["theme"]))
    for ind in ids:
        d, cible = defs.get(ind), v1.get(ind)
        base = d or cible
        id_slug = slug(f"{ind}-{base['libelle']}")
        theme = base["theme"]
        usages = (cible or {}).get("usages") or []
        entree = {"id": ind, "slug": id_slug, "libelle": base["libelle"], "theme": theme,
                  "theme_slug": approfondissement.slug_theme(theme), "unite": base.get("unite"),
                  "calcule": d is not None, "usages": usages if isinstance(usages, list) else [usages],
                  "definition": (cible or {}).get("definition"), "maille": (cible or {}).get("maille_min"),
                  "visible_dans": VISIBLES_DANS.get(ind), "methode": (methodes or {}).get(ind)}
        entrees.append(entree)
        fiche = entree | {"sources_attendues": len((cible or {}).get("sources") or []), "valeurs": [], "epci": [],
                          "histogramme": [], "etats": [], "references": []}
        if d:
            source = sources[d["source"]]
            lignes = {r[0]: r[1:] for r in con.execute(
                "SELECT code, valeur, texte, etat, fiabilite, periode FROM valeurs "
                "WHERE type = 'commune' AND indicateur = ?",
                [ind]).fetchall()}
            signe = d["agregation"] == "evolution"
            valeurs, comptes, nums, periodes = [], {}, [], set()
            for c in communes:
                v, t, etat, fiab, periode = lignes.get(c["code"], (None, None, "hors_couverture", None, None))
                diffusee = etat in ("valeur", "zero")
                comptes[etat] = comptes.get(etat, 0) + 1
                if diffusee and v is not None:
                    nums.append(v)
                if periode:
                    periodes.add(periode)
                valeurs.append({"c": c["code"], "n": c["nom"], "s": c["slug"], "e": epci_noms.get(c["epci"], {}).get("nom"),
                                "t": texte_valeur(d, v, t) if diffusee else None, "p": periode if diffusee else None,
                                "m": None if diffusee else MOTS_ETAT.get(etat, etat),
                                "f": MOTS_FIABILITE.get(fiab) if diffusee and fiab else None})
            epci = {r[0]: r[1:] for r in con.execute(
                "SELECT code, valeur, etat FROM valeurs WHERE type = 'epci' AND indicateur = ?", [ind]).fetchall()}
            fiche |= {
                "source": source, "calcul_texte": texte_calcul(d, defs),
                "fiabilite_mot": MOTS_FIABILITE.get(d["fiabilite_base"]),
                "comparable": bool(d.get("comparable")), "sens": d.get("sens"),
                "periode": max(periodes) if len(periodes) == 1 else None,
                "ecart_definition": ECARTS_DEFINITION.get(ind),
                "valeurs": valeurs,
                "etats": [{"mot": MOTS_ETAT.get(k, k), "n": n} for k, n in sorted(comptes.items(), key=lambda x: -x[1])],
                "histogramme": [] if d["agregation"] == "categorie" else histogramme(nums, d["decimales"]),
                "references": [{"nom": nom, "texte": formater(references[f"{ind}|{niv}"], d["decimales"], signe)}
                               for niv, nom in (("departement", "Côte-d'Or"), ("france", "France"))
                               if references.get(f"{ind}|{niv}") is not None],
                "epci": [ligne_epci(d, e, epci.get(c)) for c, e in sorted(epci_noms.items(), key=lambda x: x[1]["nom"])],
                # Anomalies par ordre alphabétique des communes : elles disent quoi vérifier, sans rien classer.
                "anomalies": [{"c": c["code"], "n": c["nom"], "s": c["slug"], "niveau": a["niveau"], "texte": a["texte"]}
                              for c in sorted(communes, key=lambda x: x["nom"])
                              for a in (alertes or {}).get((c["code"], ind), [])],
            }
        ecrire(sortie / "indicateurs" / f"{id_slug}.json", fiche)
    ecrire(sortie / "catalogue.json", entrees)
    return entrees


def serie_de_vue(v: dict, regle: dict) -> tuple[list, list] | None:
    """(années, valeurs) d'une vue en courbe ou en histogramme empilé, selon la règle de `dimensions.yaml` : une
    série nommée (ou de rang donné), ou la somme des catégories. Une année incomplète vaut None, jamais une somme
    partielle."""
    if v.get("type") == "courbe":
        cible = regle.get("serie", 0)
        series = v["series"]
        s = series[cible] if isinstance(cible, int) else next((x for x in series if x["nom"] == cible), None)
        if s is None:
            return None
        return [p[0] for p in s["points"]], [p[1] for p in s["points"]]
    if v.get("type") == "barres_annuelles":
        return v["annees"], v["valeurs"]
    if v.get("type") == "empilees" and regle.get("somme"):
        annees = [int(a) if str(a).isdigit() else a for a in v["periodes"]]
        sommes = []
        for i in range(len(annees)):
            parts = [c["valeurs"][i] for c in v["categories"]]
            sommes.append(None if any(x is None for x in parts) else round(sum(parts), 3))
        return annees, sommes
    return None


def publier_series(sortie: Path, modele: dict, vues: dict, sources: dict) -> dict[str, dict]:
    """Axe du temps : une série par fichier (`series/<id>.json`), pour chaque territoire publié, sur les mêmes années.
    Rend la description courte de chaque série publiée."""
    publiees = {}
    for d in modele["dimensions"]:
        for regle in d.get("series", []):
            par_territoire, titre, unite, source = {}, None, None, None
            for (_, code), themes in vues.items():
                v = next((x for x in themes.get(regle["theme"], []) if x["id"] == regle["vue"]), None)
                if not v:
                    continue
                trouvee = serie_de_vue(v, regle)
                if trouvee:
                    par_territoire[code] = dict(zip(*trouvee, strict=True))
                    titre, unite, source = v["titre"], regle.get("unite", v.get("unite")), v.get("source")
            if not par_territoire:
                continue
            annees = sorted({a for s in par_territoire.values() for a in s})
            nom = regle.get("titre") or (regle.get("serie") if isinstance(regle.get("serie"), str) else titre)
            publiees[regle["id"]] = {"id": regle["id"], "titre": nom, "unite": unite, "carte": bool(regle.get("carte")),
                                     "source": sources.get(source, {}).get("producteur"),
                                     "periode": f"{annees[0]}-{annees[-1]}"}
            ecrire(sortie / "series" / f"{regle['id']}.json", publiees[regle["id"]] | {
                "annees": annees,
                "valeurs": {c: [s.get(a) for a in annees] for c, s in sorted(par_territoire.items())}})
    return publiees


def publier_analyse(sortie: Path, cfg=CONFIG, vues: dict | None = None, sources: dict | None = None,
                    anticipation: dict | None = None) -> None:
    """« Lire le territoire » : les dimensions de `contenus/dimensions.yaml`, avec le titre, l'unité, la période et
    l'origine de chaque couche publiée, et leurs séries. Une couche ou une série absente (source pas encore intégrée)
    est omise."""
    chemin = sortie / "cartes" / "couches.json"
    if not chemin.exists():
        return
    couches = {c["slug"]: c for c in json.loads(lire_texte(chemin))}
    modele = yaml.safe_load(lire_texte(cfg.racine / "contenus" / "dimensions.yaml"))
    series = publier_series(sortie, modele, vues or {}, sources or {})

    def decrire(slugs: list[str]) -> list[dict]:
        return [{k: couches[s].get(k) for k in ("slug", "titre", "unite", "periode", "mode", "fiche", "famille")}
                | ({"categories": True} if couches[s].get("categories") else {})
                | ({"rapport": True} if couches[s].get("rapport") else {})
                | ({"ligne": couches[s]["repartition"]["ligne"]} if couches[s].get("repartition") else {})
                for s in slugs if s in couches]

    def repartitions(d: dict) -> list[dict]:
        """Une entrée par vue déclarée, avec ses lignes publiées en couches, dans l'ordre de la vue."""
        sortie = []
        for regle in d.get("repartitions", []):
            slugs = [s for s, c in couches.items() if (r := c.get("repartition"))
                     and (r["theme"], r["vue"]) == (regle["theme"], regle["vue"])]
            if slugs:
                sortie.append({"titre": couches[slugs[0]]["repartition"]["titre"], "couches": decrire(slugs)})
        return sortie

    ecrire(sortie / "analyse.json", {
        "axes": modele["axes"],
        "anticiper": anticipation,
        "dimensions": [{**{k: d[k] for k in ("id", "nom", "question", "metiers", "usages")},
                        "aplats": decrire(d["aplats"]), "symboles": decrire(d["symboles"]),
                        "repartitions": repartitions(d),
                        "series": [series[r["id"]] for r in d.get("series", []) if r["id"] in series]}
                       for d in modele["dimensions"]],
    })


def couche_nuances(con, communes: list[dict], sources: dict) -> dict:
    """Nuance la plus représentée parmi les conseillers municipaux élus en 2026 (demande de T du 15 novembre).

    Par commune seulement : un conseil communautaire n'a pas de nuance. Une commune à égalité entre deux nuances, ou
    sans élu dans les fichiers, reste « pas encore disponible » plutôt que de recevoir une couleur choisie."""
    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
    nu = nuances.Nuances(con, communes[0]["departement"], passage)
    lignes = {}
    for c in communes:
        m = nu.majorite(c["code"])
        lignes[c["code"]] = None if not m else (m["famille"] or "divers", m["libelle"] + (
            f" ({m['nuance']})" if m["nuance"] else "") + f" · {m['elus']} élus sur {m['total']}")
    cou = cartographie.couche_categories(
        "nuance-du-conseil-municipal", "Nuance la plus représentée au conseil municipal", "Acteurs et gouvernance",
        sources["S333"]["producteur"], "2026", lignes, nu.familles, grille_ordre(nu))
    cou["methode"] = [
        "Nuance attribuée par le ministère de l'Intérieur à la liste de chaque conseiller élu en mars 2026 ; la "
        "couleur est celle de la nuance la plus représentée au conseil. « Nuance non attribuée » : le ministère n'en a "
        "pas donné, comme dans la plupart des petites communes.",
        "Familles de couleur proposées, à valider : le libellé du ministère reste affiché au survol. Aucun classement.",
    ]
    return cou


def couches_du_territoire(con, noms: dict, epci_de: dict, sources: dict, reglage: dict,
                          rampe_du_theme: dict) -> list[dict]:
    """Ce qui domine dans chaque commune : occupation du sol, orientation agricole, premier secteur employeur
    (demande de T du 16 novembre). Catégories de `contenus/cartes.yaml`, parts de surface en aplats."""
    from .vues.base import _a_colonnes, _millesime_url, _par_commune, _vers_communes, derniere_periode, libelles_metadonnees
    from .vues.economie import SANS_EXPLOITATION, _une_valeur

    cats = reglage.get("categories") or {}
    sortie = []
    millesime = lambda sid: (re.findall(r"(?:19|20)\d\d", sources[sid]["nom"]) or [None])[-1]  # noqa: E731
    # Occupation du sol (S340) : parts des postes de Corine Land Cover, lues en surfaces pour réunir les communes
    # fusionnées depuis 2018.
    if _a_colonnes(con, "brut_S340", "insee_com", "st_area") and cats.get("occupation_sol"):
        postes = {"artificialise": "s1", "agricole": "s2", "foret": "s3", "humide": "s4", "eau": "s5"}
        surfaces = _vers_communes(con, _par_commune(con, "SELECT insee_com, TRY_CAST(st_area AS DOUBLE), " + ", ".join(
            f"coalesce(TRY_CAST({c} AS DOUBLE), 0)" for c in postes.values()) + " FROM brut_S340"))
        parts: dict[str, dict[str, float]] = {}
        par_epci: dict[str, list[float]] = {}
        dep_tot = [0.0] * (len(postes) + 1)
        for c, ls in surfaces.items():
            if c not in noms:
                continue
            tot = [sum(x[i] or 0 for x in ls) for i in range(len(postes) + 1)]
            if tot[0]:
                parts[c] = {p: 100 * v / tot[0] for p, v in zip(postes, tot[1:], strict=True)}
                dep_tot = [a + b for a, b in zip(dep_tot, tot, strict=True)]
                if epci_de.get(c):
                    cumul = par_epci.setdefault(epci_de[c], [0.0] * (len(postes) + 1))
                    par_epci[epci_de[c]] = [a + b for a, b in zip(cumul, tot, strict=True)]
        source, periode = sources["S340"]["producteur"], millesime("S340")
        familles = cats["occupation_sol"]
        lignes = {}
        for c in noms:
            if c not in parts:
                lignes[c] = None
                continue
            p = parts[c]
            dominant = max(familles, key=lambda f: p.get(f, 0))
            detail = ", ".join(f"{familles[f]['libelle'].lower()} {formater(p[f])} %" for f in familles if f != dominant)
            lignes[c] = (dominant, f"{familles[dominant]['libelle']} : {formater(p[dominant])} % de la surface ({detail})")
        cou = cartographie.couche_categories("occupation-du-sol-dominante", "Occupation du sol dominante", "Foncier",
                                             source, periode, lignes, familles, list(familles), "--sol-")
        cou["methode"] = ["Poste de Corine Land Cover (niveau 1) qui couvre la plus grande part de la commune, d'après "
                          "les surfaces calculées par l'OFB. Corine Land Cover ne cartographie pas les surfaces de "
                          "moins de 25 hectares : un bourg peut se fondre dans les terres qui l'entourent."]
        sortie.append(cou)
        for poste, titre, theme in (("agricole", "Part des terres agricoles", "Emploi et économie"),
                                    ("foret", "Part des forêts et milieux semi-naturels", "Foncier"),
                                    ("artificialise", "Part des territoires artificialisés", "Foncier")):
            valeurs = {c: (p[poste], "zero" if p[poste] == 0 else "valeur") for c, p in parts.items()}
            cou = cartographie.couche(slug(titre), titre, theme, "% de la surface", source, periode, 0, valeurs,
                                      rampe=rampe_du_theme.get(theme))
            sous = cartographie.couche(slug(titre), titre, theme, "% de la surface", "", None, 0, {
                e: (100 * t[list(postes).index(poste) + 1] / t[0], "valeur") for e, t in par_epci.items() if t[0]},
                rampe=rampe_du_theme.get(theme))
            cou["epci"] = {k: sous[k] for k in ("classes", "etats", "valeurs", "maximum")}
            if dep_tot[0]:
                part = 100 * dep_tot[list(postes).index(poste) + 1] / dep_tot[0]
                cou["departement"] = {"t": formater(part), "v": round(part, 3)}
            cou["methode"] = ["Surface du poste de Corine Land Cover (niveau 1) rapportée à celle de la commune.",
                              "Cinq classes à effectifs voisins, établies sur les communes du département."]
            sortie.append(cou)
    # Orientation agricole (S317) : trois familles ; sans exploitation, non classée ou fusion : un état.
    if _a_colonnes(con, "brut_S317", "code_geographique", "otex_12_postes") and cats.get("orientation_agricole"):
        familles = cats["orientation_agricole"]
        famille_de = {o: f for f, x in familles.items() for o in x["otex"]}
        otex = _vers_communes(con, _par_commune(con, "SELECT code_geographique, otex_12_postes FROM brut_S317"))
        lignes = {}
        for c in noms:
            etat, lib = _une_valeur(otex.get(c, []))
            if etat == "valeur" and lib in famille_de:
                lignes[c] = (famille_de[lib], lib)
            elif etat == "valeur":
                lignes[c] = "Aucune exploitation" if lib == SANS_EXPLOITATION else "Exploitations non classées"
            elif etat == "plusieurs":
                lignes[c] = "Non calculable (communes fusionnées)"
            else:
                lignes[c] = MOTS_ETAT_SECRET if etat == "secret" else None
        cou = cartographie.couche_categories("orientation-agricole-dominante", "Orientation agricole dominante",
                                             "Emploi et économie", sources["S317"]["producteur"], _millesime_url("S317"),
                                             lignes, familles, list(familles), "--otex-")
        cou["methode"] = ["Orientation technico-économique de la commune au recensement agricole : la production qui fait "
                          "au moins les deux tiers de celle des exploitations ayant leur siège dans la commune, "
                          "regroupée en trois familles ; le libellé détaillé est donné au survol."]
        sortie.append(cou)
    # Premier grand secteur employeur (S042, Flores) : salariés au 31 décembre, trois grands secteurs.
    if _a_colonnes(con, "brut_S042", "ACTIVITY", "FLORES_MEASURE") and cats.get("secteur"):
        familles = cats["secteur"]
        famille_de = {a: f for f, x in familles.items() for a in x["activites"]}
        annee = derniere_periode(con, "brut_S042")
        noms_a17 = libelles_metadonnees("S042", "ACTIVITY")
        statut = "OBS_STATUS" if "OBS_STATUS" in colonnes(con, "brut_S042") else "NULL"
        brut: dict[str, dict[str, float | None]] = {}
        statuts: dict[str, set[str]] = {}
        for g, a, v, st in con.execute(
                f"SELECT GEO, ACTIVITY, TRY_CAST(OBS_VALUE AS DOUBLE), {statut} FROM brut_S042 WHERE GEO_OBJECT = 'COM' "
                "AND FLORES_MEASURE = 'EMPL3112' AND NUMBER_EMPL = '_T' AND LEGAL_FORM_WITH_PUBLIC = '1T9X7' "
                "AND TIME_PERIOD = ?", [annee]).fetchall():
            code, st = str(g).zfill(5), str(st or "A").upper()
            brut.setdefault(code, {})[a] = v if st == "A" else None
            statuts.setdefault(code, set()).add(st)
        seuil = CONFIG.denominateur_non_diffusion
        lignes = {}
        for c in noms:
            b = brut.get(c)
            calculable, etat = etat_secteur(b, statuts.get(c, set()), famille_de, seuil)
            if not calculable:
                lignes[c] = etat
                continue
            total = b["_T"]
            somme = {f: sum(b.get(a) or 0 for a in famille_de if famille_de[a] == f) for f in familles}
            f = max(familles, key=lambda x: somme[x])
            detail = max((a for a in famille_de if famille_de[a] == f), key=lambda a: b.get(a) or 0)
            lignes[c] = (f, f"{familles[f]['libelle']} : {formater(100 * somme[f] / total)} % des "
                            f"{formater(total)} salariés (premier secteur détaillé : "
                            f"{noms_a17.get(detail, detail).lower()})")
        cou = cartographie.couche_categories("premier-grand-secteur-employeur", "Premier grand secteur employeur",
                                             "Emploi et économie", sources["S042"]["producteur"], annee, lignes,
                                             familles, list(familles), "--secteur-")
        cou["methode"] = [
            "Grand secteur qui emploie le plus de salariés au 31 décembre dans les établissements de la commune "
            "(Flores, 17 secteurs regroupés en trois). Les non-salariés, dont la plupart des exploitants agricoles, ne "
            "sont pas comptés : l'occupation du sol et l'orientation agricole complètent la lecture.",
            f"Moins de {seuil} salariés : pas de premier secteur, comme pour les indicateurs."]
        sortie.append(cou)
    return sortie


def couches_des_taux(con, noms: dict, epci_de: dict, sources: dict, reglage: dict, rampe_du_theme: dict) -> list[dict]:
    """Taxe foncière sur le bâti (S363) : le taux voté par chaque commune, son évolution depuis la première année du
    fichier, et le taux voté par l'intercommunalité. Un taux ne s'additionne pas : seule la couche intercommunale a une
    valeur à l'échelle des intercommunalités, la leur ; aucune n'en a pour le département."""
    from .vues.institutions import lire_taux, part_du_taux, taux_des_epci, texte_taux

    taux = lire_taux(con)
    annees = sorted({a for par_annee in taux.values() for a in par_annee})
    familles = (reglage.get("categories") or {}).get("evolution_taux")
    if not annees or "S363" not in sources or not familles:
        return []
    premiere, derniere = annees[0], annees[-1]
    theme, source = "Finances locales", sources["S363"]["producteur"]
    rampe = rampe_du_theme.get(theme)
    classes = ("Cinq classes à effectifs voisins, établies sur les communes du département. Couche hors du registre des "
               "indicateurs : à valider.")
    base = ("Le taux s'applique à la valeur cadastrale de chaque bien, que la carte ne montre pas : deux taux égaux ne font "
            "pas le même impôt.")

    def lu(code: str, annee: int, part: str) -> tuple[float | None, str]:
        par_annee = taux.get(code, {})
        if annee not in par_annee:
            return None, "hors_couverture"
        if par_annee[annee] is None:
            return None, "Non calculable (communes fusionnées)"
        v = part_du_taux(par_annee[annee], "bati", part)
        return (None, "pas_encore_disponible") if v is None else (v, "zero" if v == 0 else "valeur")

    def decimales_du_producteur(cou: dict) -> dict:
        for x in cou["valeurs"].values():
            if "v" in x:
                x["t"] = texte_taux(x["v"])
        return cou

    titre = "Taux communal de taxe foncière sur le bâti"
    communal = decimales_du_producteur(cartographie.couche(
        slug(titre), titre, theme, "%", source, str(derniere), 2, {c: lu(c, derniere, "commune") for c in noms},
        rampe=rampe))
    communal["methode"] = ["Taux voté par la commune, tel que la DGFiP le publie. " + base,
                           "Pas de valeur pour une intercommunalité ni pour le département : un taux ne s'additionne pas.",
                           classes]
    lignes = {}
    for c in noms:
        (v0, e0), (v1, e1) = lu(c, premiere, "commune"), lu(c, derniere, "commune")
        if v0 is None or v1 is None:
            etat = e1 if v1 is None else e0
            lignes[c] = cartographie.MOTS_ETAT.get(etat, etat)
        elif v1 == v0:
            lignes[c] = ("inchange", f"Même taux qu'en {premiere} : {texte_taux(v1)} %")
        else:
            lignes[c] = ("releve" if v1 > v0 else "abaisse",
                         f"{'Relevé' if v1 > v0 else 'Abaissé'} : {texte_taux(v1)} % en {derniere}, contre "
                         f"{texte_taux(v0)} % en {premiere}")
    titre = "Évolution du taux communal de taxe foncière sur le bâti"
    evolution = cartographie.couche_categories(slug(titre), titre, theme, source, f"{premiere}-{derniere}", lignes,
                                               familles, list(familles), "--taux-")
    evolution["methode"] = [
        "Taux voté par la commune la dernière année du fichier, comparé à celui de la première : plus haut, plus bas ou le "
        "même. Aucun seuil : le moindre écart compte, et un taux revenu à son niveau de départ compte comme le même.",
        "La première année est celle où la part départementale de la taxe est passée aux communes : un taux plus ancien ne "
        "se compare pas."]
    titre = "Taux intercommunal de taxe foncière sur le bâti"
    intercommunal = decimales_du_producteur(cartographie.couche(
        slug(titre), titre, theme, "%", source, str(derniere), 2, {c: lu(c, derniere, "epci") for c in noms},
        rampe=rampe))
    propres = taux_des_epci(taux)
    lignes_epci = {}
    for e in sorted({x for x in epci_de.values() if x}):
        v = propres.get(e, {}).get(derniere, {}).get("bati")
        lignes_epci[e] = (None, "pas_encore_disponible") if v is None else (v, "zero" if v == 0 else "valeur")
    if any(etat in ("valeur", "zero") for _, etat in lignes_epci.values()):
        sous = decimales_du_producteur(cartographie.couche(slug(titre), titre, theme, "%", "", None, 2, lignes_epci,
                                                           rampe=rampe))
        intercommunal["epci"] = {k: sous[k] for k in ("classes", "etats", "valeurs", "maximum")}
    intercommunal["methode"] = [
        "Taux voté par l'intercommunalité dont la commune est membre, le même pour toutes ses communes ; il s'ajoute au "
        "taux communal. " + base, classes]
    return [communal, evolution, intercommunal]


def famille_de_producteur(par_producteur: dict[str, str], producteur: str | None) -> str | None:
    """Famille de provenance d'une couche d'après son producteur ; une couche calculée cite plusieurs producteurs à la
    suite (« INSEE, DGCL ; … ; Cerema ») : le premier cité, celui de la mesure, compte (même règle que
    `site/src/lib/provenance.js`)."""
    if not producteur:
        return None
    if producteur in par_producteur:
        return par_producteur[producteur]
    debuts = [k for k in par_producteur if producteur.startswith((f"{k} ;", f"{k},"))]
    return par_producteur[max(debuts, key=len)] if debuts else None


def annee_du_fichier(sid: str, verrou: dict | None = None) -> str | None:
    """Année du fichier acquis, lue au verrou dans son titre (« … - 01 novembre 2026 », « rna_waldec_20261001… ») :
    l'année d'un répertoire tenu à jour en continu, jamais écrite en dur. Un titre sans année (la base Mérimée) :
    l'année de l'acquisition, état du répertoire ce jour-là (RG37 : une date sur chaque valeur)."""
    entree = (lire_verrou() if verrou is None else verrou).get(sid, {})
    for f in entree.get("fichiers", []):
        trouvees = re.findall(r"(?<!\d)((?:19|20)\d\d)", f.get("titre", ""))
        if trouvees:
            return trouvees[-1]
    return str(entree.get("acquis_le") or "")[:4] or None


def compter_par_territoire(comptes, noms: dict, epci_de: dict, passage: dict) -> tuple[dict, dict, float]:
    """Effectifs d'un registre par commune, par intercommunalité et pour le département. Une entrée rattachée à
    plusieurs communes (« 21231;21166 ») compte une fois dans chacune, mais une seule fois dans l'intercommunalité
    qu'elles partagent et une seule fois pour le département : la somme des communes la compterait deux fois. Une
    commune absente du registre compte zéro."""
    effectifs = dict.fromkeys(noms, 0.0)
    par_epci = dict.fromkeys(sorted({epci_de[c] for c in noms if epci_de.get(c)}), 0.0)
    total = 0.0
    for codes, n in comptes:
        lus = (x.strip().zfill(5) for x in str(codes or "").split(";") if x.strip())
        ici = {passage.get(c, c) for c in lus} & effectifs.keys()
        for c in ici:
            effectifs[c] += n or 0
        for e in {epci_de[c] for c in ici if epci_de.get(c)}:
            par_epci[e] += n or 0
        total += (n or 0) if ici else 0
    return effectifs, par_epci, total


def couches_des_registres(con, noms: dict, epci_de: dict, sources: dict, rampe_du_theme: dict,
                          habitants: tuple[dict, dict]) -> list[dict]:
    """Couches tirées des registres administratifs, pour « Lire le territoire » (demande de T du 17 novembre :
    rassembler le plus possible de données et d'indicateurs) : établissements inscrits au répertoire SIRENE,
    associations du répertoire national (RNA), immeubles protégés au titre des monuments historiques (Mérimée). Les
    employeurs (INSEE, Flores) et les subventions de l'État (DGCL) ont déjà leur couche : pas de doublon.

    Un effectif est rapporté à la population municipale, ou laissé tel quel s'il ne dépend pas du nombre d'habitants ;
    une intercommunalité reçoit les entrées de ses communes, rapportées à sa population (RG10), le département celles
    de toutes ses communes (`compter_par_territoire`). Une commune absente du registre compte zéro : c'est ce que dit
    le registre, pas une estimation."""
    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall()) if existe(con, "ref_passage") \
        else {}
    communes_hab, epci_hab = habitants
    dep_hab = sum(communes_hab.values())
    sortie = []

    def ajouter(titre: str, theme: str, sid: str, comptes, pour: float | None, unite: str, decimales: int,
                effectif: str, periode: str | None, methode: list[str]) -> None:
        effectifs, par_epci, total = compter_par_territoire(comptes, noms, epci_de, passage)
        etat = lambda v: (v, "zero" if v == 0 else "valeur")  # noqa: E731
        lignes = {c: etat(v) for c, v in effectifs.items()}
        lignes_epci = {e: etat(v) for e, v in par_epci.items()}
        if pour:
            lignes, lignes_epci = rapporter(lignes, communes_hab, pour), rapporter(lignes_epci, epci_hab, pour)
            total = total * pour / dep_hab if dep_hab else None
        rampe = rampe_du_theme.get(theme)
        cou = cartographie.couche(slug(titre), titre, theme, unite, sources[sid]["producteur"], periode, decimales,
                                  lignes, rampe=rampe)
        sous = cartographie.couche(slug(titre), titre, theme, unite, "", None, decimales, lignes_epci, rampe=rampe)
        cou["epci"] = {k: sous[k] for k in ("classes", "etats", "valeurs", "maximum")}
        if total is not None:
            cou["departement"] = {"t": formater(total, decimales), "v": round(total, 3)}
        if pour:
            for c, v in effectifs.items():  # l'effectif d'origine accompagne le taux au survol
                if "t" in cou["valeurs"].get(c, {}):  # « 1 association active », « 3 associations actives »
                    mots = effectif if v >= 2 else re.sub(r"(\w+)s\b", r"\1", effectif)
                    cou["valeurs"][c]["o"] = f"{formater(v)} {mots}"
            cou["rapport"] = True
            fois = f" × {formater(pour)}" if pour != 1 else ""
            calcul = (f"Rapporté à la population municipale publiée{fois} ; une intercommunalité additionne ses "
                      "communes.")
        else:
            calcul = "Effectif de la commune ; une intercommunalité additionne ses communes."
        cou["methode"] = [*methode, f"{calcul} Classes à effectifs voisins, établies sur les communes du département.",
                          "Couche hors du registre des indicateurs : à valider."]
        sortie.append(cou)

    if existe(con, "brut_S347") and {"code_commune", "etat"} <= set(colonnes(con, "brut_S347")):
        ajouter("Établissements inscrits au répertoire SIRENE pour 1 000 habitants", "Emploi et économie", "S347",
                con.execute("SELECT CAST(code_commune AS VARCHAR), count(*) FROM brut_S347 "
                            "WHERE fichier LIKE '%etablissements.csv' AND etat = 'A' GROUP BY 1").fetchall(),
                1000, "pour 1 000 habitants", 1, "établissements actifs", annee_du_fichier("S347"),
                ["Établissements actifs inscrits au répertoire SIRENE, quelle que soit leur activité : entreprises, "
                 "associations, administrations, mais aussi sociétés civiles immobilières et entrepreneurs sans "
                 "activité réelle. Le répertoire compte des inscriptions, pas une activité mesurée : les employeurs, "
                 "d'après l'INSEE, ont leur propre couche."])
    if existe(con, "brut_S348") and {"code_commune", "position"} <= set(colonnes(con, "brut_S348")):
        ajouter("Associations actives pour 1 000 habitants", "Revenus et social", "S348", con.execute(
            "SELECT CAST(code_commune AS VARCHAR), count(*) FROM brut_S348 WHERE position = 'A' GROUP BY 1").fetchall(),
            1000, "pour 1 000 habitants", 1, "associations actives", annee_du_fichier("S348"),
            ["Associations dont le siège est dans la commune et que le répertoire national des associations dit "
             "actives. Une association qui a cessé toute activité sans se déclarer dissoute reste comptée : le "
             "nombre dit l'inscription, pas la vitalité."])
    if existe(con, "brut_S331") and "COG_Insee_lors_de_la_protection" in colonnes(con, "brut_S331"):
        ajouter("Immeubles protégés au titre des monuments historiques", "Environnement et risques", "S331",
                con.execute("SELECT CAST(\"COG_Insee_lors_de_la_protection\" AS VARCHAR), count(*) FROM brut_S331 "
                            "GROUP BY 1").fetchall(),
                None, "immeubles protégés", 0, "immeubles protégés", annee_du_fichier("S331"),
                ["Immeubles classés ou inscrits au titre des monuments historiques (base Mérimée), rattachés à la "
                 "commune où ils ont été protégés, puis à la commune d'aujourd'hui. Chacun crée en général un "
                 "périmètre de protection de ses abords, où les travaux passent par l'architecte des bâtiments de "
                 "France. Un immeuble protégé sur plusieurs communes compte dans chacune, mais une seule fois pour "
                 "leur intercommunalité et pour le département."])
    return sortie


def _minuscule(texte: str) -> str:
    """« Moins de 15 ans » → « moins de 15 ans » ; « CAP, BEP » reste tel quel."""
    return texte[:1].lower() + texte[1:] if texte[1:2].islower() else texte


def part_dans_la_vue(vue: dict | None, libelle: str) -> tuple[float | None, str]:
    """(part, état) d'une ligne dans la vue d'un territoire. Une vue non publiée garde son état (« Moins de 20 cas »,
    secret, hors du fichier) ; une ligne absente d'une vue publiée reste sans valeur, jamais un zéro."""
    if vue is None:
        return None, "hors_couverture"
    if vue["type"] != "repartition":
        raison, etat = vue.get("raison") or "", vue.get("etat")
        if etat == "non_diffuse_maille" and raison.startswith("Moins de "):
            return None, raison.split(" : ")[0]
        return None, etat if etat in cartographie.MOTS_ETAT else "pas_encore_disponible"
    ligne = next((x for x in vue["lignes"] if x["libelle"] == libelle), None)
    if ligne is None or ligne.get("mesure") is None:
        return None, "pas_encore_disponible"
    return ligne["mesure"], "zero" if ligne["mesure"] == 0 else "valeur"


def couches_des_repartitions(vues: dict, cle_departement: tuple | None, communes: list[str], epci_codes: list[str],
                             sources: dict, rampe_du_theme: dict, cfg=CONFIG) -> list[dict]:
    """Répartitions des vues détaillées en couches, pour « Lire le territoire » (demande de T du 17 novembre :
    rassembler le plus possible de données) : chaque ligne d'une vue déclarée dans `contenus/dimensions.yaml`
    (`repartitions`) devient une couche. La commune, l'intercommunalité et le département prennent chacun la part de
    leur propre fiche : la carte dit exactement ce que disent les fiches."""
    modele = yaml.safe_load(lire_texte(cfg.racine / "contenus" / "dimensions.yaml"))
    themes = {approfondissement.slug_theme(t): t for t, _ in approfondissement.THEMES}
    sortie = []
    for d in modele["dimensions"]:
        for regle in d.get("repartitions", []):
            def vue_de(cle, regle=regle):
                return next((v for v in vues.get(cle, {}).get(regle["theme"], []) if v["id"] == regle["vue"]), None)

            dep = vue_de(cle_departement) if cle_departement else None
            # Lignes, titre et méthode : ceux de la vue publiée qui a le plus de lignes, celle du département d'abord ;
            # une ligne sans valeur dans une fiche n'en fait pas disparaître la couche.
            publiees = [v for v in (dep, *(vue_de(("commune", c)) for c in communes))
                        if v and v["type"] == "repartition" and v["lignes"]]
            if not publiees:
                continue
            gabarit = max(publiees, key=lambda v: len(v["lignes"]))
            theme = themes[regle["theme"]]
            unite = f"% des {gabarit['unite_valeur']}" if gabarit["unite"] == "%" and gabarit.get("unite_valeur") \
                else gabarit["unite"]
            par_commune = {c: vue_de(("commune", c)) for c in communes}
            par_epci = {e: vue_de(("epci", e)) for e in epci_codes}
            recensement = any(x.get("fiabilite") for x in gabarit["lignes"])
            for ligne in gabarit["lignes"]:
                libelle = ligne["libelle"]
                if libelle in regle.get("sauf", []):
                    continue
                titre = f"{gabarit['titre']} : {_minuscule(libelle)}"
                rampe = rampe_du_theme.get(theme)
                cou = cartographie.couche(slug(titre), titre, theme, unite, sources[gabarit["source"]]["producteur"],
                                          (dep or gabarit).get("periode"), 1,
                                          {c: part_dans_la_vue(v, libelle) for c, v in par_commune.items()},
                                          rampe=rampe)
                lignes_epci = {e: part_dans_la_vue(v, libelle) for e, v in par_epci.items()}
                if any(e in ("valeur", "zero") for _, e in lignes_epci.values()):
                    sous = cartographie.couche(slug(titre), titre, theme, unite, "", None, 1, lignes_epci, rampe=rampe)
                    cou["epci"] = {k: sous[k] for k in ("classes", "etats", "valeurs", "maximum")}
                v_dep, e_dep = part_dans_la_vue(dep, libelle)
                if v_dep is not None:
                    cou["departement"] = {"t": formater(v_dep, 1), "v": round(v_dep, 3)}
                # L'effectif d'origine et, au recensement, une fiabilité réduite accompagnent la part au survol.
                for c, v in par_commune.items():
                    x = next((y for y in v["lignes"] if y["libelle"] == libelle), None) \
                        if v and v["type"] == "repartition" else None
                    if x and "t" in cou["valeurs"].get(c, {}) and x.get("valeur") is not None \
                            and gabarit.get("unite_valeur"):
                        mots = gabarit["unite_valeur"] if round(x["valeur"]) >= 2 else re.sub(
                            r"(\w+)s\b", r"\1", gabarit["unite_valeur"])
                        fiab = f" · {x['fiabilite_mot'].lower()}" if x.get("fiabilite") in ("B", "C") else ""
                        cou["valeurs"][c]["o"] = f"{x['valeur_texte']} {mots}{fiab}"
                cou["repartition"] = {"theme": regle["theme"], "vue": regle["vue"], "titre": gabarit["titre"],
                                      "ligne": libelle}
                cou["methode"] = [
                    f"Part publiée dans la vue « {gabarit['titre']} » du thème {theme} de chaque fiche : la commune, "
                    "l'intercommunalité et le département prennent chacun la valeur de leur propre fiche.",
                    *gabarit.get("methode", []),
                    *(["Dans une petite commune, quelques cas déplacent fortement la part : une fiabilité réduite est "
                       "donnée au survol."] if recensement else []),
                    "Cinq classes à effectifs voisins, établies sur les communes du département. Couche hors du "
                    "registre des indicateurs : à valider."]
                sortie.append(cou)
    return sortie


MOTS_ETAT_SECRET = cartographie.MOTS_ETAT["secret"]
# Statuts d'une observation de Flores (métadonnées Melodi) : K « données incluses dans une autre catégorie », W « inclut
# les données d'une autre catégorie ». Ce ne sont pas des secrets : les secteurs sont regroupés par le producteur.
STATUTS_REGROUPES = {"K", "W"}
STATUTS_SECRET = {"C", "D", "N", "Q", "S"}  # mêmes codes que pour les indicateurs (proto/indicateurs.py)
SECTEURS_REGROUPES = "Non calculable (secteurs regroupés par l'INSEE)"


def etat_secteur(b: dict | None, statuts: set[str], famille_de: dict, seuil: int) -> tuple[bool, str | None]:
    """(calculable, état en clair) du premier secteur d'une commune. Secret seulement quand le producteur le déclare ;
    une valeur absente sans statut reste sans donnée, jamais un secret ni un zéro."""
    if statuts & STATUTS_REGROUPES:
        return False, SECTEURS_REGROUPES
    if statuts & STATUTS_SECRET:
        return False, MOTS_ETAT_SECRET
    if not b or b.get("_T") is None or any(b.get(a, 0) is None for a in famille_de):
        return False, None
    if b["_T"] < seuil:
        return False, f"Moins de {seuil} salariés"
    return True, None


def cartes_reglage(cfg=CONFIG) -> dict:
    """Rampes de couleur par mode de lecture, variables signées et effectifs rapportés (`contenus/cartes.yaml`)."""
    chemin = cfg.racine / "contenus" / "cartes.yaml"
    r = yaml.safe_load(lire_texte(chemin)) if chemin.exists() else {}
    return {"palettes": r.get("palettes") or {}, "divergentes": set(r.get("divergentes") or []),
            "rapports": r.get("rapports") or {}, "categories": r.get("categories") or {}}


def rampes_par_theme(reglage: dict, cfg=CONFIG) -> dict[str, list[str]]:
    """{thème d'indicateur: teintes « --carte-<mode>-<k>, #hex »} : le mode de lecture est celui qui liste le thème."""
    modele = yaml.safe_load(lire_texte(cfg.racine / "contenus" / "dimensions.yaml"))
    rampes = {}
    for dim in modele["dimensions"]:
        hexas = reglage["palettes"].get(dim["id"])
        if hexas:
            for theme in dim.get("themes", []):
                rampes[theme] = [f"--carte-{dim['id']}-{k + 1}, {h}" for k, h in enumerate(hexas)]
    return rampes


def rapporter(lignes: dict[str, tuple[float | None, str]], denominateur: dict[str, float],
              pour: float) -> dict[str, tuple[float | None, str]]:
    """Effectif × `pour` ÷ dénominateur. Un état (secret, non diffusé…) passe tel quel ; un zéro reste un zéro ; sans
    dénominateur, la valeur n'est pas encore disponible : aucun taux deviné."""
    sortie = {}
    for c, (v, e) in lignes.items():
        if v is None or e not in ("valeur", "zero"):
            sortie[c] = (None, e)
        elif not denominateur.get(c):
            sortie[c] = (None, "pas_encore_disponible")
        else:
            sortie[c] = (v * pour / denominateur[c], e)
    return sortie


def grille_ordre(nu) -> list[str]:
    return nuances.grille().get("ordre", list(nu.familles))


def publier_cartes(con, sortie: Path, defs: dict, communes: list[dict], catalogue: list[dict], sources: dict,
                   vues: dict | None = None, cle_departement: tuple | None = None) -> dict:
    """Fond, couches et aperçus du département ; renvoie la position de chaque commune sur la carte de situation."""
    if not existe(con, "brut_S002"):
        return {}
    contours = {c: json.loads(g) for c, g in con.execute("SELECT code, geometrie FROM brut_S002").fetchall()}
    epci_de = {c["code"]: c["epci"] for c in communes}
    fond = cartographie.construire_fond(contours, epci_de)
    petit = cartographie.construire_fond(contours, epci_de, cartographie.LARGEUR_APERCU)
    noms = {c["code"]: c for c in communes}
    fiches = {e["id"]: e["slug"] for e in catalogue}
    reglage = cartes_reglage()
    rampe_du_theme = rampes_par_theme(reglage)
    surfaces = {}
    if existe(con, "brut_S077") and "surfcom2025" in colonnes(con, "brut_S077"):
        surfaces = {str(c).zfill(5): s for c, s in con.execute(
            "SELECT idcom, TRY_CAST(surfcom2025 AS DOUBLE) FROM brut_S077").fetchall()}
    periode_population = con.execute(
        "SELECT max(periode) FROM valeurs WHERE type = 'commune' AND indicateur = 'D01' "
        "AND etat IN ('valeur', 'zero')").fetchone()[0]
    # Dénominateurs des taux : population municipale publiée et surface en hectares, par commune et par
    # intercommunalité (somme de ses communes, RG10).
    denominateurs = {"habitants": {c: n["population"] for c, n in noms.items() if n.get("population")},
                     "surface": {c: s / 1e4 for c, s in surfaces.items() if c in noms and s}}
    for k in list(denominateurs):
        par_epci: dict[str, float] = {}
        for c, x in denominateurs[k].items():
            if epci_de.get(c):
                par_epci[epci_de[c]] = par_epci.get(epci_de[c], 0) + x
        denominateurs[k] = (denominateurs[k], par_epci)
    dep = communes[0]["departement"]
    couches = []
    for ind, d in defs.items():
        if d["agregation"] == "categorie":
            continue
        lignes = {c: (v, e) for c, v, e in con.execute(
            "SELECT code, valeur, etat FROM valeurs WHERE type = 'commune' AND indicateur = ?", [ind]).fetchall()
            if c in noms}
        periodes = [r[0] for r in con.execute(
            "SELECT DISTINCT periode FROM valeurs WHERE type = 'commune' AND indicateur = ? "
            "AND periode IS NOT NULL AND etat IN ('valeur', 'zero')", [ind]).fetchall()]
        divergente = d["agregation"] == "evolution" or ind in reglage["divergentes"]
        r = reglage["rapports"].get(ind)
        titre, unite, decimales = (r["titre"], r["unite"], r["decimales"]) if r else (
            d["libelle"], d["unite"], d["decimales"])
        lignes_epci = {c: (v, e) for c, v, e in con.execute(
            "SELECT code, valeur, etat FROM valeurs WHERE type = 'epci' AND indicateur = ?", [ind]).fetchall()
            if c in set(epci_de.values())}
        origines = {}
        if r:
            communes_den, epci_den = denominateurs[r["par"]]
            origines = {c: v for c, (v, e) in lignes.items() if v is not None and e in ("valeur", "zero")}
            lignes = rapporter(lignes, communes_den, r["pour"])
            lignes_epci = rapporter(lignes_epci, epci_den, r["pour"])
        rampe = rampe_du_theme.get(d["theme"])
        couches.append(cartographie.couche(
            slug(titre), titre, d["theme"], unite, sources[d["source"]]["producteur"],
            periodes[0] if len(periodes) == 1 else None, decimales, lignes, "aplats",
            [-1, -0.25, 0.25, 1] if divergente else None, divergente, fiches.get(ind), rampe))
        for c, v in origines.items():  # l'effectif d'origine accompagne le taux au survol
            if "t" in couches[-1]["valeurs"].get(c, {}):
                unite = d["unite"] if v >= 2 else re.sub(r"^(\w+)s\b", r"\1", d["unite"])  # « 1 élève », « 0 friche »
                couches[-1]["valeurs"][c]["o"] = f"{formater(v, d['decimales'])} {unite}"
        # Échelle intercommunale (« Lire le territoire ») : valeurs d'EPCI recalculées depuis les numérateurs et
        # dénominateurs (RG10), classées entre elles ; un indicateur non additionnable n'en a pas.
        if any(e in ("valeur", "zero") for _, e in lignes_epci.values()):
            sous = cartographie.couche(slug(titre), titre, d["theme"], unite, "", None, decimales, lignes_epci,
                                       "aplats", [-1, -0.25, 0.25, 1] if divergente else None, divergente,
                                       rampe=rampe)
            couches[-1]["epci"] = {k: sous[k] for k in ("classes", "etats", "valeurs", "maximum")}
        # Valeur du département, repère de lecture à toutes les échelles : celle du producteur, ou le taux recalculé
        # sur l'ensemble des communes pour une couche rapportée à la population ou à la surface.
        dv = con.execute("SELECT valeur, etat FROM valeurs WHERE type = 'departement' AND code = ? AND indicateur = ?",
                         [dep, ind]).fetchall()
        if len(dv) == 1 and dv[0][0] is not None and dv[0][1] in ("valeur", "zero"):
            v = dv[0][0]
            if r:
                den = sum(denominateurs[r["par"]][0].values())
                v = v * r["pour"] / den if den else None
            if v is not None:
                couches[-1]["departement"] = {"t": formater(v, decimales, divergente), "v": round(v, 3)}
        if divergente:
            classes = "Seuils fixes, symétriques autour de zéro : une baisse et une hausse se lisent de la même façon."
        else:
            classes = ("Cinq classes à effectifs voisins, établies sur les communes du département : chaque teinte "
                       "regroupe à peu près autant de communes.")
        couches[-1]["methode"] = [classes, "Secret ou valeur non diffusée : hachures, jamais la couleur d'une valeur."]
        if r:
            couches[-1]["rapport"] = True
            den = (f"population municipale{f' de {periode_population}' if periode_population else ''}"
                   if r["par"] == "habitants" else "surface de la commune en hectares (fichier du Cerema)")
            fois = f" × {formater(r['pour'], 0)}" if r["pour"] != 1 else ""
            couches[-1]["methode"][:0] = [
                f"Taux calculé pour cette carte : {d['libelle']} ({d['unite']}){fois} ÷ {den}. Deux communes de "
                "tailles différentes se comparent ainsi ; l'effectif d'origine est donné au survol.",
                "Dans une très petite commune, une unité de plus ou de moins déplace fortement le taux. Couche hors "
                "du registre des indicateurs : à valider."]
    if surfaces:
        densite = {c: ((n["population"] or 0) / (surfaces[c] / 1e6), "valeur")
                   for c, n in noms.items() if surfaces.get(c)}
        # Période : celle de la population municipale publiée (mêmes valeurs que le référentiel, contrôle H3).
        couches.insert(0, cartographie.couche(
            "densite-de-population", "Densité de population", "Démographie", "habitants par km²",
            f"{sources['S001']['producteur']} ; {sources['S077']['producteur']}", periode_population, 1, densite,
            seuils=cartographie.SEUILS_DENSITE, rampe=rampe_du_theme.get("Démographie")))
        pop = sum((n["population"] or 0) for c, n in noms.items() if surfaces.get(c))
        surf = sum(surfaces[c] for c in noms if surfaces.get(c)) / 1e6
        if surf:
            couches[0]["departement"] = {"t": formater(pop / surf, 1), "v": round(pop / surf, 3)}
        couches[0]["methode"] = ["Population municipale ÷ surface de la commune (fichier du Cerema), en "
                                 "habitants par km².",
                                 "Seuils fixes, repris des maquettes de la conception. Couche hors du registre des "
                                 "indicateurs : à valider."]
    if existe(con, "brut_S333") or existe(con, "brut_S334"):
        couches.append(couche_nuances(con, communes, sources))
    couches += couches_du_territoire(con, noms, epci_de, sources, reglage, rampe_du_theme)
    couches += couches_des_taux(con, noms, epci_de, sources, reglage, rampe_du_theme)
    couches += couches_des_registres(con, noms, epci_de, sources, rampe_du_theme, denominateurs["habitants"])
    couches += couches_des_repartitions(vues or {}, cle_departement, list(noms), sorted({e for e in epci_de.values() if e}),
                                        sources, rampe_du_theme)
    # Origine de chaque couche (statistique publique, registre…), d'après le producteur de sa mesure.
    par_producteur = {s["producteur"]: s["famille"] for s in sources.values() if s.get("famille")}
    for c in couches:
        c["famille"] = famille_de_producteur(par_producteur, c.get("source"))
    jetons = cartographie.jetons_atlas()
    communes_fond = [{"c": c, "n": noms[c]["nom"], "s": noms[c]["slug"], "e": noms[c]["epci"], "d": g["d"], "x": g["x"],
                      "y": g["y"]} for c, g in fond["communes"].items() if c in noms]
    epci_noms = {r[0]: (r[1], r[2]) for r in con.execute("SELECT code, nom, slug FROM ref_epci").fetchall()}
    intercommunalites = [{"c": e, "n": epci_noms[e][0], "s": epci_noms[e][1]}
                         for e in sorted({c["epci"] for c in communes if c["epci"]}) if e in epci_noms]
    ecrire(sortie / "cartes" / "fond.json", {k: fond[k] for k in ("viewBox", "largeur", "hauteur", "departement", "epci",
                                                                  "metres_par_unite", "contours_epci")}
           | {"communes": communes_fond, "intercommunalites": intercommunalites})
    ecrire(sortie / "cartes" / "couches.json", [{k: v for k, v in c.items() if k != "valeurs"} for c in couches])
    for c in couches:
        ecrire(sortie / "cartes" / "couches" / f"{c['slug']}.json", c)
        ecrire_texte(sortie / "cartes" / "apercus" / f"{c['slug']}.svg",
                     cartographie.apercu(petit, c, jetons, c["titre"]))
    ecrire_texte(sortie / "cartes" / "apercus" / "situation.svg",
                 cartographie.apercu(petit, None, jetons, "Le département et ses intercommunalités"))
    # Calques géographiques (relief, occupation du sol, habitants au carreau), posés par leur emprise en Lambert-93.
    calques.publier_calques(con, sortie, cartographie.cadre(contours), charger_contrats(), sources, ecrire)
    # Plan sous la commune (axes, voies ferrées, eau, zones d'activité ou d'intérêt), sur le même fond.
    plan.publier_plan(sortie, cartographie.cadre(contours), cartographie.LARGEUR, sources, ecrire)
    return {c["c"]: {"x": round(c["x"] / fond["largeur"] * 100, 1), "y": round(c["y"] / fond["hauteur"] * 100, 1)}
            for c in communes_fond}


def publier_lieux(con, sortie: Path, departement: str, sources: dict, verrou: dict) -> dict:
    """Lieux clés de la carte (monuments protégés, musées de France), placés sur le fond du département.

    Tableaux compacts, colonnes nommées une fois : le fichier n'est lu que par la carte. Renvoie le résultat de
    `patrimoine.lieux`, pour les fiches."""
    if not existe(con, "brut_S002"):
        return {"lieux": [], "bilan": {}, "par_commune": {}, "non_places": {}}
    contours = {c: json.loads(g) for c, g in con.execute("SELECT code, geometrie FROM brut_S002").fetchall()}
    resultat = patrimoine.lieux(con, departement, cartographie.cadre(contours))
    if not resultat["lieux"]:
        return resultat
    colonnes_lieux = ["id", "n", "type", "p", "s", "c", "x", "y", "maj"]
    utilisees = sorted({x["src"] for x in resultat["lieux"]})
    # Photo principale (Wikidata, Wikimedia Commons) : la vignette est copiée dans le site, avec auteur et licence.
    index = photos.lire_index(CONFIG.brutes / "S341" / "photos.csv")
    avec_photo = []
    for x in resultat["lieux"]:
        src = CONFIG.brutes / "S341" / "vignettes" / photos.vignette_locale(x["id"])
        if x["id"] in index and src.exists():
            (sortie / "photos").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, sortie / "photos" / photos.vignette_locale(x["id"]))
            avec_photo.append(x["id"])
    mentions, licences = photos.attributions(index, avec_photo)
    if avec_photo:
        utilisees.append("S341")
    ecrire(sortie / "cartes" / "lieux.json", {
        "colonnes": colonnes_lieux,
        "lieux": [[x[k] for k in colonnes_lieux] for x in resultat["lieux"]],
        "protections": {"2": "Classé monument historique", "1": "Classé monument historique en partie",
                        "0": "Inscrit monument historique", "-1": "Protection non précisée", "-2": "Musée de France"},
        "types": patrimoine.LIBELLES_TYPES,
        "sources": [{**{k: sources[s][k] for k in ("id", "nom", "producteur", "licence")},
                     "acquis_le": (verrou.get(s, {}).get("acquis_le") or "")[:10] or None} for s in utilisees],
        "bilan": resultat["bilan"],
        "tolerance_m": patrimoine.TOLERANCE_M,
    })
    # Mentions des photos à part : la carte ne les demande qu'à l'ouverture d'un lieu, pas avec le fond.
    if avec_photo:
        ecrire(sortie / "cartes" / "photos-lieux.json", {"mentions": mentions, "licences": licences, "page": photos.PAGE})
    return resultat


def patrimoine_fiche(liste: list[dict], non_places: int, sources: dict, verrou: dict, detail: bool) -> dict | None:
    """Bloc « patrimoine » d'une fiche : comptes, et pour une commune la liste de ses lieux, par ordre alphabétique."""
    if not liste and not non_places:
        return None
    bloc = {"synthese": patrimoine.synthese(liste, non_places),
            "sources": [{"nom": sources[s]["nom"], "producteur": sources[s]["producteur"],
                         "licence": sources[s]["licence"],
                         "acquis_le": (verrou.get(s, {}).get("acquis_le") or "")[:10] or None}
                        for s in ("S331", "S332") if s in sources and verrou.get(s)]}
    if detail:
        bloc["lieux"] = [{"id": x["id"], "nom": x["n"], "type": x["type"], "type_libelle":
                          patrimoine.LIBELLES_TYPES[x["type"]], "protection": x["pl"], "niveau": x["p"],
                          "siecle": x["s"], "lien": patrimoine.lien_notice(x), "mise_a_jour": x["maj"]}
                         for x in liste]
    return bloc


PROJETS_SEMBLABLES = 8  # lignes de projets montrées chez les communes semblables ; la liste complète est sur leur fiche


def semblables(code: str, membres: list[dict], vues: dict, libelle: str | None, lien: str | None,
               taille: int | None) -> dict | None:
    """Communes du département qui partagent le groupe de comparaison, et leurs projets subventionnés les plus récents.

    Ce que font des communes de même taille et de même densité : une source d'idées, jamais un classement (RG20). Les
    communes sont par ordre alphabétique ; les projets par exercice, du plus récent au plus ancien, puis par commune,
    jamais par montant."""
    autres = [m for m in membres if m["code"] != code]
    if not autres:
        return None
    projets = []
    for m in autres:
        for x in next((v for v in vues.get(("commune", m["code"]), {}).get("finances-locales", [])
                       if v.get("id") == "projets"), {}).get("lignes", []):
            projets.append({"commune": m["nom"], "slug": m["slug"], "annee": x["annee"], "intitule": x["intitule"],
                            "dispositif": x["dispositif"], "subvention_texte": x["subvention_texte"]})
    projets.sort(key=lambda x: (-int(x["annee"]), x["commune"], x["intitule"]))
    annees = sorted({x["annee"] for x in projets})
    return {"groupe": libelle, "groupe_lien": lien, "groupe_taille": taille,
            "communes": [{"code": m["code"], "nom": m["nom"], "slug": m["slug"]} for m in autres],
            "projets": projets[:PROJETS_SEMBLABLES], "projets_total": len(projets),
            "projets_communes": len({x["slug"] for x in projets}),
            "projets_periode": f"{annees[0]}-{annees[-1]}" if annees else None, "projets_source": "S209"}


def publier(con: duckdb.DuckDBPyConnection, cfg=CONFIG) -> dict:
    defs = definitions()
    contrats = charger_contrats()
    verrou = lire_verrou()
    prov = provenances(cfg)
    sources = sources_publiees(contrats, verrou, prov["de"])
    # Date de mise à jour des fiches : dernière acquisition d'un contenu nouveau, lue dans le verrou (RG23, H1).
    integre_le = max((v.get("acquis_le", "")[:10] for v in verrou.values()), default=None) or None
    v1 = {d["id"]: d for d in yaml.safe_load((cfg.indicateurs.parent / "indicateurs_v1.yaml")
                                              .read_text(encoding="utf-8"))["indicateurs"]}
    dep = cfg.departement_pilote
    sortie = cfg.sorties / "site"
    if sortie.exists():
        shutil.rmtree(sortie)

    noms = {
        "region": dict(con.execute("SELECT code, nom FROM ref_regions").fetchall()),
        "departement": dict(con.execute("SELECT code, nom FROM ref_departements").fetchall()),
        "arrondissement": dict(con.execute("SELECT code, nom FROM ref_arrondissements").fetchall()),
        "epci": {r["code"]: r for r in _dict(con, "SELECT * FROM ref_epci")},
    }
    dep_slug = f"{dep}-{slug(noms['departement'][dep])}"
    communes = _dict(con, "SELECT * FROM ref_communes WHERE departement = ? ORDER BY nom", [dep])
    codes = [c["code"] for c in communes]
    epci_codes = sorted({c["epci"] for c in communes if c["epci"]})

    valeurs = {}
    for r in _dict(con, "SELECT * FROM valeurs WHERE (type = 'commune' AND code IN (SELECT unnest(?))) "
                        "OR (type = 'epci' AND code IN (SELECT unnest(?)))", [codes, epci_codes]):
        valeurs[(r["type"], r["code"], r["indicateur"])] = r
    comps = {(r["code"], r["indicateur"]): r
             for r in _dict(con, "SELECT * FROM comparaisons WHERE code IN (SELECT unnest(?))", [codes])}
    refs = {}
    for r in _dict(con, "SELECT * FROM references_terr WHERE valeur IS NOT NULL"):
        refs[(r["indicateur"], r["niveau"], r["code"])] = r["valeur"]
    groupes = {r["code"]: r for r in _dict(con, "SELECT * FROM groupes WHERE code IN (SELECT unnest(?))", [codes])}
    # Membres de chaque groupe dans le département, par ordre alphabétique : le bloc « communes semblables ».
    membres_dep: dict[str, list[dict]] = {}
    for c in communes:
        g = groupes.get(c["code"])
        if g:
            for cle in (g["cle_region"], g["cle_nation"]):
                membres_dep.setdefault(cle, []).append({"code": c["code"], "nom": c["nom"], "slug": c["slug"]})
    anciennes = {}
    for code, nom, typ, actuel in con.execute("SELECT code, nom, type, code_actuel FROM ref_anciennes "
                                              "WHERE code_actuel IN (SELECT unnest(?)) ORDER BY nom", [codes]).fetchall():
        anciennes.setdefault(actuel, []).append({"code": code, "nom": nom,
                                                 "type": "déléguée" if typ == "commune-deleguee" else "associée"})
    tailles = dict(con.execute("SELECT cle_region, count(*) FROM groupes GROUP BY 1").fetchall())
    tailles |= dict(con.execute("SELECT cle_nation, count(*) FROM groupes GROUP BY 1").fetchall())
    valeurs_c01 = {r[0]: r[1] for r in con.execute(
        "SELECT code, texte FROM valeurs WHERE type = 'commune' AND indicateur = 'C01' AND etat = 'valeur' "
        "AND code IN (SELECT unnest(?))", [codes]).fetchall()}
    groupes_publies = {}
    points = {}
    for r in _dict(con, "SELECT * FROM points WHERE code IN (SELECT unnest(?)) "
                        "ORDER BY code, famille, intensite DESC, indicateur",
                   [codes]):
        points.setdefault(r["code"], {"attention": [], "forts": []})[
            "attention" if r["famille"] == "attention" else "forts"].append(
            {"indicateur": r["indicateur"], "texte": r["texte"], "regle": r["regle"]})

    def references_pour(ind: str, d: dict, epci: str | None, departement: str, region: str) -> list[dict]:
        liste = []
        for niveau, code, nom in (("epci", epci, noms["epci"].get(epci, {}).get("nom") if epci else None),
                                  ("departement", departement, noms["departement"].get(departement)),
                                  ("region", region, noms["region"].get(region)), ("france", "FR", "France")):
            val = refs.get((ind, niveau, code))
            if code and val is not None:
                liste.append({"niveau": niveau, "nom": nom, "valeur": val,
                              "valeur_texte": formater(val, d["decimales"], d["agregation"] == "evolution")})
        return liste

    def fil(c: dict | None, epci: str | None, region: str, departement: str) -> list[dict]:
        etapes = [{"niveau": "france", "nom": "France"},
                  {"niveau": "region", "nom": noms["region"].get(region)},
                  {"niveau": "departement", "nom": noms["departement"].get(departement),
                   **({"slug": dep_slug} if departement == dep else {})}]
        if epci:
            e = noms["epci"][epci]
            etapes.append({"niveau": "epci", "nom": e["nom"], "slug": e["slug"]})
        if c:
            etapes.append({"niveau": "commune", "nom": c["nom"], "slug": c["slug"]})
        return etapes

    outils = charger_outils(cfg)
    portee_vues = approfondissement.portee(con, cfg)
    vues = approfondissement.calculer_vues(con, portee_vues)
    alertes: dict = {}
    if existe(con, "anomalies"):
        for code, ind, det, niveau, texte, remplace in con.execute(
                "SELECT code, indicateur, detecteur, niveau, texte, remplace_raison FROM anomalies "
                "ORDER BY 1, 2, 3").fetchall():
            alertes.setdefault((code, ind), []).append(
                {"detecteur": det, "niveau": niveau, "texte": texte, "remplace": remplace})
    methodes = methode.methodes(con, defs, contrats)
    catalogue = publier_catalogue(con, sortie, defs, v1, sources, {c: noms["epci"][c] for c in epci_codes}, communes, cfg,
                                  methodes, alertes)
    ecrire(sortie / "controles.json", {
        "detecteurs": detecteurs.principes(cfg),
        "decisions": methode.decisions_en_attente(defs, cfg),
        "comptes": [{"indicateur": defs[i]["libelle"], "slug": next(e["slug"] for e in catalogue if e["id"] == i),
                     "detecteur": next(x["nom"] for x in detecteurs.principes(cfg) if x["code"] == det), "n": n}
                    for (i, det), n in sorted(Counter((k[1], a["detecteur"]) for k, liste in alertes.items()
                                                      for a in liste).items())],
    })
    situation = publier_cartes(con, sortie, defs, communes, catalogue, sources, vues, portee_vues.departement.cle)
    # État des lieux de chaque commune et intercommunalité : faits du territoire seul (demande de T du 17 novembre).
    tissu = etat_des_lieux.TissuLocal(con, dep)
    noms_communes = {c["code"]: c["nom"] for c in communes}
    lieux = publier_lieux(con, sortie, dep, sources, verrou)
    # Acteurs et lieux de chaque grand thème, posés sur la carte (demande de T du 18 novembre au soir).
    carte_acteurs.publier(con, sortie, dep, sources, verrou, ecrire)
    scen = anticiper.scenarios(con, dep)
    publier_analyse(sortie, cfg, vues, sources,
                    anticiper.resume(scen, anticiper.ages(con, noms["departement"][dep]), noms["departement"][dep]))
    # Questions de chaque grand thème (demande de T du 19 novembre) : après les couches, les séries et les lieux.
    sous_themes.publier(sortie, ecrire)

    # Communes voisines (F-TRO-06), par ordre alphabétique ; celles d'un autre département sont nommées sans lien.
    voisines: dict[str, list[dict]] = {}
    if existe(con, "ref_voisins"):
        for code, v, nom, sl, d_v in con.execute(
            "SELECT p.code, c.code, c.nom, c.slug, c.departement FROM ref_voisins p "
            "JOIN ref_communes c ON c.code = p.voisin ORDER BY p.code, c.nom, c.code"
        ).fetchall():
            voisines.setdefault(code, []).append({"code": v, "nom": nom, "slug": sl if d_v == dep else None,
                                                  "departement": None if d_v == dep else noms["departement"].get(d_v)})

    index = []
    for c in communes:
        g = groupes.get(c["code"], {})
        region_nom = noms["region"].get(c["region"])
        niveau = NIVEAUX_GRILLE.get(str(g.get("niveau7")), None)
        groupe_libelle = None
        if g:
            morceaux = [libelle_tranche(g["tranche"]) if g.get("tranche") is not None else None,
                        niveau.lower() if niveau else None]
            groupe_libelle = "Communes " + ", ".join(m for m in morceaux if m)
        blocs = []
        for ind, d in defs.items():
            comp = comps.get((c["code"], ind))
            portee = comp.get("portee") if comp else None
            gl = f"{groupe_libelle}, {region_nom if portee == 'région' else 'France entière'}" if groupe_libelle else None
            bloc = bloc_indicateur(d, valeurs.get(("commune", c["code"], ind)), comp,
                                   references_pour(ind, d, c["epci"], c["departement"], c["region"]),
                                   c["nom"], sources.get(d["source"]), gl)
            bloc["anomalies"] = [{"niveau": a["niveau"], "texte": a["texte"]} for a in alertes.get((c["code"], ind), [])]
            remplacantes = [a["texte"] for a in alertes.get((c["code"], ind), []) if a["remplace"]]
            if remplacantes:  # la raison générique serait fausse : l'explication du détecteur la remplace
                bloc["raisons"] = remplacantes
                bloc["phrase_etat"] = None
            blocs.append(bloc)
        e = noms["epci"].get(c["epci"]) if c["epci"] else None
        # Groupe dont on liste les membres : régional s'il compte au moins 30 communes, national sinon (RG18).
        groupe_lien = None
        if g:
            cle = g["cle_region"] if tailles.get(g["cle_region"], 0) >= cfg.taille_min_groupe else g["cle_nation"]
            portee_g = "région" if cle == g["cle_region"] else "France"
            groupe_lien = "groupe-" + slug(cle.replace("|", "-").replace("None", "nd"))
            if groupe_lien not in groupes_publies:
                groupes_publies[groupe_lien] = {"cle": cle, "libelle": f"{groupe_libelle}, "
                                                f"{region_nom if portee_g == 'région' else 'France entière'}",
                                                "portee": portee_g}
        fiche = {
            "type": "commune", "code": c["code"], "nom": c["nom"], "slug": c["slug"],
            "cartouche": {
                "surtitre": " · ".join(x for x in ("Commune", noms["departement"].get(c["departement"]),
                                                    e["nom"] if e else None) if x),
                "population": c["population"], "population_texte": formater(c["population"]),
                "population_millesime": "2023",
                "arrondissement": noms["arrondissement"].get(c["arrondissement"]),
                "codes_postaux": c["codes_postaux"].split(),
                "niveau_densite": valeurs_c01.get(c["code"]),
                "mise_a_jour": integre_le,
                "anciennes": anciennes.get(c["code"], []),
            },
            "fil": fil(c, c["epci"], c["region"], c["departement"]),
            "epci": {"code": e["code"], "nom": e["nom"], "slug": e["slug"]} if e else None,
            "groupe": groupe_libelle,
            "groupe_lien": groupe_lien,
            "groupe_taille": tailles.get(groupes_publies[groupe_lien]["cle"]) if groupe_lien else None,
            "indicateurs": blocs,
            "portrait": portrait(blocs, points.get(c["code"], {}).get("attention", []), v1),
            "points": points.get(c["code"], {"attention": [], "forts": []}),
            # Sans écart aux communes semblables : chaque lieu a ses spécificités (demande de T du 17 novembre).
            "resume": resume(blocs, False),
            "qui_vit_ici": qui_vit_ici(vues["commune", c["code"]]),
            "enjeux": enjeux.enjeux(blocs),
            "situation": situation.get(c["code"]),
            "etat_des_lieux": etat_des_lieux.etat_des_lieux(
                "commune", c["code"], [c["code"]], noms_communes, vues["commune", c["code"]], blocs, tissu,
                fil(c, c["epci"], c["region"], c["departement"]), {"arrondissement": noms["arrondissement"].get(
                    c["arrondissement"])}),
            "voisines": voisines.get(c["code"], []),
            "outils": liens_outils(outils, "commune", c["code"]),
            "themes": synthese_themes(blocs, points.get(c["code"]), vues["commune", c["code"]], v1),
            "non_dit": non_dit(blocs),
            "patrimoine": patrimoine_fiche(lieux["par_commune"].get(c["code"], []),
                                           lieux["non_places"].get(c["code"], 0), sources, verrou, True),
            "semblables": semblables(c["code"], membres_dep.get(groupes_publies[groupe_lien]["cle"], []), vues,
                                     groupes_publies[groupe_lien]["libelle"], groupe_lien,
                                     tailles.get(groupes_publies[groupe_lien]["cle"])) if groupe_lien else None,
        }
        ecrire(sortie / "communes" / f"{c['slug']}.json", fiche)
        ecrire(sortie / "themes" / "communes" / f"{c['slug']}.json", vues["commune", c["code"]])
        index.append({"t": "commune", "c": c["code"], "n": c["nom"], "s": c["slug"], "p": c["population"],
                      "e": e["nom"] if e else None, "cp": c["codes_postaux"]})
        for a in anciennes.get(c["code"], []):  # RG06 : recherchables, renvoyées vers la commune actuelle
            index.append({"t": "ancienne", "c": a["code"], "n": a["nom"], "s": c["slug"], "a": c["nom"],
                          "p": c["population"], "e": e["nom"] if e else None, "cp": c["codes_postaux"]})

    for code in epci_codes:
        e = noms["epci"][code]
        membres = _dict(con, "SELECT code, nom, slug, population, departement FROM ref_communes WHERE epci = ? "
                             "ORDER BY nom", [code])
        dep_e = membres[0]["departement"] if membres else dep
        reg_e = con.execute("SELECT region FROM ref_departements d JOIN ref_communes c ON c.departement = d.code "
                            "WHERE c.epci = ? LIMIT 1", [code]).fetchone()
        blocs = [bloc_indicateur(d, valeurs.get(("epci", code, ind)), None,
                                 references_pour(ind, d, None, dep_e, reg_e[0] if reg_e else None),
                                 e["nom"], sources.get(d["source"]), None)
                 for ind, d in defs.items()]
        fiche = {
            "type": "epci", "code": code, "nom": e["nom"], "slug": e["slug"],
            "cartouche": {"surtitre": " · ".join(x for x in ("Intercommunalité", e["type"]) if x),
                          "population": e["population"], "population_texte": formater(e["population"]),
                          "population_millesime": "2023", "nb_communes": e["nb_communes"],
                          "a_cheval": len(e["departements"].split()) > 1, "departements": e["departements"].split()},
            "fil": fil(None, code, reg_e[0] if reg_e else None, dep_e),
            "indicateurs": blocs,
            # Ordre alphabétique : aucune liste publique n'est classée par valeur (RG20).
            "communes": [{"code": m["code"], "nom": m["nom"], "slug": m["slug"] if m["departement"] == dep else None,
                          "population_texte": formater(m["population"])} for m in membres],
            "resume": resume(blocs, False),
            "qui_vit_ici": qui_vit_ici(vues["epci", code]),
            "enjeux": enjeux.enjeux(blocs),
            "etat_des_lieux": etat_des_lieux.etat_des_lieux(
                "epci", code, [m["code"] for m in membres if m["departement"] == dep], noms_communes,
                vues["epci", code], blocs, tissu, fil(None, code, reg_e[0] if reg_e else None, dep_e), {}),
            "themes": synthese_themes(blocs, None, vues["epci", code], v1),
            "non_dit": non_dit(blocs),
            "outils": liens_outils(outils, "epci", code),
            "patrimoine": patrimoine_fiche([x for m in membres for x in lieux["par_commune"].get(m["code"], [])],
                                           sum(lieux["non_places"].get(m["code"], 0) for m in membres), sources,
                                           verrou, False),
        }
        ecrire(sortie / "intercommunalites" / f"{e['slug']}.json", fiche)
        ecrire(sortie / "themes" / "intercommunalites" / f"{e['slug']}.json", vues["epci", code])
        index.append({"t": "epci", "c": code, "n": e["nom"], "s": e["slug"], "p": e["population"], "e": None, "cp": ""})

    # Fiche du département (F-FIC-09) : mêmes blocs que l'intercommunalité ; ses intercommunalités au lieu de la liste
    # des 698 communes, que la recherche et la carte donnent déjà.
    dep_nom = noms["departement"][dep]
    reg_dep = con.execute("SELECT any_value(region) FROM ref_communes WHERE departement = ?", [dep]).fetchone()[0]
    dvals = {r["indicateur"]: r for r in _dict(con, "SELECT * FROM valeurs WHERE type = 'departement' AND code = ?",
                                                [dep])}
    blocs = [bloc_indicateur(d, dvals.get(ind), None, references_pour(ind, d, None, None, reg_dep), dep_nom,
                             sources.get(d["source"]), None)
             for ind, d in defs.items()]
    population_dep = sum(c["population"] or 0 for c in communes)
    ecrire(sortie / "departements" / f"{dep_slug}.json", {
        "type": "departement", "code": dep, "nom": dep_nom, "slug": dep_slug,
        "cartouche": {"surtitre": " · ".join(x for x in ("Département", noms["region"].get(reg_dep)) if x),
                      "population": population_dep, "population_texte": formater(population_dep),
                      "population_millesime": "2023", "nb_communes": len(communes), "nb_epci": len(epci_codes),
                      "mise_a_jour": integre_le},
        "fil": fil(None, None, reg_dep, dep),
        "indicateurs": blocs,
        # Ordre alphabétique (RG20).
        "intercommunalites": [{"code": c, "nom": noms["epci"][c]["nom"], "slug": noms["epci"][c]["slug"],
                               "nb_communes": noms["epci"][c]["nb_communes"],
                               "population_texte": formater(noms["epci"][c]["population"])}
                              for c in sorted(epci_codes, key=lambda c: noms["epci"][c]["nom"])],
        "resume": resume(blocs, False),
        "qui_vit_ici": qui_vit_ici(vues[portee_vues.departement.cle]),
        "enjeux": [],
        "themes": synthese_themes(blocs, None, vues[portee_vues.departement.cle], v1),
        "non_dit": non_dit(blocs),
        "outils": liens_outils(outils, "departement", dep),
        # Tous les lieux du fichier départemental non placés, même sans commune déclarée (musées).
        "patrimoine": patrimoine_fiche(lieux["lieux"], sum(lieux["bilan"].get(k, 0) for k in (
            "sans_coordonnees", "hors_commune", "hors_departement")), sources, verrou, False),
    })
    ecrire(sortie / "themes" / "departements" / f"{dep_slug}.json", vues[portee_vues.departement.cle])
    index.append({"t": "departement", "c": dep, "n": dep_nom, "s": dep_slug, "p": population_dep, "e": None, "cp": ""})

    for gslug, info in groupes_publies.items():
        champ = "cle_region" if info["portee"] == "région" else "cle_nation"
        membres = _dict(con, f"""SELECT c.code, c.nom, c.slug, c.departement FROM groupes g
                                 JOIN ref_communes c ON c.code = g.code WHERE g.{champ} = ? ORDER BY c.nom""",
                        [info["cle"]])
        # Ordre alphabétique et aucune valeur : la liste dit qui compose le groupe, jamais un classement (RG20).
        ecrire(sortie / "groupes" / f"{gslug}.json", {
            "slug": gslug, "libelle": info["libelle"], "portee": info["portee"], "taille": len(membres),
            "membres": [{"code": m["code"], "nom": m["nom"], "departement": m["departement"],
                         "slug": m["slug"] if m["departement"] == dep else None} for m in membres]})

    ecrire(sortie / "index.json", sorted(index, key=lambda x: (x["t"], x["n"])))
    # Le département a ses pages de thème : c'est la porte d'entrée « par thème ».
    ecrire(sortie / "themes" / "departement.json", vues[portee_vues.departement.cle])
    # Famille de chaque thème dans le sommaire des fiches : la dimension d'analyse qui le range.
    modele = yaml.safe_load(lire_texte(cfg.racine / "contenus" / "dimensions.yaml"))
    famille_de = {th: d["nom"] for d in modele["dimensions"] for th in d.get("themes", [])}
    themes_meta = [{"theme": t, "slug": approfondissement.slug_theme(t), "question": q, "famille": famille_de.get(t),
                    "disponible": any(d["theme"] == t for d in defs.values())
                    or bool(vues[portee_vues.departement.cle].get(approfondissement.slug_theme(t))),
                    "indicateurs": sum(1 for e in catalogue if e["theme"] == t),
                    "calcules": sum(1 for e in catalogue if e["theme"] == t and e["calcule"])}
                   for t, q in approfondissement.THEMES]
    recherche = sorted(index, key=lambda x: (x["t"], x["n"]))
    recherche += [{"t": "theme", "c": t["slug"], "n": t["theme"], "s": t["slug"]} for t in themes_meta]
    recherche += [{"t": "indicateur", "c": e["id"], "n": e["libelle"], "s": e["slug"], "e": e["theme"]} for e in catalogue]
    ecrire(sortie / "recherche.json", recherche)
    # Glossaire (F-QUA-05) : brouillon à relire, par ordre alphabétique.
    glossaire = yaml.safe_load(lire_texte(cfg.racine / "contenus" / "glossaire.yaml"))
    ecrire(sortie / "glossaire.json", sorted(glossaire["termes"], key=lambda t: slug(t["terme"])))
    for sid, fiche_source in fiches_sources(contrats, verrou, defs, catalogue, vues).items():
        ecrire(sortie / "sources" / f"{sid.lower()}.json", fiche_source)
    slugs = {("commune", c["code"]): c["slug"] for c in communes}
    slugs |= {("epci", e): noms["epci"][e]["slug"] for e in epci_codes}
    slugs[("departement", dep)] = dep_slug
    publier_acteurs(con, sortie, portee_vues, sources, prov, slugs, verrou)
    # Carte tactique de l'onglet « Territoire » : lue dans les fiches et les chaînes d'acteurs qu'on vient d'écrire.
    from .tactique import publier_tactique

    publier_tactique(con, sortie, slugs, contrats, cfg)
    ecrire(sortie / "meta.json", {
        "departement": {"code": dep, "nom": noms["departement"].get(dep)},
        "provenances": prov["familles"],
        "indicateurs": [{k: d[k] for k in ("id", "theme", "libelle", "unite", "source")} for d in defs.values()],
        "sources": sources,
        "geographie": f"COG au 1er janvier {cfg.millesime_geo}",
        "mise_a_jour": integre_le,
        "themes": themes_meta,
    })
    return {"communes": len(communes), "intercommunalites": len(epci_codes)}
