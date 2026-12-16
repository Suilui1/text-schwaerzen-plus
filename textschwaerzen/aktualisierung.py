"""Neue Fassung holen und einsetzen.

Julius' Wahl am 29.11.2026 war „4b": herunterladen und ablegen, von Hand tauschen. Am
5.12.2026 hat er es geändert (»komfortables update verhalten«, »das baue so«): Seit 2.10.74
setzt sich die Fassung selbst ein —

  · macOS: DMG still einhängen, App mit ditto kopieren, aushängen, neu starten.
  · Windows: Warteskript beendet die App, startet den Installer, startet danach neu.
  · Linux: das neue Paket entpacken, die neue Fassung startet aus ihrem Ordner.

Der alte Weg (Finder/Installer öffnen, Nutzer zieht selbst) bleibt als Rückfallweg, wenn
das stille Einsetzen scheitert.

Die Bausteine hier sind absichtlich ohne Fenster und ohne Netz-Abfrage im Test prüfbar:
`entpacke()`, `passt_zur_plattform()`, `ziel_ordner()` und `app_aus_dmg_installieren()`.
"""
from __future__ import annotations

import os
import platform
import shutil
import tarfile
import tempfile
import zipfile
from pathlib import Path

SEITE = "https://github.com/Suilui1/text-schwaerzen-plus/releases"


_ZERTIFIKAT: bytes | None = None


def zertifikate_beim_start_laden() -> None:
    """Die mitgelieferte Zertifikatsliste früh in den Speicher holen.

    Anlaß 14.12.2026 (2.10.95 auf Julius' Rechner): Der PyInstaller-Ordner `_MEI…`
    war später verschwunden; beim Klick auf »Auf Update prüfen« scheiterte der erst
    dann geladene certifi-Import mit einer fehlenden `base_library.zip` — und die
    Meldung schob es auf GitHub. Jetzt werden die Zertifikate beim Start gelesen und
    liegen als Bytes bereit; die Update-Prüfung braucht dann certifi nicht mehr zu
    importieren.
    """
    global _ZERTIFIKAT
    try:
        import certifi
        _ZERTIFIKAT = Path(certifi.where()).read_bytes()
    except Exception:
        _ZERTIFIKAT = None


def zertifikats_kontext():
    """SSL-Kontext mit den beim Start gelesenen Zertifikaten (Rückfall: System)."""
    import ssl
    if _ZERTIFIKAT:
        try:
            return ssl.create_default_context(cadata=_ZERTIFIKAT.decode("ascii", "ignore"))
        except Exception:
            pass
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def umgebung_ohne_pyinstaller() -> dict:
    """Umgebung für einen Neustart — ohne die Extraktionspfade des laufenden Pakets.

    Anlaß 15.12.2026 (Julius' M4, Text 2.10.97): Die alte App startet die neue über
    `open -n`; dabei wird ihre Umgebung vererbt, auch `_PYI_APPLICATION_HOME_DIR`.
    Die neue Instanz versucht dann, Python aus dem `_MEI`-Ordner der alten zu laden,
    der beim Beenden verschwindet — der Neustart scheitert mit »Failed to load Python
    shared library«. Deshalb die PyInstaller-Variablen entfernen; die neue Instanz
    entpackt sich ihren eigenen `_MEI`-Ordner.

    Windows (16.12.2026, Text 2.10.103): Derselbe Fehler beim Selbstupdate. Die alte
    App gab die Umgebung über das Warteskript an Installer und neue EXE weiter; die
    onefile-Neufassung lud Python aus dem alten _MEI-Ordner — »Failed to load Python
    DLL«. Deshalb bekommt auch das Warteskript (und der Rückfallweg) diese bereinigte
    Umgebung; seit 2.10.104 ist die Windows-Fassung außerdem onedir.
    """
    umgebung = dict(os.environ)
    for name in list(umgebung):
        if name.startswith("_PYI_") or name.startswith("_MEI"):
            umgebung.pop(name, None)
    return umgebung


def plattform() -> str:
    """windows · macos · linux — die Namen, die auch in den Dateinamen vorkommen."""
    system = platform.system().lower()
    if system.startswith("win"):
        return "windows"
    if system == "darwin":
        return "macos"
    return "linux"


