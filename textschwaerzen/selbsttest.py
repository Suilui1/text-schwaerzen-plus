"""Selbsttest der Rechner-Fassung — im Programm und ohne Fenster aufrufbar.

Anlaß 4.12.2026 (Julius): »selbsttest taucht nirgendwo auf«. Es gab Prüfungen im Bau,
aber keinen Weg, sie IM Programm zu starten. Dieses Modul prüft die Dinge, die man am
laufenden Programm messen kann, und gibt eine Liste von Zeilen zurück (»ok …« / »FEHL …«).

Aufruf ohne Fenster:  python -m textschwaerzen.selbsttest
Rückgabe: 0 = in Ordnung, 1 = Befund.
"""
from __future__ import annotations

import platform
import sys
import tempfile
from pathlib import Path

from . import __fassung__, __kennung__


def _probebild(pfad: Path) -> None:
    """Ein Bild mit Text, einer IBAN, einer E-Mail und einem harmlosen Feld."""
    from PIL import Image, ImageDraw, ImageFont

    bild = Image.new("RGB", (900, 400), "white")
    zeichner = ImageDraw.Draw(bild)
    schrift = ImageFont.load_default()
    for kandidat in ("/System/Library/Fonts/Supplemental/Arial.ttf",
                     "/System/Library/Fonts/Helvetica.ttc",
                     "C:/Windows/Fonts/arial.ttf",
                     "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            schrift = ImageFont.truetype(kandidat, 28)
            break
        except Exception:
            continue
    zeichner.text((40, 40), "Bestellung 12345 Kundenservice IONOS", fill="black", font=schrift)
    zeichner.text((40, 100), "Ihr Login-Code 186734", fill="black", font=schrift)
    zeichner.text((40, 160), "Kontakt max.mustermann@example.com", fill="black", font=schrift)
    zeichner.text((40, 220), "IBAN DE89 3704 0044 0532 0130 00", fill="black", font=schrift)
    zeichner.rectangle((40, 300, 840, 370), fill=(47, 111, 47))
    bild.save(pfad)


def _dunkelanteil(bild, kaesten) -> float:
    """Anteil dunkler Bildpunkte in den Kästen — mißt, ob wirklich geschwärzt wurde."""
    gesamt = treffer = 0
    for (x0, y0, x1, y1) in kaesten:
        for x in range(x0, x1, 3):
            for y in range(y0, y1, 3):
                r, g, b = bild.getpixel((x, y))[:3]
                gesamt += 1
                if max(r, g, b) < 60:
                    treffer += 1
    return (treffer / gesamt) if gesamt else 0.0


def pruefe() -> list[str]:
    """Prüft die laufende Fassung. Gibt Zeilen mit dem Befund zurück."""
    from PIL import Image

    zeilen: list[str] = []
    befunde = 0

    def ok(text: str) -> None:
        """Vermerkt eine bestandene Prüfung."""
        zeilen.append("ok    " + text)

    def fehl(text: str) -> None:
        """Vermerkt einen Befund und zählt ihn."""
        nonlocal befunde
        befunde += 1
        zeilen.append("FEHL  " + text)

    ok("Fassung %s (%s)" % (__fassung__, __kennung__))
    ok("Bauart: %s · %s · Python %s" % (platform.system(), platform.machine(),
                                        platform.python_version()))

    # Texterkennung: Tesseract (auch der mitgelieferte) oder auf macOS Apple Vision.
    # WICHTIG (5.12.2026, auf Windows gemessen): tesseract_pfad() sucht AUCH neben dem
    # Programm — im Paket liegt tesseract/tesseract.exe mit tessdata. Die frühere Fassung
    # fragte nur shutil.which() und meldete deshalb auf Windows fälschlich »fehlt«.
    from .erkennung import TesseractFehlt, tesseract_pfad, vision_helfer

    vision = vision_helfer()
    tesseract = None
    try:
        tesseract = tesseract_pfad()
    except TesseractFehlt:
        tesseract = None
    except Exception:
        tesseract = None
    if tesseract:
        ok("Texterkennung: %s" % tesseract)
    elif vision:
        ok("Texterkennung: Apple Vision (%s) — kein Tesseract nötig" % vision)
    else:
        fehl("Texterkennung fehlt (weder Tesseract noch der Vision-Helfer)")

    # Schwärzen an einem Probebild
    if tesseract or vision:
        with tempfile.TemporaryDirectory() as temp:
            quelle = Path(temp) / "probe.png"
            ziel = Path(temp) / "probe-geschwaerzt.png"
            _probebild(quelle)
            textflaeche = [(40, 30, 860, 260)]
            try:
                from .masken import schwaeze_datei
                vorher = _dunkelanteil(Image.open(quelle).convert("RGB"), textflaeche)
                zahlen = schwaeze_datei(quelle, ziel, "gezielt")
                if not ziel.exists():
                    fehl("Schwärzen hat keine Ausgabedatei geschrieben")
                else:
                    nachher = _dunkelanteil(Image.open(ziel).convert("RGB"), textflaeche)
                    if nachher >= 0.25:
                        ok("Schwärzen: Textfläche %.0f %% → %.0f %% schwarz (%s Treffer)"
                           % (vorher * 100, nachher * 100,
                              ", ".join("%s %d" % (k, v) for k, v in sorted(zahlen.items())) or "keine"))
                    else:
                        fehl("Schwärzen hat nichts geschwärzt (%.0f %% dunkel)" % (nachher * 100))
            except Exception as fehler:
                fehl("Schwärzen scheiterte: %s" % fehler)

    # Durchsuchbares PDF (12.12.2026): sichtbarer Text bleibt, geschwärzter kommt nicht zurück
    try:
        import pymupdf as fitz
        with tempfile.TemporaryDirectory() as temp:
            quelle = Path(temp) / "probe.pdf"
            ziel = Path(temp) / "probe-geschwaerzt.pdf"
            doc = fitz.open()
            seite = doc.new_page(width=595, height=842)
            seite.insert_text((72, 100), "Dies ist sichtbar.", fontsize=20)
            seite.insert_text((72, 150), "GEHEIM 987654", fontsize=20)
            doc.save(quelle)
            doc.close()
            from .pdf import schwaeze_pdf
            schwaeze_pdf(quelle, ziel, "worte", {"GEHEIM", "987654"},
                         sprache="deu", durchsuchbar=True)
            with fitz.open(ziel) as neu:
                text = neu[0].get_text()
            if "sichtbar" in text.lower():
                ok("Durchsuchbares PDF: sichtbarer Text bleibt durchsuchbar")
            else:
                fehl("Durchsuchbares PDF: sichtbarer Text fehlt in der Textebene")
            if "GEHEIM" in text.upper():
                fehl("Durchsuchbares PDF: geschwärzter Text steht in der Textebene")
            else:
                ok("Durchsuchbares PDF: geschwärzter Text bleibt draußen")
    except ImportError:
        pass  # PyMuPDF fehlt; das meldet die Abhängigkeitsprüfung unten.
    except Exception as fehler:
        fehl("Durchsuchbares PDF scheiterte: %s" % fehler)

    # Abhängigkeiten, die im Paket fehlen könnten
    for modul, name in (("PIL", "Bildbibliothek"), ("fitz", "PDF (PyMuPDF)"), ("certifi", "Zertifikate")):
        try:
            __import__(modul)
            ok("%s vorhanden" % name)
        except Exception:
            fehl("%s fehlt" % name)

    zeilen.append("")
    zeilen.append("Ergebnis: %s" % ("alles in Ordnung" if not befunde else "%d Befund(e)" % befunde))
    return zeilen


def bericht_pfad() -> Path:
    """Wohin der Bericht geschrieben wird, wenn keine Konsole da ist (Windows-Fensterprogramm)."""
    import sys
    if getattr(sys, "frozen", False):
        basis = Path(sys.executable).parent
    else:
        basis = Path.cwd()
    return basis / "selbsttest-bericht.txt"


def haupt() -> int:
    """Führt den Selbsttest aus und gibt die Zeilen aus, sofern eine Konsole vorhanden ist."""
    zeilen = pruefe()
    # Auf Windows läuft das Fensterprogramm OHNE Konsole: sys.stdout ist dort None und
    # print() würde eine Ausnahme auslösen. Deshalb nur ausgeben, wenn es eine Konsole gibt.
    import sys as _sys
    if _sys.stdout is not None:
        for zeile in zeilen:
            print(zeile)
    # Zusätzlich in eine Datei (4.12.2026): Auf Windows läuft das Programm ohne Konsole —
    # ein print() ist dort unsichtbar. Ohne diese Datei ließe sich der Selbsttest auf einem
    # Windows-Rechner nicht prüfen.
    try:
        bericht_pfad().write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    except Exception:
        fallback = Path(tempfile.gettempdir()) / "selbsttest-bericht.txt"
        try:
            fallback.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
        except Exception:
            pass
    return 0 if zeilen[-1].startswith("Ergebnis: alles") else 1


if __name__ == "__main__":
    sys.exit(haupt())
