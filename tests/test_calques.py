"""Calques géographiques de la carte (demande de T du 17 novembre) : relief, occupation du sol, habitants au carreau de
200 m ; projections, images PNG en Python pur, publication."""

import csv
import io
import json
import struct
import zlib

import pytest

from proto import calques
from proto.cartographie import laea, laea_inverse, lambert93
from proto.config import CONFIG
from proto.raster import ErreurPng, ecrire_png, lire_png


def test_projection_laea_conforme_a_l_exemple_de_l_epsg():
    # Note d'orientation 7-2 de l'EPSG, méthode 9820 : 50° N, 5° E → E 3 962 799,45 m, N 2 999 718,85 m.
    x, y = laea(5.0, 50.0)
    assert (round(x, 2), round(y, 2)) == (3962799.45, 2999718.85)
    lon, lat = laea_inverse(3962799.45, 2999718.85)
    assert abs(lon - 5.0) < 1e-7 and abs(lat - 50.0) < 1e-7
    # Un carreau de la Côte-d'Or retombe en Côte-d'Or, en Lambert-93.
    lx, ly = lambert93(*laea_inverse(3901500, 2685100))
    assert 780000 < lx < 891000 and 6645000 < ly < 6772000


def _png(largeur, canaux, lignes_filtrees):
    couleur = {1: 0, 2: 4, 3: 2, 4: 6}[canaux]
    ihdr = struct.pack(">IIBBBBB", largeur, len(lignes_filtrees), 8, couleur, 0, 0, 0)

    def bloc(g, c):
        return struct.pack(">I", len(c)) + g + c + struct.pack(">I", zlib.crc32(g + c))

    return b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", ihdr) + bloc(b"IDAT", zlib.compress(b"".join(lignes_filtrees))) \
        + bloc(b"IEND", b"")


def test_png_lu_et_ecrit_en_python_pur(tmp_path):
    lignes = [bytes([0, 10, 20, 30]), bytes([255, 0, 128, 64])]
    ecrire_png(tmp_path / "a.png", 2, 2, 2, lignes)
    assert lire_png((tmp_path / "a.png").read_bytes()) == (2, 2, 2, [bytearray(x) for x in lignes])
    # Deux écritures du même contenu : mêmes octets (H1). Le filtre « Sub » se relit à l'identique.
    ecrire_png(tmp_path / "b.png", 2, 2, 2, lignes)
    assert (tmp_path / "a.png").read_bytes() == (tmp_path / "b.png").read_bytes()
    ecrire_png(tmp_path / "c.png", 2, 2, 2, lignes, filtre=1)
    assert lire_png((tmp_path / "c.png").read_bytes())[3] == [bytearray(x) for x in lignes]
    # Filtres « Sub » (1), « Up » (2), « Average » (3), « Paeth » (4) défaits ligne par ligne ; image en gris.
    brut = [b"\x01" + bytes([10, 5, 5]), b"\x02" + bytes([1, 1, 1]), b"\x03" + bytes([0, 0, 0]),
            b"\x04" + bytes([0, 0, 0])]
    _, _, _, lues = lire_png(_png(3, 1, brut))
    assert [list(x) for x in lues] == [[10, 15, 20], [11, 16, 21], [5, 10, 15], [5, 10, 15]]
    with pytest.raises(ErreurPng):
        lire_png(b"GIF89a")


def test_occupation_du_sol_regroupee_par_famille_au_plus_proche():
    png = _png(3, 4, [b"\x00" + bytes([255, 0, 0, 255, 255, 255, 168, 255, 128, 255, 0, 255]),
                      b"\x00" + bytes([0, 204, 242, 255, 254, 255, 170, 255, 0, 0, 0, 0])])
    largeur, hauteur, lignes, comptes = calques.classer_occupation(png)
    familles = [calques.FAMILLES_SOL[i]["couleur"] for i in range(4)]
    pixels = [tuple(lignes[y][x * 4:x * 4 + 3]) for y in range(2) for x in range(3)]
    # Tissu urbain (112) → artificialisé ; terres arables (211) et pixel lissé voisin → agricole ; forêt (311) ;
    # plan d'eau (512) → eau et zones humides ; le pixel transparent reste transparent.
    assert pixels[:5] == [familles[0], familles[1], familles[2], familles[3], familles[1]]
    assert lignes[1][3 * 4 - 1] == 0 and comptes == {0: 1, 1: 2, 2: 1, 3: 1}


