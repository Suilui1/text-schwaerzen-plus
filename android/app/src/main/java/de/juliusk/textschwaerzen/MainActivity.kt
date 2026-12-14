package de.juliusk.textschwaerzen

import android.content.ContentValues
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.BitmapFactory
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.provider.MediaStore
import android.widget.Button
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import android.app.AlertDialog
import android.content.Intent
import androidx.activity.result.contract.ActivityResultContracts
import java.io.File
import java.io.FileOutputStream
import java.util.concurrent.Executors

/**
 * Die Oberfläche: Bild wählen, Modus wählen, schwärzen, speichern.
 *
 * Absichtlich ohne Gradle-Compose: wenige Abhängigkeiten, kleineres Paket, und das
 * Programm soll auch auf alten Geräten laufen (minSdk 24).
 */
/** Derselbe Spendenlink wie im JamMan-Werkzeug (dort SPENDEN_LINK). */
private const val SPENDEN_LINK = "https://www.paypal.com/donate/" +
    "?hosted_button_id=PEJEFMSKUPA8C&currency_code=EUR"

class MainActivity : AppCompatActivity() {

    private lateinit var bildAnzeige: ImageView
    private lateinit var bericht: TextView
    private lateinit var bildWaehlen: Button
    private lateinit var zuletztListe: LinearLayout
    private lateinit var speichern: Button

    private val threads = Executors.newSingleThreadExecutor()
    private val erkennung by lazy { Erkennung(applicationContext) }

    private var original: Bitmap? = null
    private var quelName: String = "bild"
    private var quelleName: String = "dokument"
    private var letzteDatei: android.net.Uri? = null
    private var letzterTyp: String = "image/png"
    private var fertig: Bitmap? = null
    private var modus = "gezielt"
    /// Angekreuzte Wörter für den Modus „worte" (Julius, 27.11.2026).
    private var gewaehlteWoerter: Set<String> = emptySet()
    /// Wortliste je PDF-Seite (14.12.2026, Punkt 4): Schlüssel ist die Seitenzahl ab 1.
    private var gewaehlteWoerterJeSeite: Map<Int, Set<String>> = emptyMap()
    @Volatile private var abbrechenGewuenscht = false
    private val verlauf by lazy { getSharedPreferences("verlauf", MODE_PRIVATE) }

    /** Prüft, ob eine gemerkte Datei noch da ist (im Dateimanager gelöschte fallen raus). */
    private fun existiert(uri: android.net.Uri): Boolean {
        return try {
            contentResolver.openAssetFileDescriptor(uri, "r")?.use { true } ?: false
        } catch (fehler: Throwable) {
            false
        }
    }

    /** Liest den Verlauf und wirft Einträge weg, deren Datei nicht mehr existiert. */
    private fun verlaufSaeubern(): List<String> {
        val roh = verlaufLesen()
        val gut = roh.filter { eintrag ->
            val uri = eintrag.split("|").getOrNull(1)?.let { android.net.Uri.parse(it) }
            uri != null && existiert(uri)
        }
        // Auch DOPPELTE Namen entfernen: alte Einträge aus früheren Fassungen liegen
        // sonst weiter in der Liste (Julius' Bildschirmfoto zeigte eine Datei siebenmal).
        val gesehen = mutableSetOf<String>()
        val eindeutig = gut.filter { eintrag ->
            val teile = eintrag.split("|")
            val schluessel = (teile.getOrNull(0) ?: "") + "|" + (teile.getOrNull(2) ?: "")
            gesehen.add(schluessel)
        }
        if (eindeutig.size != roh.size) verlaufSchreiben(eindeutig)
        return eindeutig
    }

    /** Nimmt einen Eintrag aus der Liste, ohne die Datei zu löschen. */
    private fun ausListeEntfernen(eintrag: String) {
        val liste = verlaufLesen()
        liste.removeAll { it == eintrag }
        verlaufSchreiben(liste)
        Toast.makeText(this, Texte.t("aus_liste_entfernt"), Toast.LENGTH_SHORT).show()
    }

    /** Merkt sich die zuletzt geöffneten Dateien (höchstens acht). */
    /**
     * Verlauf als geordnete Liste (JSON): neueste zuerst.
     *
     * Vorher lag er als Set vor — ein Set hat keine Reihenfolge, deshalb war die Liste
     * „Letzte Dateien" nicht chronologisch (Julius, 25.11.2026).
     */
    private fun verlaufLesen(): MutableList<String> {
        val roh = verlauf.getString("verlauf_json", "")
        if (roh.isNullOrBlank()) {
            // einmalige Übernahme des alten Sets, falls vorhanden
            val alt = (verlauf.getStringSet("dateien", emptySet()) ?: emptySet()).toList()
            if (alt.isNotEmpty()) {
                verlaufSchreiben(alt)
                verlauf.edit().remove("dateien").apply()
            }
            return alt.toMutableList()
        }
        return try {
            val reihe = org.json.JSONArray(roh)
            MutableList(reihe.length()) { reihe.getString(it) }
        } catch (fehler: Throwable) {
            mutableListOf()
        }
    }

    private fun verlaufSchreiben(eintraege: List<String>) {
        val reihe = org.json.JSONArray()
        eintraege.take(12).forEach { reihe.put(it) }
        verlauf.edit().putString("verlauf_json", reihe.toString()).apply()
    }

    private fun merken(uri: android.net.Uri, name: String, typ: String) {
        try {
            contentResolver.takePersistableUriPermission(
                uri, Intent.FLAG_GRANT_READ_URI_PERMISSION)
        } catch (_: Exception) {
        }
        val liste = verlaufLesen()
        // Doppelte Einträge vermeiden: jedes Speichern erzeugt eine NEUE URI, auch wenn
        // der Name gleich bleibt. Deshalb zusätzlich nach Name und Art entdoppeln
        // (Julius' Bildschirmfoto zeigte denselben Namen siebenmal, 25.11.2026).
        liste.removeAll { eintrag ->
            val teile = eintrag.split("|")
            teile.getOrNull(1) == uri.toString() ||
                (teile.getOrNull(2) == name && teile.getOrNull(0) == typ)
        }
        // neueste vorn: Zeitstempel, Typ, URI, Name
        liste.add(0, typ + "|" + uri + "|" + name + "|" + System.currentTimeMillis())
        verlaufSchreiben(liste)
    }

    /** Zeigt die zuletzt geöffneten Bilder und Dokumente. */
    private fun letzteZeigen() {
        // Der Verlauf liegt geordnet vor (neueste zuerst) — alphabetisches Sortieren
        // machte die Liste unchronologisch (Julius, 25.11.2026).
        val eintraege = verlaufSaeubern()
        if (eintraege.isEmpty()) {
            Toast.makeText(this, Texte.t("keine_letzte"), Toast.LENGTH_SHORT).show()
            return
        }
        // Nur der Dateiname: der Vorsatz („fertig", „PDF") sah unschön aus
        // (Julius, 25.11.2026). Die Art steckt ohnehin in der Endung.
        val namen = eintraege.map { teil ->
            teil.split("|").getOrElse(2) { "?" }
        }.toTypedArray()
        PalettenDialog(this)
            .setTitle(Texte.t("letzte_dateien"))
            .setItems(namen) { _, welcher ->
                val eintrag = eintraege[welcher]
                val stuecke = eintrag.split("|")
                val uri = android.net.Uri.parse(stuecke[1])
                val name = stuecke.getOrElse(2) { Texte.t("datei") }
                val istErgebnis = stuecke[0].endsWith("-aus")
                val auswahl = if (istErgebnis) {
                    arrayOf(Texte.t("oeffnen"), Texte.t("im_ordner"), Texte.t("aus_liste"), Texte.t("loeschen"))
                } else {
                    arrayOf(Texte.t("oeffnen"), Texte.t("im_ordner"), Texte.t("aus_liste"))
                }
                PalettenDialog(this)
                    .setTitle(name)
                    .setItems(auswahl) { _, was ->
                        when {
                            was == 0 -> oeffneOderVerarbeite(stuecke[0], uri)
                            was == 1 -> ordnerZeigen(uri)
                            was == 2 -> ausListeEntfernen(eintrag)
                            // was == 3 ist „Löschen" — hier stand versehentlich noch einmal
                            // was == 1, der Zweig war tot und Löschen lief nur über else
                            // (gefunden von CodeQL am 29.11.2026).
                            else -> loescheErgebnis(uri, name)
                        }
                    }
                    .setNegativeButton(Texte.t("abbrechen"), null)
                    .show()
            }
            .setNeutralButton(Texte.t("liste_leeren")) { _, _ -> listeLeeren() }
            .setNegativeButton(Texte.t("schliessen"), null)
            .show()
    }

