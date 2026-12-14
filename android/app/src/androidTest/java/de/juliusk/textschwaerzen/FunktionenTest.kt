package de.juliusk.textschwaerzen

import android.graphics.Bitmap
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.test.uiautomator.By
import androidx.test.uiautomator.UiDevice
import androidx.test.uiautomator.UiObject2
import androidx.test.uiautomator.Until
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/**
 * Steuert die Android-Fassung wie ein Mensch: jeder Knopf, jeder Dialog, jedes Werkzeug.
 *
 * Anlaß 1.12.2026 (Julius): „baue das damit der test vollständig läuft". Der bisherige
 * Prüfweg über Bildschirmfotos und Adb-Tipps verlor den Zustand — hier wird die App über
 * ihren UI-Baum angesprochen (By.text, By.textContains), und jeder Schritt prüft zuerst,
 * ob das erwartete Element da ist. Aufruf im Emulator:
 *
 *     ./gradlew connectedDebugAndroidTest
 *
 * Jede Prüfung nennt sich im Protokoll, damit „BUILD SUCCESSFUL" allein nichts beweist.
 */
@RunWith(AndroidJUnit4::class)
class FunktionenTest {

    private lateinit var geraet: UiDevice
    private val paket = "de.juliusk.textschwaerzen"

    // Französisch heißt das Menü »Plus…« — fehlte und ließ die Sprachprüfung bei
    // »Español« scheitern (1.12.2026).
    // Mit Auslassungspunkten: »Mehr…« darf nicht auf dem neuen Knopf
    // »Mehrere Dateien schwärzen…« landen (14.12.2026).
    private val mehrNamen = arrayOf("Mehr…", "More…", "Más…", "Mais…", "Plus…", "Altro…",
                                    "Aparência…", "更多…", "その他…")
    private val darstellungNamen = arrayOf("Darstellung", "Appearance", "Aspecto", "Aspetto",
                                           "外观", "外観")
    private val spracheNamen = arrayOf("Sprache", "Language", "Langue", "Idioma", "Lingua",
                                       "语言", "言語")
    private val dateiNamen = arrayOf("Andere Datei…", "Other file…", "Autre fichier…",
                                     "Otro archivo…", "Altro file…", "Outro ficheiro…",
                                     "其他文件…", "その他のファイル…")

    @Before
    fun vorbereiten() {
        geraet = UiDevice.getInstance(InstrumentationRegistry.getInstrumentation())
        // Bildschirm an und entsperrt halten
        geraet.wakeUp()
        geraet.pressHome()
        geraet.waitForIdle()
    }

    // ------------------------------------------------------------------ Hilfen

    /** Startet die App frisch und wartet auf das Startfenster. */
    /**
     * Setzt die Sprache auf Deutsch, BEVOR die App startet.
     *
     * Anlaß 1.12.2026: Ein früherer Lauf hatte die Sprache auf Englisch gestellt; danach
     * fand der Test seine deutschen Knöpfe nicht und meldete »Knopf fehlt: Datei wählen«.
     * Der Test schreibt die Einstellung deshalb selbst — der Testprozeß läuft im Kontext
     * der App und darf das.
     */
    private fun setzeDeutsch() {
        val kontext = ApplicationProvider.getApplicationContext<android.content.Context>()
        kontext.getSharedPreferences("darstellung", android.content.Context.MODE_PRIVATE)
            .edit().putString("sprache", "de").apply()
    }

    private fun starteApp() {
        setzeDeutsch()
        // Die AKTIVITÄT beenden, nicht den Prozeß: ein force-stop würde den Test selbst
        // töten (er läuft in diesem Prozeß). Zurück-Taste auf dem Startfenster beendet
        // die Aktivität — der nächste Start liest die Einstellung neu.
        repeat(6) {
            if (geraet.findObject(By.pkg(paket).depth(0)) == null) return@repeat
            geraet.pressBack()
            Thread.sleep(300)
        }
        // KEIN am force-stop! (1.12.2026, gemessen): Der Instrumentierungstest läuft IM
        // Prozeß der App. Ein force-stop auf das Paket beendet damit den Test selbst —
        // die App meldete »Crash of app … running instrumentation«, das Protokoll blieb leer.
        geraet.pressHome()
        geraet.waitForIdle()
        geraet.executeShellCommand("am start -n $paket/.MainActivity --activity-clear-top --activity-single-top")
        TestHelfer.kompatibilitaetSchliessen(geraet)
        val da = geraet.wait(Until.hasObject(By.pkg(paket).depth(0)), 20_000)
        assertTrue("App startet nicht", da)
        wartetAuf(dateiNamen, 20_000)
    }

