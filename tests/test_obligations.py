"""Jeux de test par règle d'applicabilité (F-ADM-05) : au-dessus, en dessous, au seuil, donnée absente.

Les valeurs ci-dessous sont des cas de test, pas des données de territoires réels.
"""

from __future__ import annotations

import pytest

from proto.obligations import (
    A_VERIFIER,
    MENTION,
    NE_S_APPLIQUE_PAS,
    S_APPLIQUE,
    Donnee,
    Options,
    charger_registre,
    evaluer,
    fiche_obligation,
    obligations_applicables,
    options_proposees,
    publiable,
)

REGISTRE = charger_registre()
OBLIGATIONS = REGISTRE["obligations"]
PAR_ID = {ob["id"]: ob for ob in OBLIGATIONS}
SEUILS = [ob for ob in OBLIGATIONS if ob["condition"]["type"] == "seuil"]


def pop(valeur, concept="population_totale", etat="valeur", millesime="2023"):
    return {concept: Donnee(concept, valeur, etat, millesime, "test")}


def type_de(ob):
    return ob["territoires"][0]


# --- Le registre lui-même -------------------------------------------------------------------------------------


def test_registre_est_un_brouillon_non_publiable():
    assert REGISTRE["publiable"] is False
    assert not any(publiable(ob) for ob in OBLIGATIONS)


def test_identifiants_uniques_et_champs_obligatoires():
    ids = [ob["id"] for ob in OBLIGATIONS]
    assert len(ids) == len(set(ids))
    for ob in OBLIGATIONS:
        for champ in ("intitule", "territoires", "texte", "condition", "periodicite", "verification"):
            assert champ in ob, (ob["id"], champ)
        if ob["verification"]["statut"] == "texte_verifie":
            assert ob["verification"]["verifie_le"]
            assert ob["texte"]["url"].startswith("https://www.legifrance.gouv.fr/")
            assert ob["texte"]["citation"].strip()
        else:
            assert ob["verification"]["raison"].strip()


@pytest.mark.parametrize("ob", SEUILS, ids=lambda o: o["id"])
def test_chaque_seuil_est_cite_dans_le_texte(ob):
    """Garde-fou contre un seuil inventé : le nombre figure dans la citation de l'article."""
    s = f"{ob['condition']['seuil']:,}".replace(",", " ")
    assert s in " ".join(ob["texte"]["citation"].split()), ob["id"]


@pytest.mark.parametrize("ob", SEUILS, ids=lambda o: o["id"])
def test_population_exigee_est_la_population_totale(ob):
    assert ob["condition"]["concept"] == "population_totale"


# --- Un jeu de test par règle de seuil -------------------------------------------------------------------------


def attendu_si_franchi(ob):
    return A_VERIFIER if ob["condition"].get("condition_locale") else S_APPLIQUE


@pytest.mark.parametrize("ob", SEUILS, ids=lambda o: o["id"])
def test_seuil_au_dessus(ob):
    r = evaluer(ob, type_de(ob), pop(ob["condition"]["seuil"] + 1))
    assert r.resultat == attendu_si_franchi(ob)
    assert r.justification.valeur == ob["condition"]["seuil"] + 1
    assert r.justification.millesime == "2023"
    assert r.justification.seuil and r.justification.url and r.justification.article
    assert r.justification.mention == MENTION


@pytest.mark.parametrize("ob", SEUILS, ids=lambda o: o["id"])
def test_seuil_en_dessous(ob):
    r = evaluer(ob, type_de(ob), pop(ob["condition"]["seuil"] - 1))
    assert r.resultat == NE_S_APPLIQUE_PAS


@pytest.mark.parametrize("ob", SEUILS, ids=lambda o: o["id"])
def test_juste_au_seuil(ob):
    """« au moins N » ou « N et plus » : N s'applique ; « plus de N » ou « N et moins exclus » : N ne s'applique pas."""
    r = evaluer(ob, type_de(ob), pop(ob["condition"]["seuil"]))
    if ob["condition"]["operateur"] == ">=":
        assert r.resultat == attendu_si_franchi(ob)
    else:
        assert r.resultat == NE_S_APPLIQUE_PAS


