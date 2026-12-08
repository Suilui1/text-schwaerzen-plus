"""Texterkennung mit Tesseract — Wort für Wort, mit Lage im Bild.

Warum Tesseract (24.11.2026): Die macOS-Fassung nutzt Apples Vision. Das gibt es nur auf
Apple-Rechnern. Für Windows und Linux wurde gemessen: Tesseract 5.5.4 mit der deutschen
Sprachdatei las 24 von 24 Umlautwörtern richtig (Ärger, Änderung, Öffnung, Größe, Straße,
Fußgänger, süß, natürlich …) und liefert über die TSV-Ausgabe die Lage jedes Wortes.
"""
from __future__ import annotations

import os
import shutil
import json
import platform
import subprocess
from dataclasses import dataclass
from pathlib import Path

from PIL import Image


@dataclass
class Wort:
    """Ein erkanntes Wort mit seiner Lage im Bild (Ursprung links oben, Bildpunkte)."""
    text: str
    links: int
    oben: int
    breite: int
    hoehe: int
    sicherheit: float = 0.0

    @property
    def rechts(self) -> int:
        """Rechter Rand des Wortes in Bildpunkten."""
        return self.links + self.breite

    @property
    def unten(self) -> int:
        """Unterer Rand des Wortes in Bildpunkten."""
        return self.oben + self.hoehe


class TesseractFehlt(RuntimeError):
    """Die Texterkennung (tesseract) fehlt oder läßt sich nicht starten."""
    pass


def tesseract_pfad() -> str:
    """Erst neben dem Programm suchen (mitgeliefert), dann im System.

    Beim gepackten Programm liegt Tesseract im Ordner `tesseract` daneben — dann muss der
    Nutzer nichts installieren. Auf Linux ist es meist schon im System (apt).
    """
    import os
    import sys

    if getattr(sys, "frozen", False):
        basis = Path(sys.executable).parent
    else:
        basis = Path(__file__).resolve().parent.parent
    # Im gepackten Programm liegt tessdata IM Bündel (PyInstaller: sys._MEIPASS).
    # Am 29.11.2026 ergab die Suche sonst nichts, obwohl die Dateien mitgeliefert werden —
    # sie wurden schlicht nie benutzt. Jetzt wird TESSDATA_PREFIX auch dort gesetzt.
    mitgeliefert = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        mitgeliefert.append(Path(meipass) / "tessdata")
    mitgeliefert.append(basis / "tessdata")
    mitgeliefert.append(basis.parent / "tessdata")
    kandidaten = [basis / "tesseract" / "tesseract.exe", basis / "tesseract" / "tesseract",
                  basis / "tesseract" / "bin" / "tesseract.exe"]
    for kandidat in kandidaten:
        if kandidat.exists():
            tessdata = kandidat.parent / "tessdata"
            if not tessdata.exists():
                tessdata = basis / "tessdata"
            if tessdata.exists():
                os.environ.setdefault("TESSDATA_PREFIX", str(tessdata))
            return str(kandidat)

    # HIER NICHT TESSDATA_PREFIX SETZEN (1.12.2026). Das war die Ursache: Im Bündel
    # liegt ein tessdata-Ordner mit NUR deu.traineddata. Wurde TESSDATA_PREFIX darauf
    # gesetzt, während das SYSTEM-Tesseract benutzt wird, fand tesseract seine übrigen
    # Dateien (eng, configs) nicht mehr und brach ab — die App schwärzte NICHTS und
    # meldete »nichts Sensibles gefunden«. GEMESSEN: Mac-Bündel 2.10.28, 0 veränderte
    # Bildpunkte; dieselbe Quelle mit System-Tesseract ohne diesen Eingriff: 153.561.
    # Nur wenn ein MITGELIEFERTES tesseract benutzt wird, darf der Pfad gesetzt werden
    # (das geschieht oben in der Kandidaten-Schleife).
    pfad = shutil.which("tesseract")
    if not pfad:
        raise TesseractFehlt(
            "Tesseract wurde nicht gefunden. Installation:\n"
            "  macOS:   brew install tesseract\n"
            "  Windows: https://github.com/UB-Mannheim/tesseract/wiki\n"
            "  Linux:   apt install tesseract-ocr tesseract-ocr-deu"
        )
    return pfad


def _umgebung() -> dict:
    """Umgebung für fremde Programme (Tesseract, Vision-Helfer).

    Anlaß 5.12.2026 (auf Ubuntu gemessen): Im PyInstaller-Paket setzt der Starter
    LD_LIBRARY_PATH auf seine entpackten Bibliotheken. Ein damit gestartetes
    SYSTEM-Tesseract kann an fremden Bibliotheken scheitern — und die App meldete dann
    still »nichts Sensibles gefunden«. Deshalb starten fremde Programme ohne diese Pfade.
    """
    umgebung = dict(os.environ)
    for name in ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH", "DYLD_FRAMEWORK_PATH",
                 "DYLD_LIBRARY_PATH_FRAMEWORKS"):
        umgebung.pop(name, None)
    return umgebung


