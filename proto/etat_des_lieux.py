"""État des lieux d'une commune ou d'une intercommunalité : ce qui est, sans comparaison (demande de T du 17 novembre).

Le panneau de la carte ne situe plus un territoire parmi des territoires peu comparables : chaque lieu a ses
spécificités. L'état des lieux rassemble, section par section, des faits du territoire lui-même : ses habitants et leur
évolution, ses activités et ses employeurs (répertoire SIRENE), ses services et sa mairie (base permanente des
équipements, annuaire de l'administration), ses associations (répertoire national des associations), son logement, son
sol et ses risques, ses comptes et les projets que l'État a aidés, puis ce à quoi il appartient. Les phrases viennent
des vues des thèmes, déjà composées par modèles (RG30), ou des modèles écrits ici ; chaque ligne porte sa source et sa
période (RG37). Une vue absente ou vide ne donne pas de ligne : rien n'est complété par supposition.

Rien de personnel (RG31) : un entrepreneur individuel n'est jamais nommé (sa dénomination est vide dès l'acquisition),
une association l'est par son titre déclaré, une mairie par les coordonnées de l'institution. Aucun classement de
territoires (RG20) : les employeurs d'un territoire sont rangés par tranche d'effectif déclarée, puis par nom.
"""

from __future__ import annotations

import json
from collections import defaultdict

from .chargement import existe
from .formats import formater
from .politiques import _adresse_annuaire, _liste, _montant, _pluriel, _premier

LISTE_EMPLOYEURS = 10  # employeurs nommés, les autres comptés
LISTE_ASSOCIATIONS = 8  # associations nommées (les dernières créées), les autres comptées
LISTE_PROJETS = 3  # projets aidés nommés (les plus récents), les autres comptés
ANNUAIRE_ENTREPRISES = "https://annuaire-entreprises.data.gouv.fr/entreprise"
# Tranches d'effectif salarié du répertoire SIRENE (nomenclature de l'INSEE, variable « trancheEffectifs »). « NN » :
# unité non employeuse ou effectif inconnu, ou déclaration de plus de trois ans : la tranche n'est alors pas dite.
TRANCHES = {
    "00": "aucun salarié au 31 décembre", "01": "1 ou 2 salariés", "02": "3 à 5 salariés", "03": "6 à 9 salariés",
    "11": "10 à 19 salariés", "12": "20 à 49 salariés", "21": "50 à 99 salariés", "22": "100 à 199 salariés",
    "31": "200 à 249 salariés", "32": "250 à 499 salariés", "41": "500 à 999 salariés",
    "42": "1 000 à 1 999 salariés", "51": "2 000 à 4 999 salariés",
    "52": "5 000 à 9 999 salariés", "53": "10 000 salariés ou plus",
}
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


def _rang_tranche(code: str | None) -> int:
    return int(code) if code and code.isdigit() else -1


def _heure(h: str | None) -> str | None:
    """« 08:30:00 » → « 8 h 30 » ; « 14:00:00 » → « 14 h »."""
    if not h or ":" not in h:
        return None
    hh, mm = h.split(":")[:2]
    return f"{int(hh)} h" + (f" {mm}" if mm != "00" else "")


def horaires(valeur: str | None) -> list[str]:
    """Plages d'ouverture de l'annuaire de l'administration (liste JSON, une entrée par suite de jours), en phrases :
    « du lundi au vendredi : 8 h 30 à 12 h, 14 h à 17 h ». Une entrée illisible est omise, jamais devinée."""
    try:
        plages = json.loads(valeur or "[]")
    except ValueError:
        return []
    sortie = []
    for p in plages if isinstance(plages, list) else []:
        if not isinstance(p, dict):
            continue
        debut, fin = (p.get("nom_jour_debut") or "").lower(), (p.get("nom_jour_fin") or "").lower()
        if debut not in JOURS:
            continue
        jours = debut if not fin or fin == debut else f"du {debut} au {fin}"
        heures = []
        for i in range(1, 5):
            a, b = _heure(p.get(f"valeur_heure_debut_{i}")), _heure(p.get(f"valeur_heure_fin_{i}"))
            if a and b:
                heures.append(f"{a} à {b}")
        if not heures:
            continue
        texte = f"{jours} : {', '.join(heures)}"
        if (p.get("commentaire") or "").strip():
            texte += f" ({p['commentaire'].strip()})"
        sortie.append(texte[0].upper() + texte[1:])
    return sortie


