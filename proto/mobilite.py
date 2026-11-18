"""Versement mobilité : taux en vigueur sur chaque commune (lot « Ce qui finance », table de l'URSSAF).

Source : la table des taux de versement mobilité, de versement mobilité additionnel et de versement mobilité régional
et rural, par commune et avec leur date d'effet, publiée par l'Urssaf Caisse nationale sur open.urssaf.fr (jeu
« table_taux_vmrr », licence ODbL). Seules les lignes des communes du département sont lues, dans un ordre fixé (H1).
La date de mise à jour de la table est gardée à côté (`table.csv`) : un taux est dit en vigueur à cette date, jamais à
la date du jour, qui changerait les fiches d'une exécution à l'autre.

Un taux est une part des rémunérations versées par les employeurs d'au moins onze salariés : versement mobilité voté
par l'autorité organisatrice de la mobilité (articles L. 2333-64 et suivants du code général des collectivités
territoriales), versement régional et rural voté par le conseil régional, dans la limite de 0,15 % (article
L. 4332-8-1). La table ne nomme pas la collectivité qui a voté chaque taux (ses codes de partenaire sont propres à
l'URSSAF) : rien n'est rattaché à une collectivité par déduction.

Constaté le 18 novembre 2026, table mise à jour le 9 septembre 2026 : 701 codes de commune en Côte-d'Or, chacun avec
une seule ligne sans date de fin. 698 sont les communes du millésime ; les trois autres sont d'anciennes communes
(Crimolois, Ivry-en-Montagne, Vauchignon) dont les lignes n'ont pas été closes. Elles ne sont jamais lues : chaque
commune a sa propre ligne. Versement mobilité dans 21 des 23 communes de Dijon Métropole (la table n'en porte pas à
Corcelles-les-Monts ni à Flavignerot) et dans les 48 communes de la communauté d'agglomération de Beaune ; versement
régional et rural dans toutes les communes depuis le 1er janvier 2026.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta

import requests

from .finances import ecrire_csv

CHAMPS = ["code_commune", "date_debut", "date_fin", "taux_vm", "taux_vma", "taux_vmr"]
# Colonne de la table, nom public ; le versement additionnel n'est montré que là où il existe.
VERSEMENTS = (("taux_vm", "Versement mobilité"), ("taux_vma", "Versement mobilité additionnel"),
              ("taux_vmr", "Versement mobilité régional et rural"))
MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre")
NOMMEES = 5  # au-delà, les communes d'un même taux sont comptées, pas nommées


def date_en_mots(aaaammjj: str) -> str:
    """« 20111001 » ou « 2011-10-01 » → « 1er octobre 2011 »."""
    d = aaaammjj.replace("-", "")
    jour = int(d[6:8])
    return f"{'1er' if jour == 1 else jour} {MOIS[int(d[4:6]) - 1]} {d[:4]}"


def taux_en_mots(v: float) -> str:
    return f"{v:g}".replace(".", ",") + " %"


# --------------------------------------------------------------------------- acquisition


def acquerir_versement_mobilite(c: dict, session: requests.Session):
    """Lignes des communes du département, réduites aux champs de `CHAMPS`, triées par commune et date d'effet ; date
    de mise à jour de la table, lue dans ses métadonnées."""
    from .acquisition import ErreurAcquisition, Fichier, _get, sha256, telecharger, verifier_lignes
    from .config import CONFIG

    a = c["acquisition"]
    base = f"{a['portail']}/api/explore/v2.1/catalog/datasets/{a['jeu']}"
    meta = _get(session, base).json()
    manquants = [x for x in CHAMPS if x not in {f["name"] for f in meta.get("fields", [])}]
    if manquants:
        raise ErreurAcquisition(f"champs absents du jeu {a['jeu']} : {', '.join(manquants)}.")
    modifie = str(meta.get("metas", {}).get("default", {}).get("modified") or "")[:10]
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", modifie):
        raise ErreurAcquisition(f"date de mise à jour illisible dans les métadonnées du jeu {a['jeu']}.")
    ou = f'startswith(code_commune, "{a["filtre_departement"]}")'
    url = (f"{base}/exports/csv?delimiter=%3B&select={requests.utils.quote(', '.join(CHAMPS))}"
           f"&where={requests.utils.quote(ou)}&order_by={requests.utils.quote('code_commune, date_debut')}")
    dossier = CONFIG.brutes / c["id"]
    dest = dossier / "taux.csv"
    empreinte, taille = telecharger(session, url, dest)
    verifier_lignes(dest, _get(session, f"{base}/records", params={"where": ou, "limit": 0}).json()["total_count"])
    table = dossier / "table.csv"
    ecrire_csv(table, ["jeu", "modifie_le"], [[a["jeu"], modifie]])
    return [Fichier(c["id"], dest, url, empreinte, taille, f"{a['jeu']} (mise à jour du {modifie})"),
            Fichier(c["id"], table, base, sha256(table), table.stat().st_size, f"Mise à jour de la table : {modifie}")]


# --------------------------------------------------------------------------- lecture


def _taux(v) -> float | None:
    try:
        return float(v) if v not in (None, "") else None
    except ValueError:
        return None


def _lendemain(aaaammjj: str) -> str:
    d = date(int(aaaammjj[:4]), int(aaaammjj[4:6]), int(aaaammjj[6:8])) + timedelta(days=1)
    return d.strftime("%Y%m%d")


@dataclass
class Taux:
    """Un versement sur une commune, à la date de mise à jour de la table : taux en vigueur (None : aucun), date
    depuis laquelle il est inchangé, taux de la période juste avant, prochain changement déjà publié."""
    valeur: float | None
    depuis: str | None
    avant: float | None
    a_venir: tuple[float | None, str] | None

    def en_mots(self, separateur: str = " · ") -> str:
        parts = []
        if self.valeur is None:
            parts.append("aucun" + (f" depuis le {date_en_mots(self.depuis)}" if self.avant is not None else ""))
        else:
            parts.append(f"{taux_en_mots(self.valeur)} depuis le {date_en_mots(self.depuis)}")
        if self.avant is not None:
            parts.append(f"{taux_en_mots(self.avant)} auparavant")
        if self.a_venir:
            v, d = self.a_venir
            parts.append(f"{taux_en_mots(v) if v is not None else 'aucun'} à partir du {date_en_mots(d)}")
        return separateur.join(parts)

    @property
    def present(self) -> bool:
        return self.valeur is not None or self.avant is not None or bool(self.a_venir)


class VersementMobilite:
    """Taux des trois versements par commune (code du millésime), à la date de mise à jour de la table."""

    def __init__(self, con):
        from .chargement import colonnes, existe  # chargement importe l'acquisition, qui importe ce module

        self.reference: str | None = None
        self.lignes: dict[str, list[tuple[str, str | None, list[float | None]]]] = defaultdict(list)
        if not existe(con, "brut_S354") or "modifie_le" not in colonnes(con, "brut_S354"):
            return
        r = con.execute("SELECT max(modifie_le) FROM brut_S354 WHERE fichier LIKE '%table.csv'").fetchone()[0]
        self.reference = (r or "").replace("-", "") or None
        if not self.reference:  # sans date de référence, aucun taux n'est dit en vigueur
            return
        noms = ", ".join(c for c, _ in VERSEMENTS)
        for code, debut, fin, *taux in con.execute(
                f"SELECT code_commune, date_debut, date_fin, {noms} FROM brut_S354 WHERE fichier LIKE '%taux.csv' "
                "ORDER BY 1, 2").fetchall():
            self.lignes[code].append((debut, fin or None, [_taux(x) for x in taux]))

    @property
    def periode(self) -> str | None:
        return self.reference[:4] if self.reference else None

    @property
    def mise_a_jour(self) -> str:
        return date_en_mots(self.reference) if self.reference else ""

    def a(self, code: str) -> bool:
        return bool(self.lignes.get(code))

    def taux(self, code: str, i: int) -> Taux | None:
        """Versement n° `i` de `VERSEMENTS` sur la commune ; None si la commune n'est pas dans la table."""
        lignes = self.lignes.get(code)
        if not lignes or not self.reference:
            return None
        ref = self.reference
        k = next((n for n, (d, f, _) in enumerate(lignes) if d <= ref and (f is None or f >= ref)), None)
        if k is None:  # aucune ligne ne couvre la date : rien en vigueur, peut-être un taux à venir
            futur = next(((x[i], d) for d, _, x in lignes if d > ref and x[i] is not None), None)
            return Taux(None, None, None, futur)
        v = lignes[k][2][i]
        j = k
        while j > 0 and lignes[j - 1][2][i] == v and self._contigues(lignes[j - 1], lignes[j]):
            j -= 1
        avant = lignes[j - 1][2][i] if j > 0 and self._contigues(lignes[j - 1], lignes[j]) else None
        futur = next(((x[i], d) for d, _, x in lignes[k + 1:] if x[i] != v), None)
        return Taux(v, lignes[j][0], avant, futur)

    @staticmethod
    def _contigues(a, b) -> bool:
        return a[1] is not None and _lendemain(a[1]) == b[0]

    def present(self, codes: list[str], i: int) -> bool:
        """Le versement n° `i` existe, a existé juste avant ou est annoncé sur l'une des communes."""
        return any((t := self.taux(c, i)) is not None and t.present for c in codes)

    def note(self) -> str:
        return (f"Taux de la table publiée par l'URSSAF, mise à jour le {self.mise_a_jour} : une part des rémunérations "
                "versées par les employeurs d'au moins onze salariés. Le versement mobilité est voté par l'autorité "
                "organisatrice de la mobilité, le versement régional et rural par le conseil régional ; la table ne "
                "nomme pas la collectivité qui a voté chaque taux.")

    def resume(self, codes: list[str], noms: dict[str, str], i: int, ensemble: str = "ses communes") -> str | None:
        """Le versement n° `i` sur un ensemble de communes (`ensemble` : « ses communes du département »…) : un taux
        commun, ou chaque taux avec ses communes (nommées jusqu'à `NOMMEES`), les plus nombreuses d'abord ; None si
        aucune commune n'est dans la table."""
        groupes: dict[str, list[str]] = defaultdict(list)
        taux = {c: self.taux(c, i) for c in codes}
        for c, t in taux.items():
            groupes["absente" if t is None else taux_en_mots(t.valeur) if t.valeur is not None else "aucun"].append(c)
        if set(groupes) == {"absente"}:
            return None
        if len(groupes) == 1:
            cle = next(iter(groupes))
            depuis = {t.depuis for t in taux.values()}
            venir = {t.a_venir for t in taux.values()}
            texte = (f"aucun dans {ensemble}" if cle == "aucun" else f"{cle} dans toutes {ensemble}"
                     + (f" depuis le {date_en_mots(depuis.pop())}" if len(depuis) == 1 else ""))
            if len(venir) == 1 and (v := venir.pop()):
                texte += f" · {taux_en_mots(v[0]) if v[0] is not None else 'aucun'} à partir du {date_en_mots(v[1])}"
            return texte
        parts = []
        apres = {"aucun": 1, "absente": 2}  # à nombre égal : les taux, puis l'absence de versement, puis l'absence de ligne
        for cle, membres in sorted(groupes.items(), key=lambda x: (-len(x[1]), apres.get(x[0], 0), x[0])):
            n = f"{len(membres)} commune{'s' if len(membres) > 1 else ''}"
            nommes = f" ({', '.join(noms.get(c, c) for c in membres)})" if len(membres) <= NOMMEES else ""
            debut = {"absente": "hors de la table de l'URSSAF : ", "aucun": "aucun dans "}.get(cle, f"{cle} dans ")
            parts.append(f"{debut}{n}{nommes}")
        return " · ".join(parts)
