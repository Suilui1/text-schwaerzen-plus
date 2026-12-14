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


_BEFUNDE = 0


def pruefe() -> list[str]:
    """Prüft die laufende Fassung. Gibt Zeilen mit dem Befund zurück."""
    global _BEFUNDE
    from PIL import Image
    from .einstellungen import lade_einstellungen
    from .selbsttest_texte import TEXTE as _ST

    sprache = str(lade_einstellungen().get("sprache", "de") or "de")
    t = _ST.get(sprache, _ST["de"])
    zeilen: list[str] = []
    befunde = 0

    def ok(text: str) -> None:
        """Vermerkt eine bestandene Prüfung."""
        zeilen.append(t["ok"] + "    " + text)

    def fehl(text: str) -> None:
        """Vermerkt einen Befund und zählt ihn."""
        nonlocal befunde
        befunde += 1
        zeilen.append(t["fehl"] + "  " + text)

    ok(t["version"] % (__fassung__, __kennung__))
    ok(t["bauart"] % (platform.system(), platform.machine(),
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
        ok(t["ocr"] % tesseract)
    elif vision:
        ok(t["ocr_vision"] % vision)
    else:
        fehl(t["ocr_fehlt"])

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
                    fehl(t["schw_keine"])
                else:
                    nachher = _dunkelanteil(Image.open(ziel).convert("RGB"), textflaeche)
                    if nachher >= 0.25:
                        ok(t["schw_ok"] % (vorher * 100, nachher * 100,
                                        ", ".join("%s %d" % (k, v) for k, v in sorted(zahlen.items())) or "keine"))
                    else:
                        fehl(t["schw_nichts"] % (nachher * 100))
            except Exception as fehler:
                fehl(t["schw_fehler"] % fehler)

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
                ok(t["pdf_sichtbar"])
            else:
                fehl(t["pdf_sichtbar_fehlt"])
            if "GEHEIM" in text.upper():
                fehl(t["pdf_geheim_drin"])
            else:
                ok(t["pdf_geheim_raus"])
    except ImportError:
        pass  # PyMuPDF fehlt; das meldet die Abhängigkeitsprüfung unten.
    except Exception as fehler:
        fehl(t["pdf_fehler"] % fehler)

    # Abhängigkeiten, die im Paket fehlen könnten
    for modul, name in (("PIL", t["modul_bild"]), ("fitz", t["modul_pdf"]),
                            ("certifi", t["modul_zert"])):
        try:
            __import__(modul)
            ok(t["modul_da"] % name)
        except Exception:
            fehl(t["modul_fehlt"] % name)

    # Sprachen (14.12.2026): Julius — »der öffnen dialog ist sprachlich chaotisch und
    # der selbsttest findet das nicht«. Der Systemdialog folgt der macOS-Sprache der
    # App, die Oberfläche der Wahl im Programm. Weichen sie ab, ist der Dialog gemischt.
    try:
        from .einstellungen import lade_einstellungen
        from .gui import TEXTE
        sprachen = ("de", "en", "fr", "es", "it", "pt", "ja", "zh")
        from .selbsttest_texte import TEXTE as ST_TEXTE
        if "de" in TEXTE:
            unvollstaendig = [c for c in sprachen
                              if c not in TEXTE or set(TEXTE[c]) != set(TEXTE["de"])
                              or c not in ST_TEXTE
                              or set(ST_TEXTE[c]) != set(ST_TEXTE["de"])]
            if unvollstaendig:
                fehl(t["spr_unvoll"] % ", ".join(unvollstaendig))
            else:
                ok(t["spr_ok"])
        if platform.system() == "Darwin":
            gewaehlt = str(lade_einstellungen().get("sprache", "") or "")
            if gewaehlt in sprachen:
                import re
                import subprocess
                kennung = "de.julius-k.text-schwaerzen-rechner"

                def _lies(argumente: list[str]) -> str:
                    """Erste Sprache aus `defaults read …`."""
                    try:
                        aus = subprocess.run(["defaults"] + argumente,
                                             capture_output=True, text=True, timeout=5)
                    except Exception:
                        return ""
                    treffer = re.search(r"[\"']?([a-z]{2})(?:[-_][A-Za-z]{2})?[\"']?",
                                        aus.stdout or "")
                    return treffer.group(1) if treffer else ""

                eigene = _lies(["read", kennung, "AppleLanguages"])
                system = _lies(["read", "-g", "AppleLanguages"])
                dialog = eigene or system
                from .einstellungen import startsprache
                start = startsprache()
                if start and start != gewaehlt:
                    fehl(t["start_falsch"] % (start, gewaehlt))
                elif start:
                    ok(t["start_ok"] % start)
                if dialog and dialog != gewaehlt:
                    fehl(t["dialog_gemischt"] % (dialog, gewaehlt))
                elif dialog:
                    ok(t["dialog_passt"] % dialog)
                if getattr(sys, "frozen", False):
                    import plistlib
                    try:
                        plist = Path(sys.executable).resolve().parents[1] / "Info.plist"
                        with plist.open("rb") as fh:
                            daten = plistlib.load(fh)
                        vorhanden = set(daten.get("CFBundleLocalizations", []) or [])
                        fehlend = [c for c in sprachen if c not in vorhanden]
                        if fehlend:
                            fehl(t["buendel_fehlt"] % ", ".join(fehlend))
                        else:
                            ok(t["buendel_ok"])
                    except Exception as fehler:
                        fehl(t["buendel_fehler"] % fehler)
    except Exception as fehler:
        fehl(t["sprpr_fehler"] % fehler)

    zeilen.append("")
    zeilen.append(t["ergebnis_ok"] if not befunde else t["ergebnis_fehler"] % befunde)
    _BEFUNDE = befunde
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
    return 0 if _BEFUNDE == 0 else 1


if __name__ == "__main__":
    sys.exit(haupt())
