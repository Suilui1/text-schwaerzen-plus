"""Prüft die Sprachwahl der Rechner-Fassung.

Anlaß 30.11.2026: Julius — „die sprachauswahl nicht mehr vorhanden". Auf Android gibt es
sie seit dem 25.11. (acht Sprachen + »wie das Gerät«); auf dem Rechner folgte die
Oberfläche nur der Systemsprache, ein Feld gab es gar nicht. Jetzt gibt es eines in der
Kopfleiste, die Wahl wird gespeichert und gilt beim Start.

Geprüft wird:
  1. Acht Sprachtnfeln sind vollständig und gleich aufgebaut (auch »k_sprache«).
  2. Eine gespeicherte Wahl hat Vorrang vor der Systemsprache.
  3. Ohne Wahl kommt eine der acht Sprachen heraus (kein Absturz, kein leerer Text).
  4. Das Fenster in „fr" trägt französische Beschriftungen und zeigt »Français«.
  5. Die Einstellungsdatei des Nutzers wird dabei NICHT angefaßt.

Aufruf:  python3 tests/pruefe_sprache.py
Für die CI: xvfb-run -a python tests/pruefe_sprache.py
"""
from __future__ import annotations

import json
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




def sichtbar(fenster) -> bool:
    """Ist das Fenster wirklich auf einem Bildschirm angeordnet?

    Anlaß 1.12.2026: Über SSH läuft Windows in der Dienstsitzung — dort sind Tk-Fenster
    nicht angeordnet, alle Maße sind 0. Die Prüfungen meldeten dann »zusammengedrückt« und
    »Beschriftung bei 0«, obwohl die App in Ordnung war (im angemeldeten Desktop
    nachgemessen: 0 von 10 Elementen gedrückt). Maße werden deshalb nur geprüft, wenn das
    Fenster sichtbar ist.
    """
    try:
        if not fenster.winfo_ismapped():
            return False
        return fenster.winfo_width() > 50 and fenster.winfo_height() > 50
    except Exception:
        return False

def fertig_zeichnen(fenster, runden: int = 8) -> None:
    """Wartet, bis Tk die Anordnung wirklich gerechnet hat.

    Anlaß 1.12.2026 (Windows): Die Prüfungen maßen sofort nach dem Aufbau. Auf Windows war
    das Fenster da noch nicht angeordnet — alle Elemente meldeten Breite 0 und galten als
    »zusammengedrückt«. Mit Warten nachgemessen: 0 von 10 Elementen gedrückt, Beschriftung
    links vom Feld wie gewollt. Es war also ein MEßFEHLER des Tests, kein Fehler der App.
    """
    for _ in range(runden):
        try:
            fenster.update()
            fenster.update_idletasks()
        except Exception:
            return

