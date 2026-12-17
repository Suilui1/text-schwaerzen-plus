"""Prüft zwei Punkte aus Julius' Windows-Prüfung (30.11.2026).

1. „in der app oeffnen funktioniert nicht mit txt, editor geht auf" — für Textdateien
   wurde der Editor des SYSTEMS geöffnet (Notepad). Jetzt muß der eigene Textdatei-Weg
   laufen (schwärzen, Ergebnis daneben).
2. „kein app symbol sichtbar" — die EXE trug das Blütenbild, Fenster- und Taskleiste
   zeigten das Tk-Standardsymbol. Jetzt setzt das Fenster iconphoto aus icon.png.

Aufruf:  python3 tests/pruefe_oeffnen.py
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WURZEL))

befunde: list[str] = []



# Windows-Python schreibt sonst cp1252 und bricht bei „→" oder „≥" ab (1.12.2026:
# auf Julius' Rechner gemessen — die Prüfung meldete dann FEHLER, obwohl die App in
# Ordnung war). Ausgabe deshalb auf UTF-8 stellen, egal auf welchem System.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def pruefe(ok: bool, was: str) -> bool:
    print("  %-5s %s" % ("ok" if ok else "FEHLT", was))
    if not ok:
        befunde.append(was)
    return ok


def main() -> int:
    from textschwaerzen import gui

    with tempfile.TemporaryDirectory() as ordner:
        echt = Path(ordner) / "e.json"
        # Nach dem Umbau vom 9.12.2026 liegt der Pfad im eigenen Modul.
        from textschwaerzen import einstellungen
        einstellungen.einstellungen_pfad = lambda: echt

        print("Symbolpfad")
        pfad = gui.App.symbol_pfad()
        pruefe(pfad is not None and Path(pfad).is_file(), "Blütenbild gefunden: %s" % pfad)
        pruefe(Path(pfad).suffix == ".png", "es ist ein PNG (%s)" % Path(pfad).suffix)

        print("Textdatei: im Programm statt im Systemeditor")
        app = gui.App("de")
        app.wurzel.update()
        gerufen = {"text": 0, "extern": 0}
        app.textdatei_schwaerzen = lambda datei: gerufen.__setitem__("text", gerufen["text"] + 1)
        app.oeffne_extern = lambda datei: gerufen.__setitem__("extern", gerufen["extern"] + 1)
        text = Path(ordner) / "notiz.txt"
        text.write_text("Beispiel GmbH, Musterstrasse 1", encoding="utf-8")
        app.in_app_oeffnen(text)
        pruefe(gerufen["text"] == 1, "Textdatei geht an den eigenen Weg (%d)" % gerufen["text"])
        pruefe(gerufen["extern"] == 0,
               "kein Systemeditor mehr (%d)" % gerufen["extern"])
        bild = Path(ordner) / "bild.png"
        from PIL import Image
        Image.new("RGB", (60, 40), "white").save(bild)
        import textschwaerzen.editor as ed
        alt = ed.oeffne
        ed.oeffne = lambda datei, sprache="de", bei_gespeichert=None: gerufen.__setitem__("bild", True)
        try:
            app.in_app_oeffnen(bild)
        finally:
            ed.oeffne = alt
        pruefe(gerufen.get("bild") is True, "Bild geht an den Editor")
        pruefe(bool(getattr(app, "_symbol_bild", None)),
               "Fenster hat ein Symbolbild gesetzt")
        app.wurzel.destroy()

    print()
    if befunde:
        print("%d Befund(e):" % len(befunde))
        for z in befunde:
            print("  · " + z)
        return 1
    print("Textdateien bleiben im Programm, das Fenster trägt das Blütenbild")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
