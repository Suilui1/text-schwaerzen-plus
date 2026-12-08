"""Prüft das Drehen und Verschieben von Markierungen bei kleiner Anzeige.

Anlaß 30.11.2026: Julius — „pfeil ist nicht mehr drehbar". Er arbeitete bei 7 % Anzeige
(großes Foto). Die Trefferfläche der Endpunkte stand fest auf 14 BILDpixel; bei 7 % sind
das 0,98 Bildschirmpunkte. Gemessen: bei 100 %, 25 % und 8 % drehte der Pfeil, bei 7 %
nicht — reiner Zufall der Rundung. Nach dem Umbau (Trefferfläche als Bildschirmgröße)
dreht er bei jedem Zoom.

Geprüft wird:
  1. Drehen am Endpunkt bei 100 %, 25 %, 8 % und 7 %.
  2. Dabei wird die Maus ABSICHTLICH 3 Punkte neben den Griff gesetzt (wie eine Hand).
  3. Verschieben eines Pfeils bei 7 % (dieselbe Trefferfläche).

Aufruf:  python3 tests/pruefe_drehen.py
Für die CI (virtueller Bildschirm): xvfb-run -a python tests/pruefe_drehen.py
"""
from __future__ import annotations

import math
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


class Maus:
    def __init__(self, x: float, y: float):
        self.x, self.y = int(x), int(y)


def main() -> int:
    import tkinter as tk

    from PIL import Image

    from textschwaerzen import editor as ed

    echtes_warten = tk.Toplevel.wait_window
    tk.Toplevel.wait_window = lambda self, *a, **k: None
    try:
        with tempfile.TemporaryDirectory() as ordner:
            bild = Path(ordner) / "probe.png"
            Image.new("RGB", (1600, 1200), "white").save(bild)
            probeneditor = ed.Editor(bild, "de")
            fenster = probeneditor.fenster
            fenster.update()
            probeneditor.setze_werkzeug("pfeil")

            def leeren() -> None:
                for formen in probeneditor.dokument.formen:
                    formen.clear()
                probeneditor.auswahl = None
                probeneditor.griff = None

            def ziehen(x1, y1, x2, y2) -> None:
                probeneditor.starten(Maus(x1, y1))
                probeneditor.ziehen(Maus(x2, y2))
                probeneditor.loslassen(Maus(x2, y2))

            def winkel(form) -> float:
                return math.degrees(math.atan2(form.y2 - form.y1, form.x2 - form.x1))

            for zoom in (1.0, 0.25, 0.08, 0.07):
                leeren()
                probeneditor.zoom = zoom
                probeneditor.zeichne()
                fenster.update()
                # INNERHALB des Bildes zeichnen (Bildkoordinaten × Zoom): seit 30.11.2026
                # werden Markierungen auf das Bild begrenzt — was außerhalb liegt, wäre im
                # Ergebnis nicht zu sehen. Ein Zug im leeren Bereich neben dem Bild ist
                # deshalb kein sinnvoller Prüffall mehr.
                ziehen(300 * zoom, 300 * zoom, 900 * zoom, 700 * zoom)
                if not probeneditor.dokument.formen[0]:
                    pruefe(False, "Pfeil bei %d %% gezeichnet" % round(zoom * 100))
                    continue
                form = probeneditor.dokument.formen[0][0]
                vorher = winkel(form)
                # Maus 3 Punkte NEBEN den Griff — wie eine Hand es trifft
                ex, ey = int(form.x2 * zoom) + 3, int(form.y2 * zoom) + 3
                ziehen(ex, ey, ex + 60, ey + 80)
                nachher = winkel(probeneditor.dokument.formen[0][0])
                pruefe(abs(nachher - vorher) > 2,
                       "Pfeil dreht sich bei %d %% (%.1f° → %.1f°)"
                       % (round(zoom * 100), vorher, nachher))

            # Verschieben bei kleiner Anzeige: Griff nicht nötig, aber die Form muß
            # treffbar sein (Rand ebenfalls als Bildschirmgröße gerechnet).
            leeren()
            probeneditor.zoom = 0.07
            probeneditor.zeichne()
            fenster.update()
            ziehen(300 * 0.07, 300 * 0.07, 900 * 0.07, 700 * 0.07)
            form = probeneditor.dokument.formen[0][0]
            vorher_mitte = ((form.x1 + form.x2) / 2, (form.y1 + form.y2) / 2)
            mx = int(vorher_mitte[0] * 0.07) + 2
            my = int(vorher_mitte[1] * 0.07) + 2
            ziehen(mx, my, mx + 80, my + 40)
            form = probeneditor.dokument.formen[0][0]
            nachher_mitte = ((form.x1 + form.x2) / 2, (form.y1 + form.y2) / 2)
            verschoben = (abs(nachher_mitte[0] - vorher_mitte[0]) > 5
                          or abs(nachher_mitte[1] - vorher_mitte[1]) > 5)
            pruefe(verschoben, "Pfeil läßt sich bei 7 % anfassen und verschieben")
            fenster.destroy()
    finally:
        tk.Toplevel.wait_window = echtes_warten

    print()
    if befunde:
        print("%d Befund(e):" % len(befunde))
        for zeile in befunde:
            print("  · " + zeile)
        return 1
    print("Endpunkte lassen sich bei jeder Anzeige greifen und drehen")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
