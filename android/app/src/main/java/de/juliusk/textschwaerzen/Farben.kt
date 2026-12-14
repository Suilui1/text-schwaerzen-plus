package de.juliusk.textschwaerzen

import android.graphics.Color

/** Farbpalette für Text, Pfeile und Stempel. */
object Farben {

    val NAMEN: List<String>
        get() = listOf(
            Texte.t("farbe_schwarz"), Texte.t("farbe_rot"), Texte.t("farbe_blau"),
            Texte.t("farbe_gruen"), Texte.t("farbe_gelb"), Texte.t("farbe_orange"),
            Texte.t("farbe_lila"), Texte.t("farbe_weiss")
        )

    val WERTE = listOf(
        Color.BLACK, Color.RED, Color.BLUE, Color.GREEN,
        Color.YELLOW, Color.rgb(255, 140, 0), Color.rgb(128, 0, 128), Color.WHITE
    )

    fun name(farbe: Int): String {
        val i = WERTE.indexOf(farbe)
        return if (i >= 0) NAMEN[i] else Texte.t("farbe_kurz")
    }

    /** Gut lesbare Schrift auf hellem wie dunklem Grund. */
    fun lesbar(hintergrund: Int): Int {
        val helligkeit = (0.299 * Color.red(hintergrund) + 0.587 * Color.green(hintergrund) +
            0.114 * Color.blue(hintergrund))
        return if (helligkeit > 160) Color.BLACK else Color.WHITE
    }
}
