"""Pfeil und Linie müssen an den Kanten geglättet sein (17.12.2026).

ImageDraw.line zeichnet ohne Kantenglättung. Bei einer flachen Schräge sah
Julius bei 58 % Treppenstufen, auch im gespeicherten PDF. Der Test zeichnet
einen flachen Pfeil und eine Linie bei 100 % und im Editor-Weg bei 58 % und
verlangt Zwischenfarben an den Kanten.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

WURZEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WURZEL))

from textschwaerzen.markieren import Form, zeichne_formen


def _farbenzahl(bild: Image.Image) -> int:
    return len(bild.convert("RGB").getcolors(maxcolors=10000000) or [])


def _zeichne_bei(bild: Image.Image, form: Form, zoom: float) -> Image.Image:
    if zoom == 1.0:
        klein, f = bild, form
    else:
        klein = bild.resize((int(bild.width * zoom), int(bild.height * zoom)),
                            Image.LANCZOS)
        f = Form(form.art, int(form.x1 * zoom), int(form.y1 * zoom),
                 int(form.x2 * zoom), int(form.y2 * zoom), farbe=form.farbe,
                 dicke=form.dicke, feld=dict(form.feld))
    return zeichne_formen(klein, [f]).convert("RGB")


def test_pfeil_hat_zwischenfarben_bei_100_und_58_prozent():
    grund = Image.new("RGB", (900, 300), "white")
    pfeil = Form("pfeil", 30, 120, 850, 160, farbe=(30, 90, 200), dicke=4,
                 feld={"richtung": "rechts"})
    for zoom in (1.0, 0.58):
        ergebnis = _zeichne_bei(grund, pfeil, zoom)
        farben = ergebnis.getcolors(maxcolors=10000000) or []
        assert len(farben) > 2, (  # noqa: S101
            "bei %d %% nur %d Farben — keine Kantenglättung" % (round(zoom * 100), len(farben)))
        print("  ok    Pfeil bei %d %%: %d Farben (Zwischenstufen vorhanden)"
              % (round(zoom * 100), len(farben)))


def test_linie_ist_ebenfalls_geglaettet():
    grund = Image.new("RGB", (900, 300), "white")
    linie = Form("linie", 30, 120, 850, 160, farbe=(0, 0, 0), dicke=4)
    ergebnis = _zeichne_bei(grund, linie, 0.58)
    farben = ergebnis.getcolors(maxcolors=10000000) or []
    assert len(farben) > 2  # noqa: S101
    print("  ok    Linie bei 58 %%: %d Farben" % len(farben))


if __name__ == "__main__":
    test_pfeil_hat_zwischenfarben_bei_100_und_58_prozent()
    test_linie_ist_ebenfalls_geglaettet()
    print("Alles in Ordnung.")
