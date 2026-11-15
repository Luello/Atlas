"""Publication des fiches au format JSON, lues par le site statique.

Aucune date d'exécution n'entre dans les fichiers publiés : deux exécutions sur les mêmes sources
produisent des fichiers identiques octet pour octet (hypothèse H1). La date d'exécution figure seulement
dans le manifeste ; la date de mise à jour affichée est celle de la dernière acquisition d'un contenu
nouveau, lue dans le verrou des sources.
"""

from __future__ import annotations

import json
import shutil
from collections import Counter
from pathlib import Path

import duckdb
import yaml

from . import anomalies as detecteurs
from . import anticiper, approfondissement, cartographie, enjeux, methode, nuances, patrimoine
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


def sources_publiees(contrats: dict, verrou: dict) -> dict[str, dict]:
    sortie = {}
    for c in contrats["sources"]:
        v = verrou.get(c["id"], {})
        sortie[c["id"]] = {
            "id": c["id"], "nom": c["nom"], "producteur": c["producteur"], "licence": c["licence"],
            "fichiers": [f["url"] for f in v.get("fichiers", [])],
        }
    return sortie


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
    return acq.get("url")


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
                    titre, unite, source = v["titre"], v.get("unite"), v.get("source")
            if not par_territoire:
                continue
            annees = sorted({a for s in par_territoire.values() for a in s})
            nom = regle.get("serie") if isinstance(regle.get("serie"), str) else titre
            publiees[regle["id"]] = {"id": regle["id"], "titre": nom, "unite": unite, "carte": bool(regle.get("carte")),
                                     "source": sources.get(source, {}).get("producteur"),
                                     "periode": f"{annees[0]}-{annees[-1]}"}
            ecrire(sortie / "series" / f"{regle['id']}.json", publiees[regle["id"]] | {
                "annees": annees,
                "valeurs": {c: [s.get(a) for a in annees] for c, s in sorted(par_territoire.items())}})
    return publiees


