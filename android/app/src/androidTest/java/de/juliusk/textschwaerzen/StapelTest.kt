package de.juliusk.textschwaerzen

import android.content.ContentValues
import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.pdf.PdfDocument
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/**
 * Geräteprüfung für den Stapel (14.12.2026).
 *
 * Baut drei echte Dateien (Bild, PDF, Text), läßt alle THREE in EINEM Lauf mit »alles«
 * schwärzen und prüft die WIRKUNG: drei Erfolge, keine Fehler, die Treffer sind aus dem
 * Text verschwunden, Bild und PDF sind lesbar.
 */
@RunWith(AndroidJUnit4::class)
class StapelTest {

    private val kontext = ApplicationProvider.getApplicationContext<Context>()

    private fun baueText(): File {
        val datei = File(kontext.cacheDir, "stapel-probe.txt")
        datei.writeText("Kontakt max.mustermann@example.com\nBestellung 12345\n", Charsets.UTF_8)
        return datei
    }

    private fun bauePdf(): File {
        val dokument = PdfDocument()
        val seite = dokument.startPage(PdfDocument.PageInfo.Builder(595, 842, 1).create())
        val stifT = Paint().apply { color = Color.BLACK; textSize = 22f }
        seite.canvas.drawText("Kontakt max.mustermann@example.com", 40f, 80f, stifT)
        seite.canvas.drawText("Bestellung 12345", 40f, 130f, stifT)
        dokument.finishPage(seite)
        val datei = File(kontext.cacheDir, "stapel-probe.pdf")
        datei.outputStream().use { dokument.writeTo(it) }
        dokument.close()
        return datei
    }

    private fun baueBild(): File {
        val bild = Bitmap.createBitmap(900, 300, Bitmap.Config.ARGB_8888)
        val zeichner = Canvas(bild)
        zeichner.drawColor(Color.WHITE)
        val stifT = Paint().apply {
            color = Color.BLACK
            textSize = 36f
            isAntiAlias = true
        }
        zeichner.drawText("Kontakt max.mustermann@example.com", 20f, 80f, stifT)
        zeichner.drawText("Bestellung 12345", 20f, 160f, stifT)
        val datei = File(kontext.cacheDir, "stapel-probe.png")
        datei.outputStream().use { bild.compress(Bitmap.CompressFormat.PNG, 100, it) }
        return datei
    }

    /** Legt die Datei in Downloads ab und gibt die Inhalts-Adresse zurück (wie SAF). */
    private fun inDownloads(datei: File, mime: String): Uri {
        val werte = ContentValues().apply {
            put(MediaStore.MediaColumns.DISPLAY_NAME, datei.name)
            put(MediaStore.MediaColumns.MIME_TYPE, mime)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)
            }
        }
        val sammlung = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q)
            MediaStore.Downloads.EXTERNAL_CONTENT_URI
        else MediaStore.Files.getContentUri("external")
        val uri = kontext.contentResolver.insert(sammlung, werte)
        assertNotNull("keine Inhalts-Adresse für " + datei.name, uri)
        kontext.contentResolver.openOutputStream(uri!!)?.use { aus ->
            datei.inputStream().use { ein -> ein.copyTo(aus) }
        }
        return uri
    }

    @Test
    fun stapelVerarbeitetBildPdfUndTextInEinemLauf() {
        val uris = listOf(inDownloads(baueBild(), "image/png"),
                          inDownloads(bauePdf(), "application/pdf"),
                          inDownloads(baueText(), "text/plain"))
        val ergebnis = Stapel.verarbeite(kontext, uris, Erkennung(kontext), "alles")
        assertEquals("Fehler: " + ergebnis.fehler.joinToString("; "),
                     3, ergebnis.erfolgreich)
        assertTrue("Fehler: " + ergebnis.fehler.joinToString("; "), ergebnis.fehler.isEmpty())
        assertEquals(3, ergebnis.dateien.size)
        for (eintrag in ergebnis.dateien) {
            val bytes = kontext.contentResolver.openInputStream(eintrag.uri)?.use { it.readBytes() }
            assertNotNull(eintrag.art + ": " + eintrag.uri, bytes)
            assertTrue(eintrag.art + ": leere Datei", (bytes?.size ?: 0) > 0)
        }
        val textErfolg = ergebnis.dateien.first { it.art == "text-aus" }
        val inhalt = kontext.contentResolver.openInputStream(textErfolg.uri)
            ?.use { String(it.readBytes(), Charsets.UTF_8) } ?: ""
        assertFalse("E-Mail steht noch im Ergebnis: $inhalt",
                    inhalt.contains("max.mustermann@example.com"))
    }
}
