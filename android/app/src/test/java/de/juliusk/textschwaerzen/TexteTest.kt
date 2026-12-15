package de.juliusk.textschwaerzen

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Prüft die Sprachtabellen ohne Gerät.
 *
 * Anlaß 1.12.2026 (Julius): »teste du alle versionen mit allen … tools auf fehler«.
 * Der Fehler vom 30.11.2026 war ein Vertauschen der Tafeln beim Einfügen — genau den
 * findet ein Vergleich der Schlüsselmengen. Zusätzlich: kein Text darf leer sein und
 * die Platzhalter (»%s«, »%1\$s«) müssen in jeder Sprache gleich oft vorkommen.
 */
class TexteTest {

    @Test
    fun alleSprachenHabenDieselbenSchluessel() {
        val fehlend = Texte.fehlendeSchluessel()
        assertTrue("Tafeln weichen ab: $fehlend", fehlend.all { it.value.isEmpty() })
    }

    @Test
    fun keineSpracheHatLeereTexte() {
        val leer = mutableListOf<String>()
        for ((sprache, schluessel) in Texte.schluesselJeSprache()) {
            for (k in schluessel) {
                if (Texte.t(k).isBlank()) leer += "$sprache:$k"
            }
        }
        assertTrue("leere Texte: $leer", leer.isEmpty())
    }

    @Test
    fun platzhalterStimmenUeberein() {
        // Ein »%s« in der deutschen Fassung muß in JEDER Sprache vorkommen, sonst
        // verschwindet der eingesetzte Wert (oder die App wirft beim Formatieren).
        fun zahl(text: String) = Regex("%\\d?\\$?s").findAll(text).count()
        val abweichend = mutableListOf<String>()
        val tafeln = Texte.texteJeSprache()
        for ((schluessel, wert) in tafeln["de"].orEmpty()) {
            val soll = zahl(wert)
            if (soll == 0) continue
            for ((sprache, tafel) in tafeln) {
                val ist = tafel[schluessel]?.let(::zahl) ?: 0
                if (ist != soll) abweichend += "$sprache:$schluessel ($ist statt $soll)"
            }
        }
        assertTrue("Platzhalter weichen ab: $abweichend", abweichend.isEmpty())
    }

    @Test
    fun sprachenListeIstVollstaendig() {
        assertEquals(8, Texte.SPRACHEN.size)
        assertEquals(Texte.SPRACHEN.toSet(), Texte.schluesselJeSprache().keys)
    }

    @Test
    fun stilnamenSindInAllenSprachenUebersetzt() {
        val alt = Texte.gewaehlt
        try {
            for (sprache in Texte.SPRACHEN.filter { it != "de" }) {
                Texte.gewaehlt = sprache
                assertNotEquals("$sprache: Klassisch (ruhig)",
                    "Klassisch (ruhig)", Darstellung.Stil.KLASSISCH.anzeige)
                assertNotEquals("$sprache: Weich (stark gerundet)",
                    "Weich (stark gerundet)", Darstellung.Stil.WEICH.anzeige)
                assertNotEquals("$sprache: Farbig (Akzentflächen, kräftige Knöpfe)",
                    "Farbig (Akzentflächen, kräftige Knöpfe)", Darstellung.Stil.FARBIG.anzeige)
            }
        } finally {
            Texte.gewaehlt = alt
        }
    }
}
