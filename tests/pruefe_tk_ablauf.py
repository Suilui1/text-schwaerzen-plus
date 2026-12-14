#!/usr/bin/env python3
"""Prüft den Zwei-Schritt-Ablauf der Tk-Fassung (Text schwärzen).

Warum (25.11.2026): Die Tk-Fassung fragte mit vier Knöpfen auf einmal (Wie stark
schwärzen?); die macOS-Fassung seit dem 25.11. in zwei Schritten. Daß die neue
Reihenfolge stimmt, sieht man nur, wenn man die Knöpfe wirklich drückt — deshalb
fährt dieses Skript die Fenster und drückt sie über den eigenen Weg
(invoke()), nie durch Zerstören von außen.

Aufruf:
    python3 werkzeuge/pruefe_tk_ablauf.py

Achtung: das `python3` aus dem Pfad ist Homebrew-Python und hat KEIN Tk. Das Skript
startet sich deshalb selbst mit dem Python des Harness neu (es bringt Tk und Pillow mit).
Eine eigene Umgebung ist nicht nötig — /tmp/tsvenv war am 25.11. nur ein Umweg über
PyMuPDF, das sich unter macOS ohnehin nicht laden läßt.

Rückgabe 0 = alle Erwartungen erfüllt, 1 = Abweichung.

Grenze: PyMuPDF fehlt im Python des Harness (Signaturprüfung des Systems). Für den
Start der Oberfläche wird es aber schon beim Import verlangt (gui -> pdf). Deshalb
legt das Skript sich bei Bedarf ein leeres Platzhaltermodul "fitz" an — geprüft
werden nur die Fenster, nicht das PDF-Schreiben.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

# Das Homebrew-Python im Pfad hat kein Tk (25.11.2026: „Unsupported platform for standard
# library module '_tkinter'"). Das Python des Harness hat es. Deshalb hier prüfen und
# gegebenenfalls mit dem richtigen Python neu starten — sonst scheitert das Skript an
# einer Zeile, die mit der Sache nichts zu tun hat.
DSH_PYTHON = Path("/Users/h.a.j.krause/.dsh/dsh-runtimes/dsh-primary-runtime/"
                  "dependencies/python/bin/python3")



# Windows-Python schreibt sonst cp1252 und bricht bei „→" oder „≥" ab (1.12.2026:
# auf Julius' Rechner gemessen — die Prüfung meldete dann FEHLER, obwohl die App in
# Ordnung war). Ausgabe deshalb auf UTF-8 stellen, egal auf welchem System.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def _tk_ist_da() -> bool:
    try:
        import tkinter  # noqa: F401
        return True
    except Exception:
        return False


if not _tk_ist_da():
    if DSH_PYTHON.exists() and Path(sys.executable) != DSH_PYTHON:
        print("Kein Tk in %s — Neustart mit dem Python des Harness" % sys.executable)
        sys.stdout.flush()
        os.execv(str(DSH_PYTHON), [str(DSH_PYTHON), __file__] + sys.argv[1:])
    sys.exit("Kein Tk gefunden — bitte das Python des Harness nehmen: %s" % DSH_PYTHON)

import tkinter as tk  # noqa: E402 — muß nach der Prüfung stehen

REPO = Path(os.environ.get("TS_REPO",
                            str(Path(__file__).resolve().parents[1])))

fehler: list[str] = []


def pruefe(bedingung: bool, text: str) -> None:
    print(("  ok     " if bedingung else "  FEHLT  ") + text)
    if not bedingung:
        fehler.append(text)


def knopf_texte(widget) -> list[str]:
    """Alle Knöpfe unterhalb eines Fensters, in Reihenfolge."""
    gefunden: list[str] = []

    def lauf(w) -> None:
        for kind in w.winfo_children():
            try:
                # Seit 29.11.2026 sind die Knöpfe im Startfenster eigene Zeichenflächen
                # (gerundete Flächen wie im JamMan-Werkzeug) — sie tragen das Merkmal
                # `ist_knopf` und ihr Objekt kennt cget("text").
                if getattr(kind, "ist_knopf", False):
                    objekt = getattr(kind, "knopf_objekt", None)
                    if objekt is not None and kind.winfo_manager():
                        gefunden.append(str(objekt.cget("text")))
                elif kind.winfo_class() == "TButton":
                    gefunden.append(str(kind.cget("text")))
            except tk.TclError:
                pass
            lauf(kind)

    lauf(widget)
    return gefunden


def druecke(fenster, text: str) -> bool:
    def lauf(w):
        for kind in w.winfo_children():
            try:
                if getattr(kind, "ist_knopf", False):
                    objekt = getattr(kind, "knopf_objekt", None)
                    if objekt is not None and str(objekt.cget("text")) == text:
                        objekt.invoke()
                        return True
                elif kind.winfo_class() == "TButton" and str(kind.cget("text")) == text:
                    kind.invoke()
                    return True
            except tk.TclError:
                pass
            if lauf(kind):
                return True
        return False

    return lauf(fenster)


def neue_fenster(app) -> list:
    return [w for w in app.wurzel.winfo_children() if isinstance(w, tk.Toplevel)]


def frage_fahren(app, ist_pdf: bool, name: str, klicks: list[str]):
    """Ruft frage_modus auf und drückt die Knöpfe aus klicks der Reihe nach."""
    gesehen: list[list[str]] = []
    offen = [0]

    def weiter() -> None:
        fenster = neue_fenster(app)
        if not fenster:
            app.wurzel.after(80, weiter)
            return
        if offen[0] < len(klicks):
            f = fenster[-1]
            gesehen.append(knopf_texte(f))
            if not druecke(f, klicks[offen[0]]):
                gesehen[-1].append("!! Knopf nicht gefunden: " + klicks[offen[0]])
                f.destroy()
            offen[0] += 1
            app.wurzel.after(120, weiter)

    app.wurzel.after(120, weiter)
    wahl = app.frage_modus(ist_pdf, name)
    app.wurzel.update()
    return wahl, gesehen


def frage_fahren_text(app):
    gesehen: list[list[str]] = []

    def weiter() -> None:
        fenster = neue_fenster(app)
        if not fenster:
            app.wurzel.after(80, weiter)
            return
        gesehen.append(knopf_texte(fenster[-1]))
        druecke(fenster[-1], "Alles")

    app.wurzel.after(120, weiter)
    wahl = app.frage_modus_text()
    app.wurzel.update()
    return wahl, gesehen


class abschnitt:
    """Überschrift setzen und eine Ausnahme als Abweichung notieren.

    Ohne das brach die Gegenprobe gegen die alte Fassung mit einem Traceback ab —
    ein Prüfer, der stürzt, sagt nicht, was fehlt.
    """

    def __init__(self, titel: str) -> None:
        self.titel = titel

    def __enter__(self):
        print(self.titel)
        return self

    def __exit__(self, art, wert, spur) -> bool:
        if art is not None and issubclass(art, Exception):
            print("  AUSNAHME  %r" % (wert,))
            fehler.append("%s: Ausnahme %r" % (self.titel, wert))
            return True
        return False


def main() -> int:
    sys.path.insert(0, str(REPO))
    try:
        import fitz  # noqa: F401
    except ImportError:
        platzhalter = Path(tempfile.mkdtemp(prefix="fitz-platzhalter-"))
        (platzhalter / "fitz.py").write_text(
            '"""Platzhalter für die Prüfung der Fenster (kein PDF-Schreiben)."""\n'
            "version = ('0', 'Platzhalter')\n", encoding="utf-8")
        sys.path.insert(0, str(platzhalter))
        print("PyMuPDF fehlt — Platzhalter aus %s" % platzhalter)

    from textschwaerzen import gui

    with abschnitt("Startfenster"):
        app = gui.App("de")
        app.wurzel.update()
        app.wurzel.after(30000, app.wurzel.destroy)  # hängt nie länger als 30 s
        start = knopf_texte(app.wurzel)
        print("  Knöpfe: " + " | ".join(start))
        # Neues Startfenster (14.12.2026): drei Karten, Stapel-Knopf, Fußknöpfe.
        # Die Wache bleibt — sie soll verhindern, daß Knöpfe unbemerkt verschwinden.
        pruefe(len(start) == 9, "neun Knöpfe im Startfenster (%d)" % len(start))
        pruefe(sum(1 for t in start if t == "Öffnen…") == 3,
               "drei Karten-Knöpfe")
        pruefe(any("Stapel" in t for t in start), "Stapel-Knopf vorhanden")
        pruefe("Markieren von Hand" not in start,
               "kein eigener Knopf Markieren von Hand (steckt im ersten Schritt)")

    with abschnitt("Schritt 1 — Bild: Selbst markieren"):
        wahl, gesehen = frage_fahren(app, False, "foto.png", ["Selbst markieren"])
        pruefe(wahl == "markieren", "Rückgabe markieren (war: %r)" % (wahl,))
        pruefe(bool(gesehen) and gesehen[0][:2] == ["Automatisch schwärzen", "Selbst markieren"],
               "erster Schritt bietet Automatisch, Selbst markieren, Abbrechen")
        pruefe(bool(gesehen) and "Abbrechen" in gesehen[0], "Abbrechen steht im ersten Schritt")

    with abschnitt("Schritt 2 — Bild: Automatisch, dann Wortauswahl"):
        wahl, gesehen = frage_fahren(app, False, "foto.png",
                                     ["Automatisch schwärzen", "Nur markierte Wörter"])
        pruefe(wahl == "worte", "Rückgabe worte (war: %r)" % (wahl,))
        if len(gesehen) >= 2:
            print("  zweiter Schritt: " + " | ".join(gesehen[1]))
            pruefe(gesehen[1] == ["Nur Adressen und Namen", "Alles", "Nur markierte Wörter",
                                  "Rahmen ziehen", "Abbrechen"],
                   "Bild bietet vier Möglichkeiten plus Abbrechen")

    with abschnitt("Schritt 2 — PDF: kein Rahmen"):
        wahl, gesehen = frage_fahren(app, True, "brief.pdf",
                                     ["Automatisch schwärzen", "Abbrechen"])
        pruefe(wahl is None, "Abbrechen im zweiten Schritt gibt None (war: %r)" % (wahl,))
        if len(gesehen) >= 2:
            pruefe("Rahmen ziehen" not in gesehen[1], "PDF bietet keinen Rahmen")
            pruefe(gesehen[1][:3] == ["Nur Adressen und Namen", "Alles", "Nur markierte Wörter"],
                   "PDF bietet drei Möglichkeiten")

    with abschnitt("Schritt 3 — PDF-Art: Vorgabe bleibt sicher"):
        wahl, gesehen = frage_fahren(app, True, "brief.pdf",
                                     ["Automatisch schwärzen", "Alles", "Weiter"])
        pruefe(wahl == "alles", "PDF-Ablauf endet mit »alles« (war: %r)" % (wahl,))
        pruefe(app.pdf_durchsuchbar is False,
               "ohne Ankreuzen bleibt die Vorgabe das sichere Bild-PDF")

    with abschnitt("Schritt 1 — Abbrechen"):
        wahl, gesehen = frage_fahren(app, False, "foto.png", ["Abbrechen"])
        pruefe(wahl is None, "Abbrechen im ersten Schritt gibt None (war: %r)" % (wahl,))

    with abschnitt("Textdatei — nur eine Frage"):
        wahl, gesehen = frage_fahren_text(app)
        pruefe(wahl == "alles", "Textdatei liefert alles (war: %r)" % (wahl,))
        # Seit 30.11.2026 steht zusätzlich »Ansehen und suchen« im Fenster
        # (Julius: »txt … kein betrachten und suchen im text möglich«).
        erwartet = ["Nur Adressen und Namen", "Alles", "Ansehen und suchen", "Abbrechen"]
        pruefe(not gesehen or gesehen[0] == erwartet,
               "Textdatei fragt direkt nach der Stärke (war: %r)" % (gesehen[:1],))

    with abschnitt("verarbeite — Selbst markieren öffnet den Editor"):
        gerufen: list[Path] = []
        echt = gui.App.oeffne_editor
        echt_modus = app.frage_modus
        gui.App.oeffne_editor = lambda self, pfad: gerufen.append(Path(pfad))
        try:
            app.frage_modus = lambda ist_pdf, name="": "markieren"
            app.verarbeite(Path("/tmp/foto-fuer-pruefung.png"))
            pruefe(gerufen == [Path("/tmp/foto-fuer-pruefung.png")],
                   "verarbeite gibt die Datei an den Editor weiter")
        finally:
            # Beides zurückgeben: ohne das fuhr der englische Abschnitt mit der
            # ersetzten Rückfrage weiter und meldete drei falsche Abweichungen
            # (25.11.2026 — vom Prüfskript selbst gefunden).
            gui.App.oeffne_editor = echt
            app.frage_modus = echt_modus

    with abschnitt("Englisch — dieselben Schlüssel und Knöpfe"):
        de, en = set(gui.TEXTE["de"]), set(gui.TEXTE["en"])
        pruefe(de == en, "deutsche und englische Texte haben dieselben Schlüssel"
               + ("" if de == en else " — fehlt: %s" % sorted(de ^ en)))
        app.sprache = "en"
        app.t = gui.TEXTE["en"]
        wahl, gesehen = frage_fahren(app, False, "photo.png",
                                     ["Redact automatically", "Everything"])
        pruefe(wahl == "alles", "englischer Ablauf liefert alles (war: %r)" % (wahl,))
        pruefe(bool(gesehen) and gesehen[0][:2] == ["Redact automatically", "Mark it myself"],
               "englischer erster Schritt: Redact automatically / Mark it myself")
        pruefe(bool(gesehen) and len(gesehen) > 1 and gesehen[1][:2] == ["Addresses and names only",
                                                                        "Everything"],
               "englischer zweiter Schritt: Adressen / Everything")

    with abschnitt("Sprachen (fünf wie in der Mac-Fassung)"):
        from textschwaerzen.gui import TEXTE
        deutsch = set(TEXTE["de"])
        for sprache in ("en", "fr", "es", "zh"):
            fehlt = deutsch - set(TEXTE[sprache])
            zuviel = set(TEXTE[sprache]) - deutsch
            pruefe(not fehlt and not zuviel,
                   "%s: dieselben Texte wie deutsch (%d Schlüssel)"
                   % (sprache, len(TEXTE[sprache])))
        for sprache in ("en", "fr", "es", "zh"):
            for schluessel, text in TEXTE["de"].items():
                if "%s" in str(text):
                    pruefe("%s" in str(TEXTE[sprache].get(schluessel, "")),
                           "%s/%s hat den Platzhalter" % (sprache, schluessel))

    with abschnitt("Aufräumen"):
        app.wurzel.destroy()

    print()
    if fehler:
        print("%d Abweichung(en):" % len(fehler))
        for text in fehler:
            print("  · " + text)
        return 1
    print("alle Erwartungen erfüllt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
