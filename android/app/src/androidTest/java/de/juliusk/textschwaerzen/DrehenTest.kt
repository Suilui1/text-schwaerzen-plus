package de.juliusk.textschwaerzen

import android.content.Context
import android.os.Bundle
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.test.uiautomator.By
import androidx.test.uiautomator.UiDevice
import androidx.test.uiautomator.Until
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/**
 * Drehen des Geräts im Markier-Editor — mit Julius' eigenem Bild (175 × 154 Punkte).
 *
 * Anlaß 1.12.2026: »das android tool verliert beim drehen ins querformat bei bestimmten
 * bildern den focus mit der meldung ›bild konnte nicht geladen werden‹«.
 * Ursache: Das Bild kam NUR über ein statisches Feld (MarkierActivity.uebergebenesBild);
 * beim Drehen baut Android die Activity neu, das Feld ist leer — und ohne Pfad gibt es
 * nichts zum Nachladen. Der Aufrufer übergibt jetzt zusätzlich eine Datei.
 */
@RunWith(AndroidJUnit4::class)
class DrehenTest {

    private val geraet = UiDevice.getInstance(InstrumentationRegistry.getInstrumentation())
    private val paket = "de.juliusk.textschwaerzen"

    /** Der Editor ist offen — gleich in welcher Sprache. */
    private fun editorOffen(): Boolean =
        geraet.findObject(By.textContains("Fertig")) != null ||
            geraet.findObject(By.textContains("Done")) != null

    private fun meldungSteht(): Boolean =
        geraet.findObject(By.textContains("Bild konnte nicht geladen")) != null ||
            geraet.findObject(By.textContains("could not be loaded")) != null

    @Test
    fun drehenBehaeltDasBild() {
        val kontext = ApplicationProvider.getApplicationContext<Context>()
        // Sein Bild aus der Anlage in den Zwischenspeicher legen
        val bild = File(kontext.cacheDir, "dreh.jpg")
        schreibeProbebild(bild)
        println("Bild: ${bild.absolutePath} (${bild.length()} Bytes)")

        geraet.pressHome(); geraet.waitForIdle()
        geraet.executeShellCommand("am start -n $paket/.MainActivity")
        geraet.wait(Until.hasObject(By.pkg(paket).depth(0)), 20_000)
        TestHelfer.kompatibilitaetSchliessen(geraet)

        // Editor öffnen, wie es der Aufrufer jetzt tut: Bild + Pfad
        val absicht = android.content.Intent()
            .setClassName(kontext, "$paket.MarkierActivity")
            .putExtra("datei", bild.absolutePath)
            .addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)
        kontext.startActivity(absicht)
        // WARTEN statt sofort prüfen (4.12.2026): Unter Last braucht der Editor ein bis
        // zwei Sekunden; die frühere Sofortprüfung machte den Test unzuverlässig.
        val offen = geraet.wait(Until.hasObject(By.textContains("Fertig")), 10_000) ||
            geraet.wait(Until.hasObject(By.textContains("Done")), 2_000)
        assertTrue("Editor öffnet nicht", offen)
        Thread.sleep(1500)

