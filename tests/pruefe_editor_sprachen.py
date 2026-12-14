"""Der Markier-Editor spricht die Sprache der App (14.12.2026).

Anlaß (Julius): »zuletzt bearbeitet öffnet die app aber immer im deutsch egal welche
sprache«. Geprüft werden Titel, Werkzeugknöpfe, Beschriftungen und Auswahlwerte in
allen acht Sprachen.
"""
from __future__ import annotations

import sys
import tempfile
import tkinter as tk
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image

from textschwaerzen import editor, gestaltung as g
from textschwaerzen.editor import WAHL_FARBEN
from textschwaerzen.editor_texte import TEXTE
from textschwaerzen.markieren import PFEIL_STILE, STILE

FEHLER: list[str] = []


def pruefe(ok: bool, text: str) -> None:
    if ok:
        print("  ok    " + text)
    else:
        print("  FEHL  " + text)
        FEHLER.append(text)


def main() -> int:
    # Der Editor wartet am Ende seines Aufbaus auf sein Schließen; für die Prüfung
    # wird dieses Warten ausgeschaltet.
    tk.Misc.wait_window = lambda self, window=None: None  # type: ignore[method-assign]
    g.farbsatz_setzen("tag")
    de = TEXTE["de"]
    pruefe(all(set(v) == set(de) for v in TEXTE.values()),
           "alle acht Tabellen haben dieselben Schlüssel")
    for code in TEXTE:
        with tempfile.TemporaryDirectory() as ordner:
            pfad = Path(ordner) / "probe.png"
            Image.new("RGB", (400, 300), "white").save(pfad)
            ed = editor.Editor(pfad, code)
            ed.fenster.update_idletasks()
            pruefe(ed.fenster.title().startswith(ed.t["ed_titel"]),
                   "%s: Fenstertitel" % code)
            pruefe(ed.werkzeug_knoepfe["kasten"]._text == ed.t["art_kasten"],
                   "%s: Werkzeug Schwärzen" % code)
            pruefe(ed.feld_stil._anzeige[STILE["weich"]] == ed.t["stil_weich"],
                   "%s: Verwisch-Stil" % code)
            pruefe(ed.feld_pfeil._anzeige[PFEIL_STILE["rechts"]] == ed.t["pfeil_rechts"],
                   "%s: Pfeil-Stil" % code)
            pruefe(ed.feld_farbe._anzeige["wie Werkzeug"] == ed.t["farbe_wie"],
                   "%s: Farbe wie Werkzeug" % code)
            pruefe(ed.feld_farbe._anzeige["Schwarz"] == ed.t["farbe_schwarz"],
                   "%s: Farbe Schwarz" % code)
            ed.fenster.destroy()
    print("")
    if FEHLER:
        print("%d Befund(e)" % len(FEHLER))
        return 1
    print("Alles in Ordnung.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
