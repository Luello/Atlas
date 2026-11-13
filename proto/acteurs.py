"""Thème « Acteurs et gouvernance » : qui décide sur le territoire, et avec quels dispositifs de l'État.

Noms, fonctions et dates de début, tels que le Répertoire national des élus les publie (décision de T du 11 novembre) :
ni âge, ni profession, ni nuance politique ne sont chargés. Un territoire pour lequel le répertoire ne renseigne pas
une fonction le dit en clair plutôt que de laisser un vide.
"""

from __future__ import annotations

import re

from .formats import formater

ORDINAL = re.compile(r"^(\d+)")


def _rang(fonction: str) -> tuple[int, str]:
    """Maire et président d'abord, puis les adjoints et vice-présidents dans leur ordre (« 2ème », « 10eme »)."""
    f = fonction.strip()
    if f.lower().startswith(("maire", "président")):
        return (0, f)
    m = ORDINAL.match(f)
    return (int(m.group(1)) if m else 99, f)


def _date(iso: str | None) -> str:
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}" if iso and len(iso) >= 10 else ""


def _personne(prenom: str, nom: str) -> str:
    return f"{(prenom or '').strip()} {(nom or '').strip()}".strip()


def _communes(n: int) -> str:
    return f"{formater(n)} commune{'s' if n > 1 else ''}"


def _fait(libelle: str, valeur: str) -> dict:
    return {"libelle": libelle, "valeur_texte": valeur}


def _vue(ident: str, titre: str, source: str, lignes: list[dict], lecture: str | None = None,
         notes: list[str] | None = None, periode: str | None = None) -> dict:
    return {"id": ident, "type": "faits", "titre": titre, "source": source, "periode": periode, "notes": notes or [],
            "lecture": lecture, "lignes": lignes}


def _a(con, table: str) -> bool:
    return bool(con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name = ?",
                            [table]).fetchone()[0])


def _cle_commune(code: str) -> str:
    from .indicateurs import commune_des_arrondissements

    return commune_des_arrondissements(str(code).strip().zfill(5))


def _fonctions(con, table: str, cle: str, colonne_fonction: str, colonne_date: str) -> dict[str, list[tuple]]:
    """{clé: [(rang, fonction, personne, depuis)]} pour les élus qui ont une fonction."""
    sortie: dict[str, list[tuple]] = {}
    for k, nom, prenom, fonction, depuis in con.execute(
        f'SELECT "{cle}", "Nom de l\'élu", "Prénom de l\'élu", "{colonne_fonction}", "{colonne_date}" FROM {table} '
        f'WHERE coalesce("{colonne_fonction}", \'\') <> \'\''
    ).fetchall():
        sortie.setdefault(str(k).strip(), []).append((_rang(fonction), fonction.strip(), _personne(prenom, nom), depuis))
    for v in sortie.values():
        v.sort()
    return sortie


def _rattachements(con, p) -> tuple[dict[str, set], dict[str, set], dict[str, str]]:
    """Cantons et circonscriptions de chaque commune de 2026 (une grande ville en a plusieurs), et libellés des cantons."""
    cantons: dict[str, set] = {}
    circos: dict[str, set] = {}
    libelles: dict[str, str] = {}
    if not _a(con, "brut_S307"):
        return cantons, circos, libelles
    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
    for code, dep, circo, canton, lib in con.execute(
        'SELECT code_commune, "CODE DPT", "CODE CIRC LEGISLATIVE", "CODE CANTON", "NOM CANTON" FROM brut_S307 '
        "WHERE code_commune IS NOT NULL AND code_commune <> ''"
    ).fetchall():
        c = passage.get(code, code)
        d = str(dep).zfill(2)
        if canton:
            k = d + str(canton).zfill(2)
            cantons.setdefault(c, set()).add(k)
            libelles[k] = lib
        if circo:
            circos.setdefault(c, set()).add(d + str(circo).zfill(2))
    return cantons, circos, libelles


def _numero(circo: str) -> str:
    n = int(circo[-2:])
    return "1re" if n == 1 else f"{n}e"


