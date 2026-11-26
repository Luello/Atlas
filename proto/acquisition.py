"""Acquisition des sources : téléchargement, empreintes et verrou.

Chaque fichier téléchargé est décrit dans `contrats/sources.lock.yaml` (adresse réellement utilisée,
empreinte SHA-256, taille, date). Avec `--verrouille`, la chaîne retélécharge exactement les mêmes
adresses et refuse tout fichier dont l'empreinte a changé : c'est la condition de l'hypothèse H1.
"""

from __future__ import annotations

import base64
import csv
import hashlib
import json
import re
import tarfile
import time
import zipfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import requests
import yaml

from . import (
    blasons,
    calques,
    entreprises,
    finances,
    gouvernance,
    marches,
    mobilite,
    photos,
    plan,
    procedures,
    transports,
)
from .config import CONFIG
from .fichiers import ecrire_texte

AGENT = "territoires-prototype/0.1 (prototype de service public ; contact : voir README)"
MELODI = "https://api.insee.fr/melodi"
DATAGOUV = "https://www.data.gouv.fr/api/1"
DELAI_MELODI = 2.1  # l'API Melodi accepte 30 interrogations par minute
REPRISES = 20  # la passerelle de Melodi coupe chaque connexion au bout de 30 s, sans signaler d'erreur
DELAI_LECTURE = 45  # secondes de silence avant de reprendre un téléchargement interrompu


class ErreurAcquisition(RuntimeError):
    """Erreur explicite : elle dit quoi vérifier, jamais seulement « échec »."""


@dataclass
class Fichier:
    source: str
    chemin: Path
    url: str
    sha256: str
    taille: int
    titre: str = ""

    def entree_verrou(self) -> dict:
        return {
            "fichier": self.chemin.relative_to(CONFIG.brutes).as_posix(),  # même verrou sur tous les systèmes
            "url": self.url,
            "sha256": self.sha256,
            "taille": self.taille,
            "titre": self.titre,
        }


def charger_contrats(chemin: Path | None = None) -> dict:
    with open(chemin or CONFIG.contrats, encoding="utf-8") as f:
        return yaml.safe_load(f)


def contrat(source_id: str, contrats: dict | None = None) -> dict:
    contrats = contrats or charger_contrats()
    for s in contrats["sources"]:
        if s["id"] == source_id:
            return s
    raise KeyError(f"Source inconnue dans les contrats : {source_id}")


