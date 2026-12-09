"""Einstellungen und Ergebnis-Pfade — eigenes Modul (9.12.2026).

Anlaß: CodeQL meldete einen zyklischen Import zwischen `gui` und `__main__`:
`gui` holte `lade_einstellungen`, `speichere_einstellungen` und `ziel_pfad` aus
`__main__`, und `__main__` holt sich `gui` (für den Start der Oberfläche).

Die drei Helfer wandern deshalb hierher — sie brauchen keine Oberfläche. Die
Sprache der Oberfläche ist die einzige Abhängigkeit in die andere Richtung; sie
wird über `setze_sprachquelle()` hereingereicht (die Oberfläche setzt sie beim
Import), damit dieses Modul `gui` NICHT importieren muß. Rückfall: die gewählte
Sprache aus den Einstellungen, sonst Deutsch.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import namen

_S_PRACHQUELLE: list = [None]


def setze_sprachquelle(funktion) -> None:
    """Die Oberfläche reicht hier ihre Sprachwahl herein (bricht den Zyklus)."""
    _S_PRACHQUELLE[0] = funktion


def einstellungen_pfad() -> Path:
    """Pfad der Einstellungsdatei im Benutzerordner (~/.text-schwaerzen.json)."""
    return Path.home() / ".text-schwaerzen.json"


def lade_einstellungen() -> dict:
    """Liest die Einstellungen; fehlt die Datei oder ist sie kaputt, kommt {}. """
    try:
        return json.loads(einstellungen_pfad().read_text(encoding="utf-8"))
    except Exception:
        return {}


def speichere_einstellungen(daten: dict) -> None:
    """Schreibt die Einstellungen als JSON; Schreibfehler werden still übergangen."""
    try:
        einstellungen_pfad().write_text(json.dumps(daten, ensure_ascii=False, indent=1),
                                        encoding="utf-8")
    except Exception:
        pass


def oberflaechen_sprache() -> str:
    """Deutsch oder Englisch — für Namen wie „-bearbeitet" / „-edited".

    Nicht zu verwechseln mit `--sprache` (Tesseract, „deu"/„eng"). Ist eine
    Sprachquelle gesetzt (die Oberfläche), wird sie gefragt; sonst gilt die
    gespeicherte Sprache, sonst Deutsch.
    """
    quelle = _S_PRACHQUELLE[0]
    if quelle is not None:
        try:
            return str(quelle())
        except Exception:
            pass
    gewaehlt = str(lade_einstellungen().get("sprache", "") or "")
    return gewaehlt if gewaehlt in ("de", "en") else "de"


def ziel_pfad(quelle: Path, endung: str | None = None) -> Path:
    """Ergebnis neben dem Original oder im gewählten Ablageordner."""
    endung = endung or ("pdf" if quelle.suffix.lower() == ".pdf" else "png")
    name = quelle.stem + namen.zusatz(oberflaechen_sprache()) + "." + endung
    ablage = lade_einstellungen().get("ablage")
    if ablage:
        ordner = Path(ablage)
        if ordner.is_dir():
            return ordner / name
    return quelle.with_name(name)
