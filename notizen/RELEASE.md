# Text schwärzen Plus 2.10.79

## Der Update-Knopf war nicht zu sehen

Wenn eine neue Fassung bereitliegt, zeigt das Programm oben einen Knopf: »Neu: … —
herunterladen«. Der Knopf wurde eingeblendet, aber das Fenster wuchs nicht mit — er lag
unter dem unteren Rand, und von ihm war nur eine dünne Linie zu sehen. Man konnte ihn
nicht anklicken, also auch nicht aktualisieren.

Jetzt zieht das Programm die Fenstergröße nach, sobald der Knopf erscheint. Er steht
vollständig da und läßt sich anklicken.

Gemessen: mit der alten Fassung war der Knopf 4 Pixel hoch (nur die Oberkante) und das
Fenster blieb bei seiner alten Höhe; mit dieser Fassung ist er 28 Pixel hoch und das
Fenster wird um seine Höhe größer.

## Eine frische Fassung bot sich selbst an

Das Programm verglich die neueste Veröffentlichung mit einer fest eingetragenen Kennung,
die sich nie ändert. Deshalb konnte eine gerade installierte Fassung melden, es gebe eine
neuere — und zwar sich selbst. Jetzt vergleicht das Programm mit der Fassung, die wirklich
läuft.

## Unverändert

Texterkennung (Apple Vision auf dem Mac, Tesseract auf Windows und Linux), das Werkzeug
»Schwärzen« mit fester schwarzer Füllung, der Selbsttest als Knopf und über `--selbsttest`,
die Paketquelle für Ubuntu (`apt update && apt upgrade`) und der Weg, den eine neue Fassung
sich selbst einsetzt.

## Nicht geprüft

- Der Klick auf den Knopf in einer installierten Fassung wurde nicht durchgeführt; geprüft
  ist der Einbau mit dem Programmcode der 2.10.77 an einem neutralen Ziel.
- Android: bleibt unverändert; nicht auf einem echten Gerät geprüft.