def publier_analyse(sortie: Path, cfg=CONFIG, vues: dict | None = None, sources: dict | None = None,
                    anticipation: dict | None = None) -> None:
    """Espace « Analyser » : les dimensions de `contenus/dimensions.yaml`, avec le titre, l'unité et la période de
    chaque couche publiée, et leurs séries. Une couche ou une série absente (source pas encore intégrée) est omise."""
    chemin = sortie / "cartes" / "couches.json"
    if not chemin.exists():
        return
    couches = {c["slug"]: c for c in json.loads(lire_texte(chemin))}
    modele = yaml.safe_load(lire_texte(cfg.racine / "contenus" / "dimensions.yaml"))
    series = publier_series(sortie, modele, vues or {}, sources or {})

    def decrire(slugs: list[str]) -> list[dict]:
        return [{k: couches[s].get(k) for k in ("slug", "titre", "unite", "periode", "mode", "fiche")}
                | ({"categories": True} if couches[s].get("categories") else {}) for s in slugs if s in couches]

    ecrire(sortie / "analyse.json", {
        "axes": modele["axes"],
        "anticiper": anticipation,
        "dimensions": [{**{k: d[k] for k in ("id", "nom", "question", "metiers", "usages")},
                        "aplats": decrire(d["aplats"]), "symboles": decrire(d["symboles"]),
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


def grille_ordre(nu) -> list[str]:
    return nuances.grille().get("ordre", list(nu.familles))


def publier_cartes(con, sortie: Path, defs: dict, communes: list[dict], catalogue: list[dict], sources: dict) -> dict:
    """Fond, couches et aperçus du département ; renvoie la position de chaque commune sur la carte de situation."""
    if not existe(con, "brut_S002"):
        return {}
    contours = {c: json.loads(g) for c, g in con.execute("SELECT code, geometrie FROM brut_S002").fetchall()}
    epci_de = {c["code"]: c["epci"] for c in communes}
    fond = cartographie.construire_fond(contours, epci_de)
    petit = cartographie.construire_fond(contours, epci_de, cartographie.LARGEUR_APERCU)
    noms = {c["code"]: c for c in communes}
    fiches = {e["id"]: e["slug"] for e in catalogue}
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
        mode = "symboles" if d["agregation"] == "somme" else "aplats"
        divergente = d["agregation"] == "evolution"
        couches.append(cartographie.couche(
            slug(d["libelle"]), d["libelle"], d["theme"], d["unite"], sources[d["source"]]["producteur"],
            periodes[0] if len(periodes) == 1 else None, d["decimales"], lignes, mode,
            [-1, -0.25, 0.25, 1] if divergente else None, divergente, fiches.get(ind)))
        # Échelle intercommunale (espace « Analyser ») : valeurs d'EPCI recalculées depuis les numérateurs et
        # dénominateurs (RG10), classées entre elles ; un indicateur non additionnable n'en a pas.
        lignes_epci = {c: (v, e) for c, v, e in con.execute(
            "SELECT code, valeur, etat FROM valeurs WHERE type = 'epci' AND indicateur = ?", [ind]).fetchall()
            if c in set(epci_de.values())}
        if any(e in ("valeur", "zero") for _, e in lignes_epci.values()):
            sous = cartographie.couche(slug(d["libelle"]), d["libelle"], d["theme"], d["unite"], "", None,
                                       d["decimales"], lignes_epci, mode,
                                       [-1, -0.25, 0.25, 1] if divergente else None, divergente)
            couches[-1]["epci"] = {k: sous[k] for k in ("classes", "etats", "valeurs", "maximum")}
        if mode == "symboles":
            classes = "Surface du cercle proportionnelle à la valeur, placé au centre de la commune."
        elif divergente:
            classes = "Seuils fixes, symétriques autour de zéro : une baisse et une hausse se lisent de la même façon."
        else:
            classes = ("Cinq classes à effectifs voisins, établies sur les communes du département : chaque teinte "
                       "regroupe à peu près autant de communes.")
        couches[-1]["methode"] = [classes, "Secret ou valeur non diffusée : hachures, jamais la couleur d'une valeur."]
    if existe(con, "brut_S077"):
        surfaces = {}
        if "surfcom2025" in colonnes(con, "brut_S077"):
            surfaces = {str(c).zfill(5): s for c, s in con.execute(
                "SELECT idcom, TRY_CAST(surfcom2025 AS DOUBLE) FROM brut_S077").fetchall()}
        if surfaces:
            densite = {c: ((n["population"] or 0) / (surfaces[c] / 1e6), "valeur")
                       for c, n in noms.items() if surfaces.get(c)}
            # Période : celle de la population municipale publiée (mêmes valeurs que le référentiel, contrôle H3).
            periode_population = con.execute(
                "SELECT max(periode) FROM valeurs WHERE type = 'commune' AND indicateur = 'D01' "
                "AND etat IN ('valeur', 'zero')").fetchone()[0]
            couches.insert(0, cartographie.couche(
                "densite-de-population", "Densité de population", "Démographie", "habitants par km²",
                f"{sources['S001']['producteur']} ; {sources['S077']['producteur']}", periode_population, 1, densite,
                seuils=cartographie.SEUILS_DENSITE))
            couches[0]["methode"] = ["Population municipale ÷ surface de la commune (fichier du Cerema), en "
                                     "habitants par km².",
                                     "Seuils fixes, repris des maquettes de la conception. Couche hors du registre des "
                                     "indicateurs : à valider."]
    if existe(con, "brut_S333") or existe(con, "brut_S334"):
        couches.append(couche_nuances(con, communes, sources))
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
    sources = sources_publiees(contrats, verrou)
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
    situation = publier_cartes(con, sortie, defs, communes, catalogue, sources)
    lieux = publier_lieux(con, sortie, dep, sources, verrou)
    scen = anticiper.scenarios(con, dep)
    publier_analyse(sortie, cfg, vues, sources,
                    anticiper.resume(scen, anticiper.ages(con, noms["departement"][dep]), noms["departement"][dep]))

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
            "resume": resume(blocs, True),
            "qui_vit_ici": qui_vit_ici(vues["commune", c["code"]]),
            "enjeux": enjeux.enjeux(blocs),
            "situation": situation.get(c["code"]),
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
    ecrire(sortie / "meta.json", {
        "departement": {"code": dep, "nom": noms["departement"].get(dep)},
        "indicateurs": [{k: d[k] for k in ("id", "theme", "libelle", "unite", "source")} for d in defs.values()],
        "sources": sources,
        "geographie": f"COG au 1er janvier {cfg.millesime_geo}",
        "mise_a_jour": integre_le,
        "themes": themes_meta,
    })
    return {"communes": len(communes), "intercommunalites": len(epci_codes)}
