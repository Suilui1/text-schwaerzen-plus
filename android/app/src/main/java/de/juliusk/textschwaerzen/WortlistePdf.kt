package de.juliusk.textschwaerzen

import android.app.Activity
import android.app.AlertDialog
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.pdf.PdfRenderer
import android.net.Uri
import android.os.ParcelFileDescriptor
import android.view.Gravity
import android.view.ViewGroup
import android.widget.Button
import android.widget.CheckBox
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import java.io.File
import java.util.concurrent.Executors

/**
 * Wortliste für PDFs — seitenweise (14.12.2026, Punkt 4 der Android-Parität).
 *
 * Anlaß: Julius — »Android-Parität: Wortliste, PDF, txt wie auf dem Rechner«. Auf dem
 * Rechner blättert `frage_worte_pdf` durch die Seiten und merkt die Auswahl je Seite;
 * auf Android gab es die Wortliste bisher nur für Bilder, ein PDF wurde nur nach
 * Regeln geschwärzt. Hier wird jede Seite gerendert, ihre Wörter erkannt und
 * angekreuzt. Die Auswahl einer Seite gilt nur für diese Seite.
 *
 * Die Erkennung läuft auf derselben Breite wie die spätere Verarbeitung
 * (2000 Pixel), damit die angekreuzten Wörter dort auch gefunden werden.
 */
object WortlistePdf {

    fun zeige(activity: Activity, uri: Uri, erkennung: Erkennung,
              fertig: (Map<Int, Set<String>>) -> Unit) {
        val zwischen = File(activity.cacheDir, "wortliste.pdf")
        try {
            activity.contentResolver.openInputStream(uri)?.use { quelle ->
                zwischen.outputStream().use { ziel -> quelle.copyTo(ziel) }
            } ?: run {
                Toast.makeText(activity, Texte.t("pdf_fehler"), Toast.LENGTH_LONG).show()
                return
            }
            val descriptor = ParcelFileDescriptor.open(
                zwischen, ParcelFileDescriptor.MODE_READ_ONLY)
            val renderer = try {
                PdfRenderer(descriptor)
            } catch (fehler: Throwable) {
                descriptor.close()
                throw fehler
            }
            Dialog(activity, zwischen, descriptor, renderer, erkennung, fertig).zeigen()
        } catch (fehler: Throwable) {
            Toast.makeText(activity,
                Texte.t("pdf_fehler") + ": " + fehler.message,
                Toast.LENGTH_LONG).show()
            zwischen.delete()
        }
    }

    private class Dialog(
        private val activity: Activity,
        private val zwischen: File,
        private val descriptor: ParcelFileDescriptor,
        private val renderer: PdfRenderer,
        private val erkennung: Erkennung,
        private val fertig: (Map<Int, Set<String>>) -> Unit,
    ) {
        private val anzahl = renderer.pageCount
        private var jetzt = 1
        private var offen = true

        /** Zählt die Ladevorgänge: ein alter Lauf darf keine neue Seite überschreiben. */
        private var lauf = 0
        private val auswahl = mutableMapOf<Int, MutableSet<String>>()
        private val kaestchen = mutableListOf<Pair<CheckBox, String>>()
        private val ausfuehrer = Executors.newSingleThreadExecutor()
        private lateinit var seiteText: TextView
        private lateinit var stand: TextView
        private lateinit var liste: LinearLayout
        private lateinit var hinweis: TextView
        private lateinit var zurueck: Button
        private lateinit var vor: Button
        private lateinit var fenster: AlertDialog

        fun zeigen() {
            if (anzahl < 1) {
                Toast.makeText(activity, Texte.t("kein_pdf"), Toast.LENGTH_LONG).show()
                schliessen()
                return
            }
            val farben = Darstellung.geltenderFarbsatz(activity)
            val dichte = activity.resources.displayMetrics.density
            fun dp(wert: Int) = (wert * dichte).toInt()

            val inhalt = LinearLayout(activity).apply {
                orientation = LinearLayout.VERTICAL
                setPadding(dp(20), dp(8), dp(20), dp(4))
            }
            hinweis = TextView(activity).apply {
                text = Texte.t("wort_text")
                setTextColor(farben.schrift)
                setPadding(0, 0, 0, dp(4))
            }
            inhalt.addView(hinweis)
            // Eigene Zeile für »Erkennung läuft …« und die Anzahl: der erklärende
            // Hinweis oben bleibt dadurch sichtbar (14.12.2026 im Emulator gesehen).
            stand = TextView(activity).apply {
                setTextColor(farben.schrift)
                setPadding(0, 0, 0, dp(8))
            }
            inhalt.addView(stand)

            val leiste = LinearLayout(activity).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
            }
            zurueck = Button(activity).apply {
                text = Texte.t("zurueck")
                setOnClickListener { seiteZeigen(jetzt - 1) }
            }
            seiteText = TextView(activity).apply {
                gravity = Gravity.CENTER
                setTextColor(farben.schrift)
            }
            vor = Button(activity).apply {
                text = Texte.t("weiter")
                setOnClickListener { seiteZeigen(jetzt + 1) }
            }
            leiste.addView(zurueck, LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT))
            leiste.addView(seiteText, LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
            leiste.addView(vor, LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT))
            inhalt.addView(leiste)

