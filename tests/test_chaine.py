"""Tests de bout en bout sur les sources synthétiques (voir tests/synthetique.py)."""

import json

import pytest

from proto import empreintes, indicateurs, publication
from proto.config import CONFIG
from proto.controles import controler


def etat(con, ind, code):
    return con.execute("SELECT etat, valeur, fiabilite, raisons FROM valeurs WHERE type = 'commune' "
                       "AND indicateur = ? AND code = ?", [ind, code]).fetchone()


def test_verification_tout_au_vert(chaine):
    pas_ok = chaine.execute("SELECT source, cle, detail FROM verif WHERE statut <> 'ok'").fetchall()
    assert pas_ok == []


def test_population_reelle_de_montbard(chaine):
    assert etat(chaine, "D01", "21425")[1] == 4639


def test_secret_filosofi_repris_tel_quel(chaine):
    petite = chaine.execute("SELECT code FROM ref_communes WHERE population < 100 LIMIT 1").fetchone()[0]
    assert etat(chaine, "R01", petite)[0] == "secret"
    moyenne = chaine.execute("SELECT code FROM ref_communes WHERE population BETWEEN 200 AND 900 LIMIT 1").fetchone()[0]
    assert etat(chaine, "R02", moyenne)[0] == "secret"
    assert etat(chaine, "R01", moyenne)[0] == "valeur"


def test_absence_lovac_signifie_secret_et_absence_bpe_signifie_zero(chaine):
    absent_lovac = chaine.execute("""SELECT code FROM ref_communes WHERE population < 20 LIMIT 1""").fetchone()[0]
    assert etat(chaine, "L02", absent_lovac)[0] == "secret"
    sans_bpe = chaine.execute("SELECT code FROM ref_communes WHERE population < 60 LIMIT 1").fetchone()[0]
    assert etat(chaine, "Q01", sans_bpe)[0] == "zero"


def test_rg41_petits_effectifs_declasses(chaine):
    n = chaine.execute("""SELECT count(*) FROM valeurs WHERE indicateur = 'D04' AND effectif < 200
                          AND etat = 'valeur' AND fiabilite <> 'C'""").fetchone()[0]
    assert n == 0


def test_reference_epci_recalculee_et_couverture_dite(chaine):
    # L02 : les communes sous le seuil de secret manquent ; la valeur d'EPCI le dit.
    r = chaine.execute("""SELECT raisons FROM valeurs WHERE type = 'epci' AND indicateur = 'L02'
                          AND raisons LIKE '%calculée sur%' LIMIT 1""").fetchone()
    assert r is not None
    # Ratio recalculé : somme des numérateurs / somme des dénominateurs (RG10), pas une moyenne de taux.
    num, den, val = chaine.execute("""SELECT num, den, valeur FROM references_terr
                                      WHERE indicateur = 'D04' AND niveau = 'departement' AND code = '21'""").fetchone()
    assert abs(val - num / den * 100) < 1e-9


def test_table_de_passage_rattache_les_anciens_codes(chaine):
    n, _ = chaine.execute("SELECT non_rattaches, exemples FROM controle_passage_S209").fetchone()
    assert n == 0


def test_h4_groupes_de_30(chaine):
    from proto.controles import controle_h4
    rapport = controle_h4(chaine)
    assert rapport["detail"], "aucun indicateur comparable"
    for d in rapport["detail"]:
        assert d["part"] >= 0.95, d


def test_points_signales_trois_au_plus_et_jamais_pour_un_indicateur_neutre(chaine):
    par_famille = "SELECT max(n) FROM (SELECT code, famille, count(*) n FROM points GROUP BY ALL)"
    assert chaine.execute(par_famille).fetchone()[0] <= 3
    neutres = chaine.execute("SELECT count(*) FROM points WHERE indicateur IN ('D01', 'D02', 'D04', 'D05')").fetchone()[0]
    assert neutres == 0
    textes = [t for (t,) in chaine.execute("SELECT texte FROM points").fetchall()]
    assert not any("alerte" in t.lower() for t in textes)


