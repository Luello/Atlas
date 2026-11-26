import pytest
import requests

from proto import acquisition
from proto.acquisition import (
    ErreurAcquisition,
    champs_ods,
    charger_contrats,
    choisir_ressources,
    telecharger,
    url_csv_melodi,
    verifier_lignes,
)


class Reponse:
    """Réponse HTTP minimale : `blocs`, puis éventuellement une coupure réseau."""

    def __init__(self, blocs, total=None, partiel=False, coupure=False):
        self.blocs, self.coupure = blocs, coupure
        self.status_code = 206 if partiel else 200
        self.headers = {}
        if total:
            self.headers = {"content-range": f"bytes 0-1/{total}"} if partiel else {"content-length": str(total)}

    def raise_for_status(self):
        pass

    def close(self):
        pass

    def iter_content(self, _taille):
        yield from self.blocs
        if self.coupure:
            raise requests.ConnectionError("lecture interrompue")


class Session:
    def __init__(self, reponses):
        self.reponses, self.appels = list(reponses), []

    def get(self, _url, **kw):
        self.appels.append(kw.get("headers", {}))
        return self.reponses.pop(0)


@pytest.mark.parametrize("coupure", [False, True], ids=["fin_silencieuse", "erreur_reseau"])
def test_telechargement_coupe_repris_la_ou_il_s_est_arrete(tmp_path, coupure):
    session = Session([Reponse([b"abc"], total=6, coupure=coupure), Reponse([b"def"], total=6, partiel=True)])
    dest = tmp_path / "f.zip"
    _, taille = telecharger(session, "u", dest)
    assert dest.read_bytes() == b"abcdef" and taille == 6
    assert session.appels[0]["Accept-Encoding"] == "identity"
    assert session.appels[1]["Range"] == "bytes=3-"


def test_serveur_sans_reprise_recommence_depuis_le_debut(tmp_path):
    session = Session([Reponse([b"abc"], total=6), Reponse([b"abcdef"], total=6)])
    dest = tmp_path / "f.zip"
    telecharger(session, "u", dest)
    assert dest.read_bytes() == b"abcdef"


def test_fichier_tronque_refuse_et_jamais_conserve(tmp_path, monkeypatch):
    monkeypatch.setattr(acquisition, "REPRISES", 2)
    session = Session([Reponse([b"abc"]), Reponse([], partiel=True)])
    dest = tmp_path / "f.zip"
    with pytest.raises(ErreurAcquisition, match="incomplet"):
        telecharger(session, "u", dest, taille_attendue=6)
    assert not dest.exists() and not (tmp_path / "f.zip.partiel").exists()


def test_verrou_avec_chemin_identique_sur_tous_les_systemes():
    chemin = acquisition.CONFIG.brutes / "S065" / "a.zip"
    assert acquisition.Fichier("S065", chemin, "u", "h", 1).entree_verrou()["fichier"] == "S065/a.zip"


def test_export_sans_taille_compte_ses_lignes(tmp_path):
    f = tmp_path / "export.csv"
    f.write_text("a;b\n1;2\n3;4\n", encoding="utf-8")
    verifier_lignes(f, 2)
    with pytest.raises(ErreurAcquisition, match="incomplet"):
        verifier_lignes(f, 3)
    assert not f.exists()


