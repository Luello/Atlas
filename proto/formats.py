"""Mise en forme des nombres à la française, commune à la publication et aux vues détaillées."""

from __future__ import annotations

ESPACE_FINE = " "


def formater(v: float | None, decimales: int = 0, signe: bool = False) -> str | None:
    """Nombre à la française : espace fine insécable, virgule décimale, vrai signe moins (U+2212) ;
    `signe` ajoute « + » aux évolutions positives."""
    if v is None:
        return None
    texte = f"{abs(v):,.{decimales}f}".replace(",", "X").replace(".", ",").replace("X", ESPACE_FINE)
    nul = float(texte.replace(ESPACE_FINE, "").replace(",", ".")) == 0
    if v < 0 and not nul:
        return "−" + texte
    return ("+" + texte) if (signe and v > 0 and not nul) else texte
