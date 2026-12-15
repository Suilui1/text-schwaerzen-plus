"""Gerundete Flächen, fünf Farbsätze, gleiche Schrift wie im JamMan-Werkzeug.

Anlaß (29.11.2026): Julius wollte für das Textwerkzeug „die gleiche GUI wie das JamMan-Tool".
Dieses Modul bringt die Gestaltung mit, ohne das JamMan-Werkzeug zu importieren:

  · fünf Farbsätze (Tag, Abend, Nacht, Kunstlicht neutral/warm), Text überall AAA
  · Knöpfe, Felder und Auswahlfelder als geglättete Flächen (Tk kann nicht glätten)
  · eine Schriftstaffel, die sich an Bildschirmgröße und Skalierung anpaßt

Die Rechnung für die Flächen ist dieselbe wie im JamMan-Werkzeug (signierter Abstand,
5×5-Abtastung, ein Bild je Feld) — sie ist dort gemessen und erprobt (29.11.2026).
"""
from __future__ import annotations

import sys
import tkinter as tk
import tkinter.font as tkfont
import tkinter.ttk as ttk

RADIUS = 10
HOEHE_MINDEST = 28
HOEHE_BERUEHRUNG = 44

SKALA = 1.0
SKALA_STEIGUNG = 441
SKALA_GRUND = 362

FARBSAETZE = {
    "tag": {
        "name": "Tag", "hintergrund": "#f6f3ec", "karte": "#ffffff",
        "knopf": "#e8e3d8", "liste": "#fffdf8", "rahmen": "#8f8677",
        "schrift": "#1b1916", "leise": "#4e473e", "auswahl": "#1d589c",
        "ton": "#185d34", "hinweis": "#64440d", "hinweis_flaeche": "#f0e6cd",
    },
    "abend": {
        "name": "Abend", "hintergrund": "#1c1b19", "karte": "#242220",
        "knopf": "#3a3733", "liste": "#151412", "rahmen": "#7a7268",
        "schrift": "#e9e2d6", "leise": "#d3c8bb", "auswahl": "#d28f40",
        "ton": "#e9e2d6", "hinweis": "#eebb66", "hinweis_flaeche": "#3a3320",
    },
    "nacht": {
        "name": "Nacht", "hintergrund": "#121110", "karte": "#1a1917",
        "knopf": "#2b2825", "liste": "#0c0b0a", "rahmen": "#6b635a",
        "schrift": "#c9c0b4", "leise": "#bdb3a6", "auswahl": "#c89352",
        "ton": "#c9c0b4", "hinweis": "#e7b560", "hinweis_flaeche": "#33301f",
    },
    "kunstlicht-neutral": {
        "name": "Kunstlicht neutral", "hintergrund": "#20242a", "karte": "#262a31",
        "knopf": "#39404a", "liste": "#171a1f", "rahmen": "#727a86",
        "schrift": "#e8ebef", "leise": "#cbd6e4", "auswahl": "#60a1e8",
        "ton": "#e8ebef", "hinweis": "#e3b469", "hinweis_flaeche": "#2a2f36",
    },
    "kunstlicht-warm": {
        "name": "Kunstlicht warm", "hintergrund": "#262320", "karte": "#2c2925",
        "knopf": "#413a32", "liste": "#1b1916", "rahmen": "#7d7264",
        "schrift": "#efe8dc", "leise": "#daccb9", "auswahl": "#d28f40",
        "ton": "#efe8dc", "hinweis": "#e2b574", "hinweis_flaeche": "#342f26",
    },
}

# Aktuell geltende Farben (setzt farbsatz_setzen)
FARBSATZ = "abend"
FARBE_HINTERGRUND = FARBSAETZE[FARBSATZ]["hintergrund"]
FARBE_KARTE = FARBSAETZE[FARBSATZ]["karte"]
FARBE_KNOPF = FARBSAETZE[FARBSATZ]["knopf"]
FARBE_LISTE = FARBSAETZE[FARBSATZ]["liste"]
FARBE_RAHMEN = FARBSAETZE[FARBSATZ]["rahmen"]
FARBE_SCHRIFT = FARBSAETZE[FARBSATZ]["schrift"]
FARBE_LEISE = FARBSAETZE[FARBSATZ]["leise"]
FARBE_AUSWAHL = FARBSAETZE[FARBSATZ]["auswahl"]
FARBE_TON = FARBSAETZE[FARBSATZ]["ton"]
FARBE_HINWEIS = FARBSAETZE[FARBSATZ]["hinweis"]
FARBE_HINWEIS_FLAECHE = FARBSAETZE[FARBSATZ]["hinweis_flaeche"]

_FLAECHEN_CACHE: dict = {}
MAC = sys.platform == "darwin"
WINDOWS = sys.platform.startswith("win")


