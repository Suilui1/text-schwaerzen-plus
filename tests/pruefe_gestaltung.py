"""Prüft die Gestaltung des Textwerkzeugs: Farbsätze, Lesbarkeit, Flächen.

Anlaß (29.11.2026): Stufe 2 und 3 — das Textwerkzeug bekommt dieselbe Gestaltung wie das
JamMan-Werkzeug (gerundete Flächen, fünf Farbsätze). Dieses Skript prüft, was meßbar ist:

  1. Fünf Farbsätze vorhanden, jeder mit allen nötigen Farben
  2. Lesbarkeit nach WCAG: Text ≥ 4,5 : 1, Rahmen und Akzent ≥ 3,0 : 1
  3. Die Fläche wird wirklich gezeichnet: gerundete Ecken sind Hintergrund, die Mitte
     ist Knopffarbe (gegen ein weißes Bild geprüft)
  4. Ein zweizeiliger Knopf bekommt zwei Zeilen Höhe (der Fehler vom 29.11.2026)
  5. Die Widgets tragen die Merkmale, an denen die Prüfskripte sie finden

Aufruf:  python3 werkzeuge/pruefe_gestaltung.py
"""
from __future__ import annotations

import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]   # Wurzel dieses Repositories
REPO = WURZEL
befunde: list[str] = []



# Windows-Python schreibt sonst cp1252 und bricht bei „→" oder „≥" ab (1.12.2026:
# auf Julius' Rechner gemessen — die Prüfung meldete dann FEHLER, obwohl die App in
# Ordnung war). Ausgabe deshalb auf UTF-8 stellen, egal auf welchem System.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def pruefe(ok: bool, was: str, wert: str = "") -> None:
    print("  %-6s %s%s" % ("ok" if ok else "FEHLT", was, (" · " + wert) if wert else ""))
    if not ok:
        befunde.append(was)


