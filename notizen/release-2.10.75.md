# Text schwärzen Plus 2.10.75

## Zwei Fehler aus 2.10.74

**Die Texterkennung fehlte auf dem Mac.** Der Selbsttest meldete »Texterkennung fehlt
(weder Tesseract noch der Vision-Helfer)«. Die Ursache lag im Bauweg: Das Programm bringt
für macOS einen eigenen Helfer mit (Apple Vision), aber der Bau hat ihn nicht mitgenommen —
er stand nur in der Bauvorlage, die der Automat nicht benutzt. Jetzt wird er ausdrücklich
mitgepackt. Nachgewiesen: ohne Tesseract im System meldet der Selbsttest
»Texterkennung: Apple Vision« — vorher an derselben Stelle »fehlt«.

**Helle Kanten an den Knöpfen im Tag-Modus.** Der Schließen-Dialog nahm den
Systemhintergrund, die Knöpfe malten ihre Ecken aber mit der Farbe des Programms — im
hellen Modus sah man deshalb einen hellen Rand um jeden Knopf. Jetzt nimmt der Knopf die
Farbe seines Untergrunds.

## Nicht geprüft

- Der Bau auf einem Rechner **ohne** Homebrew-Tesseract wurde nachgestellt (Pfad ohne
  Tesseract); ein frischer Mac ohne Entwicklerwerkzeuge wurde nicht getestet.
