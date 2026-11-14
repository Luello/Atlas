"""Vues détaillées : risques, énergie, cours d'eau, climat."""

from __future__ import annotations

from ..acquisition import contrat
from ..formats import formater
from .base import Portee, _a_colonnes, _par_commune, _vers_communes, cellule, courbe, date_fr, grille, repartition


def vues_risques(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S116", "id_gaspar", "lib_risque_jo"):
        return {}
    debut, fin = con.execute("SELECT min(left(date_signature_arrete, 4)), max(left(date_signature_arrete, 4)) "
                             "FROM brut_S116").fetchone()
    par: dict[str, dict[str, tuple[int, str]]] = {}
    for code, peril, n, dernier in con.execute(
        """SELECT lpad(code_commune, 5, '0'), lib_risque_jo, count(DISTINCT id_gaspar), max(left(date_debut, 10))
           FROM brut_S116 GROUP BY 1, 2"""
    ).fetchall():
        par.setdefault(code, {})[peril] = (n, dernier)
    sortie: dict = {}
    for t in p.tous:
        commune = t.type == "commune"
        cumul: dict[str, list] = {}
        for c in p.communes_de(t):
            for peril, (n, dernier) in par.get(c, {}).items():
                x = cumul.setdefault(peril, [0, ""])
                x[0] += n
                x[1] = max(x[1], dernier or "")
        if not cumul:
            sortie[t.cle] = [{"id": "catnat", "type": "faits", "titre": "Catastrophes naturelles reconnues",
                              "source": "S116", "periode": f"{debut}-{fin}", "notes": [], "lignes": [],
                              "lecture": f"Aucun arrêté de catastrophe naturelle n'a reconnu ce territoire de {debut} "
                                         f"à {fin}."}]
            continue
        ordre = sorted(cumul.items(), key=lambda kv: (-kv[1][0], kv[0]))
        entetes = ["Péril", "Arrêtés" if commune else "Reconnaissances communales", "Début du dernier épisode"]
        rangs = [{"libelle": peril, "cellules": [cellule(n), {"texte": date_fr(d), "etat": "valeur"}]}
                 for peril, (n, d) in ordre]
        total = sum(n for _, (n, _) in ordre)
        lecture = (f"{formater(total)} {'arrêtés' if commune else 'reconnaissances communales'} de {debut} à {fin} ; "
                   f"le péril le plus fréquent : {ordre[0][0].lower()}.")
        notes = [] if commune else ["Un même arrêté compte autant de fois qu'il reconnaît de communes du territoire."]
        sortie[t.cle] = [grille("catnat", "Catastrophes naturelles reconnues", "S116", f"{debut}-{fin}", entetes,
                                rangs, lecture, notes)]
    return sortie


SECTEURS = [("RESIDENTIEL", "Résidentiel"), ("TERTIAIRE", "Tertiaire"), ("INDUSTRIE", "Industrie"),
            ("AGRICULTURE", "Agriculture"), ("INCONNU", "Secteur non renseigné")]
FILIERES = [("SOLAI", "Solaire"), ("EOLIE", "Éolien"), ("HYDLQ", "Hydraulique"), ("BIOEN", "Bioénergies"),
            ("GEOTH", "Géothermie"), ("MARIN", "Énergies marines")]


def vues_energie(con, p: Portee) -> dict:
    sortie: dict = {}
    if _a_colonnes(con, "brut_S133", "annee", "CODE GRAND SECTEUR"):
        conso = '"Conso totale (MWh)"'
        annees = [r[0] for r in con.execute(
            f"SELECT DISTINCT annee FROM brut_S133 WHERE TRY_CAST({conso} AS DOUBLE) IS NOT NULL ORDER BY 1").fetchall()]
        derniere = annees[-1]
        # (code, année, filière, secteur) -> (somme publiée, lignes secrètes)
        lignes = _par_commune(con, f"""SELECT "Code Commune", annee, FILIERE, "CODE GRAND SECTEUR",
                                              sum(TRY_CAST({conso} AS DOUBLE)),
                                              count(*) FILTER (WHERE TRY_CAST({conso} AS DOUBLE) IS NULL)
                                       FROM brut_S133 GROUP BY 1, 2, 3, 4""")
        for t in p.tous:
            membres = p.communes_de(t)
            if not any(c in lignes for c in membres):
                continue
            commune = t.type == "commune"
            cumul: dict = {}
            for c in membres:
                for an, fil, sect, v, secrets in lignes.get(c, []):
                    x = cumul.setdefault((an, fil, sect), [0.0, 0])
                    x[0] += v or 0
                    x[1] += secrets
            rangs = []
            for sect, lib in SECTEURS:
                cells = []
                for fil in ("Electricité", "Gaz"):
                    x = cumul.get((derniere, fil, sect))
                    if x is None:
                        cells.append({"texte": "—", "etat": "absent"})
                    elif x[1]:
                        cells.append({"texte": "secret" if commune else "non calculable",
                                      "etat": "secret" if commune else "incalculable"})
                    else:
                        cells.append(cellule(x[0]))
                if any(c["etat"] == "valeur" for c in cells) or any(c["etat"] in ("secret", "incalculable") for c in cells):
                    rangs.append({"libelle": lib, "cellules": cells})
            notes = ["« Secret » : le gestionnaire de réseau ne publie pas une consommation qui porte sur trop peu de "
                     "sites ; elle n'est pas nulle pour autant."]
            if not commune:
                notes.append("« Non calculable » : au moins une commune a une valeur secrète dans ce secteur.")
            sortie.setdefault(t.cle, []).append(grille(
                "secteurs_energie", "Consommation par secteur, en MWh", "S133", derniere,
                ["Secteur", "Électricité", "Gaz"], rangs,
                "Consommations relevées par les gestionnaires de réseaux, sans le fioul, le bois ni les autres énergies.",
                notes))
            depuis = str(contrat("S133").get("series_comparables_depuis") or annees[0])
            pts = []
            for an in [a for a in annees if a >= depuis]:
                vals = [cumul.get((an, fil, "RESIDENTIEL")) for fil in ("Electricité", "Gaz")]
                vals = [v for v in vals if v is not None]
                pts.append((int(an), None if not vals or any(v[1] for v in vals) else sum(v[0] for v in vals)))
            connus = [(a, v) for a, v in pts if v is not None]
            if len(connus) >= 2:
                sortie[t.cle].append(courbe(
                    "residentiel", "Consommation des logements, électricité et gaz", "S133", "MWh",
                    [{"nom": t.nom, "points": pts, "absent": "secret"}],
                    f"{formater(connus[-1][1])} MWh en {connus[-1][0]}, contre {formater(connus[0][1])} en "
                    f"{connus[0][0]}.",
                    [f"La série commence en {depuis} : cette année-là, les gestionnaires de réseaux ont changé la "
                     "répartition des sites entre secteurs, et les années antérieures ne se comparent pas."]))
    if _a_colonnes(con, "brut_S135", "codefiliere", "puismaxinstallee"):
        fin = con.execute("SELECT max(left(datemiseenservice_date, 4)) FROM brut_S135").fetchone()[0]
        lignes = _par_commune(con, """SELECT codeinseecommune, codefiliere, sum(TRY_CAST(puismaxinstallee AS DOUBLE)),
                                             sum(TRY_CAST(nbinstallations AS DOUBLE))
                                      FROM brut_S135 WHERE coalesce(codetechnologie, '') <> 'PPG.T' GROUP BY 1, 2""")
        dep = {}
        for c in p.communes_de(p.departement):
            for fil, kw, _ in lignes.get(c, []):
                dep[fil] = dep.get(fil, 0) + (kw or 0) / 1000
        for t in p.tous:
            v: dict = {}
            installations = 0.0
            for c in p.communes_de(t):
                for fil, kw, nb in lignes.get(c, []):
                    if fil in dict(FILIERES):
                        v[fil] = v.get(fil, 0) + (kw or 0) / 1000
                        installations += nb or 0
            if not any(v.values()):
                sortie.setdefault(t.cle, []).append({
                    "id": "filieres", "type": "faits", "titre": "Production d'électricité renouvelable par filière",
                    "source": "S135", "periode": fin, "notes": [], "lignes": [],
                    "lecture": f"Aucune installation de production d'électricité renouvelable raccordée fin {fin}."})
                continue
            vue = repartition("filieres", "Production d'électricité renouvelable par filière", "S135", fin,
                              FILIERES, v, [] if t.type == "departement" else [(p.departement.nom, dep)],
                              unite="MW", recensement=False)
            if vue["type"] == "repartition":
                for ligne in vue["lignes"]:
                    ligne["valeur_texte"] = formater(ligne["valeur"], 2)
                vue["total_texte"] = formater(sum(v.values()), 2)
                vue["notes"].append(f"{formater(installations)} installations, petites installations de toiture "
                                    "comprises (regroupées par commune par les gestionnaires).")
            elif vue["type"] == "etat":  # sous 20 « cas » : ici des mégawatts, pas des cas ; on donne les faits
                vue = {"id": "filieres", "type": "faits", "titre": "Production d'électricité renouvelable par filière",
                       "source": "S135", "periode": fin, "notes": [], "lecture": None,
                       "lignes": [{"libelle": lib, "valeur_texte": f"{formater(v[k], 2)} MW"}
                                  for k, lib in FILIERES if v.get(k)]}
            sortie.setdefault(t.cle, []).append(vue)
    return sortie


def vues_risques_majeurs(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S117", "cod_commune", "lib_risque", "num_risque"):
        return {}
    # Les codes à deux chiffres sont les risques ; un code plus long en précise la forme (112 pour l'inondation 11).
    lignes = _vers_communes(con, _par_commune(con, "SELECT DISTINCT cod_commune, num_risque, lib_risque FROM brut_S117"))
    sortie: dict = {}
    for t in p.tous:
        membres = p.communes_de(t)
        if t.type == "commune":
            risques = sorted(set(lignes.get(t.code, [])))
            principaux = [(n, lib) for n, lib in risques if len(n) <= 2 or not n.isdigit()]
            if not principaux:
                sortie[t.cle] = [{"id": "risques_majeurs", "type": "faits", "titre": "Risques majeurs recensés",
                                  "source": "S117", "periode": None, "notes": [], "lignes": [],
                                  "lecture": "La base GASPAR ne recense aucun risque majeur pour cette commune."}]
                continue
            rangs = []
            for n, lib in principaux:
                formes = [f.lower() if f[:3] != "Par" else f[4:] for m, f in risques if m != n and m.startswith(n)]
                rangs.append({"libelle": lib, "valeur_texte": " ; ".join(formes) if formes else "—"})
            sortie[t.cle] = [{"id": "risques_majeurs", "type": "faits", "titre": "Risques majeurs recensés",
                              "source": "S117", "periode": None, "notes": [], "lignes": rangs,
                              "lecture": f"{formater(len(principaux))} risques majeurs recensés par le dossier "
                                         "départemental des risques majeurs."}]
            continue
        compte: dict = {}
        for c in membres:
            for n, lib in set(lignes.get(c, [])):
                if len(n) <= 2 or not n.isdigit():
                    compte[lib] = compte.get(lib, 0) + 1
        if not compte:
            continue
        rangs = [{"libelle": lib, "cellules": [cellule(n), {"texte": f"{formater(100 * n / len(membres))} %",
                                                             "etat": "valeur"}]}
                 for lib, n in sorted(compte.items(), key=lambda kv: (-kv[1], kv[0]))]
        sortie[t.cle] = [grille("risques_majeurs", "Risques majeurs recensés", "S117", None,
                                ["Risque", "Communes concernées", "Part des communes"], rangs,
                                f"{formater(len(membres))} communes ; un risque compte une fois par commune.")]
    return sortie


ETATS_ECOLOGIQUES = {"1": "Très bon", "2": "Bon", "3": "Moyen", "4": "Médiocre", "5": "Mauvais", "U": "Non déterminé"}


def vues_cours_d_eau(con, p: Portee) -> dict:
    if not _a_colonnes(con, "brut_S321", "code_geographique", "cours_d_eau", "etat_ecologique"):
        return {}
    lignes = _vers_communes(con, _par_commune(
        con, "SELECT code_geographique, cours_d_eau, etat_ecologique FROM brut_S321 WHERE cours_d_eau IS NOT NULL"))
    notes = ["État écologique évalué par les agences de l'eau pour la directive-cadre sur l'eau, réévalué tous les "
             "six ans ; un cours d'eau sans station de mesure est évalué d'après les pressions qu'il subit.",
             "Le bon état écologique ne dit rien de la baignade, qui relève d'un contrôle sanitaire distinct."]
    sortie: dict = {}
    for t in p.tous:
        if t.type == "commune":
            ls = sorted(set(lignes.get(t.code, [])), key=lambda x: (str(x[0]).lower()))
            if not ls:
                continue
            rangs = [{"libelle": nom[:1].upper() + nom[1:], "valeur_texte": ETATS_ECOLOGIQUES.get(str(e), "—")}
                     for nom, e in ls]
            bons = sum(1 for _, e in ls if str(e) in ("1", "2"))
            sortie[t.cle] = [{"id": "cours_d_eau", "type": "faits", "titre": "État écologique des cours d'eau",
                              "source": "S321", "periode": None, "notes": notes, "lignes": rangs,
                              "lecture": f"{formater(bons)} cours d'eau sur {formater(len(ls))} en bon ou très bon "
                                         "état écologique."}]
            continue
        noms: dict[str, str] = {}
        for c in p.communes_de(t):
            for nom, e in lignes.get(c, []):
                noms.setdefault(nom, str(e))
        if not noms:
            continue
        compte: dict[str, int] = {}
        for e in noms.values():
            compte[e] = compte.get(e, 0) + 1
        rangs = [{"libelle": lib, "cellules": [cellule(compte[k]), {"texte": f"{formater(100 * compte[k] / len(noms))} %",
                                                                     "etat": "valeur"}]}
                 for k, lib in ETATS_ECOLOGIQUES.items() if k in compte]
        sortie[t.cle] = [grille("cours_d_eau", "État écologique des cours d'eau", "S321", None,
                                ["État écologique", "Cours d'eau", "Part des cours d'eau"], rangs,
                                f"{formater(len(noms))} cours d'eau ou tronçons nommés traversent le territoire.",
                                notes)]
    return sortie


CLIMADIAG = "https://meteofrance.com/climadiag-commune"


def vues_climat_futur(con, p: Portee) -> dict:
    """Aucun tableau ouvert par commune : renvoi vers le service de Météo-France (fonction F-EVO-04)."""
    sortie: dict = {}
    for t in p.tous:
        sortie[t.cle] = [{"id": "climat_futur", "type": "faits", "titre": "Climat futur", "source": None,
                          "periode": None, "notes": [], "lignes": [],
                          "lecture": "Les projections de jours très chauds, de sécheresse et de précipitations selon la "
                                     "trajectoire de réchauffement de référence pour l'adaptation ne sont pas encore "
                                     "reprises ici : Météo-France ne les publie par commune que dans son service "
                                     "Climadiag Commune, et en données brutes sur une grille de 8 km.",
                          "lien": {"texte": "Ouvrir Climadiag Commune (Météo-France)", "url": CLIMADIAG}}]
    return sortie
