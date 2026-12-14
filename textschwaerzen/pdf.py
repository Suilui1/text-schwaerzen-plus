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
                 worte: set[str] | dict[int, set[str]] | None = None,
                 behalten: tuple[int, int, int, int] | None = None,
                 sprache: str = "de", skalierung: float = 2.0,
                 stand=None, durchsuchbar: bool = False,
                 erlaubt: set[str] | None = None) -> tuple[int, dict[str, int]]:
    """Schwärzt jede Seite und schreibt ein neues PDF. `stand(fertig, gesamt)` meldet den Stand.

    `worte` darf eine Menge sein (gilt für alle Seiten) oder ein Wörterbuch
    {Seitenzahl: Menge} — dann gilt jede Auswahl nur für ihre Seite (14.12.2026,
    Julius: »Wortliste je Seite oder aus allen Seiten«).
    """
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
                seiten_worte = (worte.get(nummer, set())
                                if isinstance(worte, dict) else worte)
                zahlen = schwaeze_datei(zwischen, bearbeitet, modus, seiten_worte,
                                        behalten, sprache, erlaubt)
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


_PRUEF_TEXTE = {
    "de": {
        "textebene_da": "Seite %d: Textebene aus der Erkennung (%d Zeichen)",
        "keine_textebene_gewuenscht": "Seite %d: keine Textebene — durchsuchbar war gewünscht!",
        "keine_textebene": "Seite %d: keine Textebene",
        "textebene_gefunden": "Seite %d: TEXTEBENE GEFUNDEN (%d Zeichen) — nicht in Ordnung!",
        "worte_weg": "Seite %d: keines der gewählten Wörter mehr sichtbar",
        "worte_sichtbar": "Seite %d: noch sichtbar: %s — nicht in Ordnung!",
        "nicht_pruefbar": "Seite %d: nicht prüfbar (%s)",
        "txt_worte_weg": "Textdatei: keines der gewählten Wörter mehr enthalten",
        "txt_worte_da": "Textdatei: noch enthalten: %s — nicht in Ordnung!",
        "txt_neu": "Textdatei: neu geschrieben",
        "bild_worte_weg": "Bild: keines der gewählten Wörter mehr sichtbar",
        "bild_worte_da": "Bild: noch sichtbar: %s — nicht in Ordnung!",
        "bild_neu": "Bild: neu geschrieben; ein Bild hat keine Textebene",
    },
    "en": {
        "textebene_da": "Page %d: text layer from recognition (%d characters)",
        "keine_textebene_gewuenscht": "Page %d: no text layer — searchable was requested!",
        "keine_textebene": "Page %d: no text layer",
        "textebene_gefunden": "Page %d: TEXT LAYER FOUND (%d characters) — not acceptable!",
        "worte_weg": "Page %d: none of the selected words is visible any more",
        "worte_sichtbar": "Page %d: still visible: %s — not acceptable!",
        "nicht_pruefbar": "Page %d: cannot be checked (%s)",
        "txt_worte_weg": "Text file: none of the selected words is contained any more",
        "txt_worte_da": "Text file: still contained: %s — not acceptable!",
        "txt_neu": "Text file: rewritten",
        "bild_worte_weg": "Image: none of the selected words is visible any more",
        "bild_worte_da": "Image: still visible: %s — not acceptable!",
        "bild_neu": "Image: rewritten; an image has no text layer",
    },
    "fr": {
        "textebene_da": "Page %d : couche de texte issue de la reconnaissance (%d caractères)",
        "keine_textebene_gewuenscht": "Page %d : aucune couche de texte — le format recherchable était demandé !",
        "keine_textebene": "Page %d : aucune couche de texte",
        "textebene_gefunden": "Page %d : COUCHE DE TEXTE TROUVÉE (%d caractères) — pas acceptable !",
        "worte_weg": "Page %d : aucun des mots choisis n'est plus visible",
        "worte_sichtbar": "Page %d : encore visible : %s — pas acceptable !",
        "nicht_pruefbar": "Page %d : non vérifiable (%s)",
        "txt_worte_weg": "Fichier texte : aucun des mots choisis n'est plus contenu",
        "txt_worte_da": "Fichier texte : encore contenu : %s — pas acceptable !",
        "txt_neu": "Fichier texte : réécrit",
        "bild_worte_weg": "Image : aucun des mots choisis n'est plus visible",
        "bild_worte_da": "Image : encore visible : %s — pas acceptable !",
        "bild_neu": "Image : réécrite ; une image n'a pas de couche de texte",
    },
    "es": {
        "textebene_da": "Página %d: capa de texto de la detección (%d caracteres)",
        "keine_textebene_gewuenscht": "Página %d: sin capa de texto — ¡se pidió que fuera buscable!",
        "keine_textebene": "Página %d: sin capa de texto",
        "textebene_gefunden": "Página %d: CAPA DE TEXTO ENCONTRADA (%d caracteres) — ¡no es correcto!",
        "worte_weg": "Página %d: ya no se ve ninguna de las palabras elegidas",
        "worte_sichtbar": "Página %d: aún visible: %s — ¡no es correcto!",
        "nicht_pruefbar": "Página %d: no comprobable (%s)",
        "txt_worte_weg": "Archivo de texto: ya no contiene ninguna de las palabras elegidas",
        "txt_worte_da": "Archivo de texto: aún contiene: %s — ¡no es correcto!",
        "txt_neu": "Archivo de texto: reescrito",
        "bild_worte_weg": "Imagen: ya no se ve ninguna de las palabras elegidas",
        "bild_worte_da": "Imagen: aún visible: %s — ¡no es correcto!",
        "bild_neu": "Imagen: reescrita; una imagen no tiene capa de texto",
    },
    "zh": {
        "textebene_da": "第 %d 页：识别出的文字层（%d 个字符）",
        "keine_textebene_gewuenscht": "第 %d 页：没有文字层——要求可搜索！",
        "keine_textebene": "第 %d 页：没有文字层",
        "textebene_gefunden": "第 %d 页：发现文字层（%d 个字符）——不合格！",
        "worte_weg": "第 %d 页：所选词语已不可见",
        "worte_sichtbar": "第 %d 页：仍然可见：%s——不合格！",
        "nicht_pruefbar": "第 %d 页：无法检查（%s）",
        "txt_worte_weg": "文本文件：所选词语已不再包含",
        "txt_worte_da": "文本文件：仍然包含：%s——不合格！",
        "txt_neu": "文本文件：已重写",
        "bild_worte_weg": "图片：所选词语已不可见",
        "bild_worte_da": "图片：仍然可见：%s——不合格！",
        "bild_neu": "图片：已重写；图片没有文字层",
    },
    "it": {
        "textebene_da": "Pagina %d: livello di testo dal riconoscimento (%d caratteri)",
        "keine_textebene_gewuenscht": "Pagina %d: nessun livello di testo — era richiesto ricercabile!",
        "keine_textebene": "Pagina %d: nessun livello di testo",
        "textebene_gefunden": "Pagina %d: LIVELLO DI TESTO TROVATO (%d caratteri) — non va bene!",
        "worte_weg": "Pagina %d: nessuna delle parole scelte è più visibile",
        "worte_sichtbar": "Pagina %d: ancora visibile: %s — non va bene!",
        "nicht_pruefbar": "Pagina %d: non verificabile (%s)",
        "txt_worte_weg": "File di testo: nessuna delle parole scelte è più contenuta",
        "txt_worte_da": "File di testo: ancora contenuto: %s — non va bene!",
        "txt_neu": "File di testo: riscritto",
        "bild_worte_weg": "Immagine: nessuna delle parole scelte è più visibile",
        "bild_worte_da": "Immagine: ancora visibile: %s — non va bene!",
        "bild_neu": "Immagine: riscritta; un'immagine non ha livello di testo",
    },
    "pt": {
        "textebene_da": "Página %d: camada de texto do reconhecimento (%d caracteres)",
        "keine_textebene_gewuenscht": "Página %d: sem camada de texto — pesquisável era o pedido!",
        "keine_textebene": "Página %d: sem camada de texto",
        "textebene_gefunden": "Página %d: CAMADA DE TEXTO ENCONTRADA (%d caracteres) — não está certo!",
        "worte_weg": "Página %d: nenhuma das palavras escolhidas está visível",
        "worte_sichtbar": "Página %d: ainda visível: %s — não está certo!",
        "nicht_pruefbar": "Página %d: não verificável (%s)",
        "txt_worte_weg": "Ficheiro de texto: nenhuma das palavras escolhidas está contida",
        "txt_worte_da": "Ficheiro de texto: ainda contém: %s — não está certo!",
        "txt_neu": "Ficheiro de texto: reescrito",
        "bild_worte_weg": "Imagem: nenhuma das palavras escolhidas está visível",
        "bild_worte_da": "Imagem: ainda visível: %s — não está certo!",
        "bild_neu": "Imagem: reescrita; uma imagem não tem camada de texto",
    },
    "ja": {
        "textebene_da": "%d ページ：認識によるテキスト層（%d 文字）",
        "keine_textebene_gewuenscht": "%d ページ：テキスト層がありません——検索可能を希望していました！",
        "keine_textebene": "%d ページ：テキスト層がありません",
        "textebene_gefunden": "%d ページ：テキスト層が見つかりました（%d 文字）——不適切です！",
        "worte_weg": "%d ページ：選んだ単語はもう見えません",
        "worte_sichtbar": "%d ページ：まだ見えます：%s——不適切です！",
        "nicht_pruefbar": "%d ページ：確認できません（%s）",
        "txt_worte_weg": "テキストファイル：選んだ単語はもう含まれていません",
        "txt_worte_da": "テキストファイル：まだ含まれています：%s——不適切です！",
        "txt_neu": "テキストファイル：書き直しました",
        "bild_worte_weg": "画像：選んだ単語はもう見えません",
        "bild_worte_da": "画像：まだ見えます：%s——不適切です！",
        "bild_neu": "画像：書き直しました。画像にはテキスト層がありません",
    },
}


