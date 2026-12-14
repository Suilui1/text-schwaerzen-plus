"""Stapelverarbeitung: mehrere Dateien, je Datei ein Ergebnis (14.12.2026)."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

WURZEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WURZEL))

from textschwaerzen.stapel import bericht, verarbeite_stapel  # noqa: E402


FONT = Path("/System/Library/Fonts/Supplemental/Arial.ttf")


def _bild(pfad: Path, text: str) -> None:
    from PIL import Image, ImageDraw, ImageFont

    bild = Image.new("RGB", (1000, 180), "white")
    zeichner = ImageDraw.Draw(bild)
    zeichner.text((30, 50), text, fill="black", font=ImageFont.truetype(str(FONT), 34))
    bild.save(pfad)


@pytest.mark.skipif(not FONT.exists(), reason="Arial fehlt")
def test_stapel_zwei_dateien(tmp_path, monkeypatch):
    # Vision statt Tesseract: der Vision-Helfer liest die Testbilder zuverlässig.
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    bild = tmp_path / "bild.png"
    _bild(bild, "Schreiben an max@example.com")
    text = tmp_path / "notiz.txt"
    text.write_text("Mail an max@example.com\nHallo Welt\n", encoding="utf-8")

    ergebnisse = verarbeite_stapel([bild, text], "gezielt")
    assert len(ergebnisse) == 2
    assert all(e["fehler"] is None for e in ergebnisse), ergebnisse
    assert all(e["ziel"] is not None and e["ziel"].exists() for e in ergebnisse)
    assert ergebnisse[0]["zahlen"].get("mail", 0) >= 1
    assert ergebnisse[1]["zahlen"].get("mail", 0) >= 1
    zeilen = bericht(ergebnisse)
    assert len(zeilen) == 2
    assert all("FEHLER" not in z for z in zeilen)