def sha256(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def _session() -> requests.Session:
    s = requests.Session()
    s.headers["User-Agent"] = AGENT
    return s


def _get(session: requests.Session, url: str, **kw) -> requests.Response:
    derniere = None
    delai = kw.pop("timeout", 120)
    for essai in range(4):
        try:
            r = session.get(url, timeout=delai, **kw)
            if r.status_code == 429:
                time.sleep(15 * (essai + 1))
                continue
            r.raise_for_status()
            return r
        except requests.RequestException as e:  # réseau instable : on réessaie, puis on explique
            derniere = e
            time.sleep(3 * (essai + 1))
    raise ErreurAcquisition(f"Impossible de joindre {url} après 4 essais : {derniere}")


def _taille_totale(r: requests.Response) -> int | None:
    """Taille complète du fichier d'après les en-têtes ; inconnue si la réponse est compressée ou sans longueur."""
    if r.headers.get("content-encoding"):
        return None
    m = re.search(r"/(\d+)$", r.headers.get("content-range", ""))
    longueur = m.group(1) if m else r.headers.get("content-length")
    return int(longueur) if longueur else None


def telecharger(session: requests.Session, url: str, destination: Path,
                taille_attendue: int | None = None) -> tuple[str, int]:
    """Télécharge un fichier en entier, ou échoue : un fichier tronqué n'entre jamais dans le verrou.

    Le fichier est demandé sans compression pour connaître sa taille, puis repris là où il s'est arrêté :
    la passerelle de Melodi coupe les connexions longues sans erreur, ce qui passerait pour une fin normale.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    tmp = destination.with_suffix(destination.suffix + ".partiel")
    recu, taille = 0, taille_attendue
    for _ in range(REPRISES):
        entetes = {"Accept-Encoding": "identity"} | ({"Range": f"bytes={recu}-"} if recu else {})
        r = _get(session, url, stream=True, timeout=(30, DELAI_LECTURE), headers=entetes)
        if recu and r.status_code != 206:  # le serveur ne sait pas reprendre : on recommence
            recu = 0
        taille = taille or _taille_totale(r)
        interrompu = False
        try:
            with open(tmp, "ab" if recu else "wb") as f:
                for bloc in r.iter_content(1 << 20):
                    f.write(bloc)
                    recu += len(bloc)
        except requests.RequestException:
            interrompu = True
        finally:
            r.close()
        if taille is None and interrompu:
            recu = 0
        elif taille is None or recu >= taille:
            break
    if (taille is not None and recu != taille) or not tmp.exists():
        tmp.unlink(missing_ok=True)
        raise ErreurAcquisition(f"Téléchargement incomplet de {url} : {recu} octets reçus sur {taille}.")
    tmp.replace(destination)
    return sha256(destination), destination.stat().st_size


def _nom_depuis_reponse(r: requests.Response, defaut: str) -> str:
    cd = r.headers.get("content-disposition", "")
    m = re.search(r'filename\*?="?([^";]+)"?', cd)
    return m.group(1) if m else defaut


# --------------------------------------------------------------------------- modes d'acquisition


def acquerir_npm(c: dict, session: requests.Session) -> list[Fichier]:
    a = c["acquisition"]
    dest = CONFIG.brutes / c["id"] / Path(a["archive"]).name
    empreinte, taille = telecharger(session, a["archive"], dest)
    algo, attendu = a["integrite"].split("-", 1)
    h = hashlib.new(algo)
    h.update(dest.read_bytes())
    if base64.b64encode(h.digest()).decode() != attendu:
        raise ErreurAcquisition(f"{c['id']} : l'intégrité du paquet ne correspond pas à {a['integrite']}")
    with tarfile.open(dest) as t:
        t.extractall(dest.parent, filter="data")
    return [Fichier(c["id"], dest, a["archive"], empreinte, taille, f"{a['paquet']}@{a['version']}")]


def acquerir_url(c: dict, session: requests.Session) -> list[Fichier]:
    a = c["acquisition"]
    # Une adresse d'API (extraction filtrée) n'a pas de nom de fichier : le contrat en donne un.
    dest = CONFIG.brutes / c["id"] / (a.get("fichier") or Path(a["url"]).name)
    empreinte, taille = telecharger(session, a["url"], dest)
    if a.get("retirer_colonnes"):
        empreinte, taille = retirer_colonnes(dest, a["retirer_colonnes"])
    return [Fichier(c["id"], dest, a["url"], empreinte, taille)]


def retirer_colonnes(chemin: Path, noms: list[str]) -> tuple[str, int]:
    """Retire d'un CSV des colonnes qui changent à chaque demande sans rien dire de la donnée (identifiant d'objet tiré
    par le service WFS) : deux acquisitions d'un même contenu gardent la même empreinte (H1, date de mise à jour)."""
    with open(chemin, encoding="utf-8", newline="") as f:
        lignes = list(csv.reader(f))
    garder = [i for i, n in enumerate(lignes[0]) if n not in noms] if lignes else []
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([[ligne[i] for i in garder] for ligne in lignes])
    return sha256(chemin), chemin.stat().st_size


def metadonnees_melodi(session: requests.Session, jeu: str) -> dict:
    time.sleep(DELAI_MELODI)
    return _get(session, f"{MELODI}/catalog/{jeu}").json()


def produit_csv_melodi(meta: dict) -> dict:
    produits = meta.get("product") or meta.get("products") or []
    if isinstance(produits, dict):
        produits = [produits]
    candidats = [
        p for p in produits
        if str(p.get("format", "")).upper() == "CSV" and str(p.get("language", "FR")).upper() in ("FR", "")
    ]
    if len(candidats) != 1:
        raise ErreurAcquisition(
            f"Melodi : {len(candidats)} fichier(s) CSV trouvés pour le jeu (un seul attendu). "
            "Voir la fiche du jeu sur https://catalogue-donnees.insee.fr"
        )
    return candidats[0]


def url_csv_melodi(meta: dict) -> str:
    return produit_csv_melodi(meta)["accessURL"]


