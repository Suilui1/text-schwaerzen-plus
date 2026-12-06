# Text schwärzen Plus 2.10.83

## Das Herunterladen einer neuen Fassung ging nicht

Beim Prüfen auf eine neue Fassung erschien auf dem Mac:

    Das Holen ist gescheitert: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED]
    certificate verify failed: unable to get local issuer certificate>

Die **Abfrage** nach der neuesten Fassung hatte die mitgelieferte Zertifikatsliste
benutzt, das **Herunterladen** nicht. Im gepackten Programm fehlt der Zertifikatsspeicher
des Systems — deshalb brach der Download ab, und das Programm bot nur noch »Seite im
Browser« an.

Jetzt benutzt auch der Download die mitgelieferte Liste (`certifi`). Geprüft wird weiter
streng — es wird nur ein anderer Speicher benutzt, keine Prüfung abgeschaltet.

## Was das für Sie bedeutet

Wer noch eine ältere Fassung hat, bekommt das Update möglicherweise **nicht** über den
Knopf im Programm, sondern muß einmal die Datei von der Veröffentlichungsseite nehmen und
installieren. Danach läuft das Aktualisieren wieder wie gewohnt.

## Geprüft

Ein echter Download über den neuen Weg im Quelltext-Lauf: 84 952 Bytes, vollständig.
Im Paket liegt die Zertifikatsliste bei (der Selbsttest meldet »Zertifikate vorhanden«).
Der Klick auf »Aktualisieren« in einer installierten Fassung wurde nicht ausgeführt — dafür
müßte eine neuere Fassung bereitliegen.

## Unverändert

Beide Mac-Apps (Apple Silicon und Intel), die Windows-Korrektur aus 2.10.82 und alles
andere.