def test_fiche_publiee_de_montbard(chaine):
    fiche = json.loads((CONFIG.sorties / "site" / "communes" / "21425-montbard.json").read_text(encoding="utf-8"))
    assert fiche["cartouche"]["population_texte"] == "4 639"
    assert [e["niveau"] for e in fiche["fil"]] == ["france", "region", "departement", "epci", "commune"]
    assert fiche["epci"]["nom"] == "CC du Montbardois"
    ids = [b["id"] for b in fiche["indicateurs"]]
    assert ids[0] == "D01" and len(ids) == len(set(ids))
    for b in fiche["indicateurs"]:
        assert b["etat"] in ("valeur", "zero", "secret", "non_diffuse_maille", "hors_couverture",
                             "pas_encore_disponible", "sans_objet")
        if b["etat"] not in ("valeur", "zero"):
            assert b["valeur"] is None and b["phrase_etat"]


def test_liste_epci_par_ordre_alphabetique(chaine):
    fiche = json.loads((CONFIG.sorties / "site" / "intercommunalites" / "242101491-cc-du-montbardois.json")
                       .read_text(encoding="utf-8"))
    noms = [c["nom"] for c in fiche["communes"]]
    assert noms == sorted(noms)


def test_h1_deux_publications_identiques(chaine):
    avant = empreintes.empreintes(CONFIG.sorties / "site")
    publication.publier(chaine)
    apres = empreintes.empreintes(CONFIG.sorties / "site")
    assert avant == apres


def test_population_epci_du_meme_millesime_que_les_communes(chaine):
    """Le paquet Etalab porte des populations d'EPCI d'un millésime antérieur ; on recalcule (RG10)."""
    ecarts = chaine.execute("""SELECT count(*) FROM ref_epci e
        JOIN (SELECT epci, sum(population) p FROM ref_communes GROUP BY 1) c ON c.epci = e.code
        WHERE e.population <> c.p""").fetchone()[0]
    assert ecarts == 0
    fiche = json.loads((CONFIG.sorties / "site" / "intercommunalites" / "242101491-cc-du-montbardois.json")
                       .read_text(encoding="utf-8"))
    d01 = next(b for b in fiche["indicateurs"] if b["id"] == "D01")
    assert fiche["cartouche"]["population"] == d01["valeur"]


def test_classeur_de_relecture_experte(chaine, tmp_path):
    from openpyxl import load_workbook

    from proto import relecture
    chemin = relecture.produire(chaine, tmp_path / "relecture.xlsx")
    wb = load_workbook(chemin)
    assert wb.sheetnames == ["Consignes", "Points", "Points manquants", "Communes"]
    assert wb["Communes"].max_row == 21  # en-tête + 20 communes de l'échantillon
    points = wb["Points"]
    assert [c.value for c in points[1]][-2:] == ["Avis", "Commentaire"]
    assert points.data_validations.dataValidation, "la colonne Avis propose une liste"
    assert all("alerte" not in str(r[5]).lower() for r in points.iter_rows(min_row=2, values_only=True))


def test_anciennes_communes_recherchables_et_renvoyees(chaine):
    """RG06 : Crimolois, commune déléguée, mène à Neuilly-Crimolois, qui la mentionne."""
    index = json.loads((CONFIG.sorties / "site" / "index.json").read_text(encoding="utf-8"))
    crimolois = next(e for e in index if e["t"] == "ancienne" and e["n"] == "Crimolois")
    assert crimolois["s"] == "21452-neuilly-crimolois" and crimolois["a"] == "Neuilly-Crimolois"
    fiche = json.loads((CONFIG.sorties / "site" / "communes" / "21452-neuilly-crimolois.json").read_text(encoding="utf-8"))
    assert "Crimolois" in [a["nom"] for a in fiche["cartouche"]["anciennes"]]


