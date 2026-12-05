# Text schwärzen Plus 2.10.78

## Das Programm macht sich selbst Platz

Auf dem Mac holt das Programm die neue Fassung und setzt sie selbst ein: Es hängt die DMG
still ein, kopiert die App an ihren Platz und startet neu. Gelingt das nicht — etwa weil
sich die DMG nicht einhängen lässt —, öffnet sich die DMG im Finder. Bisher lief das
Programm dabei weiter, und wer die neue Fassung dann nach »Programme« ziehen wollte, bekam
ein Hindernis: die App war in Gebrauch.

Jetzt schließt sich das Programm in diesem Fall von selbst und sagt es vorher. Die neue
Fassung lässt sich danach ohne Hindernis einsetzen und aus »Programme« starten. Der stille
Weg bleibt der erste; der Weg über den Finder ist nur der Rückfall.

## Unverändert

Texterkennung (Apple Vision auf dem Mac, Tesseract auf Windows und Linux), das Werkzeug
»Schwärzen« mit fester schwarzer Füllung, der Selbsttest als Knopf und über `--selbsttest`,
sowie die Paketquelle für Ubuntu (`apt update && apt upgrade`).

## Nicht geprüft

- Der Rückfallweg über den Finder wurde nicht ausgelöst — er tritt nur auf, wenn das stille
  Einhängen scheitert.
- Android: nicht auf einem echten Gerät (nur Emulator).
