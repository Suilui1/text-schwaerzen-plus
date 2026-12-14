"""Einzeltests für die Erkennungsregeln (pytest).

Anlaß 3.12.2026: Bis hierher gab es nur Prüfskripte, die ein ganzes Programm fahren. Sie
finden Fehler, die beim Ausführen auffallen — aber nicht die stille Änderung einer Regel.
Diese Tests prüfen die Regeln selbst, Zeile für Zeile, in Sekunden.

Aufruf:  python -m pytest tests/test_regeln.py -q
"""
from __future__ import annotations

import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WURZEL))

from textschwaerzen import regeln  # noqa: E402


class TestModi:
    """Die vier Modi müssen sich klar unterscheiden."""

    def test_alles_schwaerzt_jede_zeile(self):
        assert regeln.treffer("Der Himmel ist blau.", "alles") == ["alles"]

    def test_bereich_schwaerzt_alles_ausserhalb(self):
        assert regeln.treffer("Der Himmel ist blau.", "bereich") == ["ausserhalb"]

    def test_unbekannter_modus_schwaerzt_nichts(self):
        assert regeln.treffer("max@example.com", "irgendwas") == []


class TestGezielt:
    """»gezielt« erkennt Geheimnisse und lässt harmlosen Text stehen."""

    def test_harmlose_zeile_bleibt_stehen(self):
        assert regeln.treffer("Der Himmel ist blau.", "gezielt") == []

    def test_mailadresse(self):
        assert "mail" in regeln.treffer("Schreiben an max@example.com", "gezielt")

    def test_iban(self):
        assert "iban" in regeln.treffer("IBAN DE89 3704 0044 0532 0130 00", "gezielt")

    def test_telefonnummer(self):
        assert "telefon" in regeln.treffer("Tel. 030 1234567", "gezielt")

    def test_ust_id(self):
        assert "steuernummer" in regeln.treffer("USt-IdNr.: DE123456789", "gezielt")

    def test_steuernummer_mit_schraegstrichen(self):
        assert "steuernummer" in regeln.treffer("Steuernummer 12/345/67890", "gezielt")

    def test_kurze_de_nummer_ist_keine_steuernummer(self):
        assert "steuernummer" not in regeln.treffer("DE12345", "gezielt")

    def test_strasse_und_hausnummer(self):
        arten = regeln.treffer("Musterweg 12", "gezielt")
        assert any(a in arten for a in ("strasse", "adresse"))

    def test_firmenzeile_wird_mitgeschwaerzt(self):
        """Bewußt: Was wie ein Name aussieht, wird geschwärzt — lieber zuviel als zuwenig.

        Die Regel kann eine Firma nicht von einem Namen unterscheiden (beides großgeschrieben,
        keine Ziffern). Über-Schwärzen ist bei einem Schwärzungswerkzeug die sichere Seite.
        """
        assert "name" in regeln.treffer("BEISPIEL HANDEL GMBH", "gezielt")


class TestNamensregeln:
    """Die drei Helfer, die entscheiden, ob eine Zeile wie ein Name aussieht."""

    def test_name_mit_zwei_worten(self):
        assert regeln.sieht_nach_name_aus("Max Mustermann") is True

    def test_mailadresse_ist_kein_name(self):
        assert regeln.sieht_nach_name_aus("Max Mustermann max@example.com") is False

    def test_ziffern_schliessen_name_aus(self):
        assert regeln.sieht_nach_name_aus("Max Mustermann 2") is False

    def test_kleingeschriebener_name_wird_erkannt(self):
        """Tesseract verschmilzt Zeilen; kleingeschriebene Namen müssen trotzdem auffallen."""
        assert regeln.sieht_nach_kleinem_namen_aus("julius krause") is True

    def test_kleiner_name_mit_ziffer_ist_keiner(self):
        assert regeln.sieht_nach_kleinem_namen_aus("julius krause 42") is False

    def test_kleiner_name_mitten_in_der_zeile(self):
        assert regeln.enthaelt_kleinen_namen("AB 14:00 julius krause") is True


class TestBezeichnung:
    """Die Anzeige der Art darf nie leer sein."""

    def test_bekannter_schluessel(self):
        assert regeln.bezeichnung("mail", "de")

    def test_unbekannter_schluessel_gibt_sich_selbst_zurueck(self):
        assert regeln.bezeichnung("gibtsnicht", "de") == "gibtsnicht"

    def test_unbekannte_sprache_faellt_auf_deutsch(self):
        assert regeln.bezeichnung("mail", "xx") == regeln.bezeichnung("mail", "de")
