#!/usr/bin/env python3
"""Drückt JEDEN Knopf der Rechner-Fassung und meldet Ausnahmen.

Anlaß 1.12.2026 (Julius): »mir fallen schon beim ersten test auf android
markierungs fehler auf, deswegen teste du alle versionen mit allen … tools auf fehler«.

Der Fehler, der das ausgelöst hat, war von dieser Art: »Finden« rief eine Methode, die
es nicht gab (`RundesFeld.get`) — im Fenster ohne Konsole blieb die Ausnahme unsichtbar,
der Knopf tat einfach nichts. Eine Stichprobe findet so etwas nicht, ein Durchlauf über
alle Knöpfe schon.

Geprüft wird:
  · Startfenster: jeder Knopf einzeln drücken (Datei-Dialoge und Meldungen ersetzt)
  · Editor: jedes Werkzeug, jedes Auswahlfeld, Speichern/Schließen
  · Jede Ausnahme wird mit Knopf, Fenster und Klasse gemeldet.
"""
from __future__ import annotations

import sys
import tempfile
import tkinter as tk
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image

import textschwaerzen.gui as gui
from textschwaerzen import gestaltung as g



# Windows-Python schreibt sonst cp1252 und bricht bei „→" oder „≥" ab (1.12.2026:
# auf Julius' Rechner gemessen — die Prüfung meldete dann FEHLER, obwohl die App in
# Ordnung war). Ausgabe deshalb auf UTF-8 stellen, egal auf welchem System.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def knopf_text(widget) -> str:
    try:
        return str(widget.cget("text"))
    except Exception:
        return getattr(widget, "_text", "") or ""


def sammle_knopfe(widget, tiefe: int = 0):
    """Alle RunderKnopf-Objekte unterhalb von widget."""
    if tiefe > 12:
        return
    if isinstance(widget, g.RunderKnopf):
        yield widget
    for kind in widget.winfo_children():
        yield from sammle_knopfe(kind, tiefe + 1)


def klicke(knopf) -> None:
    """Drückt einen RunderKnopf wie mit der Maus (14.12.2026: »mit klicks«)."""
    c = knopf.leinwand
    x, y = knopf._breite // 2, knopf._hoehe // 2
    c.event_generate("<Button-1>", x=x, y=y)
    c.event_generate("<ButtonRelease-1>", x=x, y=y)


def dialoge_ueber_einstiege(app, probe, protokoll: list[str]) -> int:
    """Öffnet JEDEN Dialog über seinen Einstieg und drückt jeden Knopf darin.

    Der reine Knopf-Durchlauf findet keine Dialoge, weil die Einstiege Dateidialoge und
    Rückfragen benutzen (beides stillgelegt). Deshalb werden die Dialoge hier über ihre
    Methoden geöffnet — das ist die vollständige Liste aus gui.py.
    """
    zaehler = 0
    fenster_basis = app.wurzel

    einstiege = [
        ("Info", lambda: app.info_zeigen()),
        ("Frage Knöpfe", lambda: app.frage_knopf("Probe", [("a", "A"), ("b", "B")], "probe.png")),
        ("Vorgehen (Bild)", lambda: app.frage_modus(False, "probe.png")),
        ("Vorgehen (PDF)", lambda: app.frage_modus(True, "probe.pdf")),
        ("Textdatei", lambda: app.frage_modus_text(str(probe))),
        ("Text ansehen", lambda: app.text_ansehen(str(probe))),
    ]
    for name, oeffnen in einstiege:
        vorher = set(fenster_basis.winfo_children())
        try:
            oeffnen()
        except Exception as fehler:
            protokoll.append("Dialog %r ließ sich nicht öffnen: %s: %s"
                             % (name, fehler.__class__.__name__, fehler))
            continue
        try:
            app.wurzel.update()
        except Exception:
            pass
        neue = [k for k in fenster_basis.winfo_children() if k not in vorher]
        if not neue:
            protokoll.append("Dialog %r hat sich nicht geöffnet" % name)
            continue
        for dialog in neue:
            zaehler += 1
            for inner in list(sammle_knopfe(dialog)):
                try:
                    klicke(inner)
                    app.wurzel.update()
                except Exception as fehler:
                    protokoll.append("Dialog %r · Knopf %r → %s: %s"
                                     % (name, knopf_text(inner),
                                        fehler.__class__.__name__, fehler))
                    break
            try:
                dialog.destroy()
            except Exception:
                pass
    return zaehler


