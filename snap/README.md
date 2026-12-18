# Text schwärzen Plus — Snap

Stand 18.12.2026: Quellstand 2.10.105. Der Snap ist im Store (latest/stable
2.10.102, Revision 1 vom 16.12.2026).

## Bauen

Die GitHub-Aktion `.github/workflows/snap.yml` wird von Hand gestartet
(`workflow_dispatch`) und legt die `.snap` als Artefakt ab.

Lokal gebaut mit Snapcraft 8.14.5 im Container `ghcr.io/canonical/snapcraft:8_core24`
(amd64). Ergebnis des neuen Baus: `text-schwaerzen-plus_2.10.105_amd64.snap`.

## Was der Snap macht

- `base: core24`, `confinement: strict`, Name `text-schwaerzen-plus`.
- Python, Tk, Pillow, ImageTk, PyMuPDF (`python3-fitz`) und Tesseract kommen als
  stage-packages. Die Python-Laufzeit ist das Python 3.12 der core24-Basis.
- Kein GNOME-Extension: Der Docker-Bau scheiterte an deren `desktop/command-chain`.
- Ein Tesseract-Wrapper unter `bin/tesseract` setzt `LD_LIBRARY_PATH` neu, weil das
  Programm für Tesseract die geerbte Bibliotheksliste absichtlich entfernt.
- Das Startskript setzt `PYTHONPATH`, Tcl/Tk- und Tesseract-Pfade und wechselt für die
  Dateidialoge ins echte Home. `HOME` bleibt im Snap `$SNAP_USER_DATA`; die
  Einstellungsdatei `.text-schwaerzen.json` liegt dort.
- Die App-Kennung wird beim Bau auf `v2.10.105` gesetzt.
- Der eingebaute Update-Hinweis und der Update-Knopf im Info-Dialog werden über
  `snap/patches/0001-store-updates.patch` abgeschaltet, wenn `SNAP` oder `FLATPAK_ID`
  gesetzt ist. Im Store aktualisiert snapd; das Programm lädt kein TAR mehr von GitHub.

## Geprüft (16.12.2026, 2.10.102)

- Selbsttest unter Xvfb auf Ubuntu 26.04 mit dem core24-Python 3.12.3: grün — Fassung
  2.10.102 (v2.10.102), Linux x86_64, Tesseract, Bildschwärzung, Bildbibliothek,
  PDF (PyMuPDF), Zertifikate, alle acht Sprachtabellen.
- Testbild: Textfläche 4 % → 43 % schwarz.
- GUI-Fenster „Text schwärzen Plus“ startet unter Xvfb (1022×600).

## Geprüft (18.12.2026, 2.10.105, Revision x1)

- Im CI gebaut (Lauf 50234795458), SHA-256
  `f87229280b73e3292a0d42987572b740b56c20bb6b55d1d222e61486eeddab3d`.
- Auf Ubuntu 26.04 unter snapd installiert und unter Xvfb selbstgetestet:
  Fassung 2.10.105 (v2.10.105), Linux x86_64, Python 3.12.3; Texterkennung,
  Textfläche 4 % → 43 % schwarz, Bildbibliothek, PDF (PyMuPDF), Zertifikate und alle
  acht Sprachtabellen in Ordnung — „Ergebnis: alles in Ordnung“.

## Store

- latest/stable: 2.10.102, Revision 1 (16.12.2026).
- Flathub: Die Flathub-Regeln verbieten KI-erzeugte Manifeste und KI-Agenten für
  Einreichungen. Ein Flathub-Manifest und die Einreichung müssen von einem Menschen
  kommen; hier liegt dazu bewusst keine Datei.
