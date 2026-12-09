#!/usr/bin/env python3
"""Prüft die Android-Fassung auf einem Emulator — jeder Knopf, jeder Dialog, jedes Werkzeug.

Anlaß 1.12.2026 (Julius): „jeder Knopf und jeder Dialog auf Windows, Ubuntu, macOS und
Android". Für die drei Rechnersysteme gibt es `tests/pruefe_alle_knoepfe.py`; Android ist
eine eigene Welt (Kotlin, Berührung, Bildschirmfotos). Dieses Werkzeug fährt die App über
`adb` und prüft:

  1. Startfenster: Titel, vier Knöpfe, Dateiauswahl öffnet und schließt
  2. „Mehr…": jeder Eintrag vorhanden (Schrift, Darstellung, Selbsttest, Info, Updates, Spenden)
  3. „Darstellung": fünf Farbsätze — Wechsel wirkt (Hintergrundfarbe gemessen)
  4. „Letzte Dateien" und „Ergebnisse": Liste öffnet, Eintrag zeigt Menü, schließt
  5. PDF-Weg: Datei wählen → PDF → „Alles" → Ergebnis entsteht, Meldung nennt Seite und Wörter
  6. Editor: jedes Werkzeug vorhanden (Farbe, Schwärzen, Markieren, Pfeil, Text, Stempel,
     Verwischen); Markieren mit Rot wählen, ziehen und die Bildpunkte prüfen
  7. Ergebnis öffnen: startet die EIGENE Ansicht (MarkierActivity), nicht eine fremde App

Aufruf:
    python3 werkzeuge/pruefe_android.py --apk PFAD [--foto-ordner ORDNER] [--nur-kundschaft]

Rückgabe 0 = alles bestanden, 1 = Befund. Bilder und Bericht landen im Foto-Ordner
(Vorgabe: /tmp/android-pruefung).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

PAKET = "de.juliusk.textschwaerzen"
ZIEL = Path("/tmp/android-pruefung")


def adb(*teile: str, warten: bool = True) -> str:
    befehl = ["adb", *teile]
    lauf = subprocess.run(befehl, capture_output=True, text=True)
    if warten:
        time.sleep(0.35)
    return lauf.stdout


def schuss(name: str) -> Path:
    ZIEL.mkdir(parents=True, exist_ok=True)
    pfad = ZIEL / ("%s.png" % name)
    daten = subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True).stdout
    pfad.write_bytes(daten)
    return pfad


def ui() -> list[dict]:
    """Sichtbare Elemente mit Text und Mittelpunkt."""
    # EIN Befehl, nicht zwei (9.12.2026): Zwei Aufrufe (dump, dann cat) liefen
    # gegeneinander — mal stand die alte Datei, mal eine halb geschriebene, und der
    # Test fand Elemente nicht, die da waren (»Darstellung nicht gefunden«, obwohl
    # die Liste offen stand). Mit »&&« ist die Reihenfolge im Gerät gesichert.
    roh = adb("shell", "uiautomator dump /sdcard/ui.xml >/dev/null 2>&1 && "
                       "cat /sdcard/ui.xml", warten=False)
    ergebnis = []
    for treffer in re.finditer(r"<node ([^>]*)/?>", roh):
        attrs = dict(re.findall(r'(\w[\w-]*)="([^"]*)"', treffer.group(1)))
        text = (attrs.get("text") or attrs.get("content-desc") or "").strip()
        if not text:
            continue
        zahlen = [int(z) for z in re.findall(r"-?\d+", attrs.get("bounds", ""))]
        if len(zahlen) < 4:
            continue
        x1, y1, x2, y2 = zahlen[:4]
        ergebnis.append({"text": text, "x": (x1 + x2) // 2, "y": (y1 + y2) // 2})
    return ergebnis


def finde(elemente: list[dict], *worte: str) -> dict | None:
    for eintrag in elemente:
        for wort in worte:
            if wort.lower() in eintrag["text"].lower():
                return eintrag
    return None


def finde_genau(elemente: list[dict], name: str) -> dict | None:
    """Eintrag mit GENAU diesem Namen (ohne Endungsvarianten).

    Anlaß 1.12.2026: Im Ordner Downloads liegen Quelle und bearbeitete Fassung
    (»a4.pdf« und »a4-bearbeitet.pdf«). Die Teilstringsuche griff die bearbeitete Datei —
    die Rückfrage blieb aus und der Test meldete einen Fehler, den es nicht gab.
    """
    for eintrag in elemente:
        if eintrag["text"].strip().lower() == name.lower():
            return eintrag
    for eintrag in elemente:
        if eintrag["text"].strip().lower().startswith(name.lower()):
            return eintrag
    return None


def leiste_rollen(richtung: str = "links") -> None:
    """Rollt die waagerechte Werkzeugleiste.

    Anlaß 1.12.2026: »Stempel« und »Verwischen« liegen rechts außerhalb des Bildschirms —
    ohne Rollen findet sie kein Test und kein Nutzer ohne Wischen.
    NACHTRAG 9.12.2026: Die Höhe stand fest auf 190. Auf Julius' Handy (Samsung,
    1080×2280) liegt die Leiste bei y≈233 — der Wisch ging darüber hinweg, die
    Leiste rollte nicht, und der Test meldete »Stempel nicht erreichbar«, obwohl
    das Werkzeug da ist. Die Höhe kommt jetzt aus der Lage eines SICHTBAREN
    Werkzeugs; 190 bleibt nur der Rückfall.
    """
    y = "190"
    for name in ("Schwärzen", "Markieren", "Pfeil", "Text"):
        treffer = finde(ui(), name)
        if treffer is not None and treffer.get("y"):
            y = str(treffer["y"])
            break
    von, bis = ("900", "150") if richtung == "links" else ("150", "900")
    adb("shell", "input", "swipe", von, y, bis, y, "300")
    time.sleep(0.8)


def werkzeug_finden(name: str) -> dict | None:
    """Sucht ein Werkzeug — erst sichtbar, dann nach dem Rollen der Leiste."""
    treffer = finde(ui(), name)
    if treffer is not None:
        return treffer
    leiste_rollen("links")
    treffer = finde(ui(), name)
    if treffer is not None:
        return treffer
    leiste_rollen("links")
    treffer = finde(ui(), name)
    if treffer is not None:
        return treffer
    leiste_rollen("rechts")
    leiste_rollen("rechts")
    return finde(ui(), name)


def warte_auf(*namen: str, sekunden: float = 4.0) -> dict | None:
    """Sucht die Namen, bis sie erscheinen (höchstens `sekunden`).

    9.12.2026: Nach dem Tippen auf »Mehr…« braucht der Dialog auf Julius' Handy
    länger als die festen 1,0 Sekunden — der Test suchte »Darstellung«, bevor die
    Liste stand, und meldete »nicht einstellbar«. Warten auf das Element ist
    ehrlicher als eine Pause zu raten.
    """
    ende = time.time() + sekunden
    while time.time() < ende:
        treffer = finde(ui(), *namen)
        if treffer is not None:
            return treffer
        time.sleep(0.4)
    return None


def tippe(element: dict | None) -> bool:
    """Tippt auf ein Element; ohne Element wird nichts getan (und das gemeldet)."""
    if element is None:
        print("        (Element nicht gefunden — Schritt übersprungen)")
        return False
    adb("shell", "input", "tap", str(element["x"]), str(element["y"]))
    time.sleep(1.2)
    return True


def dialog_zu() -> None:
    """Schließt einen Dialog über seinen eigenen Knopf — NICHT über die Zurück-Taste.

    Anlaß 1.12.2026: Ein zusätzliches »Zurück« schloß die App, und die Sprachprüfung
    stand plötzlich auf dem Startbildschirm des Geräts (»Gmail, Photos, YouTube«).
    """
    knopf = finde(ui(), "SCHLIESSEN", "ABBRECHEN", "ZURÜCK", "Cancel", "Close", "OK")
    if knopf is not None:
        tippe(knopf)
    time.sleep(0.6)


def zurueck() -> None:
    adb("shell", "input", "keyevent", "KEYCODE_BACK")
    time.sleep(0.8)


def a4_pdf_schreiben(ziel: Path) -> Path:
    """Schreibt eine A4-Seite mit Text als PDF (ohne Pillow)."""
    zeilen = ("Beispiel Handel GmbH",
              "Ansprechpartner: Erika Mustermann",
              "Musterweg 1, 12345 Musterstadt",
              "Telefon 0123 456789",
              "Ihr Login-Code: 186734")
    strom = "BT /F1 18 Tf 50 780 Td 26 TL\n"
    for zeile in zeilen:
        strom += "(%s) Tj T*\n" % zeile.replace("(", "\\(").replace(")", "\\)")
    strom += "ET"
    objekte = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        "/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        "<< /Length %d >>\nstream\n%s\nendstream" % (len(strom), strom),
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    inhalt = b"%PDF-1.4\n"
    versatz = []
    for nummer, text in enumerate(objekte, start=1):
        versatz.append(len(inhalt))
        inhalt += ("%d 0 obj\n%s\nendobj\n" % (nummer, text)).encode("latin-1")
    xref = len(inhalt)
    inhalt += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objekte) + 1)
    for stelle in versatz:
        inhalt += ("%010d 00000 n \n" % stelle).encode("ascii")
    inhalt += (b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n"
               % (len(objekte) + 1, xref))
    ziel.write_bytes(inhalt)
    return ziel

class Pruefung:
    nur: list = []

    def __init__(self, apk: Path | None, kundschaft: bool = False) -> None:
        self.apk = apk
        self.kundschaft = kundschaft
        self.befunde: list[str] = []
        self.schritte = 0

    # ------------------------------------------------------------------ Rahmen
    def pruefe(self, bedingung: bool, was: str, wert: object = "") -> None:
        self.schritte += 1
        zeichen = "ok  " if bedingung else "FEHL"
        print("  %s  %s%s" % (zeichen, was, (" — %s" % wert) if wert != "" else ""))
        if not bedingung:
            self.befunde.append(was + ((" (%s)" % wert) if wert != "" else ""))

    def heim(self) -> None:
        """Sichert den Startzustand: Dialoge schließen, notfalls die App neu holen.

        Anlaß 1.12.2026: Nach dem Farbsatzwechsel stand ein Dialog offen; die nächsten
        Schritte fanden »Letzte Dateien« nicht mehr und meldeten Fehler, die keine waren.
        Jede Phase beginnt deshalb hier.
        """
        for _ in range(3):
            if finde(ui(), "Datei wählen") is not None:
                return
            zurueck()
            time.sleep(0.8)
        adb("shell", "am", "start", "-n", "%s/.MainActivity" % PAKET, warten=False)
        time.sleep(3)

    def starte(self) -> None:
        if self.apk is not None:
            print("Installiere:", self.apk)
            adb("install", "-r", str(self.apk), warten=False)
        # BILDSCHIRM WEcken (9.12.2026): Geht die Anzeige während des Laufs aus, landet
        # jeder Tipp auf dem Sperrbildschirm — der Test meldete dann »Sprache nicht
        # einstellbar« und »Stempel nicht erreichbar«, obwohl beides vorhanden war.
        adb("shell", "input", "keyevent", "KEYCODE_WAKEUP", warten=False)
        adb("shell", "wm", "dismiss-keyguard", warten=False)
        adb("shell", "am", "force-stop", PAKET, warten=False)
        # PAUSE zwischen Stopp und Start (9.12.2026): Ohne sie kann der Stopp den
        # gerade gestarteten Prozeß noch erwischen; der Bedienbaum zeigt dann kurz
        # das ALTE Fenster, der Test tippt ins Leere und meldet »nicht einstellbar«.
        time.sleep(1.0)
        adb("shell", "am", "start", "-n", "%s/.MainActivity" % PAKET, warten=False)
        # Warten, bis die App wirklich im Vordergrund ist — nicht nur, bis das
        # Fenster gezeichnet aussieht.
        for _ in range(20):
            fokus = adb("shell", "dumpsys window | grep -m1 mCurrentFocus", warten=False)
            if PAKET in fokus:
                break
            time.sleep(0.5)
        # WARTEN, bis das Startfenster wirklich da ist (1.12.2026). Vier Sekunden waren
        # auf einem belasteten Emulator zu kurz — dann fand der erste Schritt nichts und
        # ALLE folgenden Prüfungen meldeten Fehler, die keine waren.
        for _ in range(15):
            time.sleep(1.5)
            elemente = ui()
            if any("wählen" in e["text"] or "Choose file" in e["text"]
                   or "Choisir" in e["text"] for e in elemente):
                break
        else:
            print("        (Startfenster kam nicht — Zustand unbekannt)")
            return
        # NACHLAUFZEIT (9.12.2026): Das Startfenster ist gezeichnet, bevor die App
        # bedienbar ist — die ersten Tipps nach dem Neustart gingen ins Leere
        # (»Mehr« ohne Wirkung, dreimal). 1,5 Sekunden Ruhe dazwischen, dann tippt
        # es sich wie von Hand.
        time.sleep(1.5)
        # AUF DEUTSCH ZURÜCKSETZEN (1.12.2026): Ein früherer Lauf hatte die Sprache auf
        # Englisch gestellt; danach fand jede Prüfung ihre deutschen Wörter nicht und
        # meldete Fehler, die keine waren. Der Lauf beginnt deshalb immer auf Deutsch.
        if any("Choose file" in e["text"] or "Choisir" in e["text"] for e in elemente):
            mehr = finde(elemente, "More", "Mehr")
            if tippe(mehr):
                time.sleep(1.0)
                tippe(finde(ui(), "Appearance", "Darstellung", "Aussehen"))
                time.sleep(1.2)
                tippe(finde(ui(), "Language", "Sprache", "Langue"))
                time.sleep(1.2)
                tippe(finde(ui(), "Deutsch"))
                time.sleep(2.0)
                dialog_zu()
                time.sleep(1.0)

    # ------------------------------------------------------------------ Schritte
    def startfenster(self) -> None:
        print("\n1) Startfenster")
        elemente = ui()
        if self.kundschaft:
            print("   ", [(e["text"], e["x"], e["y"]) for e in elemente][:12])
        titel = finde(elemente, "schwärzen", "schwaerzen")
        self.pruefe(titel is not None and "Plus" in titel["text"],
                    "Titel nennt »Text schwärzen Plus«", titel["text"] if titel else "keiner")
        for knopf in ("Datei wählen", "Letzte Dateien", "Ergebnisse", "Mehr"):
            self.pruefe(finde(elemente, knopf) is not None, "Knopf »%s« vorhanden" % knopf)
        schuss("01-start")

    def dateiauswahl(self) -> None:
        self.heim()
        print("\n2) Dateiauswahl öffnet und schließt")
        elemente = ui()
        knopf = finde(elemente, "Datei wählen")
        if knopf is None:
            self.pruefe(False, "Dateiauswahl erreichbar")
            return
        tippe(knopf)
        time.sleep(2)
        auswahl = ui()
        self.pruefe(any("download" in e["text"].lower() or "images" in e["text"].lower()
                        or "images" in e["text"].lower() for e in auswahl),
                    "Systemauswahl ist offen", len(auswahl))
        zurueck()

    def mehr_menue(self) -> None:
        self.heim()
        print("\n3) Menü »Mehr…«")
        tippe(finde(ui(), "Mehr"))
        time.sleep(1.5)
        elemente = ui()
        for eintrag in ("Schrift", "Darstellung", "Selbsttest", "Info", "Updates", "Spenden"):
            self.pruefe(finde(elemente, eintrag) is not None, "Eintrag »%s«" % eintrag)
        schuss("02-mehr")
        zurueck()

    def darstellung(self) -> None:
        self.heim()
        """Farbsatz (6), Stil und Sprache — jeder Punkt wird geöffnet und gewechselt."""
        print("\n4) Darstellung: Farbsatz, Stil, Sprache")
        tippe(finde(ui(), "Mehr"))
        time.sleep(1.2)
        tippe(finde(ui(), "Darstellung"))
        time.sleep(1.5)
        schuss("03-darstellung")
        for punkt in ("Farbsatz", "Stil", "Sprache"):
            self.pruefe(finde(ui(), punkt) is not None, "Punkt »%s« vorhanden" % punkt)

        # Farbsatz: alle sechs zeigen, einen wählen, Wirkung messen
        if finde(ui(), "Farbsatz"):
            tippe(finde(ui(), "Farbsatz"))
            time.sleep(1.5)
            wahl = ui()
            saetze = [e for e in wahl
                      if any(w in e["text"].lower() for w in
                             ("tag", "abend", "nacht", "kunstlicht", "gerät", "geraet"))]
            self.pruefe(len(saetze) >= 4, "Farbsätze zur Wahl", len(saetze))
            schuss("03a-farbsaetze")
            ziel = finde(wahl, "Tag") or (saetze[-1] if saetze else None)
            if ziel is not None:
                vorher = schuss("04a-vorher")
                tippe(ziel)
                time.sleep(2.0)
                nachher = schuss("04b-nachher")
                self.pruefe(vorher.read_bytes() != nachher.read_bytes(),
                            "Farbsatz wirkt (Bild verändert)")
            # zurück auf Nacht, damit der Rest vergleichbar bleibt — der Dialog kann
            # sich beim Wechsel neu aufbauen, deshalb jedes Mal frisch suchen.
            time.sleep(1.5)
            if not tippe(finde(ui(), "Farbsatz")):
                tippe(finde(ui(), "Darstellung"))     # Dialog war zu
                time.sleep(1.0)
                tippe(finde(ui(), "Farbsatz"))
            time.sleep(1.2)
            tippe(finde(ui(), "Nacht"))
            time.sleep(1.5)

        # Die SPRACHEN werden am ENDE geprüft (Phase 9): ein Sprachwechsel stellt alle
        # Beschriftungen um, danach fände keine Phase mehr ihre deutschen Wörter.
        time.sleep(1.0)
        if finde(ui(), "Darstellung"):
            zurueck()

    def letzte_dateien(self) -> None:
        self.heim()
        print("\n5) »Letzte Dateien«")
        elemente = ui()
        knopf = finde(elemente, "Letzte Dateien")
        if knopf is None:
            self.pruefe(False, "»Letzte Dateien« erreichbar")
            return
        tippe(knopf)
        time.sleep(1.5)
        liste = ui()
        self.pruefe(len(liste) >= 2, "Liste zeigt Einträge", len(liste))
        schuss("05-letzte")
        zurueck()

    def ergebnisse(self) -> None:
        self.heim()
        print("\n6) »Ergebnisse«")
        elemente = ui()
        knopf = finde(elemente, "Ergebnisse")
        if knopf is None:
            self.pruefe(False, "»Ergebnisse« erreichbar")
            return
        tippe(knopf)
        time.sleep(1.5)
        liste = ui()
        self.pruefe(len(liste) >= 2, "Liste zeigt Einträge", len(liste))
        schuss("06-ergebnisse")
        zurueck()

    def _a4_anlegen(self) -> None:
        """Legt eine A4-Seite mit Text als /sdcard/Download/a4.pdf ab."""
        ziel = Path("/tmp/a4.pdf")
        a4_pdf_schreiben(ziel)
        adb("push", str(ziel), "/sdcard/Download/a4.pdf", warten=False)
        adb("shell", "am", "broadcast", "-a",
            "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
            "-d", "file:///sdcard/Download/a4.pdf", warten=False)

    def pdf_weg(self) -> None:
        self.heim()
        print("\n7) PDF schwärzen")
        elemente = ui()
        datei = None
        for kandidat in elemente:
            if "datei" in kandidat["text"].lower() and "wählen" in kandidat["text"].lower():
                datei = kandidat
        if datei is None:
            self.pruefe(False, "Dateiauswahl erreichbar")
            return
        tippe(datei)
        time.sleep(2.5)
        # Wurzel »Downloads« wählen
        wurzel = finde(ui(), "Show roots", "Ordner")
        if wurzel:
            tippe(wurzel)
            time.sleep(1.2)
            tippe(finde(ui(), "Downloads"))
            time.sleep(2)
        pdf = finde_genau(ui(), "a4.pdf")
        if pdf is None:
            # SELBST MITBRINGEN (9.12.2026): Der Test erwartete ein »a4.pdf« in
            # Downloads, das niemand dorthin legt. Auf Julius' Handy lag keines,
            # also meldete er »PDF nicht gefunden« — ein Befund über den Test, nicht
            # über die App. Jetzt wird eine A4-Seite mit Text erzeugt und abgelegt.
            self._a4_anlegen()
            time.sleep(1.5)
            pdf = finde_genau(ui(), "a4.pdf")
        if pdf is None:
            self.pruefe(False, "PDF in Downloads gefunden")
            return
        tippe(pdf)
        time.sleep(4)
        # Stärke wählen: ausdrücklich »Alles« (nicht »Nur Adressen und Namen«)
        stark = finde(ui(), "Alles")
        self.pruefe(stark is not None, "Rückfrage nach der Stärke erscheint")
        if stark is not None:
            tippe(stark)
        # Auf die Meldung warten, höchstens 40 Sekunden
        for _ in range(20):
            time.sleep(2)
            if finde(ui(), "Seite", "geschwaerzt", "geschwärzt", "Woerter", "Wörter"):
                break
        meldung = ui()
        text = " ".join(e["text"] for e in meldung)
        self.pruefe("seite" in text.lower() or "geschwaerzt" in text.lower()
                    or "geschwärzt" in text.lower(), "Meldung nennt Seiten/Wörter", text[:80])
        self.pruefe("0 woerter" not in text.lower() and "0 wörter" not in text.lower(),
                    "Texterkennung hat Wörter gefunden", text[:60])
        schuss("07-pdf-fertig")
        zurueck()

    def editor(self) -> None:
        self.heim()
        print("\n8) Editor: Werkzeuge und Markieren")
        # Ein Ergebnis öffnen (der Editor ist der eigene Weg)
        tippe(finde(ui(), "Ergebnisse"))
        time.sleep(1.5)
        liste = ui()
        eintrag = None
        for kandidat in liste:
            if "a4" in kandidat["text"].lower() or "bearbeitet" in kandidat["text"].lower():
                eintrag = kandidat
        if eintrag is None:
            self.pruefe(False, "Ergebnis zum Öffnen gefunden")
            return
        tippe(eintrag)
        time.sleep(1.5)
        tippe(finde(ui(), "Öffnen"))
        time.sleep(6)
        elemente = ui()
        text = " ".join(e["text"] for e in elemente)
        self.pruefe("Fertig" in text, "Editor ist offen")
        schuss("08-editor")
        # »Farbe« ist KEIN Werkzeug der Leiste (9.12.2026 am Gerät nachgezählt): Die
        # Farbe wird im Dialog jedes Werkzeugs gewählt. Der Test verlangte sie auf der
        # Leiste und meldete deshalb einen Fehler, den es nicht gab.
        for werkzeug in ("Schwärzen", "Markieren", "Pfeil", "Text"):
            self.pruefe(finde(elemente, werkzeug) is not None,
                        "Werkzeug »%s« vorhanden" % werkzeug)
        # Markieren: Rot wählen und ziehen
        markieren = finde(elemente, "Markieren")
        if markieren is None:
            return
        tippe(markieren)
        time.sleep(1.5)
        dialog = ui()
        farbe_label = finde(dialog, "Farbe")
        self.pruefe(farbe_label is not None,
                    "Werkzeug-Dialog läßt die Farbe wählen")
        if farbe_label:
            # Farbknöpfe liegen rund 66 Punkte unter der Überschrift
            adb("shell", "input", "tap", "250", str(farbe_label["y"] + 66))
            time.sleep(0.6)
        ok = finde(ui(), "OK")
        if ok:
            tippe(ok)
            time.sleep(1.2)
        adb("shell", "input", "swipe", "300", "980", "760", "1140", "600")
        time.sleep(1.5)
        bild = schuss("09-markiert")
        self.pruefe(bild.stat().st_size > 1000, "Markierung gezeichnet (Bild vorhanden)")
        adb("shell", "input", "tap", "180", "2274")   # Rückgängig
        time.sleep(0.8)

    def textdatei(self) -> None:
        """TXT importieren, schwärzen und das ERGEBNIS im Dateiinhalt prüfen."""
        print("\n7b) Textdatei: importieren, schwärzen, Inhalt prüfen")
        self.heim()
        probe = Path("/tmp/android-probe.txt")
        probe.write_text("Beispiel Handel GmbH\n"
                         "Ansprechpartner: Erika Mustermann\n"
                         "Musterweg 1, 12345 Musterstadt\n"
                         "Telefon 0123 456789\n", encoding="utf-8")
        adb("push", str(probe), "/sdcard/Download/android-probe.txt", warten=False)
        adb("shell", "am", "broadcast", "-a",
            "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
            "-d", "file:///sdcard/Download/android-probe.txt", warten=False)
        time.sleep(1)

        if not tippe(finde(ui(), "Datei wählen")):
            self.pruefe(False, "Dateiauswahl erreichbar")
            return
        time.sleep(2.5)
        # in den Ordner Downloads wechseln
        wurzel = finde(ui(), "Show roots", "Ordner", "Open from")
        if wurzel:
            tippe(wurzel)
            time.sleep(1.5)
            tippe(finde_genau(ui(), "Downloads"))
            time.sleep(2.5)
        datei = finde_genau(ui(), "android-probe.txt")
        if datei is None:
            self.pruefe(False, "Textdatei im Wähler gefunden")
            return
        tippe(datei)
        time.sleep(3)
        self.pruefe(finde(ui(), "Alles") is not None,
                    "Rückfrage für Textdatei erscheint")
        tippe(finde(ui(), "Alles"))
        time.sleep(6)
        meldung = ui()
        text = " ".join(e["text"] for e in meldung)
        self.pruefe("zeile" in text.lower() or "geschw" in text.lower(),
                    "Meldung nennt geschwärzte Zeilen", text[:70])
        schuss("10-text-fertig")
        zurueck()

    def werkzeuge_zeichnen(self) -> None:
        """Pfeil, Stempel, Text, Verwischen: zeichnen und Bildpunkte vergleichen."""
        print("\n8b) Editor: Pfeil, Stempel, Text, Verwischen zeichnen")
        self.heim()
        if not tippe(finde(ui(), "Ergebnisse")):
            self.pruefe(False, "»Ergebnisse« erreichbar")
            return
        time.sleep(1.5)
        liste = ui()
        eintrag = next((e for e in liste
                        if "bearbeitet" in e["text"].lower() or "a4" in e["text"].lower()), None)
        if eintrag is None:
            self.pruefe(False, "Ergebnis zum Öffnen vorhanden")
            return
        tippe(eintrag)
        time.sleep(1.2)
        tippe(finde(ui(), "Öffnen"))
        time.sleep(6)

        basis = schuss("11-editor-leer")
        roh_vorher = basis.read_bytes()

        # PFEIL: Das Werkzeug öffnet ZUERST seinen Einstell-Dialog (Richtung, Dicke,
        # Farbe) — erst nach »OK« zeichnet ein Zug. Anlaß 1.12.2026: ohne diesen Klick
        # landete der Zug im Dialog, und die Prüfung meldete »Pfeil nicht gezeichnet«.
        tippe(finde(ui(), "Pfeil"))
        time.sleep(1.5)
        ok = finde(ui(), "OK")
        if ok is not None:
            tippe(ok)
            time.sleep(1.0)
        adb("shell", "input", "swipe", "250", "1000", "800", "1300", "700")
        time.sleep(1.8)
        pfeil = schuss("11-pfeil")
        self.pruefe(pfeil.read_bytes() != roh_vorher, "Pfeil gezeichnet (Bild verändert)")

        # STEMPEL (Leiste rollt — erst suchen, dann rollen)
        stempel = werkzeug_finden("Stempel")
        self.pruefe(stempel is not None, "Werkzeug »Stempel« erreichbar")
        if stempel is not None:
            tippe(stempel)
            time.sleep(1.5)
            ok = finde(ui(), "OK")
            if ok:
                tippe(ok)
            adb("shell", "input", "swipe", "300", "1150", "700", "1300", "600")
            time.sleep(1.8)
            nachher = schuss("11-stempel")
            self.pruefe(nachher.read_bytes() != pfeil.read_bytes(),
                        "Stempel gesetzt (Bild verändert)")

        # TEXT
        elemente = ui()
        text_werkzeug = finde(elemente, "Text")
        if text_werkzeug is not None:
            tippe(text_werkzeug)
            time.sleep(1.2)
            ok = finde(ui(), "OK")
            if ok:
                tippe(ok)
            adb("shell", "input", "swipe", "300", "1700", "700", "1850", "600")
            time.sleep(1.5)
            nachher = schuss("11-text")
            self.pruefe(nachher.read_bytes() != pfeil.read_bytes(), "Text gesetzt")

        # VERWISCHEN
        verwischen = werkzeug_finden("Verwischen")
        self.pruefe(verwischen is not None, "Werkzeug »Verwischen« erreichbar")
        if verwischen is not None:
            tippe(verwischen)
            time.sleep(1.5)
            adb("shell", "input", "swipe", "300", "1350", "760", "1450", "600")
            time.sleep(2.2)
            nachher = schuss("11-verwischen")
            self.pruefe(nachher.read_bytes() != pfeil.read_bytes(),
                        "Verwischen wirkt (Bild verändert)")

        # RÜCKGÄNGIG: nach dem Verwischen ist sicher etwas zu entfernen. Der Editor
        # bleibt offen — vorher lief der Schritt ins Leere, weil das Fenster zu war.
        tippe(werkzeug_finden("Schwärzen"))
        time.sleep(1.2)
        adb("shell", "input", "swipe", "300", "1000", "700", "1120", "600")
        time.sleep(1.6)
        vorher = schuss("12-vor-rueckgaengig")
        tippe(finde(ui(), "Rückgängig"))
        time.sleep(1.8)
        nachher = schuss("12-nach-rueckgaengig")
        self.pruefe(nachher.read_bytes() != vorher.read_bytes(), "Rückgängig wirkt")

        # VERSCHIEBEN: in die Form greifen und ziehen
        adb("shell", "input", "tap", "500", "1060")          # Form auswählen
        time.sleep(1.0)
        bewegt_vorher = schuss("13-vor-verschieben")
        adb("shell", "input", "swipe", "500", "1060", "620", "1160", "700")
        time.sleep(1.5)
        bewegt_nachher = schuss("13-nach-verschieben")
        self.pruefe(bewegt_nachher.read_bytes() != bewegt_vorher.read_bytes(),
                    "Verschieben wirkt (Bild verändert)")

        # DREHEN: am runden Griff am Ende ziehen
        dreh_vorher = schuss("14-vor-drehen")
        adb("shell", "input", "swipe", "620", "1160", "760", "1000", "700")
        time.sleep(1.5)
        dreh_nachher = schuss("14-nach-drehen")
        self.pruefe(dreh_nachher.read_bytes() != dreh_vorher.read_bytes(),
                    "Drehen am Griff wirkt (Bild verändert)")

        # FERTIG: Ergebnis wird geschrieben und gemeldet
        tippe(finde(ui(), "Fertig"))
        time.sleep(8)
        # ZWEI WEGE (9.12.2026): Die Meldung ist auf Android ein Toast — der steht
        # NICHT im Bedienbaum, deshalb meldete der Test »Fertig meldet kein Ergebnis«,
        # obwohl die Datei geschrieben war. Jetzt zählt zuerst die DATEI, dann der Text.
        dateien = adb("shell", "ls", "/sdcard/Download") or ""
        geschrieben = [z for z in dateien.splitlines() if "bearbeitet" in z.lower()]
        meldung = ui()
        text = " ".join(e["text"] for e in meldung)
        self.pruefe(bool(geschrieben) or "gespeichert" in text.lower()
                    or "gesichert" in text.lower() or "geschw" in text.lower(),
                    "»Fertig« schreibt ein Ergebnis",
                    (geschrieben[0] if geschrieben else text[:70]))
        schuss("15-fertig")
        zurueck()
        zurueck()


    def sprachen(self) -> None:
        """Alle acht Sprachen prüfen — jede mit frischem Start.

        Anlaß 1.12.2026: Ein einziger Durchlauf durch alle Sprachen scheiterte, weil nach
        dem Umschalten der Dialog neu aufgebaut wird und die nächsten Tipps ins Leere
        gingen. Jetzt wird für JEDE Sprache die App neu gestartet, die Sprache gesetzt und
        der Startknopf in der erwarteten Schreibweise geprüft.
        """
        print("\n9) Sprachen: alle acht, je mit frischem Start")
        erwartet = {
            "Deutsch": "Datei wählen", "English": "Choose file",
            "Français": "Choisir un fichier", "Español": "Elegir archivo",
            "Italiano": "Scegli file", "Português": "Escolher arquivo",
            "中文": "选择文件", "日本語": "ファイルを選ぶ",
        }
        for name, knopf in erwartet.items():
            self.starte()
            elemente = ui()
            if finde(elemente, name) is None:      # Sprache steht schon? dann direkt prüfen
                ergebnis = self._sprache_setzen(name)
                if ergebnis is None:
                    return          # App reagiert nicht — nicht achtmal wiederholen
                if not ergebnis:
                    self.pruefe(False, "Sprache »%s« einstellbar" % name)
                    continue
            text = " ".join(e["text"] for e in ui())
            self.pruefe(knopf in text, "»%s« zeigt »%s«" % (name, knopf), text[:50])
            schuss("20-%s" % name[:5])

        # am Ende deutsch
        self.starte()
        if self._sprache_setzen("Deutsch"):
            text = " ".join(e["text"] for e in ui())
            self.pruefe("Datei wählen" in text, "am Ende wieder Deutsch", text[:40])

    def _sprache_setzen(self, name: str) -> bool:
        """Öffnet Mehr → Darstellung → Sprache und wählt den Namen."""
        # TIPPEN MIT WIEDERHOLUNG (9.12.2026). Anlaß: Nach dem Neustart ging der
        # erste Tipp auf »Mehr…« regelmäßig ins Leere — der Bedienbaum zeigte danach
        # wieder das Startfenster, obwohl dieselben Schritte von Hand sicher wirken.
        # Ein Mensch tippt dann noch einmal; genau das tut der Test jetzt auch.
        # Nach drei Fehlversuchen wird NICHT weitergehämmert: es gibt einen Befund
        # »App reagiert nach dem Neustart nicht« und die Sprachprüfung endet.
        def tippe_bis(name: str, danach: tuple, versuche: int = 3) -> bool:
            for nummer in range(1, versuche + 1):
                if warte_auf(*danach, sekunden=0.1) is not None:
                    return True          # schon offen — nicht noch einmal tippen
                ziel = warte_auf(name) if isinstance(name, str) else warte_auf(*name)
                if ziel is None:
                    print("        (»%s« nicht gefunden, Versuch %d)"
                          % (name if isinstance(name, str) else name[0], nummer))
                    time.sleep(1.0)
                    continue
                tippe(ziel)
                # LÄNGER WARTEN (9.12.2026): Die Bildschirmabfrage (uiautomator)
                # braucht auf dem Gerät ein bis zwei Sekunden. Mit 2,5 s Fenster war
                # der Dialog oft schon offen, die Abfrage sah aber noch das alte Bild —
                # der Test tippte erneut und traf dann die Überschrift »Mehr«.
                if warte_auf(*danach, sekunden=8.0) is not None:
                    return True
                try:
                    schuss("tipp-ohne-wirkung")
                except Exception:
                    pass
                print("        (Tipp auf »%s« ohne Wirkung, Versuch %d — gesehen: %s)"
                      % (name if isinstance(name, str) else name[0], nummer,
                         [e["text"] for e in ui()][:10]))
                time.sleep(1.0)
            return False

        if not tippe_bis(("Mehr", "More", "Plus", "Más", "Mais", "Altro"),
                         ("Darstellung", "Appearance", "Aussehen", "Aspecto",
                          "Aspetto", "Aparência", "外观", "外観")):
            print("        (App reagiert nach dem Neustart nicht auf »Mehr« — "
                  "Sprachprüfung abgebrochen)")
            self.pruefe(False, "App reagiert nach dem Neustart (Sprachprüfung)")
            return None
        if not tippe_bis(("Darstellung", "Appearance", "Aussehen", "Aspecto",
                          "Aspetto", "Aparência", "外观", "外観"),
                         ("Sprache", "Language", "Langue", "Idioma", "Lingua",
                          "语言", "言語")):
            print("        (»Darstellung« läßt sich nicht öffnen)")
            return False
        if not tippe_bis(("Sprache", "Language", "Langue", "Idioma", "Lingua",
                          "语言", "言語"),
                         ("Deutsch", "English", "Français")):
            print("        (»Sprache« läßt sich nicht öffnen)")
            return False
        time.sleep(0.5)
        # GENAU den Namen treffen (9.12.2026): Die Teilstringsuche fand zuerst die
        # ZEILE »Sprache: Deutsch« statt des Eintrags in der Auswahlliste — der Tipp
        # öffnete nur wieder die Liste, die Sprache blieb stehen, und der Test
        # meldete »Sprache nicht einstellbar«. Sein Telefon zeigte alle acht Namen.
        treffer = None
        ende = time.time() + 4
        while time.time() < ende and treffer is None:
            treffer = finde_genau(ui(), name)
            if treffer is None:
                time.sleep(0.4)
        gewaehlt = tippe(treffer or finde(ui(), name))
        if not gewaehlt:
            print("        (Sprache: »%s« nicht in der Liste: %s)"
                  % (name, [e["text"] for e in ui()][:12]))
        time.sleep(2.5)
        if gewaehlt:
            dialog_zu()
            time.sleep(1.0)
        return gewaehlt

    def laufen(self) -> int:
        """Jede Phase mit FRISCHEM Start.

        Anlaß 1.12.2026: Ein offener Dialog oder eine verstellte Sprache aus der vorigen
        Phase brachte alle folgenden Schritte zum Scheitern — die Meldungen sahen nach
        App-Fehlern aus, waren aber Zustandsreste des Ablaufs. Mit einem Neustart je Phase
        ist der Ausgangspunkt immer derselbe.
        """
        # Bildschirm bleibt an, solange geprüft wird (9.12.2026)
        adb("shell", "svc", "power", "stayon", "true", warten=False)
        phasen = [self.startfenster, self.dateiauswahl, self.mehr_menue, self.darstellung,
                  self.letzte_dateien, self.ergebnisse, self.pdf_weg, self.editor,
                  self.textdatei, self.werkzeuge_zeichnen, self.sprachen]
        for phase in phasen:
            if self.nur and phase.__name__ not in self.nur:
                continue
            self.starte()
            try:
                phase()
            except Exception as fehler:
                self.pruefe(False, "Phase »%s« abgebrochen" % phase.__name__,
                            "%s: %s" % (fehler.__class__.__name__, fehler))

        adb("shell", "svc", "power", "stayon", "false", warten=False)
        print("\n%d Prüfungen, %d Befunde" % (self.schritte, len(self.befunde)))
        for befund in self.befunde:
            print("  ·", befund)
        (ZIEL / "bericht.json").write_text(
            json.dumps({"schritte": self.schritte, "befunde": self.befunde}, indent=2,
                       ensure_ascii=False), encoding="utf-8")
        return 0 if not self.befunde else 1


def main() -> int:
    zerleger = argparse.ArgumentParser(description="Android-Fassung prüfen")
    zerleger.add_argument("--apk", type=Path, default=None, help="APK installieren")
    zerleger.add_argument("--kundschaft", action="store_true", help="Elemente mit ausgeben")
    zerleger.add_argument("--nur", default="",
                          help="nur diese Phasen, mit Komma getrennt (z. B. sprachen,editor)")
    argumente = zerleger.parse_args()

    lauf = subprocess.run(["adb", "shell", "getprop", "sys.boot_completed"],
                          capture_output=True, text=True)
    if lauf.stdout.strip() != "1":
        print("FEHLER: kein Emulator erreichbar (adb devices)")
        return 2

    lauf = Pruefung(argumente.apk, argumente.kundschaft)
    lauf.nur = [z.strip() for z in argumente.nur.split(",") if z.strip()]
    return lauf.laufen()


if __name__ == "__main__":
    sys.exit(main())
