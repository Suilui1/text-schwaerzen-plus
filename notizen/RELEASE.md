# Text schwärzen Plus 2.10.81

## Wieder zwei Apps im Mac-Paket — auch für Intel

Bis 2.10.73 lagen im DMG zwei Apps: eine für Macs mit M-Chip, eine für Macs mit Intel-
Prozessor. Danach wurde nur noch auf einem Apple-Silicon-Rechner gebaut, und im Image lag
eine einzige App — auf einem Intel-Mac ließ sich die Fassung damit nicht starten.

Jetzt sind wieder beide darin, im DMG wie im PKG:

    Text schwärzen Plus (Apple Silicon).app     für M1/M2/M3/M4
    Text schwärzen Plus (Intel).app             für Intel-Macs

Welcher Mac es ist: Apfelmenü → »Über diesen Mac«. Steht dort »Chip: Apple M…«, die erste;
steht dort »Prozessor: Intel«, die zweite. Die Anleitung im Image sagt es noch einmal.

## Geprüft

Beide Apps wurden gebaut und einzeln gestartet: der Selbsttest meldet bei beiden
»alles in Ordnung« (Fassung, Bauart, Texterkennung, Schwärzen, Bildbibliothek, PDF,
Zertifikate). Dieselbe Testdatei ergibt bei beiden **dasselbe** geschwärzte Bild.
Das DMG enthält nachweislich beide Apps mit den richtigen Architekturen (arm64 und
x86_64), samt »Programme«-Verknüpfung und Anleitung.

## Unverändert

Alles andere: Texterkennung, das Schwärzen, der Selbsttest, die acht Sprachen und die
Wege, sich selbst zu aktualisieren.
