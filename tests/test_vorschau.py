"""Vorschau: welche Arten würden geschwärzt (14.12.2026)."""
from __future__ import annotations

import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WURZEL))

from textschwaerzen.vorschau import sammle  # noqa: E402


def test_vorschau_zaehlt_und_nennt_beispiele(tmp_path):
    datei = tmp_path / "notiz.txt"
    datei.write_text(
        "Mail an max@example.com\n"
        "Tel. 030 1234567\n"
        "Steuernummer 12/345/67890\n"
        "Hallo Welt\n",
        encoding="utf-8",
    )
    treffer = sammle(datei)
    assert "mail" in treffer and treffer["mail"][0] == 1
    assert "telefon" in treffer
    assert "steuernummer" in treffer
    assert "Hallo Welt" not in " ".join(treffer["mail"][1])
