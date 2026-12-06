# Text schwärzen Plus 2.10.84

## Windows: Installation und Update laufen ohne Administratorrechte

Beim Update von 2.10.82 auf 2.10.83 erschien wieder:

    "…\Text schwärzen Plus\Text schwärzen Plus.exe" konnte nicht gefunden werden.

Und beim Start des Setups vom USB-Stick kam:

    Code 5 — Zugriff verweigert

**Beides hatte dieselbe Wurzel.** Die kleine Warteschleife, die nach dem Installer das
Programm wieder startet, enthielt den Pfad mit **ä** — Windows liest solche Stapeldateien in
seiner alten Zeichencodepage, und aus „schwärzen" wird „schwÃ¤rzen". Ein Umschalten der
Codepage *innerhalb* der Datei half nicht.

Jetzt steht der Pfad **gar nicht mehr** darin: Die Datei führt nur den Installer aus, und der
Installer startet das Programm selbst.

Zweite Ursache: Das Setup fragte, ob es „für alle Benutzer" installieren soll. Dieser Weg
verlangt Administratorrechte — ohne sie endete er mit „Code 5". Die Abfrage ist entfernt.
Installiert wird für den angemeldeten Benutzer, ohne Rückfrage und ohne Rechte.

Dazu: Läuft das Programm noch, während das Setup startet, sagt das Setup jetzt in einem Satz
Bescheid, statt „Code 5" zu melden. Und das Programm wird nie mit erhöhten Rechten gestartet —
sonst könnte ein normales Setup es nicht mehr schließen.

Das schwarze Konsolenfenster beim Selbstupdate ist ebenfalls weg.

## Geprüft

Auf einem echten Windows-Rechner mit den Rechten eines normalen Doppelklicks
(„User privileges: None"):

- Installation: erfolgreich
- Programm startet danach von selbst: ja
- Fassung laut Windows: 2.10.84
- Wird das Programm beim Start des Setups noch ausgeführt, erscheint der klare Hinweis
  statt „Code 5".

## Unverändert

Beide Mac-Apps (Apple Silicon und Intel), die Zertifikatskorrektur aus 2.10.83 und alles
andere.
