"""Blasons des communes : armoiries de Wikidata (propriété P94), fichier libre de Wikimedia Commons.

Demande de T du 20 novembre (suite 2) : de petites images pour reconnaître les acteurs ; droits vérifiés d'abord
(`propositions/blasons-et-logos.md`, à valider par T) :
- les armoiries d'une commune ne relèvent d'aucune réglementation particulière, mais leur dessin est l'œuvre de son
  auteur : la licence du fichier s'applique, avec le nom de l'auteur ;
- seuls sont repris les fichiers en domaine public ou sous licence Creative Commons BY ou BY-SA, dont l'auteur est
  nommé ;
- département et région : ni blason (ceux de Commons ne sont pas leurs emblèmes : une proposition des années 1950 pour
  le département, une composition de contributeur pour la région) ni logo (marques déposées) ; l'État : jamais le
  bloc-marque Marianne, réservé à ses services ; organismes et entreprises : aucun logo.

Les vignettes (PNG de 120 pixels de large : Commons arrondit la largeur demandée à sa taille normalisée la plus
proche ; rendues à partir du fichier SVG) sont téléchargées une fois et
servies par le site : le navigateur d'un visiteur n'appelle aucun service tiers. Le verrou garde l'index
(`blasons.csv`) ; les vignettes en sont la copie.
"""

from __future__ import annotations

import csv
import re
import shutil
import time
from pathlib import Path

import requests

from .config import CONFIG
from .photos import COMMONS, LICENCES, PAGE, SPARQL, attributions, auteur_court, nom_fichier, texte_brut

LARGEUR = 96  # deux fois la plus grande vignette affichée (46 pixels) ; Commons rend 120 pixels, sa taille normalisée
CHAMPS = ["code", "fichier_commons", "vignette", "auteur", "licence", "licence_url", "page"]


def requete(departement: str) -> str:
    """Communes du département (code officiel P374) qui ont des armoiries (P94), au meilleur rang de Wikidata."""
    return ("SELECT ?code ?image WHERE { ?item wdt:P374 ?code ; wdt:P31 wd:Q484170 ; wdt:P94 ?image . "
            f'FILTER(STRSTARTS(?code, "{departement}")) }} ORDER BY ?code ?image')


def auteur_du_texte(wikitexte: str) -> str:
    """Auteur écrit dans la description du fichier, quand les métadonnées de Commons n'en donnent pas : le champ
    « artist » ou « author » du modèle de description (`{{COAInformation}}`, `{{Information}}`), sinon le paramètre
    « author » du modèle de licence. `{{u|X}}`, `[[User:X|Y]]` → le nom ; « {{own}} » n'est pas un auteur."""
    champs = re.findall(r"^[ \t]*\|[ \t]*(?:artist|author|auteur)[ \t]*=[ \t]*(.*)$", wikitexte,
                        re.IGNORECASE | re.MULTILINE)
    champs += re.findall(r"\|\s*author\s*=\s*((?:\[\[[^\]]*\]\]|[^|}\n])+)", wikitexte, re.IGNORECASE)
    for v in champs:
        v = re.sub(r"\{\{\s*(?:u|user|utilisateur)\s*\|\s*([^|}]+)[^}]*\}\}", r"\1", v, flags=re.IGNORECASE)
        v = re.sub(r"\[\[\s*:?(?:[a-z-]+:)?(?:user|utilisateur)\s*:[^|\]]*\|([^\]]+)\]\]", r"\1", v,
                   flags=re.IGNORECASE)
        v = re.sub(r"\[\[\s*:?(?:[a-z-]+:)?(?:user|utilisateur)\s*:([^\]]+)\]\]", r"\1", v, flags=re.IGNORECASE)
        v = re.sub(r"\{\{[^}]*(?:\}\}|$)", "", v)  # modèles restants, et un modèle coupé par la lecture
        v = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", r"\1", v)
        auteur = auteur_court(texte_brut(v).strip(" ,;.-"))
        if auteur:
            return auteur
    return ""


def _json(session: requests.Session, params: dict) -> dict:
    """Réponse de Commons ; une page d'erreur (limite de débit) est retentée, avec une pause croissante."""
    from .acquisition import ErreurAcquisition, _get

    for essai in range(5):
        r = _get(session, COMMONS, params=params)
        try:
            return r.json()
        except ValueError:
            time.sleep(10 * (essai + 1))
    raise ErreurAcquisition("Wikimedia Commons ne répond pas")


