

def test_seuils_sans_aucune_valeur():
    from proto.cartographie import seuils_quantiles

    assert seuils_quantiles([], 1) == []