def passt_zur_plattform(name: str, hier: str | None = None) -> bool:
    """Gehört diese Datei zu dieser Plattform? (z. B. Text-schwaerzen-windows.zip)"""
    hier = hier or plattform()
    klein = name.lower()
    if "alle-systeme" in klein:
        return False
    if hier == "windows":
        return "windows" in klein and klein.endswith(".zip")
    if hier == "macos":
        return "macos" in klein and klein.endswith(".zip")
    if hier == "linux":
        return "linux" in klein and (klein.endswith(".tar.gz") or klein.endswith(".deb"))
    return False


def ziel_ordner(fassung: str) -> Path:
    """Wohin das entpackte Paket kommt: Downloads, sonst der eigene Benutzerordner."""
    name = "Text-schwaerzen-%s" % fassung
    kandidaten = [Path.home() / "Downloads", Path.home() / "Desktop", Path.home()]
    for kandidat in kandidaten:
        if kandidat.is_dir() and os.access(kandidat, os.W_OK):
            return kandidat / name
    return Path(tempfile.gettempdir()) / name


def entpacke(datei: Path, ziel: Path) -> Path:
    """Entpackt ZIP oder TAR.GZ nach `ziel` und gibt den Ordner zurück.

    Schutz: Einträge mit ".." oder absolute Pfade werden übersprungen — ein Paket darf nicht
    außerhalb des Zielordners schreiben.
    """
    datei = Path(datei)
    ziel = Path(ziel)
    ziel.mkdir(parents=True, exist_ok=True)
    if zipfile.is_zipfile(datei):
        with zipfile.ZipFile(datei) as archiv:
            for eintrag in archiv.infolist():
                name = eintrag.filename
                if name.startswith("/") or ".." in Path(name).parts:
                    continue
                archiv.extract(eintrag, ziel)
    elif tarfile.is_tarfile(datei):
        with tarfile.open(datei) as archiv:
            for eintrag in archiv.getmembers():
                if eintrag.name.startswith("/") or ".." in Path(eintrag.name).parts:
                    continue
                if eintrag.issym() or eintrag.islnk():
                    continue
                archiv.extract(eintrag, ziel, filter="data")
    else:
        raise ValueError("Unbekanntes Paket: %s" % datei.name)
    return ziel


def _oeffner():
    """Ein Öffner mit der MITGELIEFERTEN Zertifikatsliste (certifi).

    Anlaß 6.12.2026 (Julius' Bildschirmfoto vom Mac): »Das Holen ist gescheitert:
    <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to
    get local issuer certificate>«. Die Abfrage der Veröffentlichungen benutzte certifi,
    das HERUNTERLADEN nicht — im gepackten Programm fehlt der Zertifikatsspeicher des
    Systems, deshalb scheiterte der Download. Geprüft wird weiter streng: es wird nur ein
    anderer Speicher benutzt, keine Prüfung abgeschaltet.
    """
    import urllib.request
    return urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=zertifikats_kontext()))


def lade(url: str, ziel: Path, fortschritt=None) -> Path:
    """Lädt eine Datei mit Fortschrittsmeldung (0…1) herunter."""
    import urllib.request

    ziel = Path(ziel)
    ziel.parent.mkdir(parents=True, exist_ok=True)
    anfrage = urllib.request.Request(url, headers={"User-Agent": "text-schwaerzen"})
    with _oeffner().open(anfrage, timeout=60) as antwort:
        gesamt = int(antwort.headers.get("Content-Length") or 0)
        gelesen = 0
        with open(ziel, "wb") as datei:
            while True:
                stueck = antwort.read(65536)
                if not stueck:
                    break
                datei.write(stueck)
                gelesen += len(stueck)
                if fortschritt and gesamt:
                    fortschritt(min(1.0, gelesen / gesamt))
    return ziel


def ordner_zeigen(pfad: Path) -> None:
    """Öffnet den Ordner im Dateimanager des Systems."""
    import subprocess
    import sys

    pfad = Path(pfad)
    if sys.platform.startswith("win"):
        os.startfile(str(pfad))          # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(pfad)])
    else:
        subprocess.Popen(["xdg-open", str(pfad)])


