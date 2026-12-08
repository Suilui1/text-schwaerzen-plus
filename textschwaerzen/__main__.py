"""Start: ohne Argumente die Oberfläche, mit Argumenten die Befehlszeile (zum Prüfen)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import namen, regeln
from .masken import schwaeze_datei
from .pdf import schwaeze_pdf


def einstellungen_pfad() -> Path:
    """Pfad der Einstellungsdatei im Benutzerordner (~/.text-schwaerzen.json)."""
    return Path.home() / ".text-schwaerzen.json"


def lade_einstellungen() -> dict:
    """Liest die Einstellungen; fehlt die Datei oder ist sie kaputt, kommt {}. """
    try:
        return json.loads(einstellungen_pfad().read_text(encoding="utf-8"))
    except Exception:
        return {}


def speichere_einstellungen(daten: dict) -> None:
    """Schreibt die Einstellungen als JSON; Schreibfehler werden still übergangen."""
    try:
        einstellungen_pfad().write_text(json.dumps(daten, ensure_ascii=False, indent=1),
                                        encoding="utf-8")
    except Exception:
        pass


def oberflaechen_sprache() -> str:
    """Deutsch oder Englisch — für Namen wie „-bearbeitet" / „-edited".

    Nicht zu verwechseln mit `--sprache` (Tesseract, „deu"/„eng").
    """
    from .gui import sprache_waehlen
    return sprache_waehlen()


def ziel_pfad(quelle: Path, endung: str | None = None) -> Path:
    """Ergebnis neben dem Original oder im gewählten Ablageordner."""
    endung = endung or ("pdf" if quelle.suffix.lower() == ".pdf" else "png")
    name = quelle.stem + namen.zusatz(oberflaechen_sprache()) + "." + endung
    ablage = lade_einstellungen().get("ablage")
    if ablage:
        ordner = Path(ablage)
        if ordner.is_dir():
            return ordner / name
    return quelle.with_name(name)


BERICHTZIEL: list[str] = []


def schreibe_bericht(zeile: str) -> None:
    """Gibt eine Zeile aus und schreibt sie zusätzlich in die Berichtsdatei."""
    print(zeile)
    if BERICHTZIEL:
        try:
            with open(BERICHTZIEL[0], "a", encoding="utf-8") as f:
                f.write(zeile + "\n")
        except Exception:
            pass


def bericht(ziel: Path, zahlen: dict, sprache: str = "de") -> None:
    """Schreibt den Schlußbericht: was gefunden und was geschwärzt wurde."""
    if not zahlen:
        schreibe_bericht("  nichts Sensibles gefunden — Datei geschrieben: " + str(ziel))
        return
    teile = ", ".join("%s %d" % (regeln.bezeichnung(art, sprache), n) for art, n in sorted(zahlen.items()))
    schreibe_bericht("  geschwärzt: " + teile)
    schreibe_bericht("  Datei: " + str(ziel))


def _melde(text: str) -> None:
    """Meldet einen Fehler auf stderr — ohne Konsole (Windows, --windowed) still."""
    try:
        print("Fehler: " + text, file=sys.stderr)
    except Exception:
        pass


def befehlszeile_sicher(argumente: list[str]) -> int:
    """Befehlszeile ausführen und Fehler sauber melden.

    Anlaß 5.12.2026: Bei fehlender Datei endete die Linux-Fassung mit einem
    Python-Traceback, die Windows-Fassung mit einem blockierenden Fehlerdialog
    (PyInstaller fängt unbehandelte Ausnahmen so ab). Jetzt: eine Zeile Meldung,
    Rückgabe 2 — und nichts, was auf einen Klick wartet.
    """
    try:
        return befehlszeile(argumente)
    except FileNotFoundError as fehler:
        _melde("Datei nicht gefunden: %s" % (getattr(fehler, "filename", "") or fehler))
        return 2
    except (PermissionError, IsADirectoryError) as fehler:
        _melde("%s: %s" % (type(fehler).__name__, fehler))
        return 2
    except Exception as fehler:  # noqa: BLE001 — jede Ursache soll lesbar werden
        _melde("%s: %s" % (type(fehler).__name__, fehler))
        return 2


def befehlszeile(argumente: list[str]) -> int:
    """Führt den Aufruf ohne Fenster aus (Bild, PDF, Ordner) und liefert den Rückgabewert."""
    p = argparse.ArgumentParser(prog="textschwaerzen",
                                description="Text in Bildern und PDFs schwärzen")
    p.add_argument("--bild", help="Bilddatei")
    p.add_argument("--pdf", help="PDF-Datei")
    p.add_argument("--text", help="Textdatei (.txt) schwärzen")
    p.add_argument("--modus", default="gezielt",
                   choices=["gezielt", "alles", "worte", "bereich"])
    p.add_argument("--worte", default="", help="Komma-getrennte Wörter (Modus worte)")
    p.add_argument("--behalten", default="", help="x,y,breite,hoehe (Modus bereich)")
    p.add_argument("--aus", default="", help="Zieldatei")
    p.add_argument("--markieren", action="store_true", help="Editor zum Markieren öffnen")
    p.add_argument("--updatepruefung", action="store_true",
                   help="Update-Abfrage prüfen und den Befund in update-bericht.txt schreiben")
    p.add_argument("--bericht", default="", help="Ergebnis zusätzlich in diese Datei schreiben")
    p.add_argument("--sprache", default="deu", help="Tesseract-Sprache (Vorgabe deu)")
    a = p.parse_args(argumente)
    if a.bericht:
        # NICHT überschreiben: der Selbsttest ruft das Programm dreimal auf, und jeder Lauf
        # hätte den Bericht des vorigen gelöscht (am 24.11.2026 auf Windows passiert —
        # im Bericht stand nur noch der letzte Modus).
        BERICHTZIEL.append(a.bericht)
        try:
            with open(a.bericht, "a", encoding="utf-8") as f:
                f.write("\n=== Aufruf: %s ===\n" % " ".join(argumente))
        except Exception:
            pass

    if a.updatepruefung:
        # Prüfweg (26.11.2026): ohne Fenster, schreibt den Befund neben das Programm.
        # Nötig, weil die Windows-Fassung ohne Konsole läuft — ein print() verschwindet.
        from . import __kennung__
        from .gui import update_abfrage
        neueste, grund = update_abfrage()
        zeilen = ["Kennzeichnung dieses Programms: " + __kennung__,
                  "Neueste laut GitHub:                " + (neueste or "(keine)"),
                  "Grund bei Fehler:                   " + (grund or "-")]
        if neueste and neueste == __kennung__:
            zeilen.append("Befund: das ist die neueste Fassung.")
        elif neueste:
            zeilen.append("Befund: es gibt eine andere Fassung (%s)." % neueste)
        else:
            zeilen.append("Befund: Abfrage gescheitert.")
        # ACHTUNG: die Datei heißt bericht_datei, nicht bericht — sonst verdeckt die
        # örtliche Variable die Funktion bericht() weiter unten, und JEDE Bildschwärzung
        # über die Befehlszeile stürzt mit UnboundLocalError ab (am 26.11.2026 auf Julius'
        # Windows-Rechner passiert, beim Selbsttest vom Stick).
        bericht_datei = Path("update-bericht.txt")
        try:
            bericht_datei.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
        except Exception:
            bericht_datei = None   # type: ignore[assignment]
        for z in zeilen:
            print(z)
        print("Bericht: %s" % (bericht_datei.resolve() if bericht_datei
                               else "(nicht schreibbar)"))
        return 0

    if a.text:
        # Textdateien werden zeilenweise geschwärzt — wie in der Android-Fassung.
        from .textdatei import schwærze_datei
        quelle = Path(a.text)
        ziel = Path(a.aus) if a.aus else quelle.with_name(
            quelle.stem + namen.zusatz(oberflaechen_sprache()) + quelle.suffix)
        try:
            ziel, zahlen, getroffen = schwærze_datei(quelle, a.modus, ziel)
        except Exception as fehler:
            print("  Textdatei nicht lesbar: %s" % fehler, file=sys.stderr)
            return 1
        schreibe_bericht("Textdatei: %d Zeile(n) geschwärzt" % getroffen)
        bericht(ziel, zahlen)
        return 0

    if a.markieren and a.bild:
        from .editor import oeffne
        oeffne(Path(a.bild))
        return 0

    if not a.bild and not a.pdf:
        p.print_help()
        return 2

    worte = {w.strip() for w in a.worte.split(",") if w.strip()}
    behalten: tuple[int, int, int, int] | None = None
    if a.behalten:
        teile = [int(z) for z in a.behalten.split(",")]
        if len(teile) != 4:
            print("  --behalten braucht x,y,breite,hoehe", file=sys.stderr)
            return 2
        behalten = (teile[0], teile[1], teile[2], teile[3])

    if a.pdf:
        quelle = Path(a.pdf)
        ziel = Path(a.aus) if a.aus else ziel_pfad(quelle)
        seiten, zahlen = schwaeze_pdf(quelle, ziel, a.modus, worte, behalten)
        schreibe_bericht("PDF: %d Seite(n)" % seiten)
        bericht(ziel, zahlen)
        return 0

    quelle = Path(a.bild)
    ziel = Path(a.aus) if a.aus else ziel_pfad(quelle)
    zahlen = schwaeze_datei(quelle, ziel, a.modus, worte, behalten)
    bericht(ziel, zahlen)
    return 0


def starte_oberflaeche() -> int:
    """Startet das Fensterprogramm."""
    from .gui import laufe
    return laufe()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selbsttest":
        from .selbsttest import haupt
        sys.exit(haupt())
    if len(sys.argv) > 1 and sys.argv[1] in ("--bild", "--pdf", "--text", "--updatepruefung",
                                             "--help", "-h"):
        sys.exit(befehlszeile_sicher(sys.argv[1:]))
    sys.exit(starte_oberflaeche())
