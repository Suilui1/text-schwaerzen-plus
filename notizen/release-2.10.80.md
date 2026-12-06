# Text schwärzen Plus 2.10.80

## Beide Knöpfe tun dasselbe

Im Info-Fenster gibt es »Auf Update prüfen«. Der Knopf fragte »Jetzt herunterladen und
installieren?« — und öffnete dann nur die Veröffentlichungsseite im Browser. Wer »Ja«
sagte, mußte also von Hand weitermachen: Datei herunterladen, App in den Ordner ziehen,
alte ersetzen.

Jetzt geht dieser Knopf denselben Weg wie der Hinweis oben im Fenster: Er holt die Fassung,
setzt sie ein und startet das Programm neu. Der Browser bleibt nur der Ausweg, wenn die
Abfrage bei GitHub scheitert.

Damit gibt es zwei Wege zum selben Ziel — der eine oben im Fenster, wenn eine neue Fassung
bereitliegt, der andere im Info-Fenster, wenn man selbst nachsehen will.

## Unverändert

Texterkennung (Apple Vision auf dem Mac, Tesseract auf Windows und Linux), das Werkzeug
»Schwärzen« mit fester schwarzer Füllung, der Selbsttest als Knopf und über `--selbsttest`,
die Paketquelle für Ubuntu (`apt update && apt upgrade`) und Android (unverändert).

## Nicht geprüft

- Der Klick im gebauten Programm wurde nicht ausgeführt. Geprüft ist die Verdrahtung in
  drei Fällen (neue Fassung und »Ja«, neue Fassung und »Nein«, eigene Fassung) und der
  Einbau mit dem Programmcode der 2.10.77 an einem neutralen Ziel.