def test_portrait_socle_fixe(chaine):
    from proto.publication import SOCLE_PORTRAIT
    fiche = json.loads((CONFIG.sorties / "site" / "communes" / "21425-montbard.json").read_text(encoding="utf-8"))
    ids = [c["id"] for c in fiche["portrait"]]
    assert ids[:len(SOCLE_PORTRAIT)] == SOCLE_PORTRAIT and len(ids) <= len(SOCLE_PORTRAIT) + 2
    population = fiche["portrait"][0]
    assert population["evolution_texte"], "la population porte son évolution"
    hors_prototype = [c for c in fiche["portrait"] if not c["ancre"]]
    assert all(c["etat"] == "pas_encore_disponible" for c in hors_prototype)


def test_groupe_publie_alphabetique_sans_valeur(chaine):
    fiche = json.loads((CONFIG.sorties / "site" / "communes" / "21425-montbard.json").read_text(encoding="utf-8"))
    groupe = json.loads((CONFIG.sorties / "site" / "groupes" / f"{fiche['groupe_lien']}.json").read_text(encoding="utf-8"))
    noms = [m["nom"] for m in groupe["membres"]]
    assert "Montbard" in noms and noms == sorted(noms) and groupe["taille"] == fiche["groupe_taille"] >= 30
    assert all(set(m) == {"code", "nom", "departement", "slug"} for m in groupe["membres"]), "aucune valeur publiée"


def test_date_de_mise_a_jour_tiree_du_verrou(chaine):
    meta = json.loads((CONFIG.sorties / "site" / "meta.json").read_text(encoding="utf-8"))
    fiche = json.loads((CONFIG.sorties / "site" / "communes" / "21425-montbard.json").read_text(encoding="utf-8"))
    assert fiche["cartouche"]["mise_a_jour"] == meta["mise_a_jour"]
    assert meta["mise_a_jour"] is None or len(meta["mise_a_jour"]) == 10


def test_raisons_en_clair_sans_code_de_regle(chaine):
    import re
    for f in (CONFIG.sorties / "site" / "communes").glob("*.json"):
        for b in json.loads(f.read_text(encoding="utf-8"))["indicateurs"]:
            assert not any(re.search(r"\(RG\d+\)", r) for r in b["raisons"]), (f.name, b["id"], b["raisons"])


def valeur(chaine, code, indicateur):
    return chaine.execute("SELECT periode, valeur, numerateur, denominateur FROM valeurs "
                          "WHERE type = 'commune' AND code = ? AND indicateur = ?", [code, indicateur]).fetchone()


def test_mesure_additionnant_plusieurs_ages(chaine):
    total, age = chaine.execute("""SELECT sum(TRY_CAST(OBS_VALUE AS DOUBLE)) FILTER (AGE IN ('Y75', 'Y_GE100')),
                                          count(DISTINCT AGE) FROM brut_S023 WHERE GEO = '21425'""").fetchone()
    assert age == 5 and valeur(chaine, "21425", "D04")[2] == total


def test_total_bpe_sans_les_totaux_par_domaine(chaine):
    total = chaine.execute("""SELECT OBS_VALUE FROM brut_S085 WHERE GEO = '21425' AND FACILITY_DOM = '_T'""").fetchone()[0]
    assert valeur(chaine, "21425", "Q01")[2] == float(total)


def test_budget_principal_seul_et_doublons_d_avant_fusion_ignores(chaine):
    assert valeur(chaine, "21425", "FI1")[2] > 1
    assert chaine.execute("SELECT DISTINCT statut FROM verif WHERE source = 'S151'").fetchall() == [("ok",)]


def test_consommation_d_espaces_sans_les_cumuls(chaine):
    somme = chaine.execute(f"""SELECT {" + ".join(f"naf{a}art{a + 1}::DOUBLE" for a in range(11, 25))}
                               FROM brut_S077 WHERE idcom = '21425'""").fetchone()[0]
    assert valeur(chaine, "21425", "F01")[2] == pytest.approx(somme / 10_000)  # fichier en m²
    assert valeur(chaine, "21425", "F01")[0] == "2011-2025"


def test_apl_derniere_feuille_tous_ages_de_medecins(chaine):
    periode, v, *_ = valeur(chaine, "21425", "S01")
    assert periode == "2024" and v < 7