@pytest.mark.parametrize("ob", SEUILS, ids=lambda o: o["id"])
def test_donnee_absente(ob):
    r = evaluer(ob, type_de(ob), {})
    assert r.resultat == A_VERIFIER
    assert "pas disponible" in r.justification.raisons[0]


@pytest.mark.parametrize("etat", ["secret", "non_diffuse_maille", "hors_couverture", "pas_encore_disponible",
                                  "sans_objet"])
@pytest.mark.parametrize("ob", SEUILS, ids=lambda o: o["id"])
def test_donnee_non_concluante_jamais_ne_s_applique_pas(ob, etat):
    r = evaluer(ob, type_de(ob), pop(1, etat=etat))
    assert r.resultat == A_VERIFIER


def test_zero_vrai_est_concluant():
    r = evaluer(PAR_ID["OBL-REGLEMENT"], "commune", pop(0, etat="zero"))
    assert r.resultat == NE_S_APPLIQUE_PAS


def test_etat_inconnu_refuse():
    with pytest.raises(ValueError):
        Donnee("population_totale", 1, "vide")


# --- Population municipale : jamais substituée sans règle validée ------------------------------------------------


@pytest.mark.parametrize("ob", SEUILS, ids=lambda o: o["id"])
def test_population_municipale_seule_donne_a_verifier_par_defaut(ob):
    r = evaluer(ob, type_de(ob), pop(ob["condition"]["seuil"] * 10, concept="population_municipale"))
    assert r.resultat == A_VERIFIER


MINORANT = Options(minorants={"population_totale": ["population_municipale"]})


@pytest.mark.parametrize("ob", SEUILS, ids=lambda o: o["id"])
def test_minorant_propose_au_dessus(ob):
    r = evaluer(ob, type_de(ob), pop(ob["condition"]["seuil"] + 1, concept="population_municipale"), MINORANT)
    assert r.resultat == attendu_si_franchi(ob)
    assert "population municipale" in r.justification.raisons[0]


@pytest.mark.parametrize("ob", SEUILS, ids=lambda o: o["id"])
def test_minorant_propose_en_dessous_reste_a_verifier(ob):
    """Sous le seuil, la population totale (plus grande) pourrait le franchir : on ne conclut pas."""
    r = evaluer(ob, type_de(ob), pop(ob["condition"]["seuil"] - 1, concept="population_municipale"), MINORANT)
    assert r.resultat == A_VERIFIER


def test_minorant_au_seuil():
    au_moins = PAR_ID["OBL-ROB"]
    plus_de = PAR_ID["OBL-EGALITE"]
    assert evaluer(au_moins, "commune", pop(3500, concept="population_municipale"), MINORANT).resultat == S_APPLIQUE
    assert evaluer(plus_de, "commune", pop(20000, concept="population_municipale"), MINORANT).resultat == A_VERIFIER


def test_population_totale_prime_sur_le_minorant():
    d = pop(3400) | pop(3600, concept="population_municipale")  # cas de test incohérent : la totale fait foi
    assert evaluer(PAR_ID["OBL-ROB"], "commune", d, MINORANT).resultat == NE_S_APPLIQUE_PAS


def test_millesime_non_admis():
    opts = Options(millesimes_admis=["2023"])
    r = evaluer(PAR_ID["OBL-ROB"], "commune", pop(5000, millesime="2022"), opts)
    assert r.resultat == A_VERIFIER and "2022" in r.justification.raisons[0]
    assert evaluer(PAR_ID["OBL-ROB"], "commune", pop(5000), opts).resultat == S_APPLIQUE


def test_options_proposees_du_registre():
    o = options_proposees(REGISTRE)
    assert o.minorants == {"population_totale": ["population_municipale"]}


# --- Condition locale inconnue (compétence, mode de gestion) ---------------------------------------------------


def test_condition_locale_ne_conclut_jamais_s_applique():
    ob = PAR_ID["OBL-CCSPL-COMMUNE"]
    r = evaluer(ob, "commune", pop(10001))
    assert r.resultat == A_VERIFIER
    assert any("délégué" in x for x in r.justification.raisons)
    assert evaluer(ob, "commune", pop(10000)).resultat == NE_S_APPLIQUE_PAS


