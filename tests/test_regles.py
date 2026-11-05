from proto.comparaison import libelle_tranche, mot_position, tranche
from proto.publication import formater, phrase
from proto.regles import evaluer, fiabilite_recensement


def test_sept_etats_et_ordre_des_regles():
    assert evaluer(None, disponible=False, raison_indisponible="x").etat == "pas_encore_disponible"
    assert evaluer(5, sans_objet=True).etat == "sans_objet"
    assert evaluer(5, secret_source=True).etat == "secret"
    assert evaluer(5, exploitation="complementaire", population=1500).etat == "non_diffuse_maille"
    assert evaluer(5, exploitation="complementaire", population=2500).etat == "valeur"
    assert evaluer(5, denominateur=19).etat == "non_diffuse_maille"
    assert evaluer(None).etat == "hors_couverture"
    assert evaluer(0).etat == "zero"
    assert evaluer(3.2).etat == "valeur"


def test_un_zero_n_est_jamais_un_secret():
    e = evaluer(0, secret_source=False)
    assert e.etat == "zero" and e.diffusable


def test_rg16_declassement_sous_100():
    e = evaluer(12.0, fiabilite_base="A", denominateur=80)
    assert e.fiabilite == "B"
    assert any("100" in r for r in e.raisons)


def test_rg41_effectifs_du_recensement():
    assert fiabilite_recensement(600) == "A"
    assert fiabilite_recensement(500) == "A"
    assert fiabilite_recensement(499) == "B"
    assert fiabilite_recensement(199) == "C"
    assert evaluer(10.0, fiabilite_base="B", effectif_rp=150).fiabilite == "C"
    assert evaluer(10.0, fiabilite_base="A", effectif_rp=300).fiabilite == "B"
    # le niveau retenu est toujours le plus prudent des deux
    assert evaluer(10.0, fiabilite_base="C", effectif_rp=900).fiabilite == "C"


def test_position_rg19():
    assert mot_position(5, 3, 7) == "proche"
    assert mot_position(3, 3, 7) == "proche"
    assert mot_position(8, 3, 7) == "plus élevée"
    assert mot_position(2, 3, 7) == "plus faible"


def test_tranches_bornes_inferieures_incluses():
    assert tranche(199) == 0
    assert tranche(200) == 1
    assert tranche(3500) == 4
    assert tranche(10_000_000) == 6
    assert libelle_tranche(0) == "moins de 200 habitants"
    assert libelle_tranche(3) == "de 2 000 à 3 499 habitants"


def test_nombres_a_la_francaise():
    assert formater(161830) == "161 830"
    assert formater(4005.4, 1) == "4 005,4"
    assert formater(None) is None
    assert formater(-2.04, 1) == "\u22122,0"
    assert formater(0.44, 1, signe=True) == "+0,4"
    assert formater(-0.04, 1, signe=True) == "0,0"


def test_phrase_sans_date_en_dur():
    assert phrase("{valeur} € {periode_texte}.", "X", "12", "2018-2025") == "12 € de 2018 à 2025."
    assert phrase("{valeur} € {periode_texte}.", "X", "12", "2024") == "12 € en 2024."
    assert phrase("{valeur}", "X", None, "2024") is None
