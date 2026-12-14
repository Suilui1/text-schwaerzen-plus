"""Der Klick in »Zuletzt bearbeitet« muß IM PROGRAMM öffnen (14.12.2026).

Anlaß (Julius): »wenn ich auf zuletzt bearbeitet ein dokument klicke geht ein anderes
program auf«. Geprüft wird die Bindung selbst — ein echtes Klick-Ereignis auf die Zeile.
"""
from __future__ import annotations

import sys
import tempfile
import tkinter as tk
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from textschwaerzen import gui


def main() -> int:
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
    if gerufen == [datei]:
        print("  ok    Klick öffnet im Programm (in_app_oeffnen)")
        print("Alles in Ordnung.")
        return 0
    print("  FEHL  Klick öffnet nicht im Programm: %r" % gerufen)
    return 1


if __name__ == "__main__":
    sys.exit(main())
