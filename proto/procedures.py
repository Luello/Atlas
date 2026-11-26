"""Procédures collectives publiées au BODACC (demande de T du 15 novembre : la vie économique des entreprises).

Le BODACC (Bulletin officiel des annonces civiles et commerciales, DILA) publie chaque jugement d'un tribunal sur une
entreprise en difficulté : ouverture d'une sauvegarde, d'un redressement ou d'une liquidation judiciaire, plan,
clôture. Les annonces de la famille « procédures collectives » du département sont lues sur le portail de la DILA, puis
réduites, dès l'acquisition, à ce que la chaîne compte : l'identifiant de l'annonce, sa date de parution, son type
(annonce, rectificatif, annulation), le numéro SIREN de l'entreprise, la famille, la nature et la date du jugement.

Rien de personnel n'est gardé (RG31) : ni le nom de l'entreprise ou de son dirigeant, ni l'adresse, ni le texte du
jugement, qui nomme souvent les mandataires et parfois les personnes. Le numéro SIREN ne sert qu'à rattacher
l'entreprise à la commune de son siège, d'après le répertoire SIRENE (S347) ; il n'est jamais publié. Les fiches ne
publient que des nombres (décision 23 d'`ATTENTES.md`, qui attend T).
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import json
import re

import requests

from .config import CONFIG
from .gouvernance import _ecrire

BODACC = "https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales"
COLONNES = ["identifiant", "parution", "type_avis", "siren", "famille", "nature", "date_jugement"]
CHAMPS_LUS = "id,dateparution,typeavis,registre,jugement"
# Début de chaque mois, en minuscules : les annonces anciennes ont parfois perdu leurs accents (« d�cembre »).
MOIS = [("janv", 1), ("f", 2), ("mars", 3), ("avr", 4), ("mai", 5), ("juin", 6), ("juil", 7), ("ao", 8), ("sep", 9),
        ("oct", 10), ("nov", 11), ("d", 12)]


def date_du_jugement(texte: str | None) -> str:
    """« 2017-12-01 », « 4 décembre 2009 » ou « 1er juillet 2008 » (espaces insécables compris) → date ISO ; chaîne
    vide si la date ne se lit pas : elle n'est jamais devinée."""
    t = re.sub(r"\s+", " ", (texte or "").replace("\xa0", " ")).strip()
    m = re.fullmatch(r"((?:19|20)\d\d)-(\d\d)-(\d\d)", t)
    if m:
        annee, mois, jour = (int(x) for x in m.groups())
    else:
        m = re.fullmatch(r"(\d{1,2})(?:er)? (\S+) ((?:19|20)\d\d)", t)
        if not m:
            return ""
        mot = m.group(2).lower()
        mois = next((n for debut, n in MOIS if mot.startswith(debut)), None)
        if mois is None:
            return ""
        jour, annee = int(m.group(1)), int(m.group(3))
    try:
        return dt.date(annee, mois, jour).isoformat()
    except ValueError:
        return ""


def siren_du_registre(registre: str | None) -> str:
    """« 422 188 854,422188854 » → « 422188854 » ; chaîne vide quand l'annonce n'a pas de numéro."""
    m = re.search(r"(?<!\d)\d{9}(?!\d)", (registre or "").replace(" ", "").replace("\xa0", ""))
    return m.group(0) if m else ""


def reduire(texte: str) -> list[list[str]]:
    """Export CSV du portail (séparateur « ; ») → une ligne par annonce, aux seules colonnes de `COLONNES`."""
    lignes = []
    for r in csv.DictReader(io.StringIO(texte.lstrip("﻿")), delimiter=";"):
        try:
            jugement = json.loads(r.get("jugement") or "{}")
        except json.JSONDecodeError:
            jugement = {}
        if not isinstance(jugement, dict):
            jugement = {}
        lignes.append([r.get("id") or "", r.get("dateparution") or "", r.get("typeavis") or "",
                       siren_du_registre(r.get("registre")), jugement.get("famille") or "",
                       jugement.get("nature") or "", date_du_jugement(jugement.get("date"))])
    return sorted(lignes)


def acquerir_bodacc(c: dict, session: requests.Session):
    """Annonces de la famille du contrat (procédures collectives) pour le département, réduites (voir plus haut)."""
    from .acquisition import ErreurAcquisition, Fichier, _get, sha256

    a = c["acquisition"]
    ou = f'numerodepartement="{a["departement"]}" and familleavis="{a["famille"]}"'
    attendu = _get(session, f"{BODACC}/records", params={"where": ou, "limit": 0}).json()["total_count"]
    url = f"{BODACC}/exports/csv"
    texte = _get(session, url, params={"where": ou, "select": CHAMPS_LUS, "delimiter": ";"},
                 timeout=600).content.decode("utf-8")
    lignes = reduire(texte)
    if len(lignes) != attendu:
        raise ErreurAcquisition(f"{c['id']} : export incomplet du BODACC, {len(lignes)} annonces sur {attendu}.")
    chemin = CONFIG.brutes / c["id"] / "procedures_collectives.csv"
    _ecrire(chemin, COLONNES, lignes)
    derniere = max((x[1] for x in lignes), default="")
    titre = f"BODACC, procédures collectives du département : {len(lignes)} annonces parues jusqu'au {derniere}"
    return [Fichier(c["id"], chemin, f"{url}?where={requests.utils.quote(ou)}&select={CHAMPS_LUS}", sha256(chemin),
                    chemin.stat().st_size, titre)]
