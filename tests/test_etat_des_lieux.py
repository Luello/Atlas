"""État des lieux d'un territoire sans comparaison (demande de T du 17 novembre) : les faits du territoire seul, chacun
avec sa source ; employeurs, associations, mairie et ses horaires ; rien sur les « semblables »."""

import json
import re

from proto.config import CONFIG
from proto.etat_des_lieux import horaires


def lire(chemin):
    return json.loads((CONFIG.sorties / "site" / chemin).read_text(encoding="utf-8"))


def section(fiche: dict, ident: str) -> list[dict]:
    return next(s for s in fiche["etat_des_lieux"] if s["id"] == ident)["lignes"]


def test_horaires_de_l_annuaire_en_phrases():
    plages = json.dumps([
        {"nom_jour_debut": "Mardi", "nom_jour_fin": "Vendredi", "valeur_heure_debut_1": "09:00:00",
         "valeur_heure_fin_1": "12:00:00", "valeur_heure_debut_2": "14:00:00", "valeur_heure_fin_2": "17:30:00",
         "commentaire": ""},
        {"nom_jour_debut": "Samedi", "nom_jour_fin": "Samedi", "valeur_heure_debut_1": "09:00:00",
         "valeur_heure_fin_1": "12:00:00", "commentaire": "semaines paires"},
        {"nom_jour_debut": "Jour inconnu", "valeur_heure_debut_1": "09:00:00", "valeur_heure_fin_1": "10:00:00"},
        {"nom_jour_debut": "Lundi", "nom_jour_fin": "Lundi"},
    ])
    assert horaires(plages) == ["Du mardi au vendredi : 9 h à 12 h, 14 h à 17 h 30",
                                "Samedi : 9 h à 12 h (semaines paires)"]
    # Une valeur illisible ou absente : rien, jamais d'horaire deviné.
    assert horaires("pas du json") == [] and horaires(None) == [] and horaires('{"a": 1}') == []


def test_etat_des_lieux_d_une_commune_sans_comparaison(chaine):
    dijon = lire("communes/21231-dijon.json")
    titres = [s["titre"] for s in dijon["etat_des_lieux"]]
    assert titres[0] == "Habitants" and "Rattachements" in titres
    # Employeurs : personnes morales du plus grand effectif déclaré au plus petit ; l'entrepreneur individuel est compté,
    # jamais nommé (RG31).
    emploi = next(ligne for ligne in section(dijon, "activites") if ligne.get("liste"))
    assert [x["nom"] for x in emploi["liste"]] == [
        "OFFICE PUBLIC DE L'HABITAT EXEMPLE", "TRANSPORTS URBAINS EXEMPLE",
        "CENTRE COMMUNAL D'ACTION SOCIALE DE DIJON (CCAS)"]
    assert emploi["texte"].startswith("4 établissements actifs inscrits au répertoire SIRENE, dont 4 employeurs.")
    assert "jamais nommés" in emploi["note"] and not any("300000002" in x["lien"] for x in emploi["liste"])
    assert emploi["liste"][0]["detail"] == "Location de logements · 1 000 à 1 999 salariés (2024)"
    assert emploi["source"] == "S347"
    # Associations actives, de la plus récente à la plus ancienne ; la dissoute n'y est pas.
    assos = section(dijon, "associations")[0]
    assert assos["texte"].startswith("3 associations actives ont leur siège ici.")
    assert [x["nom"] for x in assos["liste"]] == [
        "AMIS DE LA BIBLIOTHEQUE DE DIJON", "CLUB DE FOOTBALL DE DIJON", "COMITE DES FETES DE DIJON"]
    # La mairie : adresse, téléphone, horaires de l'annuaire de l'administration, liens.
    mairie = section(dijon, "services")[0]
    assert mairie["texte"].startswith("Mairie - Dijon : ") and mairie["source"] == "S344"
    assert [x["nom"] for x in mairie["liste"]] == ["Du lundi au vendredi : 8 h 30 à 12 h, 13 h 30 à 17 h"]
    assert {x["texte"] for x in mairie["liens"]} == {"Fiche sur Service-public.fr", "Site de la commune"}
    # Chaque fait a sa source ; aucun écart aux semblables, aucun rang, aucun code de règle.
    for s in dijon["etat_des_lieux"]:
        for ligne in s["lignes"]:
            assert ligne["texte"] and ligne["source"], ligne
    texte = json.dumps(dijon["etat_des_lieux"], ensure_ascii=False) + " ".join(dijon["resume"])
    assert not re.search(r"semblable|médiane|\brang\b|RG\d", texte)


def test_etat_des_lieux_d_une_intercommunalite_nomme_la_commune_de_chaque_employeur(chaine):
    epci = lire("intercommunalites/242100410-dijon-metropole.json")
    emploi = next(ligne for ligne in section(epci, "activites") if ligne.get("liste"))
    assert all(x["detail"].startswith("Dijon · ") for x in emploi["liste"])
    montbard = lire("communes/21425-montbard.json")
    assert [x["nom"] for x in section(montbard, "associations")[0]["liste"]] == ["CRECHE PARENTALE EXEMPLE"]