def test_lovac_en_cp1252_avec_son_millesime(chaine):
    assert chaine.execute("SELECT count(*) FROM brut_S066 WHERE LIBGEO_26 = 'Côte-d''Or'").fetchone()[0] > 0
    assert chaine.execute("SELECT DISTINCT periode FROM valeurs WHERE type = 'commune' AND indicateur = 'L02' "
                          "AND etat = 'valeur'"
                          ).fetchall() == [("2026",)]


def test_h3_controle_aussi_la_serie_2017(chaine):
    rapport = controler(chaine)["H3"]
    serie = [t for t in rapport["totaux"] if t["territoire"].endswith("(2017)")]
    assert len(serie) >= 100 and all(t["conforme"] for t in serie)


def test_indicateur_sans_aucune_valeur_n_est_pas_hors_du_champ(monkeypatch):
    monkeypatch.setitem(indicateurs.CALCULS, "evolution", lambda *_: {})
    assert indicateurs.lire_donnees(None, {"calcul": {"type": "evolution"}})[0] == {}
    assert indicateurs.lire_donnees(None, {"calcul": {"type": "evolution"}})[1]


def test_source_non_acquise_n_arrete_pas_la_chaine():
    """Intégration continue : seul le référentiel est acquis. Chaque indicateur tiré d'une source absente est « pas
    encore disponible », avec sa raison, au lieu d'arrêter la chaîne sur une table manquante."""
    import duckdb

    con = duckdb.connect()
    avec_source = {k: d for k, d in indicateurs.definitions().items() if d["calcul"].get("source")}
    assert len(avec_source) > 10
    for ind, d in avec_source.items():
        donnees, raison = indicateurs.lire_donnees(con, d)
        assert donnees == {} and "non acquis" in raison, ind


def test_soldes_et_moyennes_verifient_la_source_avant_de_la_lire():
    """Fichier chargé mais mesures non vérifiées : raison en clair, pas d'erreur sur une colonne absente."""
    import duckdb

    from proto.chargement import table_brute

    con = duckdb.connect()
    con.execute("CREATE TABLE verif (source VARCHAR, cle VARCHAR, statut VARCHAR, resolu VARCHAR, detail VARCHAR)")
    cibles = {k: d for k, d in indicateurs.definitions().items()
              if d["calcul"]["type"] in ("soldes", "moyenne_periodes")}
    assert cibles
    for ind, d in cibles.items():
        con.execute(f"CREATE OR REPLACE TABLE {table_brute(d['calcul']['source'])} (x INTEGER)")
        donnees, raison = indicateurs.lire_donnees(con, d)
        assert donnees == {} and "non vérifiée" in raison, ind


def test_lot_menages_risques_et_sru(chaine):
    """Comptage d'arrêtés distincts, taux SRU repris tel quel, moyenne de naissances sur trois ans."""
    valeurs = {(r[0], r[1]): r[2:] for r in chaine.execute(
        "SELECT indicateur, code, valeur, etat FROM valeurs WHERE type = 'commune'").fetchall()}
    # Un arrêté portant deux périls ne compte qu'une fois ; une commune sans arrêté vaut zéro, pas un secret.
    en1 = [v for (i, _), v in valeurs.items() if i == "EN1"]
    assert all(v[0] in (0, 1, 2, 3) for v in en1) and any(v[1] == "zero" for v in en1)
    # SRU : une commune absente du fichier est hors du champ ; « Pas d'inventaire » n'est pas un taux.
    l04 = [v for (i, _), v in valeurs.items() if i == "L04"]
    assert any(v[1] == "valeur" for v in l04) and any(v[1] == "hors_couverture" for v in l04)
    assert all(v[0] is None or 0 <= v[0] <= 100 for v in l04)
    d06 = [v[0] for (i, _), v in valeurs.items() if i == "D06" and v[0] is not None]
    assert d06 and all(x >= 0 for x in d06)
    raison = chaine.execute("SELECT raisons FROM valeurs WHERE indicateur = 'L04' AND etat = 'hors_couverture' "
                            "LIMIT 1").fetchone()[0]
    assert "SRU" in str(raison)