def pruefe_ergebnis(ziel: Path, modus: str, worte=None,
                    durchsuchbar: bool = False, sprache: str = "deu",
                    ui: str = "de") -> list[str]:
    """Prüft das Ergebnis: keine alte Textebene, gewählte Wörter nicht mehr sichtbar.

    Anlaß 14.12.2026 (Julius: »Prüfknopf ›Ist der Text wirklich weg?‹«): Der Bericht
    nennt je Seite, ob eine Textebene übrig ist, und prüft bei der Wortliste, ob eines
    der gewählten Wörter im Ergebnis noch lesbar ist (per Erkennung auf der Ausgabe).
    Der Bericht ist in allen acht Sprachen der Oberfläche (`ui`).
    """
    from .erkennung import erkenne_worte

    t = _PRUEF_TEXTE.get(ui, _PRUEF_TEXTE["de"])
    zeilen: list[str] = []
    endung = ziel.suffix.lower()
    if endung == ".pdf":
        fitz = _fitz()
        with fitz.open(ziel) as dokument:
            for nummer, seite in enumerate(dokument, 1):
                text = seite.get_text().strip()
                if durchsuchbar:
                    zeilen.append(
                        t["textebene_da"] % (nummer, len(text)) if text else
                        t["keine_textebene_gewuenscht"] % nummer)
                else:
                    zeilen.append(
                        t["keine_textebene"] % nummer if not text else
                        t["textebene_gefunden"] % (nummer, len(text)))
                if modus != "worte" or not worte:
                    continue
                seiten_worte = (worte.get(nummer, set())
                                if isinstance(worte, dict) else worte)
                if not seiten_worte:
                    continue
                import tempfile

                with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                    bild = Path(tmp.name)
                try:
                    seite.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False).save(bild)
                    gefunden = sorted({w.text for w in erkenne_worte(bild, sprache)
                                       if w.text in seiten_worte})
                except Exception as fehler:
                    zeilen.append(t["nicht_pruefbar"] % (nummer, fehler))
                    continue
                finally:
                    bild.unlink(missing_ok=True)
                zeilen.append(
                    t["worte_weg"] % nummer
                    if not gefunden else
                    t["worte_sichtbar"] % (nummer, ", ".join(gefunden)))
        return zeilen

    if endung in (".txt", ".md"):
        text = ziel.read_text(encoding="utf-8", errors="replace")
        if modus == "worte" and worte:
            menge = (set().union(*worte.values()) if isinstance(worte, dict) else set(worte))
            gefunden = sorted(w for w in menge if w in text)
            zeilen.append(
                t["txt_worte_weg"]
                if not gefunden else
                t["txt_worte_da"] % ", ".join(gefunden))
        else:
            zeilen.append(t["txt_neu"])
        return zeilen

    if modus == "worte" and worte:
        menge = (set().union(*worte.values()) if isinstance(worte, dict) else set(worte))
        gefunden = sorted({w.text for w in erkenne_worte(ziel, sprache)
                           if w.text in menge})
        zeilen.append(
            t["bild_worte_weg"]
            if not gefunden else
            t["bild_worte_da"] % ", ".join(gefunden))
    else:
        zeilen.append(t["bild_neu"])
    return zeilen