class TissuLocal:
    """Établissements (SIRENE), associations (RNA), mairies (annuaire de l'administration) et projets aidés par l'État
    (DETR, DSIL) du département, lus une fois pour tous ses territoires."""

    def __init__(self, con, departement: str):
        self.dep = departement
        self.etablissements: dict[str, tuple[int, int]] = {}
        self.employeurs: dict[str, list[dict]] = defaultdict(list)
        self.associations: dict[str, list[dict]] = defaultdict(list)
        self.mairies: dict[str, dict] = {}
        self.projets: dict[str, list[dict]] = defaultdict(list)
        self.siren_commune: dict[str, str] = {}
        self.periode_projets: str | None = None
        self.sirene, self.rna = existe(con, "brut_S347"), existe(con, "brut_S348")
        self._sirene(con)
        self._associations(con)
        self._mairies(con)
        self._projets(con)

    def _sirene(self, con) -> None:
        if not self.sirene:
            return
        motif = f"{self.dep}%"
        for code, actifs, employeurs in con.execute(
                "SELECT CAST(code_commune AS VARCHAR), count(*), count(*) FILTER (WHERE employeur = 'O') "
                "FROM brut_S347 WHERE fichier LIKE '%etablissements.csv' AND etat = 'A' "
                "AND CAST(code_commune AS VARCHAR) LIKE ? GROUP BY 1", [motif]).fetchall():
            self.etablissements[code] = (actifs, employeurs)
        libelle = dict(con.execute("SELECT CAST(code_activite AS VARCHAR), libelle_activite FROM brut_S347 "
                                   "WHERE fichier LIKE '%activites.csv'").fetchall())
        # Personnes morales diffusibles seulement : leur dénomination est vide dans les autres cas (acquisition).
        for code, siren, nom, sigle, enseigne, activite, tranche, annee in con.execute("""
                SELECT CAST(e.code_commune AS VARCHAR), CAST(e.siren AS VARCHAR), u.denomination, u.sigle, e.enseigne,
                       e.activite, lpad(CAST(e.tranche_effectifs AS VARCHAR), 2, '0'),
                       CAST(e.annee_effectifs AS VARCHAR)
                FROM brut_S347 e JOIN brut_S347 u ON u.siren = e.siren AND u.fichier LIKE '%unites_legales.csv'
                WHERE e.fichier LIKE '%etablissements.csv' AND e.etat = 'A' AND e.employeur = 'O'
                  AND coalesce(u.denomination, '') <> '' AND CAST(e.code_commune AS VARCHAR) LIKE ?
                ORDER BY e.siret""", [motif]).fetchall():
            nom = nom.strip() + (f" ({sigle.strip()})" if (sigle or "").strip() else "")
            enseigne = (enseigne or "").strip()
            self.employeurs[code].append({
                "nom": nom, "enseigne": enseigne if enseigne and enseigne.lower() not in nom.lower() else None,
                "activite": libelle.get(activite) or activite, "tranche": tranche,
                "taille": TRANCHES.get(tranche), "annee": (annee or "").split(".")[0] or None, "siren": siren,
            })
        for liste in self.employeurs.values():
            liste.sort(key=lambda x: (-_rang_tranche(x["tranche"]), x["nom"], x["enseigne"] or ""))

    def _associations(self, con) -> None:
        if not self.rna:
            return
        # « A » : active, d'après la description des données diffusées par le RNA (D : dissoute, S : supprimée).
        for code, ident, titre, creee in con.execute(
                "SELECT CAST(code_commune AS VARCHAR), identifiant, titre, CAST(date_creation AS VARCHAR) "
                "FROM brut_S348 WHERE position = 'A' AND CAST(code_commune AS VARCHAR) LIKE ? "
                "ORDER BY identifiant", [f"{self.dep}%"]).fetchall():
            self.associations[code].append({"id": ident, "titre": (titre or "").strip(), "creee": creee or ""})
        for liste in self.associations.values():
            liste.sort(key=lambda x: (x["creee"], x["titre"]), reverse=True)

    def _mairies(self, con) -> None:
        if not existe(con, "brut_S344"):
            return
        colonnes = {r[0] for r in con.execute("SELECT column_name FROM information_schema.columns "
                                              "WHERE table_name = 'brut_S344'").fetchall()}
        plages = "plage_ouverture" if "plage_ouverture" in colonnes else "NULL"
        candidates: dict[str, list[dict]] = defaultdict(list)
        for nom, pivot, adresse, tel, site, fiche, ouverture in con.execute(
                f'SELECT nom, "pivot", adresse, telephone, site_internet, url_service_public, {plages} '
                "FROM brut_S344 ORDER BY nom, id").fetchall():
            try:
                lignes = json.loads(pivot or "[]")
            except ValueError:
                continue
            for p in lignes:
                if p.get("type_service_local") != "mairie":
                    continue
                for code in p.get("code_insee_commune") or []:
                    candidates[code].append({k: v for k, v in {
                        "nom": nom.strip(), "adresse": _adresse_annuaire(adresse), "telephone": _premier(tel),
                        "site": _premier(site), "fiche": fiche, "horaires": horaires(ouverture),
                    }.items() if v})
        # La mairie principale : le nom le plus court (« Mairie - Montbard » plutôt que celui d'une mairie annexe).
        for code, liste in candidates.items():
            self.mairies[code] = min(liste, key=lambda s: (len(s["nom"]), s["nom"]))

    def _projets(self, con) -> None:
        if existe(con, "brut_S342"):
            self.siren_commune = dict(con.execute("SELECT code_commune, siren_commune FROM brut_S342 "
                                                  "WHERE fichier LIKE '%communes.csv'").fetchall())
        if not existe(con, "brut_S209"):
            return
        annees = set()
        for exercice, dispositif, siren, intitule, subvention in con.execute(
                "SELECT exercice AS exercice, dispositif AS dispositif, beneficiaire_siren AS beneficiaire_siren, "
                "intitule AS intitule, subvention AS subvention FROM brut_S209 WHERE beneficiaire_dep = ? "
                "ORDER BY exercice DESC, intitule", [self.dep.zfill(3)]).fetchall():
            s = str(siren or "").strip()
            if not s:
                continue
            annees.add(str(exercice))
            self.projets[s].append({"annee": str(exercice), "dispositif": (dispositif or "").strip(),
                                    "intitule": (intitule or "").strip(), "subvention": _montant(subvention)})
        if annees:
            a = sorted(annees)
            self.periode_projets = a[0] if len(a) == 1 else f"{a[0]}-{a[-1]}"


