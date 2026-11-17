"""Images matricielles des calques de la carte (relief, occupation du sol, habitants au carreau), en Python pur : lecture
et écriture de PNG 8 bits sans entrelacement (zlib), sans bibliothèque d'images.

Les calques sont des images géoréférencées en Lambert-93 : leur emprise (x min, y min, x max, y max) les pose sur le
fond du département par la même transformation que les contours (`cartographie.cadre`)."""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

SIGNATURE = b"\x89PNG\r\n\x1a\n"
CANAUX = {0: 1, 2: 3, 4: 2, 6: 4}  # type de couleur PNG → nombre de canaux (gris, RVB, gris + alpha, RVBA)


class ErreurPng(ValueError):
    pass


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    return a if pa <= pb and pa <= pc else b if pb <= pc else c


def entete_png(donnees: bytes) -> tuple[int, int, int]:
    """(largeur, hauteur, canaux) d'un PNG que `lire_png` sait lire, d'après ses 29 premiers octets : la norme place
    l'en-tête (IHDR) juste après la signature. Une palette est refusée (les services interrogés renvoient des images
    en couleurs directes)."""
    if not donnees.startswith(SIGNATURE) or donnees[12:16] != b"IHDR":
        raise ErreurPng("pas une image PNG")
    largeur, hauteur, profondeur, couleur, _, _, entrelace = struct.unpack(">IIBBBBB", donnees[16:29])
    if profondeur != 8 or couleur not in CANAUX or entrelace:
        raise ErreurPng(f"format non lu : profondeur {profondeur}, couleur {couleur}, entrelacement {entrelace}")
    return largeur, hauteur, CANAUX[couleur]


def lire_png(donnees: bytes) -> tuple[int, int, int, list[bytearray]]:
    """(largeur, hauteur, canaux, lignes) d'un PNG 8 bits non entrelacé, en gris, RVB, gris + alpha ou RVBA."""
    largeur, hauteur, canaux = entete_png(donnees)
    i, idat = len(SIGNATURE), []
    while i < len(donnees):
        (n,), genre = struct.unpack(">I", donnees[i:i + 4]), donnees[i + 4:i + 8]
        if genre == b"IDAT":
            idat.append(donnees[i + 8:i + 8 + n])
        elif genre == b"IEND":
            break
        i += 12 + n
    brut = zlib.decompress(b"".join(idat))
    pas = largeur * canaux
    lignes, precedente = [], bytearray(pas)
    for y in range(hauteur):
        debut = y * (pas + 1)
        filtre, ligne = brut[debut], bytearray(brut[debut + 1:debut + 1 + pas])
        if filtre == 1:
            for x in range(canaux, pas):
                ligne[x] = (ligne[x] + ligne[x - canaux]) & 0xFF
        elif filtre == 2:
            for x in range(pas):
                ligne[x] = (ligne[x] + precedente[x]) & 0xFF
        elif filtre == 3:
            for x in range(pas):
                gauche = ligne[x - canaux] if x >= canaux else 0
                ligne[x] = (ligne[x] + ((gauche + precedente[x]) >> 1)) & 0xFF
        elif filtre == 4:
            for x in range(pas):
                gauche = ligne[x - canaux] if x >= canaux else 0
                haut_gauche = precedente[x - canaux] if x >= canaux else 0
                ligne[x] = (ligne[x] + _paeth(gauche, precedente[x], haut_gauche)) & 0xFF
        elif filtre != 0:
            raise ErreurPng(f"filtre inconnu : {filtre}")
        lignes.append(ligne)
        precedente = ligne
    return largeur, hauteur, canaux, lignes


def ecrire_png(chemin: Path, largeur: int, hauteur: int, canaux: int, lignes: list[bytes | bytearray],
               filtre: int = 0) -> None:
    """PNG 8 bits (gris : 1 canal, gris + alpha : 2, RVBA : 4), compressé au maximum, sans horodatage ni métadonnée :
    deux exécutions donnent les mêmes octets (H1). `filtre` 1 (« Sub ») : chaque octet moins son voisin de gauche, plus
    compact pour un dégradé comme un estompage."""
    couleur = {1: 0, 2: 4, 3: 2, 4: 6}[canaux]

    def bloc(genre: bytes, contenu: bytes) -> bytes:
        return struct.pack(">I", len(contenu)) + genre + contenu + struct.pack(">I", zlib.crc32(genre + contenu))

    if filtre == 1:
        brut = b"".join(b"\x01" + bytes(ligne[:canaux]) + bytes(map(lambda a, b: (a - b) & 0xFF, ligne[canaux:],
                                                                      ligne[:-canaux])) for ligne in lignes)
    else:
        brut = b"".join(b"\x00" + bytes(ligne) for ligne in lignes)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_bytes(SIGNATURE + bloc(b"IHDR", struct.pack(">IIBBBBB", largeur, hauteur, 8, couleur, 0, 0, 0))
                       + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