def dialoge_druecken(app, protokoll: list[str], fenster=None) -> int:
    """Öffnet über jeden Knopf einen Dialog, drückt dessen Knöpfe, schließt ihn."""
    zaehler = 0
    basis = fenster if fenster is not None else app.wurzel
    for knopf in list(sammle_knopfe(basis)):
        vorher = set(basis.winfo_children())
        try:
            klicke(knopf)
        except Exception as fehler:
            protokoll.append("Dialog-Öffner %r → %s: %s"
                             % (knopf_text(knopf), fehler.__class__.__name__, fehler))
            continue
        try:
            app.wurzel.update()
        except Exception:
            pass
        neu = [k for k in basis.winfo_children() if k not in vorher]
        for dialog in neu:
            zaehler += 1
            for inner in list(sammle_knopfe(dialog)):
                try:
                    klicke(inner)
                except Exception as fehler:
                    protokoll.append("Dialog %r · Knopf %r → %s: %s"
                                     % (getattr(dialog, "title", lambda: "?")(),
                                        knopf_text(inner), fehler.__class__.__name__, fehler))
                    break
            try:
                dialog.destroy()
            except Exception:
                pass
        try:
            app.wurzel.update()
        except Exception:
            pass
    return zaehler


def fuellen(widget, tiefe: int = 0) -> None:
    """Schreibt »Probe« in jedes Textfeld (RundesFeld und Entry)."""
    if tiefe > 12:
        return
    if isinstance(widget, g.RundesFeld):
        try:
            widget.setze("Probe")
        except Exception:
            pass
    if widget.winfo_class() == "Entry":
        try:
            widget.delete(0, "end")
            widget.insert(0, "Probe")
        except Exception:
            pass
    for kind in widget.winfo_children():
        fuellen(kind, tiefe + 1)


def druecke(knopf, protokoll: list[str], wo: str) -> None:
    text = knopf_text(knopf)
    try:
        klicke(knopf)
    except Exception as fehler:
        protokoll.append("%s · Knopf %r → %s: %s"
                         % (wo, text, fehler.__class__.__name__, fehler))