def acquerir_blasons(c: dict, session: requests.Session):
    """Index des blasons (un par commune : le premier fichier dans l'ordre alphabétique quand Wikidata en donne
    plusieurs au même rang) et vignettes de Commons."""
    from .acquisition import Fichier, _get, sha256, telecharger

    dossier = CONFIG.brutes / c["id"]
    (dossier / "vignettes").mkdir(parents=True, exist_ok=True)
    r = _get(session, SPARQL, params={"query": requete(c["acquisition"]["departement"])},
             headers={"Accept": "text/csv"}, timeout=180)
    premier: dict[str, str] = {}
    for ligne in csv.DictReader(r.text.splitlines()):
        premier.setdefault(ligne["code"], nom_fichier(ligne["image"]).replace("_", " "))
    infos: dict[str, dict] = {}
    noms = sorted(set(premier.values()))
    for i in range(0, len(noms), 50):
        reponse = _json(session, {
            "action": "query", "format": "json", "formatversion": "2", "prop": "imageinfo|revisions",
            "iiprop": "url|extmetadata", "iiurlwidth": str(LARGEUR), "rvprop": "content", "rvslots": "main",
            "titles": "|".join(f"File:{n}" for n in noms[i:i + 50])})
        for page in reponse.get("query", {}).get("pages", []):
            ii = (page.get("imageinfo") or [None])[0]
            if not ii:
                continue
            meta = ii.get("extmetadata", {})
            lire = lambda cle, m=meta: (m.get(cle) or {}).get("value")  # noqa: E731
            texte = ((page.get("revisions") or [{}])[0].get("slots", {}).get("main", {}).get("content")) or ""
            infos[page["title"].removeprefix("File:")] = {
                "vignette": ii.get("thumburl") or "", "page": ii.get("descriptionurl") or "",
                "auteur": auteur_court(texte_brut(lire("Artist"))) or auteur_du_texte(texte),
                "licence": texte_brut(lire("LicenseShortName")), "licence_url": lire("LicenseUrl") or "",
            }
        time.sleep(0.5)
    lignes = []
    for code, nom in sorted(premier.items()):
        x = infos.get(nom)
        if not x or not x["vignette"] or not LICENCES.match(x["licence"] or "") or not x["auteur"]:
            continue  # licence non reconnue ou auteur inconnu : pas de blason plutôt qu'une mention incomplète
        dest = dossier / "vignettes" / f"{code}.png"
        if not dest.exists():
            telecharger(session, x["vignette"], dest)
            time.sleep(0.2)
        lignes.append({"code": code, "fichier_commons": nom, **{k: x[k] for k in CHAMPS[2:]}})
    index = dossier / "blasons.csv"
    with open(index, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CHAMPS, lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    return [Fichier(c["id"], index, SPARQL, sha256(index), index.stat().st_size, f"{len(lignes)} blasons")]


def lire_index(chemin: Path) -> dict[str, dict]:
    """{code de la commune: blason} d'après l'index acquis ; vide sans acquisition."""
    if not chemin.exists():
        return {}
    with open(chemin, encoding="utf-8", newline="") as f:
        return {r["code"]: r for r in csv.DictReader(f)}


def publier(sortie: Path, codes: list[str], source: str = "S357", brutes: Path | None = None) -> dict | None:
    """Copie les vignettes des communes publiées dans le site (`blasons/<code>.png`) et rend leurs mentions :
    {« mentions »: {code: [auteur, n° de licence, page]}, « licences »: [[nom, adresse]], « page »: préfixe}. Rien
    sans acquisition."""
    dossier = (brutes or CONFIG.brutes) / source
    index = lire_index(dossier / "blasons.csv")
    gardes = [c for c in sorted(codes) if c in index and (dossier / "vignettes" / f"{c}.png").exists()]
    if not gardes:
        return None
    (sortie / "blasons").mkdir(parents=True, exist_ok=True)
    for c in gardes:
        shutil.copyfile(dossier / "vignettes" / f"{c}.png", sortie / "blasons" / f"{c}.png")
    mentions, licences = attributions(index, gardes)
    return {"source": source, "mentions": mentions, "licences": licences, "page": PAGE}