def test_estompage_garde_l_ombre_dans_la_transparence():
    png = _png(2, 4, [b"\x00" + bytes([0, 0, 0, 0, 0, 0, 0, 85])])
    # Blanc sans ombre ; l'ombre de 85 (sur 255) arrondie au pas de 4 : 255 − 84.
    assert calques.ombres(png) == (2, 1, [bytes([255, 171])])
    assert calques.emprise("https://x/wms?CRS=EPSG:2154&BBOX=780000,6645000,891000,6772000") == (
        780000, 6645000, 891000, 6772000)
    with pytest.raises(ValueError, match="Lambert-93"):
        calques.emprise("https://x/wms?CRS=EPSG:3857&BBOX=0,0,1,1")


def test_image_de_calque_verifiee_sans_table(tmp_path):
    assert calques.verifier_image("S349", tmp_path / "absente.png") == ("absent", "fichier non acquis")
    ecrire_png(tmp_path / "relief.png", 3, 2, 4, [bytes(12), bytes(12)])
    assert calques.verifier_image("S349", tmp_path / "relief.png") == ("ok", "image de 3 × 2 pixels, 4 bandes")
    # Une image grise n'a pas de transparence : pas d'ombre à lire.
    ecrire_png(tmp_path / "gris.png", 3, 2, 1, [bytes(3), bytes(3)])
    assert calques.verifier_image("S349", tmp_path / "gris.png")[0] == "ambigu"
    # Le service renvoie un texte d'erreur au lieu d'une image.
    (tmp_path / "erreur.png").write_bytes(b'<?xml version="1.0"?><ServiceExceptionReport/>')
    statut, detail = calques.verifier_image("S350", tmp_path / "erreur.png")
    assert statut == "ambigu" and "illisible" in detail


def test_carreaux_du_departement_seulement():
    assert calques.dans_departement("2123121054", "21") and calques.dans_departement("7110921582", "21")
    assert not calques.dans_departement("7110971582", "21") and not calques.dans_departement("2A2152A163", "21")
    texte = "idcar_200m,i_est_200,lcog_geo,ind,men,men_pauv\nA,1,21231,3,1.4,0.2\nB,0,71109,9,4,1\n"
    assert calques.reduire_carreaux(csv.DictReader(io.StringIO(texte)), "21") == [["A", "1", "21231", "3", "1.4"]]
    assert calques.coin_carreau("CRS3035RES200mN2685000E3901400") == (3901400, 2685000)
    assert calques.periode("https://data.geopf.fr/wms-r?LAYERS=LANDCOVER.CLC18_FR") == "2018"


def test_calques_publies_et_poses_par_leur_emprise(chaine):
    liste = json.loads((CONFIG.sorties / "site" / "cartes" / "calques.json").read_text(encoding="utf-8"))
    par_id = {k["id"]: k for k in liste}
    assert set(par_id) == {"relief", "occupation", "carreaux"}
    relief = par_id["relief"]
    assert relief["type"] == "image" and relief["largeur"] > 0 and relief["hauteur"] > 0 and relief["source"] == "S349"
    assert (CONFIG.sorties / "site" / "cartes" / "calques" / "relief.png").exists()
    assert par_id["occupation"]["periode"] == "2018" and par_id["carreaux"]["periode"] == "2019"
    assert [c["libelle"] for c in par_id["occupation"]["classes"]] == [f["libelle"] for f in calques.FAMILLES_SOL]
    carreaux = json.loads((CONFIG.sorties / "site" / "cartes" / "calques" / "habitants-carreaux.json")
                          .read_text(encoding="utf-8"))
    assert carreaux["carreaux"] == 3 and carreaux["approches"] == 1
    # 3 habitants : première classe ; 180 : quatrième ; 450 : cinquième. Deux carreaux voisins partagent leur coin.
    pleins = [i for i, c in enumerate(carreaux["classes"]) if c["d"]]
    assert pleins == [0, 3, 4]
    assert "approchées" in par_id["carreaux"]["legende"] and "33 %" in par_id["carreaux"]["legende"]