def acquerir_melodi(c: dict, session: requests.Session) -> list[Fichier]:
    jeu = c["acquisition"]["jeu"]
    try:
        meta = metadonnees_melodi(session, jeu)
    except ErreurAcquisition as e:
        raise ErreurAcquisition(
            f"{c['id']} : le jeu Melodi {jeu} est introuvable ou injoignable ({e}). "
            f"Chercher son identifiant : proto sources --chercher {' '.join(c['acquisition'].get('recherche', [jeu]))}"
        ) from e
    produit = produit_csv_melodi(meta)
    url = produit["accessURL"]
    dest = CONFIG.brutes / c["id"] / f"{jeu}_CSV_FR.zip"
    empreinte, taille = telecharger(session, url, dest, produit.get("byteSize"))
    if not zipfile.is_zipfile(dest):
        dest.unlink()
        raise ErreurAcquisition(f"{c['id']} : l'archive reçue de Melodi pour {jeu} est illisible ({url}).")
    titre = meta.get("title")
    if isinstance(titre, list):
        titre = next((t.get("content") for t in titre if t.get("lang") == "fr"), "")
    ecrire_texte(dest.parent / "metadonnees_melodi.json", json.dumps(meta, ensure_ascii=False, indent=1))
    return [Fichier(c["id"], dest, url, empreinte, taille, str(titre or jeu))]


def chercher_melodi(mots: list[str]) -> list[tuple[str, str]]:
    session = _session()
    catalogue = _get(session, f"{MELODI}/catalog/all").json()
    trouves = []
    for jeu in catalogue:
        titres = jeu.get("title", [])
        texte = " ".join(t.get("content", "") for t in titres) if isinstance(titres, list) else str(titres)
        ident = jeu.get("identifier", "")
        if all(m.lower() in (texte + " " + ident).lower() for m in mots):
            trouves.append((ident, texte))
    return sorted(trouves)


def ressources_datagouv(session: requests.Session, jeu: str) -> list[dict]:
    return _get(session, f"{DATAGOUV}/datasets/{jeu}/").json().get("resources", [])


def choisir_ressources(ressources: list[dict], regle: dict) -> list[dict]:
    motif = re.compile(regle.get("titre", ".*"))
    fmt = str(regle.get("format", "")).lower()
    retenues = [
        r for r in ressources
        if motif.search(r.get("title") or "") and (not fmt or str(r.get("format", "")).lower() == fmt)
    ]
    if regle.get("toutes"):
        return retenues
    if regle.get("plus_recente") and retenues:
        # Titres datés par trimestre ou par année (« 2026T2-Commune ») : le plus grand est le plus récent.
        return [max(retenues, key=lambda r: r.get("title") or "")]
    if len(retenues) != 1:
        lignes = "\n".join(f"  - {r.get('title')} [{r.get('format')}] {r.get('url')}" for r in ressources)
        raise ErreurAcquisition(
            f"{len(retenues)} ressource(s) correspondent au motif {regle} (une seule attendue). "
            f"Ressources du jeu :\n{lignes}\nAjuster le motif dans contrats/sources.yaml."
        )
    return retenues


def acquerir_datagouv(c: dict, session: requests.Session) -> list[Fichier]:
    a = c["acquisition"]
    fichiers = []
    for r in choisir_ressources(ressources_datagouv(session, a["jeu"]), a["ressource"]):
        nom = re.sub(r"[^\w.-]+", "_", r.get("title") or r["id"])
        # Le format déclaré peut être un type complet (vnd.openxmlformats-…) : le titre fait foi s'il a une extension.
        ext = Path(nom).suffix if re.fullmatch(r"\.\w{2,5}", Path(nom).suffix) else "." + str(r.get("format", "bin")).lower()
        dest = CONFIG.brutes / c["id"] / (nom if nom.lower().endswith(ext.lower()) else nom + ext)
        empreinte, taille = telecharger(session, r["url"], dest)
        fichiers.append(Fichier(c["id"], dest, r["url"], empreinte, taille, r.get("title") or ""))
    return fichiers


def champs_ods(meta: dict, regles: dict) -> dict[str, str]:
    """Associe chaque champ attendu à un champ réel d'après son nom ou son libellé."""
    champs = meta.get("fields") or meta.get("dataset", {}).get("fields", [])
    trouves = {}
    for cle, regle in regles.items():
        for motif in regle["libelles"]:
            m = [f["name"] for f in champs if re.search(motif, f.get("label", "")) or re.search(motif, f["name"])]
            if m:
                trouves[cle] = m[0]
                break
        if cle not in trouves:
            noms = ", ".join(f"{f['name']} ({f.get('label', '')})" for f in champs)
            raise ErreurAcquisition(f"Champ « {cle} » introuvable. Champs du jeu : {noms}")
    return trouves