# --- Règle sur indicateur publié par l'État (SRU) ----------------------------------------------------------------


def sru(soumise, exemptee="0"):
    d = {}
    if soumise is not None:
        d["sru_soumise"] = Donnee("sru_soumise", soumise, "valeur", "2026", "S075")
    if exemptee is not None:
        d["sru_exemptee"] = Donnee("sru_exemptee", exemptee, "valeur", "2026-2028", "S075")
    return d


def test_sru_soumise():
    r = evaluer(PAR_ID["OBL-SRU"], "commune", sru("1"))
    assert r.resultat == S_APPLIQUE and r.justification.source == "S075" and r.justification.millesime == "2026"


def test_sru_non_soumise():
    assert evaluer(PAR_ID["OBL-SRU"], "commune", sru("0")).resultat == NE_S_APPLIQUE_PAS


def test_sru_exemptee():
    r = evaluer(PAR_ID["OBL-SRU"], "commune", sru("1", "1"))
    assert r.resultat == NE_S_APPLIQUE_PAS and "exemptées" in r.justification.raisons[0]


def test_sru_commune_absente_de_la_liste():
    assert evaluer(PAR_ID["OBL-SRU"], "commune", {}).resultat == A_VERIFIER


def test_sru_exemption_inconnue():
    assert evaluer(PAR_ID["OBL-SRU"], "commune", sru("1", None)).resultat == A_VERIFIER


def test_sru_secret():
    d = {"sru_soumise": Donnee("sru_soumise", None, "secret")}
    assert evaluer(PAR_ID["OBL-SRU"], "commune", d).resultat == A_VERIFIER


def test_sru_valeur_numerique():
    assert evaluer(PAR_ID["OBL-SRU"], "commune", sru(1.0, 0.0)).resultat == S_APPLIQUE


# --- Non calculable, non vérifié, type de territoire ------------------------------------------------------------


@pytest.mark.parametrize("ident", ["OBL-PCS", "OBL-DICRIM"])
def test_non_calculable_toujours_a_verifier(ident):
    r = evaluer(PAR_ID[ident], "commune", pop(100000))
    assert r.resultat == A_VERIFIER and r.justification.raisons[0]


def test_texte_non_verifie_toujours_a_verifier():
    r = evaluer(PAR_ID["OBL-PLH"], "epci", pop(10**6))
    assert r.resultat == A_VERIFIER and "pas encore été vérifié" in r.justification.raisons[0]


def test_type_de_territoire():
    assert evaluer(PAR_ID["OBL-PCAET"], "commune", pop(10**6)) is None
    communes = obligations_applicables(OBLIGATIONS, "commune", pop(4000))
    epci = obligations_applicables(OBLIGATIONS, "epci", pop(4000))
    assert {r.obligation for r in communes} & {r.obligation for r in epci} == set()
    assert len(communes) + len(epci) == len(OBLIGATIONS)


def test_moteur_pur_et_deterministe():
    d = pop(4000)
    assert obligations_applicables(OBLIGATIONS, "commune", d) == obligations_applicables(OBLIGATIONS, "commune", d)


def test_raisons_en_clair_sans_code_de_regle():
    for ob in OBLIGATIONS:
        for donnees in ({}, pop(10**6), pop(1)):
            r = evaluer(ob, type_de(ob), donnees)
            assert not any("RG" in x for x in r.justification.raisons)


# --- Fiche d'une obligation (F-OBL-06) ---------------------------------------------------------------------------


def test_fiche_obligation_compte_sans_classer():
    ob = PAR_ID["OBL-ROB"]
    resultats = [evaluer(ob, "commune", pop(v)) for v in (100, 3499, 3500, 9000)] + \
                [evaluer(ob, "commune", {})]
    f = fiche_obligation(ob, resultats)
    assert f["nombre"] == {"S'applique": 2, "Ne s'applique pas": 2, "À vérifier localement": 1}
    assert f["seuil"] == "au moins 3 500 habitants"
    assert f["publiable"] is False and f["mention"] == MENTION
    assert "codes" not in f and "classement" not in f
