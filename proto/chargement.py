"""Chargement des fichiers bruts dans l'entrepôt DuckDB et vérification des contrats.

La vérification confronte chaque contrat au fichier réel : dimensions et modalités des jeux Melodi,
colonnes des fichiers tabulaires, unicité des valeurs par commune. Son résultat est consigné dans la
table `verif` et dans `donnees/verification.yaml` ; un indicateur dont une mesure n'est pas vérifiée
n'est pas calculé (état « pas encore disponible », raison affichée).
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import struct
import zipfile
from pathlib import Path

import duckdb
import yaml
from openpyxl import load_workbook

from .acquisition import charger_contrats
from .cartographie import charger_contours
from .config import CONFIG
from .entrepot import q
from .fichiers import chemin_sql, ecrire_texte, lire_texte

COLONNES_TECHNIQUES = {"GEO", "GEO_OBJECT", "TIME_PERIOD", "OBS_VALUE", "OBS_STATUS", "OBS_STATUS_FR",
                       "CONF_STATUS", "UNIT_MEASURE", "UNIT_MULT", "DECIMALS", "FREQ", "CODE_2026", "FICHIER"}


def table_brute(source_id: str) -> str:
    return f"brut_{source_id}"


def existe(con: duckdb.DuckDBPyConnection, table: str) -> bool:
    return con.execute(
        "SELECT count(*) FROM information_schema.tables WHERE table_name = ?", [table]
    ).fetchone()[0] == 1


def colonnes(con: duckdb.DuckDBPyConnection, table: str) -> list[str]:
    return [r[0] for r in con.execute(f"DESCRIBE {table}").fetchall()]


def charger_csv(con: duckdb.DuckDBPyConnection, table: str, chemins: list[Path], seulement: dict | None = None,
                options: dict | None = None, garder: list[str] | None = None) -> int:
    """`seulement` : modalités à garder, déclarées au contrat, pour ne pas charger des croisements jamais lus.
    `options` : options de lecture déclarées au contrat (séparateur, lecture tolérante d'un fichier irrégulier)."""
    liste = ", ".join(chemin_sql(p) for p in chemins)
    ou = " AND ".join(condition(k, v) for k, v in (seulement or {}).items()) or "TRUE"
    extra = "".join(f", {k} = {repr(v) if isinstance(v, str) else str(v).lower()}" for k, v in (options or {}).items())
    # `garder` : colonnes utiles d'un fichier très large (consommations d'énergie), pour alléger l'entrepôt.
    choix = ", ".join(f'"{c}"' for c in garder) if garder else "*"
    con.execute(f"DROP TABLE IF EXISTS {table}")
    con.execute(
        f"CREATE TABLE {table} AS SELECT {choix} FROM read_csv([{liste}], all_varchar = true, "
        f"union_by_name = true, filename = 'fichier', sample_size = -1, ignore_errors = false{extra}) WHERE {ou}"
    )
    return con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]


def extraire_melodi(archive: Path) -> Path:
    with zipfile.ZipFile(archive) as z:
        noms = [n for n in z.namelist() if n.endswith("_data.csv")]
        if len(noms) != 1:
            raise ValueError(f"{archive.name} : {len(noms)} fichier(s) *_data.csv (un seul attendu)")
        z.extractall(archive.parent)
        return archive.parent / noms[0]


