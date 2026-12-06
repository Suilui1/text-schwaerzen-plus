"""Prüft die Oberfläche als GANZES: liegt jedes Element im Fenster, und ist jeder Knopf
an der richtigen Sache?

Anlaß 6.12.2026 (zwei Fehler, beide vom Nutzer gefunden, keiner von einer Prüfung):
  · Der Update-Hinweis war 4 Pixel hoch — das Fenster wuchs beim Einblenden nicht mit,
    der Knopf lag unter dem unteren Rand und war nicht klickbar (2.10.78).
  · Der Knopf »Auf Update prüfen« im Info-Fenster fragte »Jetzt herunterladen?« und
    öffnete dann nur den Browser (2.10.81).

Geprüft wird deshalb zweierlei, was die übrigen Prüfungen nicht sehen:
  1. GEOMETRIE: jedes Element eines geöffneten Fensters muß vollständig innerhalb des
     Fensters liegen (rechts und unten nicht darüber hinaus).
  2. VERDRAHTUNG: der Knopf muß wirklich die erwartete Funktion aufrufen — geprüft durch
     Drücken und Nachsehen, welche Funktion gelaufen ist.

Aufruf:  python3 tests/pruefe_oberflaeche.py
Rückgabe: 0 = in Ordnung, 1 = Befund.
Grenze: geprüft werden die Zustände, die dieser Test herstellt — nicht Klicks, die erst
im Betrieb entstehen (dafür gibt es tests/pruefe_alle_knoepfe.py).
"""
from __future__ import annotations

import sys
import traceback

sys.path.insert(0, ".")

from textschwaerzen import gui  # noqa: E402

befunde: list[str] = []


def pruefe(ok: bool, was: str) -> None:
    print("  %-5s %s" % ("ok" if ok else "FEHLT", was))
    if not ok:
        befunde.append(was)


def ausserhalb(fenster) -> list[str]:
    """Welche Elemente ragen aus dem Fenster heraus? (Name, wie weit)"""
    fenster.update_idletasks()
    links = fenster.winfo_rootx()
    oben = fenster.winfo_rooty()
    breite = fenster.winfo_width()
    hoehe = fenster.winfo_height()
    schlecht = []
    for kind in _alle(fenster):
        if not kind.winfo_ismapped():
            continue
        x, y = kind.winfo_rootx(), kind.winfo_rooty()
        b, h = kind.winfo_width(), kind.winfo_height()
        if b <= 1 and h <= 1:
            continue
        if x + b > links + breite + 1 or y + h > oben + hoehe + 1:
            schlecht.append("%s (unten %d > %d)" % (kind.winfo_class(), y + h, oben + hoehe))
    return schlecht


def _alle(widget):
    for kind in widget.winfo_children():
        yield kind
        yield from _alle(kind)


def hauptfenster() -> gui.App:
    app = gui.App("de")
    app.wurzel.update()
    return app


def test_startfenster() -> None:
    app = hauptfenster()
    try:
        schlecht = ausserhalb(app.wurzel)
        pruefe(not schlecht, "Startfenster: alle Elemente im Fenster %s"
               % ("" if not schlecht else ", ".join(schlecht[:3])))
    finally:
        app.wurzel.destroy()


def test_hinweis_sichtbar() -> None:
    """Der eingeblendete Update-Hinweis muß ganz sichtbar sein — der 4-px-Fehler."""
    app = hauptfenster()
    start_hoehe = app.wurzel.winfo_height()
    breite = app.wurzel.winfo_width()
    try:
        app._update_gezeigt = "v9.9.9"
        app._update_hinweis_bauen()
        app.update_knopf.config(text="Neu: v9.9.9 — herunterladen")
        app.update_rahmen.pack(fill="x", pady=(8, 0))
        app.wurzel.after(60, app.groesse_nachziehen)
        # Dem Zeitgeber wirklich Zeit geben (sonst mißt man den Zustand VOR dem
        # Nachziehen — genau der Fehler, den der Test finden soll).
        import time
        ende = time.time() + 0.5
        while time.time() < ende:
            app.wurzel.update()
            time.sleep(0.02)
        hoehe = app.update_rahmen.winfo_height()
        pruefe(hoehe >= 20, "Hinweis-Knopf hat Höhe (ist %d px)" % hoehe)
        schlecht = ausserhalb(app.wurzel)
        pruefe(not schlecht, "Hinweis liegt im Fenster %s"
               % ("" if not schlecht else ", ".join(schlecht[:3])))

        # GEGENPROBE: genau den Zustand von 2.10.78 herstellen — Hinweis wieder
        # ausblenden, Fenster auf die STARTgröße zurück, Nachziehen abschalten, dann
        # einblenden. So war es: der Knopf wurde in ein zu kleines Fenster gepackt.
        app.update_rahmen.pack_forget()
        app.groesse_nachziehen = lambda: None
        app.wurzel.minsize(breite, start_hoehe)
        app.wurzel.geometry("%dx%d" % (breite, start_hoehe))
        app.wurzel.update()
        app.update_rahmen.pack(fill="x", pady=(8, 0))
        ende = time.time() + 0.4
        while time.time() < ende:
            app.wurzel.update()
            time.sleep(0.02)
        hoehe_klein = app.update_rahmen.winfo_height()
        pruefe(hoehe_klein < 20,
               "Gegenprobe: ohne Nachziehen wird der Knopf zusammengedrückt (%d px)"
               % hoehe_klein)
    finally:
        app.wurzel.destroy()


def test_hinweis_verdrahtet() -> None:
    app = hauptfenster()
    gerufen = []
    try:
        app.update_anspringen = lambda: gerufen.append("installieren")
        app._update_gezeigt = "v9.9.9"
        app._update_hinweis_bauen()
        app.update_knopf.config(text="Neu: v9.9.9")
        app.update_knopf.pack()
        app.wurzel.update()
        app.update_knopf.invoke()
        pruefe(bool(gerufen), "Hinweis-Knopf ruft den Einbau")
    finally:
        app.wurzel.destroy()


def test_info_knopf_setzt_ein() -> None:
    """»Auf Update prüfen« muß einsetzen — nicht nur den Browser öffnen (2.10.81)."""
    app = hauptfenster()
    gerufen = []
    try:
        gui.update_abfrage = lambda adresse="", zeitgrenze=10.0: ("v9.9.9", "")
        app.update_anspringen = lambda: gerufen.append("installieren")
        app.frage_knopf = lambda titel, knoepfe, text="": "ja"
        app.update_pruefen()
        pruefe(bool(gerufen), "Info-Knopf »Auf Update prüfen« setzt die Fassung ein")
        pruefe(getattr(app, "_update_gezeigt", "") == "v9.9.9",
               "und merkt sich die geholte Fassung")
    finally:
        app.wurzel.destroy()


def main() -> int:
    print("Oberflächen-Prüfung")
    for test in (test_startfenster, test_hinweis_sichtbar, test_hinweis_verdrahtet,
                 test_info_knopf_setzt_ein):
        try:
            test()
        except Exception:  # noqa: BLE001 — jeder Absturz ist ein Befund
            pruefe(False, "%s: %s" % (test.__name__, traceback.format_exc().splitlines()[-1]))
    print()
    if befunde:
        print("%d Befund(e):" % len(befunde))
        for b in befunde:
            print("  · " + b)
        return 1
    print("Alles in Ordnung.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
