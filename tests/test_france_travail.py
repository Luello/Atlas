"""Inscrits à France Travail par commune (Dares, S359), sur un entrepôt fictif en mémoire."""

import re

import duckdb

from proto.config import CONFIG
from proto.vues.base import Portee, Territoire
from proto.vues.economie import AGES_DARES, vues_demandeurs

PORTEE = Portee(
    communes=[Territoire("commune", "99001", "A"), Territoire("commune", "99002", "B"),
              Territoire("commune", "99003", "C")],
    epci=[Territoire("epci", "E1", "Communauté")],
    departement=Territoire("departement", "99", "Département"),
    membres={"E1": ["99001", "99002", "99003"]},
    population={},
)


def _entrepot(lignes: list[tuple]) -> duckdb.DuckDBPyConnection:
    """Une ligne : (date, commune, sexe, tranche d'âge, nombre), catégorie ABC."""
    con = duckdb.connect()
    con.execute("CREATE TABLE ref_passage (ancien_code VARCHAR, code VARCHAR)")
    con.execute("INSERT INTO ref_passage VALUES ('99009', '99001')")
    con.execute("CREATE TABLE brut_S359 (date VARCHAR, code_commune VARCHAR, categorie VARCHAR, sexe VARCHAR, "
                "tranche_d_age VARCHAR, nombre_de_demandeurs_d_emploi BIGINT)")
    for date, commune, sexe, age, n in lignes:
        con.execute("INSERT INTO brut_S359 VALUES (?, ?, 'ABC', ?, ?, ?)", [date, commune, sexe, age, n])
    return con


def _commune(code: str, annees: list[int], totaux: list[int], ages: list[list[int]] | None = None,
             femmes: list[int] | None = None) -> list[tuple]:
    lignes = []
    for i, a in enumerate(annees):
        lignes.append((f"{a}-T4", code, "Total", "Total", totaux[i]))
        for age, vals in zip(AGES_DARES, ages or [], strict=False):
            lignes.append((f"{a}-T4", code, "Total", age, vals[i]))
        if femmes:
            lignes.append((f"{a}-T4", code, "Femmes", "Total", femmes[i]))
    return lignes


def _vues(con):
    return {cle: {v["id"]: v for v in vues} for cle, vues in vues_demandeurs(con, PORTEE).items()}


ANNEES = [2015, 2019, 2020, 2024, 2025]


def test_total_publie_somme_des_communes_et_ancien_code_rattache():
    con = _entrepot([
        *_commune("99001", ANNEES, [100, 90, 95, 80, 85]),
        *_commune("99009", ANNEES, [5, 0, 5, 5, 10]),  # ancien code de 99001
        *_commune("99002", ANNEES, [10, 10, 15, 10, 5]),
        ("2025-T3", "99001", "Total", "Total", 9999),  # un autre trimestre que celui de la série : ignoré
    ])
    v = _vues(con)
    a = v["commune", "99001"]["demandeurs_emploi"]
    assert [p[0] for p in a["series"][0]["points"]] == ANNEES
    assert [p[1] for p in a["series"][0]["points"]] == [105, 90, 100, 85, 95]
    assert "au 4e trimestre 2025" in a["lecture"] and "en 2015" in a["lecture"]
    assert [p[1] for p in v["epci", "E1"]["demandeurs_emploi"]["series"][0]["points"]] == [115, 100, 115, 95, 100]
    # Une commune absente du fichier n'a pas de vue : rien n'est déduit.
    assert ("commune", "99003") not in v


def test_ecarts_par_age_dans_l_ordre_du_producteur_total_publie_et_moment_du_trimestre():
    con = _entrepot(_commune("99001", ANNEES, [100, 90, 95, 80, 85],
                             ages=[[20, 15, 15, 10, 15], [50, 45, 50, 40, 40], [30, 30, 30, 30, 30]],
                             femmes=[50, 45, 45, 40, 45]))
    e = _vues(con)["commune", "99001"]["demandeurs_ages"]
    assert e["type"] == "ecarts"
    assert e["annees"] == [2015, 2020, 2024, 2025]
    assert [ligne["libelle"] for ligne in e["lignes"]] == AGES_DARES  # ordre des âges, pas des effectifs
    assert e["lignes"][0]["valeurs"] == [20, 15, 10, 15]
    # Le total est celui du producteur, pas la somme du détail (arrondi à part).
    assert e["total"]["valeurs"] == [100, 95, 80, 85]
    assert e["moment"] == {"quand": "au 4e trimestre", "depuis": "", "entete": "4e trimestre"}
    assert "dont 45 femmes" in e["lecture"] and "depuis 2015" in e["lecture"]


def test_detail_par_age_non_publie_sous_le_seuil_et_sans_annee_ni_code_ecrits_en_dur():
    con = _entrepot(_commune("99002", ANNEES, [10, 10, 15, 10, 5], ages=[[5] * 5, [5] * 5, [0] * 5]))
    b = _vues(con)["commune", "99002"]
    assert b["demandeurs_ages"]["type"] == "etat"
    assert b["demandeurs_ages"]["etat"] == "non_diffuse_maille"
    assert str(CONFIG.denominateur_non_diffusion) in b["demandeurs_ages"]["raison"]
    for texte in [*b["demandeurs_emploi"]["notes"], b["demandeurs_ages"]["raison"]]:
        assert not re.search(r"\b(19|20)\d{2}\b", texte) and not re.search(r"\bRG\d", texte)


def test_sans_fichier_ni_deux_annees_aucune_vue():
    assert vues_demandeurs(duckdb.connect(), PORTEE) == {}
    con = _entrepot(_commune("99001", [2025], [100]))
    assert vues_demandeurs(con, PORTEE) == {}


def test_fiche_de_la_source_donne_ses_limites_et_ruptures():
    """Les notes des vues renvoient à la fiche de la source pour les ruptures : la fiche publie la précision du
    contrat (arrondi, changements de règle, année écartée), et rien quand le contrat n'en dit rien."""
    from proto.publication import fiches_sources

    contrats = {"sources": [
        {"id": "S359", "nom": "Inscrits", "producteur": "Dares", "licence": "Licence Ouverte v2.0",
         "acquisition": {"mode": "url", "url": "https://exemple.test/x.csv?where=21",
                         "page": "https://exemple.test/jeu/"},
         "precision": "Arrondis au multiple de 5 ; première année du fichier écartée.", "verifie_le": "2026-11-21"},
        {"id": "S001", "nom": "Autre", "producteur": "INSEE", "licence": "Licence Ouverte v2.0",
         "acquisition": {"mode": "url", "url": "https://exemple.test/y.csv"}},
    ]}
    fiches = fiches_sources(contrats, {}, {}, [], {})
    assert fiches["S359"]["precision"] == "Arrondis au multiple de 5 ; première année du fichier écartée."
    assert fiches["S001"]["precision"] is None
    # « Chez le diffuseur » : la page du jeu quand le contrat la nomme, sinon l'adresse téléchargée.
    assert fiches["S359"]["page"] == "https://exemple.test/jeu/"
    assert fiches["S001"]["page"] == "https://exemple.test/y.csv"
