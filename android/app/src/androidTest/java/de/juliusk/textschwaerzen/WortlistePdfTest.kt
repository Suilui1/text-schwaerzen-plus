package de.juliusk.textschwaerzen

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.pdf.PdfDocument
import android.graphics.pdf.PdfRenderer
import android.net.Uri
import android.os.ParcelFileDescriptor
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/**
 * Punkt 4 der Android-Parität: Wortliste je PDF-Seite (14.12.2026).
 *
 * Anlaß: Auf dem Rechner gilt die Wortliste einer Seite nur für diese Seite. Der Test
 * baut ein zweiseitiges PDF, schwärzt »Delta« NUR auf Seite 2 und liest das Ergebnis
 * mit derselben Erkennung zurück:
 *   Seite 1: »Alpha« und »Beta« stehen noch da.
 *   Seite 2: »Gamma« steht noch da, »Delta« ist weg.
 *
 * Damit ist nicht nur den Code, sondern die WIRKUNG gemessen — ein Kästen-Zähler
 * allein könnte auch auf der falschen Seite schwärzen.
 */
@RunWith(AndroidJUnit4::class)
class WortlistePdfTest {

    private val kontext = ApplicationProvider.getApplicationContext<Context>()

    private fun bauePdf(datei: File, seiten: List<List<String>>) {
        val dokument = PdfDocument()
        try {
            seiten.forEachIndexed { nummer, woerter ->
                val info = PdfDocument.PageInfo.Builder(600, 800, nummer + 1).create()
                val seite = dokument.startPage(info)
                seite.canvas.drawColor(Color.WHITE)
                val stift = Paint().apply {
                    color = Color.BLACK
                    textSize = 72f
                    isAntiAlias = true
                }
                var y = 180f
                for (wort in woerter) {
                    seite.canvas.drawText(wort, 60f, y, stift)
                    y += 140f
                }
                dokument.finishPage(seite)
            }
            datei.outputStream().use { dokument.writeTo(it) }
        } finally {
            dokument.close()
        }
    }

    private fun kopiere(uri: Uri): File {
        val ziel = File(kontext.cacheDir, "ergebnis-wortliste.pdf")
        kontext.contentResolver.openInputStream(uri)?.use { quelle ->
            ziel.outputStream().use { aus -> quelle.copyTo(aus) }
        }
        return ziel
    }

    private fun woerter(datei: File, seite: Int, erkennung: Erkennung): List<String> {
        val descriptor = ParcelFileDescriptor.open(datei, ParcelFileDescriptor.MODE_READ_ONLY)
        return try {
            PdfRenderer(descriptor).use { renderer ->
                renderer.openPage(seite).use { pdfSeite ->
                    val breite = 1200
                    val hoehe = (breite.toFloat() * pdfSeite.height / pdfSeite.width).toInt()
                    val bild = Bitmap.createBitmap(breite, hoehe, Bitmap.Config.ARGB_8888)
                    Canvas(bild).drawColor(Color.WHITE)
                    pdfSeite.render(bild, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                    val gefunden = erkennung.woerter(bild).map { it.text.trim().lowercase() }
                    bild.recycle()
                    gefunden
                }
            }
        } finally {
            descriptor.close()
        }
    }

    @Test
    fun nurDieGewaehlteSeiteWirdGeschwaerzt() {
        val quelle = File(kontext.cacheDir, "wortliste-quelle.pdf")
        bauePdf(quelle, listOf(listOf("Alpha", "Beta"), listOf("Gamma", "Delta")))
        val erkennung = Erkennung(kontext)
        try {
            val ergebnis = PdfVerarbeitung.verarbeite(
                kontext, Uri.fromFile(quelle), erkennung, "worte",
                "wortliste-test", null, worte = mapOf(2 to setOf("Delta")))
            assertTrue("Fehler: " + ergebnis.fehler, ergebnis.fehler.isEmpty())
            assertEquals(2, ergebnis.seiten)
            assertEquals(1, ergebnis.zaehler["wort"] ?: 0)
            val ziel = ergebnis.datei
            assertNotNull("Kein Ergebnis geschrieben", ziel)
            val datei = kopiere(ziel!!)
            try {
                val seite1 = woerter(datei, 0, erkennung)
                val seite2 = woerter(datei, 1, erkennung)
                assertTrue("Seite 1 soll Alpha zeigen: $seite1", seite1.contains("alpha"))
                assertTrue("Seite 1 soll Beta zeigen: $seite1", seite1.contains("beta"))
                assertTrue("Seite 2 soll Gamma zeigen: $seite2", seite2.contains("gamma"))
                assertTrue("Seite 2: Delta ist noch lesbar: $seite2",
                    !seite2.contains("delta"))
            } finally {
                datei.delete()
            }
        } finally {
            erkennung.schliessen()
            quelle.delete()
        }
    }
}
