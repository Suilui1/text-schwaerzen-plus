package de.juliusk.textschwaerzen

import android.content.ContentValues
import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import android.os.Build
import android.provider.MediaStore
import android.os.Environment

/**
 * Mehrere Dateien in einem Lauf schwärzen (14.12.2026).
 *
 * Anlaß (Julius): »bau das für android, DAU gerecht«. Die Rechner-Fassung hat den
 * Stapel; Android wählte bisher jede Datei einzeln. Hier liegt der Ablauf ohne
 * Oberfläche — die Activity fragt EINMAL nach der Stärke, zeigt den Fortschritt und
 * die Zusammenfassung. So ist es auch ohne Gerät prüfbar (StapelTest).
 */
object Stapel {

    data class Erfolg(val art: String, val uri: Uri, val verlaufName: String)

    data class Ergebnis(
        val erfolgreich: Int,
        val fehler: List<String>,
        val dateien: List<Erfolg>,
        val gesamt: Int
    )

    private fun vollerName(context: Context, uri: Uri): String {
        var name = "datei"
        try {
            context.contentResolver.query(uri, null, null, null, null)?.use { zeiger ->
                val spalte = zeiger.getColumnIndex(android.provider.OpenableColumns.DISPLAY_NAME)
                if (spalte >= 0 && zeiger.moveToFirst()) {
                    name = zeiger.getString(spalte) ?: name
                }
            }
        } catch (_: Exception) {
        }
        return name
    }

    private fun istPdf(context: Context, uri: Uri): Boolean = try {
        context.contentResolver.openInputStream(uri)?.use { strom ->
            val kopf = ByteArray(4)
            strom.read(kopf) == 4 && String(kopf) == "%PDF"
        } ?: false
    } catch (_: Exception) {
        false
    }

    /** Verarbeitet alle URIs nacheinander. Wirft nicht; Fehler stehen im Ergebnis. */
    fun verarbeite(
        context: Context,
        uris: List<Uri>,
        erkennung: Erkennung,
        modus: String,
        stand: ((Int, Int, String) -> Unit)? = null
    ): Ergebnis {
        var erfolgreich = 0
        val fehler = mutableListOf<String>()
        val dateien = mutableListOf<Erfolg>()
        for ((stelle, uri) in uris.withIndex()) {
            val voll = vollerName(context, uri)
            val name = voll.substringBeforeLast('.')
            val endung = voll.substringAfterLast('.', "").lowercase()
            val typ = try {
                (context.contentResolver.getType(uri) ?: "").lowercase()
            } catch (_: Exception) {
                ""
            }
            stand?.invoke(stelle + 1, uris.size, name)
            try {
                when {
                    istPdf(context, uri) -> {
                        val e = PdfVerarbeitung.verarbeite(context, uri, erkennung, modus, name)
                        if (e.fehler.isNotEmpty() || e.datei == null) {
                            fehler.add(name + ": " + e.fehler.ifEmpty { Texte.t("nicht_gespeichert") })
                        } else {
                            dateien.add(Erfolg("pdf-aus", e.datei, name + "-bearbeitet"))
                            erfolgreich++
                        }
                    }
                    typ.startsWith("text/") ||
                        endung in setOf("txt", "csv", "log", "md") -> {
                        val e = TextVerarbeitung.verarbeite(context, uri, modus, name)
                        if (e.fehler.isNotEmpty() || e.datei == null) {
                            fehler.add(name + ": " + e.fehler.ifEmpty { Texte.t("nicht_gespeichert") })
                        } else {
                            dateien.add(Erfolg("text-aus", e.datei, name + "-bearbeitet"))
                            erfolgreich++
                        }
                    }
                    else -> {
                        val bild: Bitmap? = try {
                            context.contentResolver.openInputStream(uri)?.use {
                                BitmapFactory.decodeStream(it)
                            }
                        } catch (_: Exception) {
                            null
                        }
                        if (bild == null) {
                            fehler.add(name + ": " + Texte.t("bild_nicht_lesbar"))
                        } else {
                            val e = schwaerzen(bild, erkennung, modus)
                            val zielName = "$name-bearbeitet.png"
                            val ziel = bildInGalerie(context, e.bild, zielName)
                            if (ziel == null) {
                                fehler.add(name + ": " + Texte.t("speichern_nein_ohne"))
                            } else {
                                dateien.add(Erfolg("bild-aus", ziel, zielName))
                                erfolgreich++
                            }
                        }
                    }
                }
            } catch (t: Throwable) {
                fehler.add(name + ": " + (t.message ?: t.javaClass.simpleName))
            }
        }
        return Ergebnis(erfolgreich, fehler, dateien, uris.size)
    }

    /** Schreibt ein gestapeltes Bild als PNG in die Galerie. */
    private fun bildInGalerie(context: Context, bild: Bitmap, name: String): Uri? {
        return try {
            val werte = ContentValues().apply {
                put(MediaStore.MediaColumns.DISPLAY_NAME, name)
                put(MediaStore.MediaColumns.MIME_TYPE, "image/png")
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_PICTURES)
                }
            }
            val ziel = context.contentResolver.insert(
                MediaStore.Images.Media.EXTERNAL_CONTENT_URI, werte)
            if (ziel != null) {
                context.contentResolver.openOutputStream(ziel)?.use {
                    bild.compress(Bitmap.CompressFormat.PNG, 100, it)
                }
            }
            ziel
        } catch (_: Throwable) {
            null
        }
    }
}