def dbf_vers_csv(chemin: Path) -> Path:
    """Table attributaire d'une couche (fichier .dbf) copiée en CSV UTF-8, sans géométrie, à côté du fichier brut."""
    cpg = chemin.with_suffix(".cpg")
    encodage = lire_texte(cpg).strip() if cpg.exists() else "latin-1"
    cible = chemin.parent / "csv" / (chemin.stem + ".csv")
    cible.parent.mkdir(exist_ok=True)
    with open(chemin, "rb") as f:
        tete = f.read(32)
        nombre, longueur_tete = struct.unpack("<I", tete[4:8])[0], struct.unpack("<H", tete[8:10])[0]
        champs = []
        while (b := f.read(32))[0] != 0x0D:
            champs.append((b[:11].split(b"\0")[0].decode(encodage), b[16]))
        f.seek(longueur_tete)
        taille = sum(t for _, t in champs) + 1
        with open(cible, "w", encoding="utf-8", newline="") as s:
            w = csv.writer(s, delimiter=";")
            w.writerow([n for n, _ in champs])
            for _ in range(nombre):
                r = f.read(taille)
                if not r or r[:1] == b"*":  # enregistrement supprimé
                    continue
                pos, ligne = 1, []
                for _, t in champs:
                    ligne.append(r[pos:pos + t].decode(encodage, errors="replace").strip())
                    pos += t
                w.writerow(ligne)
    return cible


def _lignes_tableur(chemin: Path, feuille: str | None) -> list[list]:
    """Lignes d'une feuille de classeur, .xls (xlrd) ou .xlsx (openpyxl). Un .xlsx dont la feuille de styles est
    invalide (aires d'attraction des villes de l'INSEE) est relu sans elle : les valeurs n'en dépendent pas."""
    if chemin.suffix.lower() == ".xls":
        import xlrd  # seulement pour les sources livrées en .xls

        wb = xlrd.open_workbook(chemin)
        f = wb.sheet_by_name(feuille) if feuille else wb.sheet_by_index(0)
        return [f.row_values(i) for i in range(f.nrows)]

    try:
        wb = load_workbook(chemin, read_only=True, data_only=True)
    except ValueError:
        sans_styles = chemin.parent / "csv" / (chemin.stem + "_sans_styles.xlsx")
        sans_styles.parent.mkdir(exist_ok=True)
        with zipfile.ZipFile(chemin) as src, zipfile.ZipFile(sans_styles, "w") as dst:
            for i in src.infolist():
                if i.filename != "xl/styles.xml":
                    dst.writestr(i, src.read(i.filename))
        wb = load_workbook(sans_styles, read_only=True, data_only=True)
    ws = wb[feuille] if feuille else wb.worksheets[0]
    ws.reset_dimensions()  # dimensions parfois fausses dans le fichier : toutes les colonnes sont relues
    lignes = [list(r) for r in ws.iter_rows(values_only=True)]
    wb.close()
    return lignes


def code_assemble(departement: str, commune: str) -> str:
    """Code officiel à partir du département et du numéro de commune : « 210 » et « 425 » (IRCOM), ou « 21 » et
    « 3 » (ministère de l'Intérieur) ; un code d'outre-mer du ministère (« ZA ») n'est pas un code officiel."""
    d, c = departement.strip(), commune.strip()
    if not c.isdigit():
        return ""
    d = d[:2] if len(d) == 3 else d.zfill(2)
    return d + c.zfill(3) if re.fullmatch(r"\d\d|2[AB]", d) or (d == "97" and len(c) == 3) else ""


def tableur_vers_csv(chemin: Path, regle: dict) -> Path:
    """Tableau d'un classeur (.xls ou .xlsx) copié en CSV UTF-8, à côté du fichier brut.

    `regle` : `feuille` (la première par défaut) ; `apres`, texte d'une cellule de la ligne d'en-tête ; les données
    commencent `lignes_entete` lignes plus bas (1 par défaut) ; `colonnes`, noms donnés aux colonnes (sinon ceux de
    l'en-tête) ; `code`, colonnes département et commune dont l'assemblage donne le code officiel."""
    lignes = _lignes_tableur(chemin, regle.get("feuille"))
    debut = next(i for i, r in enumerate(lignes) if regle["apres"] in [str(v).strip() for v in r if v is not None])
    noms = regle.get("colonnes") or [str(v).strip() for v in lignes[debut] if v is not None]
    code = regle.get("code")
    cible = chemin.parent / "csv" / (chemin.stem + ".csv")
    cible.parent.mkdir(exist_ok=True)

    def texte(v) -> str:
        if v is None:
            return ""
        return str(int(v)) if isinstance(v, float) and v.is_integer() else str(v).strip()

    with open(cible, "w", encoding="utf-8", newline="") as s:
        w = csv.writer(s, delimiter=";", lineterminator="\n")
        w.writerow(noms + (["code_commune"] if code else []))
        for r in lignes[debut + regle.get("lignes_entete", 1):]:
            ligne = [texte(v) for v in r][: len(noms)]
            if not any(ligne):
                continue
            ligne += [""] * (len(noms) - len(ligne))
            if code:
                ligne.append(code_assemble(ligne[noms.index(code["departement"])], ligne[noms.index(code["commune"])]))
            w.writerow(ligne)
    return cible


