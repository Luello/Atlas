"""Transports publics réguliers (horaires publiés sur transport.data.gouv.fr, S355) : réduction des archives GTFS,
placement des arrêts dans les communes, état des lieux et mise en œuvre de la politique de mobilité."""

import csv
import io
import json
import math
import zipfile

import duckdb

from proto.config import CONFIG
from proto.transports import Contours, TransportsPublics, reduire_gtfs

METROPOLE = "242100410"
COLONNES = ["reseau", "titre", "offre", "type_transport", "aom", "aom_siren", "aom_region", "licence", "page", "debut",
            "fin", "arret", "nom", "lat", "lon", "gare", "ligne", "numero", "type", "transporteur", "fichier"]


def _texte(lignes):
    f = io.StringIO()
    csv.writer(f, lineterminator="\n").writerows(lignes)
    return f.getvalue()


def test_archive_reduite_aux_arrets_desservis_et_a_leurs_lignes(tmp_path):
    archive = tmp_path / "reseau.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("agency.txt", "﻿" + _texte([["agency_name", "agency_url"], ["KEOLIS  DIJON", "x"]]))
        z.writestr("routes.txt", _texte([["route_id", "route_short_name", "route_long_name", "route_type"],
                                          ["B", "12", "PLOMBIERES <> Colombiere", "3"], ["A", "T1", "Gare <> Quetigny", "0"],
                                          ["Z", "99", "Sans trajet", "3"]]))
        z.writestr("trips.txt", _texte([["route_id", "service_id", "trip_id"], ["A", "s", "t1"], ["B", "s", "t2"],
                                         ["B", "s", "t3"]]))
        z.writestr("stop_times.txt", _texte([["trip_id", "stop_id", "stop_sequence"], ["t1", "p2", "1"], ["t1", "p1", "2"],
                                              ["t2", "p1", "1"], ["t3", "p1", "1"], ["inconnu", "p3", "1"]]))
        z.writestr("stops.txt", _texte([["stop_id", "stop_name", "stop_lat", "stop_lon"], ["p1", " Gare ", "47.3", "5.0"],
                                         ["p2", "Quetigny", "47.31", "5.1"], ["p3", "Jamais desservi", "47", "5"]]))
    arrets, lignes, dessertes = reduire_gtfs(archive, "r")
    # Un arrêt sans trajet et une ligne sans trajet ne sont pas gardés ; l'agence unique vaut pour toutes les lignes.
    assert arrets == [["r", "p1", "Gare", "47.3", "5.0", ""], ["r", "p2", "Quetigny", "47.31", "5.1", ""]]
    assert lignes == [["r", "A", "T1", "Gare <> Quetigny", "0", "KEOLIS DIJON"],
                      ["r", "B", "12", "PLOMBIERES <> Colombiere", "3", "KEOLIS DIJON"]]
    assert dessertes == [["r", "p1", "A"], ["r", "p1", "B"], ["r", "p2", "A"]]


def _carre(x, y, cote=0.02):
    return {"type": "Polygon", "coordinates": [[[x, y], [x + cote, y], [x + cote, y + cote], [x, y + cote], [x, y]]]}


def test_arret_place_dans_sa_commune_et_limites_proches():
    c = Contours({"21001": _carre(4.0, 47.0), "21002": _carre(4.02, 47.0)})
    assert c.placer(4.01, 47.01) == ("21001", set())
    # À 38 m de la limite commune aux deux carrés : placé dans le premier, proche du second.
    assert c.placer(4.0195, 47.01) == ("21001", {"21001", "21002"})
    assert c.placer(3.5, 47.01) == (None, set())
    # Une enclave (trou du polygone) n'appartient pas à la commune qui l'entoure.
    troue = {"type": "Polygon", "coordinates": [_carre(5.0, 47.0, 0.1)["coordinates"][0],
                                                 _carre(5.04, 47.04)["coordinates"][0]]}
    assert Contours({"21003": troue}).placer(5.05, 47.05)[0] is None