# --------------------------------------------------------------------------- composition


def _vue(vues: dict, theme: str, ident: str) -> dict | None:
    return next((v for v in vues.get(theme, []) if v.get("id") == ident), None)


def _faits(v: dict | None) -> dict[str, str]:
    return {x["libelle"]: x.get("valeur_texte") for x in (v or {}).get("lignes") or [] if x.get("libelle")}


def _ligne(texte: str | None, v: dict | None = None, source: str | None = None, periode: str | None = None,
           **extra) -> dict | None:
    if not texte:
        return None
    return {"texte": texte, "source": source or (v or {}).get("source"),
            "periode": periode or (v or {}).get("periode")} | {k: x for k, x in extra.items() if x}


def _lecture(vues: dict, theme: str, ident: str, prefixe: str = "") -> dict | None:
    v = _vue(vues, theme, ident)
    return _ligne(prefixe + v["lecture"], v) if v and v.get("lecture") else None


def _part(v: dict | None, debuts: tuple[str, ...]) -> float | None:
    """Part (en %) des lignes d'une répartition dont le libellé commence par l'un des débuts donnés."""
    lignes = [x for x in (v or {}).get("lignes") or [] if x["libelle"].startswith(debuts)
              and isinstance(x.get("mesure"), (int, float))]
    return sum(x["mesure"] for x in lignes) if lignes else None