def transcoder(chemin: Path, encodage: str) -> Path:
    """Copie en UTF-8 un fichier d'un autre encodage (dossier `utf8/`), le fichier brut restant intact."""
    cible = chemin.parent / "utf8" / chemin.name
    cible.parent.mkdir(exist_ok=True)
    with open(chemin, encoding=encodage, newline="") as e, open(cible, "w", encoding="utf-8", newline="") as s:
        shutil.copyfileobj(e, s)
    return cible


def lire_tableur(chemin: Path, motifs: dict[str, list[str]],
                 feuille: str | None = None) -> tuple[dict[str, int], list[tuple]]:
    """Trouve, dans un classeur, la feuille et la ligne d'en-tête qui contiennent toutes les colonnes
    attendues (par motif), et renvoie les colonnes résolues et les lignes de données. Si le contrat nomme
    une feuille, seule celle-ci est lue : un classeur peut porter plusieurs millésimes de mêmes colonnes."""
    wb = load_workbook(chemin, read_only=True, data_only=True)
    essais = []
    for ws in wb.worksheets:
        if feuille and ws.title != feuille:
            continue
        lignes = list(ws.iter_rows(values_only=True))
        for i, ligne in enumerate(lignes[:40]):
            entete = [str(x).strip() if x is not None else "" for x in ligne]
            resolu = {}
            for cle, liste in motifs.items():
                for motif in liste:
                    trouve = [j for j, h in enumerate(entete) if h and re.search(motif, h)]
                    if trouve:
                        resolu[cle] = trouve[-1] if cle == "valeur_derniere" else trouve[0]
                        break
            if len(resolu) == len(motifs):
                return ({k: v for k, v in resolu.items()} | {"_entete": entete, "_feuille": ws.title},
                        lignes[i + 1:])
            essais.append(f"{ws.title}!{i + 1}: {entete[:8]}")
    raise ValueError(f"{chemin.name} : aucune ligne d'en-tête ne contient {list(motifs)}. Premières lignes : "
                     + " | ".join(essais[:5]))


def charger_tableur(con: duckdb.DuckDBPyConnection, table: str, chemin: Path, motifs: dict[str, list[str]],
                    feuille: str | None = None) -> dict:
    resolu, lignes = lire_tableur(chemin, motifs, feuille)
    entete = resolu.pop("_entete")
    feuille = resolu.pop("_feuille")
    tmp = chemin.with_suffix(".csv")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        noms = [h or f"col{j}" for j, h in enumerate(entete)]
        w.writerow(noms)
        for ligne in lignes:
            if ligne and any(x is not None for x in ligne):
                w.writerow(["" if x is None else x for x in ligne])
    charger_csv(con, table, [tmp])
    return {"feuille": feuille, "colonnes": {k: entete[v] for k, v in resolu.items()}}


