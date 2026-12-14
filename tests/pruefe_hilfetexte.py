#!/usr/bin/env python3
"""Prüft die Info-/Hilfetexte gegen die Merkmalsliste.

Anlaß 14.12.2026: Die App-Hilfe (Info) war in 2.10.96 nicht nachgezogen. Stapel,
Wortliste je Seite, Prüfknopf, Muster mit Vorschau und Startfenster fehlten, und
die Mac-Fassung hieß im Text noch Tesseract. Keine Prüfung sah das.

Geprüft wird für alle acht Sprachen:
  · Rechner-Fassung: Stapel, Wortliste, Prüfen, Vorschau, Startfenster sowie
    Apple Vision und Tesseract.
  · Android-Fassung: Stapel, Wortliste, Startfenster und ML Kit.

Aufruf:  python3 tests/pruefe_hilfetexte.py [--gegenprobe]
"""
from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
GUI = WURZEL / "textschwaerzen" / "gui.py"
TEXTE_KT = (WURZEL / "android" / "app" / "src" / "main" / "java"
            / "de" / "juliusk" / "textschwaerzen" / "Texte.kt")

SPRACHEN = ("de", "en", "fr", "es", "zh", "it", "pt", "ja")
KT_SPRACHEN = ("de", "en", "fr", "es", "zh", "ja", "pt", "it")

# Die Bezeichnungen folgen den README-Übersetzungen der Fassung 2.10.96.
MERKMALE = {
    "de": {"stapel": "Stapel", "wortliste": "Wortliste", "pruefen": "Prüfen",
           "vorschau": "Vorschau", "start": "Startfenster"},
    "en": {"stapel": "Batch", "wortliste": "Word list", "pruefen": "Check",
           "vorschau": "Preview", "start": "Start window"},
    "fr": {"stapel": "Traitement par lots", "wortliste": "Liste des mots",
           "pruefen": "Contrôle", "vorschau": "Aperçu", "start": "Fenêtre de départ"},
    "es": {"stapel": "Lotes", "wortliste": "Lista de palabras",
           "pruefen": "Comprobar", "vorschau": "Vista previa", "start": "Ventana inicial"},
    "zh": {"stapel": "批量", "wortliste": "词语列表", "pruefen": "检查",
           "vorschau": "预览", "start": "起始窗口"},
    "it": {"stapel": "Lotti", "wortliste": "Lista di parole", "pruefen": "Controllo",
           "vorschau": "Anteprima", "start": "Finestra iniziale"},
    "pt": {"stapel": "Lotes", "wortliste": "Lista de palavras", "pruefen": "Conferir",
           "vorschau": "Pré-visualização", "start": "Janela inicial"},
    "ja": {"stapel": "一括処理", "wortliste": "単語リスト", "pruefen": "確認",
           "vorschau": "プレビュー", "start": "開始画面"},
}
RECHNER_PFLICHT = ("stapel", "wortliste", "pruefen", "vorschau", "start")
ANDROID_PFLICHT = ("stapel", "wortliste", "start")


def _info_text_aus_dict(knoten: ast.AST) -> str | None:
    if not isinstance(knoten, ast.Dict):
        return None
    for schluessel, wert in zip(knoten.keys, knoten.values):
        if (isinstance(schluessel, ast.Constant) and schluessel.value == "info_text"
                and isinstance(wert, ast.Constant) and isinstance(wert.value, str)):
            return wert.value
    return None


def rechner_info_texte() -> dict[str, str]:
    """Liest TEXTE aus gui.py mit AST — unabhängig von Zeilen und Reihenfolge."""
    baum = ast.parse(GUI.read_text(encoding="utf-8"))
    ergebnis: dict[str, str] = {}
    for knoten in baum.body:
        if not isinstance(knoten, ast.Assign):
            continue
        for ziel in knoten.targets:
            if isinstance(ziel, ast.Name) and ziel.id == "TEXTE":
                if isinstance(knoten.value, ast.Dict):
                    for schluessel, wert in zip(knoten.value.keys, knoten.value.values):
                        if (isinstance(schluessel, ast.Constant)
                                and isinstance(schluessel.value, str)
                                and isinstance(wert, ast.Dict)):
                            text = _info_text_aus_dict(wert)
                            if text is not None:
                                ergebnis[schluessel.value] = text
            elif (isinstance(ziel, ast.Subscript)
                  and isinstance(ziel.value, ast.Name) and ziel.value.id == "TEXTE"
                  and isinstance(ziel.slice, ast.Constant)
                  and isinstance(ziel.slice.value, str)):
                text = _info_text_aus_dict(knoten.value)
                if text is not None:
                    ergebnis[ziel.slice.value] = text
    return ergebnis


