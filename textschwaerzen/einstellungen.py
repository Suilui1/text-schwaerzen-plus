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


def _erste_sprache(text: str) -> str:
    """Liest »de« aus der Ausgabe von `defaults read … AppleLanguages`."""
    import re
    treffer = re.search(r"[\"']?([a-z]{2})(?:[-_][A-Za-z]{2})?[\"']?", text or "")
    return treffer.group(1) if treffer else ""


_STARTSPRACHE = ""


def setze_startsprache(code: str) -> None:
    """Merkt die Sprache, mit der der Prozeß gestartet ist (für den Selbsttest)."""
    global _STARTSPRACHE
    _STARTSPRACHE = code


def startsprache() -> str:
    """Sprache der laufenden Systemdialoge (aus dem Start)."""
    return _STARTSPRACHE


def lies_apple_sprache() -> str:
    """Die AppleLanguages-Sprache dieser App (zwei Buchstaben) oder ""."""
    import subprocess
    kennung = "de.julius-k.text-schwaerzen-rechner"
    try:
        aus = subprocess.run(["defaults", "read", kennung, "AppleLanguages"],
                             capture_output=True, text=True, timeout=5)
    except Exception:
        return ""
    return _erste_sprache(aus.stdout)


def setze_apple_sprache(code: str | None = None) -> bool:
    """Setzt die macOS-Sprache DIESER App — für Systemdialoge (14.12.2026).

    Anlaß (Julius): In der spanischen Oberfläche war der Dateidialog deutsch.
    macOS wählt die Sprache der Systemdialoge nach der APP-Sprache, nicht nach
    dem Sprachschalter im Programm. Deshalb wird `AppleLanguages` im eigenen
    Bündel gesetzt. Rückgabe True heißt: der Wert hat sich geändert — die App
    muß neu starten, damit der Dialog die neue Sprache spricht.
    """
    import subprocess
    import sys

    if sys.platform != "darwin" or not getattr(sys, "frozen", False):
        return False
    if code is None:
        code = str(lade_einstellungen().get("sprache", "system") or "system")
    kennung = "de.julius-k.text-schwaerzen-rechner"
    moeglich = ("de", "en", "fr", "es", "it", "pt", "ja", "zh")
    if code != "system" and code not in moeglich:
        return False
    alt = ""
    try:
        aus = subprocess.run(["defaults", "read", kennung, "AppleLanguages"],
                             capture_output=True, text=True, timeout=5)
        alt = _erste_sprache(aus.stdout)
    except Exception:
        alt = ""
    neu = "" if code == "system" else code
    # macOS erwartet für Chinesisch die Schriftvariante, für Portugiesisch die
    # Region — mit nacktem »zh« bleibt der Systemdialog sonst englisch (14.12.2026).
    apple = {"zh": "zh-Hans", "pt": "pt-PT"}.get(neu, neu)
    try:
        if apple:
            subprocess.run(["defaults", "write", kennung, "AppleLanguages",
                            "-array", apple], capture_output=True, timeout=5)
        else:
            subprocess.run(["defaults", "delete", kennung, "AppleLanguages"],
                           capture_output=True, timeout=5)
    except Exception:          # bewusst: ohne defaults bleibt die Systemsprache
        return False
    return alt != neu


def starte_neu(verzoegert: bool = False) -> bool:
    """Startet das App-Bündel neu (macOS), damit die Systemdialoge die Sprache übernehmen.

    Anlaß 14.12.2026 (Julius): »der öffnen dialog ist sprachlich chaotisch«. macOS liest
    `AppleLanguages` nur beim Start; ein Sprachwechsel braucht deshalb einen neuen Start.
    Der kleine Umweg über `sh` gibt der alten Instanz Zeit, die Sperre freizugeben.
    """
    import shlex
    import subprocess
    import sys

    if sys.platform != "darwin" or not getattr(sys, "frozen", False):
        return False
    try:
        buendel = Path(sys.executable).resolve().parents[2]
        if buendel.suffix != ".app":
            return False
        from .aktualisierung import umgebung_ohne_pyinstaller
        umgebung = umgebung_ohne_pyinstaller()
        # --sprache-gesetzt verhindert eine Schleife, falls das Schreiben scheitert.
        # Beim Sprachwechsel läuft die alte Instanz noch (Instanzsperre) — dann erst
        # nach einer Sekunde starten. Beim Start gibt es keine Sperre, direkt starten.
        if verzoegert:
            subprocess.Popen(["sh", "-c", "sleep 1; open -n " + shlex.quote(str(buendel))
                              + " --args --sprache-gesetzt"], start_new_session=True,
                             env=umgebung)
        else:
            subprocess.Popen(["open", "-n", str(buendel), "--args", "--sprache-gesetzt"],
                             start_new_session=True, env=umgebung)
        return True
    except Exception:
        return False
