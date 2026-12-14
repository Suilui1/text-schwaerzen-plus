package de.juliusk.textschwaerzen

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import com.google.android.gms.tasks.Tasks
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.barcode.BarcodeScannerOptions
import com.google.mlkit.vision.barcode.BarcodeScanning
import com.google.mlkit.vision.barcode.common.Barcode
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.chinese.ChineseTextRecognizerOptions
import com.google.mlkit.vision.text.devanagari.DevanagariTextRecognizerOptions
import com.google.mlkit.vision.text.japanese.JapaneseTextRecognizerOptions
import com.google.mlkit.vision.text.korean.KoreanTextRecognizerOptions
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import java.util.concurrent.TimeUnit

/**
 * Texterkennung auf dem Gerät — mit ML Kit (mitgeliefertes Modell, arbeitet offline).
 *
 * Warum nicht Tesseract (24.11.2026): auf Julius' Handy meldete tess-two beim Start
 * „init fehlgeschlagen", der Selbsttest fand 0 Wörter. ML Kit bringt sein Modell im
 * Programm mit und braucht weder Play-Dienste noch eine Sprachdatei.
 */
class Erkennung(private val context: android.content.Context) {

    /** Schriftsystem; ML Kit kennt genau diese fünf (Latein, Chinesisch, Japanisch,
     *  Koreanisch, Devanagari). Kyrillisch, Griechisch, Arabisch kann es nicht. */
    enum class Schrift(val anzeige: String) {
        LATEINISCH("Lateinisch (deutsch, englisch, romanische Sprachen)"),
        CHINESISCH("Chinesisch"),
        JAPANISCH("Japanisch"),
        KOREANISCH("Koreanisch"),
        DEVANAGARI("Devanagari (Hindi u.a.)");

        fun anzeigeText(): String = when (this) {
            LATEINISCH -> Texte.t("schrift_lateinisch")
            CHINESISCH -> Texte.t("schrift_chinesisch")
            JAPANISCH -> Texte.t("schrift_japanisch")
            KOREANISCH -> Texte.t("schrift_koreanisch")
            DEVANAGARI -> Texte.t("schrift_devanagari")
        }
    }

    var schrift: Schrift = Schrift.LATEINISCH

    private var erkennerAktuell: com.google.mlkit.vision.text.TextRecognizer? = null

    private fun erkenner(): com.google.mlkit.vision.text.TextRecognizer {
        val vorhanden = erkennerAktuell
        if (vorhanden != null) return vorhanden
        val neu = when (schrift) {
            Schrift.LATEINISCH -> TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
            Schrift.CHINESISCH -> TextRecognition.getClient(ChineseTextRecognizerOptions.Builder().build())
            Schrift.JAPANISCH -> TextRecognition.getClient(JapaneseTextRecognizerOptions.Builder().build())
            Schrift.KOREANISCH -> TextRecognition.getClient(KoreanTextRecognizerOptions.Builder().build())
            Schrift.DEVANAGARI -> TextRecognition.getClient(DevanagariTextRecognizerOptions.Builder().build())
        }
        erkennerAktuell = neu
        return neu
    }

    /** Schrift wechseln: der alte Erkenner wird freigegeben. */
    fun setzeSchrift(neu: Schrift) {
        if (neu == schrift && erkennerAktuell != null) return
        erkennerAktuell?.close()
        erkennerAktuell = null
        schrift = neu
    }

    var zustand: String = Texte.t("st_zustand_bereit")
        private set

    data class Wort(val text: String, val links: Int, val oben: Int, val rechts: Int, val unten: Int)

    private val codeErkenner by lazy {
        BarcodeScanning.getClient(
            BarcodeScannerOptions.Builder()
                .setBarcodeFormats(Barcode.FORMAT_QR_CODE, Barcode.FORMAT_CODE_128,
                                   Barcode.FORMAT_EAN_13, Barcode.FORMAT_CODE_39,
                                   Barcode.FORMAT_PDF417, Barcode.FORMAT_DATA_MATRIX)
                .build()
        )
    }

    /** QR- und Strichcodes: Kästen, die mitgeschwärzt werden müssen. */
    fun barcodeScannen(bild: Bitmap): List<android.graphics.Rect> {
        val eingabe = InputImage.fromBitmap(bild, 0)
        // process() liefert direkt eine Liste von Barcode-Objekten (kein .barcodes-Feld)
        val treffer: List<Barcode> = try {
            Tasks.await(codeErkenner.process(eingabe), 60, TimeUnit.SECONDS)
        } catch (fehler: Throwable) {
            return emptyList()
        }
        return treffer.mapNotNull { it.boundingBox }
    }

    /** Alle Wörter eines Bildes mit ihrer Lage. */
    fun woerter(bild: Bitmap): List<Wort> {
        val eingabe = InputImage.fromBitmap(bild, 0)
        val ergebnis = try {
            Tasks.await(erkenner().process(eingabe), 60, TimeUnit.SECONDS)
        } catch (fehler: Throwable) {
            zustand = String.format(Texte.t("st_zustand_fehler"), fehler.javaClass.simpleName, fehler.message)
            return emptyList()
        }
        val liste = mutableListOf<Wort>()
        for (block in ergebnis.textBlocks) {
            for (zeile in block.lines) {
                for (element in zeile.elements) {
                    val kasten = element.boundingBox ?: continue
                    val text = element.text.trim()
                    if (text.isNotEmpty()) {
                        liste.add(Wort(text, kasten.left, kasten.top, kasten.right, kasten.bottom))
                    }
                }
            }
        }
        zustand = String.format(Texte.t("st_zustand_woerter"), liste.size)
        return liste
    }

