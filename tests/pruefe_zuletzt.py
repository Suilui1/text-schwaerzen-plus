"""Der Klick in »Zuletzt bearbeitet« muß IM PROGRAMM öffnen (14.12.2026).

Anlaß (Julius): »wenn ich auf zuletzt bearbeitet ein dokument klicke geht ein anderes
program auf«. Geprüft wird die Bindung selbst — ein echtes Klick-Ereignis auf die Zeile.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import tkinter as tk
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from textschwaerzen import gui


def pruefe_lange_namen() -> list[str]:
    """Der Startfenster-Name muß vollständig sichtbar sein (15.12.2026).

    Die Liste kürzte bei 34 Zeichen mit »…«; wurde das Feld schmaler, schnitt Tk den
    mittig gesetzten Namen an beiden Seiten ab. Geprüft wird die Wirkung: der volle
    Name muss als Text im Fenster stehen, das Label muss eine Umbruchbreite haben und
    darf von seiner Zuteilung nicht beschnitten werden.
    """
    befunde: list[str] = []
    with tempfile.TemporaryDirectory() as ordner:
        basis = Path(ordner)
        name = "Beispiel-Rechnung-2026-0815-Dezember-Endfassung.pdf"
        datei = basis / name
        datei.write_text("Inhalt", encoding="utf-8")
        # Ein älteres Datum ergibt „TT.MM. HH:MM“ — länger als „HH:MM“ und der
        # schwierigere Fall für die Datumsbreite.
        os.utime(datei, (1_700_000_000, 1_700_000_000))
        letzte = basis / ".config" / "text-schwaerzen" / "letzte.json"
        letzte.parent.mkdir(parents=True, exist_ok=True)
        letzte.write_text(json.dumps([str(datei)], ensure_ascii=False), encoding="utf-8")
        alt_home, alt_profil = os.environ.get("HOME"), os.environ.get("USERPROFILE")
        os.environ["HOME"] = os.environ["USERPROFILE"] = ordner
        app = None
        try:
            app = gui.App("de")
            app.wurzel.update()
            gefunden: list[tk.Label] = []

            def suche(widget) -> None:
                for kind in widget.winfo_children():
                    if isinstance(kind, tk.Label):
                        try:
                            if kind.cget("text") == name:
                                gefunden.append(kind)
                        except Exception:
                            pass
                    suche(kind)

            suche(app.wurzel)
            if not gefunden:
                befunde.append("Dateiname steht nicht vollständig in der Liste")
            else:
                label = gefunden[0]
                if int(label.cget("wraplength")) <= 0:
                    befunde.append("langer Name hat keine Umbruchbreite")
                if label.winfo_width() < label.winfo_reqwidth():
                    befunde.append("Name wird abgeschnitten (Breite %d, benötigt %d)"
                                    % (label.winfo_width(), label.winfo_reqwidth()))
                zeile = label.master
                andere = [k for k in zeile.winfo_children() if k is not label]
                if andere and label.winfo_x() + label.winfo_width() > andere[0].winfo_x():
                    befunde.append("Name und Datum überlappen")
                if andere:
                    datum = andere[0]
                    if datum.winfo_width() < datum.winfo_reqwidth():
                        befunde.append("Datum wird abgeschnitten (Breite %d, benötigt %d)"
                                       % (datum.winfo_width(), datum.winfo_reqwidth()))
        finally:
            if app is not None:
                app.wurzel.destroy()
            for schluessel, wert in (("HOME", alt_home), ("USERPROFILE", alt_profil)):
                if wert is None:
                    os.environ.pop(schluessel, None)
                else:
                    os.environ[schluessel] = wert
    return befunde


def _label_texte(widget) -> list[str]:
    gefunden: list[str] = []
    for kind in widget.winfo_children():
        if isinstance(kind, tk.Label):
            try:
                gefunden.append(str(kind.cget("text")))
            except Exception:
                pass
        gefunden += _label_texte(kind)
    return gefunden


def pruefe_auffrischung() -> list[str]:
    """Nach dem Speichern muß die Liste im laufenden Fenster neu gezeichnet werden."""
    import datetime
    import time

    befunde: list[str] = []
    with tempfile.TemporaryDirectory() as ordner:
        basis = Path(ordner)
        alt = basis / "alt.png"
        neu = basis / "neu.png"
        quelle = basis / "quelle.png"
        for p in (alt, neu, quelle):
            p.write_bytes(b"x")
        os.utime(alt, (1_600_000_000, 1_600_000_000))
        letzte = basis / ".config" / "text-schwaerzen" / "letzte.json"
        letzte.parent.mkdir(parents=True, exist_ok=True)
        letzte.write_text(json.dumps([str(alt)], ensure_ascii=False), encoding="utf-8")
        alt_home, alt_profil = os.environ.get("HOME"), os.environ.get("USERPROFILE")
        os.environ["HOME"] = os.environ["USERPROFILE"] = ordner
        app = None
        try:
            app = gui.App("de")
            app.wurzel.update()
            vorher = _label_texte(app.wurzel)
            if "neu.png" in vorher:
                befunde.append("neu.png stand schon vor dem Speichern in der Liste")
            if "alt.png" not in vorher:
                befunde.append("alt.png fehlt vor dem Speichern")

            app.merke_datei(neu)
            app.wurzel.update()
            nachher = _label_texte(app.wurzel)
            if "neu.png" not in nachher:
                befunde.append("neu.png erscheint nach merke_datei nicht in der Liste")
            if nachher.count("alt.png") != 1 or nachher.count("neu.png") != 1:
                befunde.append("Die aktualisierte Liste hat doppelte Einträge")

            # Eine geänderte Dateizeit muß nach dem Auffrischen sofort neu erscheinen.
            zeit = time.time()
            os.utime(alt, (zeit, zeit))
            app.merke_datei(alt)
            app.wurzel.update()
            jetzt = datetime.datetime.fromtimestamp(zeit).strftime("%H:%M")
            if jetzt not in _label_texte(app.wurzel):
                befunde.append("Die neue Uhrzeit von alt.png (%s) steht nicht in der Liste" % jetzt)

            # Und der Editor muß nach erfolgreichem Speichern den Callback rufen.
            from PIL import Image

            from textschwaerzen import editor as ed

            Image.new("RGB", (200, 120), "white").save(quelle)
            gerufen: list[Path] = []
            orig_wait = tk.Toplevel.wait_window
            orig_dialog = ed.filedialog.asksaveasfilename
            orig_info = ed.messagebox.showinfo
            ziel = basis / "gespeichert.png"
            try:
                tk.Toplevel.wait_window = lambda self, *a, **k: None
                ed.filedialog.asksaveasfilename = lambda *a, **k: str(ziel)
                ed.messagebox.showinfo = lambda *a, **k: None
                e = ed.Editor(quelle, "de", bei_gespeichert=lambda p: gerufen.append(Path(p)))
                e.speichern()
                if gerufen != [ziel] or not ziel.exists():
                    befunde.append("Editor.speichern meldet die gespeicherte Datei nicht")
                e.fenster.destroy()
            finally:
                tk.Toplevel.wait_window = orig_wait
                ed.filedialog.asksaveasfilename = orig_dialog
                ed.messagebox.showinfo = orig_info
        finally:
            if app is not None:
                app.wurzel.destroy()
            for schluessel, wert in (("HOME", alt_home), ("USERPROFILE", alt_profil)):
                if wert is None:
                    os.environ.pop(schluessel, None)
                else:
                    os.environ[schluessel] = wert
    return befunde


def main() -> int:
    befunde: list[str] = []
    app = gui.App("de")
    app.wurzel.update()
    gerufen: list[Path] = []
    app.in_app_oeffnen = lambda p: gerufen.append(Path(p))  # type: ignore[method-assign]
    with tempfile.TemporaryDirectory() as ordner:
        datei = Path(ordner) / "probe-geschwaerzt.pdf"
        datei.write_bytes(b"%PDF-1.4")
        eltern = tk.Frame(app.wurzel)
        eltern.pack()
        app._zuletzt_eintrag(eltern, datei)
        app.wurzel.update()
        zeile = eltern.winfo_children()[0]
        zeile.winfo_children()[0].event_generate("<Button-1>", x=5, y=5)
        app.wurzel.update()
    app.wurzel.destroy()
    if gerufen != [datei]:
        befunde.append("Klick öffnet nicht im Programm: %r" % gerufen)
    else:
        print("  ok    Klick öffnet im Programm (in_app_oeffnen)")
    for befund in pruefe_lange_namen():
        befunde.append(befund)
        print("  FEHL  " + befund)
    for befund in pruefe_auffrischung():
        befunde.append(befund)
        print("  FEHL  " + befund)
    if befunde:
        return 1
    print("  ok    Lange Dateinamen bleiben vollständig sichtbar")
    print("  ok    Zuletzt-Liste wird nach dem Speichern im laufenden Fenster neu gezeichnet")
    print("Alles in Ordnung.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
