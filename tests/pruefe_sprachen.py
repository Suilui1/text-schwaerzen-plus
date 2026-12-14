"""Prüft den Sprachwechsel in allen acht Sprachen — automatisch (14.12.2026).

Anlaß: Julius — »ich will nicht knöpfe drücken und immer den selben fehler sehen,
prüfe alle funktionen automatisch«. Der Wechsel wird hier für jede Ausgangs- und
Zielsprache wirklich ausgeführt (dieselbe Methode wie die Sprachwahl im Fenster)
und danach geprüft: Sprache, Text, Fenster und Knopfbreiten.
"""
from __future__ import annotations

import sys
import tkinter.font as tkfont
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from textschwaerzen import gestaltung as g
from textschwaerzen import gui

FEHLER: list[str] = []


def pruefe(bedingung: bool, text: str) -> None:
    """Vermerkt einen Befund."""
    if bedingung:
        print("  ok    " + text)
    else:
        print("  FEHL  " + text)
        FEHLER.append(text)


def knopfbreiten(app) -> list[str]:
    """Knöpfe, deren Beschriftung nicht in die Breite paßt."""
    schrift = tkfont.Font(font=g.schrift(11))
    eng: list[str] = []

    def lauf(widget) -> None:
        for kind in widget.winfo_children():
            objekt = getattr(kind, "knopf_objekt", None)
            if objekt is not None:
                text = str(getattr(objekt, "_text", ""))
                masse = max((schrift.measure(z) for z in text.split("\n")), default=0)
                if masse > objekt._breite - 16:
                    eng.append("%r (%d/%d)" % (text, masse, objekt._breite))
            lauf(kind)

    lauf(app.wurzel)
    return eng


def main() -> int:
    print("Sprachwechsel-Prüfung — alle acht Sprachen, alle Richtungen")
    for start in gui.SPRACHNAMEN:
        app = gui.App(start)
        app.wurzel.update()
        for ziel in gui.SPRACHNAMEN:
            app.sprache_wechseln(gui.SPRACHNAMEN[ziel])
            app.wurzel.update()
            pruefe(app.sprache == ziel,
                   "%s → %s: Sprache gesetzt" % (start, ziel))
            pruefe(app.t.get("start_frage") == gui.TEXTE[ziel]["start_frage"],
                   "%s → %s: Startfrage in der Zielsprache" % (start, ziel))
            eng = knopfbreiten(app)
            pruefe(not eng, "%s → %s: Knöpfe passen (%s)"
                   % (start, ziel, ", ".join(eng) if eng else "keine eng"))
        app.wurzel.destroy()
    print("")
    if FEHLER:
        print("%d Befund(e):" % len(FEHLER))
        for zeile in FEHLER[:10]:
            print("  · " + zeile)
        return 1
    print("Alles in Ordnung.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
