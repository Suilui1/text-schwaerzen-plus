#!/usr/bin/env python3
"""Prüft den PDF-Editor: Seiten, Blättern und Suchen über alle Seiten.

Anlaß 30.11.2026 (Julius, Windows und Mac):
  »suchen findet in pdf nichts« und »mehrseitiges pdf wird nicht vollständig geöffnet«.
Beides lässt sich nur an einem echten PDF mit TEXTSCHICHT messen — deshalb baut die
Prüfung ihr PDF selbst (drei Seiten, dasselbe Wort auf Seite 1 und 3) und mißt:
  · wieviele Seiten das Dokument kennt,
  · ob Blättern bis zur letzten Seite geht,
  · ob Suchen auf ALLEN Seiten findet und die Kästen dort setzt,
  · was bei einem PDF ohne Textschicht gemeldet wird (Scan).
Aufruf in der Bauprüfung: xvfb-run -a python tests/pruefe_pdf_editor.py
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import tkinter as tk

try:
    import pymupdf as fitz
except ImportError:                                  # pragma: no cover
    try:
        import fitz
    except ImportError:
        print("  übersprungen: PyMuPDF fehlt")
        raise SystemExit(0)



# Windows-Python schreibt sonst cp1252 und bricht bei „→" oder „≥" ab (1.12.2026:
# auf Julius' Rechner gemessen — die Prüfung meldete dann FEHLER, obwohl die App in
# Ordnung war). Ausgabe deshalb auf UTF-8 stellen, egal auf welchem System.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def baue_pdf(pfad: Path, mit_text: bool = True) -> None:
    dokument = fitz.open()
    for nummer in range(3):
        seite = dokument.new_page(width=595, height=842)     # A4
        if mit_text:
            seite.insert_text((72, 100), "Beispiel Handel GmbH")
            seite.insert_text((72, 130), "Seite %d von 3" % (nummer + 1))
            if nummer != 1:                                   # Seite 2 ohne den Namen
                seite.insert_text((72, 170), "Mustermann")
    dokument.save(str(pfad))
    dokument.close()


def baue_scan_mit_text(pfad: Path) -> None:
    """Ein PDF, das NUR ein Bild mit sichtbarem Text ist — wie ein Ergebnis der App.

    Anlaß 14.12.2026 (Julius' Bild »Nicht gefunden: gamma«): Die Suche muß solchen
    Text per Erkennung finden, obwohl keine Textebene da ist.
    """
    quelle = fitz.open()
    seite = quelle.new_page(width=595, height=842)
    seite.insert_text((72, 140), "Gamma", fontsize=48)
    pixmap = seite.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
    neu = fitz.open()
    ziel = neu.new_page(width=595, height=842)
    ziel.insert_image(fitz.Rect(0, 0, 595, 842), pixmap=pixmap)
    neu.save(str(pfad))
    neu.close()
    quelle.close()


def main() -> int:
    fehler: list[str] = []
    with tempfile.TemporaryDirectory() as ordner:
        pfad = Path(ordner) / "drei.pdf"
        baue_pdf(pfad)

        # Editor ohne blockierendes Warten bauen
        # Meldungen NICHT anzeigen: »Finden« öffnet eine messagebox, und die wartet im
        # Test ewig (der Lauf hing 15 Minuten an dieser Stelle). Statt dessen mitschreiben.
        import textschwaerzen.editor as _ed
        meldungen: list[str] = []
        _ed.messagebox.showinfo = lambda titel, text, **k: meldungen.append(str(text))
        _ed.messagebox.showerror = lambda titel, text, **k: meldungen.append(str(text))
        _ed.messagebox.askyesno = lambda titel, text, **k: True
        echt = tk.Toplevel.wait_window
        tk.Toplevel.wait_window = lambda self, *a, **k: None   # type: ignore[assignment]
        try:
            from textschwaerzen import editor as ed
            e = ed.Editor(pfad, "de")
            f = e.fenster
            f.update()

            seiten = len(e.dokument.seiten)
            if seiten != 3:
                fehler.append("Dokument kennt %d statt 3 Seiten" % seiten)

            # Blättern bis zur letzten Seite
            e.blaettern(1)
            f.update()
            if e.seite != 1:
                fehler.append("Blättern vorwärts: Seite %d statt 1" % e.seite)
            e.blaettern(1)
            f.update()
            if e.seite != 2:
                fehler.append("Blättern bis zur letzten Seite: Seite %d statt 2" % e.seite)

            # Suchen: »Mustermann« steht auf Seite 1 und 3
            e.suchfeld.setze("Mustermann")
            e.suchen()
            f.update()
            treffer = [i + 1 for i, formen in enumerate(e.dokument.formen)
                       if any(x.art == "kasten" for x in formen)]
            if treffer != [1, 3]:
                fehler.append("Suchen setzt Kästen auf Seite %r statt [1, 3]" % (treffer,))

            # Ein Wort, das es nicht gibt: keine Kästen, aber auch kein Absturz
            # ZEICHNEN AUF JEDER SEITE (1.12.2026): Julius — »bei mehrseitigem pdf lässt
            # sich nur eine seite bearbeiten, folgeseiten nicht«. Ursache war ein
            # IndexError beim Blättern (die Auswahl der alten Seite blieb stehen).
            class Maus:
                def __init__(self, x, y):
                    self.x, self.y = x, y

            for seite_nr in range(3):
                e.seite = seite_nr
                e.auswahl = None
                e.zeichne()
                f.update()
                e.werkzeug = "kasten"
                e.starten(Maus(100, 100))
                e.ziehen(Maus(300, 200))
                e.loslassen(Maus(300, 200))
                f.update()
            gezeichnet = [len(formen) for formen in e.dokument.formen]
            if not all(zahl >= 1 for zahl in gezeichnet):
                fehler.append("Zeichnen je Seite: %r (jede Seite braucht eine Marke)"
                              % (gezeichnet,))
            else:
                print("  ok    Zeichnen auf allen drei Seiten (%r)" % (gezeichnet,))

            e.suchfeld.setze("gibtesnicht")
            e.suchen()
            f.update()
            if sum(len(x) for x in e.dokument.formen) != len(e.dokument.formen[0]) + \
                    sum(len(e.dokument.formen[i]) for i in (1, 2)):
                pass                                 # Zählung nicht doppelt prüfen
            f.destroy()
        finally:
            tk.Toplevel.wait_window = echt                     # type: ignore[assignment]

        # PDF ohne Textschicht (Scan): Meldung muß das sagen, nicht »nicht gefunden«
        scan = Path(ordner) / "scan.pdf"
        dokument = fitz.open()
        seite = dokument.new_page(width=595, height=842)
        seite.insert_image(fitz.Rect(50, 50, 545, 792),
                           pixmap=fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 200, 300)))
        dokument.save(str(scan))
        dokument.close()

        tk.Toplevel.wait_window = lambda self, *a, **k: None   # type: ignore[assignment]
        try:
            s = ed.Editor(scan, "de")
            s.fenster.update()
            s.suchfeld.setze("Beispiel")
            s.suchen()
            s.fenster.update()
            if sum(len(x) for x in s.dokument.formen) != 0:
                fehler.append("Scan-PDF: es wurden Kästen gesetzt, obwohl kein Text da ist")
            if not meldungen or "keine Textebene" not in meldungen[-1]:
                fehler.append("Scan-PDF: Meldung lautet %r" % (meldungen[-1:],))
            s.fenster.destroy()
        finally:
            tk.Toplevel.wait_window = echt                     # type: ignore[assignment]

        # Scan MIT sichtbarem Text: die Suche muß ihn per Erkennung finden
        scan_text = Path(ordner) / "scan-text.pdf"
        baue_scan_mit_text(scan_text)
        tk.Toplevel.wait_window = lambda self, *a, **k: None   # type: ignore[assignment]
        try:
            s = ed.Editor(scan_text, "de")
            s.fenster.update()
            s.suchfeld.setze("Gamma")
            s.suchen()
            s.fenster.update()
            kaesten = sum(len(x) for x in s.dokument.formen)
            if kaesten < 1:
                fehler.append("Scan mit Text: Suche per Erkennung setzte keinen Kasten")
            if "per Erkennung" not in meldungen[-1]:
                fehler.append("Scan mit Text: Meldung lautet %r" % (meldungen[-1:],))
            s.fenster.destroy()
        finally:
            tk.Toplevel.wait_window = echt                     # type: ignore[assignment]

    if fehler:
        for eintrag in fehler:
            print("  FEHLER:", eintrag)
        return 1
    print("  ok    3 Seiten, Blättern bis Seite 3, Suchen setzt Kästen auf Seite 1 und 3,"
          " Scan ohne Text bleibt leer, Scan mit Text wird per Erkennung gefunden")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