def charger_sources(con: duckdb.DuckDBPyConnection, contrats: dict | None = None) -> dict:
    contrats = contrats or charger_contrats()
    rapport = {}
    for c in contrats["sources"]:
        sid = c["id"]
        dossier = CONFIG.brutes / sid
        mode = c["acquisition"]["mode"]
        if sid == "S001" or not dossier.exists():
            continue
        try:
            if sid == "S002":
                rapport[sid] = {"lignes": charger_contours(con, next(dossier.glob("*.geojson*")))}
            elif sid == "S330":
                from .cartographie import charger_contours_iris

                rapport[sid] = {"lignes": charger_contours_iris(con, next(dossier.glob("*.json")))}
            elif mode == "melodi":
                archive = dossier / f"{c['acquisition']['jeu']}_CSV_FR.zip"  # le jeu du contrat, pas un ancien
                if not archive.exists():
                    continue
                donnees = extraire_melodi(archive)
                rapport[sid] = {"lignes": charger_csv(con, table_brute(sid), [donnees],
                                                      c["acquisition"].get("charger_seulement"))}
            elif sid in ("S015", "S096") and not list(dossier.glob("*.xlsx")):
                continue
            elif sid == "S015":
                lec = c["lecture"]
                motifs = {"code": lec["colonne_code"]["motifs"], "niveau7": lec["colonne_niveau7"]["motifs"]}
                info = charger_tableur(con, table_brute(sid), next(dossier.glob("*.xlsx")), motifs)
                rapport[sid] = info
                ecrire_texte(dossier / "resolution.json", json.dumps(info, ensure_ascii=False))
            elif sid == "S096":
                lec = c["lecture"]
                motifs = {"code": lec["colonne_code"]["motifs"], "valeur_derniere": lec["colonne_valeur"]["motifs"]}
                info = charger_tableur(con, table_brute(sid), next(dossier.glob("*.xlsx")), motifs, lec.get("feuille"))
                rapport[sid] = info
                ecrire_texte(dossier / "resolution.json", json.dumps(info, ensure_ascii=False))
            else:
                lecture = c.get("lecture") or {}
                if lecture.get("membre"):  # archive à plusieurs tables : seule celle du contrat est extraite
                    motif = re.compile(lecture["membre"])
                    fichiers = []
                    for archive in sorted(dossier.glob("*.zip")):
                        with zipfile.ZipFile(archive) as z:
                            for nom in z.namelist():
                                if motif.search(Path(nom).name):
                                    z.extract(nom, dossier / "extrait")
                                    fichiers.append(dossier / "extrait" / nom)
                else:
                    classeurs = [*dossier.glob("*.xls"), *dossier.glob("*.xlsx")] if lecture.get("tableur") else []
                    fichiers = sorted(p for p in [*dossier.glob("*.csv"), *dossier.glob("*.csv.gz"), *classeurs]
                                      if not p.name.startswith("resolution"))
                if lecture.get("encodage"):
                    fichiers = [transcoder(p, lecture["encodage"]) for p in fichiers]
                fichiers = [dbf_vers_csv(p) if p.suffix.lower() == ".dbf" else p for p in fichiers]
                fichiers = [tableur_vers_csv(p, lecture["tableur"]) if p.suffix.lower() in (".xls", ".xlsx") and
                            lecture.get("tableur") else p for p in fichiers]
                if fichiers:
                    rapport[sid] = {"lignes": charger_csv(con, table_brute(sid), fichiers, None, lecture.get("options"),
                                                          lecture.get("garder"))}
        except Exception as e:  # le rapport dit quelle source a échoué, la chaîne continue sans elle
            rapport[sid] = {"erreur": str(e)}
    return rapport


# --------------------------------------------------------------------------- vérification


def _colonne(cols: list[str], nom: str) -> str | None:
    for c in cols:
        if c.upper() == nom.upper():
            return c
    return None


def condition(colonne: str, modalite) -> str:
    """Filtre sur une modalité, ou sur une liste de modalités dont les valeurs s'additionnent."""
    if isinstance(modalite, list):
        return f"{q(colonne)} IN ({', '.join(repr(str(m)) for m in modalite)})"
    return f"{q(colonne)} = '{modalite}'"


