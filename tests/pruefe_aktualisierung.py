"""Prüft den Weg „neue Fassung holen und ablegen" (Julius' Wahl 4b).

Anlaß (29.11.2026): Bis dahin öffnete der Hinweis-Knopf nur die Veröffentlichungsseite. Julius
wollte, daß die App das Paket selbst herunterlädt und ablegt — getauscht wird von Hand.
Geprüft wird ohne Netz:

  1. Entpacken einer ZIP in einen Zielordner (Datei liegt danach an der richtigen Stelle).
  2. Schutz gegen „..": ein bösartiger Eintrag wird übergangen.
  3. Die passende Datei wird je System gewählt (windows/macos/linux, nicht „alle-systeme").
  4. Ein unbekanntes Paket führt zu einer klaren Meldung, nicht zu einem Absturz.
  5. Der Zielordner trägt die Fassung im Namen (Text-schwaerzen-<Fassung>).

Aufruf:  python3 tests/pruefe_aktualisierung.py
"""
from __future__ import annotations

import sys
import tempfile
import zipfile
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

def pruefe(ok: bool, was: str) -> None:
    print("  %-5s %s" % ("ok" if ok else "FEHLT", was))
    if not ok:
        befunde.append(was)


def main() -> int:
    from textschwaerzen import aktualisierung as a

    with tempfile.TemporaryDirectory() as ordner:
        ordner = Path(ordner)

        # 1. Sauberes ZIP
        paket = ordner / "Text-schwaerzen-windows.zip"
        with zipfile.ZipFile(paket, "w") as z:
            z.writestr("Text-schwaerzen/start.txt", "hallo")
        ziel = ordner / "ziel"
        a.entpacke(paket, ziel)
        pruefe((ziel / "Text-schwaerzen" / "start.txt").exists(),
               "ZIP wird in den Zielordner entpackt")

        # 2. Bösartiger Eintrag
        boese = ordner / "boese.zip"
        with zipfile.ZipFile(boese, "w") as z:
            z.writestr("../../ausserhalb.txt", "weg")
            z.writestr("ok.txt", "gut")
        ziel2 = ordner / "ziel2"
        a.entpacke(boese, ziel2)
        pruefe(not (ordner.parent.parent / "ausserhalb.txt").exists(),
               "Eintrag mit '..' wird nicht geschrieben")
        pruefe((ziel2 / "ok.txt").exists(), "harmloser Eintrag wird geschrieben")

        # 3. Auswahl je System
        assets = [{"name": "Text-schwaerzen-alle-systeme.zip"},
                  {"name": "Text-schwaerzen-windows.zip"},
                  {"name": "Text-schwaerzen-macos-rechner.zip"},
                  {"name": "Text-schwaerzen-macos.dmg"},
                  {"name": "Text-schwaerzen-linux.tar.gz"},
                  {"name": "Text-schwaerzen-linux.deb"},
                  {"name": "Text-schwaerzen-android.apk"}]
        for system, erwartet in (("windows", "Text-schwaerzen-windows.zip"),
                                 ("macos", "Text-schwaerzen-macos-rechner.zip"),
                                 ("linux", "Text-schwaerzen-linux.tar.gz")):
            gewaehlt = a.finde_archiv(assets, system)
            pruefe(gewaehlt is not None and gewaehlt["name"] == erwartet,
                   "%s bekommt %s" % (system, erwartet))
        pruefe(a.finde_archiv([{"name": "Text-schwaerzen-alle-systeme.zip"}], "windows") is None,
               "Sammelpaket wird nicht gewählt")

        # 4. Unbekanntes Paket
        kaputt = ordner / "kaputt.bin"
        kaputt.write_bytes(b"kein Paket")
        try:
            a.entpacke(kaputt, ordner / "ziel3")
            pruefe(False, "unbekanntes Paket meldet einen Fehler")
        except ValueError as fehler:
            pruefe("Unbekanntes Paket" in str(fehler), "unbekanntes Paket meldet einen Fehler")

        # 5. Zielordner
        weg = a.ziel_ordner("2.10.7")
        pruefe(weg.name == "Text-schwaerzen-2.10.7", "Zielordner trägt die Fassung (%s)" % weg.name)

        # 6. Installer-Auswahl nach Architektur (13.12.2026): Die macOS-DMG ist
        # arm64; auf dem Intel-Mac gehört dort das Intel-ZIP hin.
        inst_assets = [{"name": "Text-schwaerzen-macos.dmg"},
                       {"name": "Text-schwaerzen-Plus-macos-intel.zip"}]
        alte_machine = a.platform.machine
        try:
            a.platform.machine = lambda: "x86_64"
            gewaehlt = a.finde_installer(inst_assets, "macos")
            pruefe(gewaehlt is not None and gewaehlt["name"].endswith("macos-intel.zip"),
                   "Intel-Mac bekommt das Intel-ZIP")
            a.platform.machine = lambda: "arm64"
            gewaehlt = a.finde_installer(inst_assets, "macos")
            pruefe(gewaehlt is not None and gewaehlt["name"].endswith(".dmg"),
                   "Apple-Silicon-Mac bekommt die DMG")
        finally:
            a.platform.machine = alte_machine

        # 7. Intel-ZIP wirklich installieren (nur auf macOS, mit ditto -xk)
        if a.plattform() == "macos":
            quelle = ordner / "Text schwärzen Plus.app"
            (quelle / "Contents" / "MacOS").mkdir(parents=True)
            exe = quelle / "Contents" / "MacOS" / "Text-schwaerzen-Plus"
            exe.write_text("#!/bin/sh\necho test\n", encoding="utf-8")
            exe.chmod(0o755)
            (quelle / "Contents" / "Info.plist").write_text("<plist/>", encoding="utf-8")
            ziel_app = ordner / "Ziel.app"
            ziel_app.mkdir()
            (ziel_app / "alt.txt").write_text("alt", encoding="utf-8")
            ok, wohin = a.app_ersetzen(quelle, ziel_app)
            pruefe(ok and Path(wohin) == ziel_app and (ziel_app / "Contents" / "Info.plist").exists(),
                   "app_ersetzen legt die neue App ins Ziel")
            pruefe(not (ziel_app / "alt.txt").exists(), "alte App wurde ersetzt")
            paket_zip = ordner / "Text-schwaerzen-Plus-macos-intel.zip"
            with zipfile.ZipFile(paket_zip, "w") as z:
                for datei in quelle.rglob("*"):
                    if datei.is_file():
                        z.write(datei, datei.relative_to(ordner))
            alte_ziel = a.ziel_app
            try:
                a.ziel_app = lambda: ziel_app
                ok, weg = a.installiere(paket_zip, ordner / "ziel-intel")
            finally:
                a.ziel_app = alte_ziel
            pruefe(ok and weg.startswith("app-ersetzt:"), "Intel-ZIP wird installiert")
            pruefe((ziel_app / "Contents" / "MacOS" / "Text-schwaerzen-Plus").exists(),
                   "App aus dem ZIP liegt im Ziel")

        # 8. Neustart-Umgebung (15.12.2026, M4 nach Update 2.10.97)
        # Die neue Instanz erbte `_PYI_APPLICATION_HOME_DIR` der alten und versuchte,
        # Python aus deren _MEI-Ordner zu laden — der beim Beenden verschwand.
        import os
        merker = {k: os.environ.get(k) for k in ("_PYI_APPLICATION_HOME_DIR",
                                                 "_PYI_ARCHIVE_FILE",
                                                 "_PYI_PARENT_PROCESS_LEVEL",
                                                 "_MEIPASS")}
        try:
            os.environ["_PYI_APPLICATION_HOME_DIR"] = "/tmp/alt/_MEIalt"
            os.environ["_PYI_ARCHIVE_FILE"] = "/tmp/alt/app"
            os.environ["_PYI_PARENT_PROCESS_LEVEL"] = "0"
            os.environ["_MEIPASS"] = "/tmp/alt/_MEIalt"
            umgebung = a.umgebung_ohne_pyinstaller()
            pruefe(not any(k.startswith("_PYI_") or k.startswith("_MEI")
                           for k in umgebung) and "PATH" in umgebung,
                   "Neustart-Umgebung ohne PyInstaller-Pfade")
        finally:
            for k, v in merker.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

        # 9. starte_neu gibt die bereinigte Umgebung an `open` weiter.
        import subprocess
        import threading
        alt_popen, alt_timer, alt_platform = (subprocess.Popen, threading.Timer,
                                              sys.platform)
        gerufen: dict = {}

        class SofortTimer:
            def __init__(self, _verzoegerung, funktion):
                self.funktion = funktion

            def start(self):
                self.funktion()

        def fake_popen(args, **kw):
            gerufen["args"] = args
            gerufen["env"] = kw.get("env")
            return None

        try:
            sys.platform = "darwin"
            subprocess.Popen = fake_popen
            threading.Timer = SofortTimer
            os.environ["_PYI_APPLICATION_HOME_DIR"] = "/tmp/alt/_MEIalt"
            a.starte_neu("/tmp/probe.app")
            pruefe(gerufen.get("args", [])[:2] == ["open", "-n"]
                   and "_PYI_APPLICATION_HOME_DIR" not in (gerufen.get("env") or {}),
                   "starte_neu reicht keine _PYI-Umgebung an open weiter")
            gerufen.clear()
            sys.platform = "win32"
            os.environ["_PYI_APPLICATION_HOME_DIR"] = "/tmp/alt/_MEIalt"
            a.starte_neu("C:/probe/Text.exe")
            pruefe(gerufen.get("args") == ["C:/probe/Text.exe"]
                   and "_PYI_APPLICATION_HOME_DIR" not in (gerufen.get("env") or {}),
                   "starte_neu (Windows) reicht keine _PYI-Umgebung weiter")
        finally:
            subprocess.Popen, threading.Timer, sys.platform = (alt_popen, alt_timer,
                                                               alt_platform)
            for k, v in merker.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

        # 9b. Windows: Das Warteskript bekommt keine _PYI-Umgebung (16.12.2026).
        # Die alte App gab sie über cmd an Installer und neue EXE weiter; die onefile-
        # Fassung suchte dann Python im alten, gelöschten _MEI-Ordner.
        gerufen.clear()
        skript = Path(tempfile.gettempdir()) / "text-schwaerzen-neustart.bat"
        vorher_da = skript.exists()
        vorher_inhalt = skript.read_bytes() if vorher_da else b""
        try:
            sys.platform = "win32"
            subprocess.Popen = fake_popen
            os.environ["_PYI_APPLICATION_HOME_DIR"] = "/tmp/alt/_MEIalt"
            ok, weg = a.installiere(ordner / "probe-setup.exe", ordner / "ziel")
            pruefe(ok and weg == "installer",
                   "Windows-Setup wird über das Warteskript gestartet")
            pruefe("_PYI_APPLICATION_HOME_DIR" not in (gerufen.get("env") or {}),
                   "Warteskript bekommt keine _PYI-Umgebung")
        finally:
            if vorher_da:
                skript.write_bytes(vorher_inhalt)
            else:
                skript.unlink(missing_ok=True)
            subprocess.Popen = alt_popen
            sys.platform = alt_platform
            for k, v in merker.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

        # 10. Zertifikate beim Start (15.12.2026, 2.10.95: Update-Prüfung meldete
        # einen fehlenden _MEI-Ordner als GitHub-Fehler).
        import ssl
        import importlib.util
        hat_certifi = importlib.util.find_spec("certifi") is not None
        a.zertifikate_beim_start_laden()
        if hat_certifi:
            pruefe(bool(a._ZERTIFIKAT) and len(a._ZERTIFIKAT) > 1000,
                   "Zertifikatsliste beim Start geladen")
        else:
            print("  --    certifi nicht installiert — Systemzertifikate, Vorratsprüfung "
                  "übersprungen")
        pruefe(isinstance(a.zertifikats_kontext(), ssl.SSLContext),
               "SSL-Kontext aus dem Vorrat")
        gui_quelle = (WURZEL / "textschwaerzen" / "gui.py").read_text(encoding="utf-8")
        start_quelle = (WURZEL / "start.py").read_text(encoding="utf-8")
        pruefe("import certifi" not in gui_quelle,
               "Update-Prüfung importiert certifi nicht erst beim Klick")
        pruefe("zertifikate_beim_start_laden" in start_quelle,
               "Programmstart lädt die Zertifikatsliste")

    print()
    if befunde:
        print("%d Befund(e):" % len(befunde))
        for zeile in befunde:
            print("  · " + zeile)
        return 1
    print("Herunterladen und Ablegen arbeitet wie gewählt (4b)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