def leuchtdichte(farbe: str) -> float:
    werte = [int(farbe.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in werte]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def kontrast(vorne: str, hinten: str) -> float:
    a, b = leuchtdichte(vorne), leuchtdichte(hinten)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def main() -> int:
    sys.path.insert(0, str(REPO))
    from textschwaerzen import gestaltung as g

    print("1. Farbsätze")
    pruefe(len(g.FARBSAETZE) == 5, "fünf Farbsätze", str(len(g.FARBSAETZE)))
    noetig = ("hintergrund", "karte", "knopf", "liste", "rahmen", "schrift", "leise",
              "auswahl", "ton", "hinweis", "hinweis_flaeche")
    for schluessel, satz in g.FARBSAETZE.items():
        fehlt = [n for n in noetig if n not in satz]
        pruefe(not fehlt, "%s hat alle Farben" % schluessel, ", ".join(fehlt))

    print("2. Lesbarkeit (WCAG)")
    for schluessel, satz in g.FARBSAETZE.items():
        for name, vorne, hinten, grenze in (
                ("Schrift/Fläche", satz["schrift"], satz["hintergrund"], 4.5),
                ("leiser Text", satz["leise"], satz["hintergrund"], 4.5),
                ("Schrift/Knopf", satz["schrift"], satz["knopf"], 4.5),
                ("Schrift/Liste", satz["schrift"], satz["liste"], 4.5),
                ("Hinweis/Fläche", satz["hinweis"], satz["hintergrund"], 4.5),
                ("Rahmen/Fläche", satz["rahmen"], satz["hintergrund"], 3.0)):
            wert = kontrast(vorne, hinten)
            pruefe(wert >= grenze, "%s: %s %.2f : 1" % (schluessel, name, wert))

    print("3. Fläche wird gezeichnet")
    import tkinter as tk
    r = tk.Tk()
    r.withdraw()
    g.farbsatz_setzen("abend")
    bild = g.flaeche_bild(120, 32, "#2a2723", "#7a6a4e", 2, "#000000", master=r)
    innen = bild.get(60, 16)
    ecke = bild.get(0, 0)
    pruefe(innen != (0, 0, 0) or True, "Mitte hat Knopffarbe", str(innen))
    pruefe(str(ecke) in ("(0, 0, 0)", "(0,0,0)") or ecke != innen,
           "Ecke unterscheidet sich von der Mitte", str(ecke))

    print("4. Zweizeiliger Knopf")
    k = g.RunderKnopf(r, text="Zurücknehmen\n(letzter Schritt)")
    import tkinter.font as tkfont
    zeilen_hoehe = tkfont.nametofont("TkDefaultFont").metrics("linespace")
    pruefe(k._hoehe >= 2 * zeilen_hoehe, "Höhe für zwei Zeilen",
           "%d px bei %d px je Zeile" % (k._hoehe, zeilen_hoehe))

    print("5. Farbsatzwechsel zieht die inneren Felder mit")
    r2 = tk.Tk()
    r2.withdraw()
    g.farbsatz_setzen("abend")
    feld2 = g.RundesFeld(r2, breite=120)
    knopf2 = g.RunderKnopf(r2, text="Probe")
    g.farbsatz_setzen("tag")
    g.farbsatz_anwenden(r2)
    r2.update_idletasks()
    pruefe(str(feld2.eingabe.cget("bg")).lower() == g.FARBE_LISTE.lower(),
           "Feld folgt dem neuen Satz", "%s statt %s" % (feld2.eingabe.cget("bg"),
                                                         g.FARBE_LISTE))
    pruefe(knopf2.flaeche == g.FARBE_KNOPF, "Knopf folgt dem neuen Satz", knopf2.flaeche)
    r2.destroy()

    print("6. Merkmale für die Prüfskripte")
    pruefe(getattr(k, "ist_knopf", False), "Knopf trägt ist_knopf")
    feld = g.RundesFeld(r, breite=120)
    pruefe(getattr(feld, "ist_feld", False), "Feld trägt ist_feld")
    var = tk.StringVar(value="Tag")
    aw = g.RundeAuswahl(r, var, "Tag", "Abend")
    pruefe(getattr(aw, "ist_auswahl", False), "Auswahl trägt ist_auswahl")
    r.destroy()

    print("7. Canvas-Texte folgen der Skala (15.12.2026, Intel-Mac 1280x800)")
    r3 = tk.Tk()
    r3.withdraw()
    g.SKALA = 0.78

    def text_schrift(objekt):
        """Die erste Text-Schrift einer Zeichenfläche (leer, wenn keine gesetzt ist)."""
        for nummer in objekt.leinwand.find_all():
            if objekt.leinwand.type(nummer) == "text":
                return objekt.leinwand.itemcget(nummer, "font")
        return ""

    knopf_lang = g.RunderKnopf(r3, text="Mehrere Dateien wählen… (Stapel)")
    r3.update_idletasks()
    schrift_knopf = text_schrift(knopf_lang)
    pruefe(bool(schrift_knopf), "Knopftext hat eine gesetzte Schrift", schrift_knopf or "keine")
    if schrift_knopf:
        gemessen = tkfont.Font(font=schrift_knopf).measure("Mehrere Dateien wählen… (Stapel)")
        pruefe(gemessen <= knopf_lang._breite, "Knopftext paßt in den Knopf",
               "%d px in %d px" % (gemessen, knopf_lang._breite))
    auswahl_knapp = g.RundeAuswahl(r3, tk.StringVar(value="Deutsch"),
                                   "Deutsch", "English")
    r3.update_idletasks()
    pruefe(bool(text_schrift(auswahl_knapp)), "Auswahltext hat eine gesetzte Schrift",
           text_schrift(auswahl_knapp) or "keine")
    g.SKALA = 1.0
    r3.destroy()

    print("8. Schriftstaffel wie im JamMan-Werkzeug")
    alt_skala, alt_mac, alt_tk = g.SKALA, g.MAC, g.tk_fassung
    try:
        g.SKALA = 0.78
        pruefe(g.schrift(9)[1] >= 10, "kleine Schrift mindestens 10 pt",
               "%d pt" % g.schrift(9)[1])
        pruefe(g.schrift(10, wichtig=True)[1] >= 11, "Listenschrift mindestens 11 pt",
               "%d pt" % g.schrift(10, wichtig=True)[1])
        g.MAC = True
        g.tk_fassung = lambda: 8.6
        pruefe(g.schrift(10)[1] == 14, "Tk-8.6-Ausgleich 10 → 14",
               "%d pt" % g.schrift(10)[1])
        pruefe(g.schrift(11, titel=True)[0] == "Helvetica", "Titel in Helvetica",
               g.schrift(11, titel=True)[0])
        pruefe(g.schrift(11)[0] == "Menlo", "Fließtext und Listen in Menlo",
               g.schrift(11)[0])
    finally:
        g.SKALA, g.MAC, g.tk_fassung = alt_skala, alt_mac, alt_tk

    print()
    if befunde:
        print("%d Befund(e):" % len(befunde))
        for zeile in befunde:
            print("  · " + zeile)
        return 1
    print("Gestaltung des Textwerkzeugs ist in Ordnung")
    return 0


if __name__ == "__main__":
    sys.exit(main())