def _kotlin_entschluesseln(roh: str) -> str:
    ausgabe: list[str] = []
    i = 0
    while i < len(roh):
        zeichen = roh[i]
        if zeichen != "\\":
            ausgabe.append(zeichen)
            i += 1
            continue
        naechstes = roh[i + 1]
        if naechstes == "n":
            ausgabe.append("\n"); i += 2
        elif naechstes == "t":
            ausgabe.append("\t"); i += 2
        elif naechstes == "r":
            ausgabe.append("\r"); i += 2
        elif naechstes == "b":
            ausgabe.append("\b"); i += 2
        elif naechstes == "f":
            ausgabe.append("\f"); i += 2
        elif naechstes == "u":
            ausgabe.append(chr(int(roh[i + 2:i + 6], 16))); i += 6
        else:
            ausgabe.append(naechstes); i += 2
    return "".join(ausgabe)


def android_info_texte() -> dict[str, str]:
    """Liest die info_text-Werte aus den Sprachblöcken der Texte.kt."""
    quelle = TEXTE_KT.read_text(encoding="utf-8")
    bloecke = [(m.start(), m.group(1))
               for m in re.finditer(r"private val (\w+) = mapOf\(", quelle)]
    ergebnis: dict[str, str] = {}
    for nummer, (anfang, sprache) in enumerate(bloecke):
        if sprache not in KT_SPRACHEN:
            continue
        ende = bloecke[nummer + 1][0] if nummer + 1 < len(bloecke) else len(quelle)
        block = quelle[anfang:ende]
        treffer = re.search(r'"info_text"\s+to\s+"((?:[^"\\]|\\.)*)"', block)
        if treffer:
            ergebnis[sprache] = _kotlin_entschluesseln(treffer.group(1))
    return ergebnis


def befunde(rechner: dict[str, str], android: dict[str, str]) -> list[str]:
    ergebnisse: list[str] = []
    for sprache in SPRACHEN:
        text = rechner.get(sprache)
        if text is None:
            ergebnisse.append("Rechner %s: Info-Text fehlt" % sprache)
        else:
            for schluessel in RECHNER_PFLICHT:
                wort = MERKMALE[sprache][schluessel]
                if wort.lower() not in text.lower():
                    ergebnisse.append("Rechner %s: %s fehlt (%s)"
                                      % (sprache, schluessel, wort))
            for wort in ("Apple Vision", "Tesseract"):
                if wort.lower() not in text.lower():
                    ergebnisse.append("Rechner %s: %s fehlt" % (sprache, wort))
    for sprache in KT_SPRACHEN:
        text = android.get(sprache)
        if text is None:
            ergebnisse.append("Android %s: Info-Text fehlt" % sprache)
        else:
            for schluessel in ANDROID_PFLICHT:
                wort = MERKMALE[sprache][schluessel]
                if wort.lower() not in text.lower():
                    ergebnisse.append("Android %s: %s fehlt (%s)"
                                      % (sprache, schluessel, wort))
            if "ml kit" not in text.lower():
                ergebnisse.append("Android %s: ML Kit fehlt" % sprache)
    return ergebnisse


def gegenprobe(rechner: dict[str, str], android: dict[str, str]) -> int:
    """Entfernt absichtlich ein Merkmal und muß es dann finden."""
    mutiert = dict(rechner)
    mutiert["de"] = mutiert["de"].replace("Stapel", "Sammlung")
    treffer = befunde(mutiert, android)
    if any("Rechner de" in befund and "stapel fehlt" in befund for befund in treffer):
        print("  ok    Gegenprobe: entferntes Stapel-Merkmal wird gemeldet")
        return 0
    print("  FEHL  Gegenprobe: entferntes Stapel-Merkmal wurde NICHT gemeldet")
    return 1


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    parser = argparse.ArgumentParser()
    parser.add_argument("--gegenprobe", action="store_true",
                        help="den Fund absichtlich herbeiführen")
    args = parser.parse_args()

    rechner = rechner_info_texte()
    android = android_info_texte()
    if args.gegenprobe:
        return gegenprobe(rechner, android)

    treffer = befunde(rechner, android)
    print("Info-Texte gegen die Merkmalsliste (acht Sprachen)")
    for sprache in SPRACHEN:
        eigene = [b for b in treffer if b.startswith("Rechner %s:" % sprache)]
        if eigene:
            print("  FEHL  Rechner %-2s: %d Befund(e)" % (sprache, len(eigene)))
        else:
            print("  ok    Rechner %-2s: %d Merkmale, Apple Vision, Tesseract"
                  % (sprache, len(RECHNER_PFLICHT)))
    for sprache in KT_SPRACHEN:
        eigene = [b for b in treffer if b.startswith("Android %s:" % sprache)]
        if eigene:
            print("  FEHL  Android %-2s: %d Befund(e)" % (sprache, len(eigene)))
        else:
            print("  ok    Android %-2s: %d Merkmale, ML Kit"
                  % (sprache, len(ANDROID_PFLICHT)))
    if treffer:
        print()
        print("%d Befund(e):" % len(treffer))
        for befund in treffer:
            print("  FEHL  " + befund)
        return 1
    print()
    print("Alles in Ordnung: die Info-Texte nennen die Merkmale der Fassung.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