def farbsatz_setzen(schluessel: str) -> str:
    """Setzt die Farbvariablen des Moduls. Gibt den wirklich gesetzten Schlüssel zurück."""
    global FARBSATZ, FARBE_HINTERGRUND, FARBE_KARTE, FARBE_KNOPF, FARBE_LISTE
    global FARBE_RAHMEN, FARBE_SCHRIFT, FARBE_LEISE, FARBE_AUSWAHL, FARBE_TON
    global FARBE_HINWEIS, FARBE_HINWEIS_FLAECHE
    if schluessel not in FARBSAETZE:
        schluessel = "abend"
    satz = FARBSAETZE[schluessel]
    FARBSATZ = schluessel
    FARBE_HINTERGRUND = satz["hintergrund"]
    FARBE_KARTE = satz["karte"]
    FARBE_KNOPF = satz["knopf"]
    FARBE_LISTE = satz["liste"]
    FARBE_RAHMEN = satz["rahmen"]
    FARBE_SCHRIFT = satz["schrift"]
    FARBE_LEISE = satz["leise"]
    FARBE_AUSWAHL = satz["auswahl"]
    FARBE_TON = satz["ton"]
    FARBE_HINWEIS = satz["hinweis"]
    FARBE_HINWEIS_FLAECHE = satz["hinweis_flaeche"]
    _FLAECHEN_CACHE.clear()
    return schluessel


def farbsatz_nach_uhrzeit() -> str:
    """7–18 Tag, 18–22 Abend, sonst Nacht — wie im JamMan-Werkzeug."""
    import datetime
    stunde = datetime.datetime.now().hour
    if 7 <= stunde < 18:
        return "tag"
    if 18 <= stunde < 22:
        return "abend"
    return "nacht"


def tk_fassung() -> float:
    """Tk-Fassung als Zahl — für den Ausgleich unter Tk 8.6 auf dem Mac."""
    try:
        import tkinter as _tk
        return float(_tk.TkVersion)
    except Exception:          # ohne Tk bleibt die gewohnte Größe
        return 0.0


def schrift(groesse: int, fest: bool = False, titel: bool = False,
            wichtig: bool = False):
    """Schriftstaffel wie im JamMan-Werkzeug (Familie, Mindestgrößen, Tk-Ausgleich).

    Titel in Helvetica (Windows: Segoe UI, Linux: DejaVu Sans), sonst die feste
    Schrift der Listen (Menlo/Consolas/DejaVu Sans Mono). Mindestens 10 Punkte,
    für Listen 11. Unter Tk 8.6 auf dem Mac derselbe 18/13-Ausgleich wie im
    JamMan-Werkzeug; ohne ihn sah die Textoberfläche dort ein Viertel kleiner aus.

    Gibt IMMER drei Elemente zurück (8.12.2026, CodeQL-Befund »mixed tuple returns«).
    """
    if MAC:
        name = "Helvetica" if titel else "Menlo"
    elif WINDOWS:
        name = "Segoe UI" if titel else "Consolas"
    else:
        name = "DejaVu Sans" if titel else "DejaVu Sans Mono"
    groesse = max(11 if wichtig else 10, round(groesse * SKALA))
    if MAC and tk_fassung() < 9.0:
        groesse = round(groesse * 18 / 13)
    return (name, groesse, "bold" if fest else "normal")


def hoehe_bei_skala(skala: float) -> float:
    """Rechnet eine Fensterhöhe aus der Skala (Grund + Steigung mal Skala)."""
    return SKALA_STEIGUNG * skala + SKALA_GRUND


def waehle_skala(dpi, bildschirm_hoehe: int, rand: int = 90) -> float:
    """Größte Skala, deren Höhe × DPI-Faktor auf den Bildschirm paßt (gemessene Gerade)."""
    faktor = (dpi / 96.0) if dpi else 1.0
    for skala in (1.0, 0.92, 0.85, 0.78, 0.72, 0.66, 0.6, 0.55, 0.5, 0.45, 0.4):
        if hoehe_bei_skala(skala) * faktor <= bildschirm_hoehe - rand:
            return skala
    # Reicht auch 0,4 nicht, wird die Skala gerechnet (29.11.2026 im JamMan-Werkzeug
    # aufgefallen: 900 px Höhe bei 175 % ergab 942 px und ragte unten heraus).
    if bildschirm_hoehe and faktor:
        platz = (bildschirm_hoehe - rand) / faktor
        return max(0.35, round((platz - SKALA_GRUND) / SKALA_STEIGUNG, 2))
    return 0.4


# ---------------------------------------------------------------- Flächen zeichnen
def mischen(a: str, b: str, anteil: float) -> str:
    """Mischt zwei Farben (#rrggbb) — für „aus" in hellen und dunklen Farbsätzen."""
    def teile(farbe):
        """Zerlegt »#rrggbb« in drei Zahlen (0–255)."""
        farbe = farbe.lstrip("#")
        return [int(farbe[i:i + 2], 16) for i in (0, 2, 4)]

    if not (a.startswith("#") and b.startswith("#")):
        return a
    ra, rb = teile(a), teile(b)
    return "#" + "".join("%02x" % round(x * (1 - anteil) + y * anteil)
                          for x, y in zip(ra, rb))


def _abstand(px, py, breite, hoehe, r, i):
    """Signierter Abstand zur gerundeten Form (0 = auf dem Rand, innen negativ)."""
    halb_b = breite / 2 - r - i
    halb_h = hoehe / 2 - r - i
    qx = abs(px - breite / 2) - halb_b
    qy = abs(py - hoehe / 2) - halb_h
    aussen = (max(qx, 0.0) ** 2 + max(qy, 0.0) ** 2) ** 0.5
    innen = min(max(qx, qy), 0.0)
    return aussen + innen - r


