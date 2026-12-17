"""Markieren von Hand: Kästen, Text, Markieren, Unter-/Durchstreichen, Pfeile, Ellipsen,
Stempel und Verwischen — das, was ein Markier-Programm wie Whiteout kann.

Warum getrennt von der Oberfläche: die Zeichenfunktion lässt sich ohne Fenster prüfen.
Ein Kasten, der im Fenster richtig aussieht, aber im gespeicherten Bild woanders liegt,
wäre der schlimmste Fehler — also wird sie kopflos getestet.

Alle Maße sind in BILD-PIXELN, Ursprung links oben. Das Fenster rechnet nur zum Anzeigen um.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SCHWARZ = (0, 0, 0)
GELB = (255, 235, 0)
ROT = (200, 30, 30)
BLAU = (30, 90, 200)

STILE = {
    "weich": "Weichzeichnen",
    "mosaik": "Mosaik",
    "pixel": "Verpixeln",
}

STEMPEL = ["GEPRÜFT", "VERTRAULICH", "KOPIE", "ENTWURF", "UNGÜLTIG", "BEZAHLT", "ERLEDIGT"]

ARTEN = {
    # Farbe steht NICHT mehr im Namen (30.11.2026): Julius — »knopf markieren gelb ist
    # sinnlos, da ich markierungsfarben auswählen kann«. Die Farbe kommt aus dem Feld
    # »Farbe« links neben »Dicke«.
    # »Schwärzen« statt »Kasten« (5.12.2026). Julius: »kasten funktioniert mit speichern,
    # sollte aber schwärzen sein in allen versionen, da markieren das schon abdeckt«.
    # Das Werkzeug füllt IMMER schwarz (keine Farbwahl) — wie auf Android, wo »Schwärzen«
    # das erste Werkzeug ist. Der Schlüssel bleibt »kasten«, damit alte Markierungen gültig
    # bleiben; nur der Name und die Farbe ändern sich.
    "kasten": "Schwärzen",
    "markieren": "Markieren",
    "unterstreichen": "Unterstreichen",
    "durchstreichen": "Durchstreichen",
    "linie": "Linie",
    "pfeil": "Pfeil",
    "ellipse": "Ellipse",
    "text": "Text",
    "stempel": "Stempel",
    "verwischen": "Verwischen",
}


@dataclass
class Form:
    """Ein Hingemaltes."""
    art: str
    x1: int
    y1: int
    x2: int
    y2: int
    text: str = ""
    farbe: tuple[int, int, int] = SCHWARZ
    dicke: int = 4
    feld: dict = field(default_factory=dict)


def _schrift(groesse: int):
    """Lädt die erste vorhandene Systemschrift für die Beschriftung."""
    for pfad in ("/System/Library/Fonts/Supplemental/Arial.ttf",
                 "/Library/Fonts/Arial.ttf",
                 "C:/Windows/Fonts/arial.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(pfad, groesse)
        except Exception:
            continue
    return ImageFont.load_default()


# Pfeil-Stile wie in der Mac- und Android-Fassung (Julius, 27.11.2026: „pfeilstile fehlen").
PFEIL_STILE = {"rechts": "Pfeil rechts", "links": "Pfeil links",
               "beide": "Beidseitig", "linie": "Nur Linie"}


def _pfeilspitze(zeichner: ImageDraw.ImageDraw, form: Form) -> None:
    """Setzt die Spitze(n) je Stil: rechts, links, beidseitig oder gar keine."""
    import math
    stil = form.feld.get("richtung", "rechts")
    if stil == "linie":
        return
    laenge = max(8, form.dicke * 4)
    winkel = math.atan2(form.y2 - form.y1, form.x2 - form.x1)
    enden = []
    if stil in ("rechts", "beide"):
        enden.append((form.x2, form.y2, winkel))
    if stil in ("links", "beide"):
        enden.append((form.x1, form.y1, winkel + math.pi))
    for x0, y0, richtung in enden:
        for versatz in (0.45, -0.45):
            x = x0 - laenge * math.cos(richtung - versatz)
            y = y0 - laenge * math.sin(richtung - versatz)
            zeichner.line((x0, y0, x, y), fill=(*form.farbe, 255),
                          width=max(1, form.dicke))


def _strich_geglaettet(ebene: Image.Image, form: Form, faktor: int = 4) -> None:
    """Zeichnet eine Linie oder einen Pfeil mit geglätteten Kanten.

    ImageDraw.line zeichnet ohne Kantenglättung (17.12.2026: Julius sah bei 58 %
    deutliche Treppenstufen, auch im gespeicherten PDF). Deshalb wird nur der
    kleine Ausschnitt um den Strich in ``faktor``-facher Größe gezeichnet und
    danach mit LANCZOS auf die Zielgröße heruntergerechnet. Die transparente
    Fläche trägt schon die Strichfarbe, sonst entstünde beim Verkleinern ein
    dunkler Saum aus den transparenten schwarzen Randpixeln.

    Die Form selbst bleibt unverändert; das Ergebnis wird in ``ebene``
    eingerechnet. Pfeilspitzenlänge und Strichdicke wachsen mit dem Faktor.
    """
    import math

    if form.art not in ("linie", "pfeil"):
        return
    spitze = max(8, form.dicke * 4) if form.art == "pfeil" else 0
    rand = math.ceil(spitze + form.dicke + 3)
    links = max(0, math.floor(min(form.x1, form.x2)) - rand)
    oben = max(0, math.floor(min(form.y1, form.y2)) - rand)
    rechts = min(ebene.width - 1, math.ceil(max(form.x1, form.x2)) + rand)
    unten = min(ebene.height - 1, math.ceil(max(form.y1, form.y2)) + rand)
    if rechts < links or unten < oben:
        return
    breite, hoehe = rechts - links + 1, unten - oben + 1
    gross = Image.new("RGBA", (breite * faktor, hoehe * faktor), (*form.farbe, 0))
    zeichner = ImageDraw.Draw(gross)
    skaliert = Form(
        form.art,
        (form.x1 - links) * faktor,
        (form.y1 - oben) * faktor,
        (form.x2 - links) * faktor,
        (form.y2 - oben) * faktor,
        text=form.text,
        farbe=form.farbe,
        dicke=max(1, round(form.dicke * faktor)),
        feld=dict(form.feld),
    )
    zeichner.line((skaliert.x1, skaliert.y1, skaliert.x2, skaliert.y2),
                  fill=(*form.farbe, 255), width=skaliert.dicke)
    if form.art == "pfeil":
        _pfeilspitze(zeichner, skaliert)
    klein = gross.resize((breite, hoehe), Image.LANCZOS)
    ebene.alpha_composite(klein, (links, oben))


def _verwischen(bild: Image.Image, form: Form) -> Image.Image:
    """Bereich unkenntlich machen — nach Stil: weichzeichnen, Mosaik oder verpixeln.

    Alle drei löschen die Lesbarkeit; unterschiedlich ist nur das Aussehen. Am 24.11.2026
    auf Wunsch ergänzt (Whiteout bietet die Wahl ebenfalls).
    """
    links, rechts = sorted((form.x1, form.x2))
    oben, unten = sorted((form.y1, form.y2))
    kasten = (max(0, links), max(0, oben), min(bild.width, rechts), min(bild.height, unten))
    if kasten[2] <= kasten[0] or kasten[3] <= kasten[1]:
        return bild
    stil = form.feld.get("stil", "weich")
    # STÄRKE AUS DER GRÖSSE, NICHT FEST (1.12.2026): Julius — »das verwischen von
    # mehrseitigen pdf ist immer noch nicht sichtbar«. Ursache gemessen: die Stärke war
    # fest 12 Pixel. In der VORSCHAU (Seite auf 19 % verkleinert) wirkt das kräftig, im
    # GESPEICHERTEN PDF (volle Auflösung, 1240 × 1755) verwischt es die Schrift kaum.
    # Jetzt richtet sich die Stärke nach dem Bereich: halbe kurze Seite, mindestens 8.
    breite_kasten = kasten[2] - kasten[0]
    hoehe_kasten = kasten[3] - kasten[1]
    gewuenscht = int(form.feld.get("staerke", 0) or 0)
    staerke = gewuenscht if gewuenscht >= 2 else max(8, min(breite_kasten, hoehe_kasten) // 2)
    ausschnitt = bild.crop(kasten)

    if stil == "mosaik":
        bloecke = max(2, staerke * 2)
        klein = ausschnitt.resize((max(1, ausschnitt.width // bloecke),
                                   max(1, ausschnitt.height // bloecke)), Image.BILINEAR)
        fertig = klein.resize(ausschnitt.size, Image.NEAREST)
    elif stil == "pixel":
        klein = ausschnitt.resize((max(1, ausschnitt.width // staerke),
                                   max(1, ausschnitt.height // staerke)), Image.NEAREST)
        fertig = klein.resize(ausschnitt.size, Image.NEAREST)
    else:  # weich
        fertig = ausschnitt.filter(ImageFilter.GaussianBlur(staerke))

    kopie = bild.copy()
    kopie.paste(fertig, kasten[:2])
    return kopie


def zeichne_formen(bild: Image.Image, formen: list[Form]) -> Image.Image:
    """Malt alle Formen der Reihe nach auf eine Kopie des Bildes."""
    grund = bild.convert("RGBA")
    for form in formen:
        if form.art == "verwischen":
            grund = _verwischen(grund.convert("RGB"), form).convert("RGBA")
            continue
        ebene = Image.new("RGBA", grund.size, (0, 0, 0, 0))
        zeichner = ImageDraw.Draw(ebene)
        links, rechts = sorted((form.x1, form.x2))
        oben, unten = sorted((form.y1, form.y2))
        farbe = (*form.farbe, 255)

        if form.art == "kasten":
            # Schwärzen ist immer schwarz (5.12.2026) — egal welche Farbe im Feld steht.
            zeichner.rectangle((links, oben, rechts, unten), fill=(0, 0, 0, 255))
        elif form.art == "markieren":
            zeichner.rectangle((links, oben, rechts, unten), fill=(*form.farbe, 110))
        elif form.art == "linie":
            _strich_geglaettet(ebene, form)
        elif form.art == "unterstreichen":
            zeichner.line((links, unten, rechts, unten), fill=farbe, width=max(2, form.dicke))
        elif form.art == "durchstreichen":
            mitte = (oben + unten) // 2
            zeichner.line((links, mitte, rechts, mitte), fill=farbe, width=max(2, form.dicke))
        elif form.art == "pfeil":
            _strich_geglaettet(ebene, form)
        elif form.art == "ellipse":
            zeichner.ellipse((links, oben, rechts, unten), outline=farbe, width=max(2, form.dicke))
        elif form.art in ("text", "stempel"):
            hoehe = max(10, int(form.feld.get("groesse", form.dicke * 6)))
            schrift = _schrift(hoehe)
            if form.art == "stempel":
                zeichner.rectangle((links, oben, rechts, unten), fill=(*form.farbe, 235))
                zeichner.text((links + 8, oben + 6), form.text, fill=(255, 255, 255, 255), font=schrift)
            else:
                zeichner.text((links, oben), form.text, fill=farbe, font=schrift)
        grund = Image.alpha_composite(grund, ebene)
    return grund.convert("RGB")


def speichere(bild: Image.Image, ziel: Path) -> Path:
    """Speichert im Format der Endung: PNG, JPEG oder PDF.

    Anlaß (27.11.2026): Julius — „bearbeitete bilder und texte, formate beim speichern
    anbieten". PNG für Screenshots (scharf, verlustfrei), JPEG für Fotos (klein), PDF
    zum Weitergeben (eine Bildseite, nicht durchsuchbar).
    """
    endung = ziel.suffix.lower()
    if endung == ".pdf":
        bild.convert("RGB").save(ziel, "PDF", resolution=150.0)
    elif endung in (".jpg", ".jpeg"):
        # Hohe Qualität: die Schwärzung soll scharf bleiben, gespart wird am Foto.
        bild.convert("RGB").save(ziel, "JPEG", quality=92, optimize=True)
    elif endung == ".png":
        bild.save(ziel, "PNG", optimize=True)
    else:
        raise ValueError("Unbekanntes Format: " + (endung or "(ohne Endung)"))
    return ziel


def baue_pdf(seiten: list[Image.Image], formen: list[list[Form]],
             masse: list[tuple[float, float]], ziel: Path) -> Path:
    """Mehrseitiges PDF aus gerasterten Seiten — jede Seite mit ihren Markierungen.

    Wird ausgelagert, damit der Zusammenbau ohne Fenster geprüft werden kann: bei PDFs ist
    das der Schritt, bei dem Seiten verrutschen oder verlorengehen können.
    """
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz

    neu = fitz.open()
    for nummer, bild in enumerate(seiten):
        fertig = zeichne_formen(bild, formen[nummer])
        zwischen = ziel.with_name(ziel.stem + "-seite%d.png" % (nummer + 1))
        fertig.save(zwischen)
        breite, hoehe = masse[nummer] if masse[nummer][0] else (fertig.width, fertig.height)
        seite = neu.new_page(width=breite, height=hoehe)
        seite.insert_image(seite.rect, filename=str(zwischen))
        zwischen.unlink(missing_ok=True)
    neu.save(ziel)
    neu.close()
    return ziel