def _repartition(vues: dict, theme: str, ident: str) -> dict | None:
    v = _vue(vues, theme, ident)
    return v if v and v.get("type") == "repartition" and v.get("lignes") else None


def _periode_en_mots(periode: str | None) -> str:
    if periode and "-" in periode:
        a, b = periode.split("-", 1)
        return f"De {a} à {b}"
    return f"En {periode}" if periode else ""


def habitants(vues: dict, blocs: dict) -> list[dict]:
    b = blocs.get("D01")
    sortie = []
    if b and b.get("etat") in ("valeur", "zero") and b.get("phrase"):
        sortie.append(_ligne(b["phrase"], source=b["source"]["id"], periode=b.get("periode")))
    sortie.append(_lecture(vues, "demographie", "population"))
    if v := _vue(vues, "demographie", "soldes"):
        f = _faits(v)
        nat = f.get("Solde naturel (naissances moins décès)")
        mig = f.get("Solde migratoire apparent (arrivées moins départs)")
        if f.get("Naissances") and f.get("Décès") and nat and mig:
            sortie.append(_ligne(f"{_periode_en_mots(v.get('periode'))} : {f['Naissances']} naissances et "
                                 f"{f['Décès']} décès (solde naturel {nat}) ; solde migratoire apparent {mig}.", v))
    if v := _repartition(vues, "demographie", "ages"):
        jeunes, ages = _part(v, ("Moins de 15",)), _part(v, ("60 à 74", "75 ans"))
        if jeunes is not None and ages is not None:
            sortie.append(_ligne(f"{formater(jeunes, 1)} % des habitants ont moins de 15 ans, {formater(ages, 1)} % "
                                 "ont 60 ans ou plus.", v))
    if v := _repartition(vues, "demographie", "categories_sociales"):
        retraites = _part(v, ("Retraités",))
        actives = [x for x in v["lignes"] if not x["libelle"].startswith(("Retraités", "Autres inactifs"))
                   and isinstance(x.get("mesure"), (int, float))]
        if retraites is not None and actives:
            m = max(actives, key=lambda x: (x["mesure"], x["libelle"]))
            sortie.append(_ligne(f"Parmi les 15 ans ou plus : {formater(retraites, 1)} % de retraités ; catégorie "
                                 f"active la plus nombreuse : {m['libelle'].lower()} ({m['mesure_texte']} %).", v))
    v = _vue(vues, "revenus-et-social", "niveaux")
    if v and v.get("lecture") and v.get("type") == "repartition":
        sortie.append(_ligne(v["lecture"], v))
    return sortie


