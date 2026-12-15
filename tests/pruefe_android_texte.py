#!/usr/bin/env python3
"""Sucht Ersatzschreibweisen in ANGEZEIGTEN Texten der Android-Fassung.

Anlaß 1.12.2026 (Julius, mit Bildschirmfotos): Android zeigte »Text geschwaerzt«,
»5 Zeilen, 4 geschwaerzt«, »Woerter erkannt« und »Gespeichert: content://…«.

Die Texte standen teils fest im Kotlin-Code, nicht in der Sprachtabelle — deshalb fand
sie keine Übersetzungsprüfung. Dieses Skript liest die Kotlin-Dateien und prüft NUR
Zeichenketten (Kommentare und Bezeichner bleiben außen vor):

  · Zeichenketten mit Leerzeichen gelten als Anzeigetext.
  · Verdächtig sind »geschwaerzt«, »Woerter erkannt«, »groesseres«, »ueber«, »fuer« …
  · Erlaubt bleiben Werkzeugschlüssel (»schwaerzen«), Protokollnamen (»Textschwaerzen«)
    und Dateinamen (»geschwaerzt.txt«) — sie enthalten kein Leerzeichen.
"""
from __future__ import annotations

import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

VERDACHT = ["geschwaerzt", "Geschwaerzt", "Woerter erkannt", "groesseres", "groessere",
            " fuer ", " ueber ", " koennen", " muessen", " waehlen", "aendern",
            "oeffnen", "schliessen ohne"]
# Diese Wendungen sind Absicht (Dateinamen, Schlüssel) und werden übergangen.
ERLAUBT = ("geschwaerzt.txt", "-geschwaerzt", "schwaerzen", "Textschwaerzen")


def zeichenketten(inhalt: str) -> list[str]:
    """Alle Zeichenketten einer Kotlin-Datei, ohne Kommentare."""
    ergebnis = []
    i = 0
    laenge = len(inhalt)
    while i < laenge:
        zeichen = inhalt[i]
        if zeichen == "/" and i + 1 < laenge and inhalt[i + 1] == "/":
            i = inhalt.find("\n", i)
            if i < 0:
                break
            continue
        if zeichen == "/" and i + 1 < laenge and inhalt[i + 1] == "*":
            ende = inhalt.find("*/", i + 2)
            i = laenge if ende < 0 else ende + 2
            continue
        if zeichen == '"':
            i += 1
            text = []
            while i < laenge and inhalt[i] != '"':
                if inhalt[i] == "\\" and i + 1 < laenge:
                    text.append(inhalt[i:i + 2])
                    i += 2
                    continue
                text.append(inhalt[i])
                i += 1
            ergebnis.append("".join(text))
        i += 1
    return ergebnis


def main() -> int:
    basis = Path(__file__).resolve().parent.parent / "android/app/src/main/java/de/juliusk/textschwaerzen"
    if not basis.is_dir():
        print("  übersprungen: Android-Quellen nicht gefunden")
        return 0
    befunde = []
    geprueft = 0
    for datei in sorted(basis.glob("*.kt")):
        for text in zeichenketten(datei.read_text(encoding="utf-8")):
            if " " not in text:
                continue
            if any(wendung in text for wendung in ERLAUBT):
                continue
            geprueft += 1
            if datei.name != "Texte.kt" and text.startswith(
                    ("Klassisch (", "Weich (", "Farbig (")):
                befunde.append("%s: Stilname fest auf Deutsch: %r"
                               % (datei.name, text[:70]))
                continue
            for wort in VERDACHT:
                if wort in text:
                    befunde.append("%s: %r" % (datei.name, text[:70]))
                    break
    if befunde:
        for befund in befunde:
            print("  FEHLER:", befund)
        return 1
    print("  ok    %d Anzeigetexte ohne Ersatzschreibweise" % geprueft)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
