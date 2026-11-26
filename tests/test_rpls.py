"""Parc des bailleurs sociaux (répertoire RPLS, S360), sur un entrepôt fictif en mémoire."""

import re
from pathlib import Path

import duckdb

from proto.config import CONFIG
from proto.vues import habitat
from proto.vues.base import Portee, Territoire, repartition

RACINE = Path(__file__).resolve().parent.parent

PORTEE = Portee(
    communes=[Territoire("commune", "99001", "A"), Territoire("commune", "99002", "B"),
              Territoire("commune", "99003", "C")],
    epci=[Territoire("epci", "E1", "Communauté")],
    departement=Territoire("departement", "99", "Département"),
    membres={"E1": ["99001", "99002", "99003"]},
    population={},
)
COLONNES = ["DEPCOM", "NBPIECE", "PATRIMOINE", "ORIGINE", "FINAN_CODE", "FINAN_LIBELLE", "CONV", "DPEENERGIE",
            "QPV_CODE", "TYPECONST_CODE"]


def _entrepot(lignes: list[list]) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute("CREATE TABLE ref_passage (ancien_code VARCHAR, code VARCHAR)")
    con.execute("INSERT INTO ref_passage VALUES ('99009', '99001')")
    con.execute(f"CREATE TABLE brut_S360 ({', '.join(f'{c} VARCHAR' for c in COLONNES)})")
    for ligne in lignes:
        con.execute(f"INSERT INTO brut_S360 VALUES ({', '.join(['?'] * len(COLONNES))})", [str(x) for x in ligne])
    return con


def _logement(commune="99001", pieces=3, entree=2010, origine="1", fin=("13", "PLUS/LLS dans les DOM"), conv="1",
              dpe="C", qpv="2", typ="C"):
    return [commune, pieces, entree, origine, *fin, conv, dpe, qpv, typ]


def _vues(con, monkeypatch, annee="2025"):
    monkeypatch.setattr(habitat, "_millesime_url", lambda sid: annee)
    return {cle: {v["id"]: v for v in vues} for cle, vues in habitat.vues_parc_social(con, PORTEE).items()}


def test_parc_compte_logement_par_logement_avec_quartiers_et_ancien_code(monkeypatch):
    lignes = [_logement(qpv="1") for _ in range(8)] + [_logement(typ="I", conv="2") for _ in range(12)]
    lignes += [_logement(commune="99009", pieces=1)]  # ancien code de 99001
    lignes += [_logement(commune="99002") for _ in range(4)]
    v = _vues(_entrepot(lignes), monkeypatch)
    a = v["commune", "99001"]["parc_social"]
    assert a["lignes"][0] == {"libelle": "Logements des bailleurs sociaux", "valeur_texte": "21"}
    assert a["lignes"][1]["valeur_texte"].startswith("8 (")
    assert "au 1er janvier 2025" in a["lecture"] and "dont 8 en quartier prioritaire" in a["lecture"]
    assert v["epci", "E1"]["parc_social"]["lignes"][0]["valeur_texte"] == "25"
    # Une commune absente du fichier n'a pas de vue : rien n'est déduit.
    assert ("commune", "99003") not in v


