package de.juliusk.textschwaerzen

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.os.Bundle
import android.view.MotionEvent
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.HorizontalScrollView
import android.widget.LinearLayout
import android.widget.RadioGroup
import android.widget.SeekBar
import android.widget.TextView

/**
 * Markier-Editor mit den Werkzeugen aus Whiteout.
 *
 * Julius' Wünsche vom 25.11.2026 nach und nach eingebaut:
 *   · acht Werkzeuge (Schwärzen, Hervorheben, Unter-, Durchstreichen, Pfeil, Text,
 *     Stempel, Verwischen)
 *   · Rückgängig
 *   · Text mit Größe und Stil (normal · fett · kursiv)
 *   · Pfeil mit Richtung und Dicke — als EIN Knopf mit Auswahl, nicht vier Knöpfe
 *
 * Rückgabe: JSON-Liste der Formen, Koordinaten 0…1.
 */
class MarkierActivity : Activity() {

    companion object {
        var uebergebenesBild: Bitmap? = null
    }

    private lateinit var bild: Bitmap
    private lateinit var ansicht: MarkierAnsicht
    // PDF-Betrieb (27.11.2026): Julius — „android lässt auch nicht im pdf blättern".
    // Jetzt bleibt der Renderer offen, die Seiten werden auf Abruf gerendert, und jede
    // Seite behält ihre eigenen Marken.
    private var pdfQuelle: android.net.Uri? = null
    private var pdfName: String = "dokument"
    private var renderer: android.graphics.pdf.PdfRenderer? = null
    private var descriptor: android.os.ParcelFileDescriptor? = null
    private var seite = 0
    private var seitenZahl = 0
    private val formenJeSeite = mutableMapOf<Int, MutableList<Form>>()
    private var seitenText: TextView? = null
    private var seiteZurueck: Button? = null
    private var seiteVor: Button? = null
    private lateinit var bericht: TextView
    private var werkzeug = "schwaerzen"
    private var stempel = Texte.t("stempel_GEPRUEFT")
    private var pfeilRichtung = "rechts"
    private var pfeilDicke = 0.006f
    // Farbe für Kasten, Markieren, Unter-/Durchstreichen, Linie, Ellipse, Text
    // (30.11.2026): Julius — »knopf markieren gelb ist sinnlos, da ich
    // markierungsfarben auswählen kann«. Vorher war die Farbe je Werkzeug fest.
    private var markierFarbe = android.graphics.Color.BLACK
    private var stempelGroesse = 0.032f
    private var textFarbe = android.graphics.Color.BLACK
    private var pfeilFarbe = android.graphics.Color.BLACK
    private var stempelFarbe = android.graphics.Color.RED
    private var stempelRahmen = android.graphics.Color.RED

    // „Anfassen" ist entfallen (30.11.2026). Julius: »welchen sinn hat anfassen, ich kann
    // doch schon elemente anfassen« — richtig: Verschieben und Drehen gehen in JEDEM
    // Werkzeug (Finger in die Form = verschieben, Griff am Ende = drehen). Das Werkzeug
    // hat nur den ANFANG einer Form verzogen. Die Beschriftungen kommen jetzt aus Texte,
    // damit die Sprachwahl auch hier wirkt (vorher blieben sie deutsch).
    // Die Farbe steht NICHT mehr in dieser Liste (2.12.2026). Sie ist eine Einstellung, kein
    // Werkzeug: sie zeichnet nichts. Sie steht jetzt getrennt am Ende der Leiste, mit einem
    // Farbkreis als Anzeige des aktuellen Werts (Julius: »von der Übersichtlichkeit her ist
    // B+ der klare Favorit«). Damit ist der erste Knopf die Hauptaufgabe: Schwärzen.
    private val werkzeuge = listOf(
        "schwaerzen" to Texte.t("schwaerzen"),
        "markieren" to Texte.t("w_markieren"),
        "pfeil" to Texte.t("w_pfeil"),
        "text" to Texte.t("w_text"),
        "stempel" to Texte.t("w_stempel"),
        "verwischen" to Texte.t("w_verwischen")
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val direkt = uebergebenesBild
        uebergebenesBild = null
        val pdfText = intent.getStringExtra("pdf")
        val datei = intent.getStringExtra("datei")
        val geladen: Bitmap? = if (pdfText != null) {
            // PDF: Renderer öffnen und die erste Seite zeichnen.
            pdfQuelle = android.net.Uri.parse(pdfText)
            pdfName = intent.getStringExtra("name") ?: "dokument"
            try {
                val zwischen = java.io.File(cacheDir, "editor-quelle.pdf")
                contentResolver.openInputStream(pdfQuelle!!)?.use { quelle ->
                    zwischen.outputStream().use { ziel -> quelle.copyTo(ziel) }
                }
                descriptor = android.os.ParcelFileDescriptor.open(
                    zwischen, android.os.ParcelFileDescriptor.MODE_READ_ONLY)
                renderer = android.graphics.pdf.PdfRenderer(descriptor!!)
                seitenZahl = renderer?.pageCount ?: 0
                if (seitenZahl > 0) seiteBild(0) else null
            } catch (fehler: Throwable) {
                null
            }
        } else {
            direkt ?: try {
                if (datei == null) null else BitmapFactory.decodeFile(datei)
            } catch (fehler: Throwable) {
                null
            }
        }
        if (geladen == null) {
            // Statt still zu schließen: sagen, warum (1.12.2026). Vorher blieb nur ein
            // schwarzer Bildschirm, und niemand wußte, ob die App oder die Datei schuld ist.
            android.util.Log.e("Textschwaerzen", "Editor: Bild nicht ladbar; datei=" + datei +
                " pdf=" + pdfText)
            android.widget.Toast.makeText(this, Texte.t("bild_nicht_geladen"),
                android.widget.Toast.LENGTH_LONG).show()
            setResult(RESULT_CANCELED); finish(); return
        }
        bild = geladen
        ansicht = MarkierAnsicht(this, bild)
        if (pdfQuelle != null) formenJeSeite[0] = ansicht.formen

        val rahmen = FrameLayout(this)
        rahmen.addView(ansicht, FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT))

