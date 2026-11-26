"""Blasons des communes (Wikidata, Wikimedia Commons) : auteur lu dans la description du fichier, publication des
seules communes du territoire, avec leur mention."""

import csv

from proto import blasons


def test_auteur_lu_dans_la_description_du_fichier():
    a = blasons.auteur_du_texte
    assert a("{{COAInformation\n |artist         = {{u|spax89}}\n |source = {{own}}\n}}") == "spax89"
    assert a("{{COAInformation\n |artist      = {{U|Thom.Lanaud}}\n}}") == "Thom.Lanaud"
    # Champ vide : l'auteur du modèle de licence.
    assert a("{{Information\n|author =\n|source = {{own}}\n}}\n{{PD-self|author=[[User:spax89|spax89]]}}") == "spax89"
    assert a("|Auteur = [[:fr:Utilisateur:Pymouss|Pymouss]]\n") == "Pymouss"
    # « Travail personnel » n'est pas un auteur : pas de blason plutôt qu'une mention incomplète.
    assert a("|author = {{own}}\n") == ""
    assert a("") == ""


def test_publication_des_seules_communes_du_territoire(tmp_path):
    brutes, sortie = tmp_path / "brutes", tmp_path / "site"
    (brutes / "S357" / "vignettes").mkdir(parents=True)
    with open(brutes / "S357" / "blasons.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=blasons.CHAMPS, lineterminator="\n")
        w.writeheader()
        w.writerow({"code": "21001", "fichier_commons": "A.svg", "vignette": "x", "auteur": "Ana",
                    "licence": "CC BY-SA 4.0", "licence_url": "https://cc/by-sa", "page": blasons.PAGE + "A.svg"})
        w.writerow({"code": "21002", "fichier_commons": "B.svg", "vignette": "x", "auteur": "Bo",
                    "licence": "Public domain", "licence_url": "", "page": blasons.PAGE + "B.svg"})
        w.writerow({"code": "21003", "fichier_commons": "C.svg", "vignette": "x", "auteur": "Cy",
                    "licence": "CC BY-SA 4.0", "licence_url": "https://cc/by-sa", "page": blasons.PAGE + "C.svg"})
    for code in ("21001", "21002"):  # 21003 sans vignette : rien n'est publié pour elle
        (brutes / "S357" / "vignettes" / f"{code}.png").write_bytes(b"\x89PNG")
    b = blasons.publier(sortie, ["21001", "21003", "21099"], brutes=brutes)
    assert set(b["mentions"]) == {"21001"}
    assert b["mentions"]["21001"] == ["Ana", 0, "A.svg"]
    assert b["licences"] == [["CC BY-SA 4.0", "https://cc/by-sa"]]
    assert sorted(p.name for p in (sortie / "blasons").iterdir()) == ["21001.png"]
    assert blasons.publier(sortie, ["21001"], brutes=tmp_path / "vide") is None
