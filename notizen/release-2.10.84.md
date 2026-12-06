# Text schwärzen Plus 2.10.84

## Das Update unter Windows läuft jetzt ohne Fehlerkasten und ohne schwarzes Fenster

Beim Update von 2.10.82 auf 2.10.83 erschien wieder:

    "…\Text schwärzen Plus\Text schwärzen Plus.exe" konnte nicht gefunden werden.

Der Grund: In der kleinen Warteschleife, die nach dem Installer das Programm wieder
startet, stand der Pfad mit **ä**. Windows liest solche Stapeldateien in seiner alten
Zeichencodepage — aus „schwärzen" wurde „schwÃ¤rzen", und diesen Pfad gibt es nicht. Ein
Umschalten der Codepage *innerhalb* der Datei half nicht.

Jetzt steht der Pfad **gar nicht mehr** in der Datei: Sie führt nur noch den Installer
aus, und der Installer startet das Programm selbst — er kennt seinen Pfad.

Außerdem lief diese Datei in einem **schwarzen Konsolenfenster**, das während des ganzen
Updates offen blieb. Sie wird jetzt unsichtbar gestartet.

## Geprüft

Die Datei enthält keinen Pfad mit Umlaut mehr (nur den Installer-Aufruf), und der
Startbefehl blendet das Fenster aus. Auf einem echten Windows-Rechner wird das mit dieser
Fassung nachgeprüft.

## Unverändert

Beide Mac-Apps (Apple Silicon und Intel), die Zertifikatskorrektur aus 2.10.83 und alles
andere.
