"""Der Markier-Editor: alle Werkzeuge, Zoom, Rückgängig, PDF-Seiten, Textsuche.

Was ein Markier-Programm wie Whiteout kann, ist hier versammelt: Kästen, Markieren,
Unter-/Durchstreichen, Linien, Pfeile, Ellipsen, Text, Stempel, Verwischen — dazu
Seiten blättern bei PDFs und nach Text suchen.

Gespeichert wird immer als Bild (auch beim PDF): Bemaltes bleibt sonst unter dem
Originaltext und wäre mit Markieren und Kopieren wieder zu holen.
"""
from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk
from typing import Callable

from PIL import Image, ImageTk

from . import namen
from .markieren import ARTEN, PFEIL_STILE, STEMPEL, STILE, Form, baue_pdf, speichere, zeichne_formen

WAHL_FARBEN = {"Schwarz": (0, 0, 0), "Rot": (200, 30, 30), "Gelb": (255, 235, 0),
              "Blau": (30, 90, 200), "Grün": (20, 140, 60), "Weiß": (255, 255, 255)}
FARBEN = {"kasten": (0, 0, 0), "markieren": (255, 235, 0), "unterstreichen": (0, 0, 0),
          "durchstreichen": (200, 30, 30), "linie": (0, 0, 0), "pfeil": (30, 90, 200),
          "ellipse": (200, 30, 30), "text": (200, 30, 30), "stempel": (200, 30, 30),
          "verwischen": (0, 0, 0)}
ANZEIGE = {"kasten": "#000000", "markieren": "#ffeb00", "unterstreichen": "#000000",
           "durchstreichen": "#c81e1e", "linie": "#000000", "pfeil": "#1e5ac8",
           "ellipse": "#c81e1e", "text": "#c81e1e", "stempel": "#c81e1e",
           "verwischen": "#777777"}
SKALIERUNG = 2.0


def begrenze(form: Form, breite: int, hoehe: int) -> Form:
    """Schneidet eine Markierung am Bildrand ab — nur für Anzeige und Ergebnis.

    Anlaß 30.11.2026: Julius konnte unter Windows einen Pfeil »weit ausserhalb des
    gewählten bildes« ziehen; im gespeicherten Bild war er dann nicht zu sehen. Die
    gespeicherte Form bleibt, wie sie gezogen wurde; gezeichnet wird nur der Teil im Bild.
    """
    def k(x: float, grenze: int) -> int:
        """Begrenzt einen Wert auf 0 bis zur Grenze (Bildpunkte)."""
        return max(0, min(grenze, int(x)))

    return Form(form.art, k(form.x1, breite), k(form.y1, hoehe),
                k(form.x2, breite), k(form.y2, hoehe),
                text=form.text, farbe=form.farbe, dicke=form.dicke, feld=dict(form.feld))


class Dokument:
    """Bild oder PDF, seitenweise als Bild — plus die Formen je Seite."""

    def __init__(self, pfad: Path):
        """Legt eine Form mit ihren Grenzen an."""
        self.pfad = pfad
        self.ist_pdf = pfad.suffix.lower() == ".pdf"
        self.seiten: list[Image.Image] = []
        self.formen: list[list[Form]] = []
        # Drehen/Ziehen an den Endpunkten (Julius, 25.11.2026: „drehen am Endpunkt")
        self.griff: str | None = None
        self.seiten_masse: list[tuple[float, float]] = []
        if self.ist_pdf:
            try:
                import pymupdf as fitz
            except ImportError:
                import fitz
            with fitz.open(pfad) as dokument:
                for seite in dokument:
                    pixmap = seite.get_pixmap(matrix=fitz.Matrix(SKALIERUNG, SKALIERUNG), alpha=False)
                    bild = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
                    self.seiten.append(bild)
                    self.formen.append([])
                    self.seiten_masse.append((seite.rect.width, seite.rect.height))
        else:
            self.seiten.append(Image.open(pfad).convert("RGB"))
            self.formen.append([])
            self.seiten_masse.append((0.0, 0.0))