def finde_installer(assets: list[dict], hier: str | None = None) -> dict | None:
    """Die Datei, mit der sich das Programm AKTUALISIEREN läßt (nicht nur entpacken).

    Anlaß 2.12.2026 (Julius: »autoupdate möglich«): Bisher lud die App ein ZIP und zeigte
    danach den Ordner — der Nutzer mußte selbst ersetzen. Jetzt:
      Windows → der Installer (.exe), der sich still über die alte Fassung legt
      macOS   → die DMG, die im Finder geöffnet wird (Ziehen in »Programme«)
      Linux   → das tar.gz (wird entpackt; ein .deb bräuchte sudo)
    """
    hier = hier or plattform()
    if hier == "macos":
        intel = platform.machine().lower() in ("x86_64", "i386")
        if intel:
            for a in assets:
                name = (a.get("name") or "").lower()
                if "alle-systeme" in name:
                    continue
                if "intel" in name and name.endswith(".zip"):
                    return a
        for a in assets:
            name = (a.get("name") or "").lower()
            if "alle-systeme" in name:
                continue
            if name.endswith(".dmg"):
                return a
        return finde_archiv(assets, hier)
    for a in assets:
        name = (a.get("name") or "").lower()
        if "alle-systeme" in name:
            continue
        if hier == "windows" and name.endswith("-setup.exe"):
            return a
        if hier == "linux" and name.endswith(".tar.gz"):
            return a
    return finde_archiv(assets, hier)


def _ohne_fenster():
    """Startet einen Kindprozeß OHNE sichtbares Konsolenfenster (nur Windows).

    Anlaß 6.12.2026 (Julius: »das command fenster im hintergrund beim update stört«):
    Das Warteskript lief in einem schwarzen Fenster, das während des ganzen Updates offen
    blieb. Mit CREATE_NO_WINDOW und einer ausgeblendeten Startupinfo erscheint es nicht.
    """
    import subprocess
    flags = 0
    info = None
    if os.name == "nt":
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        try:
            info = subprocess.STARTUPINFO()
            info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            info.wShowWindow = 0  # SW_HIDE
        except Exception:
            info = None
    return flags, info


def installiere(datei: Path, ziel: Path) -> tuple[bool, str]:
    """Die geladene Datei in Gang bringen — je nach System.

    Rückgabe: (erfolg, meldung). Bei Windows startet der Installer; das Programm sollte sich
    danach beenden, weil seine Dateien ersetzt werden.
    """
    import subprocess
    import tempfile
    name = datei.name.lower()
    if name.endswith("-setup.exe"):
        # 5.12.2026: Der Installer schließt die App (/CLOSEAPPLICATIONS). Danach startet
        # er sie selbst wieder (Eintrag [Run] in tools/windows.iss) — das Warteskript
        # wartet nur auf unser Prozeßende und führt den Installer aus.
        try:
            import tempfile
            skript = Path(tempfile.gettempdir()) / "text-schwaerzen-neustart.bat"
            # WINDOWS-SELBSTUPDATE — zwei Lehren (6.12.2026, beide an Julius' Rechner):
            #  1. Der Pfad enthält »schwärzen«. cmd.exe liest Stapeldateien in der alten
            #     Codepage; der Pfad in der Datei war damit unauffindbar (»… konnte nicht
            #     gefunden werden«), und `chcp 65001` half NICHT. Deshalb steht der Pfad
            #     gar nicht mehr in der Datei: sie führt nur den Installer aus, und der
            #     Installer startet das Programm (tools/windows.iss, [Run] ohne skipifsilent).
            #  2. Das Skript lief in einem sichtbaren Konsolenfenster; es wird jetzt mit
            #     CREATE_NO_WINDOW gestartet (siehe _ohne_fenster()).
            vorlage = (
                "@echo off\r\n"
                ":warten_pid\r\n"
                'tasklist /FI "PID eq {{PID}}" 2>nul | find "{{PID}}" >nul\r\n'
                "if not errorlevel 1 (\r\n"
                "  timeout /t 1 /nobreak >nul\r\n"
                "  goto warten_pid\r\n"
                ")\r\n"
                'start "" /wait "{{DATEI}}" /SILENT /SUPPRESSMSGBOXES /NORESTART '
                "/CLOSEAPPLICATIONS\r\n"
                'del "%~f0" >nul 2>&1\r\n'
            )
            skript.write_text(
                vorlage.replace("{{PID}}", str(os.getpid()))
                       .replace("{{DATEI}}", str(datei)),
                encoding="ascii")
            flags, info = _ohne_fenster()
            subprocess.Popen(["cmd", "/c", str(skript)], close_fds=True,
                             creationflags=flags, startupinfo=info,
                             env=umgebung_ohne_pyinstaller())
            return True, "installer"
        except OSError:
            flags, info = _ohne_fenster()
            subprocess.Popen([str(datei), "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART",
                              "/CLOSEAPPLICATIONS"],
                             creationflags=flags, startupinfo=info,
                             env=umgebung_ohne_pyinstaller())
            return True, "installer"
    if name.endswith(".zip") and plattform() == "macos":
        # Intel-Fassung (13.12.2026): Die DMG ist arm64; das ZIP trägt die x86_64-App.
        ziel_pfad = ziel_app()
        if ziel_pfad is None:
            return False, "Kein App-Ziel gefunden."
        with tempfile.TemporaryDirectory() as tmp:
            # ditto -xk erhält das Ausführbar-Bit (normales Entpacken verliert es).
            lauf = subprocess.run(["ditto", "-xk", str(datei), tmp],
                                  capture_output=True, text=True, timeout=600)
            if lauf.returncode != 0:
                return False, (lauf.stderr or "ZIP entpacken gescheitert").strip()
            apps = sorted(Path(tmp).glob("*.app"))
            if not apps:
                return False, "Im ZIP liegt keine App."
            ok, wohin = app_ersetzen(apps[0], ziel_pfad)
            return (True, "app-ersetzt:" + wohin) if ok else (False, wohin)
    if name.endswith(".dmg"):
        # Erst still installieren (5.12.2026): DMG einhängen, App kopieren, aushängen.
        # Erst wenn das scheitert, wird die DMG wie bisher im Finder geöffnet.
        erfolg, wohin = app_aus_dmg_installieren(datei, ziel_app())
        if erfolg:
            return True, "app-ersetzt:" + wohin
        subprocess.Popen(["open", str(datei)])
        return True, "finder"
    if name.endswith(".tar.gz"):
        entpacke(datei, ziel)
        return True, "entpackt"
    return False, "unbekannt"