    fun schliessen() {
        erkennerAktuell?.close()
        erkennerAktuell = null
    }
}

data class SchwaeerzErgebnis(val bild: Bitmap, val zaehler: Map<String, Int>, val woerter: Int)

/** Schwärzt je nach Modus: passende Zeilen oder alle. */
/**
 * Schwärzt Text im Bild.
 *
 * `worte` gilt nur bei `modus == "worte"`: dann werden genau diese Wörter geschwärzt —
 * wie in der Mac-Fassung („Nur markierte Wörter"). Anlaß (27.11.2026): Julius' Wunsch,
 * daß alle Fassungen die Funktionen der Mac-Fassung haben; auf Android fehlte sie.
 */
/**
 * Der Kasten einer Zeile: vom linken Rand des ersten bis zum rechten Rand des letzten Worts,
 * mit Rand nach allen Seiten. Herausgelöst am 29.11.2026, damit die Prüfung ihn messen kann —
 * vorher stand die Rechnung mitten in der Zeichenschleife und war nicht prüfbar.
 */
data class Kasten(val links: Int, val oben: Int, val rechts: Int, val unten: Int)

fun zeilenRahmen(zeile: List<Erkennung.Wort>): Kasten? {
    if (zeile.isEmpty()) return null
    val hoehe = (zeile.maxOf { it.unten } - zeile.minOf { it.oben }).coerceAtLeast(1)
    val rand = randFuer(hoehe)
    return Kasten(
        zeile.minOf { it.links } - rand,
        zeile.minOf { it.oben } - rand,
        zeile.maxOf { it.rechts } + rand,
        zeile.maxOf { it.unten } + rand
    )
}

/** Rand um einen Kasten: ein Sechstel der Zeilenhöhe, mindestens 4 Pixel. */
fun randFuer(hoehe: Int): Int = (hoehe / 6).coerceAtLeast(4)

fun schwaerzen(bild: Bitmap, erkennung: Erkennung, modus: String,
               worte: Set<String> = emptySet()): SchwaeerzErgebnis {
    val kopie = bild.copy(Bitmap.Config.ARGB_8888, true)
    val zeichner = Canvas(kopie)
    val stift = Paint().apply { color = Color.BLACK; style = Paint.Style.FILL }

    val woerter = erkennung.woerter(bild)
    val zaehler = mutableMapOf<String, Int>()

    // Wörter zu Zeilen bündeln (ähnliche Oberkante) — die Regeln arbeiten auf Zeilen.
    val zeilen = mutableListOf<MutableList<Erkennung.Wort>>()
    for (wort in woerter) {
        val passende = zeilen.firstOrNull { zeile ->
            val erstes = zeile.first()
            Math.abs(erstes.oben - wort.oben) < (erstes.unten - erstes.oben + 4) / 2
        }
        if (passende != null) passende.add(wort) else zeilen.add(mutableListOf(wort))
    }

    // Codes immer mitschwaerzen — sie enthalten dieselben Daten als Bild.
    var codeZahl = 0
    for (kasten in erkennung.barcodeScannen(bild)) {
        zeichner.drawRect((kasten.left - 4).toFloat(), (kasten.top - 4).toFloat(),
                          (kasten.right + 4).toFloat(), (kasten.bottom + 4).toFloat(), stift)
        codeZahl++
    }
    if (codeZahl > 0) zaehler["barcode"] = codeZahl

    if (modus == "worte") {
        // Nur die angekreuzten Wörter — Wort für Wort, nicht zeilenweise.
        val gesucht = worte.map { it.trim().lowercase() }.filter { it.isNotEmpty() }.toSet()
        var treffer = 0
        for (wort in woerter) {
            if (wort.text.trim().lowercase() !in gesucht) continue
            val r = randFuer((wort.unten - wort.oben).coerceAtLeast(1))
            zeichner.drawRect(
                (wort.links - r).toFloat(), (wort.oben - r).toFloat(),
                (wort.rechts + r).toFloat(), (wort.unten + r).toFloat(), stift
            )
            treffer++
        }
        if (treffer > 0) zaehler["wort"] = treffer
    } else {
        for (zeile in zeilen) {
            val text = zeile.joinToString(" ") { it.text }
            val arten = Regeln.treffer(text, modus)
            if (arten.isEmpty()) continue
            // EIN Kasten je Zeile statt je Wort (29.11.2026, im Emulator gesehen):
            // Bei Wort-Kästen blieben die Zwischenräume weiß, und Buchstaben, die die
            // Texterkennung nicht zum Wort zählte (z. B. ein „s" am Wortrand), standen
            // weiter lesbar da.
            val rahmen = zeilenRahmen(zeile) ?: continue
            zeichner.drawRect(rahmen.links.toFloat(), rahmen.oben.toFloat(),
                              rahmen.rechts.toFloat(), rahmen.unten.toFloat(), stift)
            for (art in arten) zaehler[art] = (zaehler[art] ?: 0) + 1
        }
    }
    return SchwaeerzErgebnis(kopie, zaehler, woerter.size)
}
