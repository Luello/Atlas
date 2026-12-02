"""Calcul des indicateurs du prototype pour toutes les communes de France, puis des valeurs d'EPCI.

Chaque valeur passe par `regles.evaluer` : état (RG17), fiabilité (RG16, RG22, RG41), secret (RG42).
Un indicateur dont une mesure n'a pas été vérifiée n'est pas calculé : toutes ses valeurs prennent
l'état « pas encore disponible », avec la raison issue de la vérification.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

import duckdb
import yaml

from .acquisition import charger_contrats, contrat, lire_verrou
from .chargement import _colonne, colonnes, condition, existe, filtre_ofgl, table_brute
from .comparaison import references
from .config import CONFIG
from .entrepot import inserer, q
from .geographie import rattacher
from .regles import evaluer

NIVEAUX_GRILLE = {
    "1": "Grands centres urbains",
    "2": "Centres urbains intermédiaires",
    "3": "Ceintures urbaines",
    "4": "Petites villes",
    "5": "Bourgs ruraux",
    "6": "Rural à habitat dispersé",
    "7": "Rural à habitat très dispersé",
}


class Indisponible(Exception):
    pass


@dataclass
class Brut:
    valeur: float | None = None
    numerateur: float | None = None
    denominateur: float | None = None
    effectif: float | None = None
    secret: bool = False
    periode: str | None = None
    texte: str | None = None
    multiple: bool = False


def definitions() -> dict[str, dict]:
    with open(CONFIG.indicateurs, encoding="utf-8") as f:
        return {d["id"]: d for d in yaml.safe_load(f)["indicateurs"]}


def nombre(texte) -> float | None:
    if texte is None:
        return None
    t = str(texte).strip().replace(" ", "").replace("\xa0", "").replace(" ", "").replace(",", ".")
    if t == "" or t.lower() in ("s", "nd", "n/a", "na", "-", "…"):
        return None
    try:
        return float(t)
    except ValueError:
        return None


def est_secret(texte) -> bool:
    return str(texte).strip().lower() == "s" if texte is not None else False


def verif(con, source: str, cle: str) -> dict:
    r = con.execute("SELECT statut, resolu, detail FROM verif WHERE source = ? AND cle IN (?, '*')",
                    [source, cle]).fetchone()
    if r is None:
        raise Indisponible(f"source {source} non vérifiée (lancer proto verifier)")
    statut, resolu, detail = r
    if statut != "ok":
        raise Indisponible(f"{source} {cle} : {detail}"[:300])
    return {"resolu": json.loads(resolu) if resolu else None, "detail": detail}


# --------------------------------------------------------------------------- lecture des mesures


def serie_melodi(con, sid: str, cle: str, periode: str | None = None) -> dict[str, Brut]:
    verif(con, sid, cle)
    c = contrat(sid)
    filtres = c["mesures"][cle]["filtres"]
    table = table_brute(sid)
    cols = colonnes(con, table)
    conds = [f"{q(_colonne(cols, 'GEO_OBJECT'))} = 'COM'"] if _colonne(cols, "GEO_OBJECT") else []
    conds += [condition(_colonne(cols, d), m) for d, m in filtres.items()]
    tp = _colonne(cols, "TIME_PERIOD")
    if tp and periode is None:
        periode = con.execute(f"SELECT max({q(tp)}) FROM {table} WHERE {' AND '.join(conds)}").fetchone()[0]
    if tp:
        conds.append(f"{q(tp)} = '{periode}'")
    statut = _colonne(cols, "OBS_STATUS") or _colonne(cols, "CONF_STATUS")
    if any(isinstance(m, list) for m in filtres.values()):  # plusieurs modalités : leur somme, par commune
        lignes = con.execute(f"SELECT GEO, sum(TRY_CAST(OBS_VALUE AS DOUBLE)), NULL FROM {table} "
                             f"WHERE {' AND '.join(conds)} GROUP BY GEO").fetchall()
    else:
        lignes = con.execute(
            f"SELECT GEO, OBS_VALUE, {q(statut) if statut else 'NULL'} FROM {table} WHERE {' AND '.join(conds)}"
        ).fetchall()
    secret_possible = "secret" in c
    sortie = {}
    for code, val, st in lignes:
        v = nombre(val)
        secret = secret_possible and (v is None or str(st or "").upper() in ("C", "D", "N", "Q", "S"))
        sortie[str(code).zfill(5)] = Brut(valeur=v, secret=secret, periode=str(periode) if periode else None)
    return sortie


def _somme(liste: list[Brut], attr: str) -> float | None:
    vals = [getattr(b, attr) for b in liste]
    return None if any(v is None for v in vals) else sum(vals)


def vers_2026(con, donnees: dict[str, Brut], additif: bool) -> dict[str, Brut]:
    """Rattache des codes d'une géographie antérieure au COG 2026 ; somme si additif, sinon marque
    les communes issues d'une fusion comme non comparables (une médiane ne s'additionne pas)."""
    passage = dict(con.execute("SELECT ancien_code, code FROM ref_passage").fetchall())
    regroupe: dict[str, list[Brut]] = {}
    for code, b in donnees.items():
        cible = passage.get(code)
        if cible:
            regroupe.setdefault(cible, []).append(b)
    sortie = {}
    for code, liste in regroupe.items():
        if len(liste) == 1:
            sortie[code] = liste[0]
        elif additif:
            sortie[code] = Brut(valeur=_somme(liste, "valeur"), numerateur=_somme(liste, "numerateur"),
                                denominateur=_somme(liste, "denominateur"), effectif=_somme(liste, "effectif"),
                                secret=any(b.secret for b in liste), periode=liste[0].periode)
        else:
            sortie[code] = Brut(multiple=True, periode=liste[0].periode)
    return sortie


def lire_colonnes(con, sid: str, cle_code: str, cles: list[str]) -> tuple[str, dict[str, list[str]]]:
    code = verif(con, sid, cle_code)["resolu"][0]
    autres = {k: verif(con, sid, k)["resolu"] for k in cles}
    return code, autres


# --------------------------------------------------------------------------- types de calcul


def calc_referentiel_population(con, d) -> dict[str, Brut]:
    return {code: Brut(valeur=pop, numerateur=pop, periode="2023")
            for code, pop in con.execute("SELECT code, population FROM ref_communes").fetchall()}


def calc_evolution(con, d) -> dict[str, Brut]:
    cal = d["calcul"]
    recente = serie_melodi(con, cal["source"], cal["mesure"])
    if not recente:
        raise Indisponible("aucune valeur récente")
    annee = int(next(iter(recente.values())).periode)
    ancienne = serie_melodi(con, cal["source"], cal["mesure"], str(annee - cal["ecart"]))
    sortie = {}
    for code, b in recente.items():
        a = ancienne.get(code)
        if a and a.valeur and b.valeur is not None:
            taux = ((b.valeur / a.valeur) ** (1 / cal["ecart"]) - 1) * 100
            sortie[code] = Brut(valeur=taux, numerateur=b.valeur, denominateur=a.valeur,
                                periode=f"{annee - cal['ecart']}-{annee}")
    return sortie


def calc_ratio(con, d) -> dict[str, Brut]:
    cal = d["calcul"]
    if cal["source"] == "S151":
        num, den = ofgl(con, cal["numerateur"]), ofgl(con, cal["denominateur"])
    else:
        # Le dénominateur peut venir d'un autre jeu (emplois au lieu de travail ÷ actifs résidents) : même année exigée.
        num = serie_melodi(con, cal["source"], cal["numerateur"])
        den = serie_melodi(con, cal.get("source_denominateur", cal["source"]), cal["denominateur"],
                           next(iter(num.values())).periode if num and cal.get("source_denominateur") else None)
    sortie = {}
    for code, n in num.items():
        dd = den.get(code)
        if dd is None:
            continue
        secret = n.secret or dd.secret
        v = None if secret or n.valeur is None or not dd.valeur else n.valeur / dd.valeur * cal["facteur"]
        eff = n.valeur if cal.get("effectif") == "numerateur" else dd.valeur if cal.get("effectif") else None
        sortie[code] = Brut(valeur=v, numerateur=n.valeur, denominateur=dd.valeur, effectif=eff,
                            secret=secret, periode=n.periode)
    return sortie


def calc_effectif(con, d) -> dict[str, Brut]:
    """Effectif publié par le producteur (établissements, créations) : additionnable, donc rattaché par somme."""
    cal = d["calcul"]
    donnees = serie_melodi(con, cal["source"], cal["mesure"])
    for b in donnees.values():
        b.numerateur = b.valeur
    return vers_2026(con, donnees, additif=True)


def calc_moyenne_periodes(con, d) -> dict[str, Brut]:
    """Moyenne des dernières années du fichier ; une année manquante rend la moyenne indisponible."""
    cal = d["calcul"]
    verif(con, cal["source"], cal["mesure"])  # source absente ou non vérifiée : indicateur « pas encore disponible »
    c = contrat(cal["source"])
    table = table_brute(cal["source"])
    cols = colonnes(con, table)
    filtres = c["mesures"][cal["mesure"]]["filtres"]
    conds = " AND ".join(condition(_colonne(cols, k), v) for k, v in filtres.items())
    tp = q(_colonne(cols, "TIME_PERIOD"))
    annees = [r[0] for r in con.execute(f"SELECT DISTINCT {tp} FROM {table} WHERE {conds} ORDER BY 1 DESC "
                                        f"LIMIT {cal['periodes']}").fetchall()][::-1]
    series = [serie_melodi(con, cal["source"], cal["mesure"], a) for a in annees]
    sortie = {}
    for code in set().union(*series) if series else set():
        vals = [s.get(code).valeur if s.get(code) else None for s in series]
        v = None if any(x is None for x in vals) else sum(vals) / len(vals)
        sortie[code] = Brut(valeur=v, numerateur=v, periode=f"{annees[0]}-{annees[-1]}")
    return vers_2026(con, sortie, additif=True)


def calc_comptage(con, d) -> dict[str, Brut]:
    """Nombre d'éléments distincts (des arrêtés) par commune, dans un fichier tabulaire."""
    cal = d["calcul"]
    sid = cal["source"]
    code = verif(con, sid, cal["code"])["resolu"][0]
    cle = verif(con, sid, cal["cle"])["resolu"][0]
    date = verif(con, sid, cal["date"])["resolu"][0]
    table = table_brute(sid)
    debut, fin = con.execute(f"SELECT min(left({q(date)}, 4)), max(left({q(date)}, 4)) FROM {table}").fetchone()
    lignes = con.execute(f"SELECT lpad({q(code)}, 5, '0'), count(DISTINCT {q(cle)}) FROM {table} GROUP BY 1").fetchall()
    brut = {c: Brut(valeur=float(n), numerateur=float(n), periode=f"{debut}-{fin}") for c, n in lignes if c}
    sortie = vers_2026(con, brut, additif=True)
    sortie["_periode"] = Brut(periode=f"{debut}-{fin}")
    return sortie


