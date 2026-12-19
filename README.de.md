# Text schwärzen Plus

**Offizielles Repository.** Dies ist das ursprüngliche Repository von Text schwärzen Plus (Suilui1).
Die neueste Fassung ist [v2.10.105 (17.12.2026)](https://github.com/Suilui1/text-schwaerzen-plus/releases/latest).
Andere Kopien oder Forks können älter sein.

[English](README.md) · Deutsch · [Français](README.fr.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

Schwärzt **Text** in Bildern, PDFs und Textdateien — auf Windows, Linux, macOS und Android.
Alles geschieht auf dem Gerät: kein Netz, kein Konto, nichts wird verschickt.
Der Name sagt, was es tut: geschwärzt wird der *Text* im Bild, nicht das Bild.

![Text schwärzen Plus](notizen/bilder/social-preview-1280x640.png)

## Herunterladen

| System | Datei |
|---|---|
| Windows | `Text-schwaerzen-Plus-windows-setup.exe` (Installer: Startmenü, Verknüpfung, Deinstallation) oder `.zip` ohne Installation |
| macOS | `.pkg` (installiert »Text schwärzen Plus.app«), `.dmg` oder `-macos-rechner.zip` |
| Linux | `.deb`, `.tar.gz` oder `-linux-installer.tar.gz` (nutzt das Python des Systems) |
| Android | `.apk` — nicht im Play Store; das Gerät fragt einmal nach der Erlaubnis |

**Alle Fassungen:** https://github.com/Suilui1/text-schwaerzen-plus/releases/latest — jede Datei entsteht in einem Bauweg für alle vier Systeme.

## Was es kann

- **Automatisch gezielt:** Adressen, Telefonnummern, IBANs, Schlüssel, Kopfzeilen, Grußzeilen, Namen, Codes und Kundennummern
- **Alles:** jede erkannte Textzeile
- **Wortauswahl:** die erkannten Wörter als Liste mit Kästchen; angekreuzte Wörter werden geschwärzt — im Bild an genau ihrer Stelle, im PDF je Seite
- **Stapel:** mehrere Dateien in einem Lauf — eine Stärke für alle, Fortschritt je Datei
- **Prüfen:** nach dem Schwärzen sagt »Ist der Text wirklich weg?«, ob noch Text lesbar ist
- **Vorschau:** vor dem Schwärzen sehen, welche Arten die Regeln treffen — Telefonnummern, Steuernummern und deutsche USt-IdNr. inbegriffen
- **Startfenster:** Bild, PDF und Text als drei Karten; »Zuletzt bearbeitet« öffnet die Datei im Programm
- **Info:** zwei Links — Quelltext auf GitHub und julius-k.de
- **Markieren von Hand:** Kasten, Markieren, Unterstreichen, Durchstreichen, Linie, Pfeil, Ellipse, Text, Stempel, Verwischen — Farbe und Dicke wählbar, Objekte verschieben und am Griff drehen
- **Suchen im PDF:** findet ein Wort auf **allen** Seiten und schwärzt jeden Treffer
- **Durchsuchbares PDF (auf Wunsch):** ergänzt eine unsichtbare Textebene — das geschwärzte PDF bleibt durchsuchbar, der entfernte Text bleibt draußen
- **Textdateien ansehen und durchsuchen:** eigenes Fenster, Treffer markiert und gezählt
- **Acht Sprachen** in der Oberfläche (de, en, fr, es, it, pt, ja, zh)
- **Nach dem Speichern:** das Ergebnis liegt neben dem Original — mit **Ergebnis öffnen** und dem Hinweis, es anzusehen

## Vergleich mit bekannten Alternativen

| Kriterium | Text schwärzen Plus | Apple Vorschau | Acrobat Pro | Bildbearbeiter / Online |
|---|---|---|---|---|
| Preis & Lizenz | kostenlos, MIT | kostenlos (macOS) | 23,99 €/Monat | meist kostenlos |
| Automatische Erkennung | OCR und Regeln: IBANs, Adressen, Telefonnummern, Codes | keine (nur von Hand) | Suchen & Schwärzen nach Mustern | keine (nur übermalen) |
| Ganze PDFs und Fotos | ja, mit Wortliste zum Abhaken | nur von Hand, Seite für Seite | ja, mit OCR | ohne Texterkennung |
| Textdateien (.txt) | ja, eigener Viewer | nein | nein | nein |
| Sicherheit (PDF) | hoch: Seiten werden Bilder, Text nicht mehr kopierbar | hoch, aber nur mit dem Redigieren-Werkzeug | hoch: Textebene wird entfernt | gering: übermalter Text bleibt oft darunter |
| Plattformen | Windows, Linux, macOS, Android | nur macOS | Windows, macOS | je nach Werkzeug |

Was es besser macht: Es erkennt Wörter per OCR und bietet sie als Liste zum Abhaken, schwärzt einen Suchbegriff im ganzen PDF und läuft auf vier Systemen — ohne Abo, ohne Konto, ohne Netz. Wo andere vorn sind: Vorschau und Acrobat löschen nur die geschwärzten Stellen — der übrige Text bleibt echter Text und damit ohne Erkennungsfehler durchsuchbar. Hier wird jede Seite zum Bild; auf Wunsch ergänzt die App eine unsichtbare Textebene aus der Erkennung, dann bleibt das PDF durchsuchbar, die Textebene kann aber Erkennungsfehler enthalten. Und ohne kostenpflichtiges Apple-Entwicklerkonto warnt macOS beim ersten Start.

## Warum das bei PDF sicher ist

Kästen über den Text zu malen sieht gut aus, aber der Text steht weiter darunter und läßt sich markieren und kopieren. Diese App schreibt jede Seite als Bild neu. Das Ergebnis ist standardmäßig nicht mehr durchsuchbar — das ist der Preis für Sicherheit. Auf Wunsch ergänzt die App eine unsichtbare Textebene aus der Erkennung; dann bleibt das PDF durchsuchbar, ohne den geschwärzten Text zurückzubringen.

## Grenzen, offen benannt

- Ein Blick auf das Ergebnis bleibt nötig: Namen ohne Adresse oder Nummer erkennt die Automatik nicht sicher.
- Die Android-Fassung hat noch nicht alle Werkzeuge der Rechner-Fassung.
- Android läuft nur noch auf 64-Bit-Geräten (arm64); 32-Bit-Geräte werden nicht mehr unterstützt.
- Die Mac-Fassung ist nicht signiert und nicht notarisiert (kein Entwicklerkonto) — beim ersten Start Rechtsklick → Öffnen.
- Das durchsuchbare PDF hängt von der Texterkennung ab; das sichere Bild-PDF bleibt die Vorgabe.

## Bauen und prüfen

```
pip install pillow pymupdf pytesseract
# dazu Tesseract mit deutscher Sprachdatei (deu.traineddata)
```
Die Windows- und Linux-Pakete bringen Tesseract mit; dort ist nichts zu installieren.
Ein Bauweg für alle vier Systeme: `.github/workflows/bauen.yml`.

## Wie geprüft wurde

Jede Prüfung nennt sich selbst und bricht ab — keine druckt nur.
- Rechner (macOS, Windows 10, Ubuntu 26.04): zwölf Prüfreihen grün — jeder Knopf, jeder Dialog, PDF-Suche über alle Seiten, Textansicht mit Suche, acht Sprachen, Drehen bei 100/25/8/7 %, Farbsätze, byte- und pixelgleiche Ergebnisse über alle Systeme.
- Android: 14 Gerätetests (UIAutomator) auf einem Galaxy S10 (Android 16) und auf einem Emulator — alle grün.

## Aufbau

| Datei | Zweck |
|---|---|
| `textschwaerzen/erkennung.py` | Texterkennung mit Tesseract, Wort für Wort mit Lage |
| `textschwaerzen/regeln.py` | was geschwärzt wird (Adressen, Namen, Codes …) |
| `textschwaerzen/masken.py` | die Kästen füllen |
| `textschwaerzen/pdf.py` | PDF-Seiten rastern und neu schreiben |
| `textschwaerzen/gui.py` | Fenster: Auswahl, Wortliste, Rahmen, Fortschritt, Textansicht |
| `textschwaerzen/editor.py` | Markier-Editor: Werkzeuge, Zoom, Drehen, Suchen |
| `textschwaerzen/markieren.py` | die Marken und wie sie ins Bild kommen |
| `textschwaerzen/textdatei.py` | Textdateien zeilenweise schwärzen |
| `android/` | Android-Fassung (Kotlin) |
| `.github/workflows/bauen.yml` | der eine Bauweg für alle vier Systeme |

## Befehlszeile (zum Prüfen)

```
python -m textschwaerzen --bild foto.png --modus gezielt
python -m textschwaerzen --pdf vertrag.pdf --modus alles
python -m textschwaerzen --text protokoll.txt --modus alles
```

Das Ergebnis liegt neben dem Original und heißt `<name>-bearbeitet.<endung>`
(englische Oberfläche: `<name>-edited.<endung>`).

## Quelltext und Lizenz

Quelltext: https://github.com/Suilui1/text-schwaerzen-plus · Lizenz: siehe [LICENSE](LICENSE) · Rückmeldung: [Issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)

## Android mit Obtainium installieren und aktualisieren

Die Android-Fassung liegt als **APK** an jeder Veröffentlichung. Wer nicht bei Google
veröffentlichen will, nimmt [Obtainium](https://github.com/ImranR98/Obtainium): ein freies
Programm, das Veröffentlichungen aus GitHub liest und die App von dort aktualisiert.

1. **Obtainium** einmal installieren (APK aus dessen Veröffentlichung).
2. In Obtainium auf **+** tippen und diese Adresse einfügen:
   `https://github.com/Suilui1/text-schwaerzen-plus`
3. Auf **Hinzufügen** tippen, die gefundene Fassung installieren — fertig.

Danach meldet Obtainium jede neue Fassung selbst, lädt sie und installiert sie. Die App ist
mit einem festen Schlüssel signiert, deshalb klappt das Aktualisieren ohne Deinstallieren.

**Wichtig:** Wenn auf dem Gerät noch eine sehr alte Fassung aus dem Testbetrieb liegt, die mit
einem anderen Schlüssel signiert war, muß sie **einmal** entfernt werden. Obtainium sagt das
beim Installieren.
