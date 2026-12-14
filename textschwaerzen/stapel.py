"""Mehrere Dateien in einem Lauf — Stapelverarbeitung (14.12.2026).

Julius: »Stapel: mehrere Dateien/Ordner in einem Lauf, Fortschritt je Datei«.
Die Oberfläche fragt EINMAL nach der Stärke und arbeitet dann alle Dateien ab.
Dieses Modul enthält die Arbeit ohne Fenster, damit sie prüfbar ist.
"""
from __future__ import annotations

from pathlib import Path

from .einstellungen import ziel_pfad
from .masken import schwaeze_datei
from .pdf import schwaeze_pdf
from .textdatei import schwærze_datei as schwærze_textdatei

BILDENDUNGEN = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp", ".bmp"}
TEXTENDUNGEN = {".txt", ".csv", ".log", ".md"}

# Schlußbericht in den acht Sprachen der Oberfläche (14.12.2026).
_BERICHT_TEXTE = {
    "de": {"fehler": "%d. %s — FEHLER: %s", "zeile": "%d. %s — %s",
           "nichts": "nichts gefunden"},
    "en": {"fehler": "%d. %s — ERROR: %s", "zeile": "%d. %s — %s",
           "nichts": "nothing found"},
    "fr": {"fehler": "%d. %s — ERREUR : %s", "zeile": "%d. %s — %s",
           "nichts": "rien trouvé"},
    "es": {"fehler": "%d. %s — ERROR: %s", "zeile": "%d. %s — %s",
           "nichts": "no se encontró nada"},
    "it": {"fehler": "%d. %s — ERRORE: %s", "zeile": "%d. %s — %s",
           "nichts": "niente trovato"},
    "pt": {"fehler": "%d. %s — ERRO: %s", "zeile": "%d. %s — %s",
           "nichts": "nada encontrado"},
    "ja": {"fehler": "%d. %s — エラー：%s", "zeile": "%d. %s — %s",
           "nichts": "見つかりません"},
    "zh": {"fehler": "%d. %s —— 错误：%s", "zeile": "%d. %s —— %s",
           "nichts": "未找到"},
}


def verarbeite_stapel(quellen: list[Path], modus: str = "gezielt",
                      durchsuchbar: bool = False, stand=None) -> list[dict]:
    """Schwärzt alle Dateien und meldet je Datei Ergebnis oder Fehler.

    `stand(nummer, gesamt, name, fertig, seiten)` meldet den Fortschritt; bei PDFs
    zusätzlich die Seite innerhalb der Datei.
    """
    ergebnisse: list[dict] = []
    gesamt = len(quellen)
    for nummer, quelle in enumerate(quellen, 1):
        eintrag = {"quelle": quelle, "ziel": None, "zahlen": {}, "fehler": None}
        try:
            if stand:
                stand(nummer, gesamt, quelle.name, 0, 0)
            endung = quelle.suffix.lower()
            if endung == ".pdf":
                ziel = ziel_pfad(quelle)
                def seite(fertig: int, seiten: int, _n=nummer, _q=quelle.name) -> None:
                    if stand:
                        stand(_n, gesamt, _q, fertig, seiten)
                _anzahl, zahlen = schwaeze_pdf(quelle, ziel, modus, set(), None,
                                               "deu", stand=seite,
                                               durchsuchbar=durchsuchbar)
            elif endung in TEXTENDUNGEN:
                ziel, zahlen, _getroffen = schwærze_textdatei(quelle, modus)
            elif endung in BILDENDUNGEN:
                ziel = ziel_pfad(quelle)
                zahlen = schwaeze_datei(quelle, ziel, modus, set(), None)
            else:
                raise ValueError("Unbekannte Dateiart: %s" % quelle.suffix)
            eintrag["ziel"] = ziel
            eintrag["zahlen"] = zahlen or {}
            if stand:
                stand(nummer, gesamt, quelle.name, 1, 1)
        except Exception as fehler:  # eine Datei darf den Stapel nicht anhalten
            eintrag["fehler"] = "%s: %s" % (type(fehler).__name__, fehler)
        ergebnisse.append(eintrag)
    return ergebnisse


def bericht(ergebnisse: list[dict], sprache: str = "de") -> list[str]:
    """Zeilen für den Schlußbericht des Stapels — in der gewählten Sprache."""
    from . import regeln

    t = _BERICHT_TEXTE.get(sprache, _BERICHT_TEXTE["de"])
    zeilen: list[str] = []
    for nummer, eintrag in enumerate(ergebnisse, 1):
        name = Path(eintrag["quelle"]).name
        if eintrag["fehler"]:
            zeilen.append(t["fehler"] % (nummer, name, eintrag["fehler"]))
            continue
        teile = ", ".join("%s %d" % (regeln.bezeichnung(art, sprache), anzahl)
                          for art, anzahl in sorted(eintrag["zahlen"].items()))
        zeilen.append(t["zeile"] % (nummer, name, teile or t["nichts"]))
    return zeilen