def verifier_lignes(chemin: Path, attendu: int) -> None:
    """Un export sans taille annoncée peut s'arrêter sans erreur : on compare ses lignes au total du portail."""
    with open(chemin, encoding="utf-8", newline="") as f:
        lignes = sum(1 for _ in csv.reader(f, delimiter=";")) - 1
    if lignes != attendu:
        chemin.unlink()
        raise ErreurAcquisition(f"Export incomplet de {chemin.name} : {lignes} lignes sur {attendu} annoncées.")


def acquerir_ods(c: dict, session: requests.Session) -> list[Fichier]:
    a = c["acquisition"]
    base = f"{a['portail']}/api/explore/v2.1/catalog/datasets/{a['jeu']}"
    meta = _get(session, base).json()
    champs = champs_ods(meta, a["champs"])
    libelles = ", ".join(f'"{v["libelle"]}"' for v in c.get("agregats", {}).values())
    # Toute la France pour les agrégats utiles : les comparaisons financières sont nationales (F-CMP-05). Les comptes
    # des groupements et des départements ne servent qu'au département pilote : le contrat le restreint.
    where = f'{champs["agregat"]} IN ({libelles})'
    if a.get("restreindre_au_departement"):
        where += f' AND {champs["departement"]} = "{a["filtre_departement"]}"'
    url = f"{base}/exports/csv?delimiter=%3B&where={requests.utils.quote(where)}"
    dest = CONFIG.brutes / c["id"] / f"{a['jeu']}.csv"
    empreinte, taille = telecharger(session, url, dest)
    verifier_lignes(dest, _get(session, f"{base}/records", params={"where": where, "limit": 0}).json()["total_count"])
    ecrire_texte(dest.parent / "champs.json", json.dumps(champs, ensure_ascii=False, indent=1))
    return [Fichier(c["id"], dest, url, empreinte, taille, a["jeu"])]


EXPORT_PAGINE = "export paginé"


def acquerir_datafair(c: dict, session: requests.Session) -> list[Fichier]:
    """Jeu d'un portail data-fair lu page par page (quelques champs seulement), écrit en CSV.

    Le portail ne propose pas d'export réduit : on suit les liens « next » jusqu'au bout, puis on compare le nombre de
    lignes au total annoncé. Un export incomplet n'entre jamais dans le verrou."""
    a = c["acquisition"]
    base = f"{a['portail']}/data-fair/api/v1/datasets/{a['jeu']}/lines"
    url = f"{base}?size={a.get('taille_page', 10000)}&select={','.join(a['champs'])}"
    dest = CONFIG.brutes / c["id"] / a["fichier"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".partiel")
    total, lignes, page = None, 0, url
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(a["champs"])
        while page:
            j = _get(session, page, timeout=180).json()
            total = j["total"] if total is None else total
            for r in j["results"]:
                w.writerow(["" if r.get(k) is None else r[k] for k in a["champs"]])
            lignes += len(j["results"])
            page = j.get("next") if j["results"] else None
    if lignes != total:
        tmp.unlink()
        raise ErreurAcquisition(f"Export incomplet de {a['jeu']} : {lignes} lignes sur {total} annoncées.")
    tmp.replace(dest)
    return [Fichier(c["id"], dest, url, sha256(dest), dest.stat().st_size, EXPORT_PAGINE)]


MODES = {
    "npm": acquerir_npm,
    "url": acquerir_url,
    "melodi": acquerir_melodi,
    "datagouv": acquerir_datagouv,
    "ods": acquerir_ods,
    "datafair": acquerir_datafair,
    "commons": photos.acquerir_commons,
    "blasons": blasons.acquerir_blasons,
    "banatic": gouvernance.acquerir_banatic,
    "hatvp": gouvernance.acquerir_hatvp,
    "sirene": entreprises.acquerir_sirene,
    "rna": entreprises.acquerir_rna,
    "bodacc": procedures.acquerir_bodacc,
    "carreaux": calques.acquerir_carreaux,
    "decp": marches.acquerir_decp,
    "balances": finances.acquerir_balances,
    "versement_mobilite": mobilite.acquerir_versement_mobilite,
    "transport": transports.acquerir_transports,
    "plan": plan.acquerir_plan,
}


