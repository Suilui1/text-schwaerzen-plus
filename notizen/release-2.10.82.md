# Text schwärzen Plus 2.10.82

## Kein Windows-Fehlerkasten mehr nach dem Update

Beim Update von 2.10.80 auf 2.10.81 erschien unter Windows ein Kasten:

    "C:\…\Text schwärzen Plus\Text schwärzen Plus.exe" konnte nicht gefunden werden.

Schuld war das kleine Warteskript, das nach dem Installer das Programm wieder startet.
Darin steht der Pfad mit **ä** (»Text schwärzen«). Das Skript wurde als UTF-8 geschrieben,
Windows liest Stapeldateien aber in seiner alten Zeichentabelle — aus »schwärzen« wurde
»schwÃ¤rzen«, und diesen Pfad gibt es nicht.

Jetzt schaltet das Skript zuerst auf UTF-8 (`chcp 65001`) und liest den Pfad damit richtig.
Zusätzlich wartet es bis zu einer Minute, bis die Programmdatei nach der Installation
wirklich da ist. Fehlt sie dann immer noch, passiert **nichts** — lieber kein Start als ein
Fehlerkasten.

## Geprüft

Das Skript wurde erzeugt und gelesen: Es wartet auf das Programmende, startet den
Installer, wartet auf die neue Datei und startet sie — mit richtigem Pfad und
Selbstlöschung. Ausgeführt wurde es hier nicht (dafür braucht es Windows).

## Unverändert

Beide Mac-Apps (Apple Silicon und Intel), alles andere aus 2.10.81.
