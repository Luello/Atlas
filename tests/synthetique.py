"""Jeux de données SYNTHÉTIQUES pour les tests de la chaîne.

Ils reproduisent la FORME des fichiers des producteurs (format long de Melodi, colonnes de LOVAC,
classeurs de la DREES et de l'INSEE, export de data.ofgl.fr, fichiers DETR et DSIL) avec des valeurs
tirées au hasard, à graine fixe. Ils servent à tester les règles et la reproductibilité ;
ils ne doivent jamais être publiés ni lus comme des données réelles.
"""

from __future__ import annotations

import csv
import gzip
import json
import math
import random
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


def generer(brutes: Path, communes: list[tuple[str, int, str]], anciens_codes: list[str]) -> None:
    """`communes` : (code, population, département) pour toutes les communes de France."""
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
                [code, "COM", "2023", "POP", "1", "Y_GE15", "_T", "_T", actifs]]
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

    # S065 recensement, logements par catégorie.
    lignes = []
    for code, pop, _ in communes:
        tot = max(1, round(pop * r.uniform(0.45, 0.7)))
        sec = round(tot * r.uniform(0.01, 0.3))
        vac = round(tot * r.uniform(0.03, 0.15))
        for ocs, v in (("_T", tot), ("DW_MAIN", tot - sec - vac), ("DW_SEC_DW_OCC", sec), ("DW_VAC", vac)):
            lignes.append([code, "COM", "2023", "DWELLINGS", ocs, "_T", *["_T"] * 7, v])
    _melodi(brutes / "S065", "DS_RP_LOGEMENT_PRINC",
            ["GEO", "GEO_OBJECT", "TIME_PERIOD", "RP_MEASURE", "OCS", "TDW", "L_STAY", "CARS", "CARPARK", "NOR", "TSH",
             "BUILD_END", "NRG_SRC", "OBS_VALUE"], lignes)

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
        w.writerow(["idcom", "idcomtxt", *flux, "naf11art25", "naf11art21", "naf21art25"])  # cumuls de même forme
        for code, pop, _ in communes:
            valeurs = [round(pop * r.uniform(0, 4)) for _ in flux]
            w.writerow([code, "x", *valeurs, sum(valeurs), sum(valeurs[:10]), sum(valeurs[10:])])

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
    (brutes / "S002").mkdir(parents=True, exist_ok=True)
    with gzip.open(brutes / "S002" / "communes-100m.geojson.gz", "wt", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": entites}, f)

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
