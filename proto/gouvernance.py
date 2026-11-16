"""Registres de la gouvernance locale : groupements et compétences (BANATIC), représentants d'intérêts (HATVP).

Demande de T du 16 novembre : comprendre les ressorts d'une politique publique (qui est compétent, qui décide, qui met
en œuvre, qui finance, qui contrôle). Ces registres donnent le squelette ; les documents locaux (arrêtés de délégation,
délibérations de désignation, conventions) le complètent.

Les deux producteurs livrent un gros fichier national, régénéré chaque jour : son empreinte changerait sans que le
contenu change. L'acquisition en tire donc des tables réduites au département, triées, sans horodatage ; ce sont elles
qui entrent au verrou (comme la colonne d'identifiant retirée du service de l'OFB). Rien de personnel n'est gardé :
ni le nom du président d'un groupement (BANATIC), ni les dirigeants et collaborateurs d'un représentant d'intérêts
(HATVP). Les élus viennent du répertoire national des élus, qui dit leurs fonctions.
"""

from __future__ import annotations

import csv
import io
import zipfile
from collections import defaultdict
from pathlib import Path

import requests

from .config import CONFIG

BANATIC = "https://www.banatic.interieur.gouv.fr/consultation/api/export/pregenere/telecharger/France"
HATVP_RI = "https://www.hatvp.fr/agora/opendata/csv/Vues_Separees_CSV.zip"
# Jeu BANATIC de data.gouv.fr : table de passage entre code officiel des communes et SIREN (membres des groupements).
JEU_BANATIC = "5e1f20058b4c414d3f94460d"
TITRE_PASSAGE = "Correspondance code communes INSEE et SIREN"

# Colonnes du fichier national BANATIC → colonnes gardées (la civilité et le nom du président ne le sont pas).
GROUPEMENT = {
    "N° SIREN": "siren", "Nom du groupement": "nom", "Nature juridique": "nature_juridique",
    "Département": "departement", "Commune siège": "commune_siege", "Date de création": "date_creation",
    "Syndicat à la carte": "syndicat_a_la_carte", "Population totale": "population",
    "Nombre de membres": "nombre_membres", "Nombre total des délégués": "nombre_delegues",
    "Numéro et libellé de la voie du siège": "adresse", "Code postal du siège": "code_postal",
    "Ville du siège": "ville", "Téléphone du siège": "telephone", "Courriel du siège": "courriel",
    "Site internet du siège": "site_internet",
}
MEMBRE = {"Siren membre": "siren_membre", "Nom membre": "nom_membre",
          "Catégorie des membres du groupement": "categorie_membre",
          "Population totale du membre du groupement": "population_membre",
          "Nombre des délégués du membre": "delegues_membre"}
PREMIERE_COMPETENCE = "Concession de la distribution publique d'électricité"
FIN_COMPETENCES = "Adhésion siren"


def _texte(v) -> str:
    return "" if v is None else str(v).strip()


def _ecrire(chemin: Path, entetes: list[str], lignes: list[list]) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(entetes)
        w.writerows(sorted(lignes))


def commune_du_departement(siren: str, departement: str) -> bool:
    """SIREN d'une commune : « 21 », le département sur deux caractères, puis le numéro (212100242 : Arnay-sous-Vitteaux)."""
    return siren.startswith("21" + departement) and len(siren) == 9


