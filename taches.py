"""Tâches du prototype, identiques sous Windows, macOS et Linux (remplace `make`, absent de Windows).

    python taches.py installer tout verifier      plusieurs tâches à la suite, arrêt à la première erreur
    python taches.py --liste                      liste des tâches

Toutes les commandes Python passent par l'interpréteur qui lance ce script : activer d'abord
l'environnement voulu (par exemple `conda activate territoires`).
"""

from __future__ import annotations

import functools
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RACINE = Path(__file__).resolve().parent
SITE = RACINE / "site"
PY = sys.executable
# Sortie console en UTF-8 dans les processus lancés, même quand elle est redirigée (Windows : cp1252 sinon).
ENV = os.environ | {"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
# Pages mesurées par Lighthouse (H2) : accueil, petite commune, grande commune, intercommunalité,
# page thème la plus fournie, fiche d'indicateur, explorateur de cartes et « Lire le territoire ».
PAGES_MESUREES = ["/", "/communes/21425-montbard/", "/communes/21231-dijon/",
                  "/intercommunalites/242101434-cc-du-pays-chatillonnais/", "/communes/21231-dijon/logement/",
                  "/indicateurs/r01-niveau-de-vie-median/", "/cartes/densite-de-population/", "/lire-le-territoire/"]


class Echec(Exception):
    pass


def lancer(*commande: str | Path, dossier: Path = RACINE, env: dict | None = None) -> None:
    texte = " ".join(str(c) for c in commande)
    print(f"\n$ {texte}", flush=True)
    if subprocess.run([str(c) for c in commande], cwd=dossier, env=env or ENV).returncode:
        raise Echec(texte)


def outil(nom: str, aide: str) -> str:
    chemin = shutil.which(nom)  # trouve aussi npm.cmd et npx.cmd sous Windows
    if not chemin:
        raise Echec(f"« {nom} » introuvable. {aide}")
    return chemin


NODE = "Installer Node.js 22.17 ou plus récent (https://nodejs.org), puis rouvrir le terminal."


def proto(*args: str) -> None:
    lancer(PY, "-m", "proto", *args)


def installer() -> None:
    """dépendances Python (mode éditable, avec pytest et ruff) et dépendances du site"""
    if sys.version_info < (3, 11):  # noqa: UP036 (ce script peut être lancé avant toute installation)
        raise Echec(f"Python {sys.version.split()[0]} : il faut Python 3.11 ou plus récent "
                    "(par exemple `conda create -n territoires python=3.12`).")
    lancer(PY, "-m", "pip", "install", "-e", ".[dev]")
    lancer(outil("npm", NODE), "ci", dossier=SITE)


def tout() -> None:
    """acquisition des 12 sources, chargement, vérification, calcul, publication, manifeste"""
    proto("tout")


def hors_ligne() -> None:
    """même chaîne, sans retélécharger les fichiers déjà présents"""
    proto("tout", "--sans-acquisition")


def verifier() -> None:
    """contrats confrontés aux fichiers téléchargés (à lire avant de calculer)"""
    proto("verifier")


def tests() -> None:
    """cohérence des registres, lint et tests sur sources synthétiques"""
    lancer(PY, "scripts/verifier_registres.py")
    lancer(PY, "-m", "ruff", "check", "proto", "tests", "scripts", "orchestration", "taches.py")
    # Signale toute lecture ou écriture de texte sans encodage explicite (voir pyproject.toml).
    lancer(PY, "-m", "pytest", "-q", env=ENV | {"PYTHONWARNDEFAULTENCODING": "1"})


def tests_rapides() -> None:
    """version courte, sans exécuter la chaîne : registres, lint et tests unitaires (moins d'une minute)"""
    lancer(PY, "scripts/verifier_registres.py")
    lancer(PY, "-m", "ruff", "check", "proto", "tests", "scripts", "orchestration", "taches.py")
    lancer(PY, "-m", "pytest", "-q", "-m", "not chaine", env=ENV | {"PYTHONWARNDEFAULTENCODING": "1"})


def h1() -> None:
    """H1 : deux exécutions verrouillées, puis comparaison de leurs manifestes"""
    proto("tout", "--verrouille")
    with tempfile.TemporaryDirectory() as d:
        premier = Path(d) / "manifeste_1.json"
        shutil.copyfile(RACINE / "donnees" / "sorties" / "manifeste.json", premier)
        proto("tout", "--verrouille")
        proto("comparer", str(premier), str(RACINE / "donnees" / "sorties" / "manifeste.json"))


def relecture() -> None:
    """classeur de relecture experte des points signalés (H4), après une exécution réelle"""
    proto("relecture")


def site() -> None:
    """fiches HTML statiques dans site/build, poids mesuré dans site/mesure.json"""
    npm = outil("npm", NODE)
    lancer(npm, "run", "build", dossier=SITE)
    lancer(npm, "run", "mesurer", dossier=SITE)


class _Silencieux(SimpleHTTPRequestHandler):
    def log_message(self, *args) -> None:
        pass


def mesurer() -> None:
    """H2 en laboratoire : Lighthouse mobile sur quatre pages (Google Chrome requis)"""
    import json

    construit = SITE / "build"
    if not (construit / "index.html").exists():
        raise Echec("site/build est vide : lancer d'abord `python taches.py site`.")
    npx = outil("npx", NODE)
    sortie = RACINE / "donnees" / "sorties" / "lighthouse"
    sortie.mkdir(parents=True, exist_ok=True)
    serveur = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Silencieux, directory=str(construit)))
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    port = serveur.server_address[1]
    try:
        for chemin in PAGES_MESUREES:
            rapport = sortie / f"lh{chemin.replace('/', '_')}.json"
            lancer(npx, "--yes", "lighthouse@13", f"http://127.0.0.1:{port}{chemin}", "--quiet",
                   "--form-factor=mobile", "--throttling-method=devtools",
                   "--only-categories=performance,accessibility,best-practices",
                   "--chrome-flags=--headless=new", "--output=json", f"--output-path={rapport}")
            r = json.loads(rapport.read_text(encoding="utf-8"))
            a = r["audits"]
            print(f"{chemin}  LCP {a['largest-contentful-paint']['displayValue']}  "
                  f"CLS {a['cumulative-layout-shift']['displayValue']}  "
                  f"TBT {a['total-blocking-time']['displayValue']}  "
                  f"accessibilité {round(r['categories']['accessibility']['score'] * 100)}")
    finally:
        serveur.shutdown()


