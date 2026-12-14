"""Wortlisten je Seite: `schwaeze_pdf` muß die Auswahl der richtigen Seite geben.

Anlaß 14.12.2026 (Julius: »Wortliste je Seite oder aus allen Seiten«): Bisher galt
die Wortliste von Seite 1 für alle Seiten. Der Test prüft die Verteilung ohne
PyMuPDF und ohne OCR: ein gefälschtes Dokument und ein Aufzeichner.
"""
from __future__ import annotations

import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WURZEL))

from textschwaerzen import pdf  # noqa: E402


class _Rect:
    width = 100
    height = 100


class _Pixmap:
    def save(self, pfad) -> None:
        Path(pfad).write_bytes(b"png")


class _Seite:
    rect = _Rect()

    def get_pixmap(self, matrix=None, **k):
        return _Pixmap()


class _NeueSeite:
    def insert_image(self, *a, **k) -> None:
        pass


class _Dokument:
    def __init__(self, seiten: int):
        self.page_count = seiten

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __iter__(self):
        return iter([_Seite() for _ in range(self.page_count)])

    def new_page(self, **k):
        return _NeueSeite()

    def save(self, pfad) -> None:
        Path(pfad).write_bytes(b"pdf")


class _Fitz:
    @staticmethod
    def Matrix(a, b):
        return None

    def open(self, pfad=None):
        return _Dokument(2 if pfad is not None else 0)


def _aufzeichnen(monkeypatch):
    aufrufe: list[set[str]] = []

    def fake(quelle, ziel, modus, worte, behalten, sprache, erlaubt=None):
        aufrufe.append(set(worte or ()))
        Path(ziel).write_bytes(b"png")
        return {}

    monkeypatch.setattr(pdf, "_fitz", lambda: _Fitz())
    monkeypatch.setattr(pdf, "schwaeze_datei", fake)
    return aufrufe


def test_worte_je_seite(monkeypatch, tmp_path):
    aufrufe = _aufzeichnen(monkeypatch)
    pdf.schwaeze_pdf(tmp_path / "a.pdf", tmp_path / "b.pdf", "worte",
                     {2: {"Beta"}})
    assert aufrufe == [set(), {"Beta"}]


def test_worte_fuer_alle_seiten(monkeypatch, tmp_path):
    aufrufe = _aufzeichnen(monkeypatch)
    pdf.schwaeze_pdf(tmp_path / "a.pdf", tmp_path / "b.pdf", "worte",
                     {"Beta"})
    assert aufrufe == [{"Beta"}, {"Beta"}]