def test_extension_du_fichier_tiree_du_titre_quand_le_format_est_un_type_complet(tmp_path, monkeypatch):
    ressources = [{"title": "Indicateur d'APL.xlsx", "format": "vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                   "url": "u", "id": "1"}]
    monkeypatch.setattr(acquisition, "ressources_datagouv", lambda *_: ressources)
    monkeypatch.setattr(acquisition, "telecharger", lambda *_: ("h", 1))
    c = {"id": "S096", "acquisition": {"jeu": "j", "ressource": {"format": ressources[0]["format"]}}}
    assert acquisition.acquerir_datagouv(c, None)[0].chemin.name == "Indicateur_d_APL.xlsx"


def test_colonne_changeante_retiree_pour_une_empreinte_stable(tmp_path):
    """Un service WFS numérote ses objets à chaque demande : la colonne est retirée, deux acquisitions d'un même
    contenu ont la même empreinte (H1), et les autres colonnes restent dans leur ordre."""
    a, b = tmp_path / "a.csv", tmp_path / "b.csv"
    a.write_text("FID,insee_com,s1\nzone.17,21001,0.5\nzone.18,21002,0\n", encoding="utf-8", newline="")
    b.write_text("FID,insee_com,s1\nzone.903,21001,0.5\nzone.904,21002,0\n", encoding="utf-8", newline="")
    ea, ta = acquisition.retirer_colonnes(a, ["FID"])
    eb, tb = acquisition.retirer_colonnes(b, ["FID"])
    assert ea == eb and ta == tb
    assert a.read_text(encoding="utf-8") == "insee_com,s1\n21001,0.5\n21002,0\n"


def test_verification_partielle_garde_les_autres_sources(tmp_path, monkeypatch):
    """Vérifier une source ajoutée en cours de route ne doit effacer ni la table ni le fichier des autres sources :
    le 16 novembre, `verification.yaml` s'est réduit à la seule source vérifiée."""
    import duckdb
    import yaml

    from proto import chargement
    from proto.fichiers import lire_texte

    monkeypatch.setenv("PROTO_DONNEES", str(tmp_path))
    con = duckdb.connect()
    con.execute("CREATE TABLE brut_S900 (insee_com VARCHAR)")
    a = {"id": "S900", "colonnes": {"code_commune": {"nom": "insee_com"}}}
    b = {"id": "S901", "colonnes": {"code_commune": {"nom": "insee_com"}}}
    chargement.verifier(con, {"sources": [a, b]})
    assert chargement.verifier(con, {"sources": []}) == []
    chargement.verifier(con, {"sources": [a]})
    assert [r[0] for r in con.execute("SELECT source FROM verif ORDER BY source").fetchall()] == ["S900", "S901"]
    ecrit = yaml.safe_load(lire_texte(tmp_path / "verification.yaml"))
    assert [r["source"] for r in ecrit] == ["S900", "S901"]


def test_contrats_lisibles_et_complets():
    contrats = charger_contrats()
    ids = [s["id"] for s in contrats["sources"]]
    assert len(ids) == len(set(ids))
    for s in contrats["sources"]:
        assert {"nom", "producteur", "licence", "acquisition"} <= set(s)
        assert s["acquisition"]["mode"] in {"npm", "url", "melodi", "datagouv", "ods", "datafair", "commons", "banatic",
                                            "hatvp", "sirene", "rna", "carreaux", "decp",
                                            "balances", "versement_mobilite", "transport", "plan", "blasons",
                                            "bodacc"}


def test_choix_de_ressource_unique_ou_erreur_explicite():
    ressources = [
        {"title": "LOVAC par commune 2026", "format": "csv", "url": "a"},
        {"title": "LOVAC par département 2026", "format": "csv", "url": "b"},
        {"title": "Dictionnaire", "format": "csv", "url": "c"},
    ]
    assert choisir_ressources(ressources, {"titre": "(?i)commune", "format": "csv"})[0]["url"] == "a"
    assert len(choisir_ressources(ressources, {"titre": ".*", "format": "csv", "toutes": True})) == 3
    with pytest.raises(ErreurAcquisition, match="Ressources du jeu"):
        choisir_ressources(ressources, {"titre": "LOVAC", "format": "csv"})


def test_melodi_un_seul_csv_francais():
    meta = {"product": [{"format": "CSV", "language": "FR", "accessURL": "u1"},
                        {"format": "XLSX", "language": "FR", "accessURL": "u2"}]}
    assert url_csv_melodi(meta) == "u1"
    with pytest.raises(ErreurAcquisition):
        url_csv_melodi({"product": []})


def test_champs_ods_par_libelle():
    meta = {"fields": [{"name": "exer", "label": "Exercice"}, {"name": "reg_code", "label": "Code Insee 2025 Région"},
                       {"name": "com_code", "label": "Code Insee 2025 Commune"},
                       {"name": "insee", "label": "Code Insee Collectivité"},
                       {"name": "agregat", "label": "Agrégat"}, {"name": "montant", "label": "Montant"}]}
    regles = charger_contrats()
    regles = next(s for s in regles["sources"] if s["id"] == "S151")["acquisition"]["champs"]
    regles = {k: v for k, v in regles.items() if k != "departement"}
    assert champs_ods(meta, regles) == {"exercice": "exer", "code_commune": "com_code", "agregat": "agregat",
                                        "montant": "montant"}


def test_export_pagine_suivi_jusqu_au_bout_et_compte(tmp_path, monkeypatch):
    monkeypatch.setenv("PROTO_DONNEES", str(tmp_path))
    pages = {
        "debut": {"total": 3, "next": "p2", "results": [{"a": 1, "b": None}, {"a": 2, "b": "x"}]},
        "p2": {"total": 3, "next": "p3", "results": [{"a": 3, "b": "y"}]},
        "p3": {"total": 3, "results": []},
    }

    class Json:
        def __init__(self, j):
            self.j = j

        def json(self):
            return self.j

    monkeypatch.setattr(acquisition, "_get", lambda _s, url, **_: Json(pages["debut" if "lines?" in url else url]))
    c = {"id": "S071", "acquisition": {"portail": "https://p", "jeu": "j", "champs": ["a", "b"], "fichier": "f.csv"}}
    f = acquisition.acquerir_datafair(c, None)[0]
    assert f.chemin.read_text(encoding="utf-8") == "a;b\n1;\n2;x\n3;y\n" and f.titre == acquisition.EXPORT_PAGINE
    # Une page manquante : l'export est refusé, et aucun fichier n'est gardé.
    pages["p2"] = {"total": 3, "results": []}
    f.chemin.unlink()
    with pytest.raises(ErreurAcquisition, match="2 lignes sur 3"):
        acquisition.acquerir_datafair(c, None)
    assert not list(tmp_path.rglob("*.csv*"))


def test_acquisition_ne_touche_que_ses_sources_dans_le_verrou(tmp_path, monkeypatch):
    # Une acquisition lancée en parallèle a ajouté S999 au verrou pendant celle-ci : S999 doit rester.
    verrou = {"S999": {"nom": "autre", "acquis_le": "2026-01-01T00:00:00Z", "fichiers": []}}
    ecrit = {}
    lectures = iter([{}, verrou])
    monkeypatch.setattr(acquisition, "lire_verrou", lambda: next(lectures))
    monkeypatch.setattr(acquisition, "ecrire_verrou", lambda v: ecrit.update(v))
    monkeypatch.setattr(acquisition, "charger_contrats", lambda: {"sources": [
        {"id": "S034", "nom": "Caf", "acquisition": {"mode": "url"}}]})
    monkeypatch.setitem(acquisition.MODES, "url", lambda c, s: [
        acquisition.Fichier("S034", acquisition.CONFIG.brutes / "S034" / "f.csv", "u", "h", 1)])
    acquisition.acquerir(["S034"])
    assert set(ecrit) == {"S999", "S034"}
