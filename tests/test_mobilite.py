"""Versement mobilité (table des taux de l'URSSAF, S354) : taux en vigueur à la date de la table, état des lieux et
financement de la politique de mobilité."""

import json

import duckdb

from proto.config import CONFIG
from proto.mobilite import Taux, VersementMobilite, date_en_mots, taux_en_mots

METROPOLE, MONTBARDOIS = "242100410", "242101491"
COLONNES = ["jeu", "modifie_le", "code_commune", "date_debut", "date_fin", "taux_vm", "taux_vma", "taux_vmr", "fichier"]


def _table(lignes, modifie_le="2026-09-09"):
    con = duckdb.connect()
    con.execute(f"CREATE TABLE brut_S354 ({', '.join(c + ' VARCHAR' for c in COLONNES)})")
    con.execute("INSERT INTO brut_S354 (jeu, modifie_le, fichier) VALUES ('table_taux_vmrr', ?, 'S354/table.csv')",
                [modifie_le])
    for code, debut, fin, vm, vma, vmr in lignes:
        con.execute("INSERT INTO brut_S354 (code_commune, date_debut, date_fin, taux_vm, taux_vma, taux_vmr, fichier) "
                    "VALUES (?, ?, ?, ?, ?, ?, 'S354/taux.csv')", [code, debut, fin, vm, vma, vmr])
    return con


def test_dates_et_taux_en_mots():
    assert date_en_mots("20111001") == "1er octobre 2011" and date_en_mots("2026-09-09") == "9 septembre 2026"
    assert [taux_en_mots(x) for x in (2.0, 0.15, 0.6, 1.75)] == ["2 %", "0,15 %", "0,6 %", "1,75 %"]
    assert Taux(None, "20260101", None, None).en_mots() == "aucun"


def test_taux_en_vigueur_a_la_date_de_la_table():
    v = VersementMobilite(_table([
        # Un taux inchangé sur deux lignes contiguës compte depuis la première ; un changement déjà publié est dit.
        ("21001", "20080901", "20110930", "1.8", None, None), ("21001", "20111001", "20251231", "2.0", None, None),
        ("21001", "20260101", "20261231", "2.0", None, "0.15"), ("21001", "20270101", None, "2.2", None, "0.15"),
        # Un versement supprimé : « aucun », avec le taux d'avant.
        ("21002", "20170101", "20251231", "0.6", None, None), ("21002", "20260101", None, None, None, "0.15"),
        # Une interruption entre deux lignes : rien n'est dit de la période d'avant.
        ("21003", "20100101", "20141231", "1.0", None, None), ("21003", "20160101", None, "1.0", None, None),
        # Aucune ligne ne couvre la date : rien en vigueur, mais un versement annoncé.
        ("21004", "20270101", None, "0.5", None, None)]))
    assert v.reference == "20260909" and v.periode == "2026" and v.mise_a_jour == "9 septembre 2026"
    assert v.taux("21001", 0).en_mots() == "2 % depuis le 1er octobre 2011 · 1,8 % auparavant · 2,2 % à partir du " \
                                           "1er janvier 2027"
    assert v.taux("21001", 2).en_mots(" ; ") == "0,15 % depuis le 1er janvier 2026"
    assert not v.taux("21001", 1).present
    assert v.taux("21002", 0).en_mots() == "aucun depuis le 1er janvier 2026 · 0,6 % auparavant"
    assert v.taux("21003", 0).en_mots() == "1 % depuis le 1er janvier 2016"
    assert v.taux("21004", 0).en_mots() == "aucun · 0,5 % à partir du 1er janvier 2027"
    assert v.taux("21999", 0) is None and not v.a("21999")
    # Un ensemble de communes : un taux commun, ou chaque taux avec ses communes, les plus nombreuses d'abord.
    noms = {"21001": "Une", "21002": "Deux", "21003": "Trois", "21999": "Absente"}
    assert v.resume(["21001", "21003", "21002", "21999"], noms, 0) == (
        "1 % dans 1 commune (Trois) · 2 % dans 1 commune (Une) · aucun dans 1 commune (Deux) · hors de la table de "
        "l'URSSAF : 1 commune (Absente)")
    assert v.resume(["21002", "21003", "21001"], noms, 0) == (
        "1 % dans 1 commune (Trois) · 2 % dans 1 commune (Une) · aucun dans 1 commune (Deux)")
    assert v.resume(["21001", "21002"], noms, 2, "ses communes du département") == (
        "0,15 % dans toutes ses communes du département depuis le 1er janvier 2026")
    assert v.resume(["21001", "21002"], noms, 1) == "aucun dans ses communes" and not v.present(["21001"], 1)
    assert v.resume(["21999"], noms, 0) is None


def test_sans_date_de_mise_a_jour_aucun_taux_n_est_dit_en_vigueur():
    v = VersementMobilite(_table([("21001", "20111001", None, "2.0", None, None)], modifie_le=None))
    assert v.reference is None and v.taux("21001", 0) is None
    assert VersementMobilite(duckdb.connect()).reference is None  # source pas encore chargée


# ---------------------------------------------------------------- sur la chaîne synthétique


def _fiche(dossier, motif):
    return json.loads(next((CONFIG.sorties / "site" / dossier).glob(motif)).read_text(encoding="utf-8"))