def activites(vues: dict, codes: list[str], tissu: TissuLocal, plusieurs: bool, noms: dict[str, str]) -> list[dict]:
    sortie = [_lecture(vues, "emploi-et-economie", "emplois")]
    if (v := _repartition(vues, "emploi-et-economie", "lieu_travail")) and not plusieurs:
        ici = _part(v, ("Dans la commune",))
        if ici is not None:
            sortie.append(_ligne(f"{formater(ici, 1)} % des actifs occupés qui habitent ici y travaillent aussi.", v))
    if v := _repartition(vues, "emploi-et-economie", "secteurs"):
        m = max((x for x in v["lignes"] if isinstance(x.get("mesure"), (int, float))),
                key=lambda x: (x["mesure"], x["libelle"]), default=None)
        if m and m["mesure"] > 0:
            sortie.append(_ligne(f"Premier secteur des emplois salariés : {m['libelle'][0].lower()}{m['libelle'][1:]} "
                                 f"({m['mesure_texte']} %).", v))
    actifs = sum(tissu.etablissements.get(c, (0, 0))[0] for c in codes)
    employeurs = sum(tissu.etablissements.get(c, (0, 0))[1] for c in codes)
    if tissu.sirene:
        nommes = sorted((dict(e, commune=noms.get(c)) for c in codes for e in tissu.employeurs.get(c, [])),
                        key=lambda x: (-_rang_tranche(x["tranche"]), x["nom"], x["commune"] or ""))
        liste = [{"nom": e["nom"] + (f" · {e['enseigne']}" if e["enseigne"] else ""),
                  "detail": " · ".join(x for x in (
                      e["commune"] if plusieurs else None, e["activite"],
                      f"{e['taille']} ({e['annee']})" if e["taille"] and e["annee"] else e["taille"]) if x),
                  "lien": f"{ANNUAIRE_ENTREPRISES}/{e['siren']}"} for e in nommes[:LISTE_EMPLOYEURS]]
        texte = (f"{_pluriel(actifs, 'établissement actif inscrit', 'établissements actifs inscrits')} au répertoire "
                 f"SIRENE, dont {_pluriel(employeurs, 'employeur')}.")
        if nommes:
            texte += " Employeurs nommés (personnes morales), du plus grand effectif déclaré au plus petit :"
        reste = len(nommes) - LISTE_EMPLOYEURS
        sortie.append(_ligne(texte, source="S347", liste=liste,
                             reste=f"Et {_pluriel(reste, 'autre personne morale', 'autres personnes morales')} "
                                   "employeuses." if reste > 0 else None,
                             note="Entrepreneurs individuels et unités non diffusibles : comptés, jamais nommés."
                             if employeurs > len(nommes) else None))
    sortie.append(_lecture(vues, "emploi-et-economie", "creations"))
    if v := _vue(vues, "emploi-et-economie", "agriculture"):
        orientation = _faits(v).get("Orientation agricole dominante")
        if orientation and "secret" not in orientation:
            sortie.append(_ligne(f"Orientation agricole dominante : {orientation[0].lower()}{orientation[1:]}.", v))
    sortie.append(_lecture(vues, "emploi-et-economie", "hebergement_touristique"))
    return sortie


def associations(codes: list[str], tissu: TissuLocal, plusieurs: bool, noms: dict[str, str]) -> list[dict]:
    if not tissu.rna:
        return []
    toutes = sorted((dict(a, commune=noms.get(c)) for c in codes for a in tissu.associations.get(c, [])),
                    key=lambda x: (x["creee"], x["titre"]), reverse=True)
    if not toutes:
        return [_ligne("Aucune association active n'a son siège ici dans le répertoire national des associations.",
                       source="S348")]
    liste = [{"nom": a["titre"], "detail": " · ".join(x for x in (
        a["commune"] if plusieurs else None, f"créée en {a['creee'][:4]}" if a["creee"] else None) if x)}
        for a in toutes[:LISTE_ASSOCIATIONS]]
    texte = f"{_pluriel(len(toutes), 'association active a son', 'associations actives ont leur')} siège ici."
    reste = len(toutes) - LISTE_ASSOCIATIONS
    return [_ligne(texte + (" Les dernières créées :" if len(toutes) > 1 else ""), source="S348", liste=liste,
                   reste=f"Et {_pluriel(reste, 'autre', 'autres')}." if reste > 0 else None)]


