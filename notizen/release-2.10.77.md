# Text schwärzen Plus 2.10.77

## Zwei Ursachen, die zusammen den Update-Fehler ergaben

**Ein zweiter Klick öffnete ein zweites Programm.** Ein Doppelklick auf das Symbol startete
zwei Fenster; da jede Fassung aus zwei Prozessen besteht, sah der Installer am Ende drei
laufende Programme. Jetzt gibt es eine Sperre: Läuft das Programm schon, erscheint nur der
Hinweis »Das Programm läuft bereits« und es öffnet sich nichts Zweites.

**Der Installer bittet Windows ums Schließen — das klappt nicht.** Der Restart-Manager von
Windows kann ein Programm dieser Bauart nicht beenden. Deshalb kam die Meldung »Das Setup
konnte nicht alle Anwendungen automatisch schließen« — und wenn man sie überging, scheiterte
das Ersetzen mit »Zugriff verweigert«. Der Installer beendet das Programm jetzt **selbst**,
bevor er Dateien ersetzt, und startet es danach mit normalen Rechten.

Dazu aus 2.10.76: Das Programm beendet sich beim Selbstupdate selbst, und der Neustart
wartet auf das Prozessende.

## Nicht geprüft

- Der Installer wurde hier nicht ausgeführt (Inno Setup baut nur unter Windows); er wird beim
  Bau übersetzt und die Prüfung des Bau-Auftrags muß durchlaufen.