def vues_acteurs(con, p) -> dict:
    sortie: dict = {}
    dep = p.departement.code
    a_cm, a_epci, a_cd = _a(con, "brut_S301"), _a(con, "brut_S302"), _a(con, "brut_S303")
    municipaux = _fonctions(con, "brut_S301", "Code de la commune", "Libellé de la fonction",
                            "Date de début de la fonction") if a_cm else {}
    municipaux = {_cle_commune(k): v for k, v in municipaux.items()}
    communautaires = _fonctions(con, "brut_S302", "N° SIREN", "Libellé de la fonction",
                                "Date de début de la fonction") if a_epci else {}
    conseillers: dict[str, list[str]] = {}
    president_cd = None
    if a_cd:
        for canton, nom, prenom, fonction in con.execute(
            'SELECT "Code du canton", "Nom de l\'élu", "Prénom de l\'élu", "Libellé de la fonction" FROM brut_S303 '
            'WHERE "Code du département" = ? ORDER BY 1, 2', [dep]
        ).fetchall():
            conseillers.setdefault(str(canton), []).append(_personne(prenom, nom))
            if fonction and fonction.startswith("Président"):
                president_cd = _personne(prenom, nom)
    deputes: dict[str, list[str]] = {}
    if _a(con, "brut_S304"):
        for circo, nom, prenom in con.execute(
            'SELECT "Code de la circonscription législative", "Nom de l\'élu", "Prénom de l\'élu" FROM brut_S304 '
            'WHERE "Code du département" = ? ORDER BY 1', [dep]
        ).fetchall():
            deputes.setdefault(str(circo), []).append(_personne(prenom, nom))
    senateurs = [_personne(pr, n) for n, pr in con.execute(
        'SELECT "Nom de l\'élu", "Prénom de l\'élu" FROM brut_S305 WHERE "Code du département" = ? ORDER BY 1', [dep]
    ).fetchall()] if _a(con, "brut_S305") else []
    cantons, circos, libelles = _rattachements(con, p)
    epci_de = dict(con.execute("SELECT code, epci FROM ref_communes").fetchall())
    noms_epci = {e.code: e.nom for e in p.epci}

    def executif_epci(siren: str) -> dict:
        fonctions = communautaires.get(siren, [])
        titre = f"Exécutif de l'intercommunalité : {noms_epci.get(siren, siren)}"
        if not fonctions:
            return _vue("executif_intercommunal", titre, "S302", [],
                        "Le Répertoire national des élus ne renseigne pas les fonctions de cette intercommunalité à la "
                        "date de son extraction : président et vice-présidents n'y figurent pas.")
        return _vue("executif_intercommunal", titre, "S302",
                    [_fait(f, f"{qui}, depuis le {_date(depuis)}" if depuis else qui) for _, f, qui, depuis in fonctions])

    def elus_du_departement(cantons_t: set, circos_t: set, tout: bool) -> list[dict]:
        vues = []
        lignes = [_fait(f"Canton de {libelles.get(k, k)}", ", ".join(conseillers.get(k, [])) or "non renseigné")
                  for k in sorted(cantons_t)]
        if tout and president_cd:
            lignes.insert(0, _fait("Président du conseil départemental", president_cd))
        if lignes:
            vues.append(_vue("conseillers_departementaux", "Conseillers départementaux", "S303",
                             lignes if not tout else lignes[:1],
                             f"{len(cantons_t)} cantons, deux conseillers par canton." if tout else None))
        par = [_fait(f"Député, {_numero(c)} circonscription", ", ".join(deputes.get(c, [])) or "non renseigné")
               for c in sorted(circos_t)]
        if senateurs:
            par.append(_fait("Sénateurs du département", ", ".join(senateurs)))
        if par:
            vues.append(_vue("parlementaires", "Parlementaires", "S304", par,
                             notes=["Une commune partagée entre plusieurs cantons ou circonscriptions les a toutes."]
                             if len(circos_t) > 1 and not tout else []))
        return vues

    for t in p.tous:
        vues = []
        membres = p.communes_de(t)
        if t.type == "commune":
            fonctions = municipaux.get(t.code, [])
            vues.append(_vue("executif_communal", "Exécutif municipal", "S301",
                             [_fait(f, f"{qui}, depuis le {_date(depuis)}" if depuis else qui)
                              for _, f, qui, depuis in fonctions],
                             None if fonctions else "Le Répertoire national des élus ne renseigne ni maire ni adjoint "
                             "pour cette commune à la date de son extraction."))
            if epci_de.get(t.code):
                vues.append(executif_epci(epci_de[t.code]))
            vues += elus_du_departement(cantons.get(t.code, set()), circos.get(t.code, set()), False)
        elif t.type == "epci":
            vues.append(executif_epci(t.code))
            vues += elus_du_departement(set().union(*(cantons.get(c, set()) for c in membres)),
                                        set().union(*(circos.get(c, set()) for c in membres)), False)
        else:
            vues += elus_du_departement(set().union(*cantons.values()) & {k for k in conseillers},
                                        {c for c in deputes}, True)
        vues += _dispositifs(con, t, membres)
        if vues:
            sortie[t.cle] = vues
    return sortie


