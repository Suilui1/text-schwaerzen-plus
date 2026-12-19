# Text schwärzen Plus

**Repository ufficiale.** Questo è il repository originale di Text schwärzen Plus, di Suilui1.
L'ultima versione è [v2.10.105 (17 dicembre 2026)](https://github.com/Suilui1/text-schwaerzen-plus/releases/latest).
Altre copie o fork potrebbero essere più vecchi.

[English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · Italiano · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

Oscura il **testo** in immagini, PDF e file di testo — su Windows, Linux, macOS e Android.
Tutto avviene sul dispositivo: nessuna rete, nessun account, nulla viene inviato.
Il nome dice cosa fa: si oscura il *testo* nell'immagine, non l'immagine.

![Text schwärzen Plus](notizen/bilder/social-preview-1280x640.png)

## Scaricare

| Sistema | File |
|---|---|
| Windows | `Text-schwaerzen-Plus-windows-setup.exe` (installer: menu Start, collegamento, disinstallazione) o `.zip` senza installazione |
| macOS | `.pkg` (installa «Text schwärzen Plus.app»), `.dmg` o `-macos-rechner.zip` |
| Linux | `.deb`, `.tar.gz` o `-linux-installer.tar.gz` (usa il Python di sistema) |
| Android | `.apk` — non su Play Store; il dispositivo chiede il permesso una volta |

**Tutte le versioni:** https://github.com/Suilui1/text-schwaerzen-plus/releases/latest — ogni file nasce da un solo percorso di compilazione per i quattro sistemi.

## Cosa sa fare

- **Mirato automaticamente:** indirizzi, telefoni, IBAN, chiavi, intestazioni, formule di saluto, nomi, codici e numeri cliente
- **Tutto:** ogni riga di testo riconosciuta
- **Scelta delle parole:** le parole riconosciute come elenco con caselle; quelle spuntate vengono oscurate — al loro posto esatto nell'immagine, pagina per pagina nel PDF
- **Lotti:** più file in un solo passaggio — un'intensità per tutti, avanzamento file per file
- **Controllo:** dopo l'oscuramento, «Il testo è davvero sparito?» indica se resta testo leggibile
- **Anteprima:** prima dell'oscuramento, vedere quali tipi colpiscono le regole — numeri di telefono, numeri fiscali e partite IVA tedesche comprese
- **Finestra iniziale:** immagine, PDF e testo in tre schede; «Modificati di recente» apre il file nell'applicazione
- **Info:** due link — codice sorgente su GitHub e julius-k.de
- **Segnare a mano:** riquadro, evidenzia, sottolinea, barrato, linea, freccia, ellisse, testo, timbro, sfocatura — colore e spessore scelti, oggetti spostabili e ruotabili con una maniglia
- **Cerca nel PDF:** trova una parola su **tutte** le pagine e oscura ogni occorrenza
- **PDF ricercabile (opzionale):** aggiunge un livello di testo invisibile, così il PDF oscurato resta ricercabile — il testo oscurato non torna
- **Leggere e cercare file di testo:** finestra propria, occorrenze segnate e contate
- **Otto lingue** nell'interfaccia (de, en, fr, es, it, pt, ja, zh)
- **Dopo il salvataggio:** il risultato si apre accanto all'originale — con un pulsante **Apri il risultato** e un promemoria di controllarlo

## Confronto con le alternative

| Criterio | Text schwärzen Plus | Anteprima di Apple | Acrobat Pro | Editor di immagini / online |
|---|---|---|---|---|
| Prezzo e licenza | gratuito, MIT | gratuito (macOS) | 23,99 €/mese | di solito gratuito |
| Rilevamento automatico | OCR e regole: IBAN, indirizzi, numeri di telefono, codici | nessuno (solo a mano) | ricerca e oscuramento per schemi | nessuno (solo a mano) |
| PDF interi e foto | sì, con elenco di parole da spuntare | solo a mano, pagina per pagina | sì, con OCR | senza riconoscimento del testo |
| File di testo (.txt) | sì, visualizzatore proprio | no | no | no |
| Sicurezza (PDF) | alta: le pagine diventano immagini, il testo non si può più copiare | alta, ma solo con lo strumento di oscuramento | alta: il livello di testo viene rimosso | bassa: il testo coperto resta spesso sotto |
| Piattaforme | Windows, Linux, macOS, Android | solo macOS | Windows, macOS | a seconda dello strumento |

Cosa fa meglio: trova le parole con l'OCR e le offre in un elenco da spuntare, oscura un termine di ricerca in un intero PDF e gira su quattro sistemi — senza abbonamento, senza account e senza rete. Dove gli altri sono avanti: Anteprima e Acrobat cancellano solo i passaggi oscurati — il testo rimanente resta testo vero e si può cercare senza errori di riconoscimento. Qui ogni pagina diventa un'immagine; su richiesta l'applicazione aggiunge un livello di testo invisibile dal riconoscimento, così il PDF resta ricercabile, ma il livello può contenere errori di riconoscimento. E senza un account sviluppatore Apple a pagamento, macOS avvisa al primo avvio.

## Perché con i PDF è sicuro

Dipingere riquadri sopra il testo sembra a posto, ma il testo resta sotto e si può selezionare e copiare. Questa applicazione riscrive ogni pagina come immagine. Il risultato non è più ricercabile per impostazione predefinita — è il prezzo della sicurezza, ed è voluto. Su richiesta l'applicazione aggiunge un livello di testo invisibile dal riconoscimento; il PDF resta ricercabile, ma il testo oscurato non torna.

## Limiti, detti apertamente

- Un controllo del risultato resta necessario: i nomi senza indirizzo o numero non vengono riconosciuti con certezza.
- La versione Android non ha ancora tutti gli strumenti della versione desktop.
- Android funziona solo su dispositivi a 64 bit (arm64); i dispositivi a 32 bit non sono più supportati.
- La versione macOS non è firmata né notarizzata (nessun account sviluppatore) — clic destro → Apri al primo avvio.
- Il PDF ricercabile dipende dal riconoscimento del testo; il PDF immagine, sicuro, resta la scelta predefinita.

## Compilare e provare

```
pip install pillow pymupdf pytesseract
# più Tesseract con il file di lingua tedesco (deu.traineddata)
```
I pacchetti Windows e Linux contengono Tesseract; non c'è nulla da installare.
Un solo percorso di compilazione per i quattro sistemi: `.github/workflows/bauen.yml`.

## Come è stato provato

Ogni controllo si nomina e fallisce a voce alta — nessuno stampa soltanto.
- Desktop (macOS, Windows 10, Ubuntu 26.04): dodici serie verdi — ogni pulsante, ogni dialogo, ricerca PDF su tutte le pagine, visore di testo con ricerca, otto lingue, rotazione a 100/25/8/7 %, serie di colori, risultati identici byte per byte e pixel per pixel.
- Android: 14 test strumentati (UIAutomator) su un Galaxy S10 (Android 16) e su un emulatore — tutti verdi.

## Struttura del progetto

| File | Funzione |
|---|---|
| `textschwaerzen/erkennung.py` | riconoscimento del testo con Tesseract, parola per parola con posizione |
| `textschwaerzen/regeln.py` | cosa viene oscurato (indirizzi, nomi, codici …) |
| `textschwaerzen/masken.py` | riempimento dei riquadri |
| `textschwaerzen/pdf.py` | rasterizzazione e riscrittura delle pagine PDF |
| `textschwaerzen/gui.py` | finestre: scelta, elenco di parole, riquadro, avanzamento, vista del testo |
| `textschwaerzen/editor.py` | editor di marcatura: strumenti, zoom, rotazione, ricerca |
| `textschwaerzen/markieren.py` | i segni e come arrivano nell'immagine |
| `textschwaerzen/textdatei.py` | oscurare i file di testo riga per riga |
| `android/` | versione Android (Kotlin) |
| `.github/workflows/bauen.yml` | l'unico percorso di compilazione per i quattro sistemi |

## Riga di comando (per verificare)

```
python -m textschwaerzen --bild photo.png --modus gezielt
python -m textschwaerzen --pdf contract.pdf --modus alles
python -m textschwaerzen --text minutes.txt --modus alles
```

Il risultato si trova accanto all'originale e si chiama `<name>-bearbeitet.<ext>`
(interfaccia tedesca; interfaccia inglese: `<name>-edited.<ext>`).

## Codice e licenza

Codice: https://github.com/Suilui1/text-schwaerzen-plus · Licenza: vedi [LICENSE](LICENSE) · Risposte: [issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)

## Android con Obtainium

La versione Android è allegata a ogni rilascio come **APK**. Se non vuoi passare per Google,
usa [Obtainium](https://github.com/ImranR98/Obtainium): un'applicazione gratuita che legge le
versioni pubblicate su GitHub e tiene l'app aggiornata da lì.

1. Installa **Obtainium** una volta (l'APK dalle sue stesse versioni).
2. Tocca **+** in Obtainium e incolla questo indirizzo:
   `https://github.com/Suilui1/text-schwaerzen-plus`
3. Tocca **Aggiungi**, installa la versione trovata — fatto.

Da quel momento Obtainium segnala ogni nuova versione, la scarica e la installa. L'app è firmata
con una chiave stabile, così l'aggiornamento funziona senza disinstallare.

**Nota:** se sul dispositivo c'è ancora una vecchia versione di prova firmata con un'altra chiave,
va rimossa **una volta**. Obtainium lo dirà durante l'installazione.
