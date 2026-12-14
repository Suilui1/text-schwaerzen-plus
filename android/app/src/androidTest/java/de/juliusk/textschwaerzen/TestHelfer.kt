package de.juliusk.textschwaerzen

import androidx.test.uiautomator.By
import androidx.test.uiautomator.UiDevice

/**
 * Gemeinsame Hilfe für die Gerätetests (14.12.2026).
 *
 * Auf dem Telefon mit Android 16 erscheint beim ersten Start des Testbaus die
 * Kompatibilitätswarnung („Android-App-Kompatibilität" — debugfähige App, 16-KB-Seiten).
 * Sie legt sich über das Startfenster und ließ die Tests „App startet nicht" melden.
 * Hier wird sie einmal geschlossen; danach läuft der Test weiter.
 */
object TestHelfer {

    fun kompatibilitaetSchliessen(geraet: UiDevice) {
        Thread.sleep(700)
        val titel = geraet.findObject(By.textContains("Kompatibilität"))
            ?: geraet.findObject(By.textContains("Compatibility"))
        if (titel == null) return
        val knopf = geraet.findObject(By.textContains("Nicht mehr anzeigen"))
            ?: geraet.findObject(By.textContains("Don't show again"))
            ?: geraet.findObject(By.text("OK"))
        knopf?.click()
        geraet.waitForIdle()
        Thread.sleep(500)
    }
}