def test_lot_energie_fibre_construction_soldes(chaine):
    v = {(r[0], r[1]): r[2:] for r in chaine.execute(
        "SELECT indicateur, code, valeur, etat, numerateur, denominateur, periode FROM valeurs "
        "WHERE type = 'commune'").fetchall()}
    # NR2 : solaire et éolien comptés, thermique et pompage-turbinage exclus, absence = zéro.
    nr2 = [x for (i, _), x in v.items() if i == "NR2"]
    assert any(x[1] == "zero" for x in nr2)
    for (i, code), x in v.items():
        if i == "NR2" and x[0]:
            attendu = chaine.execute(
                """SELECT sum(TRY_CAST(puismaxinstallee AS DOUBLE)) / 1000 FROM brut_S135 WHERE codeinseecommune = ?
                   AND codefiliere IN ('SOLAI', 'EOLIE', 'HYDLQ', 'BIOEN', 'GEOTH', 'MARIN')
                   AND codetechnologie <> 'PPG.T'""", [code]).fetchone()[0]
            assert abs(x[0] - attendu) < 1e-9
    # N01 : Paris additionne ses arrondissements (1 000 + 3 000 locaux).
    paris = v.get(("N01", "75056"))
    assert paris and paris[3] == 4000 and abs(paris[0] - 3890 / 4000 * 100) < 1e-9
    # L03 : la dernière année sans mises en chantier est écartée.
    assert {x[4] for (i, _), x in v.items() if i == "L03" and x[0] is not None} == {"2022-2024"}
    # D03 : les deux composantes s'additionnent en variation totale.
    for code in ("21425", "21231"):
        n, m = v[("D03N", code)], v[("D03M", code)]
        pop = dict(chaine.execute("SELECT TIME_PERIOD, TRY_CAST(OBS_VALUE AS DOUBLE) FROM brut_S025 WHERE GEO = ? "
                                  "AND RP_MEASURE = 'POP'", [code]).fetchall())
        assert abs(n[2] + m[2] - (pop["2023"] - pop["2017"])) < 1e-6
    # NR1 : résidentiel seul ; la ligne agricole secrète ne rend pas la valeur secrète.
    assert all(x[1] in ("valeur", "zero") for (i, c), x in v.items() if i == "NR1" and c.startswith("21"))
    # L05 : Alsace-Moselle hors du champ, avec sa raison.
    raison = chaine.execute("SELECT raisons FROM valeurs WHERE indicateur = 'L05' AND code LIKE '67%' LIMIT 1").fetchone()
    assert raison is None or "Alsace-Moselle" in raison[0]
    # Une commune sans vente de maison n'a pas un prix nul : elle est absente.
    assert not chaine.execute("SELECT count(*) FROM valeurs WHERE indicateur = 'L05' AND etat = 'zero'").fetchone()[0]


def test_lot_rsa_ecoles_friches(chaine):
    v = {(r[0], r[1]): r[2:] for r in chaine.execute(
        "SELECT indicateur, code, valeur, etat, numerateur, denominateur, periode, raisons FROM valeurs "
        "WHERE type = 'commune'").fetchall()}
    # R05 : dernier décembre, rapporté aux résidences principales ; Paris additionne ses arrondissements.
    paris = v[("R05", "75056")]
    assert paris[2] == 1000 and paris[4] == "2024"
    assert {x[4] for (i, _), x in v.items() if i == "R05" and x[0] is not None} == {"2024"}
    absentes = [x for (i, _), x in v.items() if i == "R05" and x[1] == "hors_couverture"]
    assert absentes and all("Cnaf" in x[5] for x in absentes)
    # ED1 : commune de l'annuaire, pas le code postal ; l'école absente de l'annuaire n'est pas comptée.
    ecoles = dict(chaine.execute("""SELECT a.code_commune, sum(TRY_CAST(e.nombre_total_eleves AS DOUBLE))
        FROM brut_S106 e JOIN brut_S105 a ON a.identifiant_de_l_etablissement = e.numero_ecole
        WHERE e.rentree_scolaire = '2025' GROUP BY 1""").fetchall())
    for (i, code), x in v.items():
        if i == "ED1":
            assert x[0] == ecoles.get(code, 0.0)
    assert ("ED1", "21000") not in v or v[("ED1", "21000")][0] in (0, ecoles.get("21000"))
    # F04 : friches qualifiées seules (une sur deux des statuts du fichier), absence = zéro, année d'identification.
    qualifiees = dict(chaine.execute("""SELECT comm_insee, count(*) FROM brut_S079
        WHERE site_statut IN ('friche sans projet', 'friche avec projet') GROUP BY 1""").fetchall())
    for (i, code), x in v.items():
        if i == "F04":
            assert x[0] == qualifiees.get(code, 0) and (x[0] or x[1] == "zero")
    assert {x[4] for (i, _), x in v.items() if i == "F04"} == {"2025"}
    # Une valeur d'intercommunalité a la période de ses communes : sa phrase cite l'année.
    periodes = {r[0] for r in chaine.execute(
        "SELECT periode FROM valeurs WHERE type = 'epci' AND indicateur IN ('R05', 'ED1') AND etat = 'valeur'").fetchall()}
    assert periodes <= {"2024", "2025"} and periodes


