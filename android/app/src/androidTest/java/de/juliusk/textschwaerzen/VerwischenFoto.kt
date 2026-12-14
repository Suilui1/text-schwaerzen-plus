package de.juliusk.textschwaerzen

import android.content.Context
import android.graphics.Bitmap
import android.provider.MediaStore
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.test.uiautomator.By
import androidx.test.uiautomator.UiDevice
import androidx.test.uiautomator.Until
import org.junit.Assert.assertNotNull
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/**
 * Nimmt den Editor mit einem PDF auf und zeichnet mit »Verwischen« über Text.
 *
 * Anlaß 1.12.2026: Julius — »verwischen in android weiterhin problematisch«, dazu ein Bild
 * mit zwei Griffen, aber ohne sichtbare Wirkung. Dieses Foto zeigt, was die VORSCHAU macht.
 */
@RunWith(AndroidJUnit4::class)
class VerwischenFoto {

    private val geraet = UiDevice.getInstance(InstrumentationRegistry.getInstrumentation())
    private val paket = "de.juliusk.textschwaerzen"

    private fun foto(name: String) {
        val kontext = ApplicationProvider.getApplicationContext<Context>()
        val datei = File(kontext.cacheDir, "foto-$name.png")
        geraet.takeScreenshot(datei)
        val werte = android.content.ContentValues().apply {
            put(MediaStore.Downloads.DISPLAY_NAME, "foto-$name.png")
            put(MediaStore.Downloads.MIME_TYPE, "image/png")
            if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.Q) {
                put(MediaStore.Downloads.RELATIVE_PATH, android.os.Environment.DIRECTORY_DOWNLOADS)
            }
        }
        val adresse = kontext.contentResolver.insert(
            MediaStore.Downloads.EXTERNAL_CONTENT_URI, werte)!!
        kontext.contentResolver.openOutputStream(adresse)!!.use { ziel ->
            datei.inputStream().use { it.copyTo(ziel) }
        }
    }

    @Test
    fun verwischenVorschau() {
        // Startfenster öffnen, damit der Editor dorthin zurückkehren kann
        geraet.pressHome(); geraet.waitForIdle()
        geraet.executeShellCommand("am start -n $paket/.MainActivity")
        TestHelfer.kompatibilitaetSchliessen(geraet)
        geraet.wait(Until.hasObject(By.pkg(paket).depth(0)), 20_000)

        val kontext = ApplicationProvider.getApplicationContext<Context>()
        // Eigenes dreiseitiges PDF im Cache: keine Rechte am fremden Ordner nötig
        // (die Datei unter /sdcard/Download gehört media_rw und ist für die App nicht
        // lesbar — daran scheiterte der erste Versuch).
        // Sein echtes PDF (38 Seiten, Scan) liegt als Anlage IM Test — Gradle
        // deinstalliert die App vor jedem Lauf und löscht dabei ihren Ordner, deshalb
        // kann die Datei nicht im App-Verzeichnis liegen.
        val geliehen = File(kontext.cacheDir, "gritzner.pdf")
        if (!geliehen.exists() || geliehen.length() < 100_000) {
            try {
                // Die Anlage liegt im TEST-Paket, nicht in der App — deshalb der Kontext
                // der Instrumentierung (1.12.2026: der erste Versuch las die App-Anlagen
                // und fand nichts, der Editor zeigte das selbst gebaute PDF).
                InstrumentationRegistry.getInstrumentation().context.assets
                    .open("gritzner.pdf").use { quelle ->
                    geliehen.outputStream().use { ziel -> quelle.copyTo(ziel) }
                }
            } catch (fehler: Exception) {
                println("Anlage nicht lesbar: $fehler")
            }
        }
        // Die Anlage gehört Julius und wird NICHT mitgeliefert: liegt sie nicht vor, baut
        // der Test sein eigenes PDF. So bleibt das Repository frei von fremden Scans.
        val pdf = if (geliehen.canRead() && geliehen.length() > 100_000) {
            println("PDF: ${geliehen.absolutePath} (${geliehen.length()} Bytes)")
            geliehen
        } else {
            File(kontext.cacheDir, "verwisch-probe.pdf")
        }
        if (pdf == geliehen) {
            // Eine Seite vorblättern (Seite 2 von 38), wie in Julius' Bild
            Thread.sleep(2500)
            // Genau EINE Seite vor (Seite 2 von 38) — wie in Julius' Aufnahme.
            geraet.findObject(androidx.test.uiautomator.By.textContains("▶"))?.click()
            Thread.sleep(3000)
            println("Seitenanzeige: " + (geraet.findObject(
                androidx.test.uiautomator.By.textContains("Seite"))?.text
                ?: geraet.findObject(androidx.test.uiautomator.By.textContains("Page"))?.text))
            foto("seite2")
        } else {
        val dokument = android.graphics.pdf.PdfDocument()
        for (nummer in 1..3) {
            val seite = dokument.startPage(
                android.graphics.pdf.PdfDocument.PageInfo.Builder(595, 842, nummer).create())
            val stift = android.graphics.Paint().apply {
                color = android.graphics.Color.BLACK
                textSize = 16f
                isAntiAlias = true
            }
            var y = 80f
            for (zeile in listOf(
                    "Beispiel Handel GmbH — Seite $nummer",
                    "Musterweg 1, 12345 Musterstadt",
                    "Telefon 0123 456789 · info@beispiel-handel.de",
                    "Kundennummer 4711 · Rechnung 2026-0815",
                    "IBAN DE00 1234 5678 9012 3456 78",
                    "Mit freundlichen Grüßen",
                    "Beispiel Handel GmbH")) {
                seite.canvas.drawText(zeile, 50f, y, stift)
                y += 34f
            }
            dokument.finishPage(seite)
        }
        pdf.outputStream().use { dokument.writeTo(it) }
        dokument.close()
        println("PDF gebaut: ${pdf.absolutePath} (${pdf.length()} Bytes)")
        }
        val absicht = android.content.Intent()
            .setClassName(kontext, "$paket.MarkierActivity")
            .putExtra("datei", pdf.absolutePath)
            // Bei PDFs liest MarkierActivity den Zusatz »pdf« als Uri (so wie MainActivity
            // ihn übergibt); »datei« allein genügt dort nicht.
            .putExtra("pdf", android.net.Uri.fromFile(pdf).toString())
            .addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)
        kontext.startActivity(absicht)

        val fertig = geraet.wait(Until.findObject(By.textContains("Fertig")), 25_000)
            ?: geraet.wait(Until.findObject(By.textContains("Done")), 5_000)
        foto("nach-start")
        assertNotNull("Editor öffnet nicht", fertig)
        Thread.sleep(2500)
        foto("editor-offen")

        // Werkzeug Verwischen wählen
        var werkzeug = geraet.findObject(By.textContains("Verwischen"))
            ?: geraet.findObject(By.textContains("Blur"))
        var versuche = 0
        // Höhe der Werkzeugleiste vom ersten sichtbaren Knopf nehmen — auf dem Handy
        // (Schriftgröße 1,3) ist sie höher als 160 px.
        val ersterKnopf = geraet.findObject(By.textContains("Schwärzen"))
            ?: geraet.findObject(By.textContains("Redact"))
        val leisteY = ersterKnopf?.visibleBounds?.centerY() ?: 120
        while (werkzeug == null && versuche < 5) {
            geraet.swipe(950, leisteY, 120, leisteY, 15)     // Leiste nach links rollen
            geraet.waitForIdle()
            werkzeug = geraet.findObject(By.textContains("Verwischen"))
                ?: geraet.findObject(By.textContains("Blur"))
            versuche++
        }
        assertNotNull("Werkzeug Verwischen nicht gefunden", werkzeug)
        werkzeug.click()
        geraet.waitForIdle()
        Thread.sleep(800)
        foto("werkzeug-gewaehlt")

        // Über Text ziehen (Bereich der ersten Textzeilen)
        // Über den TEXTBLOCK der Seite 2 ziehen (rechte Hälfte, Zeilen „Vorwort …")
        // Über den TEXT des selbst gebauten PDFs ziehen (er steht oben links auf der Seite)
        geraet.swipe(110, 560, 520, 900, 30)
        geraet.waitForIdle()
        Thread.sleep(1500)
        foto("nach-dem-ziehen")

        // Fertig drücken und Ergebnis ansehen
        val knopf = geraet.findObject(By.textContains("Fertig"))
            ?: geraet.findObject(By.textContains("Done"))
        knopf?.click()
        Thread.sleep(6000)
        foto("ergebnis")
    }
}
