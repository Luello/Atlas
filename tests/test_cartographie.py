

def test_seuils_sans_aucune_valeur():
    from proto.cartographie import seuils_quantiles

    assert seuils_quantiles([], 1) == []


def test_voisines_par_frontiere_partagee_et_non_par_un_coin():
    from proto.cartographie import voisinages

    def carre(code, dep, x, y):
        a = [[x, y], [x + 1, y], [x + 1, y + 1], [x, y + 1], [x, y]]
        return {"properties": {"code": code, "departement": dep}, "geometry": {"type": "Polygon", "coordinates": [a]}}

    features = [carre("21001", "21", 0, 0), carre("21002", "21", 1, 0), carre("21003", "21", 1, 1),
                carre("89001", "89", -1, 0), carre("89002", "89", -1, 1)]
    paires = voisinages(features, "21")
    # Une frontière partagée, dans les deux sens entre communes du département ; une seule fois vers l'extérieur.
    assert {("21001", "21002"), ("21002", "21001"), ("21002", "21003"), ("21003", "21002"),
            ("21001", "89001")} <= paires
    # Un simple coin commun ne fait pas des voisines ; deux communes extérieures ne sont jamais listées.
    assert ("21001", "21003") not in paires and ("21001", "89002") not in paires
    assert not any(a.startswith("89") for a, _ in paires)
