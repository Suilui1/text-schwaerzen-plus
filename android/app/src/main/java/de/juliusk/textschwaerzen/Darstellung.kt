package de.juliusk.textschwaerzen

import android.app.Activity
import android.content.Context
import android.content.res.Configuration
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.widget.Button
import android.widget.TextView
import androidx.appcompat.app.AppCompatDelegate

/**
 * Aussehen der App: Hell, Dunkel oder wie das Gerät (Julius' Wunsch, 25.11.2026:
 * „kann man die gesamte GUI verschönern mit Stil und Farbauswahl und hell dunkel modus").
 *
 * Bewußt ohne zusätzliche Bibliothek: runde Flächen, Akzentfarbe und Abstände werden
 * direkt gesetzt. Das hält das Paket klein und die App schnell.
 */
object Darstellung {

    /** „Wie das Gerät" folgt dem System; die fünf anderen sind die Paletten des Rechners. */
    enum class Farbsatz(
        /** Schlüssel für Texte.t(); der Anzeigename wird daraus geholt. */
        val schluessel: String,
        val hintergrund: Int,
        val karte: Int,
        val knopf: Int,
        val rahmen: Int,
        val schrift: Int,
        val leise: Int,
        val auswahl: Int,
        val hinweis: Int,
        val hinweisFlaeche: Int
    ) {
        SYSTEM("farbsatz_system", 0, 0, 0, 0, 0, 0, 0, 0, 0),
        TAG("palette_tag",
            Color.rgb(0xf6, 0xf3, 0xec), Color.rgb(0xff, 0xff, 0xff),
            Color.rgb(0xe8, 0xe3, 0xd8), Color.rgb(0x8f, 0x86, 0x77),
            Color.rgb(0x1b, 0x19, 0x16), Color.rgb(0x4e, 0x47, 0x3e),
            Color.rgb(0x1d, 0x58, 0x9c), Color.rgb(0x64, 0x44, 0x0d),
            Color.rgb(0xf0, 0xe6, 0xcd)),
        ABEND("palette_abend",
            Color.rgb(0x1c, 0x1b, 0x19), Color.rgb(0x24, 0x22, 0x20),
            Color.rgb(0x3a, 0x37, 0x33), Color.rgb(0x7a, 0x72, 0x68),
            Color.rgb(0xe9, 0xe2, 0xd6), Color.rgb(0xd3, 0xc8, 0xbb),
            Color.rgb(0xd2, 0x8f, 0x40), Color.rgb(0xee, 0xbb, 0x66),
            Color.rgb(0x3a, 0x33, 0x20)),
        NACHT("palette_nacht",
            Color.rgb(0x12, 0x11, 0x10), Color.rgb(0x1a, 0x19, 0x17),
            Color.rgb(0x2b, 0x28, 0x25), Color.rgb(0x6b, 0x63, 0x5a),
            Color.rgb(0xc9, 0xc0, 0xb4), Color.rgb(0xbd, 0xb3, 0xa6),
            Color.rgb(0xc8, 0x93, 0x52), Color.rgb(0xe7, 0xb5, 0x60),
            Color.rgb(0x33, 0x30, 0x1f)),
        KUNSTLICHT_NEUTRAL("palette_kunstlicht_neutral",
            Color.rgb(0x20, 0x24, 0x2a), Color.rgb(0x26, 0x2a, 0x31),
            Color.rgb(0x39, 0x40, 0x4a), Color.rgb(0x72, 0x7a, 0x86),
            Color.rgb(0xe8, 0xeb, 0xef), Color.rgb(0xcb, 0xd6, 0xe4),
            Color.rgb(0x60, 0xa1, 0xe8), Color.rgb(0xe3, 0xb4, 0x69),
            Color.rgb(0x2a, 0x2f, 0x36)),
        KUNSTLICHT_WARM("palette_kunstlicht_warm",
            Color.rgb(0x26, 0x23, 0x20), Color.rgb(0x2c, 0x29, 0x25),
            Color.rgb(0x41, 0x3a, 0x32), Color.rgb(0x7d, 0x72, 0x64),
            Color.rgb(0xef, 0xe8, 0xdc), Color.rgb(0xda, 0xcc, 0xb9),
            Color.rgb(0xd2, 0x8f, 0x40), Color.rgb(0xe2, 0xb5, 0x74),
            Color.rgb(0x34, 0x2f, 0x26));

        /** Anzeigename in der Sprache des Geräts. */
        val anzeige: String
            get() = Texte.t(schluessel)

        /** Dunkle Palette? Entscheidet über Schatten und Rahmen. */
        val dunkel: Boolean
            get() = this != SYSTEM && this != TAG
    }

