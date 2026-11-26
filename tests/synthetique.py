"""Jeux de données SYNTHÉTIQUES pour les tests de la chaîne.

Ils reproduisent la FORME des fichiers des producteurs (format long de Melodi, colonnes de LOVAC,
classeurs de la DREES et de l'INSEE, export de data.ofgl.fr, fichiers DETR et DSIL) avec des valeurs
tirées au hasard, à graine fixe. Ils servent à tester les règles et la reproductibilité ;
ils ne doivent jamais être publiés ni lus comme des données réelles.
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import math
import random
import struct
import zipfile
from pathlib import Path

from openpyxl import Workbook

GRAINE = 20261104


def _melodi(dossier: Path, jeu: str, entetes: list[str], lignes: list[list]) -> None:
    dossier.mkdir(parents=True, exist_ok=True)
    data = dossier / f"{jeu}_2023_data.csv"
    with open(data, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(entetes)
        w.writerows(lignes)
    meta = dossier / f"{jeu}_2023_metadata.csv"
    meta.write_text("COD_VAR;LIB_VAR\nGEO;Géographie\n", encoding="utf-8")
    with zipfile.ZipFile(dossier / f"{jeu}_CSV_FR.zip", "w") as z:
        z.write(data, data.name)
        z.write(meta, meta.name)
    data.unlink()
    meta.unlink()


def _dbf(champs: list[tuple[str, str, int]], lignes: list[tuple]) -> bytes:
    """Table attributaire au format dBase III, comme celle d'une couche cartographique."""
    tete = struct.pack("<BBBBIHH20x", 3, 126, 1, 1, len(lignes), 32 + 32 * len(champs) + 1,
                       1 + sum(t for _, _, t in champs))
    desc = b"".join(struct.pack("<11sc4xB15x", n.encode(), k.encode(), t) for n, k, t in champs)
    corps = b"".join(b" " + b"".join(str(v).encode("utf-8")[:t].rjust(t) if k == "N" else
                                     str(v).encode("utf-8")[:t].ljust(t) for v, (_, k, t) in zip(ligne, champs, strict=True))
                     for ligne in lignes)
    return tete + desc + b"\r" + corps + b"\x1a"