class Editor:
    """Der Bild- und PDF-Editor: Seiten, Formen, Werkzeuge und Auswahl."""
    def __init__(self, pfad: Path, sprache: str = "de",
                 bei_gespeichert: Callable[[Path], None] | None = None):
        # Die Sprache wird für den Dateinamen gebraucht (-bearbeitet / -edited).
        # Sie fehlte hier (27.11.2026): der Speichern-Knopf warf eine Ausnahme, und im
        # Windows-Paket ohne Konsole blieb „kein Speicherdialog sichtbar" — ohne Meldung,
        # weil stderr ins Leere schreibt.
        """Lädt das Bild oder PDF und baut das Fenster."""
        self.sprache = sprache
        self.bei_gespeichert = bei_gespeichert
        from .editor_texte import TEXTE as _ED
        self.t = _ED.get(sprache, _ED["de"])
        self.dokument = Dokument(pfad)
        self.seite = 0
        self.werkzeug = "kasten"
        self.zoom = 1.0
        self.start: tuple[int, int] | None = None
        self.vorschau: int | None = None
        self.auswahl: int | None = None      # angeklicktes Objekt (Index in der Liste)
        self.versatz: tuple[int, int] = (0, 0)
        self.zielpunkt: tuple[int, int] | None = None

        # ELTERNFENSTER ANGEBEN (1.12.2026). Hier stand `tk.Toplevel()` ohne Meister.
        # Tk legt dann ein STILLES Wurzelfenster an — auf Windows war es als leeres
        # Fenster »tk« (200×230) zu sehen, und die Zeichenfläche blieb schwarz, weil das
        # Editorfenster an diesem Schatten-Wurzelfenster hing. Auf macOS blieb der Fehler
        # unsichtbar. GEMESSEN an Julius' Windows-Rechner (Bildschirmfoto 02:12).
        _wurzel = tk._default_root                      # type: ignore[attr-defined]
        self._eigene_wurzel = None
        if _wurzel is None:
            self._eigene_wurzel = tk.Tk()
            self._eigene_wurzel.withdraw()              # unsichtbar, nur als Meister
            _wurzel = self._eigene_wurzel
        self.fenster = tk.Toplevel(_wurzel)
        self.fenster.title(self.t["ed_titel"] + " — " + pfad.name + " · Text schwärzen Plus")
        # Maße aus dem BILDSCHIRM, nicht fest (29.11.2026): „1100x760" paßte auf einem
        # 1366x768-Rechner nicht — die oberen Knopfreihen und die untere Zeile waren
        # abgeschnitten, und keine Prüfung hatte die Fenstermaße je angesehen.
        from . import gestaltung as g
        schirm_breite = self.fenster.winfo_screenwidth()
        schirm_hoehe = self.fenster.winfo_screenheight()
        breite = min(1100, int(schirm_breite * 0.92))
        hoehe = min(760, int(schirm_hoehe * 0.78))     # Platz für Titelleiste und Taskleiste
        x = max(0, (schirm_breite - breite) // 2)
        y = max(0, int(schirm_hoehe * 0.06))
        self.fenster.geometry("%dx%d+%d+%d" % (breite, hoehe, x, y))
        self.fenster.minsize(760, 520)
        self.fenster.configure(bg=g.FARBE_HINTERGRUND)
        # Der Editor war ein graues Systemfenster (Julius, 29.11.2026: „nicht im design").
        # ttk folgt dem System-Thema; „clam" nimmt die Farben an, die wir setzen.
        stil = ttk.Style(self.fenster)
        try:
            stil.theme_use("clam")
        except Exception:
            pass
        stil.configure("Palette.TFrame", background=g.FARBE_HINTERGRUND)
        stil.configure("Palette.TLabel", background=g.FARBE_HINTERGRUND,
                       foreground=g.FARBE_SCHRIFT)
        stil.configure("Palette.TButton", background=g.FARBE_KNOPF,
                       foreground=g.FARBE_SCHRIFT, bordercolor=g.FARBE_RAHMEN,
                       focuscolor=g.FARBE_AUSWAHL)
        stil.map("Palette.TButton",
                 background=[("active", g.FARBE_AUSWAHL), ("pressed", g.FARBE_AUSWAHL)],
                 foreground=[("active", g.FARBE_HINTERGRUND),
                             ("pressed", g.FARBE_HINTERGRUND)])
        stil.configure("Palette.TCombobox", fieldbackground=g.FARBE_LISTE,
                       background=g.FARBE_KNOPF, foreground=g.FARBE_SCHRIFT,
                       arrowcolor=g.FARBE_SCHRIFT)
        # Die Felder stehen auf »readonly« (auswählen, nicht tippen). clam zeichnet dafür
        # von sich aus einen HELLEN Systemhintergrund (#dcdad5) — zusammen mit unserer hellen
        # Schrift waren sie praktisch unsichtbar und wirkten abgeschaltet. Genau das meldete
        # Julius am 30.11.2026: „optionen für pfeil nicht aktiv". Deshalb die Zustände
        # ausdrücklich setzen (30.11.2026 gemessen: readonly fieldbackground war #dcdad5).
        stil.map("Palette.TCombobox",
                 fieldbackground=[("readonly", g.FARBE_LISTE),
                                  ("disabled", g.FARBE_HINTERGRUND)],
                 foreground=[("readonly", g.FARBE_SCHRIFT),
                             ("disabled", g.FARBE_LEISE)],
                 selectbackground=[("readonly", g.FARBE_AUSWAHL)],
                 selectforeground=[("readonly", g.FARBE_HINTERGRUND)],
                 arrowcolor=[("readonly", g.FARBE_SCHRIFT),
                             ("disabled", g.FARBE_LEISE)])
        stil.map("Palette.TEntry",
                 fieldbackground=[("readonly", g.FARBE_LISTE),
                                  ("disabled", g.FARBE_HINTERGRUND)],
                 foreground=[("readonly", g.FARBE_SCHRIFT),
                             ("disabled", g.FARBE_LEISE)])
        stil.configure("Palette.TEntry", fieldbackground=g.FARBE_LISTE,
                       foreground=g.FARBE_SCHRIFT, insertcolor=g.FARBE_SCHRIFT)
        # Eine Scrollbar braucht das System-Layout; der Name muss es enthalten.
        try:
            stil.layout("Palette.Vertical.TScrollbar", stil.layout("Vertical.TScrollbar"))
        except Exception:
            pass
        # Rollbalken im Farbsatz (30.11.2026). Julius sah „einen hellen Streifen". GEMESSEN
        # am Fensterbild: der Balken malte in #cfcdc8 und #a8a49c — das sind clam's
        # LIGHTCOLOR/DARKCOLOR, die von Haus aus hellgrau sind. Sie wurden nie gesetzt;
        # background und troughcolor allein genügen dem clam-Layout nicht.
        # gripcount=0 nimmt die drei Punkte in der Mitte weg (sehen wie ein Griff aus).
        stil.configure("Palette.Vertical.TScrollbar",
                       background=g.FARBE_KNOPF, troughcolor=g.FARBE_HINTERGRUND,
                       bordercolor=g.FARBE_RAHMEN, arrowcolor=g.FARBE_SCHRIFT,
                       lightcolor=g.FARBE_KNOPF, darkcolor=g.FARBE_KNOPF,
                       gripcount=0)

        # Werkzeugleiste, zwei Reihen
        leiste = ttk.Frame(self.fenster, padding=6, style="Palette.TFrame")
        leiste.pack(fill="x")
        self.werkzeug_knoepfe: dict[str, object] = {}
        for i, (wert, text) in enumerate(ARTEN.items()):
            # Runde Knöpfe wie im Hauptfenster (Julius, 29.11.2026: „wo sind die runden
            # knöpfe"). Vorher waren es eckige System-Knöpfe — der Editor sah dadurch
            # anders aus als die App.
            # Seit 30.11.2026 wird der GEWÄHLTE Knopf hervorgehoben (hellere Fläche,
            # kräftigerer Rand): „die werkzeugauswahl ist unübersichtlich" — man sah nicht,
            # welches Werkzeug gilt.
            knopf = g.RunderKnopf(leiste, text=self.t["art_" + wert], breite=150,
                                  command=lambda w=wert: self.setze_werkzeug(w))  # type: ignore[misc]
            knopf.grid(row=i // 5, column=i % 5, padx=2, pady=2, sticky="ew")
            self.werkzeug_knoepfe[wert] = knopf

        # Zweite Leiste: Stil fürs Verwischen, Schriftgröße, Stempel-Text
        extras = ttk.Frame(self.fenster, padding=6, style="Palette.TFrame")
        extras.pack(fill="x")
        # Die drei Felder werden je Werkzeug aus- oder eingeschaltet. Vorher standen sie
        # immer bedienbar da, auch wenn sie nichts bewirkten (Julius, 25.11.2026; in der
        # macOS-App zuerst gefunden, hier nachgezogen).
        ttk.Label(extras, style="Palette.TLabel", text=self.t["lbl_verwisch_stil"]).pack(side="left", padx=(0, 4))
        self.stil = tk.StringVar(value=STILE["weich"])
        # Gerundete Auswahlfelder statt ttk.Combobox (30.11.2026): Die Systemfelder waren
        # eckig, hatten einen hellen Pfeilkasten und eine WEISSE Auswahlliste — Julius:
        # „keine abgerundeten felder". RundeAuswahl zeichnet Fläche, Wert und Pfeil im
        # Farbsatz und öffnet eine Liste in denselben Farben.
        self.feld_stil = g.RundeAuswahl(extras, self.stil, *STILE.values(), breite=150,
                                        anzeige={v: self.t["stil_" + k] for k, v in STILE.items()})
        self.feld_stil.pack(side="left", padx=(0, 12))
        ttk.Label(extras, style="Palette.TLabel", text=self.t["lbl_schriftgroesse"]).pack(side="left", padx=(0, 4))
        self.groesse = tk.StringVar(value="18")
        self.feld_groesse = g.RundeAuswahl(extras, self.groesse, *["12", "16", "18", "24", "32", "48"],
                                           breite=74)
        self.feld_groesse.pack(side="left", padx=(0, 12))
        ttk.Label(extras, style="Palette.TLabel", text=self.t["lbl_stempel"]).pack(side="left", padx=(0, 4))
        self._stempel = [self.t["stempel_" + k] for k in (
            "GEPRUEFT", "VERTRAULICH", "KOPIE", "ENTWURF", "UNGUELTIG", "BEZAHLT", "ERLEDIGT")]
        self.stempel_wahl = tk.StringVar(value=self._stempel[0])
        self.feld_stempel = g.RundeAuswahl(extras, self.stempel_wahl, *self._stempel, breite=150)
        self.feld_stempel.pack(side="left")

        # DRITTE Leiste für Pfeil, Farbe, Dicke, Anzeige (30.11.2026).
        # Anlaß: Julius sollte 2.10.9 testen („Editor, Felder"). Gemessen: die zweite Leiste
        # brauchte 1422 px, das Fenster ist 1100 px breit — das Dicke-FELD, „Anzeige:", der
        # Zoomwert und „Einpassen" wurden von pack auf 0×1 px geschrumpft und waren damit
        # unsichtbar. Die Prüfung `tests/pruefe_editor_fenster.py` sah es nicht, weil sie
        # nur das Fenster gegen den Bildschirm maß, nicht die Reihe gegen das Fenster.
        # Getrennte Reihen: keine Beschriftung kann mehr verschwinden.
        extras2 = ttk.Frame(self.fenster, padding=6, style="Palette.TFrame")
        extras2.pack(fill="x")

        # Farbe und Dicke (Julius, 27.11.2026: „keine optionen bei pfeil ect."). Vorher war
        # die Farbe je Werkzeug fest verdrahtet, eine Dicke gab es gar nicht.
        # Pfeil-Stil (Julius, 27.11.2026: „pfeilstile fehlen") — nur beim Pfeil bedienbar.
        ttk.Label(extras2, style="Palette.TLabel", text=self.t["lbl_pfeil"]).pack(side="left", padx=(0, 4))
        self.pfeil_stil = tk.StringVar(value=PFEIL_STILE["rechts"])
        self.feld_pfeil = g.RundeAuswahl(extras2, self.pfeil_stil, *PFEIL_STILE.values(),
                                         breite=150,
                                         anzeige={v: self.t["pfeil_" + k] for k, v in PFEIL_STILE.items()})
        self.feld_pfeil.pack(side="left", padx=(0, 18))

        ttk.Label(extras2, style="Palette.TLabel", text=self.t["lbl_farbe"]).pack(side="left", padx=(0, 4))
        self.farbe_wahl = tk.StringVar(value="wie Werkzeug")
        self.feld_farbe = g.RundeAuswahl(extras2, self.farbe_wahl,
                                         *["wie Werkzeug", *list(WAHL_FARBEN.keys())], breite=165,
                                         anzeige={"wie Werkzeug": self.t["farbe_wie"],
                                                  **{k: self.t["farbe_" + v] for k, v in (
                                                      ("Schwarz", "schwarz"), ("Rot", "rot"),
                                                      ("Gelb", "gelb"), ("Blau", "blau"),
                                                      ("Grün", "gruen"), ("Weiß", "weiss"))}})
        self.feld_farbe.pack(side="left", padx=(0, 18))
        ttk.Label(extras2, style="Palette.TLabel", text=self.t["lbl_dicke"]).pack(side="left", padx=(0, 4))
        self.dicke_wahl = tk.StringVar(value="4")
        self.feld_dicke = g.RundeAuswahl(extras2, self.dicke_wahl, *["2", "4", "8", "12", "20"],
                                         breite=74)
        self.feld_dicke.pack(side="left", padx=(0, 18))
        ttk.Label(extras2, style="Palette.TLabel", text=self.t["lbl_anzeige"]).pack(side="left", padx=(0, 4))
        self.zoom_text = tk.StringVar(value="100 %")
        ttk.Label(extras2, style="Palette.TLabel", textvariable=self.zoom_text, width=7).pack(side="left")
        g.RunderKnopf(extras2, text=self.t["btn_einpassen"], command=self.einpassen).pack(side="left", padx=4)

        unten = ttk.Frame(self.fenster, padding=6, style="Palette.TFrame")
        unten.pack(fill="x")
        g.RunderKnopf(unten, text=self.t["btn_rueckgaengig"], command=self.rueckgaengig).pack(side="left", padx=2)
        g.RunderKnopf(unten, text=self.t["btn_alles_loeschen"], command=self.leeren).pack(side="left", padx=2)
        g.RunderKnopf(unten, text="−", command=lambda: self.zoome(1 / 1.25)).pack(side="left", padx=(16, 2))
        g.RunderKnopf(unten, text="+", command=lambda: self.zoome(1.25)).pack(side="left", padx=2)
        # »Schließen« als eigener Knopf (30.11.2026): Julius — »ein fenster schliessen knopf
        # ist sinnvoll«. Bisher schloß nur das rote Fensterkreuz.
        g.RunderKnopf(unten, text=self.t["btn_schliessen"], command=self.schliessen).pack(side="right",
                                                                          padx=2)
        g.RunderKnopf(unten, text=self.t["btn_speichern"], command=self.speichern).pack(side="right", padx=2)

        if self.dokument.ist_pdf:
            self.seiten_label = ttk.Label(unten, style="Palette.TLabel", text="")
            self.seiten_label.pack(side="left", padx=12)
            g.RunderKnopf(unten, text="◀", command=lambda: self.blaettern(-1)).pack(side="left", padx=2)
            g.RunderKnopf(unten, text="▶", command=lambda: self.blaettern(1)).pack(side="left", padx=2)
            # Eigene Reihe für Suchen/Finden (30.11.2026). Julius' Linux-Bild: das Feld
            # war ECKIG und der Knopf »Finden« am Fensterrand abgeschnitten — die untere
            # Reihe war für alle Elemente zu schmal. Jetzt: rundes Feld (RundesFeld,
            # wie im Hauptfenster) und eine eigene Reihe, damit nichts abgeschnitten wird.
            suche = ttk.Frame(self.fenster, padding=6, style="Palette.TFrame")
            suche.pack(fill="x")
            ttk.Label(suche, style="Palette.TLabel", text=self.t["lbl_suchen"]).pack(side="left", padx=(0, 4))
            self.suchfeld = g.RundesFeld(suche, textvariable=tk.StringVar(), breite=260)
            self.suchfeld.pack(side="left", padx=(0, 8))
            g.RunderKnopf(suche, text=self.t["btn_finden"], command=self.suchen).pack(side="left")

        rahmen = ttk.Frame(self.fenster, style="Palette.TFrame")
        rahmen.pack(fill="both", expand=True)
        self.leinwand = tk.Canvas(rahmen, background="#222222", highlightthickness=0)
        self.leinwand.pack(side="left", fill="both", expand=True)
        # Mausrad zoomt (Windows/macOS: <MouseWheel>, Linux: Button-4/5) — ohne Rad wäre
        # ein großes Foto nur über die kleinen Knöpfe unten zu skalieren (27.11.2026).
        self.leinwand.bind("<MouseWheel>", self.rad_zoomen)
        self.leinwand.bind("<Button-4>", lambda e: self.zoome(1.25))   # type: ignore[misc]
        self.leinwand.bind("<Button-5>", lambda e: self.zoome(1 / 1.25))
        # Eigener Balken statt ttk (30.11.2026): Der System-Balken blieb hell, egal welche
        # Farben im Style standen (gemessen: #eeebe7, #dcdad5). Jetzt zeichnet die App ihn
        # selbst im Farbsatz.
        balken = g.Rolllbalken(rahmen, command=self.leinwand.yview)
        balken.pack(side="right", fill="y")
        self.leinwand.configure(yscrollcommand=balken.set)
        self.rollbalken = balken

        self.leinwand.bind("<ButtonPress-1>", self.starten)
        self.leinwand.bind("<B1-Motion>", self.ziehen)
        self.leinwand.bind("<ButtonRelease-1>", self.loslassen)
        self.fenster.bind("<BackSpace>", self.entferne_auswahl)
        self.fenster.bind("<Delete>", self.entferne_auswahl)

        # setze_werkzeug statt felder_schalten: markiert beim Start auch den Knopf
        # des voreingestellten Werkzeugs (Kasten).
        self.setze_werkzeug(self.werkzeug)
        self.zeichne()
        # Großes Bild (Foto) gleich ganz zeigen — sonst sieht man nur einen Ausschnitt.
        self.einpassen()
        self.fenster.wait_window()

    # ---------------------------------------------------------------- Werkzeug

    def felder_schalten(self) -> None:
        """Schaltet die Felder je Werkzeug: ein Feld, das nichts bewirkt, ist grau.

        Zuordnung, am Zeichenweg abgelesen: Verwisch-Stil nur beim Verwischen,
        Schriftgröße und Stempel nur bei Text und Stempel.
        """
        paare = ((getattr(self, "feld_stil", None), self.werkzeug == "verwischen"),
                 (getattr(self, "feld_groesse", None), self.werkzeug in ("text", "stempel")),
                 # Farbe wirkt überall außer beim Verwischen; die Dicke nur bei Strichen
                 # und Rahmen (Text und Stempel haben ihre Schriftgröße).
                 # Schwärzen und Verwischen haben keine Farbwahl (5.12.2026).
                 (getattr(self, "feld_farbe", None),
                  self.werkzeug not in ("verwischen", "kasten")),
                 (getattr(self, "feld_dicke", None),
                  self.werkzeug in ("kasten", "linie", "pfeil", "ellipse", "unterstreichen",
                                    "durchstreichen")),
                 (getattr(self, "feld_pfeil", None), self.werkzeug == "pfeil"),
                 (getattr(self, "feld_stempel", None), self.werkzeug == "stempel"))
        for feld, an in paare:
            if feld is None:
                continue
            try:
                feld.configure(state="readonly" if an else "disabled")
            except Exception:
                pass

    def setze_werkzeug(self, wert: str) -> None:
        """Wählt das Werkzeug und macht sichtbar, welches gilt."""
        self.werkzeug = wert
        self.felder_schalten()
        # Sichtbar machen, welches Werkzeug gilt.
        for name, knopf in getattr(self, "werkzeug_knoepfe", {}).items():
            verfahren = getattr(knopf, "als_gewaehlt", None)
            if verfahren:
                verfahren(name == wert)

    def rad_zoomen(self, ereignis) -> None:
        """Mausrad: hoch = größer, runter = kleiner."""
        schritt = 1.25 if getattr(ereignis, "delta", 0) > 0 else 1 / 1.25
        self.zoome(schritt)
        self.zeichne()

    def einpassen(self) -> None:
        """Bild so groß machen, dass es ganz ins Fenster paßt.

        Anlaß (27.11.2026): Julius — „geladenes jpeg nicht skalierbar". Ein Foto aus der
        Kamera ist größer als das Fenster; bei 100 % sah man nur einen Ausschnitt, und ohne
        Mausrad wirkte es, als ließe sich nichts skalieren.
        """
        bild = self.dokument.seiten[self.seite]
        try:
            self.fenster.update_idletasks()
            platz_b = max(200, self.leinwand.winfo_width() - 24)
            platz_h = max(200, self.leinwand.winfo_height() - 24)
        except Exception:
            platz_b, platz_h = 800, 600
        if bild.width <= 0 or bild.height <= 0:
            return
        self.zoom = max(0.05, min(5.0, min(platz_b / bild.width, platz_h / bild.height)))
        self.zeichne()

    def zoome(self, faktor: float) -> None:
        """Vergrößert oder verkleinert die Ansicht um den Faktor."""
        self.zoom = max(0.05, min(5.0, self.zoom * faktor))
        self.zeichne()

    def blaettern(self, richtung: int) -> None:
        """"Eine Seite vor oder zurück — mit sauberem Zustand.

        Anlaß 1.12.2026 (Julius, macOS und Windows): »bei mehrseitigem pdf lässt sich nur
        eine seite bearbeiten, folgeseiten nicht«. GEMESSEN: Beim Blättern blieb
        `self.auswahl` auf der Form der VORIGEN Seite stehen. `zeichne()` griff damit in
        die (leere) Formenliste der neuen Seite und warf IndexError — der Zeichenvorgang
        brach ab, und auf Seite 2 tat kein Werkzeug mehr etwas.
        """
        neu = self.seite + richtung
        if 0 <= neu < len(self.dokument.seiten):
            self.seite = neu
            # Auswahl, Griff und Zugbeginn gehören zur alten Seite.
            self.auswahl = None
            self.griff = None
            self.start = None
            self.zielpunkt = None
            self.zeichne()

    # ---------------------------------------------------------------- Maus

    def bildpunkt(self, x: int, y: int) -> tuple[int, int]:
        """Fensterkoordinaten in Bildpixel (Zoom und Verschiebung herausrechnen).

        Beim ZIEHEN wird nicht begrenzt (30.11.2026). Ein Versuch, den Punkt auf das Bild
        zu klemmen, machte das Drehen bei kleiner Anzeige zäh — der Endpunkt klebte am
        Rand. Begrenzt wird beim Zeichnen und Speichern (`begrenze`), damit im Ergebnis
        nichts außerhalb des Bildes liegt.
        """
        x0 = int(self.leinwand.canvasx(0))
        y0 = int(self.leinwand.canvasy(0))
        return (int((x + x0) / self.zoom), int((y + y0) / self.zoom))

    def trifft(self, form: Form, x: int, y: int, rand: int = 6) -> bool:
        """Liegt der Punkt (Bildpixel) auf diesem Objekt? Für Auswahl und Verschieben."""
        links, rechts = sorted((form.x1, form.x2))
        oben, unten = sorted((form.y1, form.y2))
        return (links - rand <= x <= rechts + rand) and (oben - rand <= y <= unten + rand)

    def griff_rand(self) -> int:
        """Trefferfläche für die Endpunkte — in BILDpixeln, aus einer festen Bildschirmgröße.

        Anlaß 30.11.2026: Julius — „pfeil ist nicht mehr drehbar". Er arbeitete bei 7 %
        Anzeige (großes Foto). Die Trefferfläche stand fest auf 14 BILDpixel; bei 7 % sind
        das 0,98 Bildschirmpunkte. Gemessen: bei 100 %, 25 % und 8 % dreht der Pfeil, bei
        7 % nicht — reiner Zufall der Rundung. Jetzt gilt die Fläche auf dem SCHIRM
        (10 Punkte), umgerechnet in Bildpixel; sie wird nach oben begrenzt, damit sie bei
        starker Verkleinerung nicht das halbe Bild abdeckt.
        """
        if self.zoom <= 0:
            return 14
        return max(14, min(90, round(10 / self.zoom)))

    def starten(self, ereignis) -> None:
        """Beginnt eine Form oder greift eine vorhandene an der Ecke."""
        x, y = self.bildpunkt(ereignis.x, ereignis.y)
        # GRIFFE nur an der AUSGEWÄHLTEN Form (30.11.2026). Vorher lagen die Griffe ALLER
        # Formen unter dem Zeiger: Julius — „das objekt springt in der grösse wenn der
        # inhalt bewegt wird". Wer ein Objekt anfassen wollte, traf den Endpunkt eines
        # beliebigen anderen und vergrößerte es. Jetzt gilt: erst auswählen (Klick in die
        # Form), dann an den sichtbaren Griffen ziehen. Trefferfläche 8 Bildschirmpunkte,
        # umgerechnet in Bildpixel — dieselbe Größe wie der gezeichnete Griff.
        if self.auswahl is not None and self.auswahl < len(self.dokument.formen[self.seite]):
            form = self.dokument.formen[self.seite][self.auswahl]
            rand = max(8, round(8 / self.zoom)) if self.zoom > 0 else 8
            for name, (gx, gy) in (("ende", (form.x2, form.y2)),
                                   ("anfang", (form.x1, form.y1))):
                if (gx - x) ** 2 + (gy - y) ** 2 <= rand ** 2:
                    self.griff = name
                    self.zeichne()
                    return
        # mypy liest die Annotation aus __init__ hier nicht; sie ist "str | None".
        self.griff = None       # type: ignore[assignment]
        # dann sehen, ob ein vorhandenes Objekt angeklickt wurde — von oben nach unten
        for nummer in range(len(self.dokument.formen[self.seite]) - 1, -1, -1):
            form = self.dokument.formen[self.seite][nummer]
            if self.trifft(form, x, y, rand=max(6, self.griff_rand())):
                self.auswahl = nummer
                self.versatz = (x - form.x1, y - form.y1)
                self.zielpunkt = (x, y)
                return
        self.auswahl = None
        self.start = (x, y)

    def ziehen(self, ereignis) -> None:
        """Zieht die Form oder den Griff mit der Maus."""
        if self.auswahl is not None and self.griff is not None:
            x, y = self.bildpunkt(ereignis.x, ereignis.y)
            form = self.dokument.formen[self.seite][self.auswahl]
            if self.griff == "ende":
                form.x2, form.y2 = x, y
            else:
                form.x1, form.y1 = x, y
            self.zeichne_bald()
            return
        if self.auswahl is not None:
            # Objekt verschieben
            x, y = self.bildpunkt(ereignis.x, ereignis.y)
            form = self.dokument.formen[self.seite][self.auswahl]
            breite = form.x2 - form.x1
            hoehe = form.y2 - form.y1
            form.x1, form.y1 = x - self.versatz[0], y - self.versatz[1]
            form.x2, form.y2 = form.x1 + breite, form.y1 + hoehe
            self.zeichne_bald()
            return
        if self.start is None:
            return
        if self.vorschau is not None:
            self.leinwand.delete(self.vorschau)
        x1, y1 = self.start
        x2, y2 = self.bildpunkt(ereignis.x, ereignis.y)
        self.vorschau = self.leinwand.create_rectangle(
            x1 * self.zoom, y1 * self.zoom, x2 * self.zoom, y2 * self.zoom,
            outline=ANZEIGE.get(self.werkzeug, "#000000"), width=2)

    def loslassen(self, ereignis) -> None:
        # AUSWAHL BLEIBT STEHEN (30.11.2026). Vorher wurde sie beim Loslassen gelöscht —
        # damit verschwanden auch die Griffe, und an einem Griff ziehen war praktisch
        # unmöglich („das objekt springt in der grösse"). Jetzt: Auswahl und Griffe
        # bleiben; abgewählt wird mit einem Klick auf freie Fläche.
        """Beendet das Ziehen; die Auswahl bleibt stehen."""
        if self.griff is not None:
            self.griff = None   # type: ignore[assignment]
            self.zeichne()
            return
        if self.auswahl is not None:
            self.zeichne()
            return
        if self.start is None:
            return
        x1, y1 = self.start
        x2, y2 = self.bildpunkt(ereignis.x, ereignis.y)
        self.start = None
        if self.vorschau is not None:
            self.leinwand.delete(self.vorschau)
            self.vorschau = None
        if abs(x2 - x1) < 3 and abs(y2 - y1) < 3:
            return
        farbe = FARBEN.get(self.werkzeug, (0, 0, 0))
        gewaehlt = WAHL_FARBEN.get(self.farbe_wahl.get())
        if gewaehlt and self.werkzeug != "verwischen":
            farbe = gewaehlt
        try:
            dicke = int(self.dicke_wahl.get())
        except (TypeError, ValueError):
            dicke = 4
        feld = {"groesse": int(self.groesse.get() or 18), "dicke": dicke}
        if self.werkzeug == "pfeil":
            umkehr = {v: k for k, v in PFEIL_STILE.items()}
            feld["richtung"] = umkehr.get(self.pfeil_stil.get(), "rechts")
        if self.werkzeug == "verwischen":
            umkehr = {v: k for k, v in STILE.items()}
            feld["stil"] = umkehr.get(self.stil.get(), "weich")
        if self.werkzeug == "stempel":
            text = self.stempel_wahl.get()
            self.dokument.formen[self.seite].append(
                Form("stempel", min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2),
                     text=text, farbe=farbe, dicke=dicke, feld=feld))
        elif self.werkzeug == "text":
            text = simpledialog.askstring("Text", "Welcher Text?", parent=self.fenster)
            if not text:
                return
            self.dokument.formen[self.seite].append(
                Form("text", min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2),
                     text=text, farbe=farbe, dicke=dicke, feld=feld))
        else:
            self.dokument.formen[self.seite].append(
                Form(self.werkzeug, x1, y1, x2, y2, farbe=farbe, dicke=dicke, feld=feld))
        # Die neue Form gleich auswählen: ihre Griffe sind dann sichtbar, und ein
        # zweiter Zug am Ende dreht sie, statt eine neue zu zeichnen.
        self.auswahl = len(self.dokument.formen[self.seite]) - 1
        self.zeichne()

    def entferne_auswahl(self, _ereignis=None) -> None:
        """Löscht die ausgewählte Form."""
        if self.auswahl is not None:
            del self.dokument.formen[self.seite][self.auswahl]
            self.auswahl = None
            self.zeichne()

    def rueckgaengig(self) -> None:
        """Nimmt die letzte Form auf dieser Seite zurück."""
        if self.dokument.formen[self.seite]:
            self.dokument.formen[self.seite].pop()
            # Die Auswahl mit aufheben: sie zeigte auf die entfernte Form. Ohne das
            # griff zeichne() ins Leere und warf IndexError (5.12.2026 im Durchklicken
            # gefunden: zeichnen, dann »Rückgängig« → Absturz).
            self.auswahl = None
            self.zeichne()

    def leeren(self) -> None:
        """Löscht alle Formen auf dieser Seite."""
        self.dokument.formen[self.seite].clear()
        self.auswahl = None
        self.zeichne()

    # ---------------------------------------------------------------- Suche

    def suchen(self) -> None:
        """Markiert alle Treffer des Suchbegriffs — im Text oder per Erkennung.

        14.12.2026 (Julius' Bild »Nicht gefunden: gamma«): Ein Ergebnis-PDF der App
        besteht nur aus Bildern; `search_for` findet dort nichts, obwohl der Text
        sichtbar ist. Deshalb wird eine Seite OHNE Textebene erkannt und der sichtbare
        Text durchsucht. Die Meldung sagt, wenn per Erkennung gesucht wurde.
        """
        begriff = self.suchfeld.get().strip()
        if not begriff:
            return
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        import tempfile

        from .erkennung import TesseractFehlt, erkenne_worte

        # ALLE Seiten durchsuchen (30.11.2026). Julius: »welchen sinn hat suchen wenn ich
        # txt nicht vollständig bearbeiten kann«. Zuvor suchte es NUR auf der angezeigten
        # Seite und schwärzte dort — bei einem 38-Seiten-Dokument also fast nichts.
        # Jetzt wird jede Seite durchsucht, auf jeder Trefferseite ein Kasten gesetzt und
        # das Ergebnis je Seite gemeldet.
        gefunden: dict[int, int] = {}
        per_erkennung: set[int] = set()
        ohne_textebene = False
        gesucht = begriff.lower()
        alter_titel = self.fenster.title()
        try:
            with fitz.open(self.dokument.pfad) as dokument:
                for nummer, seite in enumerate(dokument):
                    if nummer >= len(self.dokument.formen):
                        break
                    treffer = seite.search_for(begriff)
                    if treffer:
                        for kasten in treffer:
                            self.dokument.formen[nummer].append(
                                Form("kasten", int(kasten.x0 * SKALIERUNG),
                                     int(kasten.y0 * SKALIERUNG),
                                     int(kasten.x1 * SKALIERUNG),
                                     int(kasten.y1 * SKALIERUNG)))
                        gefunden[nummer + 1] = len(treffer)
                        continue
                    # Kein Treffer und keine Textebene: die Seite ist ein Bild. Den
                    # sichtbaren Text per Erkennung suchen (14.12.2026).
                    if seite.get_text().strip():
                        continue
                    ohne_textebene = True
                    self.fenster.title(self.t["msg_suche_per_erkennung"]
                                       % (nummer + 1, dokument.page_count))
                    self.fenster.update_idletasks()
                    pixmap = seite.get_pixmap(
                        matrix=fitz.Matrix(SKALIERUNG, SKALIERUNG), alpha=False)
                    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                        bild = Path(tmp.name)
                    try:
                        pixmap.save(bild)
                        woerter = erkenne_worte(bild)
                    except TesseractFehlt as fehler:
                        messagebox.showerror(self.t["lbl_suchen"].rstrip(": ："), str(fehler), parent=self.fenster)
                        return
                    finally:
                        bild.unlink(missing_ok=True)
                    treffer_worte = [w for w in woerter if gesucht in w.text.lower()]
                    for wort in treffer_worte:
                        self.dokument.formen[nummer].append(Form(
                            "kasten",
                            max(0, wort.links - 2), max(0, wort.oben - 2),
                            wort.links + wort.breite + 2, wort.oben + wort.hoehe + 2))
                    if treffer_worte:
                        gefunden[nummer + 1] = len(treffer_worte)
                        per_erkennung.add(nummer + 1)
        except Exception as fehler:
            messagebox.showerror(self.t["lbl_suchen"].rstrip(": ："), str(fehler), parent=self.fenster)
            return
        finally:
            self.fenster.title(alter_titel)
        if not gefunden:
            if ohne_textebene:
                messagebox.showinfo(
                    self.t["lbl_suchen"].rstrip(": ："),
                    self.t["msg_nur_bilder"] % begriff,
                    parent=self.fenster)
            else:
                messagebox.showinfo(self.t["lbl_suchen"].rstrip(": ："), self.t["msg_nicht_gefunden"] % begriff,
                                    parent=self.fenster)
            return
        self.zeichne()
        gesamt = sum(gefunden.values())
        je_seite = ", ".join(self.t["msg_seite_kopf"] % (s, n) for s, n in sorted(gefunden.items()))
        zusatz = self.t["msg_per_erkennung"] if per_erkennung else ""
        messagebox.showinfo(self.t["lbl_suchen"].rstrip(": ："),
                            self.t["msg_treffer"] % (gesamt, je_seite, zusatz),
                            parent=self.fenster)

    # ---------------------------------------------------------------- Anzeige

    def zeichne_bald(self) -> None:
        """Neuzeichnen gebündelt — mehrere Mausbewegungen ergeben EIN Bild.

        Anlaß 30.11.2026: „der pfeil ruckelt beim drehen". Bei jeder Mausbewegung wurde
        sofort das ganze Bild neu gezeichnet; die Ereignisse kamen schneller, als das
        Zeichnen fertig war. Jetzt wird höchstens einmal je Leerlauf gezeichnet.
        """
        if getattr(self, "_zeichnen_geplant", False):
            return
        self._zeichnen_geplant = True
        self.leinwand.after_idle(self._zeichne_jetzt)

    def _zeichne_jetzt(self) -> None:
        """Führt das geplante Zeichnen aus."""
        self._zeichnen_geplant = False
        self.zeichne()

    def zeichne(self) -> None:
        """Zeichnet Seite, Formen und Zoom-Anzeige neu."""
        if getattr(self, "zoom_text", None) is not None:
            self.zoom_text.set("%d %%" % round(self.zoom * 100))
        bild = self.dokument.seiten[self.seite]
        breite = max(1, int(bild.width * self.zoom))
        hoehe = max(1, int(bild.height * self.zoom))
        # Zwischenspeicher (30.11.2026): Julius — „der pfeil ruckelt beim drehen".
        # Gemessen kostete EIN Neuzeichnen 36–50 ms; bei jeder Mausbewegung war das
        # sichtbar. Das Verkleinern des Fotos (LANCZOS) ist der teure Teil und ändert
        # sich nur bei Zoom oder Seitenwechsel — also einmal rechnen, dann wiederverwenden.
        schluessel = (self.seite, round(self.zoom, 4), breite, hoehe)
        if getattr(self, "_basis", None) is None or self._basis[0] != schluessel:
            self._basis = (schluessel, bild.resize((breite, hoehe), Image.LANCZOS))
        klein = self._basis[1]
        formen = [
            Form(b.art, int(b.x1 * self.zoom), int(b.y1 * self.zoom),
                 int(b.x2 * self.zoom), int(b.y2 * self.zoom),
                 text=b.text, farbe=b.farbe, dicke=b.dicke, feld=dict(b.feld))
            for b in (begrenze(f, bild.width, bild.height)
                      for f in self.dokument.formen[self.seite])
        ]
        markiert = zeichne_formen(klein, formen)
        self.anzeige = ImageTk.PhotoImage(markiert)
        self.leinwand.delete("all")
        self.leinwand.create_image(0, 0, anchor="nw", image=self.anzeige)
        self.leinwand.configure(scrollregion=(0, 0, breite, hoehe))
        # Griffe: je Form ein Punkt am Anfang (orange) und am Ende (blau) —
        # nur bei Auswahl, damit die Vorschau ruhig bleibt.
        if self.auswahl is not None:
            form = self.dokument.formen[self.seite][self.auswahl]
            for farbe, (gx, gy) in (("#ff9600", (form.x1, form.y1)),
                                    ("#0096ff", (form.x2, form.y2))):
                r = 7
                self.leinwand.create_oval((gx * self.zoom) - r, (gy * self.zoom) - r,
                                          (gx * self.zoom) + r, (gy * self.zoom) + r,
                                          fill=farbe, outline="white", width=2)
        if self.dokument.ist_pdf:
            self.seiten_label.config(text=self.t["ed_seite"] % (self.seite + 1,
                                                               len(self.dokument.seiten)))

    def schliessen(self) -> None:
        """Fenster schließen — mit Rückfrage, wenn ungespeicherte Marken existieren.

        Eigene Knöpfe statt messagebox (30.11.2026): Julius — »dialog yes/no aber
        englisch«. messagebox beschriftet seine Knöpfe in der Sprache des SYSTEMS,
        nicht in der der App.
        """
        offen = sum(len(f) for f in self.dokument.formen)
        if offen and not self._frage_schliessen(offen):
            return
        self.fenster.destroy()
        if getattr(self, "_eigene_wurzel", None) is not None:
            self._eigene_wurzel.destroy()
            self._eigene_wurzel = None

    def _frage_schliessen(self, offen: int) -> bool:
        """Deutsche Rückfrage: schließen oder weiterarbeiten."""
        # Der Import stand nur in __init__ — hier fehlte er. Gefunden hat es der neue
        # Knopf-/Dialogdurchlauf (tests/pruefe_alle_knoepfe.py): »Schließen« warf
        # NameError, und der Dialog erschien nie.
        from . import gestaltung as g
        fenster = tk.Toplevel(self.fenster)
        fenster.title(self.t["btn_schliessen"])
        fenster.transient(self.fenster)
        fenster.grab_set()
        # Feste Hintergrundfarbe statt ttk-Vorgabe (5.12.2026): Im Tag-Modus zeigte der
        # Dialog helle Kanten an den Knöpfen, weil ttk.Frame unter »clam« anders gefärbt ist.
        fenster.configure(bg=g.FARBE_HINTERGRUND)
        rahmen = tk.Frame(fenster, bg=g.FARBE_HINTERGRUND, padx=18, pady=18)
        rahmen.pack(fill="both", expand=True)
        tk.Label(rahmen, text=self.t["msg_ungespeichert"] % offen, font=("Helvetica", 13), anchor="w",
                 bg=g.FARBE_HINTERGRUND, fg=g.FARBE_SCHRIFT).pack(fill="x")
        tk.Label(rahmen, text=self.t["msg_trotzdem"], anchor="w",
                 bg=g.FARBE_HINTERGRUND, fg=g.FARBE_SCHRIFT).pack(fill="x", pady=(2, 14))
        antwort = {"ja": False}

        def ja() -> None:
            """Merkt die Bestätigung und schließt den Dialog."""
            antwort["ja"] = True
            fenster.destroy()

        g.RunderKnopf(rahmen, text=self.t["msg_ohne_speichern"], command=ja).pack(
            fill="x", pady=3)
        g.RunderKnopf(rahmen, text=self.t["msg_weiterarbeiten"], command=fenster.destroy).pack(
            fill="x", pady=3)
        fenster.update_idletasks()
        x = self.fenster.winfo_rootx() + 80
        y = self.fenster.winfo_rooty() + 120
        fenster.geometry("+%d+%d" % (x, y))
        self.fenster.wait_window(fenster)
        return antwort["ja"]

    # ---------------------------------------------------------------- Speichern

    def speichern(self) -> None:
        """Speichert die bearbeitete Fassung neben dem Original."""
        endung = ".pdf" if self.dokument.ist_pdf else ".png"
        # Bei Bildern drei Formate zur Wahl (Julius, 27.11.2026). Bei PDFs bleibt es PDF —
        # eine mehrseitige Markierung als JPEG wäre keine Markierung mehr.
        arten = ([("PDF", "*.pdf")] if self.dokument.ist_pdf
                 else [("PNG-Bild", "*.png"), ("JPEG-Bild", "*.jpg *.jpeg"), ("PDF", "*.pdf")])
        ziel = filedialog.asksaveasfilename(
            parent=self.fenster, title=self.t["msg_speichern_als"], defaultextension=endung,
            filetypes=arten,
            initialfile=self.dokument.pfad.stem + namen.zusatz(self.sprache) + endung)
        if not ziel:
            return
        if self.dokument.ist_pdf:
            self.speichere_pdf(Path(ziel))
        else:
            seite = self.dokument.seiten[0]
            begrenzt = [begrenze(f, seite.width, seite.height)
                        for f in self.dokument.formen[0]]
            fertig = zeichne_formen(seite, begrenzt)
            speichere(fertig, Path(ziel))
        if self.bei_gespeichert is not None:
            self.bei_gespeichert(Path(ziel))
        messagebox.showinfo(self.t["msg_gespeichert"], str(ziel), parent=self.fenster)

    def speichere_pdf(self, ziel: Path) -> None:
        """Jede Seite als fertiges Bild in ein neues PDF — nicht durchsuchbar, dafür sicher."""
        baue_pdf(self.dokument.seiten, self.dokument.formen, self.dokument.seiten_masse, ziel)