def _dispositifs(con, t, membres: list[str]) -> list[dict]:
    """Programmes de l'ANCT et France services : dates de signature pour une commune, nombre de communes au-delà."""
    lignes: list[dict] = []
    commune = t.type == "commune"
    for table, libelle in (("brut_S309", "Petites villes de demain"),
                           ("brut_S310", "Action cœur de ville")):
        if not _a(con, table):
            continue
        dates = dict(con.execute(f"SELECT insee_com, any_value(date_signature) FROM {table} GROUP BY 1").fetchall())
        presentes = [c for c in membres if c in dates]
        if commune:
            lignes.append(_fait(libelle, f"oui, convention signée le {_date(_iso(dates[t.code]))}"
                                if t.code in dates and _iso(dates[t.code]) else "oui" if t.code in dates else "non"))
        else:
            lignes.append(_fait(libelle, _communes(len(presentes)) if presentes else "aucune commune"))
    if _a(con, "brut_S311"):
        structures = {}
        for code, nom in con.execute("SELECT insee_com, lib_fs FROM brut_S311 ORDER BY 2").fetchall():
            structures.setdefault(code, []).append(nom)
        ici = [n for c in membres for n in structures.get(c, [])]
        if commune:
            lignes.append(_fait("France services", " ; ".join(ici) if ici else "aucune structure dans la commune"))
        else:
            lignes.append(_fait("Structures France services", formater(len(ici)) if ici else "aucune"))
    if not lignes:
        return []
    return [_vue("dispositifs", "Programmes et services de l'État", "S309", lignes,
                 notes=["Programmes de l'Agence nationale de la cohésion des territoires ; une commune peut bénéficier "
                        "d'autres dispositifs que ceux-ci."])]


def _iso(date: str | None) -> str | None:
    """« 18/06/2021 » ou « 2021-06-18 » en date ISO."""
    if not date:
        return None
    d = str(date).strip()
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", d):
        return f"{d[6:10]}-{d[3:5]}-{d[:2]}"
    return d[:10] if re.match(r"\d{4}-\d{2}-\d{2}", d) else None


CATEGORIES_AAV = {
    "11": "Commune-centre du pôle",
    "12": "Autre commune du pôle principal",
    "13": "Commune d'un pôle secondaire",
    "20": "Commune de la couronne",
    "30": "Commune hors attraction des villes",
}


def vues_aire_attraction(con, p) -> dict:
    if not _a(con, "brut_S312"):
        return {}
    d = {r[0]: r[1:] for r in con.execute("SELECT CODGEO, AAV2020, LIBAAV2020, CATEAAV2020 FROM brut_S312").fetchall()}
    sortie: dict = {}
    for t in p.tous:
        membres = p.communes_de(t)
        if t.type == "commune":
            x = d.get(t.code)
            if not x:
                continue
            aire, lib, cat = x
            lignes = [_fait("Position", CATEGORIES_AAV.get(str(cat), str(cat)))]
            if aire != "000":
                lignes.insert(0, _fait("Aire d'attraction", lib))
            sortie[t.cle] = [_vue("aire_attraction", "Aire d'attraction des villes", "S312", lignes,
                                  "Une aire d'attraction réunit un pôle d'emploi et les communes dont au moins 15 % des "
                                  "actifs y travaillent.")]
        else:
            compte: dict[str, int] = {}
            aires: dict[str, int] = {}
            for c in membres:
                if c in d:
                    compte[str(d[c][2])] = compte.get(str(d[c][2]), 0) + 1
                    if d[c][0] != "000":
                        aires[d[c][1]] = aires.get(d[c][1], 0) + 1
            lignes = [_fait(CATEGORIES_AAV.get(k, k), _communes(n)) for k, n in sorted(compte.items())]
            principales = sorted(aires.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
            if principales:
                lignes.append(_fait("Aires les plus représentées",
                                    " ; ".join(f"{a} ({_communes(n)})" for a, n in principales)))
            sortie[t.cle] = [_vue("aire_attraction", "Aires d'attraction des villes", "S312", lignes)]
    return sortie