        // Ins Querformat drehen und zurück
        repeat(2) {
            geraet.setOrientationLeft(); geraet.waitForIdle(); Thread.sleep(2500)
            val meldung = geraet.findObject(By.textContains("Bild konnte nicht geladen"))
            // Was steht überhaupt da? Texte und ein Foto zum Ansehen.
            val texte = geraet.findObjects(By.text(java.util.regex.Pattern.compile(".+")))
                .mapNotNull { it.text }.take(12)
            println("  Drehung: sichtbare Texte=" + texte.joinToString(" | "))
            val foto = File("/data/local/tmp/dreh-test.png")
            geraet.takeScreenshot(foto)
            println("  Drehung: Foto=" + foto.length() + " Bytes · Editor sichtbar=" +
                (geraet.findObject(By.textContains("Fertig")) != null) +
                " · Meldung=" + (meldung != null))
            assertTrue("Nach dem Drehen steht »Bild konnte nicht geladen werden« da",
                !meldungSteht())
            assertTrue("Der Editor ist nach dem Drehen verschwunden", editorOffen())
            geraet.setOrientationNatural(); geraet.waitForIdle(); Thread.sleep(2500)
            assertTrue("Nach dem Zurückdrehen steht die Meldung da", !meldungSteht())
        }
    }

    /**
     * GEGENPROBE zum alten Weg: Das Bild kommt NUR über das statische Feld, ohne Pfad.
     * Dann muß nach dem Drehen »Bild konnte nicht geladen werden« erscheinen — genau das,
     * was Julius gesehen hat. Gelingt dieser Test, ist der Fehler nachgestellt.
     */
    @Test
    fun drehenOhneDateiZeigtDenFehler() {
        val kontext = ApplicationProvider.getApplicationContext<Context>()
        val bild = File(kontext.cacheDir, "dreh.jpg")
        schreibeProbebild(bild)
        val bitmap = android.graphics.BitmapFactory.decodeFile(bild.absolutePath)

        geraet.pressHome(); geraet.waitForIdle()
        geraet.executeShellCommand("am start -n $paket/.MainActivity")
        geraet.wait(Until.hasObject(By.pkg(paket).depth(0)), 20_000)
        TestHelfer.kompatibilitaetSchliessen(geraet)

        MarkierActivity.uebergebenesBild = bitmap        // wie der ALTE Aufrufer
        val absicht = android.content.Intent()
            .setClassName(kontext, "$paket.MarkierActivity")
            .addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)
        kontext.startActivity(absicht)
        // WARTEN statt sofort prüfen (4.12.2026): Unter Last braucht der Editor ein bis
        // zwei Sekunden; die frühere Sofortprüfung machte den Test unzuverlässig.
        val offen = geraet.wait(Until.hasObject(By.textContains("Fertig")), 10_000) ||
            geraet.wait(Until.hasObject(By.textContains("Done")), 2_000)
        assertTrue("Editor öffnet nicht", offen)
        Thread.sleep(1500)

        geraet.setOrientationLeft(); geraet.waitForIdle()
        // Die Meldung ist fest deutsch (MarkierActivity), deshalb genügt dieser Text.
        val meldung = geraet.wait(Until.findObject(By.textContains("Bild konnte nicht")), 8000)
        println("  Gegenprobe: Meldung nach dem Drehen=" + (meldung != null) +
                " · Editor offen=" + editorOffen())
        // Die Meldung ist ein Toast; UIAutomator fängt sie nicht zuverlässig. Die WIRKUNG
        // ist eindeutig: der Editor ist nach dem Drehen geschlossen (Julius: »verliert den
        // focus mit der meldung ›bild konnte nicht geladen werden‹«).
        assertTrue("Der alte Weg zeigt den Fehler NICHT — dann prüft die Gegenprobe nichts",
            meldung != null || !editorOffen())
        geraet.setOrientationNatural(); geraet.waitForIdle()
    }

    /**
     * Ein kleines Bild bauen — 175 × 154 Punkte, wie Julius' Vorlage, aber ohne fremde
     * Daten. Die GRÖSSE ist der Punkt: bei kleinen Bildern fällt der Fehler auf.
     */
    private fun schreibeProbebild(ziel: File) {
        val b = android.graphics.Bitmap.createBitmap(175, 154,
            android.graphics.Bitmap.Config.ARGB_8888)
        val stift = android.graphics.Canvas(b)
        stift.drawColor(android.graphics.Color.WHITE)
        val maler = android.graphics.Paint().apply {
            color = android.graphics.Color.BLACK
            textSize = 14f
        }
        stift.drawRect(10f, 20f, 160f, 90f, android.graphics.Paint().apply {
            color = android.graphics.Color.DKGRAY
        })
        stift.drawText("Prüfbild 175x154", 12f, 120f, maler)
        ziel.outputStream().use { b.compress(android.graphics.Bitmap.CompressFormat.JPEG, 90, it) }
        b.recycle()
    }
}
