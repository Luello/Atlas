"""Photographies des lieux clés : image principale de Wikidata, fichier libre de Wikimedia Commons.

Demande de T du 16 novembre : chaque lieu montre sa photo principale. Les photos des notices POP (Médiathèque du
patrimoine) sont pour la plupart « diffusion RMN-GP », tous droits réservés : elles ne sont pas reprises. Wikidata
relie un édifice à sa référence Mérimée (P380) ou Muséofile (P539) et à son image principale (P18), toujours un
fichier de Wikimedia Commons sous licence libre. Seules les licences qui permettent la réutilisation avec mention de
l'auteur sont gardées (Creative Commons, domaine public) ; l'auteur et la licence accompagnent la photo.

Les vignettes sont téléchargées une fois et servies par le site lui-même : le navigateur d'un visiteur n'appelle aucun
service tiers. Le verrou garde l'index (`photos.csv`) ; les vignettes en sont la copie.
"""

from __future__ import annotations

import csv
import html
import re
import time
from pathlib import Path
from urllib.parse import unquote

import requests

from .config import CONFIG

SPARQL = "https://query.wikidata.org/sparql"
COMMONS = "https://commons.wikimedia.org/w/api.php"
LARGEUR = 480  # largeur des vignettes, en pixels : la fiche d'un lieu dans le panneau
LICENCES = re.compile(r"^(CC BY(-SA)? [0-9.]+( [A-Za-z-]+)?|CC0( 1\.0)?|Public domain|PD.*)$", re.IGNORECASE)
# « fichier » est réservé : le chargement y range le nom du fichier lu.
CHAMPS = ["reference", "fichier_commons", "vignette", "auteur", "licence", "licence_url", "page"]


def requete(departement_wikidata: str) -> str:
    """Références Mérimée (immeubles, PA) et Muséofile (M) des lieux du département qui ont une image principale."""
    return ("SELECT ?ref ?image WHERE { { ?item wdt:P380 ?ref } UNION { ?item wdt:P539 ?ref } "
            f"?item wdt:P131* wd:{departement_wikidata} ; wdt:P18 ?image . "
            'FILTER(STRSTARTS(?ref, "PA") || STRSTARTS(?ref, "M")) } ORDER BY ?ref ?image')


def texte_brut(fragment: str | None) -> str:
    """Auteur de Commons, souvent en HTML (lien vers sa page) : le texte seul, sans espaces superflus."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", fragment or ""))).strip()


def auteur_court(texte: str) -> str:
    """Mention de l'auteur lisible sous une vignette : « This illustration was made by X. Please credit… » → « X ».
    Une mention sans auteur (« Own work ») est vide : la photo n'est pas reprise."""
    if texte.strip().lower() in ("own work", "travail personnel", "unknown", "inconnu"):
        return ""
    m = re.search(r"(?:made|taken|photographed|created) by ([^.,;()]+)", texte, re.IGNORECASE)
    return m.group(1).strip() if len(texte) > 80 and m else texte


def nom_fichier(adresse: str) -> str:
    """« …/Special:FilePath/Eglise%20X.jpg » → « Eglise X.jpg »."""
    return unquote(adresse.rsplit("/", 1)[-1])


def vignette_locale(reference: str) -> str:
    return f"{reference}.jpg"


def acquerir_commons(c: dict, session: requests.Session):
    """Index des photos (une par lieu, la première dans l'ordre de Wikidata) et vignettes de Commons."""
    from .acquisition import Fichier, _get, sha256, telecharger

    a = c["acquisition"]
    dossier = CONFIG.brutes / c["id"]
    (dossier / "vignettes").mkdir(parents=True, exist_ok=True)
    r = _get(session, SPARQL, params={"query": requete(a["departement_wikidata"])},
             headers={"Accept": "text/csv"}, timeout=180)
    premiere: dict[str, str] = {}
    for ligne in csv.DictReader(r.text.splitlines()):
        premiere.setdefault(ligne["ref"], nom_fichier(ligne["image"]))
    infos: dict[str, dict] = {}
    noms = sorted(set(premiere.values()))
    for i in range(0, len(noms), 50):
        reponse = _get(session, COMMONS, params={
            "action": "query", "format": "json", "formatversion": "2", "prop": "imageinfo",
            "iiprop": "url|extmetadata", "iiurlwidth": str(LARGEUR), "titles": "|".join(f"File:{n}" for n in noms[i:i + 50]),
        }).json()
        for page in reponse.get("query", {}).get("pages", []):
            ii = (page.get("imageinfo") or [None])[0]
            if not ii:
                continue
            meta = ii.get("extmetadata", {})
            lire = lambda cle, m=meta: (m.get(cle) or {}).get("value")  # noqa: E731
            infos[page["title"].removeprefix("File:").replace("_", " ")] = {
                "vignette": ii.get("thumburl") or ii.get("url"), "page": ii.get("descriptionurl"),
                # « Credit » dit souvent « Own work » : ce n'est pas un auteur
                "auteur": auteur_court(texte_brut(lire("Artist"))),
                "licence": texte_brut(lire("LicenseShortName")), "licence_url": lire("LicenseUrl") or "",
            }
        time.sleep(0.5)
    lignes = []
    for ref, nom in sorted(premiere.items()):
        x = infos.get(nom.replace("_", " "))
        if not x or not x["vignette"] or not LICENCES.match(x["licence"] or "") or not x["auteur"]:
            continue  # licence non reconnue ou auteur inconnu : pas de photo plutôt qu'une mention incomplète
        dest = dossier / "vignettes" / vignette_locale(ref)
        if not dest.exists():
            telecharger(session, x["vignette"], dest)
            time.sleep(0.2)
        lignes.append({"reference": ref, "fichier_commons": nom, **{k: x[k] for k in CHAMPS[2:]}})
    index = dossier / "photos.csv"
    with open(index, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CHAMPS, lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    return [Fichier(c["id"], index, SPARQL, sha256(index), index.stat().st_size, f"{len(lignes)} photos")]


PAGE = "https://commons.wikimedia.org/wiki/File:"


def attributions(index: dict[str, dict], references) -> tuple[dict, list]:
    """Mentions compactes pour la carte : {référence: [auteur, n° de licence, page sans son préfixe]} et la table des
    licences [[nom, adresse]], écrite une fois. Une page hors de Commons garde son adresse entière."""
    licences: list[list[str]] = []
    mentions = {}
    for ref in references:
        ph = index[ref]
        lic = [ph["licence"], ph["licence_url"]]
        if lic not in licences:
            licences.append(lic)
        mentions[ref] = [ph["auteur"], licences.index(lic), ph["page"].removeprefix(PAGE)]
    return mentions, licences


def lire_index(chemin: Path) -> dict[str, dict]:
    """{référence du lieu: photo} d'après l'index acquis ; vide sans acquisition."""
    if not chemin.exists():
        return {}
    with open(chemin, encoding="utf-8", newline="") as f:
        return {r["reference"]: r for r in csv.DictReader(f)}