        val leiste = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for ((wert, anzeige) in werkzeuge) {
            leiste.addView(Button(this).apply {
                text = anzeige
                // Auf schmalen Geräten wurden „TEXT…" und „RÜCKGÄNGIG" abgeschnitten
                // (Bildschirmfoto Julius, 25.11.2026). Eine Zeile, kleinere Schrift,
                // die Leiste rollt ohnehin.
                isSingleLine = true
                textSize = 13f
                setPadding(24, 18, 24, 18)
                setOnClickListener {
                    // Diagnose (4.12.2026): Der Gerätetest findet die Farbwahl im
                    // Markieren-Dialog nicht. Diese Zeile zeigt im Protokoll, ob der
                    // Klick überhaupt ankommt — ohne sie rät man.
                    android.util.Log.i("Selbsttest", "Werkzeugklick: $wert")
                    when (wert) {
                        "pfeil" -> pfeilWaehlen()
                        "text" -> textStilWaehlen()
                        "stempel" -> stempelWaehlen()
                        "markieren" -> {
                            // Stil UND Farbe in einem Fenster (30.11.2026). Julius: »markieren
                            // keine farbwahl möglich und farbwahl knopf unlogische position«.
                            // Der Farbknopf stand am Ende der Werkzeugleiste; jetzt gehört die
                            // Farbe dorthin, wo man sie braucht — in den Dialog.
                            markierenWaehlen()
                            return@setOnClickListener
                        }
                    }
                    werkzeug = wert
                    ansicht.setzeWerkzeug(wert)
                    bericht.text = String.format(Texte.t("werkzeug"), anzeige) + beschreibung(wert)
                }
            })
        }
        rahmen.addView(HorizontalScrollView(this).apply { addView(leiste) },
            FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.WRAP_CONTENT, android.view.Gravity.TOP))

        bericht = TextView(this).apply {
            text = Texte.t("werkzeug_hinweis")
            setTextColor(Color.WHITE)
            setBackgroundColor(Color.argb(170, 0, 0, 0))
            setPadding(20, 10, 20, 10)
            // ZWEI ZEILEN (2.12.2026). Anlaß: Im Emulator mit allen acht Sprachen gemessen —
            // »Werkzeug: Durchstreichen · Farbe #000000 (hier im Fenster änderbar)« paßt
            // nicht in eine Zeile, die Klammer wurde rechts abgeschnitten (deutsch und
            // japanisch gesehen). Einzeilig ist die Vorgabe dieses Widgets gewesen.
            maxLines = 2
            ellipsize = null
        }
        val berichtRahmen = FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.WRAP_CONTENT,
            android.view.Gravity.TOP)
        berichtRahmen.topMargin = 130
        rahmen.addView(bericht, berichtRahmen)

        // Seitenleiste nur bei PDF — bei einem Bild gibt es nichts zu blättern.
        if (pdfQuelle != null) {
            val leisteSeiten = seitenLeiste()
            val seitenRahmen = FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.WRAP_CONTENT, FrameLayout.LayoutParams.WRAP_CONTENT,
                android.view.Gravity.BOTTOM or android.view.Gravity.CENTER_HORIZONTAL)
            seitenRahmen.bottomMargin = 90
            rahmen.addView(leisteSeiten, seitenRahmen)
            // Bericht nach unten, damit er die Seitenleiste nicht überdeckt.
            berichtRahmen.topMargin = 130
        }

        val unten = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        unten.addView(Button(this).apply {
            text = Texte.t("rueckgaengig")
            isSingleLine = true
            textSize = 14f
            setOnClickListener { ansicht.rueckgaengig() }
        }, LinearLayout.LayoutParams(0, -2, 1f))
        unten.addView(Button(this).apply {
            text = Texte.t("abbrechen")
            isSingleLine = true
            textSize = 14f
            setOnClickListener { setResult(RESULT_CANCELED); finish() }
        }, LinearLayout.LayoutParams(0, -2, 1f))
        unten.addView(Button(this).apply {
            text = Texte.t("fertig")
            isSingleLine = true
            textSize = 14f
            setOnClickListener { fertig() }
        }, LinearLayout.LayoutParams(0, -2, 1f))
        rahmen.addView(unten, FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.WRAP_CONTENT,
            android.view.Gravity.BOTTOM))

        setContentView(rahmen)
        Darstellung.anwenden(this)
    }

    override fun onDestroy() {
        super.onDestroy()
        try { renderer?.close() } catch (fehler: Throwable) { }
        try { descriptor?.close() } catch (fehler: Throwable) { }
        renderer = null
        descriptor = null
    }

    /** Kurzer Hinweis zum gewählten Werkzeug — aus der Sprachtabelle. */
    private fun beschreibung(wert: String): String {
        if (wert == "stempel") {
            return " — " + String.format(Texte.t("hint_stempel"), stempel)
        }
        val schluessel = when (wert) {
            "schwaerzen" -> "hint_schwaerzen"
            "hervorheben" -> "hint_hervorheben"
            "unterstreichen" -> "hint_unterstreichen"
            "durchstreichen" -> "hint_durchstreichen"
            "pfeil" -> "hint_pfeil"
            "text" -> "hint_text"
            "markieren" -> "hint_markieren"
            "verwischen" -> "hint_verwischen"
            else -> null
        }
        return if (schluessel == null) "" else " — " + Texte.t(schluessel)
    }

    /** Baut eine Farbauswahl (Reihe von Knöpfen) in den Dialog. */
    private fun farbReihe(stapel: LinearLayout, titel: String, vorwahl: Int,
                          beiWahl: (Int) -> Unit) {
        stapel.addView(TextView(this).apply { text = titel; setPadding(0, 16, 0, 0) })
        val reihe = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for (i in Farben.WERTE.indices) {
            val farbe = Farben.WERTE[i]
            val knopf = Button(this).apply {
                text = ""
                setBackgroundColor(farbe)
                minWidth = 0
                minimumWidth = 0
                width = 70
                height = 70
                setOnClickListener {
                    beiWahl(farbe)
                    (parent as? LinearLayout)?.let { eltern ->
                        for (k in 0 until eltern.childCount) {
                            (eltern.getChildAt(k) as? Button)?.alpha = 0.45f
                        }
                    }
                    alpha = 1f
                }
            }
            knopf.alpha = if (farbe == vorwahl) 1f else 0.45f
            reihe.addView(knopf, LinearLayout.LayoutParams(0, 70, 1f))
        }
        stapel.addView(reihe)
        beiWahl(vorwahl)
    }

    /** Ein Knopf für den Pfeil: Richtung, Dicke und Farbe in einem Dialog. */
    /** Markier-Stil und Farbe in einem Fenster. */
    private fun markierenWaehlen() {
        val arten = arrayOf("hervorheben", "unterstreichen", "durchstreichen")
        val namen = arrayOf(Texte.t("mark_hervorheben"), Texte.t("mark_unterstreichen"),
                            Texte.t("mark_durchstreichen"))
        val stapel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(24, 16, 24, 8)
        }
        val gruppe = android.widget.RadioGroup(this)
        for (i in arten.indices) {
            gruppe.addView(android.widget.RadioButton(this).apply {
                id = 700 + i
                text = namen[i]
                isChecked = i == 0
            })
        }
        stapel.addView(gruppe)
        // Farbe und Stil in EINEM Fenster (2.12.2026). Die Farbe steht bewußt hier und
        // nirgends sonst: sie gehört zu dem Werkzeug, das sie benutzt. Julius: »ich gehe aus
        // vom simplen user, der schnell übersicht braucht« — deshalb kein Knopf in der
        // Werkzeugleiste, der nichts zeichnet.
        farbReihe(stapel, Texte.t("farbe"), markierFarbe) { markierFarbe = it }
        PalettenDialog(this@MarkierActivity)
            .setTitle(Texte.t("mark_titel"))
            .setView(stapel)
            .setPositiveButton("OK") { _, _ ->
                val gewaehlt = ((gruppe.checkedRadioButtonId - 700).coerceIn(0, 2))
                werkzeug = arten[gewaehlt]
                ansicht.setzeMarkierFarbe(markierFarbe)
                ansicht.setzeWerkzeug(werkzeug)
                bericht.text = String.format(Texte.t("mark_mit_farbe"), namen[gewaehlt],
                    String.format("#%06X", 0xFFFFFF and markierFarbe))
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    private fun pfeilWaehlen() {
        val richtungen = arrayOf("rechts", "links", "beide", "linie")
        val anzeige = arrayOf(Texte.t("pfeil_rechts"), Texte.t("pfeil_links"),
                              Texte.t("pfeil_beide"), Texte.t("pfeil_linie"))
        val dicken = arrayOf(Texte.t("dicke_duenn"), Texte.t("dicke_mittel"),
                             Texte.t("dicke_dick"))
        val gewaehlt = intArrayOf(0, 1)

        val stapel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(40, 20, 40, 10)
        }
        stapel.addView(TextView(this).apply { text = Texte.t("pfeil_richtung") })
        val richtungsWahl = RadioGroup(this)
        for (i in anzeige.indices) {
            richtungsWahl.addView(android.widget.RadioButton(this).apply {
                id = 500 + i
                text = anzeige[i]
                isChecked = i == 0
            })
        }
        stapel.addView(richtungsWahl)
        stapel.addView(TextView(this).apply { text = Texte.t("dicke"); setPadding(0, 16, 0, 0) })
        val dickenWahl = RadioGroup(this)
        for (i in dicken.indices) {
            dickenWahl.addView(android.widget.RadioButton(this).apply {
                id = 100 + i
                text = dicken[i]
                isChecked = i == 1
            })
        }
        stapel.addView(dickenWahl)
        farbReihe(stapel, Texte.t("farbe"), pfeilFarbe) { pfeilFarbe = it }

        PalettenDialog(this@MarkierActivity)
            .setTitle(Texte.t("pfeil_titel"))
            .setView(stapel)
            .setPositiveButton("OK") { _, _ ->
                gewaehlt[0] = when (richtungsWahl.checkedRadioButtonId) {
                      500 -> 0; 501 -> 1; 502 -> 2; 503 -> 3; else -> 0
                }
                gewaehlt[1] = when (dickenWahl.checkedRadioButtonId) {
                    100 -> 0; 102 -> 2; else -> 1
                }
                pfeilRichtung = richtungen[gewaehlt[0]]
                pfeilDicke = when (gewaehlt[1]) {
                    0 -> 0.003f
                    2 -> 0.012f
                    else -> 0.006f
                }
                ansicht.setzePfeil(pfeilRichtung, pfeilDicke, pfeilFarbe)
                bericht.text = String.format(Texte.t("pfeil_bericht"),
                                             anzeige[gewaehlt[0]], dicken[gewaehlt[1]])
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    /** Stil und Größe für den Text — der Text selbst kommt nach dem Ziehen. */
    private fun textStilWaehlen() {
        val stile = arrayOf("normal", "fett", "kursiv", "fettkursiv")
        val anzeige = arrayOf(Texte.t("stil_normal"), Texte.t("stil_fett"),
                              Texte.t("stil_kursiv"), Texte.t("stil_fettkursiv"))
        val stapel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(40, 20, 40, 10)
        }
        stapel.addView(TextView(this).apply { text = Texte.t("text_stil") })
        val stilWahl = RadioGroup(this)
        for (i in anzeige.indices) {
            stilWahl.addView(android.widget.RadioButton(this).apply {
                id = 200 + i
                text = anzeige[i]
                isChecked = i == 0
            })
        }
        stapel.addView(stilWahl)
        val beschriftung = TextView(this).apply { text = String.format(Texte.t("groesse"), 3); setPadding(0, 16, 0, 0) }
        stapel.addView(beschriftung)
        val regler = SeekBar(this).apply { max = 14; progress = 2 }
        regler.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(sb: SeekBar?, wert: Int, vonNutzer: Boolean) {
                beschriftung.text = String.format(Texte.t("groesse"), wert + 1)
            }
            override fun onStartTrackingTouch(sb: SeekBar?) {}
            override fun onStopTrackingTouch(sb: SeekBar?) {}
        })
        stapel.addView(regler)
        farbReihe(stapel, Texte.t("farbe_kurz"), textFarbe) { textFarbe = it }

        PalettenDialog(this@MarkierActivity)
            .setTitle(Texte.t("art_text"))
            .setView(stapel)
            .setPositiveButton("OK") { _, _ ->
                val stil = stile[when (stilWahl.checkedRadioButtonId) {
                    201 -> 1; 202 -> 2; 203 -> 3; else -> 0
                }]
                // bis 15 % der Bildhöhe - vorher war bei 8 % Schluß (25.11.2026)
                val groesse = (regler.progress + 1) * 0.01f
                ansicht.setzeText(stil, groesse, textFarbe)
                bericht.text = String.format(Texte.t("text_stil_groesse"), stil, regler.progress + 1)
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    /** Stempel: Text und Größe in einem Dialog (wie beim Text-Werkzeug). */
    private fun stempelWaehlen() {
        val liste = arrayOf(Texte.t("stempel_GEPRUEFT"), Texte.t("stempel_VERTRAULICH"),
                            Texte.t("stempel_KOPIE"), Texte.t("stempel_ENTWURF"),
                            Texte.t("stempel_UNGUELTIG"), Texte.t("stempel_BEZAHLT"),
                            Texte.t("stempel_ERLEDIGT"))
        val stapel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(40, 20, 40, 10)
        }
        stapel.addView(TextView(this).apply { text = Texte.t("stempeltext") })
        val wahl = RadioGroup(this)
        for (i in liste.indices) {
            wahl.addView(android.widget.RadioButton(this).apply {
                id = 300 + i
                text = liste[i]
                isChecked = i == 0
            })
        }
        stapel.addView(wahl)
        val beschriftung = TextView(this).apply { text = String.format(Texte.t("groesse"), 4); setPadding(0, 16, 0, 0) }
        stapel.addView(beschriftung)
        val regler = SeekBar(this).apply { max = 14; progress = 3 }
        regler.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(sb: SeekBar?, wert: Int, vonNutzer: Boolean) {
                beschriftung.text = String.format(Texte.t("groesse"), wert + 1)
            }
            override fun onStartTrackingTouch(sb: SeekBar?) {}
            override fun onStopTrackingTouch(sb: SeekBar?) {}
        })
        stapel.addView(regler)
        stapel.addView(TextView(this).apply { text = Texte.t("schriftstil"); setPadding(0, 16, 0, 0) })
        val stile = arrayOf("normal", "fett", "kursiv", "fettkursiv")
        val stilWahl = RadioGroup(this)
        for (i in stile.indices) {
            stilWahl.addView(android.widget.RadioButton(this).apply {
                id = 400 + i
                text = stile[i]
                isChecked = i == 0
            })
        }
        stapel.addView(stilWahl)
        farbReihe(stapel, Texte.t("farbe_rahmen"), stempelRahmen) { stempelRahmen = it }
        farbReihe(stapel, Texte.t("farbe_schrift"), stempelFarbe) { stempelFarbe = it }

        PalettenDialog(this@MarkierActivity)
            .setTitle(Texte.t("art_stempel"))
            .setView(stapel)
            .setPositiveButton("OK") { _, _ ->
                val gewaehlt = wahl.checkedRadioButtonId - 300
                stempel = liste[if (gewaehlt in liste.indices) gewaehlt else 0]
                stempelGroesse = (regler.progress + 1) * 0.01f
                val stil = stile[when (stilWahl.checkedRadioButtonId) {
                    401 -> 1; 402 -> 2; 403 -> 3; else -> 0
                }]
                ansicht.setzeStempel(stempel, stempelGroesse, stil, stempelFarbe, stempelRahmen)
                bericht.text = String.format(Texte.t("stempel_groesse"), stempel, regler.progress + 1)
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    /** Rendert eine Seite in ein Bild (Breite 1400 — genug zum Arbeiten, wenig Speicher). */
    private fun seiteBild(nummer: Int): Bitmap? {
        val r = renderer ?: return null
        if (nummer < 0 || nummer >= r.pageCount) return null
        val p = r.openPage(nummer)
        val breite = 1400
        val hoehe = (breite.toFloat() * p.height / p.width).toInt().coerceAtLeast(1)
        val bild = Bitmap.createBitmap(breite, hoehe, Bitmap.Config.ARGB_8888)
        android.graphics.Canvas(bild).drawColor(android.graphics.Color.WHITE)
        p.render(bild, null, null, android.graphics.pdf.PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
        p.close()
        return bild
    }

    /** Zeigt Seite `nummer`; die Marken der bisherigen Seite bleiben erhalten. */
    private fun zeigeSeite(nummer: Int) {
        if (renderer == null) return
        val neu = nummer.coerceIn(0, maxOf(0, seitenZahl - 1))
        formenJeSeite[seite] = ansicht.formen
        seite = neu
        val bild = seiteBild(seite) ?: return
        val marken = formenJeSeite.getOrPut(seite) { mutableListOf() }
        ansicht.setzeSeite(bild, marken)
        seitenText?.text = String.format(Texte.t("seite_von"), seite + 1, seitenZahl)
        // An den Enden ist ein Pfeil sinnlos — ausgegraut statt ins Leere klickbar.
        seiteZurueck?.isEnabled = seite > 0
        seiteVor?.isEnabled = seite < seitenZahl - 1
    }

    private fun seitenLeiste(): LinearLayout = LinearLayout(this).apply {
        orientation = LinearLayout.HORIZONTAL
        setPadding(24, 8, 24, 8)
        seiteZurueck = Button(this@MarkierActivity).apply {
            text = "◀"
            isSingleLine = true
            setOnClickListener { zeigeSeite(seite - 1) }
        }
        seiteVor = Button(this@MarkierActivity).apply {
            text = "▶"
            isSingleLine = true
            setOnClickListener { zeigeSeite(seite + 1) }
        }
        seitenText = TextView(this@MarkierActivity).apply {
            text = String.format(Texte.t("seite_kurz"), seitenZahl)
            textSize = 14f
            setPadding(24, 0, 24, 0)
        }
        addView(seiteZurueck)
        addView(seitenText)
        addView(seiteVor)
        seiteZurueck?.isEnabled = false
        seiteVor?.isEnabled = seitenZahl > 1
    }

    private fun fertig() {
        val formen = ansicht.formen
        if (pdfQuelle != null) {
            // PDF: alle Seiten mit ihren Marken zurückgeben.
            formenJeSeite[seite] = formen
            val gesamt = org.json.JSONObject()
            var anzahl = 0
            for ((nummer, marken) in formenJeSeite) {
                if (marken.isEmpty()) continue
                val reihe = org.json.JSONArray()
                for (f in marken) reihe.put(Formen.alsJson(f))
                gesamt.put(nummer.toString(), reihe)
                anzahl += marken.size
            }
            if (anzahl == 0) {
                setResult(RESULT_CANCELED); finish(); return
            }
            val daten = Intent()
            daten.putExtra("seiten", gesamt.toString())
            daten.putExtra("pdf", pdfQuelle.toString())
            daten.putExtra("name", pdfName)
            setResult(RESULT_OK, daten)
            finish()
            return
        }
        if (formen.isEmpty()) {
            setResult(RESULT_CANCELED); finish(); return
        }
        val reihe = org.json.JSONArray()
        for (f in formen) {
            reihe.put(org.json.JSONObject().apply {
                put("typ", f.typ)
                put("x0", f.x0.toDouble()); put("y0", f.y0.toDouble())
                put("x1", f.x1.toDouble()); put("y1", f.y1.toDouble())
                put("text", f.text)
                put("groesse", f.groesse.toDouble())
                put("stil", f.stil)
                put("dicke", f.dicke.toDouble())
                put("richtung", f.richtung)
                put("farbe", f.farbe)
                put("rahmenFarbe", f.rahmenFarbe)
            })
        }
        val daten = Intent()
        daten.putExtra("formen", reihe.toString())
        formen.firstOrNull { it.typ == "schwaerzen" }?.let {
            daten.putExtra("x0", it.x0); daten.putExtra("y0", it.y0)
            daten.putExtra("x1", it.x1); daten.putExtra("y1", it.y1)
        }
        setResult(RESULT_OK, daten)
        finish()
    }
}

/** Zeigt das Bild, nimmt Formen auf und zeichnet sie sofort. */
class MarkierAnsicht(kontext: android.content.Context, bild: Bitmap) : View(kontext) {

    /** Das Bild der aktuellen Seite — beim Blättern ausgetauscht (27.11.2026). */
    var bild: Bitmap = bild
        set(wert) {
            field = wert
            ausgewaehlt = null
            invalidate()
        }

    /** Die Marken der aktuellen Seite — beim Blättern ausgetauscht. */
    var formen: MutableList<Form> = mutableListOf()

    /** Alles verwerfen, wenn die Seite wechselt. */
    fun setzeSeite(neuesBild: Bitmap, neueFormen: MutableList<Form>) {
        bild = neuesBild
        formen = neueFormen
        invalidate()
    }

    private var startX = 0f
    private var startY = 0f
    private var aktuell: RectF? = null
    private var ausgewaehlt: Int? = null
    private var griffAktiv = false
    private var griffAnfang = false
    private var verschieben = false
    private var versatzX = 0f
    private var versatzY = 0f

    /** Abstand eines Punktes zur Strecke (a,b) — für schmale Pfeile. */
    private fun abstandZurStrecke(px: Float, py: Float, ax: Float, ay: Float,
                                  bx: Float, by: Float): Double {
        val dx = (bx - ax).toDouble()
        val dy = (by - ay).toDouble()
        val laenge = dx * dx + dy * dy
        if (laenge < 0.0001) return Math.hypot((px - ax).toDouble(), (py - ay).toDouble())
        var t = ((px - ax) * dx + (py - ay) * dy) / laenge
        t = t.coerceIn(0.0, 1.0)
        return Math.hypot((px - (ax + t * dx)).toDouble(), (py - (ay + t * dy)).toDouble())
    }
    private var werkzeug = "schwaerzen"
    private var stempelText = Texte.t("stempel_GEPRUEFT")
    private var textStil = "normal"
    private var textGroesse = 0.024f
    private var pfeilRichtung = "rechts"
    private var pfeilDicke = 0.006f
    /** Farbe für Kasten, Markieren, Linien, Text — aus dem Werkzeug »Farbe…«. */
    private var markierFarbe = android.graphics.Color.BLACK
    private var stempelGroesse = 0.032f
    private var textFarbe = android.graphics.Color.BLACK
    private var pfeilFarbe = android.graphics.Color.BLACK
    private var stempelFarbe = android.graphics.Color.RED
    private var stempelRahmen = android.graphics.Color.RED

    fun setzeWerkzeug(wert: String) { werkzeug = wert }
    private var stempelStil = "normal"

    fun setzeStempel(wert: String, groesse: Float, stil: String,
                     farbe: Int, rahmen: Int) {
        stempelText = wert
        stempelGroesse = groesse
        stempelStil = stil
        stempelFarbe = farbe
        stempelRahmen = rahmen
    }
    fun setzeText(stil: String, groesse: Float, farbe: Int) {
        textStil = stil; textGroesse = groesse; textFarbe = farbe
    }
    fun setzePfeil(richtung: String, dicke: Float, farbe: Int) {
        pfeilRichtung = richtung; pfeilDicke = dicke; pfeilFarbe = farbe
    }

    /** Farbe für alle Markierungen außer Stempel und Pfeil (30.11.2026). */
    fun setzeMarkierFarbe(farbe: Int) {
        markierFarbe = farbe
    }

    fun rueckgaengig() {
        // Absichtlich wehrhaft: „Rückgängig" hat das Fenster geschlossen
        // (Julius, 25.11.2026). Wenn hier etwas wirft, darf die App nicht sterben —
        // die Meldung erscheint, und der Stand bleibt.
        try {
            if (formen.isEmpty()) return
            formen.removeAt(formen.size - 1)
            if (ausgewaehlt != null && ausgewaehlt!! >= formen.size) ausgewaehlt = null
            griffAktiv = false
            verschieben = false
            invalidate()
        } catch (fehler: Throwable) {
            android.widget.Toast.makeText(context,
                Texte.t("rueckgaengig_nein") + fehler.javaClass.simpleName,
                android.widget.Toast.LENGTH_LONG).show()
        }
    }

    private fun ziel(): RectF {
        val s = minOf(width.toFloat() / bild.width, height.toFloat() / bild.height)
        val b = RectF(0f, 0f, bild.width * s, bild.height * s)
        b.offset((width - b.width()) / 2f, (height - b.height()) / 2f)
        return b
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val z = ziel()
        canvas.drawBitmap(bild, null, z, null)
        for (f in formen) zeichne(canvas, f, z)
        aktuell?.let {
            canvas.drawRect(it, Paint().apply {
                color = Color.GREEN; style = Paint.Style.STROKE; strokeWidth = 4f
            })
        }
        ausgewaehlt?.let { i ->
            val f = formen.getOrNull(i) ?: return@let
            val x0 = z.left + f.x0 * z.width()
            val y0 = z.top + f.y0 * z.height()
            val x1 = z.left + f.x1 * z.width()
            val y1 = z.top + f.y1 * z.height()
            // Griffe deutlich sichtbar (30.11.2026): Julius — »Verschieben = Finger in die
            // Form, Drehen = am runden Griff ziehen, ist nicht sichtbar«. Größer und mit
            // hellem Rand, damit sie auf jedem Bild auffallen.
            canvas.drawCircle(x1, y1, 24f, Paint().apply {
                color = Color.argb(245, 0, 160, 255); style = Paint.Style.FILL
            })
            canvas.drawCircle(x1, y1, 24f, Paint().apply {
                color = Color.WHITE; strokeWidth = 4f; style = Paint.Style.STROKE
            })
            canvas.drawCircle(x0, y0, 24f, Paint().apply {
                color = Color.argb(245, 255, 150, 0); style = Paint.Style.FILL
            })
            canvas.drawCircle(x0, y0, 24f, Paint().apply {
                color = Color.WHITE; strokeWidth = 4f; style = Paint.Style.STROKE
            })
            canvas.drawLine(x0, y0, x1, y1, Paint().apply {
                color = Color.argb(160, 0, 160, 255); strokeWidth = 3f
                style = Paint.Style.STROKE
            })
            // Grüner Umriß NUR beim Verwischen (1.12.2026): Er war eingeführt worden, weil
            // man beim Verwischen nicht sieht, wo die Form liegt. Bei Pfeil, Text und
            // Stempel ist die Form selbst sichtbar — dort störte der Rahmen (Julius:
            // »beim pfeil bewegen hat es immer einen gruenen rahmen«).
            if (f.typ == "verwischen") {
                val r = RectF(minOf(x0, x1), minOf(y0, y1), maxOf(x0, x1), maxOf(y0, y1))
                r.inset(-6f, -6f)
                canvas.drawRect(r, Paint().apply {
                    color = Color.argb(200, 0, 220, 120); strokeWidth = 3f
                    style = Paint.Style.STROKE
                })
            }
        }
    }

    private fun zeichne(canvas: Canvas, f: Form, z: RectF) {
        val links = z.left + f.x0 * z.width()
        val oben = z.top + f.y0 * z.height()
        val rechts = z.left + f.x1 * z.width()
        val unten = z.top + f.y1 * z.height()
        val dicke = (if (f.dicke > 0f) f.dicke else 0.006f) * z.height()
        // Farben aus der Markierung (30.11.2026): Die Vorschau zeichnete feste Farben und
        // zeigte damit die Farbwahl nicht an; »verwischen« hatte GAR KEINE Darstellung —
        // Julius: »verwischen kein effekt bei auswahl aber im ergebnis«.
        when (f.typ) {
            "schwaerzen" -> canvas.drawRect(links, oben, rechts, unten,
                Paint().apply { color = Color.BLACK })
            "hervorheben" -> canvas.drawRect(links, oben, rechts, unten,
                Paint().apply {
                    color = Color.argb(120, Color.red(f.farbe), Color.green(f.farbe),
                                       Color.blue(f.farbe))
                })
            "unterstreichen" -> canvas.drawRect(links, unten - dicke * 1.5f, rechts, unten,
                Paint().apply { color = f.farbe })
            "durchstreichen" -> canvas.drawRect(links, (oben + unten) / 2f - dicke, rechts,
                (oben + unten) / 2f + dicke, Paint().apply { color = f.farbe })
            "verwischen" -> Formen.verwischenZeichnen(
                canvas, bild,
                f.x0 * bild.width, f.y0 * bild.height,
                f.x1 * bild.width, f.y1 * bild.height,
                android.graphics.RectF(links, oben, rechts, unten))
            "pfeil" -> {
                val sx = z.left + f.x0 * z.width()
                val sy = z.top + f.y0 * z.height()
                val ex = z.left + f.x1 * z.width()
                val ey = z.top + f.y1 * z.height()
                canvas.drawLine(sx, sy, ex, ey, Paint().apply {
                    color = f.farbe; strokeWidth = dicke; style = Paint.Style.STROKE
                })
                val voll = Paint().apply { color = f.farbe }
                if (f.richtung == "rechts" || f.richtung == "beide") {
                    canvas.drawPath(Formen.spitze(sx, sy, ex, ey, dicke * 6f), voll)
                }
                if (f.richtung == "links" || f.richtung == "beide") {
                    canvas.drawPath(Formen.spitze(ex, ey, sx, sy, dicke * 6f), voll)
                }
            }
            "text" -> canvas.drawText(f.text.ifBlank { Texte.t("art_text") }, links, unten - 4f,
                Paint().apply {
                    color = f.farbe
                    textSize = (if (f.groesse > 0f) f.groesse else 0.03f) * z.height()
                    typeface = Formen.schrift(f.stil)
                })
            "stempel" -> {
                canvas.drawRect(links, oben, rechts, unten,
                    Paint().apply { color = Color.argb(210, 255, 255, 255) })
                canvas.drawRect(links, oben, rechts, unten, Paint().apply {
                    color = f.rahmenFarbe; style = Paint.Style.STROKE; strokeWidth = dicke
                })
                val stempelGroesse = if (f.groesse > 0f) f.groesse * z.height()
                                     else ((unten - oben) * 0.6f).coerceAtLeast(18f)
                canvas.drawText(f.text.ifBlank { Texte.t("stempel_GEPRUEFT") }, links + 8f,
                    (oben + unten) / 2f + stempelGroesse / 3f,
                    Paint().apply {
                        color = f.farbe; textSize = stempelGroesse
                        typeface = Formen.schrift(f.stil)
                    })
            }
            "verwischen" -> {
                // Vorschau: den Ausschnitt klein und wieder groß zeichnen — weich, so wie das
                // Ergebnis. Vorher lagen graue Kästchen darüber; das sah nach Raster aus
                // (Julius, 26.11.2026: „verwischen nicht so schön").
                val kasten = RectF(links, oben, rechts, unten)
                val faktor = 10f
                val klein = Bitmap.createBitmap(
                    ((rechts - links) / faktor).toInt().coerceAtLeast(1),
                    ((unten - oben) / faktor).toInt().coerceAtLeast(1),
                    Bitmap.Config.ARGB_8888)
                val maler = Canvas(klein)
                maler.drawBitmap(bild,
                    android.graphics.Rect(links.toInt(), oben.toInt(),
                                          rechts.toInt(), unten.toInt()),
                    RectF(0f, 0f, klein.width.toFloat(), klein.height.toFloat()),
                    Paint().apply { isFilterBitmap = true })
                canvas.drawBitmap(klein, null, kasten,
                    Paint().apply { isFilterBitmap = true })
                klein.recycle()
            }
        }
    }

    override fun onTouchEvent(ereignis: MotionEvent): Boolean {
        // Griff am Endpunkt: funktioniert in jedem Werkzeug, damit Drehen nicht erst
        // gesucht werden muß (Julius, 25.11.2026: „nichts ist drehbar").
        if (ereignis.action == MotionEvent.ACTION_DOWN) {
            val z = ziel()
            for (i in formen.indices.reversed()) {
                val f = formen[i]
                val ex = z.left + f.x1 * z.width()
                val ey = z.top + f.y1 * z.height()
                val sx = z.left + f.x0 * z.width()
                val sy = z.top + f.y0 * z.height()
                val dEnde = Math.hypot((ereignis.x - ex).toDouble(),
                                       (ereignis.y - ey).toDouble())
                val dAnfang = Math.hypot((ereignis.x - sx).toDouble(),
                                         (ereignis.y - sy).toDouble())

                // Zuerst prüfen: liegt der Finger INNEN? Dann verschieben.
                // Vorher hatten die Griffe 44 Pixel und lagen bei kleinen Formen
                // (Text, Stempel) über der ganzen Fläche — dadurch wurde nur
                // gestreckt statt verschoben (Julius, 25.11.2026).
                val innen = if (f.typ == "pfeil") {
                    abstandZurStrecke(ereignis.x, ereignis.y, sx, sy, ex, ey) < 26.0
                } else {
                    ereignis.x in minOf(sx, ex)..maxOf(sx, ex) &&
                        ereignis.y in minOf(sy, ey)..maxOf(sy, ey)
                }
                val griffFrei = minOf(dEnde, dAnfang) > 34.0

                if (innen && griffFrei) {
                    ausgewaehlt = i
                    verschieben = true
                    versatzX = ereignis.x - (sx + ex) / 2f
                    versatzY = ereignis.y - (sy + ey) / 2f
                    invalidate()
                    return true
                }
                if (dEnde < 44.0 || dAnfang < 44.0) {
                    ausgewaehlt = i
                    griffAktiv = true
                    griffAnfang = dAnfang < dEnde
                    invalidate()
                    return true
                }
            }
        }
        if (verschieben) {
            val z = ziel()
            val f = ausgewaehlt?.let { formen.getOrNull(it) } ?: return true
            if (ereignis.action == MotionEvent.ACTION_MOVE) {
                val mitteX = ((ereignis.x - versatzX - z.left) / z.width()).coerceIn(0f, 1f)
                val mitteY = ((ereignis.y - versatzY - z.top) / z.height()).coerceIn(0f, 1f)
                val halbeB = (f.x1 - f.x0) / 2f
                val halbeH = (f.y1 - f.y0) / 2f
                f.x0 = mitteX - halbeB; f.x1 = mitteX + halbeB
                f.y0 = mitteY - halbeH; f.y1 = mitteY + halbeH
                invalidate()
            }
            if (ereignis.action == MotionEvent.ACTION_UP) {
                verschieben = false
                invalidate()
            }
            return true
        }
        if (griffAktiv) {
            val z = ziel()
            val f = ausgewaehlt?.let { formen.getOrNull(it) } ?: return true
            if (ereignis.action == MotionEvent.ACTION_MOVE) {
                val neuX = ((ereignis.x - z.left) / z.width()).coerceIn(0f, 1f)
                val neuY = ((ereignis.y - z.top) / z.height()).coerceIn(0f, 1f)
                if (griffAnfang) {
                    f.x0 = neuX; f.y0 = neuY
                } else {
                    f.x1 = neuX; f.y1 = neuY
                }
                invalidate()
            }
            if (ereignis.action == MotionEvent.ACTION_UP) {
                griffAktiv = false
                invalidate()
            }
            return true
        }
        when (ereignis.action) {
            MotionEvent.ACTION_DOWN -> {
                startX = ereignis.x; startY = ereignis.y
                aktuell = RectF(startX, startY, startX, startY)
            }
            MotionEvent.ACTION_MOVE -> {
                aktuell = RectF(minOf(startX, ereignis.x), minOf(startY, ereignis.y),
                                maxOf(startX, ereignis.x), maxOf(startY, ereignis.y))
            }
            MotionEvent.ACTION_UP -> {
                val r = aktuell
                aktuell = null
                if (r != null && r.width() > 12 && r.height() > 8) {
                    val z = ziel()
                    fun nx(x: Float) = ((x - z.left) / z.width()).coerceIn(0f, 1f)
                    fun ny(y: Float) = ((y - z.top) / z.height()).coerceIn(0f, 1f)
                    if (werkzeug == "text") {
                        val feld = EditText(context)
                        PalettenDialog(context)
                            .setTitle(Texte.t("text_in_rahmen"))
                            .setView(feld)
                            .setPositiveButton("OK") { _, _ ->
                                formen.add(Form("text", nx(r.left), ny(r.top),
                                                nx(r.right), ny(r.bottom),
                                                feld.text.toString().ifBlank { Texte.t("art_text") },
                                                textGroesse, textStil, 0f, "rechts",
                                                textFarbe, textFarbe))
                                invalidate()
                            }
                            .setNegativeButton(Texte.t("abbrechen"), null)
                            .show()
                    } else {
                        val text = when (werkzeug) {
                            "stempel" -> stempelText
                            else -> ""
                        }
                        // Pfeile behalten Start und Ende; alle anderen werden sortiert.
                        val istPfeil = werkzeug == "pfeil"
                        val formGroesse = if (werkzeug == "stempel") stempelGroesse else 0f
                        val stil = if (werkzeug == "stempel") stempelStil else textStil
                        val farbe = when (werkzeug) {
                            "stempel" -> stempelFarbe
                            "pfeil" -> pfeilFarbe
                            else -> markierFarbe
                        }
                        val rahmen = if (werkzeug == "stempel") stempelRahmen else farbe
                        if (istPfeil) {
                            formen.add(Form(werkzeug, nx(startX), ny(startY),
                                            nx(ereignis.x), ny(ereignis.y), "",
                                            formGroesse, stil, pfeilDicke, pfeilRichtung,
                                            farbe, rahmen))
                        } else {
                            formen.add(Form(werkzeug, nx(r.left), ny(r.top),
                                            nx(r.right), ny(r.bottom), text,
                                            formGroesse, stil, pfeilDicke, pfeilRichtung,
                                            farbe, rahmen))
                        }
                        invalidate()
                    }
                }
            }
        }
        invalidate()
        return true
    }
}