    /** Formensprache der Oberflaeche - bewusst nur drei, sonst wird es Spielerei. */
    enum class Stil(val schluessel: String) {
        KLASSISCH("stil_klassisch"),
        WEICH("stil_weich"),
        FARBIG("stil_farbig");

        /** Anzeigename in der Sprache des Geräts. */
        val anzeige: String
            get() = Texte.t(schluessel)
    }


    data class Farben(
        val hintergrund: Int, val flaeche: Int, val text: Int, val akzent: Int, val dunkel: Boolean
    )

    private fun prefs(context: Context) =
        context.getSharedPreferences("darstellung", Context.MODE_PRIVATE)

    fun stil(context: Context): Stil {
        val wert = prefs(context).getString("stil", Stil.KLASSISCH.name) ?: Stil.KLASSISCH.name
        return try { Stil.valueOf(wert) } catch (fehler: Throwable) { Stil.KLASSISCH }
    }

    fun setzeStil(context: Context, stil: Stil) {
        prefs(context).edit().putString("stil", stil.name).apply()
    }

    fun farbsatz(context: Context): Farbsatz {
        val wert = prefs(context).getString("farbsatz", Farbsatz.SYSTEM.name) ?: Farbsatz.SYSTEM.name
        return try {
            Farbsatz.valueOf(wert)
        } catch (fehler: Throwable) {
            Farbsatz.SYSTEM
        }
    }

    fun setzeFarbsatz(context: Context, farbsatz: Farbsatz) {
        prefs(context).edit().putString("farbsatz", farbsatz.name).apply()
    }

    /** Ist es im System gerade Nacht? Nur für „Wie das Gerät". */
    private fun systemIstNacht(context: Context): Boolean =
        (context.resources.configuration.uiMode
         and Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES

    /** Der gerade geltende Farbsatz — „Wie das Gerät" aufgelöst zu Tag oder Nacht. */
    fun geltenderFarbsatz(context: Context): Farbsatz {
        val gewaehlt = farbsatz(context)
        if (gewaehlt != Farbsatz.SYSTEM) {
            return gewaehlt
        }
        return if (systemIstNacht(context)) Farbsatz.NACHT else Farbsatz.TAG
    }

    fun farben(context: Context): Farben {
        val fs = geltenderFarbsatz(context)
        return Farben(fs.hintergrund, fs.karte, fs.schrift, fs.auswahl, fs.dunkel)
    }

    /** Wendet Hintergrund und Textfarbe auf eine Activity an.
     *
     * Dazu stellt sie den Hell/Dunkel-Modus der App auf den Farbsatz ein (29.11.2026):
     * Die Dialoge kommen von der Plattform und waren in „Nacht" und „Abend" weiß — sie
     * nahmen die Systemeinstellung, nicht den Farbsatz. Mit MODE_NIGHT_YES/NO werden sie
     * dunkel bzw. hell wie die Palette.
     */
    fun anwenden(activity: Activity) {
        val f = farben(activity)
        activity.window?.decorView?.setBackgroundColor(f.hintergrund)
        val gewuenscht = if (f.dunkel) AppCompatDelegate.MODE_NIGHT_YES
                         else AppCompatDelegate.MODE_NIGHT_NO
        if (AppCompatDelegate.getDefaultNightMode() != gewuenscht) {
            AppCompatDelegate.setDefaultNightMode(gewuenscht)
        }
    }

    /** Macht aus einem gewöhnlichen Knopf einen runden, farbigen. */
    fun knopf(knopf: Button, context: Context, gefuellt: Boolean = false) {
        val f = farben(context)
        val grund = GradientDrawable()
        grund.cornerRadius = when (stil(context)) {
            Stil.WEICH -> 70f
            Stil.FARBIG -> 60f
            else -> 44f
        }
        val fs = geltenderFarbsatz(context)
        val farbig = stil(context) == Stil.FARBIG
        // Fläche und Schrift kommen aus der Palette. Weiß auf dem Akzent hätte nur
        // 2,7:1 (gemessen 29.11.2026) — die Paarung Schrift/Knopffläche hat 8,2 bis 13,7:1.
        grund.setColor(when {
            gefuellt -> fs.knopf
            farbig -> fs.karte
            else -> f.flaeche
        })
        grund.setStroke(2, fs.rahmen)
        knopf.background = grund
        knopf.setTextColor(fs.schrift)
        knopf.textSize = 15f
        knopf.setAllCaps(false)
        knopf.minHeight = 0
        knopf.minimumHeight = 0
        knopf.setPadding(28, 22, 28, 22)
        knopf.elevation = if (f.dunkel) 0f else 2f
    }

    /** Titel und Fließtext passend einfärben. */
    fun titel(text: TextView, context: Context) {
        text.setTextColor(farben(context).text)
    }
}

/**
 * Dialog im geltenden Farbsatz (29.11.2026).
 *
 * Anlaß: Die Dialoge kamen von der Plattform und waren in „Abend", „Nacht" und „Kunstlicht"
 * grau (nach dem Umbau auf den Nachtmodus) bzw. vorher weiß. Ein Android-Theme ist statisch
 * und kann nicht zur Laufzeit die Palette wechseln — deshalb färbt diese Klasse jeden Dialog
 * beim Anzeigen: Fläche in der Palettenfarbe, Titel und Text in der Schriftfarbe, Knöpfe in
 * der Akzentfarbe.
 */
class PalettenDialog(context: Context) : android.app.AlertDialog.Builder(context) {

