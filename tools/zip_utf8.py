#!/usr/bin/env python3
"""Packt einen Ordner als ZIP — Dateinamen mit Umlauten RICHTIG kodiert.

Anlaß 30.11.2026: Julius — »name der app ist ohne umlaut«. Die EXE heißt seit 2.10.18
»Text schwärzen.exe«; `Compress-Archive` in PowerShell schrieb den Umlaut als UTF-8-Bytes,
setzte aber das UTF-8-Kennzeichen im ZIP nicht. Am Paket gemessen: der Eintrag hieß
»Text schwÃ¤rzen.exe« — beim Entpacken unter Windows also wieder kaputt.
Python schreibt UTF-8-Namen MIT Kennzeichen (Bit 11); Entpacker zeigen dann »Text schwärzen«.

Anlaß 15.12.2026: Die macOS-ZIPs der 2.10.99 ließen sich nicht starten (»No module named
'_struct'«). `zipfile.write()` folgt Symlinks: Aus `python3.12 -> python3__dot__12` wurde
nichts, aus `Python -> Python.framework/Versions/3.12/Python` eine gewöhnliche Datei. Im
ZIP fehlten damit die Symlinks, die die App beim Start braucht. Symlinks werden jetzt als
Symlinks gespeichert.

Aufruf:  python3 tools/zip_utf8.py QUELLORDNER ZIELDATEI
"""
from __future__ import annotations

import os
import stat
import sys
import zipfile
from pathlib import Path


def packen(quelle: Path, ziel: Path) -> int:
    quelle = Path(quelle)
    ziel = Path(ziel)
    if not quelle.is_dir():
        print("FEHLER: %s ist kein Ordner" % quelle)
        return 2
    ziel.unlink(missing_ok=True)
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for datei in sorted(quelle.rglob("*")):
            if datei.is_symlink():
                # Nicht dem Ziel folgen: Die App braucht den Link im Bündel.
                info = zipfile.ZipInfo(datei.relative_to(quelle).as_posix())
                info.create_system = 3          # Unix, damit Entpacker den Link erkennen
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                z.writestr(info, os.readlink(datei))
                continue
            if datei.is_dir():
                continue
            z.write(datei, datei.relative_to(quelle).as_posix())
    # Gegenprobe im selben Lauf: Namen mit Umlaut müssen sauber zurückkommen,
    # sonst ist der Umlaut doppelt kodiert (das war der Fehler von Compress-Archive).
    with zipfile.ZipFile(ziel) as z:
        namen = [i.filename for i in z.infolist()]
    kaputt = [n for n in namen if "Ã" in n or "Â" in n]
    print("geschrieben: %s · %d Einträge" % (ziel, len(namen)))
    for n in namen:
        if "schw" in n.lower() or "Text" in n:
            print("   ", n)
    if kaputt:
        print("FEHLER: doppelt kodierter Umlaut in: %s" % kaputt[:3])
        return 1
    return 0


def main() -> int:
    if len(sys.argv) != 3:
        print("Aufruf: %s QUELLORDNER ZIELDATEI" % sys.argv[0])
        return 2
    return packen(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    raise SystemExit(main())