def extraire_banatic(lignes, departement: str, communes: set[str] | None = None) -> dict[str, list[list]]:
    """Lignes du fichier national (une par groupement et par membre) → groupements, adhésions et compétences des
    groupements qui touchent le département : siège dans le département, une commune du département parmi leurs
    membres, ou un groupement déjà retenu parmi leurs membres (syndicat dont une intercommunalité est membre).

    `communes` : SIREN des communes du département, lus dans la table de passage. Une commune nouvelle reçoit un SIREN
    en « 200… » : sans cette table, seul le préfixe des communes historiques les reconnaît."""
    est_commune = (communes.__contains__ if communes is not None
                   else lambda s: commune_du_departement(s, departement))
    lignes = iter(lignes)
    tete = [_texte(x) for x in next(lignes)]
    i = {nom: k for k, nom in enumerate(tete)}
    debut, fin = i[PREMIERE_COMPETENCE], i[FIN_COMPETENCES]
    competences = tete[debut:fin]
    groupes: dict[str, dict] = {}
    membres: dict[str, set[tuple]] = defaultdict(set)
    exerce: dict[str, set[str]] = defaultdict(set)
    for ligne in lignes:
        siren = _texte(ligne[i["N° SIREN"]])
        if not siren:
            continue
        if siren not in groupes:
            groupes[siren] = {v: _texte(ligne[i[k]]) for k, v in GROUPEMENT.items()}
            exerce[siren] = {c for c, v in zip(competences, ligne[debut:fin], strict=True) if _texte(v) == "OUI"}
        m = tuple(_texte(ligne[i[k]]) for k in MEMBRE)
        if m[0]:
            membres[siren].add(m)
    retenus = {s for s, g in groupes.items() if g["departement"].startswith(f"{departement} ")
               or any(est_commune(m[0]) for m in membres[s])}
    while True:  # un syndicat dont un groupement retenu est membre touche aussi le département
        plus = {s for s in groupes if s not in retenus and any(m[0] in retenus for m in membres[s])}
        if not plus:
            break
        retenus |= plus
    return {
        "groupements": [[g[v] for v in GROUPEMENT.values()] for s, g in groupes.items() if s in retenus],
        "adhesions": [[s, *m] for s in retenus for m in membres[s]],
        "competences": [[s, c] for s in retenus for c in exerce[s]],
    }


def passage_communes(texte: str, departement: str) -> list[list[str]]:
    """Table de passage nationale (« code INSEE;SIREN;nom ») → lignes des communes du département."""
    lignes = list(csv.reader(io.StringIO(texte), delimiter=";"))
    return [[r[0].strip(), r[1].strip(), r[2].strip()] for r in lignes[1:]
            if len(r) >= 3 and r[0].strip().startswith(departement) and len(r[0].strip()) == 5]


def acquerir_banatic(c: dict, session: requests.Session):
    """Fichier national du jour (une centaine de Mo), réduit aux groupements qui touchent le département ; table de
    passage des communes (code officiel et SIREN) réduite au département."""
    import openpyxl

    from .acquisition import Fichier, _get, sha256, telecharger

    dossier = CONFIG.brutes / c["id"]
    departement = c["acquisition"]["departement"]
    meta = _get(session, f"https://www.data.gouv.fr/api/1/datasets/{JEU_BANATIC}/").json()
    adresse = next(r["url"] for r in meta["resources"] if r["title"].strip() == TITRE_PASSAGE)
    passage = passage_communes(_get(session, adresse).content.decode("cp1252"), departement)
    brut = dossier / "banatic-france.xlsx"
    telecharger(session, BANATIC, brut)
    classeur = openpyxl.load_workbook(brut, read_only=True)
    tables = extraire_banatic(classeur.worksheets[0].iter_rows(values_only=True), departement,
                              {r[1] for r in passage})
    classeur.close()
    brut.unlink()  # le fichier national n'est pas gardé : il change chaque jour, les tables réduites le remplacent
    tables["communes"] = passage
    entetes = {"groupements": list(GROUPEMENT.values()), "adhesions": ["siren_groupement", *MEMBRE.values()],
               "competences": ["siren_groupement", "competence"],
               "communes": ["code_commune", "siren_commune", "nom_commune"]}
    fichiers = []
    for nom, lignes in tables.items():
        chemin = dossier / f"{nom}.csv"
        _ecrire(chemin, entetes[nom], lignes)
        fichiers.append(Fichier(c["id"], chemin, BANATIC, sha256(chemin), chemin.stat().st_size,
                                f"{len(lignes)} lignes"))
    return fichiers


# --------------------------------------------------------------------------- HATVP

# Un travailleur indépendant est inscrit sous son propre nom : une personne, jamais publiée (RG31).
PERSONNES = {"Travailleur indépendant"}


def date_iso(texte: str | None) -> str:
    """« 02/09/2025 » → « 2025-09-02 » ; une date déjà au format ISO est gardée."""
    t = (texte or "").strip()[:10]
    return f"{t[6:10]}-{t[3:5]}-{t[0:2]}" if len(t) == 10 and t[2] == "/" else t