# --------------------------------------------------------------------------- verrou


def lire_verrou() -> dict:
    if CONFIG.verrou.exists():
        return yaml.safe_load(CONFIG.verrou.read_text(encoding="utf-8")) or {}
    return {}


def ecrire_verrou(verrou: dict) -> None:
    entete = (
        "# Verrou des sources : adresses et empreintes réellement téléchargées.\n"
        "# Généré par `proto acquerir` ; à versionner avec le code pour rejouer la chaîne à l'identique (H1).\n"
    )
    ecrire_texte(CONFIG.verrou, entete + yaml.safe_dump(verrou, allow_unicode=True, sort_keys=True))


def acquerir_verrouille(source_id: str, entrees: list[dict], session: requests.Session) -> list[Fichier]:
    fichiers = []
    for e in entrees:
        dest = CONFIG.brutes / e["fichier"]
        if dest.exists() and sha256(dest) == e["sha256"]:
            fichiers.append(Fichier(source_id, dest, e["url"], e["sha256"], e["taille"], e.get("titre", "")))
            continue
        if e.get("titre") == EXPORT_PAGINE:  # reconstitué page par page : l'adresse ne redonne pas le fichier
            raise ErreurAcquisition(f"{source_id} : le fichier {e['fichier']} manque ou a changé ; il se reconstitue "
                                    "page par page. Relancer sans --verrouille, puis versionner le verrou.")
        empreinte, taille = telecharger(session, e["url"], dest, e["taille"])
        if empreinte != e["sha256"]:
            raise ErreurAcquisition(
                f"{source_id} : le fichier {e['url']} a changé chez le producteur "
                f"(empreinte {empreinte[:12]}… au lieu de {e['sha256'][:12]}…). "
                "Relancer sans --verrouille pour accepter le nouveau millésime, puis versionner le verrou."
            )
        fichiers.append(Fichier(source_id, dest, e["url"], empreinte, taille, e.get("titre", "")))
    if source_id == "S001":  # le paquet doit être extrait
        for f in fichiers:
            with tarfile.open(f.chemin) as t:
                t.extractall(f.chemin.parent, filter="data")
    return fichiers


def acquerir(sources: list[str] | None = None, verrouille: bool = False) -> dict[str, list[Fichier]]:
    contrats = charger_contrats()
    verrou = lire_verrou()
    session = _session()
    resultats: dict[str, list[Fichier]] = {}
    erreurs = {}
    nouvelles: dict[str, dict] = {}
    for c in contrats["sources"]:
        if sources and c["id"] not in sources:
            continue
        try:
            if verrouille and c["id"] in verrou:
                fichiers = acquerir_verrouille(c["id"], verrou[c["id"]]["fichiers"], session)
            else:
                fichiers = MODES[c["acquisition"]["mode"]](c, session)
            resultats[c["id"]] = fichiers
            entrees = [f.entree_verrou() for f in fichiers]
            ancien = verrou.get(c["id"]) or {}
            meme_contenu = sorted((e["url"], e["sha256"]) for e in entrees) == sorted(
                (e["url"], e["sha256"]) for e in ancien.get("fichiers", []))
            nouvelles[c["id"]] = {
                "nom": c["nom"],
                # Date à laquelle ce contenu a été acquis pour la première fois : inchangée tant que les empreintes
                # ne changent pas, pour que deux exécutions verrouillées publient la même date de mise à jour (H1).
                "acquis_le": ancien["acquis_le"] if meme_contenu and ancien.get("acquis_le")
                else datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "fichiers": entrees,
            }
        except ErreurAcquisition as e:
            erreurs[c["id"]] = str(e)
    # Le verrou est relu juste avant d'écrire : une acquisition longue lancée en parallèle (DPE, une heure) ne doit
    # pas effacer les sources acquises entre-temps par une autre ; seules les sources de cette acquisition changent.
    ecrire_verrou(lire_verrou() | nouvelles)
    if erreurs:
        rapport = CONFIG.donnees / "rapport_acquisition.yaml"
        rapport.parent.mkdir(parents=True, exist_ok=True)
        ecrire_texte(rapport, yaml.safe_dump(erreurs, allow_unicode=True))
    return resultats | {"_erreurs": erreurs}