def vision_helfer() -> str | None:
    """Liegt der Vision-Helfer bereit? (macOS; im Paket mitgeliefert)

    Anlaß 4.12.2026: Auf dem Mac braucht die Rechner-Fassung sonst Tesseract — das ist auf
    einem frischen Mac nicht vorhanden und ohne Homebrew nicht installierbar. Apple Vision
    ist im System, erkennt Deutsch und Englisch und liefert Wortkästen; der Helfer
    (werkzeuge/ocr_bild.swift) gibt sie als JSON aus.
    """
    import sys

    if platform.system() != "Darwin":
        return None
    kandidaten: list[Path] = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        kandidaten.append(Path(meipass) / "vision-ocr")
    if getattr(sys, "frozen", False):
        basis = Path(sys.executable).parent
        kandidaten += [basis / "vision-ocr", basis.parent / "vision-ocr"]
    else:
        hier = Path(__file__).resolve().parent.parent
        kandidaten += [hier / "vorlage" / "vision-ocr",
                       hier / "werkzeuge" / "bin" / "ocr_bild",
                       hier.parent / "werkzeuge" / "bin" / "ocr_bild"]
    for pfad in kandidaten:
        if pfad.exists() and os.access(pfad, os.X_OK):
            return str(pfad)
    return None


def _erkenne_mit_vision(helfer: str, bildpfad: Path) -> list[Wort]:
    """Wortkästen von Apple Vision in das Format der App umrechnen."""
    from PIL import Image

    lauf = subprocess.run([helfer, "--worte", str(bildpfad)], capture_output=True,
                          env=_umgebung())
    if lauf.returncode != 0:
        meldung = lauf.stderr.decode("utf-8", errors="replace").strip()
        raise TesseractFehlt("Die Texterkennung (Vision) ist gescheitert: %s"
                             % (meldung[:300] or "keine Meldung"))
    with Image.open(bildpfad) as bild:
        breite, hoehe = bild.size
    woerter: list[Wort] = []
    for zeile in lauf.stdout.decode("utf-8", errors="replace").splitlines():
        try:
            daten = json.loads(zeile)
        except Exception:
            continue
        text = str(daten.get("text", "")).strip()
        if not text:
            continue
        x = float(daten.get("x", 0)); y = float(daten.get("y", 0))
        w = float(daten.get("w", 0)); h = float(daten.get("h", 0))
        woerter.append(Wort(
            text=text,
            links=int(round(x * breite)),
            oben=int(round((1.0 - y - h) * hoehe)),
            breite=max(1, int(round(w * breite))),
            hoehe=max(1, int(round(h * hoehe))),
            sicherheit=1.0,
        ))
    return woerter


def erkenne_worte(bildpfad: Path | str, sprache: str = "deu", psm: int = 3) -> list[Wort]:
    """Erkennt alle Wörter eines Bildes samt Lage (Pixel, Ursprung links oben)."""
    bildpfad = Path(bildpfad)
    # macOS zuerst mit Vision (4.12.2026) — kein Tesseract nötig.
    helfer = vision_helfer()
    if helfer and not shutil.which("tesseract"):
        return _erkenne_mit_vision(helfer, bildpfad)
    lauf = subprocess.run(
        [tesseract_pfad(), str(bildpfad), "stdout", "-l", sprache, "--psm", str(psm), "tsv"],
        capture_output=True, env=_umgebung(),
    )
    if lauf.returncode != 0:
        # NICHT STILL LEER ZURÜCKGEBEN (1.12.2026). Genau das war der Fehler: Im
        # Mac-Bündel fand Tesseract seine Sprachdatei nicht, das Programm schwärzte
        # NICHTS und meldete trotzdem »nichts Sensibles gefunden« — im Fenster ohne
        # Konsole war kein Wort davon zu sehen. Jetzt wird der Grund gemeldet.
        meldung = lauf.stderr.decode("utf-8", errors="replace").strip()
        raise TesseractFehlt(
            "Die Texterkennung ist gescheitert (Tesseract, Rückgabe %d).\n%s"
            % (lauf.returncode, meldung[:400] or "(keine Meldung von Tesseract)")
        )
    # Tesseract schreibt bei Fehlern auch Bilddaten nach stderr — deshalb Bytes lesen und
    # mit errors="replace" entschlüsseln (am 24.11.2026 gab es hier einen UnicodeDecodeError).
    ausgabe = lauf.stdout.decode("utf-8", errors="replace")
    woerter: list[Wort] = []
    for zeile in ausgabe.splitlines()[1:]:
        felder = zeile.split("\t")
        if len(felder) < 12:
            continue
        try:
            ebene = int(felder[0])
            if ebene != 5:            # 5 = Wortebene
                continue
            text = felder[11].strip()
            if not text:
                continue
            woerter.append(Wort(
                text=text,
                links=int(felder[6]), oben=int(felder[7]),
                breite=int(felder[8]), hoehe=int(felder[9]),
                sicherheit=float(felder[10]),
            ))
        except (ValueError, IndexError):
            continue
    return woerter