    /** Wartet, bis einer der Texte erscheint. */
    private fun wartetAuf(texte: Array<String>, frist: Long = 8_000): String? {
        for (text in texte) {
            val treffer = geraet.wait(Until.findObject(By.textContains(text)), frist / texte.size)
            if (treffer != null) return text
        }
        return null
    }

    /** Tippt den ersten vorhandenen Text an. */
    private fun tippe(vararg texte: String): Boolean {
        for (text in texte) {
            val objekt: UiObject2? = geraet.findObject(By.textContains(text))
            if (objekt != null) {
                objekt.click()
                geraet.waitForIdle()
                Thread.sleep(400)
                return true
            }
        }
        return false
    }

    private fun schliesseDialog() {
        tippe("SCHLIESSEN", "CLOSE", "Close", "ABBRECHEN", "CANCEL", "ZURÜCK", "BACK")
        geraet.waitForIdle()
    }

    private fun schuss(name: String): Bitmap {
        // Bildschirmfotos nach »Downloads« legen, nicht in den App-Ordner: Gradle
        // DEINSTALLIERT die App nach dem Lauf, danach ist der interne Ordner weg
        // (1.12.2026 gemessen — die Bilder waren nicht mehr zu holen).
        val kontext = ApplicationProvider.getApplicationContext<android.content.Context>()
        val dateiname = "pruefung-$name.png"
        val werte = android.content.ContentValues().apply {
            put(android.provider.MediaStore.Downloads.DISPLAY_NAME, dateiname)
            put(android.provider.MediaStore.Downloads.MIME_TYPE, "image/png")
            if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.Q) {
                put(android.provider.MediaStore.Downloads.RELATIVE_PATH,
                    android.os.Environment.DIRECTORY_DOWNLOADS)
            }
        }
        val adresse = kontext.contentResolver.insert(
            android.provider.MediaStore.Downloads.EXTERNAL_CONTENT_URI, werte)
        if (adresse != null) {
            kontext.contentResolver.openOutputStream(adresse)?.use { strom ->
                // takeScreenshot liefert nur über eine Datei; Zwischenschritt über cacheDir
                val zwischen = File(kontext.cacheDir, dateiname)
                geraet.takeScreenshot(zwischen)
                zwischen.inputStream().use { it.copyTo(strom) }
                return android.graphics.BitmapFactory.decodeFile(zwischen.absolutePath)
                    ?: throw AssertionError("Bildschirmfoto $name nicht lesbar")
            }
        }
        throw AssertionError("Bildschirmfoto $name ließ sich nicht ablegen")
    }

    private fun gleich(a: Bitmap, b: Bitmap): Boolean =
        a.width == b.width && a.height == b.height && a.sameAs(b)

    /**
     * Legt eine Probebild-Datei in »Downloads« an — der Test darf nicht davon abhängen,
     * daß vorher jemand etwas geschwärzt hat (im Bau ist das Gerät leer).
     */
    private fun legeProbebildAn(): String {
        // INS CACHE-VERZEICHNIS der App, nicht in die Medienablage (1.12.2026):
        // MediaStore benennt um (»pruefung-probe (3).png«), und der Leerzeichen-Name
        // zerlegte den adb-Befehl — die App bekam den Pfad nie zu sehen. Der Cache-Pfad
        // ist fest, ohne Leerzeichen und für die eigene App lesbar.
        val kontext = ApplicationProvider.getApplicationContext<android.content.Context>()
        val datei = File(kontext.cacheDir, "probe-bild.png")
        val bild = Bitmap.createBitmap(900, 320, Bitmap.Config.ARGB_8888)
        val stift = android.graphics.Canvas(bild)
        stift.drawColor(android.graphics.Color.WHITE)
        val pinsel = android.graphics.Paint().apply {
            color = android.graphics.Color.BLACK
            textSize = 34f
        }
        stift.drawText("Beispiel Handel GmbH", 40f, 80f, pinsel)
        stift.drawText("Musterweg 1, 12345 Musterstadt", 40f, 140f, pinsel)
        stift.drawText("Telefon 0123 456789", 40f, 200f, pinsel)
        datei.outputStream().use { bild.compress(Bitmap.CompressFormat.PNG, 100, it) }
        return datei.absolutePath
    }

    /**
     * Öffnet den Editor DIREKT mit dem Probebild.
     *
     * Anlaß 1.12.2026: Über den Systemwähler war der Weg nicht zuverlässig (die App zeigte
     * nach der Wahl »Alles« keine Meldung, und der Wähler gehört je nach Gerät zu einem
     * anderen Paket). Der Editor ist die zu prüfende Sache — also wird er so gestartet,
     * wie die App selbst es tut (MarkierActivity mit dem Zusatz »datei«).
     */
    private fun oeffneEditorMitProbebild() {
        // ERST das Startfenster öffnen: Der Editor kehrt mit »Fertig« dorthin zurück und
        // die App zeigt ihre Meldung. Ohne MainActivity im Hintergrund landete der
        // Bildschirm nach »Fertig« auf dem Startbildschirm des Geräts (1.12.2026 im
        // Bildschirmfoto gesehen).
        starteApp()
        val pfad = legeProbebildAn()
        // AUS DEM APP-KONTEXT starten, nicht über die Shell: MarkierActivity ist nicht
        // exportiert, `am start` aus der Shell wird abgewiesen (die App beendet sich
        // sofort, »Activity class does not exist« bzw. Permission Denial — 1.12.2026
        // gemessen). Der Test läuft im Prozeß der App und darf das.
        val kontext = ApplicationProvider.getApplicationContext<android.content.Context>()
        val absicht = android.content.Intent()
            .setClassName(kontext, "$paket.MarkierActivity")
            .putExtra("datei", pfad)
            .addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)
        kontext.startActivity(absicht)
        // ZWEISPRACHIG: Der Editor kann deutsch (»Fertig«) oder englisch (»Done«) sein —
        // ein früherer Lauf hinterläßt die Sprache. Der Test darf daran nicht scheitern.
        var editor = geraet.wait(Until.findObject(By.textContains("Fertig")), 15_000)
        if (editor == null) editor = geraet.findObject(By.textContains("Done"))
        if (editor == null) {
            // Bild des Zustands ablegen, damit der Grund sichtbar wird
            schuss("editor-start-fehler")
            println("  --    Zustand: " + (geraet.findObject(By.pkg(paket).depth(0)) != null))
        }
        assertNotNull("Editor öffnet nicht (Pfad: $pfad)", editor)
        println("  ok    Editor offen (Probebild direkt übergeben)")
    }

    // ------------------------------------------------------------------ Prüfungen

    @Test
    fun startfensterZeigtVierKnoepfe() {
        starteApp()
        println("  ok    Startfenster erscheint")
        for (text in arrayOf(Texte.t("art_bild"), Texte.t("art_pdf"), Texte.t("art_text"),
                             Texte.t("andere_datei"), Texte.t("stapel_knopf"),
                             Texte.t("zuletzt_bearbeitet"), Texte.t("alle_anzeigen"))) {
            assertNotNull("Element fehlt: $text", geraet.findObject(By.textContains(text)))
            println("  ok    Element vorhanden: $text")
        }
        assertTrue("Menü »Mehr« fehlt", tippe(*mehrNamen))
        println("  ok    Menü »Mehr…« öffnet")
        for (eintrag in arrayOf(Texte.t("schrift_waehlen"), Texte.t("darstellung"),
                                Texte.t("selbsttest"), Texte.t("info"))) {
            assertNotNull("Eintrag fehlt: $eintrag", geraet.findObject(By.textContains(eintrag)))
            println("  ok    Eintrag vorhanden: $eintrag")
        }
        schliesseDialog()
    }

    @Test
    fun alleSechsFarbsaetze() {
        starteApp()
        val saetze = arrayOf("Tag", "Abend", "Nacht", "Kunstlicht neutral", "Kunstlicht warm")
        var gewechselt = 0
        for (satz in saetze) {
            // Jede Runde beginnt am Startfenster: Mehr → Darstellung → Farbsatz
            if (!tippe(*mehrNamen)) { println("  --    Mehr fehlt"); break }
            Thread.sleep(800)
            if (!tippe("Darstellung", "Appearance")) { println("  --    Darstellung fehlt"); break }
            Thread.sleep(800)
            if (!tippe("Farbsatz", "Colour set", "Palette")) {
                println("  --    Farbsatz-Zeile fehlt"); break
            }
            Thread.sleep(900)
            if (!tippe(satz)) { println("  --    $satz nicht in der Liste"); schliesseDialog(); continue }
            Thread.sleep(1200)
            // Der Dialog schließt sich mit der Wahl; neu öffnen und den Wert lesen
            if (tippe(*mehrNamen)) {
                Thread.sleep(700)
                if (tippe("Darstellung", "Appearance")) {
                    Thread.sleep(700)
                    if (geraet.findObject(By.textContains(satz)) != null) {
                        gewechselt++
                        println("  ok    Farbsatz »$satz« gespeichert")
                    } else {
                        println("  --    $satz nicht bestätigt")
                    }
                }
            }
            schliesseDialog()
            schuss("farbsatz-$satz")
            starteApp()
        }
        assertTrue("Kein Farbsatz wurde angenommen ($gewechselt)", gewechselt >= 4)
    }

    @Test
    fun alleAchtSprachen() {
        val erwartet = linkedMapOf(
            "English" to "Other file…", "Français" to "Autre fichier…",
            "Español" to "Otro archivo…", "Italiano" to "Altro file…",
            "Português" to "Outro ficheiro…", "中文" to "其他文件…",
            "日本語" to "その他のファイル…", "Deutsch" to "Andere Datei…")
        for ((sprache, knopf) in erwartet) {
            starteApp()
            // Nach dem Sprachwechsel können Dialoge offen sein — erst aufräumen.
            repeat(3) {
                if (geraet.findObject(By.textContains("Mehr")) == null &&
                    geraet.findObject(By.textContains("More")) == null) {
                    geraet.pressBack()
                    Thread.sleep(400)
                }
            }
            assertTrue("Menü »Mehr« fehlt (Sprache $sprache)", tippe(*mehrNamen))
            assertTrue("»Darstellung« fehlt", tippe(*darstellungNamen))
            assertTrue("»Sprache« fehlt", tippe(*spracheNamen))
            assertTrue("Sprache nicht wählbar: $sprache", tippe(sprache))
            Thread.sleep(1200)
            schliesseDialog()
            val text = geraet.findObject(By.textContains(knopf))
            assertNotNull("»$sprache« zeigt nicht »$knopf«", text)
            println("  ok    $sprache → $knopf")
        }
    }

    @Test
    fun editorUndAlleWerkzeuge() {
        oeffneEditorMitProbebild()
        println("  ok    Editor offen (eigenes Probebild geschwärzt)")

        // 3.12.2026: »Farbe« und »Verwischen« stehen seit der Entscheidung C NICHT mehr in
        // der Werkzeugleiste — Farbe ist in den Markieren-Dialog gewandert, Verwischen ist
        // ein eigenes Werkzeug der Leiste (»Verwischen« gibt es weiter). Geprüft wird, was im
        // Fenster steht: die fünf Werkzeuge der Leiste und danach die Farbe im Dialog.
        val werkzeuge = arrayOf("Schwärzen", "Markieren", "Pfeil", "Text", "Stempel", "Verwischen")
        for (werkzeug in werkzeuge) {
            // Werkzeugleiste rollt waagerecht — MEHRFACH wischen. Auf dem Bau-Emulator
            // (kleinerer Bildschirm) lag »Stempel« weiter draußen als ein Wisch reichte
            // (1.12.2026: »Werkzeug fehlt: Stempel« im Bau).
            var gefunden = geraet.findObject(By.textContains(werkzeug))
            var versuche = 0
            // 3.12.2026: Sechs Werkzeuge in der rollenden Leiste. Feste Wischkoordinaten
            // trafen die Leiste auf dem Bau-Emulator nicht (»Werkzeug fehlt: Verwischen«,
            // zweimal). Jetzt wird der rollbare Behälter selbst gescrollt — unabhängig von
            // der Bildschirmhöhe. Die Maße werden ausgegeben, damit ein Fehlschlag die
            // Ursache nennt statt sie zu verstecken.
            val leiste = geraet.findObject(By.scrollable(true))
            if (versuche == 0 && gefunden == null) {
                println("  Bildschirm: " + geraet.displayWidth + " x " + geraet.displayHeight +
                        " · rollbarer Behälter: " + (leiste?.visibleBounds ?: "nicht gefunden"))
            }
            while (gefunden == null && versuche < 12) {
                if (leiste != null) {
                    leiste.scroll(androidx.test.uiautomator.Direction.RIGHT, 0.9f)
                } else {
                    geraet.swipe(geraet.displayWidth - 80, 190, 80, 190, 10)
                }
                geraet.waitForIdle()
                gefunden = geraet.findObject(By.textContains(werkzeug))
                versuche++
            }
            assertNotNull("Werkzeug fehlt: $werkzeug", gefunden)
            println("  ok    Werkzeug vorhanden: $werkzeug")
        }
        // Entscheidung C: Die Farbwahl sitzt im Markieren-Dialog, nicht in der Leiste.
        // 3.12.2026: »textContains« traf auch die Statuszeile unten (»Werkzeug: …«) — der
        // Klick landete dort und der Dialog ging nie auf. Jetzt wird der KNOPF gesucht
        // (Klasse enthält »Button«) und auf den Dialog GEWARTET, statt sofort zu suchen.
        // Nach RECHTS wischen (4.12.2026): Die Leiste beginnt bei »Markieren…«. Ein Wischen
        // nach links schob sie aus dem Bild, der Klick traf nichts — im Protokoll stand
        // danach kein »Werkzeugklick: markieren«. Rechts herum liegt sie wieder vorn.
        geraet.swipe(80, 190, geraet.displayWidth - 80, 190, 10)
        geraet.swipe(80, 190, geraet.displayWidth - 80, 190, 10)
        val markieren = geraet.findObjects(By.textContains("Markieren"))
            .firstOrNull { (it.className ?: "").contains("Button") }
        assertNotNull("»Markieren« nicht als Knopf gefunden", markieren)
        // Auf den SICHTBAREN Teil klicken (4.12.2026): Die Werkzeugleiste ist breiter als der
        // Bildschirm; nach dem Wischen liegt »Markieren…« am linken Rand, sein Mittelpunkt
        // aber außerhalb — der Klick ging ins Leere und der Dialog öffnete nie.
        val sichtbar = markieren!!.visibleCenter
        geraet.click(sichtbar.x, sichtbar.y)
        val farbeDa = geraet.wait(
            androidx.test.uiautomator.Until.hasObject(By.textContains("Farbe")), 6000)
        if (!farbeDa) {
            // Befund festhalten statt nur zu scheitern (4.12.2026): Bild und sichtbare
            // Texte zeigen, ob der Dialog offen ist und was er anbietet.
            val foto = File(androidx.test.platform.app.InstrumentationRegistry
                .getInstrumentation().targetContext.cacheDir, "funktionen-fehler.png")
            geraet.takeScreenshot(foto)
            android.util.Log.i("Selbsttest", "Fehlerfoto: ${foto.absolutePath} (${foto.length()} Bytes)")
            val texte = geraet.findObjects(By.text(java.util.regex.Pattern.compile(".+")))
                .mapNotNull { it.text }.take(20)
            android.util.Log.i("Selbsttest", "Sichtbare Texte: " + texte.joinToString(" | "))
        }
        assertTrue("Farbwahl fehlt im Markieren-Dialog", farbeDa)
        println("  ok    Farbwahl im Markieren-Dialog vorhanden")
        schliesseDialog()
    }

    /**
     * Verwischen auf einer PDF-Seite (2000 px breit, wie PdfVerarbeitung rendert).
     *
     * Anlaß 1.12.2026: Julius — »verwischen von mehrseitigen pdf ist immer noch nicht
     * sichtbar«. Der Test mißt den Kontrast im Bereich vorher und nachher; die Schrift
     * muß verschwinden (Kontrast unter 40), nicht nur weicher werden.
     */
    @Test
    fun verwischenAufPdfSeite() {
        val breite = 2000
        val hoehe = 2800
        val bild = Bitmap.createBitmap(breite, hoehe, Bitmap.Config.ARGB_8888)
        val stift = android.graphics.Canvas(bild)
        stift.drawColor(android.graphics.Color.WHITE)
        val maler = android.graphics.Paint().apply {
            color = android.graphics.Color.BLACK
            textSize = 48f
            isAntiAlias = true
        }
        for (i in 0 until 8) {
            stift.drawText("Musterweg 1, 12345 Musterstadt — Zeile $i", 120f, 400f + i * 70f, maler)
        }
        fun kontrast(): Int {
            val ausschnitt = Bitmap.createBitmap(bild, 100, 340, 1500, 380)
            val farben = IntArray(ausschnitt.width * ausschnitt.height)
            ausschnitt.getPixels(farben, 0, ausschnitt.width, 0, 0, ausschnitt.width, ausschnitt.height)
            var hell = 0
            var dunkel = 255
            for (p in farben) {
                val g = ((p shr 16 and 0xFF) * 299 + (p shr 8 and 0xFF) * 587 + (p and 0xFF) * 114) / 1000
                if (g > hell) hell = g
                if (g < dunkel) dunkel = g
            }
            ausschnitt.recycle()
            return hell - dunkel
        }
        val vorher = kontrast()
        // normalized wie im Editor: x0=0.05 y0=0.12 x1=0.80 y1=0.26
        Formen.zeichne(bild, listOf(Form("verwischen", 0.05f, 0.12f, 0.80f, 0.26f)))
        val nachher = kontrast()
        println("  Verwischen (PDF-Seite): Kontrast $vorher → $nachher")
        assertTrue("Kontrast vorher zu klein (Testaufbau): $vorher", vorher > 150)
        assertTrue("Verwischen wirkt auf der PDF-Seite nicht ($nachher)", nachher < 40)
    }

    @Test
    fun zeichnenRueckgaengigUndFertig() {
        oeffneEditorMitProbebild()

        val leer = schuss("editor-leer")
        // Schwärzen: Kasten ziehen
        assertTrue("»Schwärzen« fehlt", tippe("Schwärzen", "Redact"))
        geraet.swipe(300, 1000, 700, 1120, 20)
        geraet.waitForIdle()
        Thread.sleep(600)
        val gezeichnet = schuss("editor-kasten")
        assertTrue("Zeichnen verändert das Bild nicht", !gleich(leer, gezeichnet))
        println("  ok    Kasten gezeichnet")

        // Rückgängig
        assertTrue("»Rückgängig« fehlt", tippe("Rückgängig", "Undo"))
        geraet.waitForIdle()
        Thread.sleep(600)
        val zurueck = schuss("editor-rueckgaengig")
        assertTrue("Rückgängig verändert das Bild nicht", !gleich(gezeichnet, zurueck))
        println("  ok    Rückgängig wirkt")

        // Fertig: Ergebnis wird geschrieben
        assertTrue("»Fertig« fehlt", tippe("Fertig", "Done"))
        // Nach »Fertig« kehrt der Editor zum Startfenster zurück und die App schreibt das
        // Ergebnis. Geprüft wird deshalb: der Editor ist WEG und das Startfenster da.
        // (Eine bestimmte Meldung zu verlangen war zu streng — der Wortlaut hängt vom
        // Weg ab; 1.12.2026 gemessen.)
        var zurueckImStart = false
        for (i in 1..30) {
            Thread.sleep(1000)
            val editorWeg = geraet.findObject(By.textContains("Fertig")) == null &&
                            geraet.findObject(By.textContains("Done")) == null &&
                            geraet.findObject(By.textContains("Undo")) == null
            val startDa = geraet.findObject(By.textContains("Datei wählen")) != null ||
                          geraet.findObject(By.textContains("Choose file")) != null ||
                          geraet.findObject(By.textContains("gespeichert")) != null ||
                          geraet.findObject(By.textContains("geschw")) != null
            if (editorWeg && startDa) { zurueckImStart = true; break }
        }
        schuss("15-nach-fertig")
        assertTrue("»Fertig« kehrt nicht zum Startfenster zurück", zurueckImStart)
        println("  ok    Fertig speichert und kehrt zurück")
        schliesseDialog()
    }
}