def services(vues: dict, code: str | None, tissu: TissuLocal) -> list[dict]:
    sortie = []
    m = tissu.mairies.get(code) if code else None
    if m:
        details = " · ".join(x for x in (m.get("adresse"), m.get("telephone")) if x)
        sortie.append(_ligne(f"{m['nom']}{' : ' + details if details else ''}.", source="S344", liste=[
            {"nom": h, "detail": None} for h in m.get("horaires", [])],
            liens=[x for x in ({"texte": "Fiche sur Service-public.fr", "href": m.get("fiche")},
                               {"texte": "Site de la commune", "href": m.get("site")}) if x["href"]]))
    if (v := _vue(vues, "equipements-et-services", "quotidien")) and v.get("lignes"):
        presents = [f"{x['libelle'][0].lower()}{x['libelle'][1:]} ({x['valeur_texte']})" for x in v["lignes"]
                    if x.get("present")]
        absents = [f"{x['libelle'][0].lower()}{x['libelle'][1:]}" for x in v["lignes"] if not x.get("present")]
        morceaux = ([f"présents : {', '.join(presents)}"] if presents else []) + (
            [f"absents : {', '.join(absents)}"] if absents else [])
        sortie.append(_ligne("Équipements du quotidien " + " ; ".join(morceaux) + ".", v))
    sortie.append(_lecture(vues, "equipements-et-services", "domaines"))
    if v := _vue(vues, "education", "ecoles"):
        f = _faits(v)
        morceaux = [f"{f[ecoles]} {un if f[ecoles] == '1' else plusieurs}"
                    + (f" ({f[eleves]} élèves)" if f.get(eleves) else "")
                    for ecoles, eleves, un, plusieurs in (
                        ("Écoles publiques", "Élèves des écoles publiques", "école publique", "écoles publiques"),
                        ("Écoles privées sous contrat", "Élèves des écoles privées sous contrat",
                         "école privée sous contrat", "écoles privées sous contrat"))
                    if f.get(ecoles) and f[ecoles] != "0"]
        if morceaux:
            sortie.append(_ligne("Écoles : " + " ; ".join(morceaux) + ".", v))
    sortie.append(_lecture(vues, "sante", "apl", "Accès aux médecins généralistes : "))
    if v := _vue(vues, "acteurs-et-gouvernance", "dispositifs"):
        for libelle, valeur in _faits(v).items():
            if valeur and (valeur.startswith("oui") or (libelle == "France services" and not valeur.startswith(
                    "aucune"))):
                sortie.append(_ligne(f"{libelle} : {valeur}.", v))
    if v := _vue(vues, "numerique", "fibre"):
        f = _faits(v)
        if f.get("Locaux raccordables à la fibre") and f.get("Locaux à desservir"):
            sortie.append(_ligne(f"Fibre : {f['Locaux raccordables à la fibre']} locaux raccordables sur "
                                 f"{f['Locaux à desservir']}.", v))
    return sortie


def logement(vues: dict) -> list[dict]:
    sortie = [_lecture(vues, "logement", "parc")]
    if v := _repartition(vues, "logement", "statut"):
        prop, social = _part(v, ("Propriétaire",)), _part(v, ("Locataire du parc social",))
        if prop is not None:
            sortie.append(_ligne(f"{formater(prop, 1)} % des ménages sont propriétaires de leur logement"
                                 + (f", {formater(social, 1)} % locataires d'un logement social." if social is not None
                                    else "."), v))
    if v := _repartition(vues, "logement", "emmenagement"):
        recents = _part(v, ("Moins de 2 ans", "De 2 à 4 ans"))
        if recents is not None:
            sortie.append(_ligne(f"{formater(recents, 1)} % des ménages ont emménagé depuis moins de cinq ans.", v))
    sortie.append(_lecture(vues, "logement", "vacance"))
    sortie.append(_lecture(vues, "logement", "construction"))
    if v := _vue(vues, "logement", "prix"):
        f = _faits(v)
        morceaux = [f"{f[prix]} pour les {mot}" + (f" ({f[ventes]} ventes)" if f.get(ventes) else "")
                    for prix, ventes, mot in (("Prix médian au m², maisons", "Ventes de maisons", "maisons"),
                                              ("Prix médian au m², appartements", "Ventes d'appartements",
                                               "appartements")) if f.get(prix)]
        if morceaux:
            sortie.append(_ligne("Prix médian au m² : " + ", ".join(morceaux) + ".", v))
    return sortie