def main() -> int:
    sprache = sys.argv[1] if len(sys.argv) > 1 else "de"
    protokoll: list[str] = []
    with tempfile.TemporaryDirectory() as ordner:
        bild = Path(ordner) / "probe.png"
        Image.new("RGB", (600, 400), "white").save(bild)

        # Meldungen und Dateidialoge stilllegen: sie warten sonst auf einen Menschen.
        gui.messagebox.showinfo = lambda *a, **k: None
        gui.messagebox.showwarning = lambda *a, **k: None
        gui.messagebox.showerror = lambda *a, **k: None
        gui.messagebox.askyesno = lambda *a, **k: True
        gui.filedialog.askopenfilename = lambda *a, **k: str(bild)
        gui.filedialog.asksaveasfilename = lambda *a, **k: ""
        gui.filedialog.askdirectory = lambda *a, **k: ""

        app = gui.App(sprache)
        app.wurzel.update()
        # Textfelder VOR dem Drücken füllen: sonst kehren Knöpfe wie »Finden« früh zurück
        # («kein Begriff») und der Fehler vom 30.11.2026 (RundesFeld ohne get) bliebe
        # unentdeckt. Genau das war die Lücke.
        fuellen(app.wurzel)
        erlaubt = set(gui.TEXTE[sprache].values())
        for knopf in list(sammle_knopfe(app.wurzel)):
            if knopf_text(knopf) not in erlaubt:
                protokoll.append("Startfenster · Knopf %r ist nicht in %s übersetzt"
                                 % (knopf_text(knopf), sprache))
            druecke(knopf, protokoll, "Startfenster")
            app.wurzel.update()

        # Editor mit allen Werkzeugen
        from textschwaerzen import editor as ed
        ed.messagebox.showinfo = lambda *a, **k: None
        ed.messagebox.showerror = lambda *a, **k: None
        ed.messagebox.askyesno = lambda *a, **k: True
        echt = tk.Toplevel.wait_window
        tk.Toplevel.wait_window = lambda self, *a, **k: None   # type: ignore[assignment]
        try:
            e = ed.Editor(bild, sprache)
            e.fenster.update()
            fuellen(e.fenster)
            for knopf in list(sammle_knopfe(e.fenster)):
                druecke(knopf, protokoll, "Editor")
                e.fenster.update()
            # Auswahlfelder durchschalten: jeder Eintrag muß angenommen werden.
            # Die Felder hängen an StringVar bzw. an RundeAuswahl — beide Wege abdecken.
            felder = [wert for wert in vars(e).values()
                      if isinstance(wert, (tk.StringVar, g.RundeAuswahl))]
            for feld in felder:
                try:
                    werte = list(feld.cget("values")) if hasattr(feld, "cget") else []
                except Exception:
                    werte = []
                if not werte:
                    continue
                for wert in werte:
                    try:
                        # RundeAuswahl hängt an einer StringVar; dort wird gesetzt.
                        if hasattr(feld, "variable"):
                            feld.variable.set(wert)
                        else:
                            feld.set(wert)
                        e.fenster.update()
                    except Exception as fehler:
                        protokoll.append("Editor · Feld %s=%r → %s: %s"
                                         % (type(feld).__name__, wert,
                                            fehler.__class__.__name__, fehler))
            e.fenster.destroy()
        finally:
            tk.Toplevel.wait_window = echt                          # type: ignore[assignment]
        app.wurzel.destroy()

    # ---------------------------------------------------------------- Dialoge
    # Jeder Dialog wird geöffnet, jeder Knopf darin gedrückt und der Dialog wieder
    # geschlossen. Anlaß 1.12.2026 (Julius): »jeder Knopf und jeder Dialog«.
    with tempfile.TemporaryDirectory() as ordner2:
        probe = Path(ordner2) / "dialog.png"
        Image.new("RGB", (600, 400), "white").save(probe)

        app = gui.App(sprache)
        app.wurzel.update()
        fuellen(app.wurzel)
        # WARTEN STILLLEGEN (1.12.2026): frage_knopf/_dialog rufen wait_window auf der
        # WURZEL auf (tk.Misc), nicht nur auf Toplevel. Ohne diesen Riegel blockierte der
        # erste Dialog den ganzen Durchlauf — der Test lief 120 s und endete ohne Ausgabe.
        echtes_misc_warten = tk.Misc.wait_window
        tk.Misc.wait_window = lambda self, *a, **k: None        # type: ignore[assignment]
        try:
            anzahl = dialoge_ueber_einstiege(app, probe, protokoll)
        finally:
            tk.Misc.wait_window = echtes_misc_warten             # type: ignore[assignment]
        app.wurzel.destroy()

        from textschwaerzen import editor as ed
        ed.messagebox.showinfo = lambda *a, **k: None
        echtes_warten = tk.Toplevel.wait_window
        tk.Toplevel.wait_window = lambda self, *a, **k: None   # type: ignore[assignment]
        echtes_misc = tk.Misc.wait_window
        tk.Misc.wait_window = lambda self, *a, **k: None        # type: ignore[assignment]
        try:
            e = ed.Editor(probe, sprache)
            e.fenster.update()
            fuellen(e.fenster)
            anzahl += dialoge_druecken(e, protokoll, fenster=e.fenster)
            # Schließen-Rückfrage (eigener Dialog seit 30.11.2026)
            antwort = e._frage_schliessen(3)
            print("  Editor: Schließen-Dialog beantwortet:", antwort)
            e.fenster.destroy()
        finally:
            tk.Toplevel.wait_window = echtes_warten                # type: ignore[assignment]
            tk.Misc.wait_window = echtes_misc                      # type: ignore[assignment]

        print("  geprüft: %d Dialoge" % anzahl)

    if protokoll:
        for zeile in protokoll:
            print("  FEHLER:", zeile)
        return 1
    print("  ok    alle Knöpfe und Dialoge ohne Ausnahme gedrückt (%s)" % sprache)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