def calc_colonne_taux(con, d) -> dict[str, Brut]:
    """Taux publié par le producteur dans une colonne (« 30,15% »), repris tel quel ; un texte n'est pas un taux."""
    cal = d["calcul"]
    sid = cal["source"]
    code = verif(con, sid, cal["code"])["resolu"][0]
    col = verif(con, sid, cal["valeur"])["resolu"][0]
    m = re.search(r"(20\d{2})", col)
    brut = {}
    for c, v in con.execute(f"SELECT {q(code)}, {q(col)} FROM {table_brute(sid)}").fetchall():
        texte = str(v).strip() if v else ""
        x = nombre(texte.replace("%", ""))
        # Un texte à la place du taux (« >25% », « Entrée au dispositif ») est gardé tel quel, sans valeur.
        if texte and c and re.fullmatch(r"\d[\dAB]\d{3}", str(c).strip().zfill(5)):
            brut[str(c).strip().zfill(5)] = Brut(valeur=x, texte=None if x is not None else texte,
                                                 periode=m.group(1) if m else None)
    return vers_2026(con, brut, additif=False)


ARRONDISSEMENTS = (("751", "75056"), ("6938", "69123"), ("132", "13055"))


def commune_des_arrondissements(code: str) -> str:
    """Paris, Lyon et Marseille publiés par arrondissement municipal : rattachés à la commune (valeurs additives)."""
    for prefixe, commune in ARRONDISSEMENTS:
        if code.startswith(prefixe) and code != commune and len(code) == 5:
            return commune
    return code