def sol_et_risques(vues: dict) -> list[dict]:
    sortie = [_lecture(vues, "foncier", "flux")]
    if v := _vue(vues, "foncier", "friches"):
        f = _faits(v)
        n = f.get("Friches potentielles, à confirmer")
        if n and n != "0":
            surface = f.get("Surface des unités foncières des friches non reconverties")
            sortie.append(_ligne(f"Friches potentielles, à confirmer : {n}" + (f" ({surface})" if surface else "")
                                 + ".", v))
    if (v := _vue(vues, "environnement-et-risques", "risques_majeurs")) and v.get("lecture"):
        noms = [x["libelle"][0].lower() + x["libelle"][1:] for x in v.get("lignes") or [] if x.get("libelle")]
        texte = v["lecture"].removesuffix(".") + (f" : {', '.join(noms)}." if noms else ".")
        sortie.append(_ligne(texte, v))
    sortie.append(_lecture(vues, "environnement-et-risques", "catnat", "Catastrophes naturelles reconnues : "))
    sortie.append(_lecture(vues, "environnement-et-risques", "cours_d_eau"))
    return sortie


def finances(vues: dict, siren: str | None, tissu: TissuLocal) -> list[dict]:
    sortie = []
    v = _vue(vues, "finances-locales", "fonctionnement")
    if v and v.get("series"):
        derniers = {s["nom"]: s["points"][-1] for s in v["series"] if s.get("points")}
        annees = {p[0] for p in derniers.values()}
        if len(annees) == 1 and {"Dépenses de fonctionnement", "Recettes de fonctionnement"} <= set(derniers):
            annee = annees.pop()
            texte = (f"En {annee} : {derniers['Recettes de fonctionnement'][2]} € de recettes de fonctionnement, "
                     f"{derniers['Dépenses de fonctionnement'][2]} € de dépenses")
            if "Épargne brute" in derniers:
                texte += f", {derniers['Épargne brute'][2]} € d'épargne brute"
            sortie.append(_ligne(texte + ".", v, periode=str(annee)))
        elif v.get("lecture"):
            sortie.append(_ligne(v["lecture"], v))
    sortie.append(_lecture(vues, "finances-locales", "dette"))
    projets = tissu.projets.get(siren or "", [])
    if tissu.periode_projets:
        if projets:
            total = sum(p["subvention"] or 0 for p in projets)
            texte = (f"{_pluriel(len(projets), 'projet aidé', 'projets aidés')} par l'État (dotations de soutien à "
                     f"l'investissement), {formater(round(total))} € de subventions.")
            liste = [{"nom": p["intitule"], "detail": " · ".join(x for x in (
                p["annee"], p["dispositif"], f"{formater(round(p['subvention']))} €" if p["subvention"] else None)
                if x)} for p in projets[:LISTE_PROJETS]]
            sortie.append(_ligne(texte + (" Les plus récents :" if len(projets) > 1 else ""), source="S209",
                                 periode=tissu.periode_projets, liste=liste))
        elif siren:
            sortie.append(_ligne("Aucun projet aidé par l'État (dotations de soutien à l'investissement) dans les "
                                 "listes publiées.", source="S209", periode=tissu.periode_projets))
    return sortie