def _zeilen_aus_woertern(woerter: list[Wort]) -> list[Wort]:
    """Wörter zu Zeilen zusammenfassen (gleiche Höhe, ähnliche Mitte)."""
    zeilen: list[list[Wort]] = []
    for wort in sorted(woerter, key=lambda w: (w.oben, w.links)):
        mitte = wort.oben + wort.hoehe / 2
        for gruppe in zeilen:
            m = gruppe[0].oben + gruppe[0].hoehe / 2
            if abs(mitte - m) <= max(6, wort.hoehe * 0.6):
                gruppe.append(wort)
                break
        else:
            zeilen.append([wort])
    ergebnis: list[Wort] = []
    for gruppe in zeilen:
        gruppe.sort(key=lambda w: w.links)
        links = min(w.links for w in gruppe)
        oben = min(w.oben for w in gruppe)
        rechts = max(w.links + w.breite for w in gruppe)
        unten = max(w.oben + w.hoehe for w in gruppe)
        ergebnis.append(Wort(text=" ".join(w.text for w in gruppe), links=links, oben=oben,
                             breite=max(1, rechts - links), hoehe=max(1, unten - oben),
                             sicherheit=1.0))
    return ergebnis


def erkenne_zeilen(bildpfad: Path | str, sprache: str = "deu") -> list[Wort]:
    """Erkennt Textzeilen statt Wörter — nötig für die Regeln (Mail, Name, Code …)."""
    bildpfad = Path(bildpfad)
    # macOS mit Vision (4.12.2026): Wörter erkennen und zu Zeilen fügen.
    helfer = vision_helfer()
    if helfer and not shutil.which("tesseract"):
        return _zeilen_aus_woertern(_erkenne_mit_vision(helfer, bildpfad))
    lauf = subprocess.run(
        [tesseract_pfad(), str(bildpfad), "stdout", "-l", sprache, "--psm", "3", "tsv"],
        capture_output=True, env=_umgebung(),
    )
    if lauf.returncode != 0:
        # NICHT still leer zurückgeben (5.12.2026): Genau das ließ die App auf Ubuntu
        # »nichts Sensibles gefunden« melden, obwohl Tesseract scheiterte. Jetzt mit Grund.
        meldung = lauf.stderr.decode("utf-8", errors="replace").strip()
        raise TesseractFehlt(
            "Die Texterkennung ist gescheitert (Tesseract, Rückgabe %d).\n%s"
            % (lauf.returncode, meldung[:400] or "(keine Meldung von Tesseract)"))
    zeilen: dict[tuple[int, int, int], list[Wort]] = {}
    for zeile in lauf.stdout.decode("utf-8", errors="replace").splitlines()[1:]:
        felder = zeile.split("\t")
        if len(felder) < 12:
            continue
        try:
            int(felder[0])
            text = felder[11].strip()
            if not text:
                continue
            schluessel = (int(felder[2]), int(felder[3]), int(felder[4]))
            zeilen.setdefault(schluessel, []).append(Wort(
                text=text, links=int(felder[6]), oben=int(felder[7]),
                breite=int(felder[8]), hoehe=int(felder[9]),
                sicherheit=float(felder[10]) if felder[10] not in ("-1", "") else 0.0,
            ))
        except (ValueError, IndexError):
            continue
    ergebnis: list[Wort] = []
    for teile in zeilen.values():
        teile.sort(key=lambda w: w.links)
        links = min(w.links for w in teile)
        oben = min(w.oben for w in teile)
        rechts = max(w.rechts for w in teile)
        unten = max(w.unten for w in teile)
        ergebnis.append(Wort(
            text=" ".join(w.text for w in teile),
            links=links, oben=oben, breite=rechts - links, hoehe=unten - oben,
            sicherheit=sum(w.sicherheit for w in teile) / len(teile),
        ))
    ergebnis.sort(key=lambda w: (w.oben, w.links))
    return ergebnis


def bildgroesse(bildpfad: Path | str) -> tuple[int, int]:
    """Breite und Höhe eines Bildes in Bildpunkten."""
    with Image.open(bildpfad) as bild:
        return bild.size