def inp() -> None:
    """H2 : INP de la carte d'accueil, vraie fenêtre Chrome, processeur ralenti 4 fois, 3 passages (~20 min)"""
    # Ne pas reconstruire site/build pendant la mesure ; pour mesurer une copie figée :
    # node scripts/mesurer-inp.mjs --dossier <copie> --trace (depuis site/).
    if not (SITE / "build" / "index.html").exists():
        raise Echec("site/build est vide : lancer d'abord `python taches.py site`.")
    node = outil("node", NODE)
    lancer(node, "scripts/mesurer-inp.mjs", "--dossier", "build", "--sortie", "../donnees/sorties/inp", "--trace",
           dossier=SITE)


# Publication sur GitHub Pages : le site est construit sur ce poste, à partir de ses données, puis envoyé sur la
# branche gh-pages du distant « github ». La chaîne n'y tourne pas : elle télécharge environ 15 Go, plus que le disque
# d'une machine d'intégration de GitHub (14 Go).
PAGES = SITE / "build-pages"
LIMITE_PAGES = 1024**3  # GitHub : « Published GitHub Pages sites may be no larger than 1 GB ».


def _taille(dossier: Path) -> int:
    return sum(f.stat().st_size for f in dossier.rglob("*") if f.is_file() and ".git" not in f.parts)


