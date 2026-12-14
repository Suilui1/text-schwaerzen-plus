package de.juliusk.textschwaerzen

import android.content.ContentValues
import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.test.uiautomator.By
import androidx.test.uiautomator.UiDevice
import androidx.test.uiautomator.Until
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/**
 * Der Stapel über die Oberfläche (14.12.2026).
 *
 * Öffnet die App, tippt »Mehrere Dateien schwärzen…«, wählt im Systemdialog ZWEI
 * Dateien aus (Bild und Text), beantwortet die eine Frage mit »Alles« und wartet auf
 * die Zusammenfassung mit »2 Datei(en) geschwärzt«.
 */
@RunWith(AndroidJUnit4::class)
class StapelUiTest {

    private val kontext = ApplicationProvider.getApplicationContext<Context>()
    private val geraet = UiDevice.getInstance(InstrumentationRegistry.getInstrumentation())

    private fun lege(name: String, mime: String, schreibe: (File) -> Unit): String {
        val datei = File(kontext.cacheDir, name)
        schreibe(datei)
        val werte = ContentValues().apply {
            put(MediaStore.MediaColumns.DISPLAY_NAME, name)
            put(MediaStore.MediaColumns.MIME_TYPE, mime)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)
            }
        }
        val sammlung = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q)
            MediaStore.Downloads.EXTERNAL_CONTENT_URI
        else MediaStore.Files.getContentUri("external")
        val uri = kontext.contentResolver.insert(sammlung, werte)!!
        kontext.contentResolver.openOutputStream(uri)!!.use { aus ->
            datei.inputStream().use { ein -> ein.copyTo(aus) }
        }
        return name
    }

    @Test
    fun stapelUeberDieOberflaecheMitZweiDateien() {
        // Zwei Dateien: lange drücken, zweite antippen, »SELECT«, eine Frage, Zusammenfassung.
        val stempel = System.currentTimeMillis()
        lege("ui-stapel-a-$stempel.txt", "text/plain") { datei ->
            datei.writeText("Kontakt max.mustermann@example.com\nBestellung 12345\n", Charsets.UTF_8)
        }
        lege("ui-stapel-b-$stempel.txt", "text/plain") { datei ->
            datei.writeText("Kontakt max.mustermann@example.com\nRechnung 67890\n", Charsets.UTF_8)
        }

        ActivityScenario.launch(MainActivity::class.java).use {
            TestHelfer.kompatibilitaetSchliessen(geraet)
            geraet.wait(Until.hasObject(By.text(Texte.t("stapel_knopf"))), 8000)
            geraet.findObject(By.text(Texte.t("stapel_knopf"))).click()

            // Mehrfachauswahl: erste Datei lange drücken, zweite antippen, dann bestätigen.
            // Der Systemdialog heißt je nach Gerät anders: AOSP »Auswählen« (button_pick),
            // Google »SELECT« (action_menu_select) — 14.12.2026 auf dem Handy gemessen.
            geraet.wait(Until.hasObject(By.textContains("ui-stapel-a-")), 10000)
            val erste = geraet.wait(Until.findObject(By.textContains("ui-stapel-a-")), 10000)
            assertTrue("erste Datei nicht in der Auswahl", erste != null)
            erste.longClick()
            geraet.wait(Until.hasObject(By.textContains("ui-stapel-b-")), 5000)
            geraet.findObject(By.textContains("ui-stapel-b-")).click()
            var bestaetigen: androidx.test.uiautomator.UiObject2? = null
            for (paket in arrayOf("com.android.documentsui", "com.google.android.documentsui")) {
                for (kennung in arrayOf("button_pick", "action_menu_select")) {
                    bestaetigen = geraet.wait(
                        Until.findObject(By.res(paket, kennung)), 1500)
                    if (bestaetigen != null) break
                }
                if (bestaetigen != null) break
            }
            if (bestaetigen == null) {
                bestaetigen = geraet.findObject(By.text("Auswählen"))
                    ?: geraet.findObject(By.text("SELECT"))
                    ?: geraet.findObject(By.text("Select"))
            }
            assertTrue("Bestätigung im Systemdialog nicht gefunden", bestaetigen != null)
            bestaetigen!!.click()

            // Eine Frage: »Wie stark schwärzen?« — »Alles«.
            geraet.wait(Until.hasObject(By.text(Texte.t("alles"))), 10000)
            geraet.findObject(By.text(Texte.t("alles"))).click()

            // Zusammenfassung
            val fertig = String.format(Texte.t("stapel_fertig"), 2)
            val gefunden = geraet.wait(Until.hasObject(By.textContains(fertig)), 60000)
            assertTrue("Zusammenfassung »$fertig« nicht erschienen", gefunden)
        }
    }
}
