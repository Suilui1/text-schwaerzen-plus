"""Einstiegspunkt für das gepackte Programm (PyInstaller).

Ohne diese Datei kennt PyInstaller den Startpunkt nicht: `python -m textschwaerzen`
funktioniert nur in der Entwicklung.
"""
import sys

from textschwaerzen.__main__ import befehlszeile_sicher, starte_oberflaeche

if __name__ == "__main__":
    # --selbsttest (4.12.2026): Der Selbsttest soll auch im gepackten Programm ohne
    # Fenster laufen — sonst läßt er sich weder messen noch prüfen.
    if len(sys.argv) > 1 and sys.argv[1] == "--selbsttest":
        from textschwaerzen.selbsttest import haupt
        sys.exit(haupt())
    if len(sys.argv) > 1 and sys.argv[1] in ("--bild", "--pdf", "--text", "--help", "-h"):
        sys.exit(befehlszeile_sicher(sys.argv[1:]))
    # Zertifikatsliste früh in den Speicher lesen (15.12.2026): Die Update-Prüfung
    # scheiterte sonst, wenn der PyInstaller-Ordner (_MEI) beim Klick nicht mehr da war.
    from textschwaerzen.aktualisierung import zertifikate_beim_start_laden
    zertifikate_beim_start_laden()
    # Systemdialoge (Dateiauswahl) folgen der macOS-Sprache der App — vor dem
    # Fenster setzen, damit sie zur gewählten Oberflächensprache paßt.
    from textschwaerzen.einstellungen import (lies_apple_sprache, setze_apple_sprache,
                                              setze_startsprache, starte_neu)
    # Die Sprache, mit der dieser Prozeß gestartet ist — AppKit liest sie nur dann.
    setze_startsprache(lies_apple_sprache())
    # Weicht die gespeicherte App-Sprache von der macOS-Sprache ab, einmal neu
    # starten — sonst bliebe der Systemdialog in der alten Sprache (14.12.2026).
    # Der zweite Start trägt --sprache-gesetzt und startet nicht noch einmal.
    if (setze_apple_sprache() and "--sprache-gesetzt" not in sys.argv
            and starte_neu()):
        # Dem neuen Start einen Moment Zeit geben, bevor dieser Prozeß endet.
        import time
        time.sleep(1.0)
        sys.exit(0)
    sys.exit(starte_oberflaeche())