def calc_agregat(con, d) -> dict[str, Brut]:
    """Somme (ou rapport de deux sommes) d'une colonne par commune, dans un fichier tabulaire, avec filtres.

    `annee` et `periodes` : dernières années où la colonne est renseignée ; au-delà d'une année, moyenne annuelle.
    Une ligne sans valeur dans un fichier dont le contrat déclare un secret rend la commune secrète."""
    cal = d["calcul"]
    sid = cal["source"]
    c = contrat(sid)
    table = table_brute(sid)

    def col(cle):
        return q(verif(con, sid, cle)["resolu"][0])

    code, val = col(cal["code"]), col(cal["valeur"])
    nb = lambda x: f"TRY_CAST(replace({x}, ',', '.') AS DOUBLE)"  # noqa: E731
    depuis = table
    if cal.get("rattachement"):  # commune lue dans une table de correspondance (école -> commune de l'annuaire)
        r = cal["rattachement"]
        cle_r, code_r = (q(verif(con, r["source"], k)["resolu"][0]) for k in (r["cle"], r["code"]))
        depuis = (f"{table} JOIN (SELECT {cle_r} AS _cle, any_value({code_r}) AS _code FROM {table_brute(r['source'])} "
                  f"GROUP BY 1) _r ON {col(r['par'])} = _r._cle")
        code = "_r._code"
    somme = f"count(DISTINCT {val})" if cal.get("compter") else f"sum({nb(val)})"
    vides = "0" if cal.get("compter") else f"count(*) FILTER (WHERE {nb(val)} IS NULL)"
    if cal.get("denominateur"):  # un dénominateur secret rend la commune secrète, comme un numérateur secret
        vides += f" + count(*) FILTER (WHERE {nb(col(cal['denominateur']))} IS NULL)"
    part = cal.get("part")  # part de lignes distinctes ayant certaines modalités (étiquettes F et G parmi les DPE)
    if part:
        retenues = condition(verif(con, sid, part["colonne"])["resolu"][0], part["modalites"])
        somme = f"count(DISTINCT {val}) FILTER (WHERE {retenues})"
        vides = "0"
    conds = [condition(verif(con, sid, k)["resolu"][0], v) for k, v in (cal.get("filtres") or {}).items()]
    conds += [f"NOT {condition(verif(con, sid, k)['resolu'][0], v)}" for k, v in (cal.get("exclure") or {}).items()]
    if cal.get("sauf_remplaces"):  # une ligne remplacée par une autre (DPE corrigé) n'est pas comptée
        rem = col(cal["sauf_remplaces"])
        conds.append(f"{val} NOT IN (SELECT {rem} FROM {table} WHERE coalesce({rem}, '') <> '')")
    ou = " AND ".join(conds) or "TRUE"
    annees: list[str] = []
    if cal.get("annee"):
        an = col(cal["annee"])
        annees = [r[0] for r in con.execute(
            f"SELECT DISTINCT {an} FROM {table} WHERE {ou} AND {nb(val)} IS NOT NULL ORDER BY 1 DESC "
            f"LIMIT {cal.get('periodes', 1)}").fetchall()][::-1]
        ou += f" AND {an} IN ({', '.join(repr(a) for a in annees)})"
    lib = [str(a)[:4] for a in annees]  # « 2024-12 » (décembre 2024) est l'année 2024
    periode = (f"{lib[0]}-{lib[-1]}" if len(lib) > 1 else lib[0]) if lib else None
    if cal.get("periode_depuis"):
        # Seules les dates complètes (AAAA-MM-JJ) comptent, et pas au-delà du téléchargement inscrit au verrou :
        # « NA », « 26-06-20 » ou une date future saisie par erreur ne fixent pas la période.
        dates = col(cal["periode_depuis"])
        acquis = (lire_verrou().get(sid, {}).get("acquis_le") or "9999")[:10]
        periode = con.execute(f"SELECT max(left({dates}, 4)) FROM {table} WHERE regexp_matches({dates}, "
                              f"'^\\d{{4}}-\\d{{2}}-\\d{{2}}') AND left({dates}, 10) <= ?", [acquis]).fetchone()[0]
    if cal.get("periode_titre"):  # millésime écrit dans le titre de la ressource (« revenus de 2024 »), lu au verrou
        titres = " ".join(f.get("titre", "") for f in lire_verrou().get(sid, {}).get("fichiers", []))
        m = re.search(cal["periode_titre"], titres)
        periode = m.group(1) if m else None
    den = (f"count(DISTINCT {val})" if part else
           f"sum({nb(col(cal['denominateur']))})" if cal.get("denominateur") else "NULL")
    eff = f"sum({nb(col(cal['seuil_sur']))})" if cal.get("seuil_sur") else "NULL"
    lignes = con.execute(
        f"""SELECT {code}, {col(cal['annee']) if cal.get('annee') else 'NULL'}, {somme}, {vides}, {den}, {eff}
            FROM {depuis} WHERE {ou} GROUP BY 1, 2"""
    ).fetchall()
    secret_possible = "secret" in c
    additif = d["agregation"] in ("somme", "ratio")
    par: dict[str, list] = {}
    for cc, _an, v, vides, dn, ef in lignes:
        if not cc:
            continue
        k = str(cc).strip().zfill(5)
        k = commune_des_arrondissements(k) if additif else k
        x = par.setdefault(k, [None, 0, None, None, set()])
        x[0] = x[0] if v is None else (x[0] or 0) + v  # aucune valeur publiée : pas zéro, absence
        x[1] += vides if secret_possible else 0
        x[2] = (x[2] or 0) + dn if dn is not None else x[2]
        x[3] = (x[3] or 0) + ef if ef is not None else x[3]
        x[4].add(_an)
    facteur = cal.get("facteur", 1)
    brut = {}
    for k, (v, vides, dn, ef, vues) in par.items():
        if vides:
            brut[k] = Brut(secret=True, periode=periode)
            continue
        if v is None:
            continue
        if annees and len(annees) > 1:
            v = v / len(annees) if len(vues) == len(annees) else None  # une année manquante : pas de moyenne
        if cal.get("denominateur") or part:
            brut[k] = Brut(valeur=v / dn * facteur if v is not None and dn else None, numerateur=v, denominateur=dn,
                           effectif=dn, periode=periode)
        elif cal.get("source_denominateur"):  # dénominateur pris dans un autre jeu, après rattachement au COG
            brut[k] = Brut(numerateur=v, periode=periode)
        else:
            brut[k] = Brut(valeur=None if v is None else v * facteur, numerateur=None if v is None else v * facteur,
                           denominateur=ef, effectif=ef, periode=periode)
    sortie = vers_2026(con, brut, additif=additif)
    if cal.get("source_denominateur"):
        dens = serie_melodi(con, cal["source_denominateur"], cal["mesure_denominateur"])
        for k, b in list(sortie.items()):
            dd = dens.get(k)
            if dd is None:
                del sortie[k]
                continue
            b.denominateur = b.effectif = dd.valeur
            b.secret = b.secret or dd.secret
            b.valeur = (b.numerateur / dd.valeur * facteur
                        if not b.secret and b.numerateur is not None and dd.valeur else None)
    sortie["_periode"] = Brut(periode=periode)
    return sortie


