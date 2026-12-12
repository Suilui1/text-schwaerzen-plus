"""PDF: jede Seite rastern, schwärzen, als neues PDF schreiben.

Warum rastern (24.11.2026): Kästen über den Text zu malen sieht gut aus, aber der Text steht
weiter darunter und lässt sich markieren und kopieren. Mit PyMuPDF wird jede Seite zu einem
Bild — das Ergebnis ist nicht mehr durchsuchbar, dafür ist nichts mehr zu holen.
"""
from __future__ import annotations

from pathlib import Path

from .masken import schwaeze_datei


def _fitz():
    """PyMuPDF erst beim PDF holen — nicht beim Import.

    Anlaß (25.11.2026, bei der Prüfung der Rechner-Fassung gemessen): `pdf.py` holte
    PyMuPDF oben in der Datei. Damit scheiterte auch das Schwärzen von BILDERN und
    TEXTDATEIEN, wenn PyMuPDF fehlte — obwohl es dafür gar nicht gebraucht wird.
    """
    try:
        import pymupdf as fitz
    except ImportError:  # ältere Fassungen
        import fitz
    return fitz


def seitenzahl(pdf: Path) -> int:
    """Anzahl der Seiten eines PDFs."""
    with _fitz().open(pdf) as dokument:
        return dokument.page_count


def schwaeze_pdf(quelle: Path, ziel: Path, modus: str = "gezielt",
                 worte: set[str] | None = None,
                 behalten: tuple[int, int, int, int] | None = None,
                 sprache: str = "de", skalierung: float = 2.0,
                 stand=None, durchsuchbar: bool = False) -> tuple[int, dict[str, int]]:
    """Schwärzt jede Seite und schreibt ein neues PDF. `stand(fertig, gesamt)` meldet den Stand."""
    import tempfile

    fitz = _fitz()
    gesamt: dict[str, int] = {}
    with fitz.open(quelle) as alt, fitz.open() as neu:
        for nummer, seite in enumerate(alt, start=1):
            if stand:
                stand(nummer, alt.page_count)
            kasten = seite.rect
            pixmap = seite.get_pixmap(matrix=fitz.Matrix(skalierung, skalierung), alpha=False)
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                zwischen = Path(tmp.name)
            try:
                pixmap.save(zwischen)
                bearbeitet = zwischen.with_name(zwischen.stem + "-geschwaerzt.png")
                zahlen = schwaeze_datei(zwischen, bearbeitet, modus, worte, behalten, sprache)
                for art, anzahl in zahlen.items():
                    gesamt[art] = gesamt.get(art, 0) + anzahl
                neue_seite = neu.new_page(width=kasten.width, height=kasten.height)
                neue_seite.insert_image(kasten, filename=str(bearbeitet))
                if durchsuchbar:
                    _textebene(neue_seite, bearbeitet, sprache, skalierung)
                bearbeitet.unlink(missing_ok=True)
            finally:
                zwischen.unlink(missing_ok=True)
        neu.save(ziel)
        return nummer, gesamt


def _textebene(seite, bild: Path, sprache: str, skalierung: float) -> None:
    """Schreibt die sichtbaren Wörter unsichtbar als Textebene ins PDF.

    Die Erkennung läuft auf dem BEREITS geschwärzten Bild: geschwärzte Stellen
    sind schwarz und liefern keine Wörter. In die Textebene kommt also nur, was
    man auch sieht. Dadurch bleibt das PDF durchsuchbar, ohne den entfernten
    Text zurückzuholen.
    """
    from .erkennung import erkenne_worte

    try:
        woerter = erkenne_worte(bild, sprache=sprache)
    except Exception:
        return  # Lieber ein Bild-PDF als ein Fehler beim Schwärzen.
    for wort in woerter:
        try:
            seite.insert_text(
                (wort.links / skalierung, (wort.oben + wort.hoehe) / skalierung),
                wort.text,
                fontname="helv",
                fontsize=max(1.0, wort.hoehe / skalierung * 0.9),
                render_mode=3,          # unsichtbar
            )
        except Exception:
            continue
