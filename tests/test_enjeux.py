"""Synthèses par enjeu : phrases par modèles, positions dans le groupe, aucune valeur inventée."""

from proto.enjeux import enjeux


def bloc(ident, valeur="12,0", position="plus élevée", etat="valeur", unite="%"):
    return {"id": ident, "libelle": f"Indicateur {ident}", "unite": unite, "etat": etat, "valeur_texte": valeur,
            "theme_slug": "t", "comparaison": {"position": position} if position else None}


def test_enjeu_situe_chaque_repere_et_compte_les_ecarts():
    blocs = [bloc("D04"), bloc("D05", position="proche"), bloc("D07", position="plus faible"),
             bloc("S01", etat="secret")]
    e = next(x for x in enjeux(blocs) if x["id"] == "vieillissement")
    assert e["lignes"][0]["texte"] == ("Indicateur D04 : 12,0 %, au-dessus de la moitié centrale des communes "
                                       "semblables.")
    assert e["lignes"][3]["texte"] == "Indicateur S01 : pas de valeur publiée pour ce territoire."
    assert e["bilan"] == "2 repères sur 3 s'écartent des communes semblables."


def test_enjeu_sans_comparaison_ou_avec_un_seul_repere():
    sans = [bloc(i, position=None) for i in ("M01", "M02")]
    e = next(x for x in enjeux(sans) if x["id"] == "mobilite")
    assert e["bilan"] == "Ces valeurs ne sont pas comparées à des territoires semblables à cette échelle."
    assert not [x for x in enjeux([bloc("L06")]) if x["id"] == "precarite_energetique"]