def _xls_ircom(dep: str, membres: list[tuple[str, int]], r: random.Random) -> bytes:
    """Classeur .xls au format de l'IRCOM : bloc départemental, puis une ligne « Total » et des tranches par commune."""

    import xlwt

    wb = xlwt.Workbook()
    sh = wb.add_sheet(dep)
    d3 = f"{dep[:2]}0" if len(dep) == 2 else dep
    sh.write(5, 1, "Dép.")
    sh.write(7, 1, d3)
    sh.write(7, 4, "Total")
    sh.write(19, 1, "Dép.")
    sh.write(19, 2, "Commune")
    sh.write(19, 3, "Libellé de la commune")
    ligne = 21
    for code, pop in membres:
        foyers = max(1, pop // 2)
        imposes = "n.c." if pop < 300 else round(foyers * r.uniform(0.3, 0.6))
        for tranche in ("0 à 10 000", "Total"):
            valeurs = [d3, code[2:], "x", tranche, foyers, round(foyers * r.uniform(20, 40), 3), 1.5, imposes]
            for j, v in enumerate(valeurs):
                sh.write(ligne, j + 1, v)
            ligne += 1
    sh.write(ligne, 1, "* Impôt sur le revenu net avant corrections")
    b = io.BytesIO()
    wb.save(b)
    return b.getvalue()


def generer(brutes: Path, communes: list[tuple[str, int, str]], anciens_codes: list[str],
            noms: dict[str, str] | None = None, epci: dict[str, str] | None = None) -> None:
    """`communes` : (code, population, département) pour toutes les communes de France ; `noms` : nom des communes du
    département pilote (bases du patrimoine, qui nomment la commune au lieu de donner son code) ; `epci` : leur
    intercommunalité (registre des groupements)."""
    noms = noms or {}
    epci = epci or {}
    r = random.Random(GRAINE)
    # Le référentiel donne une population vide pour quelques communes (communes « mortes pour la France ») : 0.
    communes = [(c, p or 0, d) for c, p, d in communes]

    # S024 populations de référence, séries 2017 et 2023, plus totaux départementaux 2023 (contrôle H3).
    lignes = []
    totaux = {}
    for code, pop, dep in communes:
        p2017 = max(1, round(pop / (1 + r.uniform(-0.02, 0.02)) ** 6))
        lignes.append([code, "COM", "2017", "PMUN", p2017, "A"])
        lignes.append([code, "COM", "2023", "PMUN", pop, "A"])
        totaux[dep] = totaux.get(dep, 0) + pop
    lignes += [[dep, "DEP", "2023", "PMUN", t, "A"] for dep, t in totaux.items()]
    series_2017: dict[str, int] = {}
    for ligne, (_, _, dep) in zip(lignes[::2], communes, strict=False):
        series_2017[dep] = series_2017.get(dep, 0) + ligne[4]
    lignes += [[dep, "DEP", "2017", "PMUN", t, "A"] for dep, t in series_2017.items()]
    _melodi(brutes / "S024", "DS_POPULATIONS_HISTORIQUES",
            ["GEO", "GEO_OBJECT", "TIME_PERIOD", "POPREF_MEASURE", "OBS_VALUE", "OBS_STATUS"], lignes)

    # S023 recensement, population par âge (le total du recensement diffère un peu de la population de référence).
    # Le jeu réel donne chaque âge : chaque commune porte ici ses effectifs sur quelques âges, et les autres âges
    # existent sur une seule commune, ce qui suffit pour tester l'addition des modalités.
    lignes = []
    for code, pop, _ in communes:
        tot = max(1, round(pop * r.uniform(0.97, 1.03)))
        p75 = round(tot * r.uniform(0.04, 0.22))
        p65 = round(p75 * r.uniform(1.6, 2.4))
        m20 = round(tot * r.uniform(0.15, 0.3))
        for age, v in (("_T", tot), ("Y75", p75 - p75 // 3), ("Y_GE100", p75 // 3), ("Y65", p65 - p75), ("Y0", m20)):
            lignes.append([code, "COM", "2023", "_T", age, "POP", v])
    lignes += [[communes[0][0], "COM", "2023", "_T", f"Y{a}", "POP", 0]
               for a in range(0, 100) if a not in (0, 65, 75)]
    _melodi(brutes / "S023", "DS_RP_TD_POPULATION_AGESEX_PRINC",
            ["GEO", "GEO_OBJECT", "TIME_PERIOD", "SEX", "AGE", "RP_MEASURE", "OBS_VALUE"], lignes)

    # Emploi : emplois au lieu de travail (S027), actifs (S029), navettes (S026), établissements (S042), créations (S049).
    lt, lr, nav, flo, side = [], [], [], [], []
    for code, pop, _ in communes:
        actifs = max(1, round(pop * r.uniform(0.38, 0.48)))
        ailleurs = round(actifs * r.uniform(0.3, 0.8))
        emplois = max(0, round(actifs * r.uniform(0.2, 1.6)))
        lt.append([code, "COM", "2023", "NBEMP", "1", "Y_GE15", "_T", "_T", "_T", emplois])
        lr.append([code, "COM", "2023", "POP", "1", "Y_GE15", "_T", "_T", actifs])
        nav += [[code, "COM", "2023", "POP", "1", "Y_GE15", "20_30", "_T", ailleurs],
                [code, "COM", "2023", "POP", "1", "Y_GE15", "_T", "_T", actifs],
                [code, "COM", "2023", "POP", "1", "Y_GE15", "_T", "5", round(actifs * r.uniform(0.5, 0.9))]]
        flo += [[code, "COM", "2024", "UNIT_LOC", "_T", "1T9X7", t, round(pop / r.uniform(40, 200)) if t == "E1T4" else 0]
                for t in ("E1T4", "E5T9", "E10T19", "E20T49", "E50T99", "E100T199", "E200T499", "E_GE500")]
        side.append([code, "COM", "2025", "BURE", "_T", "_T", round(pop / r.uniform(80, 300))])
    _melodi(brutes / "S027", "DS_RP_EMPLOI_LT_PRINC", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "RP_MEASURE", "EMPSTA_ENQ", "AGE",
                                                       "SEX", "WKTIME", "EMPFORM", "OBS_VALUE"], lt)
    _melodi(brutes / "S029", "DS_RP_EMPLOI_LR_PRINC", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "RP_MEASURE", "EMPSTA_ENQ", "AGE",
                                                       "SEX", "EDUC", "OBS_VALUE"], lr)
    _melodi(brutes / "S026", "DS_RP_NAVETTES_PRINC", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "RP_MEASURE", "EMPSTA_ENQ", "AGE",
                                                      "WORK_AREA", "TRANS", "OBS_VALUE"], nav)
    _melodi(brutes / "S042", "DS_FLORES_A17", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "FLORES_MEASURE", "ACTIVITY",
                                              "LEGAL_FORM_WITH_PUBLIC", "NUMBER_EMPL", "OBS_VALUE"], flo)
    _melodi(brutes / "S049", "DS_SIDE_CREA_COM",
            ["GEO", "GEO_OBJECT", "TIME_PERIOD", "SIDE_MEASURE", "ACTIVITY", "LEGAL_FORM", "OBS_VALUE"], side)

    # S065 recensement, logements par catégorie (et ménages sans voiture).
    lignes = []
    menages: dict[str, int] = {}
    for code, pop, _ in communes:
        tot = max(1, round(pop * r.uniform(0.45, 0.7)))
        sec = round(tot * r.uniform(0.01, 0.3))
        vac = round(tot * r.uniform(0.03, 0.15))
        for ocs, v in (("_T", tot), ("DW_MAIN", tot - sec - vac), ("DW_SEC_DW_OCC", sec), ("DW_VAC", vac)):
            lignes.append([code, "COM", "2023", "DWELLINGS", ocs, "_T", *["_T"] * 7, v])
        rp = tot - sec - vac
        lignes.append([code, "COM", "2023", "DWELLINGS", "DW_MAIN", "_T", "_T", "C0", *["_T"] * 5,
                       round(rp * r.uniform(0.05, 0.3))])
        menages[code] = rp
    _melodi(brutes / "S065", "DS_RP_LOGEMENT_PRINC",
            ["GEO", "GEO_OBJECT", "TIME_PERIOD", "RP_MEASURE", "OCS", "TDW", "L_STAY", "CARS", "CARPARK", "NOR", "TSH",
             "BUILD_END", "NRG_SRC", "OBS_VALUE"], lignes)

    # S028 naissances et S367 décès, trois années ; S030 personnes seules par âge (pas de total) ; S032 familles ;
    # S111 diplômes.
    nais, seuls, fam, dip = [], [], [], []
    ages = ["Y15T24", "Y25T39", "Y40T54", "Y55T64", "Y65T79", "Y_GE80"]
    for code, pop, _ in communes:
        for annee in ("2022", "2023", "2024"):
            nais.append([code, "COM", annee, "LVB", round(pop * r.uniform(0.005, 0.012))])
        une = round(menages[code] * r.uniform(0.25, 0.45))
        part = [une // 6] * 5 + [une - 5 * (une // 6)]
        seuls += [[code, "COM", "2023", "ONEPERS", "P1", "DW_MAIN", "_T", "_T", a, v]
                  for a, v in zip(ages, part, strict=True)]
        f = max(1, round(pop * r.uniform(0.25, 0.3)))
        mono = round(f * r.uniform(0.08, 0.2))
        sans = round((f - mono) * r.uniform(0.4, 0.6))
        fam += [[code, "COM", "2023", "NBFAM", t, "_T", v] for t, v in
                (("_T", f), ("1", mono), ("12", mono - mono // 5), ("11", mono // 5), ("21", sans),
                 ("22", f - mono - sans))]
        p15 = max(1, round(pop * r.uniform(0.78, 0.85)))
        dip += [[code, "COM", "2023", "POP", "Y_GE15", "_T", "_T", p15],
                [code, "COM", "2023", "POP", "Y_GE15", "_T", "001T100_RP", round(p15 * r.uniform(0.1, 0.3))],
                [code, "COM", "2023", "POP", "Y_GE15", "1", "_T", p15 // 2]]  # par sexe : jamais lu
    _melodi(brutes / "S028", "DS_ETAT_CIVIL_NAIS_COMMUNES", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "EC_MEASURE",
                                                             "OBS_VALUE"], nais)
    # Décès : moins que de naissances, puis autant, puis plus ; aucun décès la deuxième année à Montbard.
    _melodi(brutes / "S367", "DS_ETAT_CIVIL_DECES_COMMUNES", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "EC_MEASURE",
                                                              "OBS_VALUE"],
            [[code, objet, annee, "DTH",
              0 if code == "21425" and annee == "2023" else round(n * {"2022": 0.9, "2023": 1, "2024": 1.2}[annee])]
             for code, objet, annee, _, n in nais])
    # S368 résidence un an avant : deux recensements à six ans d'écart et un plus ancien ; l'âge, pour deux zones seulement.
    migr = []
    for code, pop, _ in communes:
        for annee, facteur in (("2012", 1.4), ("2017", 1.2), ("2023", 1.0)):
            total = max(1, pop - pop // 100)
            z = {k: round(total * x * facteur, 4) for k, x in
                 (("12", 0.03), ("21", 0.04), ("22", 0.01), ("23", 0.012), ("24", 0.0), ("25T32", 0.005))}
            z["20_30"] = round(sum(z[k] for k in ("21", "22", "23", "24", "25T32")), 4)
            z["11"], z["_T"] = round(total - z["12"] - z["20_30"], 4), total
            migr += [[code, "COM", annee, "POP", "Y_GE1", k, v] for k, v in z.items()]
            migr += [[code, "COM", annee, "POP", a, k, round(z[k] * x, 4)] for k in ("12", "20_30")
                     for a, x in (("Y1T14", 0.15), ("Y15T24", 0.3), ("Y25T54", 0.4), ("Y_GE55", 0.15))]
    _melodi(brutes / "S368", "DS_RP_MIGRES_PRINC", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "RP_MEASURE", "AGE",
                                                    "PREV_RES_AREA", "OBS_VALUE"], migr)
    _melodi(brutes / "S030", "DS_RP_MENAGES_PRINC", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "RP_MEASURE", "NOC", "OCS",
                                                     "COUPLE", "CIVIL_STATUS", "AGE", "OBS_VALUE"], seuls)
    _melodi(brutes / "S032", "DS_RP_FAMILLE_COMP", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "RP_MEASURE", "TFN", "NCH",
                                                    "OBS_VALUE"], fam)
    _melodi(brutes / "S111", "DS_RP_DIPLOMES_PRINC", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "RP_MEASURE", "AGE", "SEX",
                                                      "EDUC", "OBS_VALUE"], dip)

    # S116 GASPAR : archive de plusieurs tables, dont les arrêtés de catastrophe naturelle (un arrêté, plusieurs lignes).
    (brutes / "S116").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(brutes / "S116" / "gaspar.zip", "w") as z:
        lignes = ["cod_nat_catnat;cod_commune;lib_commune;num_risque_jo;lib_risque_jo;dat_deb;dat_fin;dat_pub_arrete;"
                  "dat_pub_jo;dat_maj"]
        cat = ["id_gaspar;code_commune;lib_commune;code_risque;lib_risque_jo;date_debut;date_fin;date_signature_arrete;"
               "date_publication_jo;date_maj"]
        for i, (code, pop, _) in enumerate(communes):
            for k in range(r.randint(0, 3) if pop > 50 else 0):
                arrete = f"INTE{i:05d}{k}A"
                for _ in range(2):  # plusieurs périls pour un même arrêté
                    cat.append(f"{arrete};{code};x;1;Inondations et/ou Coulées de Boue;2010-0{k + 1}-01;"
                               f"2010-0{k + 1}-02;201{k}-06-01;201{k}-06-15;2020-01-01")
        z.writestr("catnat_gaspar_2026.csv", "\n".join(cat) + "\n")
        z.writestr("azi_gaspar.csv", "\n".join(lignes) + "\n")  # autre table : jamais lue

    # S075 SRU : cp1252, une ligne irrégulière, « Pas d'inventaire » au lieu d'un taux.
    (brutes / "S075").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S075" / "donnees-sru-data-gouv-2026.csv", "w", newline="", encoding="cp1252") as f:
        f.write("Code_INSEE_commune;Commune;Taux_SRU_au_01_01_2025;Taux_cible_commune;"
                "commune_deficitaire_au_01-01-2025;Commune_carencee_2023_2025;Commune_exemptee_2026_2028\n")
        for code, pop, _ in communes:
            if pop > 3500:
                f.write(f"{code};Égly;{r.uniform(5, 40):.2f}%;25%;Oui;Non;Non\n".replace(".", ","))
        f.write(f"{communes[0][0]};Égly;Pas d'inventaire;;;;\n")

    # S112 délinquance : csv.gz, « ndiff » sous le seuil de diffusion.
    (brutes / "S112").mkdir(parents=True, exist_ok=True)
    with gzip.open(brutes / "S112" / "donnee-comm-data.gouv-2025.csv.gz", "wt", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["CODGEO_2026", "annee", "indicateur", "unite_de_compte", "nombre", "taux_pour_mille",
                    "est_diffuse", "insee_pop"])
        for code, pop, _ in communes:
            for annee in ("2023", "2024"):
                for ind in ("Cambriolages de logement", "Vols de véhicules"):
                    n = round(pop * r.uniform(0, 0.01))
                    diff = "diff" if n >= 5 else "ndiff"
                    w.writerow([code, annee, ind, "Infraction", n if diff == "diff" else "",
                                f"{n / pop * 1000:.2f}".replace(".", ",") if diff == "diff" and pop else "", diff, pop])

    # S025 série historique : populations des deux recensements, naissances et décès cumulés entre eux.
    lignes = []
    for code, pop, _ in communes:
        p17 = max(1, round(pop * r.uniform(0.95, 1.05)))
        lignes += [[code, "COM", "2017", "POP", "_T", p17], [code, "COM", "2023", "POP", "_T", pop],
                   [code, "COM", "2023", "BRTH", "_T", round(pop * r.uniform(0.04, 0.07))],
                   [code, "COM", "2023", "DEATH", "_T", round(pop * r.uniform(0.04, 0.08))],
                   [code, "COM", "2023", "DWELLINGS", "DW_MAIN", round(pop * 0.45)]]  # autre mesure : jamais lue
    _melodi(brutes / "S025", "DS_RP_SERIE_HISTORIQUE", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "RP_MEASURE", "OCS",
                                                        "OBS_VALUE"], lignes)

    # S068 Sitadel : la dernière année n'a pas encore de mises en chantier (colonne vide).
    (brutes / "S068").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S068" / "sitadel_annuel_communes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["ANNEE", "COMM", "LOG_AUT", "LOG_COM"])
        for code, pop, _ in communes:
            for annee in range(2019, 2026):
                com = round(pop / r.uniform(200, 900))
                w.writerow([annee, code, com + 1, "" if annee == 2025 else com])

    # S069 statistiques DVF : communes, départements et sections ; une commune sans vente de maison.
    (brutes / "S069").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S069" / "Statistiques_totales_DVF.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=",")
        w.writerow(["code_geo", "libelle_geo", "code_parent", "echelle_geo", "nb_ventes_whole_appartement",
                    "med_prix_m2_whole_appartement", "nb_ventes_whole_maison", "med_prix_m2_whole_maison"])
        for i, (code, pop, _) in enumerate(communes):
            if code.startswith(("57", "67", "68")):
                continue  # Alsace-Moselle : absente de DVF
            ventes = round(pop / r.uniform(20, 60)) if i else 0
            w.writerow([code, "x", "21", "commune", "", "", ventes or "", round(r.uniform(900, 3500)) if ventes else ""])
        w.writerow(["21", "Côte-d'Or", "nation", "departement", 100, 2500, 200, 2100])

    # S133 ORE : électricité et gaz par secteur ; une ligne agricole secrète (consommation vide) par commune.
    (brutes / "S133").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(brutes / "S133" / "Fichier_zip.zip", "w") as z:
        ore = ["OPERATEUR,FILIERE,annee,Code Commune,Nom Commune,CODE GRAND SECTEUR,Nb sites,Conso totale (MWh),"
               "nombre_de_mailles_secretisees"]
        for code, pop, _ in communes:
            for annee in ("2023", "2024", "2025"):
                for fil in ("Electricité", "Gaz"):
                    ore.append(f"Enedis,{fil},{annee},{code},x,RESIDENTIEL,{pop},{round(pop * r.uniform(2, 5), 3)},0")
                    ore.append(f"Enedis,{fil},{annee},{code},x,TERTIAIRE,{pop // 10},{round(pop * r.uniform(1, 2), 3)},0")
                ore.append(f"Enedis,Electricité,{annee},{code},x,AGRICULTURE,2,,1")
        z.writestr("COM_conso_2011_ajd.csv", "\n".join(ore) + "\n")

    # S135 registre ODRÉ : solaire et éolien, une centrale thermique et un pompage-turbinage (exclus).
    (brutes / "S135").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S135" / "registre_installations.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["nominstallation", "codeinseecommune", "codefiliere", "filiere", "codetechnologie",
                    "puismaxinstallee", "nbinstallations", "datemiseenservice_date"])
        for i, (code, pop, _) in enumerate(communes):
            if i % 3 == 0:
                continue  # sans installation : zéro
            w.writerow(["Agrégation", code, "SOLAI", "Solaire", "PHOTV", round(pop * r.uniform(0.1, 1), 2), 5,
                        "2025-06-30"])
            if i % 7 == 0:
                w.writerow(["Parc", code, "EOLIE", "Eolien", "TERRE", 12000, 1, "2019-01-01"])
                w.writerow(["Centrale", code, "THERM", "Thermique non renouvelable", "T.VAP", 50000, 1, "2001-01-01"])
                w.writerow(["STEP", code, "HYDLQ", "Hydraulique", "PPG.T", 90000, 1, "1990-01-01"])

    # S148 Arcep : couche communale dont seule la table attributaire (.dbf) est lue ; Paris par arrondissement.
    (brutes / "S148").mkdir(parents=True, exist_ok=True)
    enregistrements = [("75101", 1000, 990, "ZTD", "FREE"), ("75102", 3000, 2900, "ZTD", "FREE")]
    enregistrements += [(code, max(1, round(pop * 0.6)), round(pop * 0.6 * r.uniform(0.3, 1)), "RIP", "COTE")
                        for code, pop, _ in communes if not code.startswith("75")]
    with zipfile.ZipFile(brutes / "S148" / "2026T2-Commune.zip", "w") as z:
        z.writestr("communes_2026T2.dbf", _dbf([("INSEE_COM", "C", 5), ("Locaux", "N", 12), ("ftth", "N", 12),
                                                ("zone", "C", 6), ("oi", "C", 10)], enregistrements))
        z.writestr("communes_2026T2.cpg", "UTF-8")
        z.writestr("communes_2026T2.shp", b"")  # géométrie : jamais lue

    # S210 IRCOM : un classeur .xls par département, code en deux morceaux (« 210 » et « 425 »), « n.c. » sous le
    # secret ; un fichier régional et celui des non-résidents (dB31) ne sont jamais lus.
    (brutes / "S210").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(brutes / "S210" / "ircom-2025-revenus-2024.zip", "w") as z:
        par_dep: dict[str, list] = {}
        for code, pop, dep in communes:
            par_dep.setdefault(dep, []).append((code, pop))
        for dep, membres in par_dep.items():
            z.writestr(f"ircom/departemental/{dep[:2]}0.xls" if len(dep) == 2 else f"ircom/departemental/{dep}.xls",
                       _xls_ircom(dep, membres, r))
        z.writestr("ircom/regional/bourgogne-franche-comte.xls", _xls_ircom("21", [("21999", 99999)], r))
        z.writestr("ircom/departemental/dB31.xls", _xls_ircom("B3", [("B3000", 5000)], r))

    # S071 DPE : un DPE remplacé (G) par un DPE plus récent (D) du même logement n'est compté qu'une fois.
    (brutes / "S071").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S071" / "dpe_logements_existants.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(["numero_dpe", "numero_dpe_remplace", "code_insee_ban", "etiquette_dpe", "date_etablissement_dpe"])
        for i, (code, pop, _) in enumerate(communes):
            if pop < 200:
                continue  # aucun DPE : hors du champ
            for k in range(max(1, pop // 100)):
                w.writerow([f"D{i}-{k}", "", code, "ABCDEFG"[(i + k) % 7], "2024-05-01"])
            w.writerow([f"D{i}-R", f"D{i}-0", code, "D", "2025-05-01"])
        w.writerow(["D-X", "", "", "G", "2024-01-01"])  # adresse non géocodée : sans commune

    # Lot 5 : répertoire national des élus (avec des colonnes personnelles jamais chargées), cantons et
    # circonscriptions, participation, dispositifs de l'ANCT, aires d'attraction.
    personnel = ["Code sexe", "Date de naissance", "Code de la catégorie socio-professionnelle",
                 "Libellé de la catégorie socio-professionnelle"]
    for sid in ("S301", "S302", "S303", "S304", "S305", "S306", "S307", "S308", "S309", "S310", "S311", "S312"):
        (brutes / sid).mkdir(parents=True, exist_ok=True)
    with open(brutes / "S301" / "elus-conseillers-municipaux-cm.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Code du département", "Code de la commune", "Libellé de la commune", "Nom de l'élu",
                    "Prénom de l'élu", *personnel, "Date de début du mandat", "Libellé de la fonction",
                    "Date de début de la fonction", "Code nationalité"])
        for i, (code, _, dep) in enumerate(communes):
            fonctions = [""] if i == 7 else ["2ème adjoint au Maire", "Maire", "1er adjoint au Maire", ""]
            for k, fonction in enumerate(fonctions):
                w.writerow([dep, code, "x", f"NOM{i}-{k}", f"Prénom{k}", "F", "1970-01-01", "38", "Cadre",
                            "2026-03-15", fonction, "2026-03-20" if fonction else "", "FR"])
    with open(brutes / "S302" / "elus-conseillers-communautaires-epci.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Code du département", "N° SIREN", "Libellé de l'EPCI", "Code de la commune de rattachement",
                    "Nom de l'élu", "Prénom de l'élu", *personnel, "Date de début du mandat", "Libellé de la fonction",
                    "Date de début de la fonction"])
        # Dijon Métropole a ses fonctions ; le Montbardois n'en a pas dans le répertoire. Chaque conseiller a sa commune
        # de rattachement : la page d'une commune nomme ses délégués, pas l'exécutif de l'intercommunalité.
        for siren, commune, fonctions in (("242100410", "21231", ["Président du conseil communautaire",
                                                                  "2eme Vice-président du conseil communautaire",
                                                                  "10eme Vice-président du conseil communautaire",
                                                                  "1er Vice-président du conseil communautaire", ""]),
                                          ("242101491", "21425", ["", ""])):
            for k, fonction in enumerate(fonctions):
                w.writerow(["21", siren, "x", commune, f"EPCI{k}", "Élu", "M", "1960-01-01", "37", "Cadre",
                            "2026-03-15", fonction, "2026-04-16" if fonction else ""])
    with open(brutes / "S303" / "elus-conseillers-departementaux-cd.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Code du département", "Libellé du département", "Code du canton", "Libellé du canton",
                    "Nom de l'élu", "Prénom de l'élu", *personnel, "Date de début du mandat", "Libellé de la fonction",
                    "Date de début de la fonction"])
        for canton, lib in (("2108", "Dijon-1"), ("2109", "Dijon-2"), ("2119", "Montbard")):
            for k in range(2):
                fonction = "Président du conseil départemental" if canton == "2119" and k == 0 else ""
                w.writerow(["21", "Côte-d'Or", canton, lib, f"CD{canton}-{k}", "Élu", "F", "1965-01-01", "33", "x",
                            "2021-07-01", fonction, "2021-07-01" if fonction else ""])
    with open(brutes / "S304" / "elus-deputes-dep.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Code du département", "Libellé du département", "Code de la collectivité à statut particulier",
                    "Libellé de la collectivité à statut particulier", "Code de la circonscription législative",
                    "Libellé de la circonscription législative", "Nom de l'élu", "Prénom de l'élu", *personnel,
                    "Date de début du mandat"])
        for c in ("2101", "2104"):
            w.writerow(["21", "Côte-d'Or", "", "", c, "x", f"DEP{c}", "Élue", "F", "1980-01-01", "33", "x", "2024-07-08"])
    with open(brutes / "S305" / "elus-senateurs-sen.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Code du département", "Libellé du département", "Code de la collectivité à statut particulier",
                    "Libellé de la collectivité à statut particulier", "Nom de l'élu", "Prénom de l'élu", *personnel,
                    "Date de début du mandat"])
        w.writerow(["21", "Côte-d'Or", "", "", "SENA", "Teur", "M", "1950-01-01", "74", "x", "2020-10-01"])
        # Sénateur sortant que le répertoire nomme encore après les sénatoriales de 2026.
        w.writerow(["21", "Côte-d'Or", "", "", "ANCIEN", "Sortant", "M", "1950-01-01", "74", "x", "2017-10-01"])
    with open(brutes / "S306" / "v_commune_2026.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=",", quoting=csv.QUOTE_ALL)
        w.writerow(["TYPECOM", "COM", "REG", "DEP", "CTCD", "ARR", "TNCC", "NCC", "NCCENR", "LIBELLE", "CAN",
                    "COMPARENT"])
        for code, _, dep in communes:
            w.writerow(["COM", code, "", dep, "", "", "", "", "", "x", "2199" if code == "21231" else "2119", ""])
    wb = Workbook()
    ws = wb.active
    ws.append(["CODE DPT", "NOM DPT", "CODE COMMUNE", "NOM COMMUNE", "CODE CIRC LEGISLATIVE", "CODE CANTON",
               "NOM CANTON"])
    for code, _, dep in communes:
        if dep != "21":
            continue
        if code == "21231":  # Dijon : deux cantons, deux circonscriptions
            ws.append([21, "Côte-d'Or", 231, "Dijon", 1, 8, "Dijon-1"])
            ws.append([21, "Côte-d'Or", 231, "Dijon", 4, 9, "Dijon-2"])
        else:
            ws.append([21, "Côte-d'Or", int(code[2:]), "x", 4, 19, "Montbard"])
    ws.append(["ZA", "Guadeloupe", 101, "Les Abymes", 1, 1, "Les Abymes-1"])  # code du ministère : non officiel
    wb.save(brutes / "S307" / "Table_de_correspondance_circo_legislatives2017-1.xlsx")
    with open(brutes / "S308" / "Municipales_2026_-_Resultats_-_Communes_2026-03-20.csv", "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Code département", "Libellé département", "Code commune", "Libellé commune", "Inscrits", "Votants",
                    "% Votants", "Nuance liste 1", "Nom candidat 1"])
        for i, (code, pop, dep) in enumerate(communes):
            if i == 3:
                continue  # pas de résultat publié
            inscrits = max(1, round(pop * 0.75))
            w.writerow([dep, "x", code, "x", inscrits, round(inscrits * r.uniform(0.4, 0.8)), "x", "LDIV", "CANDIDAT"])
    # Nuances des élus (demande de T du 15 novembre) : mêmes noms que le répertoire des élus, avec des colonnes
    # personnelles jamais chargées. Dijon et Montbard ont une majorité nette ; une commune est pourvue au second tour,
    # une autre n'a aucun élu dans les fichiers ; les petites communes n'ont pas de nuance attribuée.
    for sid in ("S333", "S334", "S335", "S336", "S337", "S338"):
        (brutes / sid).mkdir(parents=True, exist_ok=True)
    tete = ["NOMPSN", "PREPSN", "DATNAIPSN", "SEXPSN", "CODPRO", "EFFECTIF_LEGAL", "CODDPT", "CODCOM", "IND_ELU_EPCI",
            "CODE_NUANCE_DE_LISTE", "CODE_PERSONNALITE", "TOUR_ELECTION"]
    tours = {1: [], 2: []}
    for i, (code, pop, dep) in enumerate(communes):
        if i == 5 and code not in ("21231", "21425"):
            continue  # aucun élu dans les fichiers du ministère
        liste = {"21231": "LUG", "21425": "LDVD"}.get(code) or ("" if pop < 1000 else ("LDVD", "LUG", "LDIV")[i % 3])
        tour = 2 if i == 4 and code not in ("21231", "21425") else 1
        for k in range(1 if i == 7 else 4):
            nuance = "LRN" if k == 3 and liste else liste  # une opposition élue
            tours[tour].append([f"NOM{i}-{k}", f"Prénom{k}", "1970-01-01", "F", "38", "15", dep, code, "", nuance, "",
                                tour])
    for tour, sid, nom in ((1, "S333", "Municipales_2026_-_Candidats_Elus_-_Tour_1_2026-03-20.csv"),
                           (2, "S334", "Municipales_2026_-_Candidats_Elus_-_France_entière_-_Tour_2_2026-03-23.csv")):
        with open(brutes / sid / nom, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(tete)
            w.writerows(tours[tour])
    with open(brutes / "S335" / "Municipales_2026_-_Candidatures_-_France_entière_-_Tour_1_2026-03-06.csv", "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Code circonscription", "Code nuance de liste", "Nuance de liste", "Nom sur le bulletin de vote"])
        for code, libelle in (("LDVD", "Liste divers droite"), ("LUG", "Liste d'union à gauche"),
                              ("LDIV", "Liste divers"), ("LRN", "Liste Rassemblement National")):
            w.writerow(["21231", code, libelle, "CANDIDAT"])
    with open(brutes / "S336" / "resultats-definitifs-par-circonscription.csv", "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        candidats = [f"{c} {k}" for k in range(1, 5) for c in ("Nuance candidat", "Nom candidat", "Prénom candidat",
                                                                "Voix", "Elu")]
        w.writerow(["Code circonscription législative", *candidats])
        # La 4e circonscription a été pourvue au premier tour : elle n'est pas dans le fichier du second tour.
        w.writerow(["2101", "RN", "AUTRE", "Candidat", "100", "", "UG", "DEP2101", "Élue", "200", "élu", *[""] * 10])
    with open(brutes / "S337" / "Sénatoriales_2026_-_Candidats_Elus.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["CODDPT", "NOMPSN", "PREPSN", "DATNAIPSN", "CODE_NUA"])
        w.writerow(["21", "SENA", "Teur", "1950-01-01", "LR"])
        w.writerow(["21", "NOUVEAU", "Arrivant", "1960-01-01", "DVG"])  # pas encore dans le répertoire des élus
    with open(brutes / "S338" / "Sénatoriales_2026_-_Candidatures_Individuelles_-_Scrutin_majoritaire.csv", "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Code département", "Code nuance", "Nuance du candidat", "Nom du candidat"])
        w.writerow(["21", "LR", "Les Républicains", "SENA"])
    with open(brutes / "S309" / "Liste_des_communes_beneficiaires_COG_2026_.csv", "w", newline="",
              encoding="utf-8") as f:
        f.write('"insee_com","lib_com","id_pvd","date_signature"\n"21425","Montbard","pvd-27-21-7","18/06/2021"\n')
    with open(brutes / "S310" / "villes_action_coeur_de_ville.csv", "w", newline="", encoding="utf-8") as f:
        f.write("insee_com;id_acv;lib_acv;date_signature\n21231;ACV999;Dijon;2018-03-27\n")
    with open(brutes / "S311" / "Liste_des_communes_beneficiaires_COG_2026_.csv", "w", newline="",
              encoding="utf-8") as f:
        f.write('"insee_com","lib_com","id_fs","lib_fs"\n"21425","Montbard","1","France services de Montbard"\n'
                '"21231","Dijon","2","France services Dijon Grésilles"\n"21231","Dijon","3","France services Dijon Nord"\n')
    wb = Workbook()
    ws = wb.active
    ws.title = "AAV2020"
    ws.append(["Aires d'attraction des villes 2020"])
    comp = wb.create_sheet("Composition_communale")
    comp.append(["Aires d'attraction des villes 2020"])
    comp.append(["Code géographique", "Libellé géographique", "Aire", "Libellé", "Catégorie", "Département", "Région"])
    comp.append(["CODGEO", "LIBGEO", "AAV2020", "LIBAAV2020", "CATEAAV2020", "DEP", "REG"])
    for code, pop, dep in communes:
        cat, aire, lib = ((11, "028", "Dijon") if code == "21231" else (11, "442", "Montbard") if code == "21425"
                          else (20, "028", "Dijon") if pop > 300 else (30, "000", "Commune hors attraction des villes"))
        comp.append([code, "x", aire, lib, cat, dep, ""])

    tampon = io.BytesIO()
    wb.save(tampon)
    with zipfile.ZipFile(brutes / "S312" / "AAV2020_au_01-01-2026.zip", "w") as z:
        z.writestr("AAV2020_au_01-01-2026.xlsx", tampon.getvalue())

    # S313 catégories socioprofessionnelles des 15 ans ou plus (exploitation complémentaire).
    lignes = []
    for code, pop, _ in communes:
        parts = [0.01, 0.04, 0.10, 0.14, 0.15, 0.12, 0.30, 0.14]
        for pcs, part_ in zip(("1", "2", "3", "4", "5", "6", "7", "9"), parts, strict=True):
            lignes.append([code, "COM", "_T", pcs, "Y_GE15", "POP", "2023", round(pop * 0.85 * part_, 1)])
        lignes.append([code, "COM", "_T", "_T", "Y_GE15", "POP", "2023", round(pop * 0.85, 1)])
    _melodi(brutes / "S313", "DS_RP_POPULATION_COMP", ["GEO", "GEO_OBJECT", "SEX", "PCS", "AGE", "RP_MEASURE",
                                                       "TIME_PERIOD", "OBS_VALUE"], lignes)

    # S314 flux domicile-travail : chaque commune envoie une part de ses actifs à Dijon, le reste travaille sur place ;
    # un flux vers un autre département.
    (brutes / "S314").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(brutes / "S314" / "base-flux-mobilite-domicile-lieu-travail-2020-csv.zip", "w") as z:
        flux = ["CODGEO;LIBGEO;DCLT;L_DCLT;NBFLUX_C20_ACTOCC15P"]
        for code, pop, dep in communes:
            if dep != "21" or pop < 50:
                continue
            actifs = pop * 0.4
            flux.append(f"{code};x;{code};x;{actifs * 0.5}")
            if code != "21231":
                flux.append(f"{code};x;21231;Dijon;{actifs * 0.4}")
            flux.append(f"{code};x;75056;Paris;{actifs * 0.1}")
        z.writestr("base-flux-mobilite-domicile-lieu-travail-2020.csv", "\n".join(flux) + "\n")

    # S315 APL aux autres soignants : un classeur par profession, feuille du dernier millésime, en-tête sur deux lignes.
    (brutes / "S315").mkdir(parents=True, exist_ok=True)
    for prof, base in (("infirmiers", 100), ("kinésithérapeutes", 80), ("chirurgiens-dentistes", 40),
                       ("sages-femmes", 15)):
        wb = Workbook()
        ws = wb.active
        ws.title = "APL 2024"
        ws.append([f"Indicateur d'accessibilité potentielle localisée (APL) 2024 aux {prof}"])
        ws.append(["Code commune INSEE", "Commune", f"APL aux {prof}", "Population standardisée", "Population totale"])
        ws.append([None, None, "En ETP pour 100 000 habitants standardisés", "En nombre d'habitants", "En nombre"])
        for code, pop, _ in communes:
            ws.append([code, "x", base * (2 if code == "21231" else 1), max(pop, 1), pop])
        wb.save(brutes / "S315" / f"Indicateur_d_APL_aux_{prof}.xlsx")

    # S316 capacités touristiques : Dijon a des hôtels et un camping, Montbard un hôtel ; ailleurs rien.
    lignes = []
    for code, _, _ in communes:
        hotels = 10 if code == "21231" else 1 if code == "21425" else 0
        for act, mesure, n in (("I551", "UNIT_LOC", hotels), ("I551", "PLACE", hotels * 30),
                               ("I553", "UNIT_LOC", 1 if code == "21231" else 0),
                               ("I553", "PLACE", 120 if code == "21231" else 0)):
            lignes.append([code, "COM", act, "_T", "_T", mesure, "2026", n])
    _melodi(brutes / "S316", "DS_TOUR_CAP", ["GEO", "GEO_OBJECT", "ACTIVITY", "UNIT_LOC_RANKING", "L_STAY",
                                             "TOUR_MEASURE", "TIME_PERIOD", "OBS_VALUE"], lignes)

    # S317 à S319 recensement agricole (ADEME) : codes sans zéro initial ; Dijon sans exploitation, Montbard en
    # grandes cultures avec l'âge des exploitants au secret (cellule vide), Agencourt en viticulture.
    entete = "index;code_geographique;libelle_geographique;epci;departement"
    for sid, nom, col, valeur in (
        ("S317", "otex_12_postes.csv", "otex_12_postes",
         lambda c: {"21231": "Sans exploitation", "21425": "Grandes cultures", "21001": "Viticulture"}.get(
             c, "Polyculture, polyélevage")),
        ("S318", "part_exploitants_plus_de_55_ans.csv", "agriculture_part_over_55",
         lambda c: {"21231": "", "21425": ""}.get(c, "40")),
        ("S319", "part_superficie_irriguee_SAU.csv", "part_irr_SAU_2020",
         lambda c: {"21231": "0", "21425": "2.5"}.get(c, "0")),
    ):
        (brutes / sid).mkdir(parents=True, exist_ok=True)
        lignes = [f"{entete};{col}"] + [f"{i};{code.lstrip('0')};x;;{dep};{valeur(code)}"
                                        for i, (code, _, dep) in enumerate(communes)]
        (brutes / sid / nom).write_text("\n".join(lignes) + "\n", encoding="utf-8")
    # S320 surface agricole par intercommunalité : céréales au secret pour Dijon Métropole.
    (brutes / "S320").mkdir(parents=True, exist_ok=True)
    cultures = ["", "_terres_arables", "_terres_arables_cereales", "_terres_arables_oleagineux",
                "_terres_arables_fourrageres", "_cultures_permanentes", "_cultures_permanentes_vigne",
                "_cultures_permanentes_fruits", "_herbe"]
    tete = ["index", "epci"] + [f"exploitation_sau{k}" for k in cultures] + [f"superficie_sau{k}" for k in cultures]
    valeurs = ["100", "70", "", "40", "30", "20", "15", "5", "40"] + ["9000", "8000", "", "2000", "600", "400",
                                                                       "300", "30", "600"]
    (brutes / "S320" / "surfaces_agricoles.csv").write_text(
        ";".join(tete) + "\n" + ";".join(["0", "242100410"] + valeurs) + "\n", encoding="utf-8")
    # S321 état écologique des cours d'eau : deux cours d'eau à Montbard, dont l'un traverse aussi Dijon.
    (brutes / "S321").mkdir(parents=True, exist_ok=True)
    (brutes / "S321" / "etat_cours_d_eau.csv").write_text(
        "index;code_geographique;libelle_geographique;cours_d_eau;etat_ecologique\n"
        "0;21425;Montbard;la Brenne;3\n1;21425;Montbard;canal de Bourgogne;2\n2;21231;Dijon;canal de Bourgogne;2\n",
        encoding="utf-8")

    # S322 projections Omphale : une archive de trois classeurs (scénarios), une ligne par département, en milliers.
    annees = list(range(2018, 2071))
    (brutes / "S322").mkdir(parents=True, exist_ok=True)
    deps = sorted({d for _, _, d in communes})
    with zipfile.ZipFile(brutes / "S322" / "projdepreg_2021-2070_excel.zip", "w") as z:
        for scenario, pente in (("scenario_central", -0.5), ("population_basse", -2.0), ("population_haute", 1.0)):
            wb = Workbook()
            ws = wb.active
            ws.title = "Population_DEP"
            ws.append(["Évolution de la population de 2018 à 2070"])
            ws.append([])
            ws.append(["DEP", "LIBDEP"] + [f"POP_{a}" for a in annees])
            for d in deps:
                ws.append([d, "x"] + [round(533 + pente * (a - 2018)) for a in annees])
            tampon = io.BytesIO()
            wb.save(tampon)
            z.writestr(f"projections_scenario_{scenario}.xlsx", tampon.getvalue())
    # S323 projections par âge : une archive de trois scénarios ; la Côte-d'Or, deux sexes, vingt tranches ; les plus
    # âgés croissent, plus vite dans le scénario « population âgée », moins vite dans le scénario « population jeune ».
    (brutes / "S323").mkdir(parents=True, exist_ok=True)
    tranches = [f"[{a};{a + 5}[" for a in range(0, 95, 5)] + ["[95;99+]"]
    with zipfile.ZipFile(brutes / "S323" / "donnees_detaillees_departementales.zip", "w") as z:
        for scenario, pente in (("Central", 100), ("Pop_agee", 150), ("Pop_jeune", 50)):
            wb = Workbook()
            ws = wb.active
            ws.title = "Population"
            ws.append(["Population de 2018 à 2070"])
            ws.append(["ZONE", "SEXE", "TRAGE"] + [f"POP_{a}" for a in annees])
            for sexe in (1, 2):
                for t in tranches:
                    age = int(t[1:t.index(";")])
                    ws.append(["Côte-d'Or", sexe, t] + [10000 + (age >= 75) * pente * (a - 2018) for a in annees])
            tampon = io.BytesIO()
            wb.save(tampon)
            z.writestr(f"donnees_det_{scenario}.xlsx", tampon.getvalue())
    # S324 populations légales : totale = municipale + comptée à part.
    lignes = []
    for code, pop, _ in communes:
        for mesure, v in (("PMUN", pop), ("PCAP", pop // 30), ("PTOT", pop + pop // 30)):
            lignes.append([code, "COM", "A", mesure, "2023", v])
    _melodi(brutes / "S324", "DS_POPULATIONS_REFERENCE", ["GEO", "GEO_OBJECT", "FREQ", "POPREF_MEASURE", "TIME_PERIOD",
                                                          "OBS_VALUE"], lignes)

    # S325 à S328 recensement par IRIS : Dijon en trois quartiers (dont un d'activité presque vide), noms dans les
    # métadonnées comme chez l'INSEE ; les autres communes ne sont pas découpées.
    quartiers = [("212310101", "Centre", 2000), ("212310102", "Gare", 1500), ("212310103", "Nord", 1800),
                 ("212310104", "Sud", 1200), ("212319801", "Zone d'activités", 15)]

    def _melodi_iris(sid: str, jeu: str, entetes: list[str], lignes: list[list]) -> None:
        dossier = brutes / sid
        dossier.mkdir(parents=True, exist_ok=True)
        data = dossier / f"{jeu}_2023_data.csv"
        with open(data, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(entetes)
            w.writerows(lignes)
        meta = dossier / f"{jeu}_2023_metadata.csv"
        with open(meta, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["COD_VAR", "LIB_VAR", "COD_MOD", "LIB_MOD"])
            for code, nom, _ in quartiers:
                w.writerow(["GEO", "Géographie", code, nom])
        with zipfile.ZipFile(dossier / f"{jeu}_CSV_FR.zip", "w") as z:
            z.write(data, data.name)
            z.write(meta, meta.name)
        data.unlink()
        meta.unlink()

    _melodi_iris("S325", "DS_RP_POPULATION_PRINC_IRIS",
                 ["GEO", "GEO_OBJECT", "SEX", "AGE", "IMMI", "NATIONALITY_TYPE", "HAR", "RP_MEASURE", "TIME_PERIOD",
                  "OBS_VALUE"],
                 [[c, "IRIS", "_T", age, "_T", "_T", "_T", "POP", "2023", round(n * part, 3)]
                  for c, _, n in quartiers for age, part in (("_T", 1), ("Y_LT20", 0.2), ("Y_GE65", 0.25))])
    _melodi_iris("S326", "DS_RP_LOGEMENT_PRINC_IRIS",
                 ["GEO", "GEO_OBJECT", "OCS", "TSH", "RP_MEASURE", "L_STAY", "TDW", "NRG_SRC", "CARS", "CARPARK",
                  "NOR", "BUILD_END", "UFS", "TIME_PERIOD", "OBS_VALUE"],
                 [[c, "IRIS", ocs, tsh, "DWELLINGS", "_T", "_T", "_T", "_T", "_T", "_T", "_T", "_T", "2023", v]
                  for c, _, n in quartiers
                  for ocs, tsh, v in (("_T", "_T", n / 2), ("DW_MAIN", "_T", n / 2.2), ("DW_MAIN", "221", n / 10),
                                      ("DW_VAC", "_T", n / 25))])
    _melodi_iris("S327", "DS_RP_EMPLOI_LR_PRINC_IRIS",
                 ["GEO", "GEO_OBJECT", "SEX", "EMPSTA_ENQ", "AGE", "EDUC", "RP_MEASURE", "TIME_PERIOD", "OBS_VALUE"],
                 [[c, "IRIS", "_T", e, "Y15T64", "_T", "POP", "2023", v]
                  for c, _, n in quartiers for e, v in (("1T2", n / 2), ("2", n / 20))])
    _melodi_iris("S328", "DS_RP_FAMILLE_COMP_IRIS",
                 ["GEO", "GEO_OBJECT", "RP_MEASURE", "NCH", "TFN", "TIME_PERIOD", "OBS_VALUE"],
                 [[c, "IRIS", "NBFAM", "_T", tfn, "2023", v]
                  for c, _, n in quartiers for tfn, v in (("_T", n / 4), ("1", n / 20))])

    # S329 Filosofi par IRIS : codes de l'INSEE pour la zone d'activités (non significatif) ; virgule décimale.
    (brutes / "S329").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(brutes / "S329" / "BASE_TD_FILO_IRIS_2021_DISP_CSV.zip", "w") as z:
        lignes = ["IRIS;DISP_TP6021;DISP_MED21"] + [
            f"{c};{'ns' if n < 100 else str(10 + i * 4) + ',0'};{'ns' if n < 100 else 20000 + 1000 * i}"
            for i, (c, _, n) in enumerate(quartiers)]
        z.writestr("BASE_TD_FILO_IRIS_2021_DISP.csv", "\n".join(lignes) + "\n")
        z.writestr("meta_BASE_TD_FILO_IRIS_2021_DISP.csv", "COD_VAR;LIB_VAR\n")
    # S330 contours des IRIS : quatre carrés côte à côte.
    (brutes / "S330").mkdir(parents=True, exist_ok=True)
    entites = []
    for i, (c, nom, _) in enumerate(quartiers):
        x = 5.0 + i * 0.01
        anneau = [[x, 47.3], [x + 0.01, 47.3], [x + 0.01, 47.31], [x, 47.31], [x, 47.3]]
        entites.append({"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [anneau]},
                        "properties": {"code_iris": c, "nom_iris": nom, "type_iris": "H", "code_insee": c[:5]}})
    (brutes / "S330" / "contours_iris_21.json").write_text(
        json.dumps({"type": "FeatureCollection", "features": entites}), encoding="utf-8")

    # S034 Caf : foyers arrondis à 5, deux décembres ; Paris par arrondissement ; une commune sans ligne.
    (brutes / "S034").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S034" / "caf_prestations_communes.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["dtreffre", "numcomdo", "indfoy_rsa", "indfoy_ndur"])
        cinq = lambda x: 5 * round(x / 5)  # noqa: E731
        for i, (code, pop, _) in enumerate(communes):
            if i == 1 or code.startswith("75"):
                continue
            for mois in ("2023-12", "2024-12"):
                w.writerow([mois, code, cinq(pop * r.uniform(0.005, 0.04)), cinq(pop * 0.2)])
        for mois in ("2023-12", "2024-12"):
            w.writerow([mois, "75101", 400, 2000])
            w.writerow([mois, "75102", 600, 3000])

    # S105 annuaire et S106 effectifs par école : le fichier des effectifs ne donne que le code postal.
    (brutes / "S105").mkdir(parents=True, exist_ok=True)
    (brutes / "S106").mkdir(parents=True, exist_ok=True)
    with (open(brutes / "S105" / "annuaire_education.csv", "w", newline="", encoding="utf-8-sig") as fa,
          open(brutes / "S106" / "effectifs_ecoles.csv", "w", newline="", encoding="utf-8-sig") as fe):
        wa, we = csv.writer(fa, delimiter=";"), csv.writer(fe, delimiter=";")
        wa.writerow(["identifiant_de_l_etablissement", "code_commune", "type_etablissement"])
        we.writerow(["rentree_scolaire", "code_commune_insee", "numero_ecole", "secteur", "nombre_total_eleves"])
        for i, (code, pop, dep) in enumerate(communes):
            if pop < 300:
                continue  # pas d'école : zéro élève
            for k, secteur in enumerate(["PUBLIC", "PUBLIC", "PRIVE SOUS CONTRAT"][: 1 + (pop > 5000) * 2]):
                uai = f"{i:07d}{'ABC'[k]}"
                wa.writerow([uai, code, "Ecole"])
                for rentree in ("2024", "2025"):
                    we.writerow([rentree, f"{dep[:2]}000", uai, secteur, f"{round(pop * 0.06)}.0"])
        we.writerow(["2025", "21000", "9999999Z", "PUBLIC", "80.0"])  # école absente de l'annuaire : non comptée

    # S079 Cartofriches : statuts, surfaces manquantes (« NA »), colonne de propriétaire jamais chargée.
    (brutes / "S079").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S079" / "friches-standard.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["site_id", "site_nom", "site_type", "site_statut", "comm_insee", "proprio_nom",
                    "unite_fonciere_surface", "site_identif_date"])
        statuts = ["friche sans projet", "friche avec projet", "friche potentielle", "friche reconvertie"]
        for i, (code, pop, _) in enumerate(communes):
            if i % 4 and pop <= 10000:
                continue
            for k in range(1 + (pop > 10000) * 3):
                w.writerow([f"{code}_{k}", "x", "friche industrielle", statuts[k % 4], code, "Nom anonymisé",
                            "NA" if k == 1 else 5000 * (k + 1), "NA" if k == 2 else "2025-06-30"])

    # S117 GASPAR : risques du dossier départemental, avec leurs formes (112 précise 11).
    (brutes / "S117").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(brutes / "S117" / "gaspar.zip", "w") as z:
        ddrm = ["cod_commune;lib_commune;lib_risque;num_risque"]
        for i, (code, pop, _) in enumerate(communes):
            if i % 5 == 0:
                continue  # aucun risque recensé
            ddrm += [f"{code};x;Inondation;11", f"{code};x;Par une crue à débordement lent de cours d'eau;112",
                     f"{code};x;Transport de marchandises dangereuses;24"]
            if pop > 10000:
                ddrm.append(f"{code};x;Risque industriel;21")
        z.writestr("ddrm_risq_gaspar_2026.csv", "\n".join(ddrm) + "\n")
        z.writestr("catnat_gaspar_2026.csv", "id_gaspar;code_commune\n")  # autre table : jamais lue

    # S033 Filosofi : secret sous 100 habitants (médiane) et sous 1 000 habitants (taux de pauvreté).
    lignes = []
    for code, pop, _ in communes:
        med = round(r.gauss(23500, 2500), -1)
        pauv = round(r.uniform(5, 25))
        lignes.append([code, "COM", "2023", "MED_SL", "" if pop < 100 else med, "C" if pop < 100 else "A"])
        lignes.append([code, "COM", "2023", "PR_MD60", "" if pop < 1000 else pauv, "C" if pop < 1000 else "A"])
    _melodi(brutes / "S033", "DS_FILOSOFI_CC",
            ["GEO", "GEO_OBJECT", "TIME_PERIOD", "FILOSOFI_MEASURE", "OBS_VALUE", "OBS_STATUS"], lignes)

    # S085 BPE : les communes sans équipement sont absentes (absence = zéro).
    # Le total général porte _T sur trois niveaux ; il y a aussi un total par domaine et plus de 60 types.
    lignes = []
    for code, pop, _ in communes:
        if pop >= 60:
            total = max(0, round(pop / r.uniform(25, 80)))
            lignes.append([code, "COM", "2025", "_T", "_T", "_T", total])
            lignes.append([code, "COM", "2025", "A", "_T", "_T", total])
    lignes += [[communes[0][0], "COM", "2025", "A", "A1", f"A{i:03d}", 1] for i in range(100, 180)]
    _melodi(brutes / "S085", "DS_BPE", ["GEO", "GEO_OBJECT", "TIME_PERIOD", "FACILITY_DOM", "FACILITY_SDOM",
                                        "FACILITY_TYPE", "OBS_VALUE"], lignes)

    # S066 LOVAC : les communes de moins de 11 logements vacants sont absentes (absence = secret).
    (brutes / "S066").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S066" / "lovac_communes.csv", "w", newline="", encoding="cp1252") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["CODGEO_26", "LIBGEO_26", "ff_pp_total_25", "pp_vacant_26", "pp_vacant_plus_2ans_26"])
        for code, pop, _ in communes:
            parc = round(pop * r.uniform(0.3, 0.6))
            vac2 = round(parc * r.uniform(0.0, 0.08))
            if vac2 >= 11:
                w.writerow([code, "Côte-d'Or", parc, vac2 * 2, vac2])  # le fichier réel est en cp1252

    # S077 consommation d'espaces, flux annuels en m².
    (brutes / "S077").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S077" / "conso_communes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        flux = [f"naf{a:02d}art{a + 1:02d}" for a in range(11, 25)]
        # Cumuls de même forme que les flux. Surface de la commune en m² (couche de densité), tirée du code et non du
        # hasard : les autres valeurs synthétiques restent celles des tests existants.
        w.writerow(["idcom", "idcomtxt", *flux, "naf11art25", "naf11art21", "naf21art25", "surfcom2025"])
        for code, pop, _ in communes:
            valeurs = [round(pop * r.uniform(0, 4)) for _ in flux]
            surface = (4 + int(code[-3:]) % 37) * 1_000_000
            w.writerow([code, "x", *valeurs, sum(valeurs), sum(valeurs[:10]), sum(valeurs[10:]), surface])

    # S096 APL : une feuille de paramètres, puis une feuille par millésime, aux mêmes colonnes ; ligne d'unités après
    # l'en-tête. Le millésime ancien vaut 99 et les colonnes restreintes 88 : ils ne doivent jamais être lus.
    (brutes / "S096").mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb.active.title = "Paramètres"
    for titre in ("APL 2023", "APL 2024"):
        ws = wb.create_sheet(titre)
        ws.append([f"Indicateur d'accessibilité potentielle localisée ({titre})"])
        ws.append(["Sources : SNDS, Insee ; traitements DREES"])
        ws.append(["Code commune INSEE", "Commune", "APL aux médecins généralistes",
                   "APL aux médecins généralistes de 65 ans ou moins "])
        ws.append([None, None, "En nombre de consultations", "En nombre de consultations"])
        for code, _pop, _ in communes:
            ws.append([code, "x", round(r.uniform(0.5, 6), 1) if titre == "APL 2024" else 99, 88])
    wb.save(brutes / "S096" / "apl_generalistes.xlsx")

    # S002 contours : un damier de carrés pour le département pilote, frontières exactement partagées comme le fichier réel.
    pilote = sorted(c for c, _, d in communes if d == "21")
    cote = math.ceil(math.sqrt(len(pilote)))
    entites = []
    for i, code in enumerate(pilote):
        x, y = 4.0 + (i % cote) * 0.02, 47.0 + (i // cote) * 0.02
        anneau = [[x, y], [x + 0.02, y], [x + 0.02, y + 0.02], [x, y + 0.02], [x, y]]
        entites.append({"type": "Feature", "properties": {"code": code, "departement": "21"},
                        "geometry": {"type": "Polygon", "coordinates": [[[round(a, 6), round(b, 6)] for a, b in anneau]]}})
    # Une commune de l'Yonne touche le premier carré par son côté gauche : voisine d'un autre département.
    yonne = next(c for c, _, d in communes if d == "89")
    anneau = [[3.98, 47.0], [4.0, 47.0], [4.0, 47.02], [3.98, 47.02], [3.98, 47.0]]
    entites.append({"type": "Feature", "properties": {"code": yonne, "departement": "89"},
                    "geometry": {"type": "Polygon", "coordinates": [anneau]}})
    (brutes / "S002").mkdir(parents=True, exist_ok=True)
    with gzip.open(brutes / "S002" / "communes-100m.geojson.gz", "wt", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": entites}, f)

    # S331 monuments historiques et S332 musées de France, au centre des carrés du damier (« latitude,longitude »).
    def centre(i: int, dlat: float = 0.0, dlon: float = 0.0) -> str:
        return f"{47.01 + (i // cote) * 0.02 + dlat:.5f},{4.01 + (i % cote) * 0.02 + dlon:.5f}"

    nom = lambda i: noms.get(pilote[i], pilote[i])  # noqa: E731
    (brutes / "S331").mkdir(parents=True, exist_ok=True)
    entetes = ["Reference", "Titre_editorial_de_la_notice", "Denomination_de_l_edifice", "Typologie_de_la_protection",
               "Date_et_typologie_de_la_protection", "Departement_format_numerique", "COG_Insee_lors_de_la_protection",
               "Commune_forme_editoriale", "coordonnees_au_format_WGS84", "Format_abrege_du_siecle_de_construction",
               "Date_de_la_derniere_mise_a_jour", "Auteur_de_l_edifice"]
    monuments = [
        # placé : code et point concordent
        ["PA21900001", "Église Saint-Martin", "église", "classé MH", "1840 : classé MH", "21", pilote[0], nom(0),
         centre(0), "12e s.;15e s.", "2026-01-15", "Personne Exemple"],
        # placé par le nom : le code du fichier est un code postal, le point tombe dans la commune nommée
        ["PA21900002", "Château", "château", "inscrit MH partiellement", "", "21", "21300", nom(1), centre(1),
         "17e s.", "2026-01-15", ""],
        # non placé : sans coordonnées
        ["PA21900003", "Maison", "maison", "inscrit MH", "", "21", pilote[2], nom(2), "", "18e s.", "2026-01-15", ""],
        # non placé : point à une dizaine de kilomètres de la commune déclarée
        ["PA21900004", "Croix de chemin", "croix de chemin", "classé MH partiellement", "", "21", pilote[3], nom(3),
         centre(10), "", "2026-01-15", ""],
        # autre département : jamais lu
        ["PA89900001", "Église", "église", "classé MH", "", "89", yonne, "x", "47.01,3.99", "", "2026-01-15", ""],
    ]
    with open(brutes / "S331" / "liste-des-immeubles-proteges-au-titre-des-monuments-historiques.csv", "w",
              newline="", encoding="utf-8") as f:
        csv.writer(f, delimiter="|").writerows([entetes, *monuments])
    (brutes / "S332").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S332" / "musees-de-france-base-museofile.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, delimiter="|").writerows([
            ["Identifiant", "Nom_officiel", "Lieu", "Code_postal", "Ville", "Departement", "Coordonnees",
             "Domaine_thematique", "Date_de_mise_a_jour"],
            ["M9001", "musée municipal", "", "21000", nom(0), "Côte-d'Or", centre(0, 0.002, 0.002).replace(",", ", "),
             "Histoire", "2026-02-01"],
            ["M9002", "musée du vin", "", "21000", "Ailleurs", "Côte-d'Or", centre(4).replace(",", ", "), "Ethnologie",
             "2026-02-01"],
            ["M9003", "musée de l'Yonne", "", "89000", "Auxerre", "Yonne", "47.79, 3.57", "Beaux-arts", "2026-02-01"],
        ])

    # S340 occupation du sol (OFB, Corine Land Cover niveau 1) : surfaces en m² par poste, poste vide quand la commune
    # n'en a pas. Dijon surtout artificialisée, Montbard surtout forestière, les autres surtout agricoles.
    (brutes / "S340").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S340" / "occupation_sol_communes_21.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["insee_com", "insee_dep", "st_area", "s1", "s2", "s3", "s4", "s5"])
        for code in pilote:
            parts = {"21231": (0.7, 0.2, 0.1), "21425": (0.07, 0.18, 0.75)}.get(code, (0.05, 0.75, 0.2))
            w.writerow([code, "21", 1e7, *(p * 1e7 for p in parts), "", ""])

    # S341 photos des lieux (Wikidata, Commons) : une photo libre pour l'église placée, sa vignette à côté.
    (brutes / "S341" / "vignettes").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S341" / "photos.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([
            ["reference", "fichier_commons", "vignette", "auteur", "licence", "licence_url", "page"],
            ["PA21900001", "Eglise X.jpg", "https://upload.example/Eglise_X.jpg", "Ana Exemple", "CC BY-SA 4.0",
             "https://creativecommons.org/licenses/by-sa/4.0", "https://commons.wikimedia.org/wiki/File:Eglise_X.jpg"],
        ])
    (brutes / "S341" / "vignettes" / "PA21900001.jpg").write_bytes(b"\xff\xd8\xff\xd9")

    # S357 blasons des communes (Wikidata, Commons) : Dijon a le sien, avec auteur et licence, sa vignette à côté ; une
    # commune hors du département pilote n'est pas publiée.
    (brutes / "S357" / "vignettes").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S357" / "blasons.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([
            ["code", "fichier_commons", "vignette", "auteur", "licence", "licence_url", "page"],
            ["21231", "Blason X.svg", "https://upload.example/Blason_X.png", "Ana Exemple", "CC BY-SA 4.0",
             "https://creativecommons.org/licenses/by-sa/4.0", "https://commons.wikimedia.org/wiki/File:Blason_X.svg"],
            ["75056", "Blason Y.svg", "https://upload.example/Blason_Y.png", "Ana Exemple", "Public domain", "",
             "https://commons.wikimedia.org/wiki/File:Blason_Y.svg"],
        ])
    for code in ("21231", "75056"):
        (brutes / "S357" / "vignettes" / f"{code}.png").write_bytes(b"\x89PNG\r\n\x1a\n")

    # Gouvernance locale (S342 à S346). Dijon Métropole porte la mobilité et l'eau ; le Montbardois n'a pas la mobilité
    # (la région l'exerce) ; un syndicat des eaux réunit trois communes du Montbardois, dont Montbard ; un syndicat de
    # rivière a les deux intercommunalités pour membres (ses communes par elles).
    metropole, montbardois = "242100410", "242101491"
    siren = {c: f"2121{c[2:].zfill(4)}0" for c in pilote}  # neuf chiffres, comme 212102310 pour Dijon
    dijonnaises = [c for c in pilote if epci.get(c) == metropole]
    montbardoises = [c for c in pilote if epci.get(c) == montbardois]
    eaux = (["21425"] + [c for c in montbardoises if c != "21425"])[:3]
    siren[eaux[1]] = "200077777"  # commune nouvelle : SIREN en « 200… », retrouvé par la table de passage
    mobilite = ("Organisation de services réguliers / à la demande de transports publics de personnes, des services de "
                "mobilité solidaire, organisation ou contribution au développement des services relatifs aux mobilités "
                "actives définies à l'article L. 1271-1 du code des transports, organisation ou contribution au "
                "développement des services relatifs aux usages partagés des véhicules terrestres à moteur.")
    eau = "Eau (production, traitement, stockage, transport, distribution)"
    collecte = "Exercice de la compétence collecte des déchets ménagers et assimilés"
    riviere = ("GEMAPI : Aménagement d'un bassin ou d'une fraction de bassin hydrographique (L. 211-7 1° du code de "
               "l'environnement)")
    (brutes / "S342").mkdir(parents=True, exist_ok=True)

    def ecrire_s342(nom: str, lignes) -> None:
        with open(brutes / "S342" / nom, "w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(lignes)

    ecrire_s342("groupements.csv", [
        ["siren", "nom", "nature_juridique", "departement", "commune_siege", "date_creation", "syndicat_a_la_carte",
         "population", "nombre_membres", "nombre_delegues", "adresse", "code_postal", "ville", "telephone", "courriel",
         "site_internet"],
        [metropole, "Dijon Métropole", "METRO", "21 - Côte-d'Or", "212102310 - Dijon", "01/01/2015", "", "250000",
         str(len(dijonnaises)), "84", "40 avenue du Drapeau", "21000", "Dijon", "", "", ""],
        [montbardois, "CC du Montbardois", "CC", "21 - Côte-d'Or", "214250000 - Montbard", "01/01/2014", "", "20000",
         str(len(montbardoises)), "40", "", "21500", "Montbard", "", "", ""],
        ["200099991", "SIVU des eaux du Montbardois", "SIVU", "21 - Côte-d'Or", "214250000 - Montbard",
         "01/01/1970", "NON", "8000", "3", "6", "Mairie", "21500", "Montbard", "06 00 00 00 00", "elu@exemple.fr",
         "https://eaux.exemple.fr"],
        ["200099992", "Syndicat de la rivière", "SMF", "21 - Côte-d'Or", "212102310 - Dijon", "01/01/2018", "OUI",
         "270000", "2", "10", "", "21000", "Dijon", "", "", ""],
    ])
    ecrire_s342("adhesions.csv", [
        ["siren_groupement", "siren_membre", "nom_membre", "categorie_membre", "population_membre", "delegues_membre"],
        *([metropole, siren[c], noms.get(c, c), "commune", "1000", "2"] for c in dijonnaises),
        *([montbardois, siren[c], noms.get(c, c), "commune", "500", "1"] for c in montbardoises),
        *(["200099991", siren[c], noms.get(c, c), "commune", "500", "2"] for c in eaux),
        ["200099992", metropole, "Dijon Métropole", "groupement", "250000", "5"],
        ["200099992", montbardois, "CC du Montbardois", "groupement", "20000", "5"],
    ])
    ecrire_s342("competences.csv", [["siren_groupement", "competence"], [metropole, mobilite], [metropole, eau],
                                    [metropole, collecte], [montbardois, collecte], ["200099991", eau],
                                    ["200099992", riviere]])
    ecrire_s342("communes.csv", [["code_commune", "siren_commune", "nom_commune"],
                                 *([c, siren[c], noms.get(c, c)] for c in pilote)])

    (brutes / "S343").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S343" / "elus-conseillers-regionaux-cr.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Code de la région", "Libellé de la région", "Code de la section départementale",
                    "Libellé de la section départementale", "Nom de l'élu", "Prénom de l'élu", *personnel,
                    "Date de début du mandat", "Libellé de la fonction", "Date de début de la fonction"])
        for k, fonction in enumerate(["Président du conseil régional", "1er Vice-président du conseil régional",
                                      "2ème Vice-président du conseil régional", ""]):
            w.writerow(["27", "Bourgogne-Franche-Comté", "21", "Côte-d'Or", f"REG{k}", "Élue", "F", "1970-01-01", "33",
                        "x", "2021-07-02", fonction, "2021-07-02" if fonction else ""])
        w.writerow(["11", "Île-de-France", "75", "Paris", "AUTRE", "Élu", "M", "1970-01-01", "33", "x", "2021-07-02",
                    "Président du conseil régional", "2021-07-02"])

    (brutes / "S344").mkdir(parents=True, exist_ok=True)

    def pivot(typ: str, *codes: str) -> str:
        return json.dumps([{"type_service_local": typ, "code_insee_commune": list(codes)}])

    # Positions de l'annuaire (longitude, latitude), au centre des carrés du damier, pour la carte des acteurs.
    def sur_damier(code: str, dx: float = 0.0) -> dict:
        i = pilote.index(code)
        return {"longitude": f"{4.01 + (i % cote) * 0.02 + dx:.6f}", "latitude": f"{47.01 + (i // cote) * 0.02:.6f}"}

    def adresse_en(ville: str, cp: str, point: dict | None) -> str:
        return json.dumps([{"type_adresse": "Adresse", "numero_voie": "Place de la Libération", "code_postal": cp,
                            "nom_commune": ville, **(point or {})}])

    voisine_montbard = pilote[pilote.index("21425") + 1]
    # Positions : à Dijon pour ses organismes ; le conseil régional sans position ; la mairie et France services à
    # Montbard (France services rattaché par l'annuaire à Montbard et à sa voisine) ; la gendarmerie déclarée à Montbard
    # mais pointée à Dijon, jamais posée.
    positions = {"a1": ("Dijon", "21000", sur_damier("21231")), "a2": ("Dijon", "21000", sur_damier("21231")),
                 "a3": ("Montbard", "21500", sur_damier("21425")), "a4": ("Dijon", "21000", sur_damier("21231", 0.004)),
                 "a5": ("Dijon", "21000", sur_damier("21231", -0.004)), "a6": ("Dijon", "21000", None),
                 "a7": ("Dijon", "21000", sur_damier("21231")), "a8": ("Dijon", "21000", sur_damier("21231", 0.002)),
                 "a9": ("Dijon", "21000", sur_damier("21231", -0.002)),
                 "a10": ("Montbard", "21500", sur_damier("21425", 0.003)),
                 "a11": ("Montbard", "21500", sur_damier("21231", 0.006))}
    with open(brutes / "S344" / "annuaire_administration_21.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "nom", "sigle", "pivot", "type_organisme", "siren", "siret", "code_insee_commune", "adresse",
                    "telephone", "adresse_courriel", "site_internet", "url_service_public", "hierarchie",
                    "organigramme", "plage_ouverture"])
        horaires = json.dumps([{"nom_jour_debut": "Lundi", "nom_jour_fin": "Vendredi", "valeur_heure_debut_1": "08:30:00",
                                "valeur_heure_fin_1": "12:00:00", "valeur_heure_debut_2": "13:30:00",
                                "valeur_heure_fin_2": "17:00:00", "commentaire": ""}])
        for ident, nom, typ, sir, code in (
                ("a1", "Métropole - Dijon", "epci", metropole, "21231"),
                ("a2", "Mairie - Dijon", "mairie", siren["21231"], "21231"),
                ("a3", "Mairie - Montbard", "mairie", siren["21425"], "21425"),
                ("a4", "Préfecture - Côte-d'Or", "prefecture", "172100018", "21231"),
                ("a5", "Conseil départemental - Côte-d'Or", "cg", "222100018", "21231"),
                ("a6", "Conseil régional - Bourgogne-Franche-Comté", "cr", "200053726", "25056"),
                ("a7", "Chambre régionale des comptes (CRC) - Bourgogne-Franche-Comté", "crc", "", "21231"),
                ("a8", "Direction régionale des finances publiques (DRFIP) - Bourgogne-Franche-Comté", "dr_fip",
                 "130007222", "21231"),
                ("a9", "Centre communal d'action sociale - Dijon", "ccas", "", "21231"),
                ("a10", "France services - Montbard", "france_services", "", "21425"),
                ("a11", "Brigade de gendarmerie - Montbard", "gendarmerie", "", "21425")):
            servies = (code, voisine_montbard) if typ == "france_services" else (code,)
            w.writerow([ident, nom, "", pivot(typ, *servies), "", sir, "", code,
                        adresse_en(*positions[ident]),
                        json.dumps([{"valeur": "03 80 00 00 00", "description": ""}]), "contact@exemple.fr",
                        json.dumps([{"libelle": "", "valeur": "https://www.exemple.fr"}]),
                        f"https://lannuaire.service-public.gouv.fr/x/{ident}", "", "",
                        horaires if typ == "mairie" else ""])

    (brutes / "S345").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S345" / "representants.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([
            ["representant_id", "denomination", "identifiant_national", "code_postal", "site_web", "inscrit_le",
             "categorie", "secteurs", "niveaux"],
            ["R1", "Association des usagers des transports", "100000001", "21000", "https://usagers.exemple.fr",
             "2024-01-10", "Association", "Transports", "Local"],
        ])
    with open(brutes / "S345" / "activites.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([
            ["representant_id", "activite_id", "publiee_le", "objet", "domaines", "responsables_vises"],
            ["R1", "A1", "2025-03-01", "Demande de nouvelles lignes de bus", "Transports, logistique",
             "Élu ou membre de cabinet d'une collectivité territoriale"],
            ["R1", "A2", "2024-06-01", "Sécurité des cyclistes", "Sécurité routière | Transports alternatifs",
             "Député, sénateur"],
            ["R1", "A3", "2024-02-01", "Tarifs de l'eau", "Eaux", "Agent de l’État"],
        ])

    (brutes / "S346").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S346" / "liste_declarations.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["civilite", "prenom", "nom", "classement", "type_mandat", "qualite", "type_document",
                    "departement", "date_publication", "date_depot", "nom_fichier", "url_dossier", "open_data",
                    "statut_publication", "id_origine", "url_photo"])
        w.writerow(["M.", "Élu", "EPCI0", "x", "epci", "Président de Dijon Métropole", "di", "21", "", "2026-06-01", "",
                    "/pages_nominatives/epci0-elu", "", "", "", "/photo.jpg"])
        w.writerow(["Mme", "Élue", "REG0", "x", "region", "Présidente du conseil régional de Bourgogne-Franche-Comté",
                    "di", "", "", "2026-06-01", "", "/pages_nominatives/reg0-elue", "", "", "", ""])

    # S347 SIRENE (tables réduites, telles que `proto/entreprises.py` les écrit). À Dijon : un exploitant de transport
    # urbain (société), un entrepreneur individuel du même secteur (compté, jamais nommé), un centre communal d'action
    # sociale, un office public de l'habitat (catégorie 4140, location de logements) ; à Montbard, une crèche associative
    # et un établissement de transport fermé (jamais compté).
    (brutes / "S347").mkdir(parents=True, exist_ok=True)

    def lambert_damier(code: str, dx: float = 0.0) -> list[str]:
        from proto.cartographie import lambert93

        i = pilote.index(code)
        x, y = lambert93(4.01 + (i % cote) * 0.02 + dx, 47.01 + (i // cote) * 0.02)
        return [f"{x:.1f}", f"{y:.1f}"]

    def ecrire_s347(nom: str, lignes) -> None:
        with open(brutes / "S347" / nom, "w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(lignes)

    ecrire_s347("etablissements.csv", [
        ["siret", "siren", "code_commune", "diffusion", "etat", "date_creation", "date_debut", "siege", "activite",
         "nomenclature", "employeur", "tranche_effectifs", "annee_effectifs", "enseigne", "denomination_usuelle",
         "x_lambert", "y_lambert"],
        ["30000000100011", "300000001", "21231", "O", "A", "2010-01-01", "2010-01-01", "O", "49.31Z", "NAFRev2", "O",
         "41", "2024", "", "", *lambert_damier("21231", 0.003)],
        ["30000000100029", "300000001", "21425", "O", "F", "2010-01-01", "2020-01-01", "N", "49.31Z", "NAFRev2", "N",
         "NN", "", "", "", "800900.0", "6724100.0"],
        ["30000000200012", "300000002", "21231", "O", "A", "2015-01-01", "2015-01-01", "O", "49.31Z", "NAFRev2", "O",
         "01", "2024", "", "", "", ""],
        ["30000000300013", "300000003", "21231", "O", "A", "1990-01-01", "1990-01-01", "O", "88.99B", "NAFRev2", "O",
         "21", "2024", "", "", *lambert_damier("21231", -0.003)],
        ["30000000400014", "300000004", "21231", "O", "A", "1950-01-01", "1950-01-01", "O", "68.20A", "NAFRev2", "O",
         "42", "2024", "", "", "", ""],
        ["30000000500015", "300000005", "21425", "O", "A", "2000-01-01", "2000-01-01", "O", "88.91A", "NAFRev2", "O",
         "11", "2024", "", "", *lambert_damier("21425", -0.003)],
    ])
    ecrire_s347("unites_legales.csv", [
        ["siren", "diffusion_ul", "etat_ul", "categorie_juridique", "denomination", "sigle", "ess",
         "identifiant_association", "categorie_entreprise", "employeur_ul", "activite_ul"],
        ["300000001", "O", "A", "5710", "TRANSPORTS URBAINS EXEMPLE", "", "N", "", "ETI", "O", "49.31Z"],
        ["300000002", "O", "A", "1000", "", "", "", "", "PME", "O", "49.31Z"],
        ["300000003", "O", "A", "7361", "CENTRE COMMUNAL D'ACTION SOCIALE DE DIJON", "CCAS", "", "", "", "O", "88.99B"],
        ["300000004", "O", "A", "4140", "OFFICE PUBLIC DE L'HABITAT EXEMPLE", "", "", "", "", "O", "68.20A"],
        ["300000005", "O", "A", "9220", "CRECHE PARENTALE EXEMPLE", "", "O", "W211000001", "PME", "O", "88.91A"],
    ])
    ecrire_s347("categories_juridiques.csv", [
        ["code_categorie", "libelle_categorie"], ["1000", "Entrepreneur individuel"],
        ["4140", "Établissement public local à caractère industriel ou commercial"],
        ["5710", "SAS, société par actions simplifiée"], ["7361", "Centre communal d'action sociale"],
        ["9220", "Association déclarée"]])
    ecrire_s347("activites.csv", [
        ["code_activite", "libelle_activite", "niveau_activite"],
        ["49.31Z", "Transports urbains et suburbains de voyageurs", "sous-classe"],
        ["68.20A", "Location de logements", "sous-classe"], ["87", "Hébergement médico-social et social", "division"],
        ["88", "Action sociale sans hébergement", "division"],
        ["88.91A", "Accueil de jeunes enfants", "sous-classe"],
        ["88.99B", "Action sociale sans hébergement n.c.a.", "sous-classe"]])

    # S348 RNA (table réduite) : trois associations actives à Dijon, une dissoute ; une active à Montbard.
    (brutes / "S348").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S348" / "associations.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([
            ["identifiant", "siret", "utilite_publique", "date_creation", "date_declaration", "date_dissolution",
             "nature", "groupement", "titre", "objet_social1", "objet_social2", "code_commune", "position"],
            ["W211000001", "", "", "2000-01-01", "2024-01-01", "", "D", "S", "CRECHE PARENTALE EXEMPLE", "007000", "",
             "21425", "A"],
            ["W211000002", "", "", "2001-01-01", "2023-01-01", "", "D", "S", "COMITE DES FETES DE DIJON", "006000", "",
             "21231", "A"],
            ["W211000003", "", "", "2002-01-01", "2022-01-01", "", "D", "S", "CLUB DE FOOTBALL DE DIJON", "011000", "",
             "21231", "A"],
            ["W211000004", "", "", "2003-01-01", "2021-01-01", "", "D", "S", "AMIS DE LA BIBLIOTHEQUE DE DIJON",
             "005000", "", "21231", "A"],
            ["W211000005", "", "", "1990-01-01", "2019-01-01", "2019-06-01", "D", "S", "ANCIENNE AMICALE DE DIJON",
             "006000", "", "21231", "D"],
        ])

    # S352 marchés publics (tables telles que `proto/marches.py` les écrit). Dijon : un accord-cadre de services à
    # l'exploitant de transport établi à Dijon (nommé), des travaux à un entrepreneur individuel (jamais nommé), des
    # fournitures à une entreprise étrangère (numéro de TVA). La métropole : des travaux à une société établie hors du
    # département et deux cotitulaires étrangers, sur quatre (trois titulaires décrits au plus). Montbard : aucun marché.
    from proto.marches import COLONNES, TITULAIRE

    def marche(acheteur, ident, date, cpv, objet, montant, titulaire, typ, nature="Marché", technique="", autres=(),
               nombre="1"):
        x = dict.fromkeys(COLONNES, "") | {
            "uid": acheteur + "00011" + ident + cpv[:8], "id": ident, "acheteur_siret": acheteur + "00011",
            "nature": nature, "titulaires": nombre,
            "technique": technique, "objet": objet, "cpv": cpv, "montant": montant, "date_notification": date,
            "titulaire_1": titulaire, "type_titulaire_1": typ}
        for i, (autre, type_autre) in enumerate(autres, start=2):
            x[f"titulaire_{i}"], x[f"type_titulaire_{i}"] = autre, type_autre
        return [x[c] for c in COLONNES]

    (brutes / "S352").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S352" / "marches.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([
            COLONNES,
            marche(siren["21231"], "2024M001", "2024-12-24", "60112000-6", "Exploitation du réseau de bus", "1500000",
                   "30000000100011", "SIRET", technique="Accord-cadre"),
            marche(siren["21231"], "2025T002", "2025-03-01", "45233140-2", "Réfection de la voirie rue Exemple",
                   "85000", "30000000200012", "SIRET"),
            marche(siren["21231"], "2023F003", "2023-05-10", "30213100-6", "Ordinateurs portables", "42000.5",
                   "BE0123456789", "TVA"),
            marche(metropole, "2024M010", "2024-06-15", "45000000-7", "Construction d'un dépôt de bus", "3200000",
                   "40000000100019", "SIRET", autres=[("BE0123456789", "TVA"), ("FR40123456789", "TVA")], nombre="4"),
        ])
    with open(brutes / "S352" / "titulaires.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([
            list(TITULAIRE.values()),
            ["300000001", "O", "A", "5710", "TRANSPORTS URBAINS EXEMPLE", "", "ETI"],
            ["300000002", "O", "A", "1000", "", "", "PME"],
            ["400000001", "O", "A", "5710", "BTP NATIONAL EXEMPLE", "BNE", "GE"],
        ])

    # S353 balances comptables avec la présentation par fonction (fichiers tels que `proto/finances.py` les écrit ; celui
    # des balances avec la marque d'ordre des octets de l'export du portail). Dijon : charges, une atténuation, une
    # provision et une dotation d'ordre (jamais comptées), un équipement, la voirie communale ; un budget annexe de l'eau
    # (jamais compté). La métropole : transports et voirie, déchets ; son eau en budget annexe. Le Montbardois : déchets.
    # La région vote par fonction (chapitres 938 et 908, intérêts au chapitre 943, hors fonction). Le département :
    # voirie départementale. Montbard et le syndicat des eaux n'y figurent pas.
    from proto.finances import CHAMPS, ecrire_csv

    def balance(siren_, nom, ctype, fonction, compte, debit, ordre="0", credit="0", budget="1"):
        x = dict.fromkeys(CHAMPS, "") | {
            "exer": "2025", "ident": siren_ + budget.zfill(5), "lbudg": nom, "cbudg": budget, "ctype": ctype,
            "cstyp": "00", "nomen": "M57", "siren": siren_, "fonction": fonction, "compte": compte,
            "obnetdeb": debit, "oobdeb": ordre, "obnetcre": credit, "oobcre": "0"}
        return [x[c] for c in CHAMPS]

    d, m = siren["21231"], metropole
    (brutes / "S353").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S353" / "balances.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";", lineterminator="\n").writerows([
            CHAMPS,
            balance(d, "DIJON", "101", "020", "6064", "1000.0"),
            balance(d, "DIJON", "101", "020", "6419", "0.0", credit="10.0"),
            balance(d, "DIJON", "101", "213", "6067", "500.0"),
            balance(d, "DIJON", "101", "213", "2313", "300.0"),
            balance(d, "DIJON", "101", "01", "66111", "50.0"),
            balance(d, "DIJON", "101", "01", "6811", "200.0", ordre="200.0"),
            balance(d, "DIJON", "101", "01", "6815", "20.0"),
            balance(d, "DIJON", "101", "845", "615231", "100.0"),
            balance(d, "DIJON", "101", "", "1641", "999.0"),
            balance(d, "EAU DIJON", "410", "732", "6061", "999.0", budget="3"),
            balance(m, "DIJON METROPOLE", "405", "821", "6247", "2000.0"),
            balance(m, "DIJON METROPOLE", "405", "844", "2315", "700.0"),
            balance(m, "DIJON METROPOLE", "405", "721", "611", "400.0"),
            balance(m, "DIJON METROPOLE", "405", "020", "6411", "300.0"),
            balance(m, "EAU METROPOLE", "440", "732", "6061", "5000.0", budget="3"),
            balance(montbardois, "CC MONTBARDOIS", "403", "721", "611", "80.0"),
            balance("200053726", "REG BOURGOGNE FRANCHE COMTE", "301", "93821", "6247", "5000.0"),
            balance("200053726", "REG BOURGOGNE FRANCHE COMTE", "301", "90822", "2317", "1500.0"),
            balance("200053726", "REG BOURGOGNE FRANCHE COMTE", "301", "943", "66111", "70.0"),
            balance("222100018", "DEP COTE-D'OR", "201", "843", "615231", "3000.0"),
        ])
    ecrire_csv(brutes / "S353" / "fonctions.csv", ["code", "libelle", "supprime"], [
        ["0", "Services généraux", ""], ["01", "Opérations non ventilables", ""], ["02", "Administration générale", ""],
        ["020", "Administration générale de la collectivité", ""], ["1", "Sécurité", ""],
        ["2", "Enseignement, formation professionnelle et apprentissage", ""],
        ["21", "Enseignement du premier degré", ""], ["213", "Classes regroupées", ""],
        ["3", "Culture, vie sociale, jeunesse, sports et loisirs", ""], ["4", "Santé et action sociale", ""],
        ["5", "Aménagement des territoires et habitat", ""], ["55", "Habitat (Logement)", ""],
        ["6", "Action économique", ""], ["7", "Environnement", ""],
        ["72", "Actions en matière de déchets et de propreté urbaine", ""],
        ["721", "Collecte et traitement des déchets", ""], ["73", "Actions en matière de gestion des eaux", ""],
        ["731", "Politique de l'eau", ""], ["732", "Eau potable", ""], ["733", "Assainissement", ""],
        ["734", "Eaux pluviales", ""], ["735", "Lutte contre les inondations", ""], ["8", "Transports", ""],
        ["82", "Transports publics de voyageurs", ""], ["821", "Transport sur route", ""],
        ["822", "Transport ferroviaire", ""], ["84", "Voirie", ""], ["843", "Voirie départementale", ""],
        ["844", "Voirie métropolitaine", ""], ["845", "Voirie communale", ""]])

    # S354 taux du versement mobilité (fichiers tels que `proto/mobilite.py` les écrit, table mise à jour le 9 septembre
    # 2026). Dijon : un taux passé, l'actuel et un changement déjà publié. Les autres communes de la métropole à 2 %,
    # sauf la dernière, sans versement local. Le Montbardois sans versement local, l'une de ses communes absente de la
    # table. Le code d'une ancienne commune, resté ouvert, n'est jamais lu.
    vm = [["code_commune", "date_debut", "date_fin", "taux_vm", "taux_vma", "taux_vmr"],
          ["21231", "20080901", "20110930", "1.8", "", ""], ["21231", "20111001", "20251231", "2.0", "", ""],
          ["21231", "20260101", "20261231", "2.0", "", "0.15"], ["21231", "20270101", "", "2.2", "", "0.15"],
          ["21213", "20111001", "", "2.0", "", ""]]
    autres = [c for c in dijonnaises if c != "21231"]
    for c in autres[:-1]:
        vm += [[c, "20111001", "20251231", "2.0", "", ""], [c, "20260101", "", "2.0", "", "0.15"]]
    absente = [c for c in montbardoises if c != "21425"][-1]
    vm += [[c, "20260101", "", "", "", "0.15"] for c in [autres[-1], *(c for c in montbardoises if c != absente)]]
    (brutes / "S354").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S354" / "taux.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";", lineterminator="\n").writerows(vm)
    ecrire_csv(brutes / "S354" / "table.csv", ["jeu", "modifie_le"], [["table_taux_vmrr", "2026-09-09"]])

    # S358 établissements employeurs et effectifs salariés du secteur privé (Urssaf), par commune et activité, au
    # 31 décembre : Dijon (deux secteurs, une case vide une année : aucun établissement), Montbard (un secteur), et
    # l'ancien code d'une commune fusionnée, rattaché par la table de passage.
    annees_s358 = ["2019", "2020", "2024", "2025"]
    entete_s358 = ["secteur_na17", "secteur_na38", "code_departement", "code_epci", "code_commune", "code_ape"]
    entete_s358 += [f"{m}_{a}" for a in annees_s358 for m in ("nombre_d_etablissements", "effectifs_salaries")]
    s358 = [
        ["GZ Commerce", "GZ Commerce", "21", "242100410", "21231", "47.11F",
         "40", "900", "41", "910", "42", "950", "43", "960"],
        ["C1 Industries agro-alimentaires", "CA Industries agro-alimentaires", "21", "242100410", "21231", "10.71C",
         "5", "120", "", "", "6", "130", "6", "125"],
        ["C5 autres produits industriels", "CH Métallurgie", "21", "242101491", "21425", "24.20Z",
         "2", "700", "2", "690", "2", "620", "2", "600"],
    ]
    if anciens_codes:
        s358.append(["FZ Construction", "FZ Construction", "21", "242100410", anciens_codes[0], "43.21A",
                     "1", "4", "1", "5", "1", "6", "2", "7"])
    (brutes / "S358").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S358" / "urssaf_effectifs_commune_ape.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";", lineterminator="\n").writerows([entete_s358, *s358])

    # S359 inscrits à France Travail en catégories A, B, C (Dares), moyenne du 4e trimestre, arrondis à 5 : Dijon
    # (total, trois tranches d'âge, femmes, hommes), Montbard sous le seuil de diffusion du détail, l'ancien code d'une
    # commune fusionnée, et un 3e trimestre qui n'est pas celui de la série.
    s359 = []
    for annee, dijon, montbard in (("2019", 1200, 15), ("2024", 1100, 10), ("2025", 1150, 15)):
        s359 += [[f"{annee}-T4", "21231", "ABC", "Total", "Total", dijon],
                 [f"{annee}-T4", "21231", "ABC", "Total", "Moins de 25 ans", dijon // 5],
                 [f"{annee}-T4", "21231", "ABC", "Total", "De 25 à 49 ans", dijon // 2],
                 [f"{annee}-T4", "21231", "ABC", "Total", "50 ans et plus", dijon - dijon // 5 - dijon // 2],
                 [f"{annee}-T4", "21231", "ABC", "Femmes", "Total", dijon // 2],
                 [f"{annee}-T4", "21231", "ABC", "Hommes", "Total", dijon - dijon // 2],
                 [f"{annee}-T4", "21425", "ABC", "Total", "Total", montbard],
                 [f"{annee}-T4", "21425", "ABC", "Total", "Moins de 25 ans", 5]]
        if anciens_codes:
            s359.append([f"{annee}-T4", anciens_codes[0], "ABC", "Total", "Total", 5])
    s359.append(["2025-T3", "21231", "ABC", "Total", "Total", 9999])

    # S360 logements des bailleurs sociaux (RPLS), un par ligne : Dijon (25 logements, dont 10 en quartier prioritaire,
    # une maison, un sans étiquette énergie), Montbard sous le seuil de diffusion des répartitions (3 logements), et
    # l'ancien code d'une commune fusionnée.
    entete_s360 = ["DEPCOM", "NBPIECE", "PATRIMOINE", "ORIGINE", "FINAN_CODE", "FINAN_LIBELLE", "CONV", "DPEENERGIE",
                   "QPV_CODE", "TYPECONST_CODE"]
    s360 = []
    for i in range(25):
        s360.append(["21231", str(1 + i % 6), str(1970 + i * 2), "1" if i % 3 else "4",
                     *(["13", "PLUS/LLS dans les DOM"] if i % 2 else ["52", "HLM/O"]), "1",
                     "" if i == 0 else "ABCDEFG"[i % 7], "1" if i < 10 else "2", "I" if i == 24 else "C"])
    s360 += [["21425", "3", "2001", "1", "10", "PLA d'intégration/LLTS dans les DOM", "1", "D", "2", "C"]] * 3
    if anciens_codes:
        s360.append([anciens_codes[0], "2", "2019", "2", "14", "PLS/PPLS/PCLS/PLA CFF", "2", "C", "2", "I"])
    (brutes / "S360").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S360" / "rpls_logements.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, delimiter=";", lineterminator="\n").writerows([entete_s360, *s360])
    (brutes / "S359").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S359" / "dares_inscrits_france_travail_communes.csv", "w", newline="",
              encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";", lineterminator="\n").writerows(
            [["date", "code_commune", "categorie", "sexe", "tranche_d_age", "nombre_de_demandeurs_d_emploi"], *s359])

    # S363 taux votés (DGFiP) : Dijon et Montbard, trois exercices, taux d'ordures ménagères vide à Montbard.
    entete_s363 = ["exercice", "insee_com", "sirepci", "optepci", "e12vote", "e22", "e32vote", "e52", "e52a", "e52ggemapi",
                   "taux_global_tfb", "b12vote", "b22", "b32vote", "b52", "b52a", "b52ggemapi", "b12tafnb", "b32tafnb",
                   "taux_global_tfnb", "h12vote", "h22", "h32vote", "h52", "h52a", "h52ggemapi", "taux_global_th",
                   "taux_plein_teom", "thsurtaxrstau"]
    s363 = []
    for annee, epci_dijon, epci_montbard in (("2021", "0.612", "2.2"), ("2024", "1.41", "2.43"), ("2025", "1.41", "2.43")):
        s363 += [[annee, "21231", metropole, "FPU", "50.28", "0.0", epci_dijon, "0.355", "0.0", "0.0", "52.05", "92.79",
                  "0.0", "4.95", "0.927", "0.0", "0.0", "0.0", "37.47", "136.14", "23.89", "0.0", "9.17", "0.414", "0.0",
                  "0.0", "33.47", "6.4", ""],
                 [annee, "21425", "242101491", "FPU", "44.73", "0.0", epci_montbard, "0.0", "0.0", "0.419", "47.58", "80.87",
                  "0.0", "4.82", "0.0", "0.0", "0.895", "0.0", "37.47", "124.06", "23.69", "0.0", "2.1", "0.0", "0.0",
                  "0.374", "26.16", "", ""]]
    (brutes / "S363").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S363" / "dgfip_taux_fiscalite_particuliers.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";", lineterminator="\n").writerows([entete_s363, *s363])

    # S355 horaires des transports publics (fichiers tels que `proto/transports.py` les écrit), arrêts posés sur le
    # damier des contours. Un réseau urbain à Dijon et dans une autre commune de la métropole (un tramway, un bus, un
    # service spécial) ; un réseau régional à Dijon et à Montbard (une ligne à la demande), dont l'arrêt de Montbard
    # est à moins de 100 m de la limite de sa voisine ; les trains de la SNCF : deux points d'arrêt à la gare de Dijon
    # (une ligne sans nom), un à Montbard, un hors du département.
    def centre(code, dx=0.01, dy=0.01):
        i = pilote.index(code)
        return f"{47.0 + (i // cote) * 0.02 + dy:.6f}", f"{4.0 + (i % cote) * 0.02 + dx:.6f}"

    i_montbard = pilote.index("21425")
    bord = 0.0005 if i_montbard % cote else 0.0195  # près de la voisine de gauche, ou de droite en bord de damier
    urbain, regional, sncf = "gtfs-diviamobilites", "reseau-mobigo", "horaires-sncf"
    tp = brutes / "S355"
    ecrire_csv(tp / "reseaux.csv", ["reseau", "titre", "offre", "type_transport", "aom", "aom_siren", "aom_region",
                                    "licence", "page", "debut", "fin"], [
        [urbain, "Réseau urbain DiviaMobilités", "Divia", "Transport collectif urbain", "Dijon Métropole", metropole,
         "", "lov2", "https://transport.data.gouv.fr/datasets/gtfs-diviamobilites", "2026-01-01", "2027-01-31"],
        [regional, "Réseau interurbain Mobigo", "Mobigo", "Transport collectif régional",
         "Conseil régional de Bourgogne-Franche-Comté", "", "27", "lov2", "https://transport.data.gouv.fr/datasets/x",
         "2026-09-11", "2027-08-31"],
        [sncf, "Réseau SNCF TGV, Intercités et TER", "", "", "", "", "", "odc-odbl",
         "https://transport.data.gouv.fr/datasets/horaires-sncf", "2026-11-18", "2027-04-30"]])
    ecrire_csv(tp / "arrets.csv", ["reseau", "arret", "nom", "lat", "lon", "gare"], [
        [urbain, "u1", "Gare", *centre("21231"), ""], [urbain, "u2", "République", *centre("21231", 0.012), ""],
        [urbain, "u3", "Mairie", *centre(autres[0]), ""],
        [regional, "r1", "Dijon Gare", *centre("21231", 0.008), ""],
        [regional, "r2", "Gare routière", *centre("21425", bord), ""],
        [sncf, "StopPoint:OCETrain TER-87713040", "Dijon", *centre("21231", 0.009), "StopArea:OCE87713040"],
        [sncf, "StopPoint:OCETGV INOUI-87713040", "Dijon", *centre("21231", 0.009), "StopArea:OCE87713040"],
        [sncf, "StopPoint:OCETrain TER-87713412", "Montbard", *centre("21425"), "StopArea:OCE87713412"],
        [sncf, "StopPoint:OCETrain TER-87686006", "Paris Gare de Lyon", "48.844", "2.374", "StopArea:OCE87686006"]])
    ecrire_csv(tp / "lignes.csv", ["reseau", "ligne", "numero", "nom", "type", "transporteur"], [
        [urbain, "T1", "T1", "DIJON Gare <> QUETIGNY", "0", "KEOLIS DIJON"],
        [urbain, "L3", "L3", "Fontaine d'Ouche <> Epirey", "3", "KEOLIS DIJON"],
        [urbain, "99", "99", "Services speciaux", "3", "KEOLIS DIJON"],
        [regional, "120", "120", "DIJON - MONTBARD", "3", "MOBIGO 21"],
        [regional, "151", "151", "TAD SEMUR EN AUXOIS-MONTBARD", "715", "MOBIGO 21"],
        [sncf, "K5", "K5", "PARIS - DIJON", "2", "SNCF VOYAGEURS"],
        [sncf, "611A", "611A", "Paris - Besançon Viotte", "2", "SNCF VOYAGEURS"],
        [sncf, "INCONNU", "INCONNU", "-", "2", "OCEdefault"]])
    ecrire_csv(tp / "dessertes.csv", ["reseau", "arret", "ligne"], [
        [urbain, "u1", "T1"], [urbain, "u1", "99"], [urbain, "u2", "L3"], [urbain, "u3", "L3"],
        [regional, "r1", "120"], [regional, "r2", "120"], [regional, "r2", "151"],
        [sncf, "StopPoint:OCETrain TER-87713040", "K5"], [sncf, "StopPoint:OCETGV INOUI-87713040", "611A"],
        [sncf, "StopPoint:OCETGV INOUI-87713040", "INCONNU"], [sncf, "StopPoint:OCETrain TER-87713412", "K5"],
        [sncf, "StopPoint:OCETrain TER-87686006", "K5"]])

    # S349, S350 calques de la carte : images du service (estompage noir, ombre dans la transparence ; occupation du sol
    # aux couleurs de CORINE Land Cover, dont un pixel lissé et un pixel hors couverture). S351 carreaux de 200 m :
    # deux carreaux voisins à Dijon (l'un approché par l'INSEE), un dense, un carreau hors du département non gardé.
    from proto.raster import ecrire_png

    ecrire_png(brutes / "S349" / "estompage.png", 3, 2, 4, [bytes([0, 0, 0, 0, 0, 0, 0, 40, 0, 0, 0, 85]),
                                                         bytes([0, 0, 0, 10, 0, 0, 0, 0, 0, 0, 0, 20])])
    ecrire_png(brutes / "S350" / "occupation_du_sol.png", 3, 2, 4, [
        bytes([255, 0, 0, 255, 255, 255, 168, 255, 128, 255, 0, 255]),
        bytes([0, 204, 242, 255, 254, 255, 170, 255, 0, 0, 0, 0])])
    (brutes / "S351").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S351" / "carreaux_200m_21.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([
            ["idcar_200m", "i_est_200", "lcog_geo", "ind", "men"],
            ["CRS3035RES200mN2685000E3901400", "1", "21231", "3", "1.4"],
            ["CRS3035RES200mN2685000E3901600", "0", "21231", "180", "90"],
            ["CRS3035RES200mN2685200E3901400", "0", "2123121054", "450", "230"],
        ])

    # S356 plan (BD TOPO), lignes JSON telles que `proto/plan.py` les écrit, autour de Dijon : l'A31 en deux tronçons,
    # une rue nommée, le tramway, l'Ouche, le lac Kir, une zone industrielle et un quartier nommé.
    def objet(ident, champs, type_, coords):
        return json.dumps([ident, champs, type_, coords], ensure_ascii=False, separators=(",", ":"))

    def carre(x, y, c):
        return [[[x, y], [x + c, y], [x + c, y + c], [x, y + c], [x, y]]]

    plan_s356 = {
        "routes": [objet("r1", {"importance": "1", "cpx_numero": "A31", "nom_voie_ban_gauche": None}, "LineString",
                         [[848000, 6690000], [853000, 6690500]]),
                   objet("r2", {"importance": "1", "cpx_numero": "A31", "nom_voie_ban_gauche": None}, "LineString",
                         [[853000, 6690500], [860000, 6691000]]),
                   objet("r3", {"importance": "4", "cpx_numero": None, "nom_voie_ban_gauche": "Rue de la Liberté"},
                         "LineString", [[853500, 6689000], [853900, 6689100]])],
        "fer": [objet("f1", {"nature": "Tramway"}, "LineString", [[852000, 6688000], [855000, 6688500]])],
        "cours": [objet("c1", {"importance": "3", "toponyme": "L'Ouche"}, "LineString",
                        [[846000, 6687000], [852000, 6688200], [858000, 6687500]])],
        "plans": [objet("p1", {"nature": "Lac", "toponyme": "Lac Kir"}, "Polygon", carre(850000, 6689000, 600))],
        "zones": [objet("z1", {"categorie": "Industriel et commercial", "nature": "Zone industrielle",
                               "toponyme": "Zone de Cap Nord", "insee_commune": "21231"}, "Polygon",
                        carre(855000, 6692000, 800))],
        "habitat": [objet("h1", {"nature": "Quartier", "toponyme": "Les Grésilles", "importance": "3",
                                 "insee_commune": "21231"}, "Polygon", carre(854000, 6690000, 500))],
    }
    from proto.fichiers import ecrire_texte

    for nom, lignes in plan_s356.items():
        ecrire_texte(brutes / "S356" / f"{nom}.jsonl", "\n".join(sorted(lignes)) + "\n")

    # S015 grille de densité : niveaux tirés selon la population.
    (brutes / "S015").mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.append(["Grille communale de densité au 1er janvier 2026"])
    ws.append([])
    ws.append(["CODGEO", "LIBGEO", "DENS", "LIBDENS", "DENS7", "LIBDENS7"])
    for code, pop, _ in communes:
        n = 1 if pop > 50000 else 2 if pop > 15000 else 3 if pop > 5000 else 4 if pop > 2500 else \
            5 if pop > 800 else 6 if pop > 200 else 7
        ws.append([code, "x", min(3, (n + 1) // 2), "y", n, "z"])
    wb.save(brutes / "S015" / "fichier_diffusion_2026.xlsx")

    # S151 OFGL : export au format de data.ofgl.fr et association des champs.
    (brutes / "S151").mkdir(parents=True, exist_ok=True)
    with open(brutes / "S151" / "ofgl-base-communes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Exercice", "Code Insee 2024 Commune", "type_de_budget", "Agrégat", "Montant"])
        for code, pop, _ in communes:
            rec = pop * r.uniform(700, 1300)
            dep_f = rec * r.uniform(0.75, 0.95)
            epargne = rec - dep_f
            for agr, v in (("Dépenses de fonctionnement", dep_f), ("Recettes de fonctionnement", rec),
                           ("Epargne brute", epargne), ("Encours de dette", epargne * r.uniform(0, 12))):
                w.writerow(["2024", code, "Budget principal", agr, round(v, 2)])
                w.writerow(["2024", code, "Budget annexe", agr, 1.0])  # après le principal : ne doit pas le remplacer
                if code < "01100":  # avant une fusion, une commune actuelle porte plusieurs budgets principaux
                    w.writerow(["2023", code, "Budget principal", agr, 1.0])
                    w.writerow(["2023", code, "Budget principal", agr, 2.0])
    (brutes / "S151" / "champs.json").write_text(json.dumps(
        {"exercice": "Exercice", "code_commune": "Code Insee 2024 Commune", "agregat": "Agrégat", "montant": "Montant"},
        ensure_ascii=False), encoding="utf-8")

    # S369 et S370 OFGL : comptes propres des groupements (siège dans le département) et du département, au format de
    # data.ofgl.fr. Le premier groupement du référentiel n'y est pas (siège hors du département).
    agregats_ofgl = ("Dépenses de fonctionnement", "Recettes de fonctionnement", "Epargne brute", "Encours de dette")
    groupements = sorted({e for e in epci.values() if e})[1:]
    for sid, jeu, entete_code, budgets in (
            ("S369", "ofgl-base-gfp", "epci_code", [(e, 5_000_000 + 1_000_000 * i) for i, e in enumerate(groupements)]),
            ("S370", "ofgl-base-departements", "dep_code", [("21", 560_000_000)])):
        (brutes / sid).mkdir(parents=True, exist_ok=True)
        with open(brutes / sid / f"{jeu}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";", lineterminator="\n")
            dep = ["dep_code"] if sid == "S369" else []
            w.writerow(["exer", entete_code, *dep, "type_de_budget", "agregat", "montant"])
            for code, depenses in budgets:
                for annee, k in (("2024", 1.0), ("2025", 1.02)):
                    for agr, v in zip(agregats_ofgl, (depenses * k, depenses * k * 1.1, depenses * k * 0.1,
                                                      depenses * 0.4), strict=True):
                        w.writerow([annee, code, *(["21"] * len(dep)), "Budget principal", agr, round(v, 2)])
                        w.writerow([annee, code, *(["21"] * len(dep)), "Budget annexe", agr, 1.0])  # jamais lu
        champs = {"exercice": "exer", "departement": "dep_code", "agregat": "agregat", "montant": "montant"}
        (brutes / sid / "champs.json").write_text(json.dumps(
            champs | ({"siren_epci": "epci_code"} if sid == "S369" else {}), ensure_ascii=False), encoding="utf-8")

    # S371 Flores, sphères de l'économie : salariés et établissements employeurs de chaque commune du département (une
    # sur deux sous le seuil des répartitions, Dijon toujours au-dessus), de chaque groupement, du département et de la
    # France.
    lignes_s371 = []
    cibles = [("COM", c, 40 if i % 2 or c == "21231" else 12) for i, c in enumerate(pilote)]
    cibles += [("EPCI", e, 400) for e in sorted({e for e in epci.values() if e})]
    cibles += [("DEP", "21", 5000), ("FRANCE", "F", 900000)]
    for objet, code, n in cibles:
        for sphere, part in (("PRESENTIAL", 0.75), ("PRODUCTIVE", 0.25)):
            for forme, k in (("1T9X7", 1.0), ("1T4", 0.3), ("5T9X7", 0.7)):
                lignes_s371.append([code, objet, "A", sphere, forme, "EMPL3112", "A", "2024", round(n * part * k)])
                lignes_s371.append([code, objet, "A", sphere, forme, "UNIT_LOC", "A", "2024",
                                    max(1, round(n * part * k / 10))])
    _melodi(brutes / "S371", "DS_FLORES_ECONOMIC_SPHERE",
            ["GEO", "GEO_OBJECT", "FREQ", "ECONOMIC_SPHERE", "LEGAL_FORM_WITH_PUBLIC", "FLORES_MEASURE", "OBS_STATUS",
             "TIME_PERIOD", "OBS_VALUE"], lignes_s371)

    # S372 BODACC : annonces réduites, telles que `proto/procedures.py` les écrit. Un redressement et une liquidation
    # d'entreprises dont le siège est à Dijon (répertoire SIRENE ci-dessus), une liquidation sans numéro SIREN (le
    # département seulement), un rectificatif et une clôture jamais comptés.
    (brutes / "S372").mkdir(parents=True, exist_ok=True)
    ouverture = "Jugement d'ouverture"
    with open(brutes / "S372" / "procedures_collectives.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["identifiant", "parution", "type_avis", "siren", "famille", "nature", "date_jugement"])
        w.writerows([
            ["A1", "2008-01-06", "annonce", "", "Avis de dépôt", "Dépôt de l'état des créances", ""],
            ["A2", "2024-05-02", "annonce", "300000001", ouverture,
             "Jugement d'ouverture d'une procédure de redressement judiciaire", "2024-04-10"],
            ["A3", "2025-06-02", "annonce", "300000002", ouverture, "Jugement d'ouverture de liquidation judiciaire",
             "2025-05-12"],
            ["A4", "2025-06-09", "rectificatif", "300000002", ouverture,
             "Jugement d'ouverture de liquidation judiciaire", "2025-05-12"],
            ["A5", "2025-09-01", "annonce", "", ouverture, "Jugement d'ouverture de liquidation judiciaire",
             "2025-08-20"],
            ["A6", "2026-03-02", "annonce", "300000001", "Jugement de clôture",
             "Jugement de clôture pour insuffisance d'actif", "2026-02-15"],
        ])

    # S209 DETR et DSIL : deux fichiers annuels, dont des bénéficiaires sous un ancien code (table de passage).
    (brutes / "S209").mkdir(parents=True, exist_ok=True)
    codes = [c for c, p, _ in communes if p > 150]
    for annee in (2024, 2025):
        with open(brutes / "S209" / f"detr_{annee}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["Exercice", "dispositif", "beneficiaire_code_insee", "beneficiaire_id", "intitule",
                        "cout_ht", "subvention", "taux"])
            for code in r.sample(codes, 4000) + r.sample(anciens_codes, 50):
                cout = round(r.uniform(20_000, 900_000))
                w.writerow([annee, r.choice(["DETR", "DSIL"]), code, code, "Projet", cout, round(cout * 0.3), 30])
    # Projets portés par une intercommunalité : SIREN et département du bénéficiaire, sans code de commune.
    with open(brutes / "S209" / "detr_groupements.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, delimiter=";").writerows([
            ["Exercice", "dispositif", "beneficiaire_code_insee", "beneficiaire_id", "intitule", "cout_ht", "subvention",
             "taux", "beneficiaire_siren", "beneficiaire_dep", "beneficiaire_nom"],
            ["2025", "DSIL", "", "", "Mise en accessibilité de 20 arrêts de bus", "520000", "260000,0", "50",
             "242100410", "021", "DIJON METROPOLE"],
            ["2025", "DSIL", "", "", "Extension du cimetière intercommunal", "820000", "410000,0", "50", "242100410",
             "021", "DIJON METROPOLE"],
        ])