    override fun show(): android.app.AlertDialog {
        // Schutz (4.12.2026): Ist die Activity schon beendet (Drehen, Sprachwechsel,
        // Zurück), wirft das Anzeigen eines Dialogs »WindowLeaked« — im Protokoll des
        // Emulators sah man genau das: »MainActivity has leaked window DecorView«.
        // Ein Dialog auf einer toten Activity nützt niemandem, also lieber gar nicht.
        val aktivitaet = context as? android.app.Activity
        if (aktivitaet != null && (aktivitaet.isFinishing || aktivitaet.isDestroyed)) {
            return create()
        }
        // erst bauen, dann färben, DANN anzeigen: `setOnShowListener` nach `show()`
        // zu setzen brachte nichts — der Zuhörer wurde nie aufgerufen (29.11.2026,
        // die Knöpfe blieben in der Plattformfarbe).
        val dialog = create()
        farbe(dialog, context)
        dialog.show()
        return dialog
    }

    private fun farbe(dialog: android.app.AlertDialog, context: Context) {
        val fs = Darstellung.geltenderFarbsatz(context)
        dialog.window?.setBackgroundDrawable(
            GradientDrawable().apply {
                setColor(fs.karte)
                cornerRadius = 28f
            })
        dialog.setOnShowListener {
            dialog.findViewById<TextView>(android.R.id.title)?.setTextColor(fs.schrift)
            dialog.findViewById<TextView>(android.R.id.message)?.setTextColor(fs.schrift)
            dialog.findViewById<android.widget.ListView>(android.R.id.list)?.setBackgroundColor(fs.karte)
            // Die Kennungen sind BUTTON_POSITIVE (-1), BUTTON_NEGATIVE (-2), BUTTON_NEUTRAL (-3).
            // Mit 0..2 kam immer null zurück — die Knöpfe blieben in der Plattformfarbe
            // (29.11.2026 im Bild gesehen).
            for (art in intArrayOf(
                    android.content.DialogInterface.BUTTON_POSITIVE,
                    android.content.DialogInterface.BUTTON_NEGATIVE,
                    android.content.DialogInterface.BUTTON_NEUTRAL)) {
                dialog.getButton(art)?.setTextColor(fs.auswahl)
            }
        }
    }
}