def calc_soldes(con, d) -> dict[str, Brut]:
    """Taux annuels de variation de la population dus au solde naturel et au solde migratoire apparent, entre deux
    recensements : solde / (population moyenne x années) x 100. Les deux composantes s'additionnent et se recalculent
    à l'intercommunalité (sommes des soldes et des populations)."""
    cal = d["calcul"]
    sid = cal["source"]
    verif(con, sid, cal["population"])  # source absente ou non vérifiée : indicateur « pas encore disponible »
    table = table_brute(sid)
    cols = colonnes(con, table)
    tp = q(_colonne(cols, "TIME_PERIOD"))
    filtres = contrat(sid)["mesures"][cal["population"]]["filtres"]
    conds = " AND ".join(condition(_colonne(cols, k), v) for k, v in filtres.items())
    fin, debut = [r[0] for r in con.execute(
        f"SELECT DISTINCT {tp} FROM {table} WHERE {conds} ORDER BY 1 DESC LIMIT 2").fetchall()]
    p1 = vers_2026(con, serie_melodi(con, sid, cal["population"], debut), additif=True)
    p2 = vers_2026(con, serie_melodi(con, sid, cal["population"], fin), additif=True)
    nais = vers_2026(con, serie_melodi(con, sid, cal["naissances"], fin), additif=True)
    dec = vers_2026(con, serie_melodi(con, sid, cal["deces"], fin), additif=True)
    n = int(fin) - int(debut)
    sortie = {}
    for code, b2 in p2.items():
        b1, bn, bd = p1.get(code), nais.get(code), dec.get(code)
        if not (b1 and bn and bd) or None in (b1.valeur, b2.valeur, bn.valeur, bd.valeur):
            sortie[code] = Brut(periode=f"{debut}-{fin}")
            continue
        annees_personnes = (b1.valeur + b2.valeur) / 2 * n
        naturel = bn.valeur - bd.valeur
        solde = naturel if cal["composante"] == "naturel" else b2.valeur - b1.valeur - naturel
        sortie[code] = Brut(valeur=solde / annees_personnes * cal["facteur"] if annees_personnes else None,
                            numerateur=solde, denominateur=annees_personnes, periode=f"{debut}-{fin}")
    return sortie