def oeffne(pfad: Path, sprache: str = "de",
           bei_gespeichert: Callable[[Path], None] | None = None) -> None:
    """Öffnet den Editor für eine Datei (Bild oder PDF)."""
    Editor(pfad, sprache, bei_gespeichert)


def selbsttest() -> int:
    """Prüfung ohne Fenster: Umrechnung, Speichern, PDF-Seiten und Suche."""
    import tempfile

    fehler: list[str] = []

    klasse = type("Probe", (), {"zoom": 2.0, "leinwand": type("L", (), {
        "canvasx": lambda self, x: 0, "canvasy": lambda self, y: 0})()})
    # `klasse` ist eine Attrappe mit denselben Feldern, kein echter Editor.
    x, y = Editor.bildpunkt(klasse, 600, 400)   # type: ignore[arg-type]
    if (x, y) != (300, 200):
        fehler.append("Umrechnung: erwartet (300, 200), bekommen (%d, %d)" % (x, y))

    with tempfile.TemporaryDirectory() as ordner:
        quelle = Path(ordner) / "probe.png"
        Image.new("RGB", (400, 200), "white").save(quelle)
        bild = Image.open(quelle).convert("RGB")
        fertig = zeichne_formen(bild, [Form("kasten", 50, 40, 150, 90)])
        ziel = Path(ordner) / "fertig.png"
        speichere(fertig, ziel)
        geprueft = Image.open(ziel).convert("RGB")
        if geprueft.getpixel((100, 65)) != (0, 0, 0):
            fehler.append("Kasten ist im gespeicherten Bild nicht schwarz")
        if geprueft.getpixel((300, 150)) != (255, 255, 255):
            fehler.append("außerhalb des Kastens wurde mitgeschwärzt")

        # PDF mit Suchtext: „Krause" muss gefunden werden
        pdf = Path(ordner) / "probe.pdf"
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        dokument = fitz.open()
        seite = dokument.new_page()
        seite.insert_text((72, 120), "Julius Krause, Freiburg", fontsize=14)
        dokument.save(pdf)
        dokument.close()
        with fitz.open(pdf) as wieder:
            treffer = wieder[0].search_for("Krause")
        if len(treffer) != 1:
            fehler.append("Suche im PDF: erwartet 1 Treffer, bekommen %d" % len(treffer))

    # 3) Treffer-Prüfung für Auswahl und Verschieben
    treffer = Form("kasten", 100, 100, 200, 150)
    for punkt, erwartet in [((150, 120), True), ((95, 120), True), ((300, 300), False)]:
        if Editor.trifft(None, treffer, punkt[0], punkt[1]) != erwartet:   # type: ignore[arg-type]
            fehler.append("trifft%s: erwartet %s" % (punkt, erwartet))

    # 4) Die drei Verwisch-Stile müssen sich unterscheiden
    grund = Image.new("RGB", (300, 120), "white")
    for x in range(150, 300):
        for y in range(40, 80):
            grund.putpixel((x, y), (0, 0, 0))
    bilder = {}
    for stil in ("weich", "mosaik", "pixel"):
        bilder[stil] = zeichne_formen(grund, [Form("verwischen", 10, 10, 290, 110,
                                                   feld={"stil": stil, "staerke": 12})])
    if len({b.tobytes() for b in bilder.values()}) != 3:
        fehler.append("Verwisch-Stile sehen gleich aus")

    # 5) Schriftgröße muss das Bild verändern
    klein = zeichne_formen(grund, [Form("text", 10, 10, 0, 0, text="Probe", feld={"groesse": 12})])
    gross = zeichne_formen(grund, [Form("text", 10, 10, 0, 0, text="Probe", feld={"groesse": 40})])
    if klein.tobytes() == gross.tobytes():
        fehler.append("Schriftgröße wirkt nicht")

    if fehler:
        for eintrag in fehler:
            print("  FEHLER:", eintrag)
        return 1
    print("  Selbsttest in Ordnung: Umrechnung, Speichern, PDF-Suche, Auswahl, Stile, Schriftgröße")
    return 0
