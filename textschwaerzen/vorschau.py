"""Vorschau vor dem Schwärzen: welche Arten würden getroffen (14.12.2026).

Julius: »Muster … mit Vorschau, damit falsche Treffer nicht mehr schaden«. Die
Vorschau erkennt die erste Seite (bzw. das Bild/die Textdatei) und zählt je Art,
was geschwärzt würde. Der Nutzer kreuzt an, welche Arten wirklich geschwärzt werden.
"""
from __future__ import annotations

from pathlib import Path

from . import regeln
from .erkennung import erkenne_zeilen

TEXTENDUNGEN = {".txt", ".csv", ".log", ".md"}


def _zeilen(quelle: Path, sprache: str) -> list[str]:
    """Die Textzeilen der ersten Seite (PDF), des Bildes oder der Textdatei."""
    endung = quelle.suffix.lower()
    if endung in TEXTENDUNGEN:
        return quelle.read_text(encoding="utf-8", errors="replace").split("\n")
    if endung == ".pdf":
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        import tempfile
        with fitz.open(quelle) as dokument:
            if dokument.page_count == 0:
                return []
            seite = dokument[0]
            pixmap = seite.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                bild = Path(tmp.name)
            try:
                pixmap.save(bild)
                return [z.text for z in erkenne_zeilen(bild, sprache=sprache)]
            finally:
                bild.unlink(missing_ok=True)
    return [z.text for z in erkenne_zeilen(quelle, sprache=sprache)]


def sammle(quelle: Path, sprache: str = "deu") -> dict[str, tuple[int, list[str]]]:
    """Art → (Anzahl, bis zu drei Beispielzeilen) für die erste Seite/Datei."""
    treffer: dict[str, tuple[int, list[str]]] = {}
    for zeile in _zeilen(quelle, sprache):
        for art in regeln.treffer(zeile, "gezielt"):
            anzahl, beispiele = treffer.get(art, (0, []))
            neu = list(beispiele)
            kurz = zeile.strip()
            if kurz and kurz not in neu and len(neu) < 3:
                neu.append(kurz[:90])
            treffer[art] = (anzahl + 1, neu)
    return treffer