def _versement(fiche):
    lignes = next(s for s in fiche["etat_des_lieux"] if s["id"] == "finances")["lignes"]
    return [x for x in lignes if x["source"] == "S354"]


def _derniere_dijonnaise(chaine):
    return chaine.execute("SELECT code, nom FROM ref_communes WHERE epci = ? AND departement = '21' AND code <> '21231' "
                          "ORDER BY code DESC LIMIT 1", [METROPOLE]).fetchone()


def test_versement_dans_l_etat_des_lieux(chaine):
    [dijon] = _versement(_fiche("communes", "21231-*.json"))
    assert dijon["texte"] == "Versement mobilité dû par les employeurs d'au moins onze salariés établis dans la commune :"
    assert dijon["liste"] == [
        {"nom": "Versement mobilité",
         "detail": "2 % depuis le 1er octobre 2011 · 1,8 % auparavant · 2,2 % à partir du 1er janvier 2027"},
        {"nom": "Versement mobilité régional et rural", "detail": "0,15 % depuis le 1er janvier 2026"}]
    assert dijon["periode"] == "2026" and "mise à jour le 9 septembre 2026" in dijon["note"]
    assert "ne nomme pas la collectivité" in dijon["note"]
    [montbard] = _versement(_fiche("communes", "21425-*.json"))
    assert [(x["nom"], x["detail"]) for x in montbard["liste"]] == [
        ("Versement mobilité", "aucun"), ("Versement mobilité régional et rural", "0,15 % depuis le 1er janvier 2026")]
    assert [x["texte"] for x in _versement(_fiche("communes", "21054-*.json"))] == [
        "La commune ne figure pas dans la table des taux du versement mobilité publiée par l'URSSAF."]
    # L'intercommunalité : ses communes du département, regroupées par taux ; les moins nombreuses nommées.
    code, nom = _derniere_dijonnaise(chaine)
    n = chaine.execute("SELECT count(*) FROM ref_communes WHERE epci = ? AND departement = '21'",
                       [METROPOLE]).fetchone()[0]
    [m] = _versement(_fiche("intercommunalites", f"{METROPOLE}-*.json"))
    assert m["texte"].endswith("établis dans ses communes :")
    assert [(x["nom"], x["detail"]) for x in m["liste"]] == [
        ("Versement mobilité", f"2 % dans {n - 1} communes · aucun dans 1 commune ({nom})"),
        ("Versement mobilité régional et rural",
         "0,15 % dans toutes ses communes du département depuis le 1er janvier 2026")]
    [mb] = _versement(_fiche("intercommunalites", f"{MONTBARDOIS}-*.json"))
    assert mb["liste"][0]["detail"].startswith("aucun dans ") and "hors de la table de l'URSSAF : 1 commune (" in \
        mb["liste"][0]["detail"]


def _mobilite(dossier, code):
    for p in sorted((CONFIG.sorties / "site" / "acteurs" / dossier).glob("*.json")):
        x = json.loads(p.read_text(encoding="utf-8"))
        if x["territoire"]["code"] == code:
            return next(q for q in x["politiques"] if q["id"] == "mobilite")["chaine"]["finance"]
    raise AssertionError(code)


def test_versement_au_financement_de_la_mobilite(chaine):
    finance = _mobilite("communes", "21231")
    droit = [e for e in finance if e["source"] == "droit"]
    assert [e["fondement"] for e in droit] == [
        "articles L. 2333-64 et suivants du code général des collectivités territoriales",
        "article L. 4332-8-1 du code général des collectivités territoriales"]
    taux = [e for e in finance if e["source"] == "S354"]
    assert [(e.get("acteur"), e["texte"]) for e in taux] == [
        (None, "Versement mobilité sur la commune : 2 % depuis le 1er octobre 2011 ; 1,8 % auparavant ; 2,2 % à "
               "partir du 1er janvier 2027."),
        ("region", "Versement mobilité régional et rural, voté par le conseil régional, sur la commune : 0,15 % depuis "
                   "le 1er janvier 2026.")]
    assert all(e["periode"] == "2026" and e["note"] for e in taux)
    montbard = [e["texte"] for e in _mobilite("communes", "21425") if e["source"] == "S354"]
    assert montbard[0] == "Versement mobilité sur la commune : aucun."
    _, nom = _derniere_dijonnaise(chaine)
    n = chaine.execute("SELECT count(*) FROM ref_communes WHERE epci = ? AND departement = '21'",
                       [METROPOLE]).fetchone()[0]
    epci = [e["texte"] for e in _mobilite("intercommunalites", METROPOLE) if e["source"] == "S354"]
    assert epci[0] == f"Versement mobilité sur ce territoire : 2 % dans {n - 1} communes · aucun dans 1 commune ({nom})."
    assert [e["texte"] for e in _mobilite("communes", "21054") if e["source"] == "S354"] == [
        "La commune ne figure pas dans la table des taux du versement mobilité publiée par l'URSSAF."]
    # Les autres politiques n'en disent rien.
    for p in (CONFIG.sorties / "site" / "acteurs" / "communes").glob("21231-*.json"):
        x = json.loads(p.read_text(encoding="utf-8"))
        assert not [e for q in x["politiques"] if q["id"] != "mobilite" for e in q["chaine"]["finance"]
                    if e["source"] == "S354"]