def _base(lignes_arret: int):
    con = duckdb.connect()
    con.execute(f"CREATE TABLE brut_S355 ({', '.join(c + ' VARCHAR' for c in COLONNES)})")
    con.execute("CREATE TABLE brut_S002 (code VARCHAR, geometrie VARCHAR)")
    con.execute("INSERT INTO brut_S002 VALUES ('21001', ?)", [json.dumps(_carre(4.0, 47.0))])

    def ajouter(fichier, **v):
        cols = list(v) + ["fichier"]
        con.execute(f"INSERT INTO brut_S355 ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                    [*v.values(), f"S355/{fichier}"])

    ajouter("reseaux.csv", reseau="r", titre="Réseau", offre="Bus", type_transport="Transport collectif urbain",
            aom="Une agglomération", debut="2026-01-01", fin="2026-12-31")
    ajouter("arrets.csv", reseau="r", arret="a", nom="Centre", lat="47.01", lon="4.01")
    ajouter("arrets.csv", reseau="r", arret="b", nom="Centre", lat="47.011", lon="4.011")  # deux quais, un arrêt
    for i in range(lignes_arret):
        ajouter("lignes.csv", reseau="r", ligne=f"l{i}", numero=str(i + 1), nom=f"Ligne {i + 1}",
                type="715" if i == 0 else "3", transporteur="Transports X" if i else "Taxi Y")
        ajouter("dessertes.csv", reseau="r", arret="a" if i % 2 else "b", ligne=f"l{i}")
    return TransportsPublics(con)


def test_lignes_nommees_ou_comptees():
    t = _base(3)
    assert t.designation("r") == "Bus, transport collectif urbain" and t.presents(["21001", "21999"]) == ["r"]
    v = t.ici["21001"]["r"]
    assert v["arrets"] == {"Centre"} and t.lignes_en_mots("r", v["lignes"]) == "3 lignes : 1 (à la demande), 2 et 3"
    assert t.transporteurs("r", v["lignes"]) == ["Taxi Y", "Transports X"]
    assert t.periode("r") == "du 1er janvier 2026 au 31 décembre 2026" and t.annees(["r"]) == "2026"
    t = _base(13)
    assert t.lignes_en_mots("r", t.ici["21001"]["r"]["lignes"]) == "13 lignes, dont 1 à la demande"
    assert TransportsPublics(duckdb.connect()).reseaux == {}  # source pas encore chargée


# ---------------------------------------------------------------- sur la chaîne synthétique


def _fiche(dossier, motif):
    return json.loads(next((CONFIG.sorties / "site" / dossier).glob(motif)).read_text(encoding="utf-8"))


def _transports(fiche):
    lignes = next(s for s in fiche["etat_des_lieux"] if s["id"] == "services")["lignes"]
    return [x for x in lignes if x["source"] == "S355"]


def _voisine_de_montbard(chaine):
    pilote = [c for (c,) in chaine.execute("SELECT code FROM ref_communes WHERE departement = '21' ORDER BY code")
              .fetchall()]
    cote, i = math.ceil(math.sqrt(len(pilote))), pilote.index("21425")
    return pilote[i - 1] if i % cote else pilote[i + 1]


def test_transports_dans_l_etat_des_lieux(chaine):
    [dijon] = _transports(_fiche("communes", "21231-*.json"))
    assert dijon["texte"] == ("Transports publics réguliers dans la commune, d'après les horaires publiés sur "
                              "transport.data.gouv.fr :")
    assert [(x["nom"], x["detail"]) for x in dijon["liste"]] == [
        ("Divia, transport collectif urbain", "2 arrêts · 3 lignes : 99, L3 et T1 · autorité organisatrice : Dijon "
                                              "Métropole · transporteur nommé dans les horaires : KEOLIS DIJON"),
        ("Mobigo, transport collectif régional", "1 arrêt · 1 ligne : 120 · autorité organisatrice : Conseil régional "
                                                 "de Bourgogne-Franche-Comté · transporteur nommé dans les horaires : "
                                                 "MOBIGO 21"),
        # Une gare, ses modes et ses lignes nommées ; une ligne sans nom est comptée, pas nommée.
        ("Dijon", "Réseau SNCF TGV, Intercités et TER : TGV INOUI et Train TER · 3 lignes : Paris - Besançon Viotte et "
                  "PARIS - DIJON")]
    assert dijon["periode"] == "2026-2027" and "simplifiés à 100 m" in dijon["note"]
    assert "Divia du 1er janvier 2026 au 31 janvier 2027" in dijon["note"]
    [montbard] = _transports(_fiche("communes", "21425-*.json"))
    assert [(x["nom"], x["detail"]) for x in montbard["liste"]] == [
        ("Mobigo, transport collectif régional", "1 arrêt · 2 lignes : 120 et 151 (à la demande) · autorité "
                                                 "organisatrice : Conseil régional de Bourgogne-Franche-Comté · "
                                                 "transporteur nommé dans les horaires : MOBIGO 21"),
        ("Montbard", "Réseau SNCF TGV, Intercités et TER : Train TER · 1 ligne : PARIS - DIJON")]
    # Sans arrêt : dit, avec l'arrêt de la voisine qui passe à moins de 100 m de la limite.
    voisine = _voisine_de_montbard(chaine)
    [v] = _transports(_fiche("communes", f"{voisine}-*.json"))
    assert v["texte"] == ("Aucun arrêt de transport public régulier dans la commune, d'après les horaires publiés sur "
                          "transport.data.gouv.fr par les réseaux Divia, Mobigo et Réseau SNCF TGV, Intercités et TER ; "
                          "1 arrêt à moins de 100 m de sa limite, placé dans une commune voisine.")
    [beaune] = _transports(_fiche("communes", "21054-*.json"))
    assert beaune["texte"].endswith("Intercités et TER.")
    # L'intercommunalité : ses communes desservies par réseau, puis celles sans arrêt.
    n = chaine.execute("SELECT count(*) FROM ref_communes WHERE epci = ? AND departement = '21'",
                       [METROPOLE]).fetchone()[0]
    [m] = _transports(_fiche("intercommunalites", f"{METROPOLE}-*.json"))
    assert m["texte"].startswith("Transports publics réguliers dans ses communes")
    assert [(x["nom"], x["detail"].split(" · ")[:2]) for x in m["liste"]] == [
        ("Divia, transport collectif urbain", [f"arrêts dans 2 de ses {n} communes du département", "3 lignes : 99, L3 "
                                                                                                     "et T1"]),
        ("Mobigo, transport collectif régional", [f"arrêts dans 1 de ses {n} communes du département", "1 ligne : 120"]),
        ("Dijon", ["Réseau SNCF TGV, Intercités et TER : TGV INOUI et Train TER", "3 lignes : Paris - Besançon Viotte "
                                                                                 "et PARIS - DIJON"]),
        ("Sans arrêt", [f"{n - 2} communes"])]


def _mise_en_oeuvre(dossier, code, ident="mobilite"):
    for p in sorted((CONFIG.sorties / "site" / "acteurs" / dossier).glob("*.json")):
        x = json.loads(p.read_text(encoding="utf-8"))
        if x["territoire"]["code"] == code:
            return [e for e in next(q for q in x["politiques"] if q["id"] == ident)["chaine"]["met_en_oeuvre"]
                    if e["source"] == "S355"]
    raise AssertionError(code)


def test_reseaux_a_la_mise_en_oeuvre_de_la_mobilite(chaine):
    divia, mobigo, trains = _mise_en_oeuvre("communes", "21231")
    assert divia["texte"] == "Divia, transport collectif urbain : arrêts sur la commune, 3 lignes : 99, L3 et T1."
    assert divia["liens"] == ["Autorité organisatrice : Dijon Métropole.",
                              "Transporteur nommé dans les horaires : KEOLIS DIJON.",
                              "Horaires publiés sur transport.data.gouv.fr, valables du 1er janvier 2026 au 31 janvier "
                              "2027."]
    assert not divia.get("acteur") and divia["periode"] == "2026-2027"
    assert mobigo["texte"].startswith("Mobigo, transport collectif régional : arrêts sur la commune, 1 ligne : 120")
    assert trains["texte"] == "Réseau SNCF TGV, Intercités et TER : 1 gare ou arrêt sur ce territoire (Dijon)."
    assert trains["liens"][0] == ("Dijon : TGV INOUI et Train TER · 3 lignes : Paris - Besançon Viotte et PARIS - "
                                  "DIJON.")
    n = chaine.execute("SELECT count(*) FROM ref_communes WHERE epci = ? AND departement = '21'",
                       [METROPOLE]).fetchone()[0]
    epci = _mise_en_oeuvre("intercommunalites", METROPOLE)
    assert epci[0]["texte"] == (f"Divia, transport collectif urbain : arrêts dans 2 des {n} communes de ce territoire, "
                                "3 lignes : 99, L3 et T1.")
    [rien] = _mise_en_oeuvre("communes", "21054")
    assert rien["texte"].startswith("Aucun arrêt de transport public régulier sur ce territoire")
    assert not _mise_en_oeuvre("communes", "21231", "eau")  # les autres politiques n'en disent rien