            val rollen = ScrollView(activity).apply {
                isFillViewport = true
            }
            liste = LinearLayout(activity).apply {
                orientation = LinearLayout.VERTICAL
                setPadding(0, dp(8), 0, dp(8))
            }
            rollen.addView(liste)
            inhalt.addView(rollen, LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, dp(360)))

            val unten = LinearLayout(activity).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
            }
            val alle = Button(activity).apply {
                text = Texte.t("alle")
                setOnClickListener { alleSetzen(true) }
            }
            val keine = Button(activity).apply {
                text = Texte.t("keine")
                setOnClickListener { alleSetzen(false) }
            }
            unten.addView(alle)
            unten.addView(keine)
            inhalt.addView(unten)

            fenster = PalettenDialog(activity)
                .setTitle(Texte.t("wort_titel"))
                .setView(inhalt)
                .setPositiveButton(Texte.t("schwaerzen"), null)
                .setNegativeButton(Texte.t("abbrechen"), null)
                .show()
            fenster.setOnDismissListener { schliessen() }
            // Eigener Zuhörer: bei leerer Auswahl bleibt der Dialog offen (sonst würde
            // ein PDF ohne Kreuze wortlos »bearbeitet«).
            fenster.getButton(android.content.DialogInterface.BUTTON_POSITIVE)
                ?.setOnClickListener {
                    sichern()
                    val gewaehlt = auswahl.filterValues { it.isNotEmpty() }
                        .mapValues { it.value.toSet() }
                    if (gewaehlt.isEmpty()) {
                        Toast.makeText(activity, Texte.t("nichts_angekreuzt"),
                            Toast.LENGTH_SHORT).show()
                        return@setOnClickListener
                    }
                    fertig(gewaehlt)
                    fenster.dismiss()
                }
            seiteZeigen(1)
        }

        private fun seiteZeigen(nummer: Int) {
            if (!offen) return
            val ziel = nummer.coerceIn(1, anzahl)
            sichern()
            jetzt = ziel
            seiteText.text = String.format(Texte.t("seite_von"), ziel, anzahl)
            zurueck.isEnabled = ziel > 1
            vor.isEnabled = ziel < anzahl
            kaestchen.clear()
            liste.removeAllViews()
            stand.text = Texte.t("erkennung_laeuft")
            val dieserLauf = ++lauf
            ausfuehrer.execute {
                val gefunden = try {
                    erkenne(ziel)
                } catch (fehler: Throwable) {
                    null
                }
                activity.runOnUiThread {
                    if (!offen || dieserLauf != lauf) return@runOnUiThread
                    liste.removeAllViews()
                    kaestchen.clear()
                    if (gefunden == null || gefunden.isEmpty()) {
                        stand.text = Texte.t("kein_text_punkt")
                        return@runOnUiThread
                    }
                    stand.text = Texte.t("woerter_ankreuzen_titel") +
                        " (" + gefunden.size + ")."
                    val farben = Darstellung.geltenderFarbsatz(activity)
                    val schonGewaehlt = auswahl[ziel] ?: mutableSetOf()
                    for ((wort, wieOft) in gefunden) {
                        val kaestchenView = CheckBox(activity).apply {
                            text = if (wieOft > 1) "$wort  ($wieOft×)" else wort
                            setTextColor(farben.schrift)
                            isChecked = wort in schonGewaehlt
                            setOnCheckedChangeListener { _, an ->
                                val menge = auswahl.getOrPut(ziel) { mutableSetOf() }
                                if (an) menge.add(wort) else menge.remove(wort)
                            }
                        }
                        liste.addView(kaestchenView)
                        kaestchen.add(kaestchenView to wort)
                    }
                }
            }
        }

        /** Merkt die Kreuze der gerade gezeigten Seite. */
        private fun sichern() {
            if (kaestchen.isEmpty()) return
            val menge = auswahl.getOrPut(jetzt) { mutableSetOf() }
            for ((view, wort) in kaestchen) {
                if (view.isChecked) menge.add(wort) else menge.remove(wort)
            }
        }

        private fun alleSetzen(an: Boolean) {
            for ((view, wort) in kaestchen) {
                view.isChecked = an
                val menge = auswahl.getOrPut(jetzt) { mutableSetOf() }
                if (an) menge.add(wort) else menge.remove(wort)
            }
        }

        /** Wörter einer Seite mit Häufigkeit, häufigste zuerst. */
        private fun erkenne(nummer: Int): List<Pair<String, Int>> {
            val seite = renderer.openPage(nummer - 1)
            return try {
                val breite = 2000
                val hoehe = (breite.toFloat() * seite.height / seite.width).toInt()
                    .coerceAtLeast(1)
                val bild = Bitmap.createBitmap(breite, hoehe, Bitmap.Config.ARGB_8888)
                Canvas(bild).drawColor(Color.WHITE)
                seite.render(bild, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                val zaehler = erkennung.woerter(bild)
                    .map { it.text.trim() }
                    .filter { it.isNotEmpty() }
                    .groupingBy { it }
                    .eachCount()
                bild.recycle()
                zaehler.entries
                    .sortedWith(compareByDescending<Map.Entry<String, Int>> { it.value }
                        .thenBy { it.key })
                    .map { it.key to it.value }
            } finally {
                seite.close()
            }
        }

        /** Schließt Renderer und Datei erst, wenn kein Lauf mehr arbeitet. */
        private fun schliessen() {
            if (!offen) return
            offen = false
            lauf++
            ausfuehrer.execute {
                try {
                    renderer.close()
                } catch (fehler: Throwable) {
                }
                try {
                    descriptor.close()
                } catch (fehler: Throwable) {
                }
                zwischen.delete()
            }
            ausfuehrer.shutdown()
        }
    }
}
