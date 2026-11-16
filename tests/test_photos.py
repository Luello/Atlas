"""Photos des lieux clés (Wikidata, Wikimedia Commons) : mention de l'auteur et licence, sans réseau."""

from proto import photos


def test_auteur_lisible_ou_photo_ecartee():
    """« Own work » n'est pas un auteur : la photo n'est pas reprise. Une longue mention garde le nom seul."""
    assert photos.auteur_court("Own work") == ""
    assert photos.auteur_court(photos.texte_brut('<a href="//commons.wikimedia.org/wiki/User:X">Christophe.Finot</a>')) \
        == "Christophe.Finot"
    longue = "This illustration was made by Jean Dupont. Please credit this : Jean Dupont / Wikimedia Commons"
    assert photos.auteur_court(longue) == "Jean Dupont"
    assert photos.texte_brut("  Ana &amp;  Luc ") == "Ana & Luc"


def test_seules_les_licences_libres_avec_mention_sont_gardees():
    for nom in ("CC BY-SA 4.0", "CC BY 3.0", "CC BY-SA 3.0 fr", "CC0", "Public domain", "PD-old"):
        assert photos.LICENCES.match(nom), nom
    for nom in ("GFDL", "All rights reserved", "CC BY-NC 2.0", ""):
        assert not photos.LICENCES.match(nom), nom


def test_mentions_compactes_licences_ecrites_une_fois():
    page = photos.PAGE
    index = {
        "PA1": {"auteur": "A", "licence": "CC BY-SA 4.0", "licence_url": "https://cc/by-sa/4.0", "page": page + "X.jpg"},
        "PA2": {"auteur": "B", "licence": "CC0", "licence_url": "", "page": page + "Y.jpg"},
        "PA3": {"auteur": "C", "licence": "CC BY-SA 4.0", "licence_url": "https://cc/by-sa/4.0", "page": "https://ailleurs/Z"},
    }
    mentions, licences = photos.attributions(index, ["PA1", "PA2", "PA3"])
    assert licences == [["CC BY-SA 4.0", "https://cc/by-sa/4.0"], ["CC0", ""]]
    assert mentions == {"PA1": ["A", 0, "X.jpg"], "PA2": ["B", 1, "Y.jpg"], "PA3": ["C", 0, "https://ailleurs/Z"]}


def test_nom_de_fichier_et_index_absent(tmp_path):
    assert photos.nom_fichier("http://commons.wikimedia.org/wiki/Special:FilePath/Eglise%20X.jpg") == "Eglise X.jpg"
    assert photos.lire_index(tmp_path / "absent.csv") == {}