def calc_valeur(con, d) -> dict[str, Brut]:
    cal = d["calcul"]
    return vers_2026(con, serie_melodi(con, cal["source"], cal["mesure"]), additif=False)


def calc_par_habitant(con, d) -> dict[str, Brut]:
    cal = d["calcul"]
    pops = dict(con.execute("SELECT code, population FROM ref_communes").fetchall())
    if cal["source"] == "S151":
        mesure = ofgl(con, cal["mesure"])
    else:
        mesure = vers_2026(con, serie_melodi(con, cal["source"], cal["mesure"]), additif=True)
    sortie = {}
    for code, b in mesure.items():
        p = pops.get(code)
        if p:
            v = None if b.valeur is None else b.valeur / p * cal["facteur"]
            sortie[code] = Brut(valeur=v, numerateur=b.valeur, denominateur=p, secret=b.secret, periode=b.periode)
    return sortie


def calc_colonnes_ratio(con, d) -> dict[str, Brut]:
    cal = d["calcul"]
    sid = cal["source"]
    code, cols = lire_colonnes(con, sid, "code_commune", [cal["numerateur"], cal["denominateur"]])
    cn, cd = cols[cal["numerateur"]][0], cols[cal["denominateur"]][0]
    lignes = con.execute(f"SELECT {q(code)}, {q(cn)}, {q(cd)} FROM {table_brute(sid)}").fetchall()
    m = re.search(r"_(\d{2})$", cn)  # millésime porté par le nom de la colonne du numérateur
    periode = f"20{m.group(1)}" if m else None
    brut = {}
    for c, n, dd in lignes:
        if c is None or not re.fullmatch(r"\d[\dAB]\d{3}", str(c).zfill(5)):
            continue
        num, den = nombre(n), nombre(dd)
        secret = est_secret(n) or est_secret(dd)
        brut[str(c).zfill(5)] = Brut(numerateur=num, denominateur=den, secret=secret, periode=periode)
    sortie = vers_2026(con, brut, additif=True)
    for b in sortie.values():
        if not b.secret and b.numerateur is not None and b.denominateur:
            b.valeur = b.numerateur / b.denominateur * cal["facteur"]
    return sortie