    /** Leert den ganzen Verlauf - die Dateien selbst bleiben erhalten. */
    private fun listeLeeren() {
        PalettenDialog(this)
            .setTitle(Texte.t("liste_leeren_frage"))
            .setMessage(Texte.t("liste_leeren_text") + "\n" +
                        Texte.t("dateien_bleiben"))
            .setPositiveButton(Texte.t("leeren")) { _, _ ->
                verlaufSchreiben(emptyList())
                Toast.makeText(this, Texte.t("liste_geleert"), Toast.LENGTH_SHORT).show()
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    /** Öffnet Ergebnisse in einer anderen App, Quellen wieder im Programm. */
    private fun oeffneOderVerarbeite(art: String, uri: android.net.Uri) {
        when (art) {
            "pdf" -> pdfGewaehlt(uri)
            "text" -> textGewaehlt(uri)
            "bild" -> ladeBild(uri)
            // ERGEBNISSE IM PROGRAMM (30.11.2026): Julius — »öffnen von bearbeitetem pdf
            // öffnet nicht in der app«. Vorher ging jedes Ergebnis an eine fremde App.
            // Jetzt öffnet der Markier-Editor (Bild/PDF) bzw. der Textdatei-Weg.
            "pdf-aus" -> oeffneImEditor(uri, "pdf")
            "text-aus" -> textGewaehlt(uri)
            else -> oeffneImEditor(uri, "bild")
        }
    }

    /** Öffnet eine bearbeitete Datei im eigenen Markier-Editor. */
    private fun oeffneImEditor(uri: android.net.Uri, art: String) {
        try {
            val absicht = Intent(this, MarkierActivity::class.java)
            if (art == "pdf") {
                absicht.putExtra("pdf", uri.toString())
                absicht.putExtra("name", nameDerDatei(uri))
            } else {
                // Bild aus dem Ergebnis in den Zwischenspeicher legen (der Editor erwartet
                // einen Pfad); das hält den Weg einfach und prüfbar.
                val zwischen = java.io.File(cacheDir, "ergebnis-editor.png")
                contentResolver.openInputStream(uri)?.use { quelle ->
                    zwischen.outputStream().use { ziel -> quelle.copyTo(ziel) }
                }
                absicht.putExtra("datei", zwischen.absolutePath)
                absicht.putExtra("name", nameDerDatei(uri))
            }
            // LESEERLAUBNIS mitgeben (30.11.2026): Julius — »ergebnisse öffnen kommt
            // programmauswahl«. Ohne diese Kennzeichnung darf die andere Activity die
            // Inhalts-Adresse nicht lesen; der Editor scheiterte und der Rückfall griff.
            absicht.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            startActivity(absicht)
        } catch (fehler: Throwable) {
            // LOGGEN, nicht nur melden (1.12.2026): Im Emulator war zu sehen, daß die
            // Programmauswahl kam — aber nicht, warum. Mit Log läßt es sich ablesen
            // (adb logcat -s Textschwaerzen).
            android.util.Log.e("Textschwaerzen", "Öffnen im Programm gescheitert: " + art, fehler)
            android.widget.Toast.makeText(this,
                "Im Programm öffnen ging nicht: " + fehler.javaClass.simpleName,
                android.widget.Toast.LENGTH_LONG).show()
            oeffneExtern(uri, if (art == "pdf") "application/pdf" else "image/png")
        }
    }

    private var fortschrittDialog: AlertDialog? = null
    private var fortschrittBalken: android.widget.ProgressBar? = null
    private var fortschrittText: android.widget.TextView? = null

    private val speichernBild = registerForActivityResult(
        ActivityResultContracts.CreateDocument("image/png")
    ) { ziel -> if (ziel != null) kopiereLetzteNach(ziel) }

    private val speichernPdf = registerForActivityResult(
        ActivityResultContracts.CreateDocument("application/pdf")
    ) { ziel -> if (ziel != null) kopiereLetzteNach(ziel) }

    private val speichernText = registerForActivityResult(
        ActivityResultContracts.CreateDocument("text/plain")
    ) { ziel -> if (ziel != null) kopiereLetzteNach(ziel) }

    private val bereichAuswahl = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { ergebnis ->
        if (ergebnis.resultCode != RESULT_OK) {
            bildWaehlen.isEnabled = true
            return@registerForActivityResult
        }
        val d = ergebnis.data ?: return@registerForActivityResult
        // PDF aus dem Editor: Formen JE SEITE (27.11.2026).
        val jeSeite = d.getStringExtra("seiten")
        if (jeSeite != null) {
            val pdfUri = d.getStringExtra("pdf")?.let { android.net.Uri.parse(it) } ?: pdfMitRahmen
            pdfMitRahmen = null
            val seitenFormen = Formen.jeSeiteVonJson(jeSeite)
            if (pdfUri != null && seitenFormen.isNotEmpty()) {
                pdfMitFormenJeSeite(pdfUri, seitenFormen)
            } else {
                bildWaehlen.isEnabled = true
            }
            return@registerForActivityResult
        }
        // Der Markier-Editor liefert eine Liste von Formen (Whiteout-Werkzeuge).
        val formen = Formen.vonJson(d.getStringExtra("formen"))
        val pdf = pdfMitRahmen
        if (pdf != null) {
            // WICHTIG: kam der Aufruf aus dem PDF-Weg, gehören die Formen auf das PDF —
            // nicht auf ein einzelnes Bild. Vorher ging das Ergebnis verloren
            // (Julius, 25.11.2026: „das bearbeitete pdf wird auch nicht gespeichert").
            pdfMitRahmen = null
            if (formen.isNotEmpty()) {
                pdfMitFormen(pdf, formen)
            } else {
                bereichSchwaerzen(d.getFloatExtra("x0", 0f), d.getFloatExtra("y0", 0f),
                                  d.getFloatExtra("x1", 0f), d.getFloatExtra("y1", 0f))
            }
            return@registerForActivityResult
        }
        if (formen.isNotEmpty()) {
            formenAnwenden(formen)
        } else {
            bereichSchwaerzen(d.getFloatExtra("x0", 0f), d.getFloatExtra("y0", 0f),
                              d.getFloatExtra("x1", 0f), d.getFloatExtra("y1", 0f))
        }
    }

    private val textAuswahl = registerForActivityResult(
        ActivityResultContracts.OpenDocument()
    ) { uri -> if (uri != null) dateiOeffnen(uri) }

    /** Ein Weg für alles: Bild, PDF und Text werden am Inhalt erkannt. */
    private fun dateiOeffnen(uri: android.net.Uri) {
        // nameDerDatei() schneidet die Endung ab — für die Erkennung braucht es den
        // vollen Namen, sonst wurde jede .txt als Bild geöffnet
        // („kann Bild nicht öffnen", Julius am 25.11.2026).
        val voll = vollerName(uri).lowercase()
        val endung = voll.substringAfterLast('.', "")
        val typ = try {
            (contentResolver.getType(uri) ?: "").lowercase()
        } catch (fehler: Exception) {
            ""
        }
        when {
            istPdf(uri) -> pdfGewaehlt(uri)
            typ.startsWith("text/") || endung in setOf("txt", "csv", "log", "md") ->
                textGewaehlt(uri)
            else -> ladeBild(uri)
        }
    }

    private val stapelAuswahl = registerForActivityResult(
        ActivityResultContracts.OpenMultipleDocuments()
    ) { uris -> if (uris.isNotEmpty()) stapelGewaehlt(uris) }

    /** Fragt EINMAL nach der Stärke und arbeitet dann alle Dateien ab (14.12.2026). */
    private fun stapelGewaehlt(uris: List<android.net.Uri>) {
        PalettenDialog(this)
            .setTitle(Texte.t("wie_stark"))
            .setItems(arrayOf(Texte.t("gezielt"), Texte.t("alles"))) { _, welcher ->
                stapelVerarbeiten(uris, if (welcher == 0) "gezielt" else "alles")
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    /** Verarbeitet die gewählten Dateien nacheinander, ohne weitere Rückfragen. */
    private fun stapelVerarbeiten(uris: List<android.net.Uri>, stapelModus: String) {
        bildWaehlen.isEnabled = false
        threads.execute {
            val ergebnis = Stapel.verarbeite(this, uris, erkennung, stapelModus) { stelle, gesamt, name ->
                runOnUiThread {
                    bericht.text = String.format(Texte.t("stapel_fortschritt"),
                                                 stelle, gesamt, name)
                }
            }
            for (eintrag in ergebnis.dateien) {
                merken(eintrag.uri, eintrag.verlaufName, eintrag.art)
            }
            runOnUiThread {
                if (isFinishing || isDestroyed) return@runOnUiThread
                bildWaehlen.isEnabled = true
                val text = StringBuilder(
                    String.format(Texte.t("stapel_fertig"), ergebnis.erfolgreich))
                if (ergebnis.fehler.isNotEmpty()) {
                    text.append("\n\n").append(
                        String.format(Texte.t("stapel_fehler"), ergebnis.fehler.size))
                    ergebnis.fehler.take(5).forEach { text.append("\n").append(it) }
                }
                bericht.text = text.toString()
                abschlussDialog(Texte.t("stapel_titel"), text.toString())
            }
        }
    }

    /** Anzeigename MIT Endung. */
    private fun vollerName(uri: android.net.Uri): String {
        var name = "datei"
        try {
            contentResolver.query(uri, null, null, null, null)?.use { zeiger ->
                val spalte = zeiger.getColumnIndex(android.provider.OpenableColumns.DISPLAY_NAME)
                if (spalte >= 0 && zeiger.moveToFirst()) {
                    name = zeiger.getString(spalte) ?: name
                }
            }
        } catch (fehler: Exception) {
        }
        return name
    }

    private val pdfAuswahl = registerForActivityResult(
        ActivityResultContracts.OpenDocument()
    ) { uri -> if (uri != null) pdfGewaehlt(uri) }

    /** Fragt nach der Stufe und schwärzt eine Textdatei. */
    private fun textGewaehlt(uri: android.net.Uri) {
        val name = nameDerDatei(uri)
        merken(uri, name, "text")
        PalettenDialog(this)
            .setTitle(Texte.t("text_wie_stark"))
            .setItems(arrayOf(Texte.t("gezielt"), Texte.t("alles"), Texte.t("zeilen_auswaehlen"))) { _, welcher ->
                if (welcher == 2) {
                    zeilenAuswaehlen(uri, name)
                    return@setItems
                }
                val modusName = if (welcher == 0) "gezielt" else "alles"
                threads.execute {
                    val ergebnis = TextVerarbeitung.verarbeite(this, uri, modusName, name)
                    runOnUiThread {
                        if (ergebnis.fehler.isNotEmpty()) {
                            PalettenDialog(this).setTitle(Texte.t("fehler"))
                                .setMessage(ergebnis.fehler)
                                .setPositiveButton("OK", null).show()
                            return@runOnUiThread
                        }
                        letzteDatei = ergebnis.datei
                        letzterTyp = "text/plain"
                        merken(ergebnis.datei ?: uri, name + "-bearbeitet", "text-aus")
                        val teile = if (ergebnis.zaehler.isEmpty()) Texte.t("ergebnis_nichts")
                        else ergebnis.zaehler.entries.joinToString(", ") {
                            Regeln.bezeichnung(it.key) + " " + it.value
                        }
                        val text = String.format(Texte.t("ergebnis_text_fertig"),
                            ergebnis.zeilen, ergebnis.geschwaerzt, teile) +
                            // LESBAR statt content://… (1.12.2026, Julius: «Gespeichert:
                            // content://media/external/downloads/1000000041»). Die rohe
                            // Inhaltsadresse sagt niemandem etwas — jetzt der Dateiname.
                            (ergebnis.datei?.let {
                                "\n\n" + Texte.t("gespeichert") + ": Downloads/" +
                                    vollerName(it)
                            } ?: "")
                        bericht.text = text
                        abschlussDialog(Texte.t("ergebnis_text"), text)
                    }
                }
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    /** Zeilen ankreuzen — das Gegenstück zum Rahmen bei Bild und PDF. */
    private fun zeilenAuswaehlen(uri: android.net.Uri, name: String) {
        val alle = TextVerarbeitung.zeilen(this, uri)
        if (alle.isEmpty()) {
            PalettenDialog(this).setTitle(Texte.t("fehler"))
                .setMessage(Texte.t("datei_nicht_lesbar")).setPositiveButton("OK", null).show()
            return
        }
        val angezeigt = alle.mapIndexed { nummer, zeile ->
            (nummer + 1).toString() + ":  " + zeile.take(70)
        }.toTypedArray()
        val gewaehlt = mutableSetOf<Int>()
        PalettenDialog(this)
            .setTitle(Texte.t("zeilen_ankreuzen"))
            .setMultiChoiceItems(angezeigt, null) { _, welche, istAn -> 
                if (istAn) gewaehlt.add(welche) else gewaehlt.remove(welche)
            }
            .setPositiveButton(Texte.t("schwaerzen")) { _, _ ->
                threads.execute {
                    val ergebnis = TextVerarbeitung.verarbeiteAuswahl(this, uri, gewaehlt, name)
                    runOnUiThread {
                        if (ergebnis.fehler.isNotEmpty()) {
                            PalettenDialog(this).setTitle(Texte.t("fehler"))
                                .setMessage(ergebnis.fehler).setPositiveButton("OK", null).show()
                            return@runOnUiThread
                        }
                        letzteDatei = ergebnis.datei
                        letzterTyp = "text/plain"
                        merken(ergebnis.datei ?: uri, name + "-bearbeitet", "text-aus")
                        val text = String.format(Texte.t("ergebnis_zeilen"),
                            ergebnis.geschwaerzt)
                        bericht.text = text
                        abschlussDialog(Texte.t("ergebnis_text"), text)
                    }
                }
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    /** Fragt nach der Stufe und startet die Verarbeitung (auch aus dem Verlauf). */
    private fun pdfGewaehlt(uri: android.net.Uri) {
        // Nicht jede Quelle meldet ihre PDFs als "application/pdf" (manche als
        // application/octet-stream). Deshalb zeigen wir alle Dateien an und prüfen den
        // Inhalt selbst — am 24.11.2026 waren im Auswahlfenster keine PDFs zu sehen.
        if (!istPdf(uri)) {
            bericht.text = Texte.t("kein_pdf")
            return
        }
        gewaehlteWoerterJeSeite = emptyMap()
        merken(uri, nameDerDatei(uri), "pdf")
        PalettenDialog(this)
            .setTitle(Texte.t("wie_stark"))
            .setItems(arrayOf(Texte.t("gezielt"), Texte.t("alles"), Texte.t("bereich_ziehen"),
                              Texte.t("woerter_ankreuzen"))) { _, welcher ->
                if (welcher == 2) {
                    pdfRahmenZiehen(uri)
                    return@setItems
                }
                if (welcher == 3) {
                    pdfWoerterAnkreuzen(uri)
                    return@setItems
                }
                modus = if (welcher == 0) "gezielt" else "alles"
                startePdf(uri)
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    /** Wortliste je PDF-Seite (14.12.2026, Punkt 4): die Auswahl gilt nur für ihre Seite. */
    private fun pdfWoerterAnkreuzen(uri: android.net.Uri) {
        WortlistePdf.zeige(this, uri, erkennung) { jeSeite ->
            gewaehlteWoerterJeSeite = jeSeite
            modus = "worte"
            startePdf(uri)
        }
    }

    /** Prüft die Erkennung am mitgelieferten Testbild und meldet die Zahlen. */
    private fun selbsttestLaufen() {
        bericht.text = Texte.t("selbsttest_laeuft")
        threads.execute {
            val meldung = try {
                val strom = assets.open("vorlage/test.png")
                val bild = android.graphics.BitmapFactory.decodeStream(strom)
                strom.close()
                val woerter = erkennung.woerter(bild)
                val ergebnis = schwaerzen(bild, erkennung, "gezielt")
                // Seit 29.11.2026 auch eine MESSUNG der Schwärzung: vorher prüfte der
                // Selbsttest nur, ob die App läuft. Julius fand den Fehler, daß die
                // Schwärzung Lücken ließ — kein Test hatte je das Ergebnis gemessen.
                val gemessen = Schwaeerzung.messen(bild, ergebnis.bild, woerter)
                String.format(Texte.t("st_testbild"), bild.width, bild.height) +
                    "\n" + String.format(Texte.t("st_zustand"), erkennung.zustand) +
                    "\n" + String.format(Texte.t("st_woerter"), woerter.size) +
                    "\n" + String.format(Texte.t("st_treffer"),
                        ergebnis.zaehler.entries.joinToString(", ") {
                            Regeln.bezeichnung(it.key) + " " + it.value
                        }) +
                    "\n\n" + gemessen + "\n" + Schwaeerzung.verwischenMessen(erkennung)
            } catch (fehler: Throwable) {
                String.format(Texte.t("st_fehler"), fehler.javaClass.simpleName, fehler.message)
            }
            runOnUiThread {
                bericht.text = meldung
                PalettenDialog(this)
                    .setTitle(Texte.t("selbsttest"))
                    .setMessage(meldung)
                    .setPositiveButton("OK", null)
                    .show()
            }
        }
    }

    private fun rahmenZiehen() {
        // Auf dem aktuellen Stand arbeiten: was die Regeln schon geschwaerzt haben, bleibt
        // geschwaerzt. Sonst muesste man die Datei zweimal oeffnen (Julius' Frage, 24.11.2026).
        val bild = fertig ?: original ?: return
        // Das Schreiben der PNG-Datei dauerte bei grossen Bildern mehrere Sekunden und
        // blockierte die Oberflaeche ("reagiert nicht", 24.11.2026) — deshalb im Hintergrund.
        bildWaehlen.isEnabled = false
        bericht.text = Texte.t("bereich_vorbereiten")
        threads.execute {
            try {
                // Verkleinern und direkt übergeben: kein Dekodieren in der Activity,
                // dadurch erscheint das Bild sofort (vorher zwei leere Fenster).
                // Höchstens 1200 Pixel: bei 12-Megapixel-Fotos reichte der Speicher sonst
                // nicht, und der Absturz war ein Error (kein Exception) — die App schloß
                // sich ohne Meldung (Julius, 25.11.2026).
                val groesste = maxOf(bild.width, bild.height)
                val anteil = if (groesste > 1200) 1200.0 / groesste else 1.0
                val breite = (bild.width * anteil).toInt().coerceAtLeast(1)
                val hoehe = (bild.height * anteil).toInt().coerceAtLeast(1)
                val klein = if (anteil >= 1.0) bild
                            else Bitmap.createScaledBitmap(bild, breite, hoehe, true)
                MarkierActivity.uebergebenesBild = klein
                // ZUSÄTZLICH ALS DATEI (1.12.2026): Julius — »beim drehen ins querformat
                // verliert das bild den focus mit ›bild konnte nicht geladen werden‹«.
                // Ursache: Das Bild wurde NUR über das statische Feld übergeben; beim
                // Drehen baut Android die Activity neu, das Feld ist dann leer und es gibt
                // keinen Pfad zum Nachladen. Mit der Kopie im Zwischenspeicher lädt der
                // Editor nach dem Drehen (und nach einem Prozeßende) aus der Datei.
                val zwischen = java.io.File(cacheDir, "editor-quelle.png")
                try {
                    zwischen.outputStream().use { ziel ->
                        klein.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, ziel)
                    }
                } catch (fehler: Exception) {
                    android.util.Log.e("Textschwaerzen",
                        "Editor-Quelle nicht schreibbar", fehler)
                }
                runOnUiThread {
                    bildWaehlen.isEnabled = true
                    bericht.text = ""
                    val absicht = Intent(this, MarkierActivity::class.java)
                    absicht.putExtra("datei", zwischen.absolutePath)
                    bereichAuswahl.launch(absicht)
                }
            } catch (fehler: Exception) {
                runOnUiThread {
                    bildWaehlen.isEnabled = true
                    PalettenDialog(this).setTitle(Texte.t("fehler"))
                        .setMessage(fehler.message).setPositiveButton("OK", null).show()
                }
            }
        }
    }

    /** Wendet die im Markier-Editor gezeichneten Formen auf das Bild an. */
    private fun formenAnwenden(formen: List<Form>) {
        val bild = fertig ?: original ?: return
        val kopie = bild.copy(Bitmap.Config.ARGB_8888, true)
        Formen.zeichne(kopie, formen)
        fertig = kopie
        bildAnzeige.setImageBitmap(kopie)
        bildWaehlen.isEnabled = true
        bericht.text = String.format(Texte.t("ergebnis_formen"), formen.size) +
                       ".\n\n" + Texte.t("vorschau_hinweis")
        speichereUndZeige(kopie, String.format(Texte.t("ergebnis_formen"), formen.size))
    }

    /** Wendet die Formen des Editors auf jede PDF-Seite an. */
    private fun pdfMitFormen(pdf: android.net.Uri, formen: List<Form>) {
            bericht.text = Texte.t("pdf_verarbeitet")
            bildWaehlen.isEnabled = false
            threads.execute {
                runOnUiThread { fortschrittZeigen(0) }
                val ergebnis = PdfVerarbeitung.verarbeiteFormen(
                    this, pdf, erkennung, nameDerDatei(pdf), formen,
                    stand = { seite, gesamt ->
                        runOnUiThread {
                            fortschrittBalken?.max = gesamt
                            fortschrittBalken?.progress = seite
                            fortschrittText?.text = String.format(Texte.t("seite_von"), seite, gesamt)
                        }
                    },
                    abgebrochen = { abbrechenGewuenscht }
                )
                runOnUiThread { fortschrittSchliessen() }
                if (abbrechenGewuenscht) {
                    runOnUiThread {
                        bildWaehlen.isEnabled = true
                        bericht.text = Texte.t("abgebrochen_punkt")
                        Toast.makeText(this, Texte.t("abgebrochen"),
                                       Toast.LENGTH_LONG).show()
                    }
                    return@execute
                }
                runOnUiThread {
                    bildWaehlen.isEnabled = true
                    letzteDatei = ergebnis.datei
                    letzterTyp = "application/pdf"
                    if (ergebnis.datei != null) {
                        merken(ergebnis.datei, nameDerDatei(pdf) + "-bearbeitet", "pdf-aus")
                        // Vorschau aus dem ERGEBNIS — sonst zeigt sie das Bild der vorigen
                        // Bearbeitung, und ein Tippen öffnet etwas anderes (27.11.2026).
                        val vorschau = PdfVerarbeitung.vorschau(this, ergebnis.datei)
                        if (vorschau != null) bildAnzeige.setImageBitmap(vorschau)
                        else bildAnzeige.setImageDrawable(null)
                    }
                    val meldung = if (ergebnis.fehler.isNotEmpty())
                        Texte.t("fehler") + ": " + ergebnis.fehler
                    else String.format(Texte.t("ergebnis_seiten"), ergebnis.seiten)
                    bericht.text = meldung
                    abschlussDialog(Texte.t("ergebnis_pdf"), meldung)
                }
            }
    }

    /** Formen je Seite auf ein PDF anwenden — jede Seite bekommt IHRE Marken. */
    private fun pdfMitFormenJeSeite(pdf: android.net.Uri, jeSeite: Map<Int, List<Form>>) {
        bericht.text = Texte.t("pdf_verarbeitet")
        bildWaehlen.isEnabled = false
        threads.execute {
            runOnUiThread { fortschrittZeigen(0) }
            val ergebnis = PdfVerarbeitung.verarbeiteFormenJeSeite(
                this, pdf, nameDerDatei(pdf), jeSeite,
                stand = { seite, gesamt ->
                    runOnUiThread {
                        fortschrittBalken?.max = gesamt
                        fortschrittBalken?.progress = seite
                        fortschrittText?.text = String.format(Texte.t("seite_von"), seite, gesamt)
                    }
                },
                abgebrochen = { abbrechenGewuenscht }
            )
            runOnUiThread { fortschrittSchliessen() }
            if (abbrechenGewuenscht) {
                runOnUiThread {
                    bildWaehlen.isEnabled = true
                    bericht.text = Texte.t("abgebrochen_punkt")
                    Toast.makeText(this, Texte.t("abgebrochen"), Toast.LENGTH_LONG).show()
                }
                return@execute
            }
            runOnUiThread {
                bildWaehlen.isEnabled = true
                letzteDatei = ergebnis.datei
                letzterTyp = "application/pdf"
                if (ergebnis.datei != null) {
                    merken(ergebnis.datei, nameDerDatei(pdf) + "-bearbeitet", "pdf-aus")
                    // Vorschau aus dem ERGEBNIS — sonst zeigt sie das Bild der vorigen
                    // Bearbeitung, und ein Tippen öffnet etwas anderes (27.11.2026).
                    val vorschau = PdfVerarbeitung.vorschau(this, ergebnis.datei)
                    if (vorschau != null) bildAnzeige.setImageBitmap(vorschau)
                    else bildAnzeige.setImageDrawable(null)
                }
                val meldung = if (ergebnis.fehler.isNotEmpty())
                    Texte.t("fehler") + ": " + ergebnis.fehler
                else String.format(Texte.t("ergebnis_seiten"), ergebnis.seiten)
                bericht.text = meldung
                abschlussDialog(Texte.t("ergebnis_pdf"), meldung)
            }
        }
    }

    private fun bereichSchwaerzen(x0: Float, y0: Float, x1: Float, y1: Float) {
        // Kam der Aufruf aus dem PDF-Weg, wird der Rahmen auf jede Seite angewendet.
        val pdf = pdfMitRahmen
        if (pdf != null) {
            pdfMitRahmen = null
            val rahmen = android.graphics.RectF(x0, y0, x1, y1)
            bericht.text = Texte.t("pdf_verarbeitet")
            bildWaehlen.isEnabled = false
            threads.execute {
                runOnUiThread { fortschrittZeigen(0) }
                val ergebnis = PdfVerarbeitung.verarbeite(
                    this, pdf, erkennung, "nur_rahmen", nameDerDatei(pdf), rahmen,
                    stand = { seite, gesamt ->
                        runOnUiThread {
                            fortschrittBalken?.max = gesamt
                            fortschrittBalken?.progress = seite
                            fortschrittText?.text = String.format(Texte.t("seite_von"), seite, gesamt)
                        }
                    },
                    abgebrochen = { abbrechenGewuenscht }
                )
                runOnUiThread { fortschrittSchliessen() }
                if (abbrechenGewuenscht) {
                    runOnUiThread {
                        bildWaehlen.isEnabled = true
                        bericht.text = Texte.t("abgebrochen_punkt")
                        Toast.makeText(this, Texte.t("abgebrochen"),
                                       Toast.LENGTH_LONG).show()
                    }
                    return@execute
                }
                runOnUiThread {
                    bildWaehlen.isEnabled = true
                    letzteDatei = ergebnis.datei
                    letzterTyp = "application/pdf"
                    if (ergebnis.datei != null) {
                        merken(ergebnis.datei, nameDerDatei(pdf) + "-bearbeitet", "pdf-aus")
                        // Vorschau aus dem ERGEBNIS — sonst zeigt sie das Bild der vorigen
                        // Bearbeitung, und ein Tippen öffnet etwas anderes (27.11.2026).
                        val vorschau = PdfVerarbeitung.vorschau(this, ergebnis.datei)
                        if (vorschau != null) bildAnzeige.setImageBitmap(vorschau)
                        else bildAnzeige.setImageDrawable(null)
                    }
                    val meldung = if (ergebnis.fehler.isNotEmpty())
                        Texte.t("fehler") + ": " + ergebnis.fehler
                    else String.format(Texte.t("ergebnis_seiten_rahmen"), ergebnis.seiten)
                    bericht.text = meldung
                    abschlussDialog(Texte.t("ergebnis_pdf"), meldung)
                }
            }
            return
        }

        val bild = fertig ?: original ?: return
        val kopie = bild.copy(Bitmap.Config.ARGB_8888, true)
        val zeichner = Canvas(kopie)
        val stift = Paint().apply { color = Color.BLACK }
        zeichner.drawRect(x0 * kopie.width, y0 * kopie.height,
                          x1 * kopie.width, y1 * kopie.height, stift)
        fertig = kopie
        bildAnzeige.setImageBitmap(kopie)
        bildWaehlen.isEnabled = true
        // Auch hier sofort speichern und denselben Abschlussdialog zeigen.
        speichereUndZeige(kopie, Texte.t("ergebnis_bereich"))
    }

    private var pdfMitRahmen: android.net.Uri? = null

    /**
     * PDF im Markier-Editor öffnen — MIT Seiten (27.11.2026).
     *
     * Vorher wurde nur die erste Seite als Bild übergeben; der Editor kannte keine Seiten,
     * und die Marken landeten auf jeder Seite („android lässt auch nicht im pdf blättern").
     * Jetzt bekommt der Editor das PDF selbst und blättert darin.
     */
    private fun pdfRahmenZiehen(uri: android.net.Uri) {
        pdfMitRahmen = uri
        bericht.text = ""
        val absicht = Intent(this, MarkierActivity::class.java)
        absicht.putExtra("pdf", uri.toString())
        absicht.putExtra("name", nameDerDatei(uri))
        bereichAuswahl.launch(absicht)
    }

    /** Fortschritt mit „Abbrechen" — bei 91 Seiten unverzichtbar. */
    private fun fortschrittZeigen(seiten: Int) {
        abbrechenGewuenscht = false
        val leiste = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            setPadding(48, 32, 48, 16)
        }
        fortschrittText = android.widget.TextView(this).apply {
            text = Texte.t("pdf_verarbeitet")
        }
        fortschrittBalken = android.widget.ProgressBar(this, null,
            android.R.attr.progressBarStyleHorizontal).apply {
            max = seiten
            progress = 0
        }
        leiste.addView(fortschrittText)
        leiste.addView(fortschrittBalken)
        fortschrittDialog = PalettenDialog(this)
            .setTitle(Texte.t("schwaerzen_laeuft"))
            .setView(leiste)
            .setNegativeButton(Texte.t("abbrechen")) { _, _ -> abbrechenGewuenscht = true }
            .setCancelable(false)
            .show()
    }

    private fun fortschrittSchliessen() {
        fortschrittDialog?.dismiss()
        fortschrittDialog = null
        fortschrittBalken = null
        fortschrittText = null
    }

    private fun startePdf(uri: android.net.Uri) {
        val modusName = modus
        bericht.text = Texte.t("pdf_verarbeitet")
        bildWaehlen.isEnabled = false
        bildWaehlen.isEnabled = false
        threads.execute {
            quelleName = nameDerDatei(uri)
            runOnUiThread { fortschrittZeigen(0) }
            val ergebnis = PdfVerarbeitung.verarbeite(
                this, uri, erkennung, modusName, quelleName, null,
                worte = gewaehlteWoerterJeSeite,
                stand = { seite, gesamt ->
                    runOnUiThread {
                        fortschrittBalken?.max = gesamt
                        fortschrittBalken?.progress = seite
                        fortschrittText?.text = String.format(Texte.t("seite_von"), seite, gesamt)
                    }
                },
                abgebrochen = { abbrechenGewuenscht }
            )
            runOnUiThread { fortschrittSchliessen() }
            if (abbrechenGewuenscht) {
                runOnUiThread {
                    bildWaehlen.isEnabled = true
                    bildWaehlen.isEnabled = true
                    bericht.text = Texte.t("abgebrochen_punkt")
                    Toast.makeText(this, Texte.t("abgebrochen"), Toast.LENGTH_LONG).show()
                }
                return@execute
            }
            if (ergebnis.fehler.isNotEmpty()) {
                runOnUiThread {
                    bericht.text = "PDF fehlgeschlagen: ${ergebnis.fehler}"
                    PalettenDialog(this)
                        .setTitle(Texte.t("pdf_fehler"))
                        .setMessage(ergebnis.fehler)
                        .setPositiveButton("OK", null)
                        .show()
                    bildWaehlen.isEnabled = true
                    bildWaehlen.isEnabled = true
                }
                return@execute
            }
            runOnUiThread {
                val teile = if (ergebnis.zaehler.isEmpty()) Texte.t("ergebnis_nichts")
                else ergebnis.zaehler.entries.joinToString(", ") {
                    "${Regeln.bezeichnung(it.key)} ${it.value}"
                }
                bericht.text = String.format(Texte.t("pdf_fertig"), ergebnis.seiten, teile,
                    ergebnis.datei ?: Texte.t("nicht_gespeichert"))
                letzteDatei = ergebnis.datei
                letzterTyp = "application/pdf"
                if (ergebnis.datei != null) {
                    merken(ergebnis.datei, quelleName + "-bearbeitet", "pdf-aus")
                }
                bildWaehlen.isEnabled = true
                bildWaehlen.isEnabled = true
                abschlussDialog(Texte.t("ergebnis_pdf"),
                    String.format(Texte.t("ergebnis_pdf_fertig"), ergebnis.seiten,
                                  ergebnis.woerter, teile))
            }
        }
    }

    private val auswahl = registerForActivityResult(
        ActivityResultContracts.OpenDocument()
    ) { uri -> if (uri != null) ladeBild(uri) }

    /** Lädt ein Bild — von der Auswahl oder aus der Liste der letzten Dateien. */
    private fun ladeBild(uri: android.net.Uri) {
        try {
            contentResolver.openInputStream(uri)?.use { strom ->
                val bild = BitmapFactory.decodeStream(strom)
                if (bild == null) {
                    Toast.makeText(this, Texte.t("bild_nicht_lesbar"), Toast.LENGTH_LONG).show()
                    return
                }
                original = bild
                letzteDatei = null   // neue Quelle: alte Vorschau gilt nicht mehr
                quelName = nameDerDatei(uri)
                merken(uri, quelName, "bild")
                fertig = null
                bildAnzeige.setImageBitmap(bild)
                bericht.text = Texte.t("bild_geladen")
                speichern.isEnabled = false
                bildGewaehlt()
            }
        } catch (fehler: Exception) {
            Toast.makeText(this, Texte.t("bild_nicht_lesbar") + ": " + fehler.message, Toast.LENGTH_LONG).show()
        }
    }

    /** Prüft die ersten Bytes: ein PDF beginnt mit "%PDF". */
    /** Anzeigename der gewählten Datei (ohne Endung) — daraus wird der Ergebnisname. */
    private fun nameDerDatei(uri: android.net.Uri): String {
        var name = "bild"
        try {
            contentResolver.query(uri, null, null, null, null)?.use { zeiger ->
                val spalte = zeiger.getColumnIndex(android.provider.OpenableColumns.DISPLAY_NAME)
                if (spalte >= 0 && zeiger.moveToFirst()) {
                    name = zeiger.getString(spalte) ?: name
                }
            }
        } catch (_: Exception) {
        }
        return name.substringBeforeLast('.')
    }

    private fun istPdf(uri: android.net.Uri): Boolean {
        return try {
            contentResolver.openInputStream(uri)?.use { strom ->
                val kopf = ByteArray(4)
                val gelesen = strom.read(kopf)
                gelesen == 4 && String(kopf) == "%PDF"
            } ?: false
        } catch (fehler: Exception) {
            false
        }
    }

    /** Kopiert das zuletzt gespeicherte Ergebnis an einen frei gewählten Ort. */
    private fun kopiereLetzteNach(ziel: android.net.Uri) {
        val quelle = letzteDatei ?: return
        try {
            contentResolver.openInputStream(quelle)?.use { ein ->
                contentResolver.openOutputStream(ziel)?.use { aus -> ein.copyTo(aus) }
            }
            Toast.makeText(this, Texte.t("gespeichert") + ": " + vollerName(ziel),
                           Toast.LENGTH_LONG).show()
        } catch (fehler: Exception) {
            Toast.makeText(this, Texte.t("speichern_nein") + fehler.message,
                           Toast.LENGTH_LONG).show()
        }
    }

    /** Reicht das Ergebnis an eine andere App weiter (Mail, Messenger, Cloud). */
    private fun teileLetzte() {
        val uri = letzteDatei ?: return
        try {
            val absicht = Intent(Intent.ACTION_SEND).apply {
                type = letzterTyp
                putExtra(Intent.EXTRA_STREAM, uri)
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            startActivity(Intent.createChooser(absicht, Texte.t("teilen")))
        } catch (fehler: Exception) {
            Toast.makeText(this, Texte.t("teilen_nein"), Toast.LENGTH_LONG).show()
        }
    }

    /** Dialog nach dem Speichern: mehr Möglichkeiten als nur Texte.t("oeffnen"). */
    /**
     * Zeigt einen Dialog nur, solange die Activity lebt.
     *
     * Anlass (25.11.2026): Beim Speichern läuft die Arbeit im Hintergrund. Verläßt man
     * in dieser Zeit die App, gibt es kein Fenster mehr — „Unable to add window",
     * und die App stürzte ab. Der Absturzbericht zeigte auf abschlussDialog.
     */
    private fun anzeigen(dialog: AlertDialog?) {
        val d = dialog ?: return
        if (isFinishing || isDestroyed) return
        try {
            d.show()
        } catch (fehler: Throwable) {
            // kein Fenster mehr — nichts tun
        }
    }

    private fun abschlussDialog(titel: String, text: String) {
        // „Öffnen" als eigener Knopf vorn — in der Liste war es nicht zu finden
        // (25.11.2026). Der Rest bleibt in der Liste.
        val dialog = PalettenDialog(this)
            .setTitle(titel)
            .setMessage(text)
            .setPositiveButton(Texte.t("oeffnen")) { _, _ -> oeffneLetzte() }
            .setNeutralButton(Texte.t("mehr") + "…") { _, _ -> mehrDialog() }
            .setNegativeButton(Texte.t("schliessen"), null)
            .create()
        anzeigen(dialog)
    }

    /** Weitere Möglichkeiten: speichern unter, teilen, löschen. */
    private fun mehrDialog() {
        PalettenDialog(this)
            .setTitle(Texte.t("mehr"))
            .setItems(arrayOf(Texte.t("speichern_unter"), Texte.t("teilen"), Texte.t("loeschen"))) { _, was ->
                when (was) {
                    0 -> {
                        if (letzterTyp == "application/pdf") {
                            speichernPdf.launch("bearbeitet.pdf")
                        } else if (letzterTyp == "text/plain") {
                            speichernText.launch("bearbeitet.txt")
                        } else {
                            speichernBild.launch("bearbeitet.png")
                        }
                    }
                    1 -> teileLetzte()
                    else -> {
                        val uri = letzteDatei
                        if (uri == null) {
                            Toast.makeText(this, Texte.t("keine_datei"), Toast.LENGTH_SHORT).show()
                        } else {
                            loescheErgebnis(uri, "Ergebnis")
                        }
                    }
                }
            }
            .setNegativeButton(Texte.t("zurueck"), null)
            .show()
    }

    private fun ergebnisseZeigen() {
        val eintraege = verlaufSaeubern()
            .filter { it.startsWith("bild-aus|") || it.startsWith("pdf-aus|")
                      || it.startsWith("text-aus|") }
        if (eintraege.isEmpty()) {
            PalettenDialog(this)
                .setTitle(Texte.t("ergebnisse"))
                .setMessage(Texte.t("ergebnisse_leer"))
                .setPositiveButton("OK", null)
                .show()
            return
        }
        val namen = eintraege.map { teil ->
            val stuecke = teil.split("|")
            (stuecke.getOrElse(2) { "Ergebnis" })
        }.toTypedArray()
        PalettenDialog(this)
            .setTitle(Texte.t("ergebnisse"))
            .setItems(namen) { _, welcher ->
                val stuecke = eintraege[welcher].split("|")
                val uri = android.net.Uri.parse(stuecke[1])
                val name = stuecke.getOrElse(2) { "Ergebnis" }
                PalettenDialog(this)
                    .setTitle(name)
                    .setItems(arrayOf(Texte.t("oeffnen"), Texte.t("im_ordner"), Texte.t("aus_liste"), Texte.t("loeschen"))) { _, was ->
                        if (was == 0) {
                            // AUCH HIER im Programm öffnen (1.12.2026). Dies ist die Liste
                            // »Ergebnisse« — sie hatte einen EIGENEN Aufruf und schickte
                            // weiter an fremde Apps. Im Emulator gemessen: »Öffnen« startete
                            // Google Photos, obwohl der Editor gemeint ist.
                            when (stuecke[0]) {
                                "text-aus" -> textGewaehlt(uri)
                                "pdf-aus" -> oeffneImEditor(uri, "pdf")
                                else -> oeffneImEditor(uri, "bild")
                            }
                        } else if (was == 1) {
                            ordnerZeigen(uri)
                          } else if (was == 2) {
                              ausListeEntfernen(eintraege[welcher])
                        } else {
                            loescheErgebnis(uri, name)
                        }
                    }
                    .setNegativeButton(Texte.t("abbrechen"), null)
                    .show()
            }
            .setNeutralButton(Texte.t("liste_leeren")) { _, _ -> listeLeeren() }
            .setNegativeButton(Texte.t("schliessen"), null)
            .show()
    }

    /** Löscht ein geschwärtes Ergebnis nach Rückfrage. */
    private fun loescheErgebnis(uri: android.net.Uri, name: String) {
        PalettenDialog(this)
            .setTitle(Texte.t("loeschen_frage"))
            .setMessage(name + "\n\nDie Datei wird endgültig entfernt.")
            .setPositiveButton(Texte.t("loeschen")) { _, _ ->
                try {
                    contentResolver.delete(uri, null, null)
                    val alt = verlauf.getStringSet("dateien", emptySet())?.toMutableSet()
                        ?: mutableSetOf<String>()
                    alt.removeAll { it.contains(uri.toString()) }
                    verlauf.edit().putStringSet("dateien", alt).apply()
                    Toast.makeText(this, Texte.t("geloescht") + name, Toast.LENGTH_SHORT).show()
                } catch (fehler: Throwable) {
                    Toast.makeText(this, Texte.t("loeschen_nein") + fehler.message,
                                   Toast.LENGTH_LONG).show()
                }
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    /**
     * Öffnet den ORDNER der Datei im Dateimanager (Julius' Wahl „b", 25.11.2026).
     *
     * Android kennt keinen Befehl „zeige diese Datei". Ordner geht aber:
     *   · bei Dokumenten: den Elternordner als Dokument-URI
     *   · bei eigenen Ergebnissen: den Medien-Ordner (Pictures bzw. Download) über
     *     den Speicher-Anbieter „externalstorage"
     * Scheitert beides, öffnet die Dateiauswahl diesen Ordner als Startpunkt.
     */
    private fun ordnerZeigen(uri: android.net.Uri) {
        val ordner = ordnerUri(uri)
        if (ordner != null) {
            try {
                val absicht = Intent(Intent.ACTION_VIEW).apply {
                    setDataAndType(ordner,
                        android.provider.DocumentsContract.Document.MIME_TYPE_DIR)
                    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                }
                startActivity(absicht)
                return
            } catch (fehler: Throwable) {
                // kein Betrachter für Ordner — weiter mit der Auswahl
            }
            try {
                val auswahl = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
                    addCategory(Intent.CATEGORY_OPENABLE)
                    type = "*/*"
                    putExtra(android.provider.DocumentsContract.EXTRA_INITIAL_URI, ordner)
                }
                startActivity(Intent.createChooser(auswahl, Texte.t("ordner_zeigen")))
                return
            } catch (fehler: Throwable) {
                // weiter zur Meldung
            }
        }
        // 3. Rückfall: Dateiauswahl mit der DATEI als Startpunkt. Die Auswahl öffnet
        //    dann den Ordner, in dem sie liegt — auch wenn sich kein Ordner bauen ließ.
        try {
            val auswahl = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
                addCategory(Intent.CATEGORY_OPENABLE)
                type = "*/*"
                putExtra(android.provider.DocumentsContract.EXTRA_INITIAL_URI, uri)
            }
            startActivity(Intent.createChooser(auswahl, Texte.t("ordner_zeigen")))
            return
        } catch (fehler: Throwable) {
        }
        Toast.makeText(this, Texte.t("ordner_fehlt"), Toast.LENGTH_LONG).show()
    }

    /** Ordner-URI zur Datei — Dokumente oder Medien-Speicher. */
    private fun ordnerUri(uri: android.net.Uri): android.net.Uri? {
        // 1) Dokument aus der Dateiauswahl: Elternordner bauen
        try {
            if (android.provider.DocumentsContract.isDocumentUri(this, uri)) {
                val id = android.provider.DocumentsContract.getDocumentId(uri)
                val schnitt = id.lastIndexOf('/')
                if (schnitt > 0) {
                    return android.provider.DocumentsContract.buildDocumentUri(
                        uri.authority ?: return null, id.substring(0, schnitt))
                }
            }
        } catch (fehler: Throwable) {
        }
        // 2) Eigenes Ergebnis: Ordner aus dem Medien-Speicher lesen
        val pfad = medienOrdner(uri) ?: return null
        return try {
            android.provider.DocumentsContract.buildDocumentUri(
                "com.android.externalstorage.documents",
                "primary:" + pfad.trimEnd('/'))
        } catch (fehler: Throwable) {
            null
        }
    }

    /** Ordner (z. B. „Pictures" oder „Download") einer Medien-Datei. */
    private fun medienOrdner(uri: android.net.Uri): String? {
        return try {
            val spalten = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                arrayOf(android.provider.MediaStore.MediaColumns.RELATIVE_PATH)
            } else {
                arrayOf(android.provider.MediaStore.MediaColumns.DATA)
            }
            contentResolver.query(uri, spalten, null, null, null)?.use { zeiger ->
                if (!zeiger.moveToFirst()) return null
                val wert = zeiger.getString(0) ?: return null
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    wert.trimEnd('/')
                } else {
                    wert.substringBeforeLast('/').removePrefix("/storage/emulated/0/")
                }
            }
        } catch (fehler: Throwable) {
            null
        }
    }

    /** Öffnet eine Datei in einer anderen App. */
    private fun oeffneExtern(uri: android.net.Uri, typ: String) {
        try {
            val absicht = Intent(Intent.ACTION_VIEW).apply {
                setDataAndType(uri, typ)
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            startActivity(absicht)
        } catch (fehler: Exception) {
            Toast.makeText(this, Texte.t("keine_app"), Toast.LENGTH_LONG).show()
        }
    }

    private fun oeffneLetzte() {
        val uri = letzteDatei ?: return
        // IM PROGRAMM ÖFFNEN (1.12.2026, im Emulator gemessen): Der Knopf »ÖFFNEN« im
        // Erfolgs-Dialog schickte PDFs an Google Drive und Bilder an die Galerie — das war
        // der DRITTE Weg, den ich übersehen hatte (nach »Letzte Dateien« und »Ergebnisse«).
        try {
            when {
                letzterTyp == "application/pdf" -> oeffneImEditor(uri, "pdf")
                letzterTyp?.startsWith("text/") == true -> textGewaehlt(uri)
                else -> oeffneImEditor(uri, "bild")
            }
        } catch (fehler: Exception) {
            Toast.makeText(this, Texte.t("keine_app") + ": " + uri, Toast.LENGTH_LONG).show()
        }
    }

    /** Abstuerze mitschreiben: danach liegt der Grund in filesDir/absturz.txt. */
    private fun abstuerzeMitschreiben() {
        val vorher = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { faden, fehler ->
            try {
                val text = fehler.stackTraceToString()
                java.io.File(filesDir, "absturz.txt").writeText(text)
            } catch (_: Exception) {
            }
            vorher?.uncaughtException(faden, fehler)
        }
    }

    override fun onResume() {
        super.onResume()
        aktualisiereZuletzt()
    }

    /** Füllt den Kasten »Zuletzt bearbeitet« mit den letzten Ergebnissen (14.12.2026). */
    private fun aktualisiereZuletzt() {
        if (!::zuletztListe.isInitialized) return
        zuletztListe.removeAllViews()
        val ergebnisse = verlaufSaeubern().filter { eintrag ->
            (eintrag.split("|").getOrNull(0) ?: "").endsWith("-aus")
        }
        if (ergebnisse.isEmpty()) {
            zuletztListe.addView(TextView(this).apply {
                text = Texte.t("keine_zuletzt")
                setPadding(0, 8, 0, 8)
            })
            return
        }
        for (eintrag in ergebnisse.take(8)) {
            val teile = eintrag.split("|")
            val uri = android.net.Uri.parse(teile.getOrNull(1) ?: continue)
            val name = teile.getOrElse(2) { "?" }
            val knopf = Button(this).apply {
                text = name
                setOnClickListener { oeffneOderVerarbeite(teile[0], uri) }
            }
            Darstellung.knopf(knopf, this)
            zuletztListe.addView(knopf)
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        Texte.ladeSprache(this)      // eigene Sprachwahl hat Vorrang vor der Systemsprache
        abstuerzeMitschreiben()
        super.onCreate(savedInstanceState)
        Darstellung.anwenden(this)

        val rahmen = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(24, 24, 24, 24)
        }
        val titel = TextView(this).apply {
            text = Texte.t("titel")
            textSize = 22f
        }
        bericht = TextView(this).apply {
            setTextColor(Darstellung.farben(this@MainActivity).text)
            text = Texte.t("start_hinweis")
            textSize = 15f
            setPadding(0, 12, 0, 12)
        }
        bildAnzeige = ImageView(this).apply {
            adjustViewBounds = true
            setPadding(0, 12, 0, 12)
            // Antippen öffnet das letzte Ergebnis — die Vorschau bleibt sonst
            // als „letzte Bearbeitung" stehen, ohne daß man etwas tun kann
            // (Julius, 25.11.2026).
            setOnClickListener {
                if (letzteDatei != null) {
                    oeffneLetzte()
                } else {
                    Toast.makeText(this@MainActivity, Texte.t("noch_kein_ergebnis"),
                                   Toast.LENGTH_SHORT).show()
                }
            }
        }
        val startFrage = TextView(this).apply {
            text = Texte.t("start_frage")
            textSize = 18f
            setPadding(0, 8, 0, 8)
        }
        val karten = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        fun karte(text: String, mime: String) = Button(this).apply {
            this.text = text
            setOnClickListener { textAuswahl.launch(arrayOf(mime)) }
        }
        karten.addView(karte(Texte.t("art_bild"), "image/*"),
            LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        karten.addView(karte(Texte.t("art_pdf"), "application/pdf"),
            LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        karten.addView(karte(Texte.t("art_text"), "text/*"),
            LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        bildWaehlen = Button(this).apply {
            text = Texte.t("andere_datei")
            setOnClickListener { textAuswahl.launch(arrayOf("*/*")) }
        }
        val stapelKnopf = Button(this).apply {
            text = Texte.t("stapel_knopf")
            setOnClickListener { stapelAuswahl.launch(arrayOf("*/*")) }
        }
        val zuletztTitel = TextView(this).apply {
            text = Texte.t("zuletzt_bearbeitet")
            textSize = 18f
            setPadding(0, 16, 0, 4)
        }
        zuletztListe = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val alleAnzeigen = Button(this).apply {
            text = Texte.t("alle_anzeigen")
            setOnClickListener { ergebnisseZeigen() }
        }
        Button(this).apply {
            text = String.format(Texte.t("schrift_anzeige"), Texte.t("schrift_lateinisch"))
            setOnClickListener {
                // In diesem Block ist "this" der Knopf — für den Dialog braucht es die Activity.
                val schriften = Erkennung.Schrift.values()
                PalettenDialog(this@MainActivity)
                    .setTitle(Texte.t("schriftsystem"))
                    .setItems(schriften.map { it.anzeigeText() }.toTypedArray()) { _, welcher ->
                        erkennung.setzeSchrift(schriften[welcher])
                        this.text = String.format(Texte.t("schrift_anzeige"),
                            schriften[welcher].anzeigeText().substringBefore(" "))
                        bericht.text = String.format(Texte.t("schrift_anzeige"), schriften[welcher].anzeigeText())
                    }
                    .setNegativeButton(Texte.t("abbrechen"), null)
                    .show()
            }
        }
        Button(this).apply {
            text = Texte.t("selbsttest")
            setOnClickListener { selbsttestLaufen() }
        }
        Button(this).apply {
            text = Texte.t("darstellung")
            setOnClickListener { darstellungWaehlen() }
        }
        Button(this).apply {
            text = Texte.t("info")
            setOnClickListener { infoZeigen() }
        }
        Button(this).apply {
            text = Texte.t("beenden")
            setOnClickListener {
                threads.shutdown()
                finish()
            }
        }
        speichern = Button(this).apply {
            text = Texte.t("speichern")
            isEnabled = false
            visibility = android.view.View.GONE
            setOnClickListener { speichere() }
        }

        // Reihenfolge nach Julius' Wunsch (24.11.2026): Bild, PDF, Text,
        // Letzte Dateien, Selbsttest, Beenden. „Bereich ziehen" und „Schwärzen"
        // sind keine eigenen Knöpfe mehr — sie stehen im Dialog nach der Auswahl.
        // Keine Ueberfrachtung (25.11.2026): eine Hauptaktion, zwei Listen,
        // alles Seltene hinter einem Knopf.
        val mehrKnopf = Button(this).apply {
            text = Texte.t("mehr") + "…"
            setOnClickListener { mehrZeigen() }
        }
        rahmen.addView(titel)
        rahmen.addView(bericht)
        rahmen.addView(startFrage)
        rahmen.addView(karten)
        rahmen.addView(bildWaehlen)
        rahmen.addView(stapelKnopf)
        rahmen.addView(zuletztTitel)
        rahmen.addView(zuletztListe)
        rahmen.addView(alleAnzeigen)
        rahmen.addView(mehrKnopf)
        rahmen.addView(ScrollView(this).apply { addView(bildAnzeige) })
        for (i in 0 until karten.childCount) {
            (karten.getChildAt(i) as? Button)?.let { Darstellung.knopf(it, this) }
        }

        setContentView(rahmen)
        // Erst nach setContentView: vorher gibt es noch keinen Inhalt, auf den der
        // Rahmen gelegt werden könnte (Ornament war unsichtbar, 25.11.2026).
        Darstellung.anwenden(this)
        // Einheitliches Aussehen: runde Knöpfe, Akzentfarbe, Abstände
        for (i in 0 until rahmen.childCount) {
            (rahmen.getChildAt(i) as? Button)?.let { Darstellung.knopf(it, this) }
        }
        Darstellung.titel(titel, this)
        zeigeLetztenAbsturz()
    }

    /** Schreibt den Absturz zusätzlich nach Downloads und gibt den DATEINAMEN zurück.
     *
     * Anlaß 29.11.2026: Vorher kam die URI zurück, und `lastPathSegment` davon ist eine
     * Nummer („1000000019") — im Fenster stand damit ein unbrauchbarer „Pfad".
     */
    private fun schreibeAbsturzNachDownloads(text: String): String? {
        return try {
            val name = "absturz-" + System.currentTimeMillis() + ".txt"
            val werte = android.content.ContentValues().apply {
                put(MediaStore.Downloads.DISPLAY_NAME, name)
                put(MediaStore.Downloads.MIME_TYPE, "text/plain")
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)
                }
            }
            // MediaStore.Downloads gibt es erst ab Android 10 (API 29). Vorher zeigt der
            // Sammeleintrag auf den allgemeinen Speicher — gefunden von Android Lint
            // (29.11.2026: „Field requires API level 29 (current min is 24)").
            val sammlung = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                MediaStore.Downloads.EXTERNAL_CONTENT_URI
            } else {
                MediaStore.Files.getContentUri("external")
            }
            val ziel = contentResolver.insert(sammlung, werte)
            ziel?.let {
                contentResolver.openOutputStream(it)?.use { strom ->
                    strom.write(text.toByteArray(Charsets.UTF_8))
                }
            }
            if (ziel == null) null else name
        } catch (fehler: Throwable) {
            null
        }
    }

    /** Liegt ein Absturzbericht vor, wird er beim Start gezeigt (statt still zu bleiben). */
    private fun zeigeLetztenAbsturz() {
        val datei = java.io.File(filesDir, "absturz.txt")
        if (!datei.exists()) return
        val text = try {
            datei.readText().takeLast(1200)
        } catch (fehler: Throwable) {
            return
        }
        // Julius' Frage (25.11.2026): „wie soll ich den text schicken" — deshalb
        // Kopieren, Teilen und eine Datei in Downloads, die sich anhängen läßt.
        val berichtDatei = schreibeAbsturzNachDownloads(text)
        // Bis 29.11.2026 wurde die Datei geschrieben, aber der Pfad nie genannt — eine halbe
        // Funktion. Jetzt steht er im Fenster.
        val berichtZeile = berichtDatei?.let {
            "\n\n" + String.format(Texte.t("bericht_pfad"), it)
        } ?: ""
        val fassung = try {
            packageManager.getPackageInfo(packageName, 0).versionName
        } catch (fehler: Throwable) {
            "?"
        }
        val wann = java.text.SimpleDateFormat("dd.MM. HH:mm",
            java.util.Locale.getDefault())
            .format(java.util.Date(datei.lastModified()))
        val kopf = String.format(Texte.t("absturz_vom"), wann, fassung) + "\n\n"
        PalettenDialog(this)
            .setTitle(Texte.t("letzter_absturz"))
            .setMessage(kopf + text + berichtZeile)
            .setPositiveButton(Texte.t("kopieren")) { _, _ ->
                val ablage = getSystemService(android.content.ClipboardManager::class.java)
                ablage.setPrimaryClip(android.content.ClipData.newPlainText("Absturz", text))
                Toast.makeText(this, Texte.t("kopiert"), Toast.LENGTH_SHORT).show()
            }
            .setNeutralButton(Texte.t("teilen")) { _, _ ->
                val absicht = Intent(Intent.ACTION_SEND).apply {
                    type = "text/plain"
                    putExtra(Intent.EXTRA_SUBJECT, Texte.t("letzter_absturz"))
                    putExtra(Intent.EXTRA_TEXT, text)
                }
                startActivity(Intent.createChooser(absicht, Texte.t("absturz_schicken")))
            }
            .setNegativeButton(Texte.t("loeschen")) { _, _ -> datei.delete() }
            .show()
    }

    /** Alles Seltene an einem Ort statt auf acht Knoepfen. */
    private fun mehrZeigen() {
        PalettenDialog(this)
            .setTitle(Texte.t("mehr"))
            .setItems(arrayOf(Texte.t("schrift_waehlen"), Texte.t("darstellung"),
                              Texte.t("selbsttest"), Texte.t("info"), Texte.t("update"),
                              Texte.t("spenden"), Texte.t("letzte_dateien"),
                              Texte.t("beenden"))) { _, was ->
                when (was) {
                    0 -> schriftWaehlen()
                    1 -> darstellungWaehlen()
                    2 -> selbsttestLaufen()
                    3 -> infoZeigen()
                    4 -> updateAnzeigen()
                    5 -> spendenOeffnen()
                    6 -> letzteZeigen()
                    else -> { threads.shutdown(); finish() }
                }
            }
            .setNegativeButton(Texte.t("schliessen"), null)
            .show()
    }

    /** Spendenlink wie im JamMan-Werkzeug — im Browser, die App selbst geht nicht ins Netz. */
    private fun spendenOeffnen() {
        if (SPENDEN_LINK.isEmpty()) {
            PalettenDialog(this)
                .setTitle(Texte.t("spenden"))
                .setMessage(Texte.t("spenden_kein_link"))
                .setPositiveButton("OK", null)
                .show()
            return
        }
        try {
            startActivity(android.content.Intent(android.content.Intent.ACTION_VIEW,
                android.net.Uri.parse(SPENDEN_LINK)))
        } catch (fehler: Throwable) {
            PalettenDialog(this)
                .setTitle(Texte.t("spenden"))
                .setMessage(SPENDEN_LINK)
                .setPositiveButton("OK", null)
                .show()
        }
    }

    private fun schriftWaehlen() {
        val schriften = Erkennung.Schrift.values()
        PalettenDialog(this)
            .setTitle(Texte.t("schriftsystem"))
            .setItems(schriften.map { it.anzeigeText() }.toTypedArray()) { _, welcher ->
                erkennung.setzeSchrift(schriften[welcher])
                bericht.text = String.format(Texte.t("schrift_anzeige"), schriften[welcher].anzeigeText())
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    /** Hell, Dunkel oder wie das Gerät. */
    /** Wie heißt die gerade geltende Sprache? „System" wird aufgelöst angezeigt. */
    private fun spracheAnzeige(): String =
        if (Texte.gewaehlt == "system") {
            Texte.spracheName(Texte.sprache) + " (" + Texte.t("farbsatz_system") + ")"
        } else {
            Texte.spracheName(Texte.gewaehlt)
        }

    /** Sprachwahl: die acht Sprachen der Oberfläche plus „wie das Gerät". */
    private fun spracheWaehlen() {
        val codes = listOf("system") + Texte.SPRACHEN
        val namen = codes.map {
            if (it == "system") Texte.t("farbsatz_system") else Texte.spracheName(it)
        }.toTypedArray()
        val jetzt = codes.indexOf(Texte.gewaehlt).coerceAtLeast(0)
        PalettenDialog(this)
            .setTitle(Texte.t("sprache"))
            .setSingleChoiceItems(namen, jetzt) { _, welcher ->
                Texte.setzeSprache(this, codes[welcher])
                recreate()
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    private fun darstellungWaehlen() {
        // Seit 29.11.2026 dieselben fünf Paletten wie am Rechner (Tag, Abend, Nacht,
        // Kunstlicht neutral, Kunstlicht warm) plus „Wie das Gerät".
        val reihenfolge = Darstellung.Farbsatz.values()
        val namen = reihenfolge.map { it.anzeige }.toTypedArray()
        val jetzt = reihenfolge.indexOf(Darstellung.farbsatz(this)).coerceAtLeast(0)
        PalettenDialog(this)
            .setTitle(Texte.t("darstellung"))
            .setItems(arrayOf(
                Texte.t("farbsatz") + ": " + namen[jetzt],
                Texte.t("stil") + ": " + Darstellung.stil(this).anzeige,
                Texte.t("sprache") + ": " + spracheAnzeige())) { _, was ->
                if (was == 0) {
                    PalettenDialog(this)
                        .setTitle(Texte.t("farbsatz"))
                        .setSingleChoiceItems(namen, jetzt) { _, welcher ->
                            Darstellung.setzeFarbsatz(this, reihenfolge[welcher])
                            recreate()
                        }
                        .setNegativeButton(Texte.t("abbrechen"), null)
                        .show()
                } else if (was == 2) {
                    spracheWaehlen()
                } else {
                    val stile = Darstellung.Stil.values()
                    PalettenDialog(this)
                        .setTitle(Texte.t("stil"))
                        .setItems(stile.map { it.anzeige }.toTypedArray()) { _, welcher ->
                            Darstellung.setzeStil(this, stile[welcher])
                            recreate()
                        }
                        .setNegativeButton(Texte.t("abbrechen"), null)
                        .show()
                }
            }
            .setNegativeButton(Texte.t("schliessen"), null)
            .show()
    }

    /** „Nach Updates sehen": zeigt die Fassung und den Weg zu neuen Fassungen.
     *
     * Warum ohne eigene Abfrage (26.11.2026): Die App hat bewusst KEIN Netzrecht — sie
     * „schickt nichts ins Netz", und das soll auch so bleiben. Also kein Abruf in der App,
     * sondern der Browser: dort steht die neueste Fassung mit Datum.
     */
    private fun updateAnzeigen() {
        val fassung = try {
            packageManager.getPackageInfo(packageName, 0).versionName
        } catch (fehler: Exception) {
            "?"
        }
        PalettenDialog(this)
            .setTitle(Texte.t("update"))
            .setMessage(
                String.format(Texte.t("update_fassung"), fassung)
            )
            .setPositiveButton(Texte.t("im_browser")) { _, _ ->
                try {
                    startActivity(Intent(Intent.ACTION_VIEW,
                        android.net.Uri.parse("https://github.com/Suilui1/text-schwaerzen/releases")))
                } catch (fehler: Exception) {
                    // Kein Browser vorhanden: Adresse wenigstens zeigen
                    PalettenDialog(this)
                        .setTitle(Texte.t("adresse"))
                        .setMessage("github.com/Suilui1/text-schwaerzen/releases")
                        .setPositiveButton("OK", null)
                        .show()
                }
            }
            .setNegativeButton(Texte.t("schliessen"), null)
            .show()
    }

    /** „Info": was die App tut, was sie kann, was sie nicht kann. */
    private fun infoZeigen() {
        val fassung = try {
            packageManager.getPackageInfo(packageName, 0).versionName
        } catch (fehler: Exception) {
            "?"
        }
        val text = String.format(Texte.t("info_text"), fassung)
        val dialog = PalettenDialog(this)
            .setTitle(Texte.t("info"))
            .setMessage(text)
            .setPositiveButton("OK", null)
            .create()
        dialog.show()
        // Quelltext-Verweis anklickbar (14.12.2026) — öffnet den Browser nur auf Klick.
        try {
            val meldung = dialog.findViewById<android.widget.TextView>(android.R.id.message)
            if (meldung != null) {
                android.text.util.Linkify.addLinks(
                    meldung, android.text.util.Linkify.WEB_URLS)
                meldung.movementMethod = android.text.method.LinkMovementMethod.getInstance()
            }
        } catch (_: Throwable) {
        }
    }

    /** Wie bei PDF und Text: nach dem Laden fragen, was geschwärzt werden soll. */
    private fun bildGewaehlt() {
        if (original == null) return
        PalettenDialog(this)
            .setTitle(Texte.t("wie_stark"))
            .setItems(arrayOf(Texte.t("gezielt"), Texte.t("alles"), Texte.t("bereich_ziehen"),
                              Texte.t("woerter_ankreuzen"))) { _, welcher ->
                when (welcher) {
                    0 -> { modus = "gezielt"; arbeite(original!!) }
                    1 -> { modus = "alles"; arbeite(original!!) }
                    2 -> rahmenZiehen()
                    else -> woerterAnkreuzen(original!!)
                }
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    private fun schwaezen() {
        val bild = original ?: return
        PalettenDialog(this)
            .setTitle(Texte.t("wie_stark"))
            .setItems(arrayOf(Texte.t("gezielt"), Texte.t("alles"))) { _, welcher ->
                modus = if (welcher == 0) "gezielt" else "alles"
                arbeite(bild)
            }
            .setNegativeButton(Texte.t("abbrechen"), null)
            .show()
    }

    /**
     * „Wörter ankreuzen": erkennt den Text, zeigt die Wörter mit Kästchen und schwärzt die
     * angekreuzten — wie in der Mac-Fassung („Nur markierte Wörter").
     * Anlaß (27.11.2026): Julius — alle Fassungen sollen die Funktionen der Mac-Fassung haben.
     */
    private fun woerterAnkreuzen(bild: Bitmap) {
        bericht.text = Texte.t("woerter_laufen")
        threads.execute {
            val gefunden = try {
                erkennung.woerter(bild).map { it.text.trim() }
                    .filter { it.isNotEmpty() }.distinct().sorted()
            } catch (fehler: Throwable) {
                emptyList()
            }
            runOnUiThread {
                if (gefunden.isEmpty()) {
                    bericht.text = Texte.t("kein_text_punkt")
                    Toast.makeText(this, Texte.t("kein_text"), Toast.LENGTH_SHORT).show()
                    return@runOnUiThread
                }
                val angekreuzt = BooleanArray(gefunden.size)
                bericht.text = Texte.t("woerter_ankreuzen_titel") + " (" + gefunden.size + ")."
                PalettenDialog(this)
                    .setTitle(Texte.t("welche_woerter"))
                    .setMultiChoiceItems(gefunden.toTypedArray(), angekreuzt) { _, i, an ->
                        angekreuzt[i] = an
                    }
                    .setPositiveButton(Texte.t("schwaerzen")) { _, _ ->
                        val menge = gefunden.filterIndexed { i, _ -> angekreuzt[i] }.toSet()
                        if (menge.isEmpty()) {
                            Toast.makeText(this, Texte.t("nichts_angekreuzt"), Toast.LENGTH_SHORT).show()
                            return@setPositiveButton
                        }
                        gewaehlteWoerter = menge
                        modus = "worte"
                        arbeite(bild)
                    }
                    .setNeutralButton(Texte.t("alles")) { _, _ ->
                        gewaehlteWoerter = gefunden.toSet()
                        modus = "worte"
                        arbeite(bild)
                    }
                    .setNegativeButton(Texte.t("abbrechen"), null)
                    .show()
            }
        }
    }

    private fun arbeite(bild: Bitmap) {
        bericht.text = Texte.t("erkennung_laeuft")
        bildWaehlen.isEnabled = false
        threads.execute {
            val ergebnisBild = schwaerzen(bild, erkennung, modus, gewaehlteWoerter)
            val neu = ergebnisBild.bild
            val zaehler = ergebnisBild.zaehler
            runOnUiThread {
                fertig = neu
                bildAnzeige.setImageBitmap(neu)
                val teile = if (zaehler.isEmpty()) Texte.t("ergebnis_nichts")
                else zaehler.entries.joinToString(", ") {
                    "${Regeln.bezeichnung(it.key)} ${it.value}"
                }
                val text = if (ergebnisBild.woerter == 0)
                    String.format(Texte.t("ergebnis_kein_text"), ergebnisBild.woerter)
                else teile + "\n\n" +
                    String.format(Texte.t("ergebnis_woerter"), ergebnisBild.woerter)
                bericht.text = text + "\n\n" + Texte.t("vorschau_hinweis")
                bildWaehlen.isEnabled = true
                // Wie beim PDF: sofort speichern und denselben Abschlussdialog zeigen
                // (Julius: „beim speichern von bildern anders, sollte wie bei pdf sein").
                speichereUndZeige(neu, text)
            }
        }
    }

    /** Speichert das Bild und zeigt danach denselben Dialog wie beim PDF. */
    /** Fragt nach dem Format und speichert dann (Julius, 27.11.2026).
     *
     * PNG für Screenshots (scharf, verlustfrei), JPEG für Fotos (klein), PDF zum
     * Weitergeben (eine Bildseite). Textdateien bleiben TXT — dort gibt es kein sinnvolles
     * zweites Format.
     */
    private fun speichereUndZeige(bild: Bitmap, meldung: String) {
        val formate = arrayOf(Texte.t("format_png"), Texte.t("format_jpeg"),
                              Texte.t("format_pdf"))
        PalettenDialog(this)
            .setTitle(Texte.t("format_frage"))
            .setItems(formate) { _, welcher ->
                val endung = when (welcher) { 0 -> "png"; 1 -> "jpg"; else -> "pdf" }
                speichereBild(bild, meldung, endung)
            }
            .setNegativeButton(Texte.t("abbrechen")) { _, _ ->
                bericht.text = meldung + "\n\n" + Texte.t("nicht_gespeichert")
            }
            .show()
    }

    /** Schreibt das Bild im gewählten Format in die Mediathek (oder als PDF). */
    private fun speichereBild(bild: Bitmap, meldung: String, endung: String) {
        threads.execute {
            val name = "$quelName-bearbeitet.$endung"
            val istPdf = endung == "pdf"
            val mime = if (istPdf) "application/pdf" else "image/" + endung
            val sammlung = if (istPdf) MediaStore.Files.getContentUri("external")
            else MediaStore.Images.Media.EXTERNAL_CONTENT_URI
            val werte = ContentValues().apply {
                put(MediaStore.MediaColumns.DISPLAY_NAME, name)
                put(MediaStore.MediaColumns.MIME_TYPE, mime)
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    put(MediaStore.MediaColumns.RELATIVE_PATH,
                        if (istPdf) Environment.DIRECTORY_DOCUMENTS else Environment.DIRECTORY_PICTURES)
                }
            }
            val ziel = contentResolver.insert(sammlung, werte)
            if (ziel != null) {
                contentResolver.openOutputStream(ziel)?.use { strom ->
                    when (endung) {
                        "jpg" -> bild.compress(Bitmap.CompressFormat.JPEG, 92, strom)
                        "pdf" -> PdfVerarbeitung.einseitigPdf(bild, strom)
                        else -> bild.compress(Bitmap.CompressFormat.PNG, 100, strom)
                    }
                }
                letzteDatei = ziel
                letzterTyp = mime
                merken(ziel, name, "bild-aus")
            }
            runOnUiThread {
                if (isFinishing || isDestroyed) return@runOnUiThread
                val ordner = if (endung == "pdf") Texte.t("ordner_dokumente")
                             else Texte.t("ordner_bilder")
                val hinweis = if (ziel != null)
                    "$meldung\n\n" + Texte.t("gespeichert") + ": $ordner/$name"
                else "$meldung\n\n" + Texte.t("speichern_nein_ohne")
                bericht.text = hinweis
                abschlussDialog(if (ziel != null) Texte.t("ergebnis_bild")
                                else Texte.t("fehler"), hinweis)
            }
        }
    }

    private fun speichere() {
        val bild = fertig ?: return
        speichereUndZeige(bild, Texte.t("ergebnis_bild"))
        if (true) return
        threads.execute {
            val name = "$quelName-bearbeitet.png"
            val werte = ContentValues().apply {
                put(MediaStore.Images.Media.DISPLAY_NAME, name)
                put(MediaStore.Images.Media.MIME_TYPE, "image/png")
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES)
                }
            }
            val ziel = contentResolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, werte)
            ziel?.let { uri ->
                contentResolver.openOutputStream(uri)?.use { strom ->
                    bild.compress(Bitmap.CompressFormat.PNG, 100, strom)
                }
                letzteDatei = uri
                letzterTyp = "image/png"
            }
            runOnUiThread {
                val text = if (ziel != null) String.format(Texte.t("gespeichert_bilder"), name)
                    else Texte.t("speichern_nein_ohne")
                bericht.text = text
                PalettenDialog(this)
                    .setTitle(if (ziel != null) "Gespeichert" else Texte.t("fehler"))
                    .setMessage(text)
                    .setPositiveButton(Texte.t("oeffnen")) { _, _ -> oeffneLetzte() }
                    .setNegativeButton("OK", null)
                    .show()
            }
        }
    }

    override fun onDestroy() {
        erkennung.schliessen()
        threads.shutdown()
        super.onDestroy()
    }
}
