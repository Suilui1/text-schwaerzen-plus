#!/usr/bin/env python3
"""Update-Probe für Text schwärzen Plus.

Warum es das gibt (9.12.2026, D2): Der JamMan-Update-Weg wird vor jedem Bau
geprüft; Text schwärzen hatte keine solche Probe. Der Update-Weg ist hier
anders: Die App fragt die Veröffentlichungsliste bei GitHub ab und bietet eine
neue Fassung an (kein stiller Selbstersatz wie bei JamMan).

Geprüft wird:
  1. die ECHTE Abfrage bei GitHub liefert eine Fassung (kein leerer Befund)
  2. ein lokaler Server mit 9.9.9 wird als neueste Fassung erkannt
  3. die Kommandozeilen-Prüfung (`--updatepruefung`) schreibt ihren Bericht
  4. Gegenprobe: eine kaputte Antwort nennt den Grund, statt zu schweigen

Aufruf:
    python3 werkzeuge/text_update_probe.py
"""
from __future__ import annotations

import datetime
import http.server
import json
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

HIER = Path(__file__).resolve().parent
WURZEL = HIER.parent
# Zwei Lagen: im Arbeitsbereich liegt das Projekt in text-schwaerzen-oeffentlich/,
# im Repository selbst (tools/text_update_probe.py) direkt hier.
REPO = WURZEL if (WURZEL / "textschwaerzen").is_dir() else WURZEL / "text-schwaerzen-oeffentlich"
BELEGE = WURZEL / "notizen" / "belege"
befunde: list[str] = []


def sage(ok: bool, was: str, wert: str = "") -> None:
    print("  %-5s %s%s" % ("ok" if ok else "FEHLT", was, (" · " + wert) if wert else ""))
    if not ok:
        befunde.append(was)


class Server:
    def __init__(self, inhalt: bytes):
        aussen = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(aussen.inhalt)))
                self.end_headers()
                self.wfile.write(aussen.inhalt)

        self.inhalt = inhalt
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.httpd.server_address[1]

    def start(self) -> str:
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        return "http://127.0.0.1:%d" % self.port

    def stop(self):
        self.httpd.shutdown()


def main() -> int:
    print("=" * 70)
    print("  UPDATE-PROBE · Text schwärzen Plus")
    print("=" * 70)
    sys.path.insert(0, str(REPO))
    from textschwaerzen import __fassung__
    from textschwaerzen.gui import update_abfrage

    print("1. Echte Abfrage bei GitHub")
    neueste, grund = update_abfrage()
    sage(bool(neueste), "GitHub-Abfrage liefert eine Fassung", neueste or grund)
    if neueste:
        # Vor der Veröffentlichung ist die EIGENE Fassung neuer als die neueste auf
        # GitHub — ein Vergleich »neueste == diese« wäre dann falsch und machte die
        # Probe rot (9.12.2026 bei 2.10.90 geschehen). Geprüft wird nur, daß die
        # Abfrage eine gültige Fassung liefert.
        import re as _re
        sage(bool(_re.match(r"v?\d+\.\d+", neueste)), "Abfrage liefert eine gültige Fassung",
             "%s (diese: %s)" % (neueste, __fassung__))

    print("2. Lokaler Server: 9.9.9 wird erkannt")
    server = Server(json.dumps([{"tag_name": "v9.9.9",
                                 "assets": [{"name": "Text-schwaerzen-macos.dmg"}]}]
                               ).encode("utf-8"))
    basis = server.start()
    try:
        erkannt, fehler = update_abfrage(basis, 5.0)
    finally:
        server.stop()
    sage(erkannt.lstrip("vV") == "9.9.9", "9.9.9 erkannt", erkannt or fehler)

    print("3. Kommandozeilen-Prüfung (--updatepruefung)")
    with tempfile.TemporaryDirectory(prefix="text-update-") as temp:
        subprocess.run([sys.executable, "-m", "textschwaerzen", "--updatepruefung"],
                              cwd=temp, capture_output=True, text=True, timeout=120,
                              env={"PYTHONPATH": str(REPO), "PATH": "/usr/bin:/bin"})
        bericht = Path(temp) / "update-bericht.txt"
        inhalt = bericht.read_text(encoding="utf-8") if bericht.exists() else ""
        sage("Neueste laut GitHub" in inhalt, "Bericht geschrieben")
        sage("Abfrage gescheitert" not in inhalt, "echte Abfrage nicht gescheitert")

    print("4. Gegenprobe: kaputte Antwort nennt den Grund")
    server = Server(b"kein json")
    basis = server.start()
    try:
        erkannt, fehler = update_abfrage(basis, 5.0)
    finally:
        server.stop()
    sage(not erkannt and bool(fehler), "kaputte Antwort: kein Treffer, Grund genannt",
         fehler[:60] if fehler else "(kein Grund)")

    BELEGE.mkdir(parents=True, exist_ok=True)
    (BELEGE / "text-update-probe.json").write_text(json.dumps({
        "zeit": datetime.datetime.now().isoformat(timespec="seconds"),
        "fassung": __fassung__, "github": neueste,
        "befunde": len(befunde),
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n  Beleg: notizen/belege/text-update-probe.json")
    return 0 if not befunde else 1


if __name__ == "__main__":
    sys.exit(main())