def rattachements(type_: str, vues: dict, fil: list[dict], cartouche: dict) -> list[dict]:
    sortie = []
    epci = next((f for f in fil if f.get("niveau") == "epci"), None)
    if type_ == "commune" and epci:
        sortie.append(_ligne(f"Intercommunalité : {epci['nom']}.", source="S001",
                             lien={"niveau": "epci", "slug": epci.get("slug")} if epci.get("slug") else None))
    if type_ == "commune" and cartouche.get("arrondissement"):
        sortie.append(_ligne(f"Arrondissement : {cartouche['arrondissement']}.", source="S001"))
    if v := _vue(vues, "acteurs-et-gouvernance", "conseillers_departementaux"):
        cantons = [x["libelle"].removeprefix("Canton de ").removeprefix("Canton d'")
                   for x in v.get("lignes") or [] if x.get("libelle", "").startswith("Canton")]
        if len(cantons) == 1:
            sortie.append(_ligne(f"Canton : {cantons[0]}.", v))
        elif cantons:
            sortie.append(_ligne(f"Cantons : {_liste(cantons)}.", v))
    if v := _vue(vues, "acteurs-et-gouvernance", "parlementaires"):
        circ = sorted({x["libelle"].split(", ", 1)[1].removesuffix(" circonscription") for x in v.get("lignes") or []
                       if x.get("libelle", "").startswith("Député") and ", " in x["libelle"]},
                      key=lambda c: (len(c), c))
        if len(circ) == 1:
            sortie.append(_ligne(f"Circonscription législative : {circ[0]}.", v))
        elif circ:
            sortie.append(_ligne(f"Circonscriptions législatives : {_liste(circ)}.", v))
    if v := _vue(vues, "contexte-territorial", "zonages"):
        f = _faits(v)
        for libelle in ("Schéma de cohérence territoriale", "Zone du logement (ABC)"):
            if f.get(libelle) and f[libelle] != "—":
                sortie.append(_ligne(f"{libelle} : {f[libelle]}.", v))
        for libelle in ("Loi littoral", "Loi montagne"):
            if f.get(libelle) and not f[libelle].lower().startswith("non"):
                sortie.append(_ligne(f"{libelle} : {f[libelle].lower()}.", v))
    if v := _vue(vues, "contexte-territorial", "aire_attraction"):
        f = _faits(v)
        aire = f.get("Aire d'attraction")
        if aire and f.get("Position"):
            sortie.append(_ligne(f"{f['Position']} de l'aire d'attraction de {aire}.", v))
        elif f.get("Position"):
            sortie.append(_ligne(f"{f['Position']}.", v))
    return sortie


SECTIONS = [
    ("habitants", "Habitants"),
    ("activites", "Activités et employeurs"),
    ("services", "Services et mairie"),
    ("associations", "Associations"),
    ("logement", "Logement"),
    ("sol", "Sol, eau et risques"),
    ("finances", "Comptes et projets aidés"),
    ("rattachements", "Rattachements"),
]


def etat_des_lieux(type_: str, code: str, codes: list[str], noms: dict[str, str], vues: dict, blocs: list[dict],
                   tissu: TissuLocal, fil: list[dict], cartouche: dict) -> list[dict]:
    """Sections de l'état des lieux d'une commune (`codes` = [code]) ou d'une intercommunalité (`codes` = ses communes
    du département) ; une section sans fait est omise."""
    par_id = {b["id"]: b for b in blocs}
    plusieurs = type_ != "commune"
    siren = tissu.siren_commune.get(code) if type_ == "commune" else code
    contenu = {
        "habitants": habitants(vues, par_id),
        "activites": activites(vues, codes, tissu, plusieurs, noms),
        "services": services(vues, None if plusieurs else code, tissu),
        "associations": associations(codes, tissu, plusieurs, noms),
        "logement": logement(vues),
        "sol": sol_et_risques(vues),
        "finances": finances(vues, siren, tissu),
        "rattachements": rattachements(type_, vues, fil, cartouche),
    }
    return [{"id": ident, "titre": titre, "lignes": [x for x in contenu[ident] if x]}
            for ident, titre in SECTIONS if any(contenu[ident])]