def verifier_mesure_melodi(con, table: str, filtres: dict) -> tuple[str, str]:
    cols = colonnes(con, table)
    geo_obj = _colonne(cols, "GEO_OBJECT")
    if not _colonne(cols, "GEO") or not _colonne(cols, "OBS_VALUE"):
        return "absent", f"colonnes GEO ou OBS_VALUE absentes ; colonnes : {cols}"
    conditions = [f"{q(geo_obj)} = 'COM'"] if geo_obj else []
    for dim, mod in filtres.items():
        col = _colonne(cols, dim)
        if col is None:
            dims = [c for c in cols if c.upper() not in COLONNES_TECHNIQUES]
            return "absent", f"dimension {dim} absente ; dimensions présentes : {dims}"
        presentes = sorted(r[0] for r in con.execute(
            f"SELECT DISTINCT {q(col)} FROM {table} WHERE {q(col)} IS NOT NULL").fetchall())
        for m in mod if isinstance(mod, list) else [mod]:
            if str(m) not in presentes:
                return "absent", f"modalité {dim}={m} absente ; modalités présentes : {presentes[:60]}"
        conditions.append(condition(col, mod))
    where = " AND ".join(conditions) or "TRUE"
    tp = _colonne(cols, "TIME_PERIOD")
    additionnees = [q(_colonne(cols, d)) for d, m in filtres.items() if isinstance(m, list)]
    cle = ", ".join(["GEO"] + ([q(tp)] if tp else []) + additionnees)
    doublons = con.execute(
        f"SELECT count(*) FROM (SELECT {cle}, count(*) n FROM {table} WHERE {where} GROUP BY ALL HAVING n > 1)"
    ).fetchone()[0]
    if doublons:
        autres = [c for c in cols if c.upper() not in COLONNES_TECHNIQUES and c.upper() not in
                  {d.upper() for d in filtres}]
        multiples = []
        for c in autres:
            vals = [r[0] for r in con.execute(
                f"SELECT DISTINCT {q(c)} FROM {table} WHERE {where} ORDER BY 1 LIMIT 12").fetchall()]
            if len(vals) > 1:
                multiples.append(f"{c} ∈ {vals}")
        return "ambigu", f"{doublons} communes ont plusieurs valeurs ; préciser aussi : {multiples}"
    n = con.execute(f"SELECT count(DISTINCT GEO) FROM {table} WHERE {where}").fetchone()[0]
    return "ok", f"{n} communes"


# Comptes propres des groupements à fiscalité propre et des départements (OFGL) : champ qui porte le code du budget.
COMPTES_PROPRES = {"S369": ("siren_epci", "groupement"), "S370": ("departement", "département")}


def verifier_comptes_propres(con, c: dict, table: str, cols: list[str]) -> list[dict]:
    """Chaque agrégat du contrat est présent, avec une seule valeur par budget, exercice et agrégat sous les filtres
    du contrat (budget principal) ; sinon la vue additionnerait deux budgets sans le dire."""
    sid = c["id"]
    champs = json.loads(lire_texte(CONFIG.brutes / sid / "champs.json"))
    cle_code, nom = COMPTES_PROPRES[sid]
    code, ex, agr = (_colonne(cols, champs[k]) for k in (cle_code, "exercice", "agregat"))
    filtre = filtre_ofgl(c, cols)
    presents = [r[0] for r in con.execute(f"SELECT DISTINCT {q(agr)} FROM {table}").fetchall()]
    sortie = []
    for cle, a in c["agregats"].items():
        if a["libelle"] not in presents:
            sortie.append({"source": sid, "cle": cle, "statut": "absent", "resolu": champs,
                           "detail": f"libellé absent ; présents : {presents}"})
            continue
        codes, doublons = con.execute(
            f"SELECT count(DISTINCT {q(code)}), count(*) - count(DISTINCT ({q(code)}, {q(ex)})) FROM {table} "
            f"WHERE {q(agr)} = ? AND {filtre}", [a["libelle"]]).fetchone()
        statut = "ambigu" if doublons else "ok"
        detail = (f"{doublons} valeurs multiples par budget et exercice" if doublons
                  else f"présent, {codes} {nom}{'s' if codes > 1 else ''}")
        sortie.append({"source": sid, "cle": cle, "statut": statut, "resolu": champs, "detail": detail})
    return sortie


