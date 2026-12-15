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
    if befunde:
        return 1
    print("  ok    Lange Dateinamen bleiben vollständig sichtbar")
    print("Alles in Ordnung.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