def test_lot_revenu_fiscal_et_dpe(chaine):
    v = {(r[0], r[1]): r[2:] for r in chaine.execute(
        "SELECT indicateur, code, valeur, etat, numerateur, denominateur, periode FROM valeurs "
        "WHERE type = 'commune'").fetchall()}
    # R03 : revenu fiscal (en milliers d'euros) sur foyers ; millésime lu dans le titre de la ressource.
    ircom = {r[0]: r[1:] for r in chaine.execute(
        "SELECT code_commune, TRY_CAST(revenu_fiscal AS DOUBLE), TRY_CAST(foyers AS DOUBLE), foyers_imposes "
        "FROM brut_S210 WHERE tranche = 'Total' AND code_commune <> ''").fetchall()}
    assert "21999" not in ircom and not any(c.startswith("B3") for c in ircom)  # régional et non-résidents ignorés
    for code in ("21425", "21231"):
        rf, foyers, _ = ircom[code]
        assert abs(v[("R03", code)][0] - rf * 1000 / foyers) < 1e-6
    # R03I : « n.c. » rend la commune secrète, jamais nulle.
    nc = [c for c, x in ircom.items() if x[2] == "n.c."]
    assert nc and all(v[("R03I", c)][1] == "secret" for c in nc if ("R03I", c) in v)
    assert not any(x[1] == "zero" for (i, _), x in v.items() if i == "R03I")
    # L06 : le DPE remplacé n'est pas compté ; une commune sans DPE est hors du champ.
    for code in ("21425", "21231"):
        n = chaine.execute("SELECT count(*), count(*) FILTER (WHERE etiquette_dpe IN ('F', 'G')) FROM brut_S071 "
                           "WHERE code_insee_ban = ? AND numero_dpe NOT IN (SELECT numero_dpe_remplace FROM brut_S071 "
                           "WHERE numero_dpe_remplace <> '')", [code]).fetchone()
        assert v[("L06", code)][3] == n[0] and abs(v[("L06", code)][0] - n[1] / n[0] * 100) < 1e-9
    assert any(x[1] == "hors_couverture" for (i, _), x in v.items() if i == "L06")


def test_participation_aux_municipales(chaine):
    v = {r[0]: r[1:] for r in chaine.execute(
        "SELECT code, valeur, etat, periode, raisons FROM valeurs WHERE type = 'commune' AND indicateur = 'A01'"
    ).fetchall()}
    inscrits, votants = chaine.execute(
        "SELECT TRY_CAST(Inscrits AS DOUBLE), TRY_CAST(Votants AS DOUBLE) FROM brut_S308 WHERE \"Code commune\" = '21425'"
    ).fetchone()
    assert abs(v["21425"][0] - votants / inscrits * 100) < 1e-9
    absentes = [x for x in v.values() if x[1] == "hors_couverture"]
    assert absentes and all("premier tour" in x[3] for x in absentes)
    # Ni nuance ni candidat chargés.
    assert {r[0] for r in chaine.execute("DESCRIBE brut_S308").fetchall()} <= {"Code commune", "Inscrits", "Votants"}
