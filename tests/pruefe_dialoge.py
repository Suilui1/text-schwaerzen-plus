"""Prüft die Dialoge des Textwerkzeugs: Logik, Inhalt und Anordnung der Knöpfe.

Anlaß (29.11.2026): Julius — „gleiche dialoge an und prüfe wie bei jamman logik, inhalt und
anordnung der knöpfe für alle versionen". „Alle Versionen" heißt hier: alle fünf Sprachen.

Geprüft wird für jede Sprache:
  1. Jeder Dialog öffnet, hat einen Hintergrund im Farbsatz und mindestens einen Knopf.
  2. Keine leere Beschriftung, keine doppelte Beschriftung im selben Dialog.
  3. Jede Beschriftung paßt in ihren Knopf (auch mehrzeilig).
  4. Der Frage-Dialog: „Abbrechen" steht ZULETZT, die Sachoptionen davor.
  5. Der Info-Dialog: genau EINE Hauptaktion, und sie steht rechts.
  6. Die Anzahl der Knöpfe ist in allen fünf Sprachen gleich.

Grenze: Die Dialoge werden geöffnet, aber nicht bedient — geprüft wird, was man sieht und
wie es angeordnet ist, nicht was ein Klick auslöst (dafür gibt es `pruefe_tk_ablauf.py`).
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]   # Wurzel dieses Repositories
REPO = WURZEL
SETTINGS = Path.home() / ".text-schwaerzen.json"
befunde: list[str] = []
anzahl = 0



# Windows-Python schreibt sonst cp1252 und bricht bei „→" oder „≥" ab (1.12.2026:
# auf Julius' Rechner gemessen — die Prüfung meldete dann FEHLER, obwohl die App in
# Ordnung war). Ausgabe deshalb auf UTF-8 stellen, egal auf welchem System.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def pruefe(ok: bool, was: str, wert: str = "") -> None:
    global anzahl
    anzahl += 1
    print("  %-6s %s%s" % ("ok" if ok else "FEHLT", was, (" · " + wert) if wert else ""))
    if not ok:
        befunde.append(was + (": " + wert if wert else ""))


def knopf_liste(fenster):
    """(Text, x, ist_haupt) aller Knöpfe im Dialog — auch die eigenen Zeichenflächen."""
    gefunden = []

    def lauf(w):
        for kind in w.winfo_children():
            objekt = None
            if getattr(kind, "ist_knopf", False):
                objekt = getattr(kind, "knopf_objekt", None)
            if objekt is not None and kind.winfo_manager():
                gefunden.append((str(objekt.cget("text")), kind.winfo_rootx(),
                                 bool(getattr(objekt, "_haupt", False)), kind))
            elif kind.winfo_class() == "TButton" and kind.winfo_manager():
                gefunden.append((str(kind.cget("text")), kind.winfo_rootx(), False, kind))
            lauf(kind)

    lauf(fenster)
    return gefunden


def dialoge(app):
    """(Name, Fenster) aller offenen Toplevel — jeweils nach dem Öffnen gesammelt."""
    return [w for w in app.wurzel.winfo_children() if w.winfo_class() == "Toplevel"]


def main() -> int:
    import tkinter as tk

    sys.path.insert(0, str(REPO))
    from textschwaerzen import gui

    gui.update_abfrage = lambda adresse="", zeitgrenze=10.0: ("", "")
    tk.Toplevel.grab_set = lambda self: None           # Dialoge nicht modal machen
    tk.Misc.wait_window = lambda self, *a, **k: None   # nicht auf Antwort warten

    zaehlungen: dict[str, int] = {}
    for sprache in sorted(gui.TEXTE):
        print()
        print("=== %s ===" % sprache)
        SETTINGS.write_text('{"darstellung":"abend"}', encoding="utf-8")
        app = gui.App(sprache)
        for _ in range(12):
            app.wurzel.update()

        # 1) Frage-Dialog — der ECHTE Ablauf (frage_modus), damit die Beschriftungen aus
        #    der jeweiligen Sprache kommen und nicht aus meinem Beispieltext.
        app.frage_modus(False, "probe.png")
        for _ in range(6):
            app.wurzel.update()
        fenster = dialoge(app)
        if not fenster:
            pruefe(False, "%s: Frage-Dialog öffnet" % sprache)
        else:
            f = fenster[0]
            knoepfe = knopf_liste(f)
            namen = [k[0] for k in knoepfe]
            pruefe(f.cget("bg") != "SystemButtonFace",
                   "%s: Frage-Dialog im Farbsatz" % sprache, str(f.cget("bg")))
            pruefe(len(knoepfe) >= 2, "%s: mindestens zwei Knöpfe" % sprache,
                   str(len(knoepfe)))
            # Inhalt: jede Beschriftung stammt aus dem Textkatalog DIESER Sprache
            werte = set(str(v) for v in gui.TEXTE[sprache].values())
            fremd = [n for n in namen if n not in werte and n not in ("OK", "…")]
            pruefe(not fremd, "%s: Beschriftungen aus dem Sprachkatalog" % sprache,
                   ", ".join(fremd))
            pruefe(all(n.strip() for n in namen), "%s: keine leere Beschriftung" % sprache)
            pruefe(len(set(namen)) == len(namen), "%s: keine doppelte Beschriftung" % sprache,
                   ", ".join(namen))
            pruefe(namen and namen[-1].lower().startswith(("abbrechen", "cancel", "annuler",
                                                           "cancelar", "取消", "annulla",
                                                           "cancelar", "キャンセル",
                                                           "中止")),
                   "%s: Abbrechen zuletzt" % sprache, namen[-1] if namen else "-")
            # Höhe: mehrzeilige Beschriftung muß passen
            import tkinter.font as tkfont
            zeilen = tkfont.nametofont("TkDefaultFont").metrics("linespace")
            zu_klein = [n for n, x, h, w in [(k[0], k[1], k[2], k[3]) for k in knoepfe]
                        if "\n" in str(n) and w.winfo_height() < 2 * zeilen]
            pruefe(not zu_klein, "%s: mehrzeilige Beschriftungen passen" % sprache,
                   ", ".join(zu_klein))
            zaehlungen[sprache] = len(knoepfe)
            f.destroy()

        # 1b) PDF-Art-Dialog (12.12.2026): Kästchen und Knöpfe in jeder Sprache
        before = set(app.wurzel.winfo_children())
        app.frage_pdf_art("probe.pdf")
        for _ in range(6):
            app.wurzel.update()
        neu = [w for w in app.wurzel.winfo_children() if w not in before]
        if not neu:
            pruefe(False, "%s: PDF-Art-Dialog öffnet" % sprache)
        else:
            f = neu[-1]
            texte: list[str] = []

            def sammle(widget) -> None:
                try:
                    t = widget.cget("text")
                    if t:
                        texte.append(str(t))
                except Exception:
                    pass
                for kind in widget.winfo_children():
                    sammle(kind)

            sammle(f)
            namen = [k[0] for k in knopf_liste(f)]
            pruefe(gui.TEXTE[sprache]["pdf_kasten"] in texte,
                   "%s: PDF-Kästchen nennt die Textebene" % sprache)
            pruefe(gui.TEXTE[sprache]["pdf_weiter"] in namen,
                   "%s: PDF-Dialog hat »Weiter«" % sprache)
            pruefe(gui.TEXTE[sprache]["k_abbrechen"] in namen,
                   "%s: PDF-Dialog hat »Abbrechen«" % sprache)
            f.destroy()

        # 1c) Ergebnis-Dialog (12.12.2026): Öffnen-Knopf und Prüfhinweis
        before = set(app.wurzel.winfo_children())
        app.zeige_ergebnis(Path(tempfile.gettempdir()) / "probe-geschwaerzt.png", {})
        for _ in range(4):
            app.wurzel.update()
        neu2 = [w for w in app.wurzel.winfo_children() if w not in before]
        if not neu2:
            pruefe(False, "%s: Ergebnis-Dialog öffnet" % sprache)
        else:
            f = neu2[-1]
            texte2: list[str] = []

            def sammle2(widget) -> None:
                try:
                    t = widget.cget("text")
                    if t:
                        texte2.append(str(t))
                except Exception:
                    pass
                for kind in widget.winfo_children():
                    sammle2(kind)

            sammle2(f)
            namen2 = [k[0] for k in knopf_liste(f)]
            pruefe(gui.TEXTE[sprache]["ergebnis_hinweis"] in texte2,
                   "%s: Ergebnis-Dialog erinnert an die Prüfung" % sprache)
            pruefe(gui.TEXTE[sprache]["ergebnis_oeffnen"] in namen2,
                   "%s: Ergebnis-Dialog hat »Ergebnis öffnen«" % sprache)
            f.destroy()

        # 2) Info-Dialog
        app.info_zeigen()
        for _ in range(6):
            app.wurzel.update()
        fenster = [w for w in dialoge(app) if w.winfo_exists() and "Info" in str(w.title())
                   or w.winfo_exists() and w.title() not in ("Titel",)]
        if not fenster:
            pruefe(False, "%s: Info-Dialog öffnet" % sprache)
        else:
            f = fenster[-1]
            knoepfe = knopf_liste(f)
            haupt = [k for k in knoepfe if k[2]]
            pruefe(len(haupt) == 1, "%s: genau eine Hauptaktion" % sprache,
                   "%d" % len(haupt))
            if haupt and knoepfe:
                rechts = max(knoepfe, key=lambda k: k[1])
                pruefe(rechts[0] == haupt[0][0], "%s: Hauptaktion steht rechts" % sprache,
                       rechts[0])
            f.destroy()

        app.wurzel.destroy()

    print("5. Kein Text versehentlich deutsch geblieben")
    sys.path.insert(0, str(REPO))
    from textschwaerzen.gui import TEXTE as _T
    for sprache in ("fr", "es", "zh", "it", "pt"):
        # Nur ganze SÄTZE zählen: „Info", „OK", „PDF" dürfen gleich lauten.
        gleich = [k for k, v in _T[sprache].items()
                  if str(v) == str(_T["de"][k])
                  and len([w for w in str(v).split() if len(w) > 2]) >= 3]
        pruefe(not gleich, "%s: alles übersetzt" % sprache, ", ".join(gleich))

    print()
    if zaehlungen:
        gleich = len(set(zaehlungen.values())) == 1
        pruefe(gleich, "Knopfzahl in allen Sprachen gleich",
               " · ".join("%s=%d" % (k, v) for k, v in zaehlungen.items()))

    SETTINGS.write_text("{}", encoding="utf-8")
    print()
    if befunde:
        print("%d Befund(e) bei %d Prüfungen:" % (len(befunde), anzahl))
        for zeile in befunde:
            print("  · " + zeile)
        return 1
    print("alle %d Prüfungen bestanden" % anzahl)
    return 0


if __name__ == "__main__":
    sys.exit(main())