def filtre_ofgl(contrat_ofgl: dict, cols: list[str]) -> str:
    """Condition SQL des filtres de l'export OFGL (une commune a un budget principal et des budgets annexes)."""
    filtres = contrat_ofgl["acquisition"].get("filtres") or {}
    return " AND ".join(condition(_colonne(cols, k), v) for k, v in filtres.items()) or "TRUE"


def resoudre_colonnes(cols: list[str], regle: dict) -> list[str]:
    if "nom" in regle:
        c = _colonne(cols, regle["nom"])
        return [c] if c else []
    trouvees = []
    for motif in regle["motifs"]:
        trouvees = [c for c in cols if re.search(motif, c)]
        if trouvees:
            break
    return trouvees


def verifier(con: duckdb.DuckDBPyConnection, contrats: dict | None = None) -> list[dict]:
    """Vérifie les colonnes des sources chargées. Sans contrats : toutes les sources, table et fichier refaits. Avec
    quelques contrats (source ajoutée en cours de route) : seules leurs lignes sont remplacées, les autres restent."""
    partiel = contrats is not None
    contrats = contrats or charger_contrats()
    resultats = []
    for c in contrats["sources"]:
        sid = c["id"]
        table = table_brute(sid)
        if sid == "S001":
            ok = existe(con, "ref_communes")
            resultats.append({"source": sid, "cle": "referentiel", "statut": "ok" if ok else "absent",
                              "detail": "référentiel chargé" if ok else "lancer proto charger"})
            continue
        if sid == "S002" and existe(con, table):
            attendues = con.execute("SELECT count(*) FROM ref_communes WHERE departement = ?",
                                    [CONFIG.departement_pilote]).fetchone()[0]
            trouvees = con.execute(f"SELECT count(*) FROM {table} t JOIN ref_communes r ON r.code = t.code").fetchone()[0]
            resultats.append({"source": sid, "cle": "contours", "statut": "ok" if trouvees == attendues else "absent",
                              "detail": f"{trouvees} contours pour {attendues} communes"})
            continue
        if str((c.get("acquisition") or {}).get("fichier", "")).endswith(".png"):  # image d'un calque, sans table
            from .calques import verifier_image  # import tardif : le module des calques lit l'entrepôt par celui-ci

            statut, detail = verifier_image(sid, CONFIG.brutes / sid / c["acquisition"]["fichier"])
            resultats.append({"source": sid, "cle": "image", "statut": statut, "detail": detail})
            continue
        if (c.get("acquisition") or {}).get("mode") == "plan":  # couches du plan en lignes JSON, sans table
            from .plan import verifier_plan

            statut, detail = verifier_plan(c)
            resultats.append({"source": sid, "cle": "plan", "statut": statut, "detail": detail})
            continue
        if not existe(con, table):
            resultats.append({"source": sid, "cle": "*", "statut": "absent",
                              "detail": "fichier non acquis ou non chargé"})
            continue
        cols = colonnes(con, table)
        for cle, m in (c.get("mesures") or {}).items():
            statut, detail = verifier_mesure_melodi(con, table, m["filtres"])
            resultats.append({"source": sid, "cle": cle, "statut": statut, "detail": detail,
                              "filtres": m["filtres"]})
        for cle, regle in (c.get("colonnes") or {}).items():
            trouvees = resoudre_colonnes(cols, regle)
            multi = cle in ("flux_annuels",)
            statut = "ok" if (trouvees and (multi or len(trouvees) == 1)) else ("ambigu" if trouvees else "absent")
            resultats.append({"source": sid, "cle": cle, "statut": statut, "resolu": trouvees,
                              "detail": f"colonnes : {trouvees}" if trouvees else f"aucune parmi {cols[:40]}"})
        if sid in ("S015", "S096"):
            info = json.loads(lire_texte(CONFIG.brutes / sid / "resolution.json"))
            resultats.append({"source": sid, "cle": "lecture", "statut": "ok",
                              "resolu": info["colonnes"] | {"feuille": info["feuille"]},
                              "detail": f"feuille {info['feuille']} : {info['colonnes']}"})
        if sid == "S151":
            champs = json.loads(lire_texte(CONFIG.brutes / sid / "champs.json"))
            col_agr = _colonne(cols, champs["agregat"])
            presents = [r[0] for r in con.execute(f"SELECT DISTINCT {q(col_agr)} FROM {table}").fetchall()]
            col_code, col_ex = _colonne(cols, champs["code_commune"]), _colonne(cols, champs["exercice"])
            filtre = filtre_ofgl(c, cols)
            codes = con.execute(f"SELECT count(DISTINCT {q(col_code)}) FROM {table}").fetchone()[0]
            # Seul le dernier exercice est lu ; avant une fusion, une commune actuelle porte plusieurs budgets.
            dernier = con.execute(f"SELECT max({q(col_ex)}) FROM {table}").fetchone()[0]
            doublons = con.execute(
                f"SELECT count(*) FROM (SELECT 1 FROM {table} WHERE {filtre} AND {q(col_ex)} = '{dernier}' "
                f"GROUP BY {q(col_code)}, {q(col_agr)} HAVING count(*) > 1)").fetchone()[0]
            for cle, a in c["agregats"].items():
                if a["libelle"] not in presents:
                    statut, detail = "absent", f"libellé absent ; présents : {presents}"
                elif codes < 1000:  # une colonne de région ou de département passerait sinon pour le code commune
                    statut, detail = "ambigu", f"colonne {col_code} : {codes} codes seulement, ce n'est pas un code commune"
                elif doublons:
                    statut, detail = "ambigu", f"{doublons} valeurs multiples par commune, exercice et agrégat"
                else:
                    statut, detail = "ok", f"présent, {codes} communes"
                resultats.append({"source": sid, "cle": cle, "statut": statut, "resolu": champs, "detail": detail})
        if sid in COMPTES_PROPRES and (CONFIG.brutes / sid / "champs.json").exists():
            resultats.extend(verifier_comptes_propres(con, c, table, cols))
    ids = [c["id"] for c in contrats["sources"]]
    if not partiel:
        con.execute("DROP TABLE IF EXISTS verif")
    con.execute("CREATE TABLE IF NOT EXISTS verif (source VARCHAR, cle VARCHAR, statut VARCHAR, resolu VARCHAR, "
                "detail VARCHAR)")
    if ids:
        con.execute(f"DELETE FROM verif WHERE source IN ({', '.join('?' * len(ids))})", ids)
    if resultats:
        con.executemany("INSERT INTO verif VALUES (?,?,?,?,?)",
                        [(r["source"], r["cle"], r["statut"], json.dumps(r.get("resolu"), ensure_ascii=False),
                          r["detail"]) for r in resultats])
    fichier = CONFIG.donnees / "verification.yaml"
    a_ecrire = resultats
    if partiel and fichier.exists():  # les autres sources gardent leur vérification, dans l'ordre des contrats
        ordre = {c["id"]: i for i, c in enumerate(charger_contrats()["sources"])}
        anciens = [r for r in yaml.safe_load(lire_texte(fichier)) or [] if r["source"] not in ids]
        a_ecrire = sorted(anciens + resultats, key=lambda r: (ordre.get(r["source"], len(ordre)), r["source"]))
    CONFIG.donnees.mkdir(parents=True, exist_ok=True)
    ecrire_texte(fichier, yaml.safe_dump(a_ecrire, allow_unicode=True, sort_keys=False, width=140))
    return resultats