def neustart_ziel() -> str:
    """Was nach dem Update gestartet wird (5.12.2026) — je System das Richtige."""
    import sys
    if sys.platform == "darwin":
        app = ziel_app()
        if app is not None:
            return str(app)
    if sys.platform.startswith("win"):
        # PyInstaller-EXE oder der Python-Start
        return sys.executable
    start = Path(sys.argv[0]).resolve() if sys.argv and sys.argv[0] else None
    if start is not None and start.exists() and start.suffix in (".py", ""):
        return str(start)
    return sys.executable


def ziel_app() -> Path | None:
    """Wo die laufende App liegt — sie wird beim Update ersetzt (5.12.2026)."""
    import sys
    if sys.platform != "darwin":
        return None
    # In einer .app liegt das Programm unter .../Inhalt/MacOS/… bzw. Contents/MacOS
    lauf = Path(sys.executable).resolve()
    for eltern in lauf.parents:
        if eltern.suffix == ".app":
            return eltern
    return None


def dmg_einbinden(dmg: Path) -> tuple[Path | None, str]:
    """Eine DMG still einhängen (ohne Finder) und den Einhängepunkt zurückgeben.

    Anlaß 5.12.2026 (Julius: »komfortables update verhalten«): Bisher wurde die DMG
    nur mit »open« im Finder gezeigt, und der Nutzer mußte die App selbst in
    »Programme« ziehen. Hier wird sie eingehängt, damit das Werkzeug sie kopieren kann.
    """
    import subprocess
    try:
        lauf = subprocess.run(["hdiutil", "attach", "-nobrowse", "-readonly", str(dmg)],
                              capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as fehler:
        return None, str(fehler)
    if lauf.returncode != 0:
        return None, (lauf.stderr or lauf.stdout).strip()
    # Die letzte Spalte der Ausgabe ist der Einhängepunkt
    for zeile in lauf.stdout.splitlines():
        teile = zeile.split("\t")
        if len(teile) >= 3 and teile[-1].startswith("/Volumes/"):
            return Path(teile[-1].strip()), ""
    return None, "Einhängepunkt nicht gefunden"


def dmg_aushaengen(punkt: Path) -> None:
    """Eine zuvor eingehängte DMG wieder lösen (Fehler sind hier folgenlos)."""
    import subprocess
    try:
        subprocess.run(["hdiutil", "detach", str(punkt), "-quiet"],
                       capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        pass


def _arch_passt(app: Path) -> bool:
    """Paßt die App zu diesem Rechner? (13.12.2026)

    Anlaß: Auf dem Intel-Mac wurde die ARM-DMG installiert; die App war danach
    arm64 und startete nicht. Die Prüfung verhindert, daß das still passiert.
    """
    import subprocess
    binär = Path(app) / "Contents" / "MacOS"
    dateien = sorted(binär.glob("*")) if binär.is_dir() else []
    if not dateien:
        return True
    lauf = subprocess.run(["lipo", "-archs", str(dateien[0])],
                          capture_output=True, text=True)
    if lauf.returncode != 0:
        return True          # kein Mach-O (Test-App) — nicht blockieren
    archs = (lauf.stdout or "").lower()
    eigene = platform.machine().lower()
    if eigene in ("x86_64", "i386"):
        return "x86_64" in archs or "i386" in archs
    return "arm64" in archs


def app_ersetzen(quelle: Path, ziel_app: Path | None = None) -> tuple[bool, str]:
    """Eine App still ersetzen — gemeinsamer Weg für DMG und Intel-ZIP."""
    import subprocess
    quelle = Path(quelle)
    if not _arch_passt(quelle):
        return False, ("Die neue Fassung paßt nicht zu diesem Rechner "
                       "(andere Architektur).")
    ziel = Path(ziel_app) if ziel_app else (Path("/Applications") / quelle.name)
    if not os.access(ziel.parent, os.W_OK):
        ziel = Path.home() / "Applications" / quelle.name
        ziel.parent.mkdir(parents=True, exist_ok=True)
    zwischen = ziel.with_name(ziel.name + ".neu")
    if zwischen.exists():
        shutil.rmtree(zwischen, ignore_errors=True)
    # ditto erhält Rechte und Symbol; -rsrc fuer erweiterte Angaben
    lauf = subprocess.run(["ditto", str(quelle), str(zwischen)],
                          capture_output=True, text=True, timeout=600)
    if lauf.returncode != 0:
        shutil.rmtree(zwischen, ignore_errors=True)
        return False, (lauf.stderr or "ditto fehlgeschlagen").strip()
    if ziel.exists():
        alt = ziel.with_name(ziel.name + ".alt")
        shutil.rmtree(alt, ignore_errors=True)
        ziel.rename(alt)
        zwischen.rename(ziel)
        shutil.rmtree(alt, ignore_errors=True)
    else:
        ziel.parent.mkdir(parents=True, exist_ok=True)
        zwischen.rename(ziel)
    return True, str(ziel)


def app_aus_dmg_installieren(dmg: Path, ziel_app: Path | None = None) -> tuple[bool, str]:
    """Die App aus einer DMG still nach »Programme« kopieren (5.12.2026)."""
    punkt, fehler = dmg_einbinden(Path(dmg))
    if punkt is None:
        return False, fehler or "DMG ließ sich nicht einbinden"
    try:
        apps = sorted(punkt.glob("*.app"))
        if not apps:
            return False, "In der DMG liegt keine App"
        return app_ersetzen(apps[0], ziel_app)
    finally:
        dmg_aushaengen(punkt)


def starte_neu(pfad: str, verzoegerung: float = 1.2) -> bool:
    """Das Programm nach dem Update selbst neu starten (5.12.2026).

    Nutzt denselben Weg, den der Nutzer geht: auf macOS `open -a`, unter Windows die
    Startdatei, unter Linux der Startbefehl. Nach `verzoegerung` Sekunden, damit sich
    das alte Fenster erst schließen kann.
    """
    import subprocess
    import sys
    import threading

    def los():
        """Startet das Programm nach dem Austausch neu — je System mit dem passenden Befehl."""
        try:
            if sys.platform == "darwin":
                if str(pfad).endswith(".app"):
                    # 13.12.2026: -n erzwingt eine NEUE Instanz. Ohne -n aktivierte open
                    # die noch laufende alte App (der Neustart kommt 1,2 s vor dem
                    # Schließen) — danach lief nichts.
                    subprocess.Popen(["open", "-n", str(pfad)],
                                     env=umgebung_ohne_pyinstaller())
                else:
                    subprocess.Popen([sys.executable, str(pfad)],
                                     env=umgebung_ohne_pyinstaller())
            elif sys.platform.startswith("win"):
                subprocess.Popen([str(pfad)], env=umgebung_ohne_pyinstaller())
            else:
                subprocess.Popen([sys.executable, pfad],
                                 env=umgebung_ohne_pyinstaller())
        except OSError:
            pass

    threading.Timer(verzoegerung, los).start()
    return True


def finde_archiv(assets: list[dict], hier: str | None = None) -> dict | None:
    """Wählt aus den Dateien einer Veröffentlichung die passende für dieses System."""
    passend = [a for a in assets if passt_zur_plattform(a.get("name", ""), hier)]
    if not passend:
        return None
    # Bei Linux zuerst das tar.gz (das .deb ist ein Quellpaket für Paketverwaltungen).
    if (hier or plattform()) == "linux":
        for a in passend:
            if a["name"].endswith(".tar.gz"):
                return a
    return passend[0]