def calc_somme_colonnes(con, d) -> dict[str, Brut]:
    cal = d["calcul"]
    sid = cal["source"]
    code, cols = lire_colonnes(con, sid, "code_commune", [cal["colonnes"]])
    flux = cols[cal["colonnes"]]
    somme = " + ".join(f"coalesce(TRY_CAST(replace({q(c)}, ',', '.') AS DOUBLE), 0)" for c in flux)
    lignes = con.execute(f"SELECT {q(code)}, {somme} FROM {table_brute(sid)}").fetchall()
    total = sum(v or 0 for _, v in lignes)
    # Unité déduite du total national : un flux annuel moyen de l'ordre de 20 000 ha correspond à
    # environ 2.10^8 m² ; au-delà de 10^7 par an, les valeurs sont en m².
    par_an = total / max(len(flux), 1)
    diviseur = 10_000 if par_an > 1e7 else 1
    annees = sorted(int(m.group(1)) for c in flux if (m := re.search(r"(\d{2})art", c)))
    periode = f"20{annees[0]:02d}-20{annees[-1] + 1:02d}" if annees else None
    brut = {str(c).zfill(5): Brut(valeur=v / diviseur, numerateur=v / diviseur, periode=periode)
            for c, v in lignes if c}
    return vers_2026(con, brut, additif=True)


def calc_colonne_valeur(con, d) -> dict[str, Brut]:
    sid = d["calcul"]["source"]
    info = verif(con, sid, "lecture")["resolu"]
    code, val = info["code"], info["valeur_derniere"]
    m = re.search(r"(20\d{2})", val) or re.search(r"(20\d{2})", info.get("feuille", ""))
    lignes = con.execute(f"SELECT {q(code)}, {q(val)} FROM {table_brute(sid)}").fetchall()
    brut = {str(c).zfill(5): Brut(valeur=nombre(v), periode=m.group(1) if m else None)
            for c, v in lignes if c and re.fullmatch(r"\d[\dAB]\d{3}", str(c).zfill(5))}
    return vers_2026(con, brut, additif=False)


def calc_somme_subventions(con, d) -> dict[str, Brut]:
    sid = "S209"
    c = contrat(sid)["colonnes"]
    table = table_brute(sid)
    if not existe(con, table):
        raise Indisponible("fichiers DETR et DSIL non acquis")
    cols = colonnes(con, table)
    noms = {k: _colonne(cols, v["nom"]) for k, v in c.items()}
    manquants = [k for k, v in noms.items() if v is None and k in ("code_beneficiaire", "subvention", "exercice")]
    if manquants:
        raise Indisponible(f"colonnes absentes : {manquants} ; colonnes : {cols}")
    stats = rattacher(con, table, noms["code_beneficiaire"])
    lignes = con.execute(f"""
        SELECT code_2026, sum(TRY_CAST(replace({q(noms['subvention'])}, ',', '.') AS DOUBLE)), count(*),
               min({q(noms['exercice'])}), max({q(noms['exercice'])})
        FROM {table} WHERE code_2026 IS NOT NULL GROUP BY 1""").fetchall()
    ex = q(noms["exercice"])
    periode = con.execute(f"SELECT min({ex}) || '-' || max({ex}) FROM {table}").fetchone()[0]
    con.execute("CREATE OR REPLACE TABLE controle_passage_S209 AS SELECT ? AS non_rattaches, ? AS exemples",
                [stats["non_rattaches"], json.dumps(stats["exemples"])])
    sortie = {code: Brut(valeur=s, numerateur=s, effectif=n, periode=f"{a}-{b}") for code, s, n, a, b in lignes}
    sortie["_periode"] = Brut(periode=periode)
    return sortie


def calc_categorie(con, d) -> dict[str, Brut]:
    if not existe(con, "ref_grille"):
        raise Indisponible("grille communale de densité non chargée")
    return {code: Brut(valeur=float(n) if str(n).isdigit() else None, texte=NIVEAUX_GRILLE.get(str(n), str(n)),
                       periode="2026")
            for code, n in con.execute("SELECT code, niveau7 FROM ref_grille").fetchall()}


def ofgl(con, cle: str) -> dict[str, Brut]:
    v = verif(con, "S151", cle)
    champs = v["resolu"]
    c = contrat("S151")
    libelle = c["agregats"][cle]["libelle"]
    table = table_brute("S151")
    cols = colonnes(con, table)
    ex, code, agr, mt = (_colonne(cols, champs[k]) for k in ("exercice", "code_commune", "agregat", "montant"))
    filtre = filtre_ofgl(c, cols)
    annee = con.execute(f"SELECT max({q(ex)}) FROM {table}").fetchone()[0]
    lignes = con.execute(
        f"SELECT {q(code)}, {q(mt)} FROM {table} WHERE {q(agr)} = ? AND {q(ex)} = ? AND {filtre}", [libelle, annee]
    ).fetchall()
    brut = {str(c).zfill(5): Brut(valeur=nombre(m), periode=str(annee)) for c, m in lignes if c}
    return vers_2026(con, brut, additif=True)