def _git(*args: str, dossier: Path = RACINE) -> str:
    sortie = subprocess.run([outil("git", "Installer Git."), *args], cwd=dossier, capture_output=True, text=True,
                            encoding="utf-8")
    return sortie.stdout.strip()


def pages() -> None:
    """site pour GitHub Pages dans site/build-pages : adresses sous /Atlas, styles dans des fichiers communs"""
    env = ENV | {"SITE_BASE": os.environ.get("SITE_BASE", "/Atlas"), "SITE_STYLES_EXTERNES": "oui",
                 "SITE_SORTIE": "build-pages"}
    lancer(outil("npm", NODE), "run", "build", dossier=SITE, env=env)
    (PAGES / ".nojekyll").touch()  # sans ce fichier, GitHub Pages passe le site à Jekyll, qui ignore le dossier _app
    print(f"site/build-pages : {_taille(PAGES) / 1024**2:.0f} Mo (GitHub Pages : 1 024 Mo au plus)")


def publier() -> None:
    """envoie site/build-pages sur la branche gh-pages du distant « github » (GitHub Pages)"""
    if not (PAGES / "index.html").exists():
        raise Echec("site/build-pages est vide : lancer d'abord `python taches.py pages`.")
    taille = _taille(PAGES)
    if taille > LIMITE_PAGES and os.environ.get("PAGES_AU_DELA_DE_1_GO") != "oui":
        raise Echec(f"le site fait {taille / 1024**2:.0f} Mo, au-delà de la limite de GitHub Pages (1 024 Mo). "
                    "Pour essayer quand même : PAGES_AU_DELA_DE_1_GO=oui.")
    url = _git("remote", "get-url", "github")
    if not url:
        raise Echec("pas de distant « github » : git remote add github https://github.com/<compte>/<dépôt>.git")
    git = outil("git", "Installer Git.")
    # Un dépôt jetable dans le dossier construit : l'historique du code ne grossit pas des 38 000 fichiers du site.
    shutil.rmtree(PAGES / ".git", ignore_errors=True)
    lancer(git, "init", "-q", "-b", "gh-pages", dossier=PAGES)
    lancer(git, "add", "-A", dossier=PAGES)
    lancer(git, "-c", f"user.name={_git('config', 'user.name')}", "-c", f"user.email={_git('config', 'user.email')}",
           "commit", "-q", "-m", f"Site construit depuis {_git('rev-parse', '--short', 'HEAD')}", dossier=PAGES)
    lancer(git, "push", "--force", url, "gh-pages", dossier=PAGES)


def dagster() -> None:
    """interface Dagster facultative (installer d'abord : pip install -e ".[orchestration]")"""
    lancer(PY, "-m", "dagster", "dev", "-f", "orchestration/definitions.py")


def propre() -> None:
    """supprime l'entrepôt, les sorties et le site construit (garde les fichiers téléchargés)"""
    for chemin in ("donnees/entrepot.duckdb", "donnees/entrepot.duckdb.wal"):
        (RACINE / chemin).unlink(missing_ok=True)
    for dossier in ("donnees/sorties", "site/build", "site/build-pages", "site/.svelte-kit"):
        shutil.rmtree(RACINE / dossier, ignore_errors=True)


TACHES = {f.__name__.replace("_", "-"): f for f in (installer, tout, hors_ligne, verifier, tests, tests_rapides, h1,
                                                      relecture, site, mesurer, inp, pages, publier, dagster,
                                                      propre)}


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help", "--liste"):
        print(__doc__)
        for nom, f in TACHES.items():
            print(f"  {nom:<11} {f.__doc__}")
        return 0
    inconnues = [t for t in argv if t not in TACHES]
    if inconnues:
        print(f"Tâche inconnue : {', '.join(inconnues)}. Voir `python taches.py --liste`.", file=sys.stderr)
        return 2
    for nom in argv:
        print(f"\n=== {nom}", flush=True)
        try:
            TACHES[nom]()
        except Echec as e:
            print(f"\nÉchec de « {nom} » : {e}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