def _lire_vue(z: zipfile.ZipFile, nom: str) -> list[dict]:
    membre = next(n for n in z.namelist() if n.endswith(f"/{nom}") or n == nom)
    with z.open(membre) as f:
        return list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", newline=""), delimiter=";"))


def extraire_hatvp(z: zipfile.ZipFile, departement: str) -> dict[str, list[list]]:
    """Représentants d'intérêts établis dans le département (code postal) et leurs activités déclarées : objet,
    domaines, responsables publics visés. Ni dirigeants ni collaborateurs (personnes)."""
    infos = {r["representants_id"]: r for r in _lire_vue(z, "1_informations_generales.csv")
             if (r.get("code_postal") or "").strip().startswith(departement)
             and (r.get("label_categorie_organisation") or "").strip() not in PERSONNES}
    secteurs = defaultdict(set)
    for r in _lire_vue(z, "9_secteurs_activites.csv"):
        if r["representants_id"] in infos:
            secteurs[r["representants_id"]].add(r["secteur_activite"].strip())
    niveaux = defaultdict(set)
    for r in _lire_vue(z, "6_niveaux_intervention.csv"):
        if r["representants_id"] in infos:
            niveaux[r["representants_id"]].add(r["niveau_intervention"].strip())
    exercice_de = {r["exercices_id"]: r["representants_id"] for r in _lire_vue(z, "15_exercices.csv")
                   if r["representants_id"] in infos}
    activites = {r["activite_id"]: r for r in _lire_vue(z, "8_objets_activites.csv") if r["exercices_id"] in exercice_de}
    domaines = defaultdict(set)
    for r in _lire_vue(z, "7_domaines_intervention.csv"):
        if r["activite_id"] in activites:
            domaines[r["activite_id"]].add(r["domaines_intervention_actions_menees"].strip())
    # Actions : une activité en compte plusieurs ; les responsables publics visés sont rattachés à chaque action.
    action_de = {}
    for r in _lire_vue(z, "14_observations.csv"):
        if r["activite_id"] in activites:
            action_de[r["action_representation_interet_id"]] = r["activite_id"]
    vises = defaultdict(set)
    for r in _lire_vue(z, "13_ministeres_aai_api.csv"):
        a = action_de.get(r["action_representation_interet_id"])
        if a:
            vises[a].add((r.get("responsable_public") or r.get("departement_ministeriel") or "").strip())
    joindre = lambda x: " | ".join(sorted(v for v in x if v))  # noqa: E731
    return {
        "representants": [[k, r["denomination"].strip(), (r.get("identifiant_national") or "").strip(),
                           r["code_postal"].strip(), (r.get("site_web") or "").strip(),
                           date_iso(r.get("date_premiere_publication")),
                           (r.get("label_categorie_organisation") or "").strip(),
                           joindre(secteurs[k]), joindre(niveaux[k])] for k, r in infos.items()],
        "activites": [[exercice_de[a["exercices_id"]], k, date_iso(a.get("date_publication_activite")),
                       " ".join(a["objet_activite"].split()), joindre(domaines[k]), joindre(vises[k])]
                      for k, a in activites.items()],
    }


def acquerir_hatvp(c: dict, session: requests.Session):
    """Archive nationale du répertoire (vues séparées), réduite aux représentants établis dans le département."""
    from .acquisition import Fichier, sha256, telecharger

    dossier = CONFIG.brutes / c["id"]
    brut = dossier / "vues-separees.zip"
    telecharger(session, HATVP_RI, brut)
    with zipfile.ZipFile(brut) as z:
        tables = extraire_hatvp(z, c["acquisition"]["departement"])
    brut.unlink()
    entetes = {"representants": ["representant_id", "denomination", "identifiant_national", "code_postal",
                                 "site_web", "inscrit_le", "categorie", "secteurs", "niveaux"],
               "activites": ["representant_id", "activite_id", "publiee_le", "objet", "domaines", "responsables_vises"]}
    fichiers = []
    for nom, lignes in tables.items():
        chemin = dossier / f"{nom}.csv"
        _ecrire(chemin, entetes[nom], lignes)
        fichiers.append(Fichier(c["id"], chemin, HATVP_RI, sha256(chemin), chemin.stat().st_size,
                                f"{len(lignes)} lignes"))
    return fichiers