CALCULS = {
    "referentiel_population": calc_referentiel_population,
    "evolution": calc_evolution,
    "ratio": calc_ratio,
    "valeur": calc_valeur,
    "effectif": calc_effectif,
    "moyenne_periodes": calc_moyenne_periodes,
    "comptage": calc_comptage,
    "colonne_taux": calc_colonne_taux,
    "agregat": calc_agregat,
    "soldes": calc_soldes,
    "par_habitant": calc_par_habitant,
    "colonnes_ratio": calc_colonnes_ratio,
    "somme_colonnes": calc_somme_colonnes,
    "colonne_valeur": calc_colonne_valeur,
    "somme_subventions": calc_somme_subventions,
    "categorie": calc_categorie,
}


def charger_grille(con) -> bool:
    """Construit `ref_grille` (code, niveau7) à partir du fichier de l'INSEE, si sa lecture est vérifiée."""
    try:
        info = verif(con, "S015", "lecture")["resolu"]
    except Indisponible:
        return False
    con.execute("DROP TABLE IF EXISTS ref_grille")
    con.execute(f"""CREATE TABLE ref_grille AS
        SELECT lpad(CAST("{info['code']}" AS VARCHAR), 5, '0') AS code,
               regexp_extract(CAST("{info['niveau7']}" AS VARCHAR), '(\\d)', 1) AS niveau7
        FROM {table_brute('S015')} WHERE "{info['code']}" IS NOT NULL""")
    return True


def lire_donnees(con, d: dict) -> tuple[dict[str, Brut], str | None]:
    """Valeurs de l'indicateur, ou la raison de leur absence. Sans aucune valeur, l'indicateur n'est pas
    disponible : il ne doit pas passer pour hors du champ dans toutes les communes.

    Une source non acquise n'arrête pas la chaîne : ses indicateurs restent « pas encore disponibles »."""
    for cle, sid in d["calcul"].items():
        if cle.startswith("source") and isinstance(sid, str) and not existe(con, table_brute(sid)):
            return {}, f"source {sid} : fichier non acquis ou non chargé"
    try:
        donnees = CALCULS[d["calcul"]["type"]](con, d)
    except Indisponible as e:
        return {}, str(e)
    if not any(code != "_periode" for code in donnees):
        return {}, "la source ne fournit aucune valeur pour cette mesure"
    return donnees, None