def flaeche_bild(breite, hoehe, fuellung, rand, staerke, aussen, master=None):
    """Das ganze Feld als EIN geglättetes Bild — Fläche in einem Zug, nur der Rand gerechnet."""
    # Der Zwischenspeicher gehört zu EINEM Tk-Interpreter. Wird ein Fenster zerstört und ein
    # neues gebaut, sind die alten Bilder ungültig („image … does not exist"). Deshalb die
    # Kennung des Interpreters in den Schlüssel (29.11.2026 im Test aufgefallen).
    # Kennung des Interpreters, zu dem das Bild gehört: das ist NICHT immer das erste
    # Hauptfenster (bei einem zweiten Fenster wäre das falsch — dann kämen Bilder aus einem
    # zerstörten Interpreter zurück).
    try:
        wurzel_kennung = id(master.tk) if master is not None else id(tk._default_root)
    except Exception:              # bewusst: ohne Fenster keine Kennung
        wurzel_kennung = 0
    # Namen wie »system« abfangen (12.12.2026): ttk-Widgets liefern als Hintergrund
    # keinen Hex-Wert. Vorher stürzte »Text ansehen« daran ab (int(»sy«, 16)).
    def _hex(wert):
        text = str(wert).strip()
        return text if text.startswith("#") and len(text) >= 7 else FARBE_HINTERGRUND

    fuellung, rand, aussen = _hex(fuellung), _hex(rand), _hex(aussen)
    schluessel = (wurzel_kennung, breite, hoehe, fuellung, rand, staerke, aussen)
    if schluessel in _FLAECHEN_CACHE:
        return _FLAECHEN_CACHE[schluessel]

    def zerlege(farbe):
        """Zerlegt »#rrggbb« in drei Zahlen (0–255)."""
        return [int(farbe.lstrip("#")[k:k + 2], 16) for k in (0, 2, 4)]

    innen_rgb, rand_rgb, aussen_rgb = zerlege(fuellung), zerlege(rand), zerlege(aussen)
    r = min(RADIUS, hoehe // 2, breite // 2)
    band = staerke / 2 + 1.4
    # `master` bindet das Bild an SEIN Fenster: sonst hängt es am ersten (vielleicht schon
    # zerstörten) Tk-Hauptfenster — dann kommt „image … does not exist".
    bild = tk.PhotoImage(master=master, width=breite, height=hoehe)
    bild.put(fuellung, to=(0, 0, breite, hoehe))

    def farbe_fuer(x, y):
        """Farbe eines Bildpunktes der Fläche; None heißt durchsichtig."""
        d = _abstand(x + 0.5, y + 0.5, breite, hoehe, r, 1)
        if d < -(band):
            return None
        if d > band:
            return aussen
        rand_summe = flaeche_summe = 0.0
        for sy in (0.1, 0.3, 0.5, 0.7, 0.9):
            for sx in (0.1, 0.3, 0.5, 0.7, 0.9):
                dd = _abstand(x + sx, y + sy, breite, hoehe, r, 1)
                if abs(dd) <= staerke / 2:
                    rand_summe += 1 / 25
                elif dd < 0:
                    flaeche_summe += 1 / 25
        rest = max(0.0, 1.0 - rand_summe - flaeche_summe)
        rgb = [round(innen_rgb[k] * flaeche_summe + rand_rgb[k] * rand_summe
                     + aussen_rgb[k] * rest) for k in range(3)]
        return "#{:02x}{:02x}{:02x}".format(*rgb)

    def setze(x, y):
        """Setzt einen Bildpunkt, wenn die Fläche dort eine Farbe hat."""
        farbe = farbe_fuer(x, y)
        if farbe:
            bild.put(farbe, (x, y))

    grenze = min(breite, r + int(band) + 2)
    for y in range(hoehe):
        for x in range(grenze):
            setze(x, y)
            if x < breite - 1 - x:
                setze(breite - 1 - x, y)
    mitte_x = breite // 2
    if breite - grenze > grenze:
        for y in range(hoehe):
            if y < r or y >= hoehe - r:
                farbe = farbe_fuer(mitte_x, y)
                if farbe:
                    bild.put(farbe, to=(grenze, y, breite - grenze, y + 1))
    _FLAECHEN_CACHE[schluessel] = bild
    return bild


# ---------------------------------------------------------------- Widgets
def elternfarbe(widget, vorgabe=None):
    """Die tatsächliche Hintergrundfarbe eines Elternteils (5.12.2026).

    Nötig, weil ein Knopf seine Ecken mit der Farbe seines Untergrunds füllt: auf einem
    ttk.Frame im Thema »clam« ist das nicht FARBE_HINTERGRUND, und der Unterschied
    erscheint als helle Kante am Knopf.
    """
    if vorgabe:
        return vorgabe
    try:
        farbe = str(widget.cget("bg"))
        if farbe:
            return farbe
    except Exception:
        pass
    try:
        stil = ttk.Style(widget)
        for name in ("Palette.TFrame", "TFrame"):
            farbe = stil.lookup(name, "background")
            if farbe:
                return str(farbe)
    except Exception:
        pass
    return FARBE_HINTERGRUND


class RunderKnopf:
    """Knopf mit runden Ecken und farbigem Rand; bildet die Schnittstelle von tk.Button nach."""

    def __init__(self, master, text="", command=None, state="normal", haupt=False,
                 breite=None, hoehe=None, **rest):
        """Zeichnet einen runden Knopf (kein tk.Button) auf eigener Leinwand."""
        self._text = text
        self._command = command
        self._state = state
        self._haupt = haupt
        self._gedrueckt = False
        self._ueber = False
        self._fokus = False
        self._gewaehlt = False
        self._plan = None

        zeilen = str(text).split("\n")
        try:
            # Die Schrift des Programms (mit SKALA), nicht TkDefaultFont: sonst bleiben
            # die Knöpfe bei kleiner Skalierung breit und die Kopfleiste paßt nie
            # (14.12.2026, Intel-Vollbild mit portugiesischer Beschriftung).
            _f = tkfont.Font(font=schrift(11))
            masse = max(_f.measure(z) for z in zeilen)
            zeilen_hoehe = _f.metrics("linespace") * len(zeilen) + int(12 * SKALA)
        except Exception:
            masse, zeilen_hoehe = max(len(z) for z in zeilen) * 8, 15 * len(zeilen) + 12
        self._breite = breite or max(int(84 * SKALA), masse + int(34 * SKALA))
        self._hoehe = hoehe or max(int(HOEHE_MINDEST * SKALA), zeilen_hoehe)
        self.flaeche = FARBE_KNOPF
        self.rand = FARBE_SCHRIFT if haupt else FARBE_RAHMEN
        self.schrift = FARBE_SCHRIFT
        if state == "disabled":
            self.schrift = FARBE_LEISE

        # Die Ecken des Knopfes werden mit der Farbe des UNTERGRUNDS gefüllt. Stand hier
        # immer FARBE_HINTERGRUND, zeigte der Knopf auf einem anders gefärbten Rahmen
        # (etwa ttk.Frame im Thema »clam«) helle Kanten — im Tag-Modus sichtbar
        # (Julius, 5.12.2026: »schau die kanten … im tag modus«).
        self._hintergrund = elternfarbe(master)
        self.leinwand = tk.Canvas(master, highlightthickness=0, bd=0,
                                  bg=self._hintergrund, height=self._hoehe,
                                  width=self._breite, takefocus=1)
        self.ist_knopf = True
        self.leinwand.ist_knopf = True
        self.leinwand.knopf_objekt = self
        self._binden()
        self.leinwand.bind("<Configure>", lambda e: self._plane_zeichnen())
        self._zeichne()

    # ---- Schnittstelle wie bei tk.Button
    def cget(self, schluessel):
        """Liest einen Wert wie bei einem tk-Widget (text, state)."""
        if schluessel == "text":
            return self._text
        if schluessel == "state":
            return self._state
        raise KeyError(schluessel)

    def configure(self, **kw):
        """Setzt Werte wie bei einem tk-Widget (text, state, command)."""
        if "text" in kw:
            self._text = kw["text"]
        if "state" in kw:
            self._state = kw["state"]
            self.schrift = FARBE_LEISE if self._state == "disabled" else FARBE_SCHRIFT
        self._plane_zeichnen()

    config = configure

    def invoke(self):
        """Löst den Befehl aus wie ein Klick; gesperrt bleibt gesperrt."""
        if self._state != "disabled" and self._command:
            self._command()

    def pack(self, *a, **k):
        """Legt den Knopf ins Fenster (wie tk.Widget.pack)."""
        self.leinwand.pack(*a, **k)

    def grid(self, *a, **k):
        """Setzt den Knopf ins Raster (wie tk.Widget.grid)."""
        self.leinwand.grid(*a, **k)

    def pack_forget(self):
        """Nimmt den Knopf aus dem Fenster."""
        self.leinwand.pack_forget()

    def winfo_manager(self):
        """Meldet, wie der Knopf gerade liegt (pack/grid/leer)."""
        return self.leinwand.winfo_manager()

    # ---- Zeichnen
    def _plane_zeichnen(self):
        """Zeichnet im Leerlauf neu, nicht mitten im Ereignis."""
        if self._plan is not None:
            try:
                self.leinwand.after_cancel(self._plan)
            except Exception:
                pass
        self._plan = self.leinwand.after(60, self._zeichne)

    def _zeichne(self):
        """Zeichnet Fläche, Rahmen und Beschriftung des Knopfes."""
        self._plan = None
        try:
            if not self.leinwand.winfo_exists():
                return
        except Exception:
            return
        c = self.leinwand
        c.delete("all")
        breite = c.winfo_width() or self._breite
        hoehe = c.winfo_height() or self._hoehe
        flaeche = self.flaeche
        staerke = 2 if (self._haupt or self._fokus or self._gewaehlt) else 1
        if self._gewaehlt and not self._gedrueckt:
            flaeche = FARBE_LISTE          # gewählter Knopf: hellere Fläche
        if self._gedrueckt:
            flaeche = FARBE_LISTE
        rand = self.rand
        if self._state == "disabled":
            rand = FARBE_RAHMEN
        bild = flaeche_bild(breite, hoehe, flaeche, rand, staerke, self._hintergrund,
                            master=c)
        c.create_image(0, 0, image=bild, anchor="nw")
        c._bild = bild                       # Referenz halten, sonst verschwindet es
        c.create_text(breite / 2, hoehe / 2, text=self._text, fill=self.schrift,
                      font=schrift(11), justify="center")
        # Fokus wird über die STÄRKE des Rahmens gezeigt, nicht über ein Rechteck
        # (30.11.2026): Hier stand ein `create_line` über die vier Ecken der Fläche — ein
        # eckiger Rahmen um einen runden Knopf. Julius sah das als „kaputte Knöpfe":
        # der gewählte Knopf („Pfeil") hatte einen hellen Kasten. Bei hoher Skalierung
        # (Retina) sieht man den Rahmen sofort.

    def _binden(self):
        """Bindet Maus und Tastatur; ein gesperrter Knopf reagiert nicht."""
        c = self.leinwand
        if self._state == "disabled":
            return
        c.bind("<Enter>", lambda e: self._hover(True))
        c.bind("<Leave>", lambda e: self._hover(False))
        c.bind("<Button-1>", lambda e: self._druck(True))
        c.bind("<ButtonRelease-1>", lambda e: self._druck(False))
        c.bind("<Return>", lambda e: (self.invoke(), "break")[1])
        c.bind("<space>", lambda e: (self.invoke(), "break")[1])
        # Fokus nur als stärkerer Rahmen — runde Form bleibt runde Form.
        c.bind("<FocusIn>", lambda e: self._fokus_setzen(True))
        c.bind("<FocusOut>", lambda e: self._fokus_setzen(False))

    def farben_erneuern(self):
        """Nach einem Farbsatzwechsel: Fläche, Rand und Schrift neu setzen und zeichnen."""
        self.flaeche = FARBE_KNOPF
        self.rand = FARBE_SCHRIFT if self._haupt else FARBE_RAHMEN
        self.schrift = FARBE_LEISE if self._state == "disabled" else FARBE_SCHRIFT
        # Der UNTERGRUND kann sich mit dem Farbsatz geändert haben (14.12.2026).
        # Anlaß: In der Tag-Ansicht lagen schwarze Rechtecke um die Knöpfe — die Ecken
        # waren noch mit dem dunklen Elternhintergrund des vorigen Satzes gefüllt.
        try:
            self._hintergrund = elternfarbe(self.leinwand.master)
        except Exception:          # bewusst: ohne Elternfenster bleibt der alte Wert
            pass
        self._zeichne()

    def als_gewaehlt(self, an: bool) -> None:
        """Zeigt an, ob dieser Knopf der GERADE GEWÄHLTE ist (30.11.2026).

        Julius: „die werkzeugauswahl ist unübersichtlich". Man konnte nicht sehen,
        welches Werkzeug gilt — die Knöpfe sahen alle gleich aus.
        """
        if self._gewaehlt == an:
            return
        self._gewaehlt = an
        self._plane_zeichnen()

    def _fokus_setzen(self, an: bool) -> None:
        """Merkt den Fokus und zeichnet nur bei Änderung neu."""
        if self._fokus == an:
            return
        self._fokus = an
        self._plane_zeichnen()

    def _hover(self, an):
        """Merkt Zeiger darüber/darunter und zeichnet neu."""
        self._ueber = an
        self._plane_zeichnen()

    def _druck(self, an):
        """Merkt gedrückt/losgelassen und zeichnet neu."""
        if an:
            try:
                self.leinwand.focus_set()
            except Exception:
                pass
        self._gedrueckt = an
        self._plane_zeichnen()
        if not an and self._ueber:
            self.invoke()


class RundesFeld:
    """Eingabefeld mit gerundetem Rand — bildet die Schnittstelle von tk.Entry nach."""

    def __init__(self, master, textvariable=None, breite=200, **rest):
        """Textfeld mit runder Umrandung; die Variable bleibt ein tk.StringVar."""
        self.variable = textvariable or tk.StringVar()
        self._breite = breite
        self.leinwand = tk.Canvas(master, highlightthickness=0, bd=0,
                                  bg=FARBE_HINTERGRUND,
                                  height=int((HOEHE_MINDEST + 4) * SKALA),
                                  width=breite, takefocus=0)
        self.ist_feld = True
        self.leinwand.ist_feld = True
        self.leinwand.feld_objekt = self
        self.eingabe = tk.Entry(self.leinwand, textvariable=self.variable, bd=0,
                                relief="flat", bg=FARBE_LISTE, fg=FARBE_SCHRIFT,
                                insertbackground=FARBE_SCHRIFT,
                                font=schrift(11), highlightthickness=0)
        self.eingabe.ist_feld = True
        self.eingabe.feld_objekt = self
        self.leinwand.bind("<Configure>", lambda e: self._lege())
        self._lege()
        self.leinwand.after(80, self._zeichne)

    # --- kleiner Text-Zugang (30.11.2026) -------------------------------------------
    # Anlaß: Im PDF-Editor stand `self.suchfeld.get()`, aber RundesFeld hatte KEIN get().
    # Der Klick auf »Finden« warf still eine Ausnahme — im Fenster ohne Konsole unsichtbar.
    # Julius sah nur: »suchen findet in pdf nichts«. Gefunden hat es die neue Prüfung
    # tests/pruefe_pdf_editor.py.
    def get(self) -> str:
        """Liest den Text des Feldes."""
        return self.variable.get()

    def set(self, wert: str) -> None:
        """Setzt den Text des Feldes."""
        self.variable.set(wert)

    def setze(self, wert: str) -> None:
        """Dasselbe wie set — deutscher Name wie in den übrigen Werkzeugen."""
        self.variable.set(wert)

    def fokus(self) -> None:
        """Setzt den Eingabefokus ins Feld."""
        try:
            self.eingabe.focus_set()
        except Exception:
            pass

    def _lege(self):
        """Paßt die Zeichenfläche an die Feldbreite an."""
        try:
            breite = self.leinwand.winfo_width() or self._breite
            hoehe = self.leinwand.winfo_height() or int((HOEHE_MINDEST + 4) * SKALA)
            self.eingabe.place(x=12, y=(hoehe - 20) // 2, width=breite - 24, height=20)
        except Exception:
            pass
        self._zeichne()

    def _zeichne(self):
        """Zeichnet Umrandung und Text des Feldes."""
        c = self.leinwand
        try:
            if not c.winfo_exists():
                return
        except Exception:
            return
        c.delete("flaeche")
        breite = c.winfo_width() or self._breite
        hoehe = c.winfo_height() or int((HOEHE_MINDEST + 4) * SKALA)
        bild = flaeche_bild(breite, hoehe, FARBE_LISTE, FARBE_RAHMEN, 1, FARBE_HINTERGRUND,
                            master=c)
        c.create_image(0, 0, image=bild, anchor="nw", tags="flaeche")
        c._bild = bild
        c.tag_lower("flaeche")

    def farben_erneuern(self):
        """Nach einem Farbsatzwechsel: Rahmen neu zeichnen UND das innere Feld umfärben."""
        try:
            self.eingabe.configure(bg=FARBE_LISTE, fg=FARBE_SCHRIFT,
                                   insertbackground=FARBE_SCHRIFT,
                                   disabledbackground=FARBE_LISTE,
                                   readonlybackground=FARBE_LISTE)
        except Exception:          # bewusst: manche Felder sind keine Entry
            pass
        self._zeichne()

    def pack(self, *a, **k):
        """Legt das Feld ins Fenster (wie tk.Widget.pack)."""
        self.leinwand.pack(*a, **k)

    def cget(self, schluessel):
        """Liest einen Wert wie bei einem tk-Widget (text)."""
        if schluessel == "text":
            return self.variable.get()
        raise KeyError(schluessel)

    def configure(self, **kw):
        """Setzt Werte wie bei einem tk-Widget (text, state)."""
        if "text" in kw:
            self.variable.set(kw["text"])

    config = configure


class RundeAuswahl:
    """Auswahlfeld mit gerundetem Rand; zeigt immer den geltenden Wert.

    Anlaß: `ttk.OptionMenu` zeigt den dritten Parameter als Anfangswert — im Feld stand
    dadurch immer der erste Eintrag. Hier wird der Wert aus der Variable gezeichnet.
    """

    def __init__(self, master, variable, *werte, command=None, breite=None,
                 state="normal", anzeige=None):
        """Auswahlfeld mit runder Umrandung; zeigt den gewählten Wert.

        `anzeige` bildet den gespeicherten Wert auf einen sichtbaren Text ab — für
        übersetzte Beschriftungen, ohne die deutsche Logik zu ändern (14.12.2026).
        """
        self.variable = variable
        self.werte = list(werte)
        self._anzeige = dict(anzeige or {})
        self._command = command
        # Zustand wie bei ttk.Combobox: »readonly« = bedienbar, »disabled« = grau.
        # Der Editor schaltet seine Felder je Werkzeug (nur die Dicke beim Pfeil usw.).
        self._state = state
        try:
            _f = tkfont.Font(font=schrift(11))
            masse = max(_f.measure(str(w)) for w in self.werte) if self.werte else 80
        except Exception:
            masse = 80
        self._breite = breite or max(int(110 * SKALA), masse + int(46 * SKALA))
        self.leinwand = tk.Canvas(master, highlightthickness=0, bd=0,
                                  bg=FARBE_HINTERGRUND,
                                  height=int(HOEHE_MINDEST * SKALA),
                                  width=self._breite, takefocus=1)
        self.ist_auswahl = True
        self.leinwand.ist_auswahl = True
        self.leinwand.auswahl_objekt = self
        self.leinwand.bind("<Button-1>", lambda e: self._menue())
        self.leinwand.bind("<Return>", lambda e: (self._menue(), "break")[1])
        self.leinwand.bind("<space>", lambda e: (self._menue(), "break")[1])
        self.leinwand.bind("<Configure>", lambda e: self._zeichne())
        try:
            variable.trace_add("write", lambda *a: self._zeichne())
        except Exception:
            pass
        self._zeichne()

    def _menue(self):
        """Öffnet das Auswahlmenü an der Stelle des Feldes."""
        if not self.werte or self._state == "disabled":
            return
        menue = tk.Menu(self.leinwand, tearoff=0, bg=FARBE_KARTE, fg=FARBE_SCHRIFT,
                        activebackground=FARBE_AUSWAHL, activeforeground=FARBE_SCHRIFT,
                        font=schrift(11))
        for wert in self.werte:
            menue.add_command(label=str(self._anzeige.get(wert, wert)),
                              font=schrift(11),
                              command=lambda w=wert: self._waehle(w))
        try:
            menue.tk_popup(self.leinwand.winfo_rootx(),
                           self.leinwand.winfo_rooty() + self.leinwand.winfo_height())
        finally:
            menue.grab_release()

    def _waehle(self, wert):
        """Setzt den gewählten Wert und meldet ihn über command."""
        self.variable.set(str(wert))
        self._zeichne()
        if self._command:
            self._command(str(wert))

    def cget(self, schluessel):
        """Liest einen Wert wie bei einem tk-Widget (text)."""
        if schluessel == "text":
            return self.variable.get()
        if schluessel == "values":
            return tuple(self.werte)
        if schluessel == "state":
            return self._state
        if schluessel == "current":
            try:
                return self.werte.index(self.variable.get())
            except ValueError:
                return -1
        raise KeyError(schluessel)

    def configure(self, **kw):
        """Setzt Werte wie bei einem tk-Widget (text, state)."""
        if "text" in kw:
            self.variable.set(kw["text"])
        if "state" in kw:
            self._state = kw["state"]
            self._zeichne()
        if "values" in kw:
            self.werte = list(kw["values"])
            self._zeichne()

    config = configure

    def farben_erneuern(self):
        """Zeichnet nach einem Farbwechsel neu."""
        self._zeichne()

    def pack(self, *a, **k):
        """Legt die Auswahl ins Fenster (wie tk.Widget.pack)."""
        self.leinwand.pack(*a, **k)

    def grid(self, *a, **k):
        """Setzt die Auswahl ins Raster (wie tk.Widget.grid)."""
        self.leinwand.grid(*a, **k)

    def _zeichne(self):
        """Zeichnet Umrandung, Text und Pfeil der Auswahl."""
        c = self.leinwand
        try:
            if not c.winfo_exists():
                return
        except Exception:
            return
        c.delete("all")
        breite = c.winfo_width() or self._breite
        hoehe = c.winfo_height() or HOEHE_MINDEST
        bild = flaeche_bild(breite, hoehe, FARBE_KNOPF, FARBE_RAHMEN, 1, FARBE_HINTERGRUND,
                            master=c)
        c.create_image(0, 0, image=bild, anchor="nw")
        c._bild = bild
        # Aus ist Aus (30.11.2026): Julius — „nicht sinnvolle knöpfe bei werkzeugauswahl
        # sollen ausgegraut sein". FARBE_LEISE war zu nah an der normalen Schrift; jetzt
        # wird sie zur Hälfte mit dem Hintergrund gemischt — in jedem Farbsatz deutlich
        # blasser, aber noch lesbar.
        aus = mischen(FARBE_LEISE, FARBE_HINTERGRUND, 0.5)
        schriftfarbe = aus if self._state == "disabled" else FARBE_SCHRIFT
        pfeilfarbe = mischen(FARBE_RAHMEN, FARBE_HINTERGRUND, 0.4) \
            if self._state == "disabled" else FARBE_LEISE
        sichtbar = self._anzeige.get(self.variable.get(), self.variable.get())
        c.create_text(12, hoehe / 2, text=sichtbar, fill=schriftfarbe,
                      font=schrift(11), anchor="w")
        c.create_polygon(breite - 16, hoehe / 2 - 2, breite - 8, hoehe / 2 - 2,
                         breite - 12, hoehe / 2 + 3, fill=pfeilfarbe,
                         outline=pfeilfarbe)


def farbsatz_anwenden(fenster):
    """Setzt den geltenden Farbsatz auf ein BESTEHENDES Fenster (kein Neuaufbau).

    Färbt Rahmen und Flächen nach und zieht die inneren Eingabefelder mit — ohne das blieben
    sie in den Farben des alten Satzes stehen (29.11.2026: „win10 suchfelder im tag modus
    aufdringlich schwarz").
    """
    def lauf(w):
        """Färbt Fenster und Widgets um, ohne sie neu zu bauen."""
        for kind in w.winfo_children():
            objekt = None
            for merkmal in ("knopf_objekt", "auswahl_objekt", "feld_objekt"):
                objekt = objekt or getattr(kind, merkmal, None)
            if objekt is not None and hasattr(objekt, "farben_erneuern"):
                objekt.farben_erneuern()
                continue
            try:
                klasse = kind.winfo_class()
                if klasse in ("Frame", "Toplevel", "Canvas"):
                    kind.configure(bg=FARBE_HINTERGRUND)
                elif klasse == "Label":
                    farbe = str(kind.cget("fg")).lower()
                    kind.configure(bg=FARBE_HINTERGRUND,
                                   fg=FARBE_LEISE if farbe in (FARBE_LEISE.lower(),)
                                   else FARBE_SCHRIFT)
                elif klasse == "Text":
                    kind.configure(bg=FARBE_LISTE, fg=FARBE_SCHRIFT,
                                   insertbackground=FARBE_SCHRIFT)
            except Exception:          # bewusst: nicht jedes Widget kennt diese Optionen
                pass
            lauf(kind)
    lauf(fenster)
    try:
        fenster.configure(bg=FARBE_HINTERGRUND)
    except Exception:                  # bewusst: Toplevel ohne bg
        pass

class Rolllbalken:
    """Senkrechter Rollbalken im Farbsatz — selbst gezeichnet.

    Anlaß 30.11.2026: Julius — im Editor „ein heller Streifen". GEMESSEN am Fensterbild:
    der ttk-Balken malte in #eeebe7 / #cfcdc8 (clam's lightcolor/darkcolor) und in
    #dcdad5, obwohl background und troughcolor längst im Farbsatz standen. Ein Versuch,
    lightcolor/darkcolor zu setzen, half nur halb — die Pfeilfelder blieben hell
    (#dcdad5). Deshalb: lieber selbst zeichnen, dann gibt es keine Theme-Überraschung.

    Bildet die Schnittstelle von ttk.Scrollbar nach: pack/grid, `set(first, last)`,
    `configure(command=…)`, `command`-Rückruf über `yview`.
    """

    BREITE = 14

    def __init__(self, master, command=None):
        """Schmaler Rollbalken, selbst gezeichnet (runde Enden, kein tk.Scrollbar)."""
        self.command = command or (lambda *a: None)
        self._erster = 0.0
        self._letzter = 1.0
        self._ziehen = False
        self._versatz = 0.0
        self.leinwand = tk.Canvas(master, width=self.BREITE, highlightthickness=0, bd=0,
                                  bg=FARBE_HINTERGRUND, takefocus=0)
        self.leinwand.bind("<Configure>", lambda e: self._zeichne())
        self.leinwand.bind("<ButtonPress-1>", self._druck)
        self.leinwand.bind("<B1-Motion>", self._bewegung)
        self.leinwand.bind("<ButtonRelease-1>", lambda e: self._ende())
        # Mausrad über dem Balken soll scrollen, nicht zoomen.
        self.leinwand.bind("<MouseWheel>", self._rad)

    # ---- Schnittstelle wie ttk.Scrollbar
    def pack(self, *a, **k):
        """Legt den Rollbalken ins Fenster."""
        self.leinwand.pack(*a, **k)

    def grid(self, *a, **k):
        """Setzt den Rollbalken ins Raster."""
        self.leinwand.grid(*a, **k)

    def set(self, erster, letzter):
        """Setzt den sichtbaren Bereich (0 bis 1), wie tk.Scrollbar.set."""
        try:
            self._erster, self._letzter = float(erster), float(letzter)
        except (TypeError, ValueError):
            return
        self._zeichne()

    def configure(self, **kw):
        """Setzt den Befehl (command) neu."""
        if "command" in kw:
            self.command = kw["command"]
        if "yscrollcommand" in kw:
            pass                      # meldet der Canvas, hier nicht nötig

    config = configure

    def farben_erneuern(self):
        """Zeichnet nach einem Farbwechsel neu."""
        self.leinwand.configure(bg=FARBE_HINTERGRUND)
        self._zeichne()

    # ---- Zeichnen
    def _masse(self):
        """Rechnet Lauf, Griff und Dicke aus dem sichtbaren Anteil."""
        hoehe = max(1, self.leinwand.winfo_height())
        sichtbar = max(0.02, self._letzter - self._erster)
        dicke = max(24, int(hoehe * sichtbar))
        oben = int(self._erster * hoehe)
        oben = min(oben, hoehe - dicke)
        return hoehe, oben, dicke

    def _zeichne(self):
        """Zeichnet Lauf und Griff des Rollbalkens."""
        c = self.leinwand
        try:
            if not c.winfo_exists():
                return
        except Exception:
            return
        c.delete("all")
        hoehe, oben, dicke = self._masse()
        if self._letzter - self._erster >= 0.999:
            return                    # alles sichtbar: kein Balken nötig
        mitte = self.BREITE / 2
        # Fläche des Balkens: schmale, abgerundete Bahn
        c.create_line(mitte, 2, mitte, hoehe - 2, fill=FARBE_RAHMEN, width=2)
        c.create_line(mitte, oben + 3, mitte, oben + dicke - 3,
                      fill=FARBE_LEISE, width=6, capstyle="round")

    # ---- Maus
    def _rad(self, ereignis):
        """Mausrad scrollt eine Einheit."""
        self.command("scroll", -1 if ereignis.delta > 0 else 1, "units")
        return "break"

    def _druck(self, ereignis):
        """Beginnt das Ziehen am Griff, sonst Sprung dorthin."""
        hoehe, oben, dicke = self._masse()
        if oben <= ereignis.y <= oben + dicke:
            self._ziehen = True
            self._versatz = ereignis.y - oben
        else:
            anteil = ereignis.y / max(1, hoehe)
            self.command("moveto", max(0.0, min(1.0, anteil - (self._letzter - self._erster) / 2)))

    def _bewegung(self, ereignis):
        """Zieht den Griff mit der Maus."""
        if not self._ziehen:
            return
        hoehe = max(1, self.leinwand.winfo_height())
        oberkante = (ereignis.y - self._versatz) / hoehe
        self.command("moveto", max(0.0, min(1.0, oberkante)))

    def _ende(self):
        """Beendet das Ziehen."""
        self._ziehen = False