def test_repartitions_dans_l_ordre_du_producteur_comparees_au_departement(monkeypatch):
    lignes = [_logement(pieces=p, dpe=e) for p, e in zip([1, 2, 3, 3, 4, 6, 7] * 4, "GFEDCBA" * 4, strict=True)]
    lignes += [_logement(fin=("10", "PLA d'intégration/LLTS dans les DOM"), dpe="") for _ in range(3)]
    lignes += [_logement(commune="99002", fin=("52", "HLM/O")) for _ in range(20)]
    v = _vues(_entrepot(lignes), monkeypatch)
    a = v["commune", "99001"]
    pieces = a["parc_social_pieces"]
    assert [ligne["libelle"] for ligne in pieces["lignes"]] == ["1 pièce", "2 pièces", "3 pièces", "4 pièces",
                                                               "5 pièces et plus"]
    assert pieces["lignes"][-1]["valeur_texte"] == "8"  # 6 et 7 pièces regroupés
    assert pieces["references"] == ["Département"]
    fin = a["parc_social_financement"]
    # Ordre des codes (10, 13, 52), libellés sans l'équivalent outre-mer.
    assert [ligne["libelle"] for ligne in fin["lignes"]] == ["PLA d'intégration", "PLUS"]
    dpe = a["parc_social_dpe"]
    assert [ligne["libelle"] for ligne in dpe["lignes"]] == [f"Étiquette {e}" for e in "ABCDEFG"]
    assert any("3 logements sans étiquette" in n for n in dpe["notes"])
    # Échelle ordonnée : une étiquette absente vaut zéro et reste montrée (99002 : toutes en C).
    b = v["commune", "99002"]["parc_social_dpe"]["lignes"]
    assert [(x["libelle"], x["valeur_texte"]) for x in b][:3] == [("Étiquette A", "0"), ("Étiquette B", "0"),
                                                             ("Étiquette C", "20")]
    assert [x["libelle"] for x in v["commune", "99002"]["parc_social_financement"]["lignes"]] == ["HLM/O"]
    # Le département n'a pas de référence.
    assert v["departement", "99"]["parc_social_pieces"]["references"] == []


def test_entrees_par_annee_sur_dix_ans_selon_l_origine(monkeypatch):
    lignes = [_logement(entree=2015 + i % 10, origine="1" if i % 2 else "4") for i in range(20)]
    lignes += [_logement(entree=1990)]  # hors des dix ans : compté dans le parc, pas dans les entrées
    e = _vues(_entrepot(lignes), monkeypatch)["commune", "99001"]["parc_social_entrees"]
    assert e["type"] == "empilees"
    assert e["periodes"] == [str(a) for a in range(2015, 2025)]
    assert [c["libelle"] for c in e["categories"]] == ["Construits par le bailleur", "Achetés sur plan (VEFA)"]
    assert "20 des logements présents au 1er janvier 2025" in e["lecture"] and "dont 10 construits" in e["lecture"]


def test_sous_le_seuil_detail_non_publie_et_aucune_annee_ni_code_ecrits_en_dur(monkeypatch):
    v = _vues(_entrepot([_logement(commune="99002") for _ in range(3)]), monkeypatch)["commune", "99002"]
    assert v["parc_social"]["lignes"][0]["valeur_texte"] == "3"
    for cle in ("parc_social_pieces", "parc_social_financement", "parc_social_dpe"):
        assert v[cle]["type"] == "etat" and v[cle]["etat"] == "non_diffuse_maille"
        assert str(CONFIG.denominateur_non_diffusion) in v[cle]["raison"]
    for texte in [*v["parc_social"]["notes"], habitat.CHAMP_RPLS]:
        assert not re.search(r"\b(19|20)\d{2}\b", texte) and not re.search(r"\bRG\d", texte)


def test_sans_millesime_ni_fichier(monkeypatch):
    assert habitat.vues_parc_social(duckdb.connect(), PORTEE) == {}
    v = _vues(_entrepot([_logement() for _ in range(25)]), monkeypatch, annee=None)["commune", "99001"]
    assert "au 1er janvier du millésime" in v["parc_social"]["lecture"]
    assert "parc_social_entrees" not in v  # sans millésime, pas de fenêtre de dix ans


def test_un_zero_n_a_pas_de_barre():
    """Les répartitions montrent les zéros des échelles ordonnées : la largeur minimale des barres, faite pour les
    petites valeurs, ne doit pas leur dessiner un trait."""
    site = RACINE / "site" / "src" / "lib"
    composant = (site / "composants" / "graphiques" / "Repartition.svelte").read_text(encoding="utf-8")
    assert "class:nulle={l.mesure === 0}" in composant
    styles = (site / "site.css").read_text(encoding="utf-8")
    assert re.search(r"\.barres__valeur-g\.nulle \{\s*min-width: 0;\s*\}", styles)
    v = repartition("x", "X", "S360", "2025", [("A", "A"), ("B", "B")], {"A": 0, "B": 30}, [], recensement=False)
    assert [ligne["mesure"] for ligne in v["lignes"]] == [0, 100]