def calculer(con: duckdb.DuckDBPyConnection, cfg=CONFIG) -> dict:
    defs = definitions()
    charger_contrats()  # échoue tôt si les contrats sont illisibles
    communes = con.execute("SELECT code, population FROM ref_communes").fetchall()
    con.execute("DROP TABLE IF EXISTS valeurs")
    con.execute("""CREATE TABLE valeurs (type VARCHAR, code VARCHAR, indicateur VARCHAR, periode VARCHAR,
        valeur DOUBLE, texte VARCHAR, numerateur DOUBLE, denominateur DOUBLE, effectif DOUBLE, facteur DOUBLE,
        ecart INTEGER, agregation VARCHAR, comparable BOOLEAN, etat VARCHAR, fiabilite VARCHAR, raisons VARCHAR,
        source VARCHAR)""")
    bilan = {}
    for ind, d in defs.items():
        cal = d["calcul"]
        donnees, raison = lire_donnees(con, d)
        periode_defaut = donnees.pop("_periode", Brut()).periode if "_periode" in donnees else None
        lignes = []
        for code, pop in communes:
            b = donnees.get(code)
            if raison:
                ev = evaluer(None, disponible=False, raison_indisponible=raison, cfg=cfg)
                b = Brut()
            elif b is None:
                absence = d.get("absence", "hors_couverture")
                if absence == "zero":
                    b = Brut(valeur=0.0, numerateur=0.0, periode=periode_defaut)
                    ev = evaluer(0.0, fiabilite_base=d["fiabilite_base"], cfg=cfg)
                elif absence == "secret":
                    ev = evaluer(None, secret_source=True, cfg=cfg)
                    b = Brut()
                else:
                    ev = evaluer(None, cfg=cfg)
                    if d.get("absence_raison"):  # le registre dit pourquoi une commune est absente du fichier
                        ev.raisons = [d["absence_raison"]]
                    b = Brut()
            elif b.valeur is None and b.texte and cal["type"] == "colonne_taux":
                ev = evaluer(None, cfg=cfg)
                ev.etat, ev.raisons = "non_diffuse_maille", [f"Le producteur publie « {b.texte} » au lieu d'un taux."]
            elif b.multiple:
                ev = evaluer(None, cfg=cfg)
                ev.etat, ev.raisons = "non_diffuse_maille", ["commune issue d'une fusion postérieure à la source"]
                b = Brut()
            else:
                ev = evaluer(
                    b.valeur, fiabilite_base=d["fiabilite_base"],
                    # Seuil des petits effectifs : sur le dénominateur d'un rapport, ou sur le nombre de cas
                    # déclaré au registre (ventes d'une médiane de prix).
                    denominateur=b.denominateur if (d["agregation"] == "ratio" and cal["type"] not in
                                                    ("par_habitant", "soldes")) or cal.get("seuil_sur") else None,
                    effectif_rp=b.effectif if d.get("exploitation") else None,
                    exploitation=d.get("exploitation"), population=pop, secret_source=b.secret, cfg=cfg,
                )
            lignes.append(("commune", code, ind, b.periode, b.valeur if ev.diffusable else None, b.texte,
                           b.numerateur, b.denominateur, b.effectif, cal.get("facteur", 1), cal.get("ecart"),
                           d["agregation"], bool(d.get("comparable")), ev.etat, ev.fiabilite,
                           json.dumps(ev.raisons, ensure_ascii=False), d["source"]))
        inserer(con, "valeurs", lignes)
        etats = {}
        for ligne in lignes:
            etats[ligne[13]] = etats.get(ligne[13], 0) + 1
        bilan[ind] = {"etats": etats, "raison": raison}

    references(con)
    # Valeurs d'EPCI et de département (F-FIC-09) : recalculées depuis les numérateurs et dénominateurs (RG10), avec
    # leur couverture. Même règle aux deux niveaux ; `rattachement` est la colonne de ref_communes qui y mène.
    for niveau, referentiel, rattachement in (("epci", "ref_epci", "epci"),
                                              ("departement", "ref_departements", "departement")):
        con.execute(f"""
            INSERT INTO valeurs
            SELECT '{niveau}', r.code, r.indicateur, NULL, r.valeur, NULL, r.num, r.den, NULL, r.facteur, r.ecart,
                   r.agregation, FALSE,
                   CASE WHEN r.valeur IS NULL THEN 'non_diffuse_maille' WHEN r.valeur = 0 THEN 'zero' ELSE 'valeur' END,
                   NULL,
                   CASE WHEN r.couvertes < r.communes
                        THEN '["calculée sur ' || r.couvertes || ' des ' || r.communes
                             || ' communes : le producteur ne publie pas de valeur pour les autres (secret ou '
                             || 'absence du fichier)"]'
                        ELSE '[]' END,
                   (SELECT any_value(source) FROM valeurs w WHERE w.indicateur = r.indicateur)
            FROM references_terr r WHERE r.niveau = '{niveau}'
        """)
        # Indicateurs non agrégeables : pas de valeur à ce niveau dans le prototype (à reprendre du producteur).
        quoi = "d''intercommunalité" if niveau == "epci" else "départementale"
        con.execute(f"""
            INSERT INTO valeurs
            SELECT '{niveau}', e.code, d.indicateur, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, d.agregation,
                   FALSE, 'non_diffuse_maille', NULL, '["valeur {quoi} à reprendre du producteur (V1)"]', d.source
            FROM {referentiel} e CROSS JOIN (SELECT DISTINCT indicateur, agregation, source FROM valeurs
                                             WHERE type = 'commune'
                                               AND agregation IN ('non_agregeable', 'categorie')) d
        """)
        # Période : celle des communes quand elles en ont une seule (sinon la phrase n'aurait pas d'année à citer).
        con.execute(f"""
            UPDATE valeurs e SET periode = p.periode
            FROM (SELECT r.{rattachement} AS cle, v.indicateur, any_value(v.periode) AS periode
                  FROM valeurs v JOIN ref_communes r ON r.code = v.code
                  WHERE v.type = 'commune' AND v.periode IS NOT NULL AND v.etat IN ('valeur', 'zero')
                  GROUP BY 1, 2 HAVING count(DISTINCT v.periode) = 1) p
            WHERE e.type = '{niveau}' AND e.code = p.cle AND e.indicateur = p.indicateur
        """)
        # Une somme sur des années qui diffèrent d'une commune à l'autre (subventions) couvre toutes leurs années.
        con.execute(rf"""
            UPDATE valeurs e SET periode = CASE WHEN p.debut = p.fin THEN p.debut ELSE p.debut || '-' || p.fin END
            FROM (SELECT r.{rattachement} AS cle, v.indicateur, min(left(v.periode, 4)) AS debut,
                         max(right(v.periode, 4)) AS fin
                  FROM valeurs v JOIN ref_communes r ON r.code = v.code
                  WHERE v.type = 'commune' AND v.agregation = 'somme' AND v.etat IN ('valeur', 'zero')
                    AND regexp_matches(v.periode, '^\d{{4}}(-\d{{4}})?$')
                  GROUP BY 1, 2) p
            WHERE e.type = '{niveau}' AND e.periode IS NULL AND e.code = p.cle AND e.indicateur = p.indicateur
        """)
    # La fiabilité d'une valeur d'EPCI reprend la fiabilité de base de l'indicateur.
    for ind, d in defs.items():
        con.execute("UPDATE valeurs SET fiabilite = ? WHERE type IN ('epci', 'departement') AND indicateur = ? "
                    "AND etat = 'valeur'",
                    [d["fiabilite_base"], ind])
    return bilan
