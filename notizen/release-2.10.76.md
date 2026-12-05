# Text schwärzen Plus 2.10.76

## Das Selbstupdate läuft auf Windows durch

Windows kann eine **laufende** `.exe` nicht ersetzen. Bei einer Aktualisierung konnte deshalb
der Installer die alte Datei nicht löschen, brach ab — und der Rücklauf hat das Programm
sogar **entfernt**. Gemessen im Protokoll des Installers:

    Fehler beim Ersetzen einer vorhandenen Datei:
    DeleteFile schlug fehl; Code 5. Zugriff verweigert.
    User canceled the installation process.
    Rolling back changes. … Starting the uninstallation process.

Zwei Änderungen:

- **Das Programm beendet sich selbst**, sobald es den Installer startet. Es wartet nicht
  mehr auf einen Klick auf »Schließen«.
- **Der Neustart wartet auf das Ende des alten Prozesses**, bevor der Installer läuft — und
  startet danach die neue Fassung.

Dazu aus 2.10.75: die Texterkennung im Mac-Paket (Apple Vision) und die hellen Kanten an
den Knöpfen im Tag-Modus.

## Nicht geprüft

- Der durchgehende Selbstupdate von 2.10.76 auf eine noch neuere Fassung läßt sich erst
  prüfen, wenn diese neuere Fassung existiert; geprüft ist der Wächter für sich (Warten auf
  das Prozessende, Installer, Neustart) und der Installer-Lauf an einer laufenden App.
