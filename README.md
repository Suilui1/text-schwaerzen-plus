# Text schwärzen Plus

**Official repository.** This is the original Text schwärzen Plus repository by Suilui1.
The latest release is [v2.10.105 (17 December 2026)](https://github.com/Suilui1/text-schwaerzen-plus/releases/latest).
Other copies or forks can be older.

English · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

Redacts **text** in images, PDFs and plain text files — on Windows, Linux, macOS and Android.
Everything happens on the device: no network, no account, nothing is sent anywhere.
The name says what it does: what gets redacted is the *text* inside the picture, not the picture.

![Text schwärzen Plus](notizen/bilder/social-preview-1280x640.png)

## Download

| System | File |
|---|---|
| Windows | `Text-schwaerzen-Plus-windows-setup.exe` (installer: start menu, shortcut, uninstall) or `.zip` without installation |
| macOS | `.pkg` (installs "Text schwärzen Plus.app"), `.dmg` or `-macos-rechner.zip` |
| Linux | `.deb`, `.tar.gz` or `-linux-installer.tar.gz` (uses the system's Python) |
| Android | `.apk` — not in the Play Store; the device asks once for permission |

**All versions:** https://github.com/Suilui1/text-schwaerzen-plus/releases/latest — every file is built by one workflow for all four systems.

## What it can do

- **Targeted:** addresses, phone numbers, IBANs, keys, header lines, salutations, names, codes and customer numbers
- **Everything:** every recognised line of text
- **Word selection:** recognised words as a list with checkboxes; ticked words are redacted — at their exact spot in an image, page by page in a PDF
- **Batch:** several files in one run — one strength for all, progress per file
- **Check:** after redacting, “Is the text really gone?” reports whether text is still readable
- **Preview:** before redacting, see which kinds the rules hit — phone numbers, tax numbers and German VAT IDs included
- **Start window:** image, PDF and text as three cards; “Recently edited” opens the file in the app
- **Info:** two links — source code on GitHub and julius-k.de
- **Marking by hand:** box, highlight, underline, strike-through, line, arrow, ellipse, text, stamp, blur — colour and width selectable, objects movable and rotatable by a handle
- **Search in a PDF:** finds a word on **all** pages and redacts every hit
- **Searchable PDF (optional):** adds an invisible text layer, so the redacted PDF can still be searched — while the redacted text stays gone
- **Viewing and searching text files:** its own window, hits marked and counted
- **Eight languages** in the interface (de, en, fr, es, it, pt, ja, zh)
- **After saving:** the result opens next to the original — with an **Open result** button and a reminder to check it

## How it compares

| Criterion | Text schwärzen Plus | Apple Preview | Acrobat Pro | Image editors / online |
|---|---|---|---|---|
| Price & licence | free, MIT | free (macOS) | €23.99/month | mostly free |
| Automatic detection | OCR and rules: IBANs, addresses, phone numbers, codes | none (manual only) | search & redact by patterns | none (manual only) |
| Whole PDFs and photos | yes, with a word list to tick off | manual only, page by page | yes, with OCR | without OCR |
| Plain text files (.txt) | yes, own viewer | no | no | no |
| Safety (PDF) | high: pages become images, text can no longer be copied | high, but only with the Redact tool | high: text layer is removed | low: covered text often remains underneath |
| Platforms | Windows, Linux, macOS, Android | macOS only | Windows, macOS | tool-dependent |

What it does better: it finds words by OCR and offers them as a list to tick off, redacts a search term across a whole PDF, and runs on four systems — without a subscription, an account or a network. Where others are ahead: Preview and Acrobat delete only the redacted passages — the remaining text stays real text and is searchable without recognition errors. Here every page becomes an image; on request the app adds an invisible text layer from OCR, so the PDF stays searchable, but the layer may contain recognition errors. And without a paid Apple developer account, macOS warns on first start.

## Why this is safe with PDFs

Painting boxes over text looks fine, but the text is still underneath and can be selected and copied. This app rewrites every page as an image. The result is no longer searchable by default — that is the price of safety. On request the app adds an invisible text layer from OCR; the PDF stays searchable without bringing the redacted text back.

## Limits, named openly

- Always look at the result: names without an address or a number are not reliably detected.
- The Android version does not yet have every tool of the desktop version.
- Android runs only on 64-bit devices (arm64); 32-bit devices are no longer supported.
- The macOS build is neither signed nor notarised (no developer account) — right-click → Open on first start.
- The searchable PDF depends on text recognition; the safe image PDF stays the default.

## Build and test

```
pip install pillow pymupdf pytesseract
# plus Tesseract with the German language file (deu.traineddata)
```
Windows and Linux packages ship Tesseract; nothing to install there.
One build path for all four systems: `.github/workflows/bauen.yml`.

## How it was tested

Every check names itself and fails loudly — none of them just prints.
- Desktop (macOS, Windows 10, Ubuntu 26.04): twelve suites, all green — every button, every dialog, PDF search across pages, text viewer with search, eight languages, rotation at 100/25/8/7 %, colour sets, byte- and pixel-identical results across systems.
- Android: 14 instrumented tests (UIAutomator) on a Galaxy S10 (Android 16) and on an emulator — all green.

## Layout

| File | Purpose |
|---|---|
| `textschwaerzen/erkennung.py` | text recognition with Tesseract, word by word with position |
| `textschwaerzen/regeln.py` | what gets redacted (addresses, names, codes …) |
| `textschwaerzen/masken.py` | filling the boxes |
| `textschwaerzen/pdf.py` | rasterising PDF pages and rewriting them |
| `textschwaerzen/gui.py` | windows: choice, word list, box, progress, text view |
| `textschwaerzen/editor.py` | marking editor: tools, zoom, rotation, search |
| `textschwaerzen/markieren.py` | the marks and how they reach the image |
| `textschwaerzen/textdatei.py` | redacting text files line by line |
| `android/` | Android version (Kotlin) |
| `.github/workflows/bauen.yml` | the one build path for all four systems |

## Command line (for checking)

```
python -m textschwaerzen --bild photo.png --modus gezielt
python -m textschwaerzen --pdf contract.pdf --modus alles
python -m textschwaerzen --text minutes.txt --modus alles
```

The result appears next to the original and is named `<name>-bearbeitet.<ext>`
(German interface; English interface: `<name>-edited.<ext>`).

## Source and licence

Source: https://github.com/Suilui1/text-schwaerzen-plus · Licence: see [LICENSE](LICENSE) · Feedback: [issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)

## Android with Obtainium

The Android build is attached to every release as an **APK**. If you do not want to publish
via Google, use [Obtainium](https://github.com/ImranR98/Obtainium): a free app that reads
releases from GitHub and keeps the app updated from there.

1. Install **Obtainium** once (APK from its own releases).
2. Tap **+** in Obtainium and paste this address:
   `https://github.com/Suilui1/text-schwaerzen-plus`
3. Tap **Add**, install the version it finds — done.

From then on Obtainium reports every new version, downloads and installs it. The app is signed
with a stable key, so updating works without uninstalling.

**Note:** if the device still carries a very old test build signed with a different key, it has
to be removed **once**. Obtainium will say so when installing.