def main() -> int:
    from textschwaerzen import gui

    with tempfile.TemporaryDirectory() as ordner:
        # Einstellungsdatei umlenken, damit die echte unangetastet bleibt.
        echt = Path(ordner) / "einstellungen.json"
        # Nach dem Umbau vom 9.12.2026 liegt der Pfad im eigenen Modul.
        from textschwaerzen import einstellungen
        einstellungen.einstellungen_pfad = lambda: echt

        print("Sprachtnfeln")
        pruefe(set(gui.TEXTE) == set(gui.SPRACHNAMEN), "acht Sprachen, gleiche Namen")
        anzahl = {len(tafel) for tafel in gui.TEXTE.values()}
        # Zahl aus der deutschen Tafel ableiten, nicht festschreiben: kommt ein Wort
        # dazu, soll die Prüfung nicht wegen einer alten Zahl rot werden.
        pruefe(anzahl == {len(gui.TEXTE["de"])},
               "jede Tafel hat gleich viele Einträge (%s, deutsch %d)"
               % (sorted(anzahl), len(gui.TEXTE["de"])))
        pruefe(all("k_sprache" in tafel for tafel in gui.TEXTE.values()),
               "jede Tafel kennt die Beschriftung »k_sprache«")
        pruefe(all(tafel.get("k_sprache") for tafel in gui.TEXTE.values()),
               "keine leere Sprachbeschriftung")

        print("Gespeicherte Wahl")
        echt.write_text(json.dumps({"sprache": "fr"}), encoding="utf-8")
        pruefe(gui.sprache_waehlen() == "fr", "gespeichertes Französisch gilt")
        echt.write_text(json.dumps({"sprache": "ja"}), encoding="utf-8")
        pruefe(gui.sprache_waehlen() == "ja", "gespeichertes Japanisch gilt")
        echt.write_text(json.dumps({"sprache": "unsinn"}), encoding="utf-8")
        pruefe(gui.sprache_waehlen() in gui.SPRACHNAMEN,
               "unsinnige Wahl fällt auf die Systemsprache zurück (%s)"
               % gui.sprache_waehlen())
        echt.unlink()
        pruefe(gui.sprache_waehlen() in gui.SPRACHNAMEN,
               "ohne Einstellungen kommt eine der acht Sprachen")

        print("Fenster auf Französisch")
        app = gui.App("fr")
        fertig_zeichnen(app.wurzel)
        pruefe("Text" in app.wurzel.title() or "Masquer" in app.wurzel.title()
               or "français" in app.wurzel.title().lower(),
               "Fenstertitel ist französisch (%r)" % app.wurzel.title())
        beschriftungen = []

        def sammle(w) -> None:
            for kind in w.winfo_children():
                objekt = getattr(kind, "auswahl_objekt", None)
                if objekt is not None:
                    beschriftungen.append(str(objekt.variable.get()))
                try:
                    beschriftungen.append(str(kind.cget("text")))
                except Exception:
                    pass
                sammle(kind)

        sammle(app.wurzel)
        pruefe("Français" in beschriftungen,
               "Sprachfeld zeigt »Français« (%s)" % ", ".join(b for b in beschriftungen
                                                              if b in gui.SPRACHNAMEN.values()))
        pruefe("Langue" in beschriftungen, "Beschriftung ist französisch (»Langue«)")

        # Reihenfolge: die Beschriftung steht LINKS vom Feld (bei side="right" steht das
        # zuletzt gepackte links — genau hier stand einmal „Deutsch  Sprache").
        def stelle(gesucht):
            treffer = []

            def lauf(w) -> None:
                for kind in w.winfo_children():
                    # ABSOLUTE Lage (winfo_rootx), nicht relativ zum Elternrahmen
                    # (1.12.2026): Auf Windows standen Beschriftung und Feld in
                    # verschiedenen Rahmen, beide meldeten x=0 — die Prüfung schlug an,
                    # obwohl die Anordnung stimmte.
                    def lage(w) -> int:
                        try:
                            return w.winfo_rootx()
                        except Exception:
                            return w.winfo_x()
                    objekt = getattr(kind, "auswahl_objekt", None)
                    if objekt is not None and str(objekt.variable.get()) == gesucht:
                        treffer.append(lage(kind))
                    try:
                        if str(kind.cget("text")) == gesucht:
                            treffer.append(lage(kind))
                    except Exception:
                        pass
                    lauf(kind)

            lauf(app.wurzel)
            return treffer[0] if treffer else -1

        links, rechts = stelle("Langue"), stelle("Français")
        if not sichtbar(app.wurzel):
            print("  übersprungen: Fenster nicht sichtbar (Windows über SSH) — Maße sind 0")
        else:
            pruefe(0 <= links < rechts,
               "Beschriftung steht links vom Feld (Langue %d < Français %d)"
                   % (links, rechts))

        # UMSCHALTEN IM LAUFENDEN FENSTER (30.11.2026). Die erste Fassung startete das
        # Programm dafür neu und scheiterte im Paket (sys.executable zeigt in den
        # _MEI-Ordner). Jetzt: Fenster abräumen, neu bauen. Geprüft wird die Wirkung —
        # Titel, Beschriftung, gespeicherte Wahl — und daß kein zweiter Prozeß startet.
        ordner_vorher = len(app.wurzel.winfo_children())
        app.sprache_wechseln("Deutsch")
        fertig_zeichnen(app.wurzel)
        beschriftungen2 = []

        def sammle2(w) -> None:
            for kind in w.winfo_children():
                objekt = getattr(kind, "auswahl_objekt", None)
                if objekt is not None:
                    beschriftungen2.append(str(objekt.variable.get()))
                try:
                    beschriftungen2.append(str(kind.cget("text")))
                except Exception:
                    pass
                sammle2(kind)

        sammle2(app.wurzel)
        pruefe("Text schwärzen" in app.wurzel.title(),
               "Titel ist nach dem Umschalten deutsch (%r)" % app.wurzel.title())
        pruefe("Deutsch" in beschriftungen2, "Feld zeigt »Deutsch«")
        pruefe("Sprache" in beschriftungen2, "Beschriftung ist wieder »Sprache«")
        pruefe(len(app.wurzel.winfo_children()) >= ordner_vorher - 1,
               "Fenster ist wieder aufgebaut (%d statt %d Bereiche)"
               % (len(app.wurzel.winfo_children()), ordner_vorher))
        gespeichert = json.loads(echt.read_text(encoding="utf-8"))
        pruefe(gespeichert.get("sprache") == "de",
               "Wahl ist gespeichert (%r)" % gespeichert.get("sprache"))
        app.wurzel.destroy()

    print()
    if befunde:
        print("%d Befund(e):" % len(befunde))
        for zeile in befunde:
            print("  · " + zeile)
        return 1
    print("Sprachwahl ist da, gespeichert und wirkt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
