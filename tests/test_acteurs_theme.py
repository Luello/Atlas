"""Fenêtre « Acteurs » : le tableau d'un thème (site/src/lib/acteurs-theme.js), vérifié avec Node sur un territoire
fictif (tests/js/acteurs_theme.mjs). Sans Node sur le poste, le test est sauté."""

import shutil
import subprocess

import pytest

from proto.config import CONFIG


def test_tableau_des_acteurs_d_un_theme():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js absent du poste")
    r = subprocess.run([node, str(CONFIG.racine / "tests" / "js" / "acteurs_theme.mjs"), str(CONFIG.racine)],
                       capture_output=True, encoding="utf-8", timeout=120, check=False)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "ok"
