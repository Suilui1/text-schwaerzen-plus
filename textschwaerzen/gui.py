"""Die Oberfläche (Tkinter) — Auswahl, Wortliste, Rahmen, Fortschritt.

Tkinter statt Qt: es steckt in Python schon drin, ist auf Windows, Linux und macOS gleich
und macht das spätere Paket klein.
"""
from __future__ import annotations

import json
import queue
import threading
import tkinter as tk
import urllib.request
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from . import einstellungen, namen, regeln
from .einstellungen import lade_einstellungen, speichere_einstellungen, ziel_pfad
from .erkennung import erkenne_worte
from .masken import schwaeze_datei
from .pdf import schwaeze_pdf

# Namen der Oberflächensprachen — so, wie sie sich selbst nennen.
SPRACHNAMEN = {
    "de": "Deutsch", "en": "English", "fr": "Français", "es": "Español",
    "it": "Italiano", "pt": "Português", "ja": "日本語", "zh": "中文",
}

TEXTE = {
    "de": {
    'update_laden_frage': 'Jetzt herunterladen und installieren?',
    'update_finder': 'Die neue Fassung liegt in »Downloads« und ist im Finder geöffnet. Ziehen Sie die App in den Ordner »Programme« und bestätigen Sie das Ersetzen. Das Programm schließt sich dafür jetzt — starten Sie danach die neue Fassung.',
    'update_installer': 'Der Installer läuft jetzt und legt die neue Fassung über die alte. Das Programm schließt sich dafür.',
    "k_ja": "Ja",
    "k_nein": "Nein",
    "update_holt": "Neue Fassung %s wird geholt …",
    "update_fertig": "Fertig. Die neue Fassung liegt in: %s",
    "update_ordner": "Ordner zeigen",
    "update_fehlgeschlagen": "Das Holen ist gescheitert: %s",
    "update_kein_paket": "Für dieses System ist kein Paket dabei.",
    "update_browser": "Seite im Browser",
    "satz_auto": "Automatisch",
    "k_sprache": "Sprache",
    "k_spenden": "Spenden",
    "k_oeffnen": "Öffnen",
    "k_loeschen": "Löschen",
    "k_zeigen": "Im Dateimanager zeigen",
    "k_ergebnisse": "Zuletzt bearbeitet",
    "keine_ergebnisse": "Noch keine bearbeitete Datei.",
    "loeschen_frage": "Endgültig entfernen?",
    "k_datei": "Datei öffnen…",
    "k_letzte": "Zuletzt geöffnet",
    "keine_letzte": "Noch keine Datei geöffnet",
    "k_text": "Textdatei schwärzen",
    "k_info": "Info",
    "k_selbsttest": "Selbsttest…",
    "k_entfernen": "Aus Liste entfernen",
    "k_update": "Auf Update prüfen",
    "update_titel": "Update-Prüfung",
    "update_keine_verbindung": "Die Update-Prüfung braucht eine Internetverbindung. Das Programm selbst arbeitet ohne Netz.",
    "update_unbekannt": "Die Abfrage bei GitHub ist gescheitert.",
    "update_grund": "Grund",
    "update_browser_frage": "Trotzdem die Veröffentlichungsseite im Browser öffnen?",
    "update_knopf": 'Neu: %s — herunterladen',
    "k_aussehen": 'Aussehen',
    "k_schliessen": 'Schließen',
    "update_aktuell": "Das ist die neueste Fassung (%s).",
    "update_neuer": "Neu veröffentlicht: %s\n\nDiese Fassung ist %s.",
    "update_knoepfe": "In diesem Programm gibt es eine Schaltfläche dafür.",
    "info_text": "Text schwärzen Plus — was die App tut\n\nSchwärzt Text in Bildern, PDFs und Textdateien. Alles geschieht auf diesem Rechner; nichts wird verschickt.\n\nERKENNUNG\nAuf dem Mac: Apple Vision. Unter Windows und Linux: Tesseract mit deutscher Sprachdatei; weitere Sprachen über eine eigene Sprachdatei (tessdata).\n\nSCHWÄRZEN\n· Nur Adressen und Namen — nach Regeln (E-Mail, Telefon, IBAN, Adressen, Buchungsnummern)\n· Alles — jede erkannte Zeile\n· Wortliste — erkannte Wörter ankreuzen; im PDF je Seite\n· Rahmen ziehen — Bereich selbst bestimmen\n· Markieren von Hand — Rechtecke, Stempel, Stile\n· Stapel — mehrere Dateien in einem Lauf, eine Stärke für alle\n· Prüfen — nach dem Schwärzen: »Ist der Text wirklich weg?«\n· Vorschau — vor dem Schwärzen sehen, welche Arten die Regeln treffen\n\nBEI PDFS\nJede Seite wird als Bild gerendert und neu geschrieben. Der Text ist danach nicht mehr markierbar oder kopierbar.\nAuf Wunsch mit unsichtbarer Textebene: Das PDF bleibt dann durchsuchbar.\n\nSTARTFENSTER\nBild, PDF und Text als drei Karten; »Zuletzt bearbeitet« öffnet die Datei direkt im Programm.\n\nGRENZE\nEin Blick auf das Ergebnis bleibt nötig. Namen ohne Adresse oder Nummer erkennt die Automatik nicht sicher.\n\nQuelltext: github.com/Suilui1/text-schwaerzen-plus\nWebsite: www.julius-k.de",
    'satz_tag': 'Tag',
    'satz_abend': 'Abend',
    'satz_nacht': 'Nacht',
    'satz_neutral': 'Kunstlicht neutral',
    'satz_warm': 'Kunstlicht warm',
    "titel": "Text schwärzen Plus",
    "wie_vorgehen": "Wie vorgehen?",
    "was_schwaerzen": "Was schwärzen?",
    "k_auto": "Automatisch schwärzen",
    "k_selbst": "Selbst markieren",
    "k_gezielt": "Nur Adressen und Namen",
    "k_alles": "Alles",
    "k_worte": "Nur markierte Wörter",
    "k_rahmen": "Rahmen ziehen",
    "k_abbrechen": "Abbrechen",
    "k_schwaerzen": "Schwärzen",
    "k_alle": "Alle",
    "k_keine": "Keine",
    "k_ablage": "Ergebnis-Ordner wählen…",
    "ablage_original": "Ablage: neben dem Original",
    "wort_titel": "Wörter auswählen",
    "wort_text": "Angekreuzte Wörter werden geschwärzt — im Bild an ihrer Stelle, im PDF auf der gewählten Seite.",
    "start_text": "Schwärzt Text in Bildern, PDFs und Textdateien. Alles geschieht auf diesem Rechner; nichts wird verschickt.",
    "rahmen_titel": "Rahmen um das ziehen, was LESBAR bleiben soll — Enter schwärzt den Rest",
    "seite": "Seite",
    "von": "von",
    "fertig": "Fertig",
    "bild_waehlen": "Welches Bild oder PDF schwärzen?",
    "k_app": "In der App öffnen",
    "datei_fehlt": "Datei fehlt.",
    "start_frage": "Was möchtest du schwärzen?",
    "k_stapel": "Mehrere Dateien wählen… (Stapel)",
    "k_alle_anzeigen": "Alle anzeigen…",
    "art_bild": "Bild",
    "art_text": "Text",
    "k_oeffnen": "Öffnen…",
    "sprach_neustart": "Damit der Öffnen-Dialog dieselbe Sprache spricht, muß das Programm einmal neu starten. Jetzt neu starten?",
    "fassung": "Fassung",
    "k_beenden": "Beenden"
},
    "en": {
    'update_laden_frage': 'Download and install now?',
    'update_finder': 'The new version is in “Downloads” and has been opened in Finder. Drag the app into the “Applications” folder and confirm the replacement. The program closes for this now — start the new version afterwards.',
    'update_installer': 'The installer is running now and puts the new version over the old one. The program closes for that.',
    "k_ja": "Yes",
    "k_nein": "No",
    "update_holt": "Fetching version %s …",
    "update_fertig": "Done. The new version is in: %s",
    "update_ordner": "Show folder",
    "update_fehlgeschlagen": "Fetching failed: %s",
    "update_kein_paket": "No package for this system.",
    "update_browser": "Open page in browser",
    "satz_auto": "Automatic",
    "k_sprache": "Language",
    "k_spenden": "Donate",

    "k_oeffnen": "Open",
    "k_loeschen": "Delete",
    "k_zeigen": "Show in file manager",
    "k_ergebnisse": "Recently edited",
    "keine_ergebnisse": "No edited file yet.",
    "loeschen_frage": "Remove permanently?",
    "k_datei": "Open file…",
    "k_letzte": "Recently opened",
    "keine_letzte": "No file opened yet",
    "k_text": "Redact a text file",
    "k_info": "Info",
    "k_selbsttest": "Self-test…",
    "k_entfernen": "Remove from list",
    "k_update": "Check for update",
    "update_titel": "Update check",
    "update_keine_verbindung": "The update check needs an internet connection. The program itself works offline.",
    "update_unbekannt": "The query to GitHub failed.",
    "update_grund": "Reason",
    "update_browser_frage": "Open the release page in the browser anyway?",
    "update_knopf": 'New: %s — download',
    "k_aussehen": 'Appearance',
    "k_schliessen": 'Close',
    "update_aktuell": "This is the latest version (%s).",
    "update_neuer": "Newly released: %s\n\nThis version is %s.",
    "update_knoepfe": "The program has a button for this.",
    "info_text": "Redact text — what this app does\n\nRedacts text in images, PDFs and text files. Everything happens on this machine; nothing is sent anywhere.\n\nRECOGNITION\nOn the Mac: Apple Vision. On Windows and Linux: Tesseract with the German language file; other languages need their own language file (tessdata).\n\nREDACTION\n· Addresses and names only — by rules (email, phone, IBAN, addresses, booking numbers)\n· Everything — every recognised line\n· Word list — tick recognised words; page by page in PDFs\n· Draw a box — decide the area yourself\n· Mark by hand — rectangles, stamps, styles\n· Batch — several files in one run, one strength for all\n· Check — after redacting: “Is the text really gone?”\n· Preview — before redacting, see which kinds the rules hit\n\nPDFs\nEvery page is rendered as an image and rewritten. The text can no longer be selected or copied.\nOptionally with an invisible text layer: the PDF stays searchable.\n\nSTART WINDOW\nImage, PDF and text as three cards; “Recently edited” opens the file directly in the app.\n\nLIMIT\nAlways look at the result. Names without an address or number are not reliably detected.\n\nSource: github.com/Suilui1/text-schwaerzen-plus\nWebsite: www.julius-k.de",
    'satz_tag': 'Day',
    'satz_abend': 'Evening',
    'satz_nacht': 'Night',
    'satz_neutral': 'Artificial light neutral',
    'satz_warm': 'Artificial light warm',
    "titel": "Redact text",
    "wie_vorgehen": "How to proceed?",
    "was_schwaerzen": "What to redact?",
    "k_auto": "Redact automatically",
    "k_selbst": "Mark it myself",
    "k_gezielt": "Addresses and names only",
    "k_alles": "Everything",
    "k_worte": "Selected words only",
    "k_rahmen": "Draw a box",
    "k_abbrechen": "Cancel",
    "k_schwaerzen": "Redact",
    "k_alle": "All",
    "k_keine": "None",
    "k_ablage": "Choose results folder…",
    "ablage_original": "Saved next to the original",
    "wort_titel": "Choose words",
    "wort_text": "Checked words are redacted — in place in images, on the selected page in PDFs.",
    "start_text": "Redacts text in images, PDFs and text files. Everything happens on this machine; nothing is sent anywhere.",
    "rahmen_titel": "Draw a box around what should stay READABLE — Enter redacts the rest",
    "seite": "Page",
    "von": "of",
    "fertig": "Done",
    "bild_waehlen": "Which image or PDF should be redacted?",
    "k_app": "Open in the app",
    "datei_fehlt": "File is missing.",
    "start_frage": "What would you like to redact?",
    "k_stapel": "Choose several files… (batch)",
    "k_alle_anzeigen": "Show all…",
    "art_bild": "Image",
    "art_text": "Text",
    "k_oeffnen": "Open…",
    "sprach_neustart": "The program must restart once so the Open dialog speaks the same language. Restart now?",
    "fassung": "Version",
    "k_beenden": "Quit"
},
}

TEXTE["fr"] = {
    'update_laden_frage': 'Télécharger et installer maintenant ?',
    'update_finder': "La nouvelle version est dans « Téléchargements » et a été ouverte dans le Finder. Faites glisser l'application dans le dossier « Applications » et confirmez le remplacement. Le programme se ferme maintenant pour cela — lancez ensuite la nouvelle version.",
    'update_installer': "L'installateur s'exécute maintenant et remplace l'ancienne version. Le programme se ferme pour cela.",
    "k_ja": "Oui",
    "k_nein": "Non",
    "update_holt": "Téléchargement de la version %s …",
    "update_fertig": "Terminé. La nouvelle version est dans : %s",
    "update_ordner": "Afficher le dossier",
    "update_fehlgeschlagen": "Le téléchargement a échoué : %s",
    "update_kein_paket": "Aucun paquet pour ce système.",
    "update_browser": "Ouvrir la page",
    "satz_auto": "Automatique",
    "k_sprache": "Langue",
    "k_spenden": "Faire un don",
    "k_oeffnen": "Ouvrir",
    "k_loeschen": "Supprimer",
    "k_zeigen": "Afficher dans le gestionnaire de fichiers",
    "k_ergebnisse": "Modifiés récemment",
    "keine_ergebnisse": "Aucun fichier modifié pour l'instant.",
    "loeschen_frage": "Supprimer définitivement ?",
    "k_datei": "Ouvrir un fichier…",
    "k_letzte": "Ouverts récemment",
    "keine_letzte": "Aucun fichier ouvert pour l'instant",
    "k_text": "Masquer un fichier texte",
    "k_info": "Infos",
    "k_selbsttest": "Autotest…",
    "k_entfernen": "Retirer de la liste",
    "k_update": "Vérifier la mise à jour",
    'update_titel': 'Vérification de mise à jour',
    "update_keine_verbindung": "La recherche de mise à jour a besoin d'une connexion Internet. Le programme lui-même fonctionne hors ligne.",
    "update_unbekannt": "La requête à GitHub a échoué.",
    "update_grund": "Raison",
    "update_browser_frage": "Ouvrir quand même la page de publication dans le navigateur ?",
    "update_knopf": 'Nouveau : %s — télécharger',
    "k_aussehen": 'Apparence',
    "k_schliessen": 'Fermer',
    "update_aktuell": "C'est la version la plus récente (%s).",
    "update_neuer": "Nouvelle publication : %s\n\nCette version est la %s.",
    "update_knoepfe": "Ce programme propose un bouton pour cela.",
    "info_text": "Masquer le texte — ce que fait l'application\n\nMasque le texte dans les images, les PDF et les fichiers texte. Tout se fait sur cet ordinateur ; rien n'est envoyé.\n\nRECONNAISSANCE\nSur le Mac : Apple Vision. Sous Windows et Linux : Tesseract avec le fichier de langue allemand ; autres langues via un fichier propre (tessdata).\n\nMASQUER\n· Adresses et noms seulement — selon des règles (e-mail, téléphone, IBAN, adresses, numéros de réservation)\n· Tout — chaque ligne reconnue\n· Liste des mots — cochez les mots reconnus ; page par page dans les PDF\n· Tracer un cadre — choisir la zone soi-même\n· Marquer à la main — rectangles, tampons, styles\n· Traitement par lots — plusieurs fichiers en un seul passage, une intensité pour tous\n· Contrôle — après le masquage : « Le texte a-t-il vraiment disparu ? »\n· Aperçu — avant le masquage, voir quels types les règles touchent\n\nDANS LES PDF\nChaque page est rendue en image puis réécrite. Le texte n'est plus sélectionnable ni copiable.\nEn option avec une couche de texte invisible : le PDF reste consultable.\n\nFENÊTRE DE DÉPART\nImage, PDF et texte en trois cartes ; « Récemment modifiés » ouvre le fichier directement dans l'application.\n\nLIMITE\nUn coup d'œil sur le résultat reste nécessaire. Les noms sans adresse ni numéro ne sont pas reconnus avec certitude.\n\nCode source : github.com/Suilui1/text-schwaerzen-plus\nSite web: www.julius-k.de",
    'satz_tag': 'Jour',
    'satz_abend': 'Soir',
    'satz_nacht': 'Nuit',
    'satz_neutral': 'Lumière artificielle neutre',
    'satz_warm': 'Lumière artificielle chaude',
    "titel": 'Masquer le texte',
    "wie_vorgehen": "Comment procéder ?",
    "was_schwaerzen": "Que masquer ?",
    "k_auto": "Masquer automatiquement",
    "k_selbst": "Marquer soi-même",
    "k_gezielt": "Adresses et noms uniquement",
    "k_alles": "Tout",
    "k_worte": "Seulement les mots marqués",
    "k_rahmen": "Dessiner un cadre",
    "k_abbrechen": "Annuler",
    "k_schwaerzen": "Masquer",
    "k_alle": "Tous",
    "k_keine": "Aucun",
    "k_ablage": "Choisir le dossier des résultats…",
    "ablage_original": "Dossier : à côté de l'original",
    "wort_titel": "Choisir les mots",
    "wort_text": "Les mots cochés sont masqués — dans l'image à leur place, dans le PDF sur la page choisie.",
    "start_text": "Masque le texte dans les images, les PDF et les fichiers texte. Tout se passe sur cet ordinateur ; rien n'est envoyé.",
    "rahmen_titel": "Tracer un cadre autour de ce qui doit RESTER lisible — Entrée masque le reste",
    "seite": "Page",
    "von": "sur",
    "fertig": "Terminé",
    "bild_waehlen": "Quelle image ou quel PDF masquer ?",
    "k_app": "Ouvrir dans l'application",
    "datei_fehlt": "Fichier introuvable.",
    "start_frage": "Que veux-tu masquer ?",
    "k_stapel": "Choisir plusieurs fichiers… (lot)",
    "k_alle_anzeigen": "Tout afficher…",
    "art_bild": "Image",
    "art_text": "Texte",
    "k_oeffnen": "Ouvrir…",
    "sprach_neustart": "Le programme doit redémarrer une fois pour que la boîte d'ouverture parle la même langue. Redémarrer maintenant ?",
    "fassung": "Version",
    "k_beenden": "Quitter"
}

TEXTE["es"] = {
    'update_laden_frage': '¿Descargar e instalar ahora?',
    'update_finder': 'La nueva versión está en «Descargas» y se ha abierto en el Finder. Arrastre la aplicación a la carpeta «Aplicaciones» y confirme el reemplazo. El programa se cierra ahora para ello; después inicie la nueva versión.',
    'update_installer': 'El instalador se está ejecutando y coloca la nueva versión sobre la anterior. El programa se cierra para ello.',
    "k_ja": "Sí",
    "k_nein": "No",
    "update_holt": "Descargando la versión %s …",
    "update_fertig": "Listo. La nueva versión está en: %s",
    "update_ordner": "Mostrar carpeta",
    "update_fehlgeschlagen": "La descarga ha fallado: %s",
    "update_kein_paket": "No hay paquete para este sistema.",
    "update_browser": "Abrir la página",
    "satz_auto": "Automático",
    "k_sprache": "Idioma",
    "k_spenden": "Donar",
    "k_oeffnen": "Abrir",
    "k_loeschen": "Borrar",
    "k_zeigen": "Mostrar en el gestor de archivos",
    "k_ergebnisse": "Editados recientemente",
    "keine_ergebnisse": "Todavía no hay ningún archivo editado.",
    "loeschen_frage": "¿Eliminar definitivamente?",
    "k_datei": "Abrir archivo…",
    "k_letzte": "Abiertos recientemente",
    "keine_letzte": "Todavía no se ha abierto ningún archivo",
    "k_text": "Ocultar un archivo de texto",
    "k_info": "Información",
    "k_selbsttest": "Autoprueba…",
    "k_entfernen": "Quitar de la lista",
    "k_update": "Buscar actualización",
    'update_titel': 'Comprobación de actualización',
    "update_keine_verbindung": "La comprobación necesita conexión a Internet. El programa funciona sin red.",
    "update_unbekannt": "La consulta a GitHub ha fallado.",
    "update_grund": "Motivo",
    "update_browser_frage": "¿Abrir igualmente la página de la publicación en el navegador?",
    "update_knopf": 'Nuevo: %s — descargar',
    "k_aussehen": 'Aspecto',
    "k_schliessen": 'Cerrar',
    "update_aktuell": "Esta es la versión más reciente (%s).",
    "update_neuer": "Nueva publicación: %s\n\nEsta versión es la %s.",
    "update_knoepfe": "En este programa hay un botón para eso.",
    "info_text": "Ocultar texto — qué hace la aplicación\n\nOculta texto en imágenes, PDF y archivos de texto. Todo ocurre en este ordenador; no se envía nada.\n\nRECONOCIMIENTO\nEn el Mac: Apple Vision. En Windows y Linux: Tesseract con el archivo de idioma alemán; otros idiomas mediante un archivo propio (tessdata).\n\nOCULTAR\n· Solo direcciones y nombres — según reglas (correo, teléfono, IBAN, direcciones, números de reserva)\n· Todo — cada línea reconocida\n· Lista de palabras — marque las palabras reconocidas; página por página en el PDF\n· Trazar un recuadro — elegir el área uno mismo\n· Marcar a mano — rectángulos, sellos, estilos\n· Lotes — varios archivos en una pasada, una intensidad para todos\n· Comprobar — después de ocultar: «¿El texto ya no está?»\n· Vista previa — antes de ocultar, ver qué tipos tocan las reglas\n\nEN PDF\nCada página se convierte en imagen y se reescribe. El texto ya no se puede seleccionar ni copiar.\nOpcionalmente con una capa de texto invisible: el PDF sigue siendo buscable.\n\nVENTANA INICIAL\nImagen, PDF y texto en tres tarjetas; «Editados recientemente» abre el archivo directamente en la aplicación.\n\nLÍMITE\nSigue siendo necesario mirar el resultado. Los nombres sin dirección ni número no se reconocen con seguridad.\n\nCódigo fuente: github.com/Suilui1/text-schwaerzen-plus\nSitio web: www.julius-k.de",
    'satz_tag': 'Día',
    'satz_abend': 'Tarde',
    'satz_nacht': 'Noche',
    'satz_neutral': 'Luz artificial neutra',
    'satz_warm': 'Luz artificial cálida',
    "titel": 'Ocultar texto',
    "wie_vorgehen": "¿Cómo proceder?",
    "was_schwaerzen": "¿Qué ocultar?",
    "k_auto": "Ocultar automáticamente",
    "k_selbst": "Marcar uno mismo",
    "k_gezielt": "Solo direcciones y nombres",
    "k_alles": "Todo",
    "k_worte": "Solo las palabras marcadas",
    "k_rahmen": "Dibujar un recuadro",
    "k_abbrechen": "Cancelar",
    "k_schwaerzen": "Ocultar",
    "k_alle": "Todas",
    "k_keine": "Ninguna",
    "k_ablage": "Elegir carpeta de resultados…",
    "ablage_original": "Carpeta: junto al original",
    "wort_titel": "Elegir palabras",
    "wort_text": "Las palabras marcadas se ocultan — en la imagen en su sitio, en el PDF en la página elegida.",
    "start_text": "Oculta el texto en imágenes, PDF y archivos de texto. Todo ocurre en este equipo; no se envía nada.",
    "rahmen_titel": "Dibujar un recuadro alrededor de lo que debe QUEDAR legible — Intro oculta el resto",
    "seite": "Página",
    "von": "de",
    "fertig": "Listo",
    "bild_waehlen": "¿Qué imagen o PDF ocultar?",
    "k_app": "Abrir en la aplicación",
    "datei_fehlt": "Falta el archivo.",
    "start_frage": "¿Qué quieres ocultar?",
    "k_stapel": "Elegir varios archivos… (lote)",
    "k_alle_anzeigen": "Mostrar todo…",
    "art_bild": "Imagen",
    "art_text": "Texto",
    "k_oeffnen": "Abrir…",
    "sprach_neustart": "El programa debe reiniciarse una vez para que el diálogo de apertura hable el mismo idioma. ¿Reiniciar ahora?",
    "fassung": "Versión",
    "k_beenden": "Salir"
}

TEXTE["zh"] = {
    'update_laden_frage': '现在下载并安装？',
    'update_finder': '新版本已存放在“下载”中，并已在 Finder 中打开。请将应用拖入“应用程序”文件夹并确认替换。程序现在将为此关闭——之后请启动新版本。',
    'update_installer': '安装程序正在运行，会以新版本覆盖旧版本。程序将为此关闭。',
    "k_ja": "是",
    "k_nein": "否",
    "update_holt": "正在获取新版本 %s …",
    "update_fertig": "完成。新版本位于：%s",
    "update_ordner": "显示文件夹",
    "update_fehlgeschlagen": "获取失败：%s",
    "update_kein_paket": "该系统没有对应的软件包。",
    "update_browser": "在浏览器中打开页面",
    "satz_auto": "自动",
    "k_sprache": "语言",
    "k_spenden": "赞助",
    "k_oeffnen": "打开",
    "k_loeschen": "删除",
    "k_zeigen": "在文件管理器中显示",
    "k_ergebnisse": "最近编辑",
    "keine_ergebnisse": "还没有编辑过的文件。",
    "loeschen_frage": "确定永久删除？",
    "k_datei": "打开文件…",
    "k_letzte": "最近打开",
    "keine_letzte": "还没有打开过文件",
    "k_text": "遮蔽文本文件",
    "k_info": "信息",
    "k_selbsttest": "自检…",
    "k_entfernen": "从列表中移除",
    "k_update": "检查更新",
    'update_titel': '更新检查',
    "update_keine_verbindung": "检查更新需要网络连接。程序本身无需联网。",
    "update_unbekannt": "向 GitHub 查询失败。",
    "update_grund": "原因",
    "update_browser_frage": "仍要在浏览器中打开发布页面吗？",
    "update_knopf": '新版本：%s——下载',
    "k_aussehen": '外观',
    "k_schliessen": '关闭',
    "update_aktuell": "这是最新版本（%s）。",
    "update_neuer": "有新发布：%s\n\n当前版本是 %s。",
    "update_knoepfe": "本程序中有对应的按钮。",
    "info_text": "遮蔽文本——这个程序做什么\n\n遮蔽图片、PDF 和文本文件中的文字。全部在本机完成，不联网、不需要账户。\n\n识别\nMac：Apple Vision。Windows 和 Linux：Tesseract 加德语语言文件；其他语言可通过自己的语言文件（tessdata）。\n\n遮蔽方式\n· 仅地址和姓名——按规则（电子邮件、电话、IBAN、地址、预订号）\n· 全部——每一识别到的行\n· 词语列表——勾选识别到的词语；在 PDF 中逐页\n· 画框——自行确定区域\n· 手动标记——矩形、印章、样式\n· 批量——一次处理多个文件，所有文件使用同一强度\n· 检查——遮蔽后：“文字真的消失了吗？”\n· 预览——遮蔽前显示规则会命中哪些类型\n\n关于 PDF\n每一页都转换为图片后重写。文字之后无法再选中或复制。\n可选添加不可见文本层：PDF 仍可搜索。\n\n起始窗口\n图片、PDF 和文本三张卡片；“最近编辑”直接在程序中打开文件。\n\n限度\n仍需看一眼结果。没有地址或号码的姓名无法可靠识别。\n\n源代码：github.com/Suilui1/text-schwaerzen-plus\n网站: www.julius-k.de",
    'satz_tag': '白天',
    'satz_abend': '傍晚',
    'satz_nacht': '夜间',
    'satz_neutral': '人工光 中性',
    'satz_warm': '人工光 暖色',
    "titel": '遮蔽文本',
    "wie_vorgehen": "如何进行？",
    "was_schwaerzen": "遮蔽哪些内容？",
    "k_auto": "自动遮蔽",
    "k_selbst": "自己标记",
    "k_gezielt": "仅地址和姓名",
    "k_alles": "全部",
    "k_worte": "仅标记的词",
    "k_rahmen": "画框",
    "k_abbrechen": "取消",
    "k_schwaerzen": "遮蔽",
    "k_alle": "全部",
    "k_keine": "全不选",
    "k_ablage": "选择结果文件夹…",
    "ablage_original": "文件夹：与原文件相同",
    "wort_titel": "选择词",
    "wort_text": "勾选的词会被遮蔽——图片中在原位置，PDF 中在所选页面。",
    "start_text": "遮蔽图片、PDF 和文本文件中的文字。全部在这台电脑上完成，不会发送任何内容。",
    "rahmen_titel": "在需要保持可读的区域外画框 — 回车遮蔽其余部分",
    "seite": "第",
    "von": "页，共",
    "fertig": "完成",
    "bild_waehlen": "要遮蔽哪张图片或哪个 PDF？",
    "k_app": "在应用中打开",
    "datei_fehlt": "文件不存在。",
    "start_frage": "你想涂黑什么？",
    "k_stapel": "选择多个文件…（批量）",
    "k_alle_anzeigen": "显示全部…",
    "art_bild": "图片",
    "art_text": "文本",
    "k_oeffnen": "打开…",
    "sprach_neustart": "要让打开对话框使用同一语言，程序需要重启一次。现在重启吗？",
    "fassung": "版本",
    "k_beenden": "退出"
}

TEXTE["it"] = {
    'update_laden_frage': 'Scaricare e installare adesso?',
    'update_finder': "La nuova versione è in «Download» ed è stata aperta nel Finder. Trascini l'app nella cartella «Applicazioni» e confermi la sostituzione. Il programma si chiude ora per questo — avvii poi la nuova versione.",
    'update_installer': "L'installatore è in esecuzione e sovrascrive la versione precedente. Il programma si chiude per questo.",
    "k_ja": "Sì",
    "k_nein": "No",
    "update_holt": "Scaricamento della versione %s …",
    "update_fertig": "Fatto. La nuova versione è in: %s",
    "update_ordner": "Mostra cartella",
    "update_fehlgeschlagen": "Scaricamento non riuscito: %s",
    "update_kein_paket": "Nessun pacchetto per questo sistema.",
    "update_browser": "Apri la pagina",
    "satz_auto": "Automatico",
    "k_sprache": "Lingua",
    "k_spenden": "Dona",
    'k_oeffnen': 'Apri',
    'k_loeschen': 'Elimina',
    'k_zeigen': 'Mostra nel gestore file',
    'k_ergebnisse': 'Ultimi modificati',
    'keine_ergebnisse': 'Nessun file modificato.',
    'loeschen_frage': 'Rimuovere definitivamente?',
    'k_datei': 'Apri file…',
    'k_letzte': 'Ultimi aperti',
    'keine_letzte': 'Nessun file aperto',
    'k_text': 'Oscurare file di testo',
    'k_info': 'Info',
    'k_selbsttest': "Autotest…",
    'k_entfernen': "Rimuovi dall'elenco",
    'k_update': 'Verifica aggiornamenti',
    'update_titel': 'Verifica aggiornamenti',
    'update_keine_verbindung': 'La verifica degli aggiornamenti richiede una connessione a Internet. Il programma funziona senza rete.',
    'update_unbekannt': 'La richiesta a GitHub non è riuscita.',
    'update_grund': 'Motivo',
    'update_browser_frage': 'Aprire comunque la pagina di rilascio nel browser?',
    'update_knopf': 'Nuovo: %s — scarica',
    'k_aussehen': 'Aspetto',
    'k_schliessen': 'Chiudi',
    'update_aktuell': 'Questa è la versione più recente (%s).',
    'update_neuer': 'Nuova versione pubblicata: %s\n\nQuesta versione è la %s.\n\nAprire la pagina di rilascio?',
    'update_knoepfe': "In questo programma c'è un pulsante apposito.",
    'info_text': "Oscurare testo — cosa fa l'app\n\nOscura testo in immagini, PDF e file di testo. Tutto avviene su questo computer; nulla viene inviato.\n\nRICONOSCIMENTO\nSul Mac: Apple Vision. Su Windows e Linux: Tesseract con il file di lingua tedesco; altre lingue tramite un file proprio (tessdata).\n\nOSCURARE\n· Solo indirizzi e nomi — secondo regole (e-mail, telefono, IBAN, indirizzi, numeri di prenotazione)\n· Tutto — ogni riga riconosciuta\n· Lista di parole — spunta le parole riconosciute; pagina per pagina nel PDF\n· Traccia un riquadro — scegli tu l'area\n· Segna a mano — rettangoli, timbri, stili\n· Lotti — più file in un solo passaggio, un'intensità per tutti\n· Controllo — dopo l'oscuramento: «Il testo è davvero sparito?»\n· Anteprima — prima dell'oscuramento, vedere quali tipi colpiscono le regole\n\nNEI PDF\nOgni pagina viene resa come immagine e riscritta. Il testo non è più selezionabile né copiabile.\nSu richiesta con uno strato di testo invisibile: il PDF resta ricercabile.\n\nFINESTRA INIZIALE\nImmagine, PDF e testo in tre schede; «Modificati di recente» apre il file direttamente nell'applicazione.\n\nLIMITE\nUn controllo del risultato resta necessario. I nomi senza indirizzo o numero non vengono riconosciuti con certezza.\n\nCodice sorgente: github.com/Suilui1/text-schwaerzen-plus\nSito web: www.julius-k.de",
    'satz_tag': 'Giorno',
    'satz_abend': 'Sera',
    'satz_nacht': 'Notte',
    'satz_neutral': 'Luce artificiale neutra',
    'satz_warm': 'Luce artificiale calda',
    'titel': 'Oscurare testo',
    'wie_vorgehen': 'Come procedere?',
    'was_schwaerzen': 'Cosa oscurare?',
    'k_auto': 'Oscura automaticamente',
    'k_selbst': 'Seleziona manualmente',
    'k_gezielt': 'Solo indirizzi e nomi',
    'k_alles': 'Tutto',
    'k_worte': 'Solo parole selezionate',
    'k_rahmen': 'Traccia un riquadro',
    'k_abbrechen': 'Annulla',
    'k_schwaerzen': 'Oscura',
    'k_alle': 'Tutti',
    'k_keine': 'Nessuno',
    'k_ablage': 'Scegli cartella risultati…',
    'ablage_original': "Salvataggio: accanto all'originale",
    'wort_titel': 'Scegli parole',
    'wort_text': "Le parole spuntate vengono oscurate — nell'immagine al loro posto, nel PDF sulla pagina scelta.",
    'start_text': 'Oscura testo in immagini, PDF e file di testo. Tutto avviene su questo computer; nulla viene inviato.',
    'rahmen_titel': 'Traccia un riquadro attorno a ciò che deve restare LEGGIBILE — Invio oscura il resto',
    'seite': 'Pagina',
    'von': 'di',
    'fertig': 'Fatto',
    'bild_waehlen': 'Quale immagine o PDF oscurare?',
    'k_app': "Apri nell'app",
    'datei_fehlt': 'File mancante.',
    "start_frage": "Cosa vuoi oscurare?",
    "k_stapel": "Scegli più file… (gruppo)",
    "k_alle_anzeigen": "Mostra tutto…",
    "art_bild": "Immagine",
    "art_text": "Testo",
    "k_oeffnen": "Apri…",
    "sprach_neustart": "Il programma deve riavviarsi una volta perché la finestra di apertura parli la stessa lingua. Riavviare ora?",
    "fassung": "Versione",
    'k_beenden': 'Esci',
}

TEXTE["pt"] = {
    'update_laden_frage': 'Baixar e instalar agora?',
    'update_finder': 'A nova versão está em «Downloads» e foi aberta no Finder. Arraste o aplicativo para a pasta «Aplicativos» e confirme a substituição. O programa fecha agora para isso — inicie depois a nova versão.',
    'update_installer': 'O instalador está em execução e coloca a nova versão sobre a antiga. O programa fecha para isso.',
    "k_ja": "Sim",
    "k_nein": "Não",
    "update_holt": "Baixando a versão %s …",
    "update_fertig": "Pronto. A nova versão está em: %s",
    "update_ordner": "Mostrar pasta",
    "update_fehlgeschlagen": "O download falhou: %s",
    "update_kein_paket": "Não há pacote para este sistema.",
    "update_browser": "Abrir a página",
    "satz_auto": "Automático",
    "k_sprache": "Idioma",
    "k_spenden": "Doar",
    'k_oeffnen': 'Abrir',
    'k_loeschen': 'Excluir',
    'k_zeigen': 'Mostrar no gerenciador de arquivos',
    'k_ergebnisse': 'Últimos editados',
    'keine_ergebnisse': 'Nenhum arquivo editado.',
    'loeschen_frage': 'Remover definitivamente?',
    'k_datei': 'Abrir arquivo…',
    'k_letzte': 'Últimos abertos',
    'keine_letzte': 'Nenhum arquivo aberto',
    'k_text': 'Tarjar arquivo de texto',
    'k_info': 'Info',
    'k_selbsttest': "Autoteste…",
    'k_entfernen': 'Remover da lista',
    'k_update': 'Verificar atualização',
    'update_titel': 'Verificação de atualização',
    'update_keine_verbindung': 'A verificação precisa de conexão com a internet. O programa funciona sem rede.',
    'update_unbekannt': 'A consulta ao GitHub falhou.',
    'update_grund': 'Motivo',
    'update_browser_frage': 'Abrir a página de lançamento no navegador mesmo assim?',
    'update_knopf': 'Novo: %s — baixar',
    'k_aussehen': 'Aparência',
    'k_schliessen': 'Fechar',
    'update_aktuell': 'Esta é a versão mais recente (%s).',
    'update_neuer': 'Nova versão publicada: %s\n\nEsta versão é a %s.\n\nAbrir a página de lançamento?',
    'update_knoepfe': 'Neste programa há um botão para isso.',
    'info_text': "Tarjar texto — o que o app faz\n\nTarja texto em imagens, PDFs e arquivos de texto. Tudo acontece neste computador; nada é enviado.\n\nRECONHECIMENTO\nNo Mac: Apple Vision. No Windows e Linux: Tesseract com o arquivo de idioma alemão; outros idiomas através de um arquivo próprio (tessdata).\n\nTARJAR\n· Somente endereços e nomes — por regras (e-mail, telefone, IBAN, endereços, números de reserva)\n· Tudo — cada linha reconhecida\n· Lista de palavras — marque as palavras reconhecidas; página por página no PDF\n· Traçar um retângulo — escolha a área\n· Marcar à mão — retângulos, carimbos, estilos\n· Lotes — vários arquivos numa passada, uma intensidade para todos\n· Conferir — depois de tarjar: «O texto realmente sumiu?»\n· Pré-visualização — antes de tarjar, ver que tipos as regras atingem\n\nEM PDFS\nCada página é renderizada como imagem e reescrita. O texto deixa de ser selecionável e copiável.\nOpcionalmente com uma camada de texto invisível: o PDF continua pesquisável.\n\nJANELA INICIAL\nImagem, PDF e texto em três cartões; «Editados recentemente» abre o arquivo diretamente no aplicativo.\n\nLIMITE\nUma conferida no resultado continua necessária. Nomes sem endereço ou número não são reconhecidos com segurança.\n\nCódigo-fonte: github.com/Suilui1/text-schwaerzen-plus\nSite: www.julius-k.de",
    'satz_tag': 'Dia',
    'satz_abend': 'Entardecer',
    'satz_nacht': 'Noite',
    'satz_neutral': 'Luz artificial neutra',
    'satz_warm': 'Luz artificial quente',
    'titel': 'Tarjar texto',
    'wie_vorgehen': 'Como proceder?',
    'was_schwaerzen': 'O que tarjar?',
    'k_auto': 'Tarjar automaticamente',
    'k_selbst': 'Marcar manualmente',
    'k_gezielt': 'Somente endereços e nomes',
    'k_alles': 'Tudo',
    'k_worte': 'Somente palavras marcadas',
    'k_rahmen': 'Traçar um retângulo',
    'k_abbrechen': 'Cancelar',
    'k_schwaerzen': 'Tarjar',
    'k_alle': 'Todas',
    'k_keine': 'Nenhuma',
    'k_ablage': 'Escolher pasta de resultados…',
    'ablage_original': 'Salvamento: ao lado do original',
    'wort_titel': 'Escolher palavras',
    'wort_text': 'As palavras marcadas são tarjadas — na imagem no lugar delas, no PDF na página escolhida.',
    'start_text': 'Tarja texto em imagens, PDFs e arquivos de texto. Tudo acontece neste computador; nada é enviado.',
    'rahmen_titel': 'Trace um retângulo em volta do que deve ficar LEGÍVEL — Enter tarja o resto',
    'seite': 'Página',
    'von': 'de',
    'fertig': 'Pronto',
    'bild_waehlen': 'Qual imagem ou PDF tarjar?',
    'k_app': 'Abrir no app',
    'datei_fehlt': 'Arquivo ausente.',
    "start_frage": "O que queres ocultar?",
    "k_stapel": "Escolher vários ficheiros… (lote)",
    "k_alle_anzeigen": "Mostrar tudo…",
    "art_bild": "Imagem",
    "art_text": "Texto",
    "k_oeffnen": "Abrir…",
    "sprach_neustart": "O programa tem de reiniciar uma vez para que a janela de abrir fale a mesma língua. Reiniciar agora?",
    "fassung": "Versão",
    'k_beenden': 'Sair',
}

TEXTE["ja"] = {
    'update_laden_frage': '今すぐダウンロードしてインストールしますか？',
    'update_finder': '新しいバージョンは「ダウンロード」にあり、Finder で開いています。アプリを「アプリケーション」フォルダーへドラッグし、置き換えを確認してください。そのためにプログラムはまもなく終了します。その後、新しいバージョンを起動してください。',
    'update_installer': 'インストーラーが実行中で、新しいバージョンを上書きします。そのためにプログラムを終了します。',
    "k_ja": "はい",
    "k_nein": "いいえ",
    "update_holt": "新しいバージョン %s を取得しています …",
    "update_fertig": "完了。新しいバージョンはこちら: %s",
    "update_ordner": "フォルダーを表示",
    "update_fehlgeschlagen": "取得に失敗しました: %s",
    "update_kein_paket": "このシステム用のパッケージがありません。",
    "update_browser": "ブラウザーでページを開く",
"satz_auto": "自動",
"k_sprache": "言語",
    "k_spenden": "寄付",
    'k_oeffnen': '開く',
    'k_loeschen': '削除',
    'k_zeigen': 'ファイルマネージャで表示',
    'k_ergebnisse': '最近の編集',
    'keine_ergebnisse': '編集したファイルはまだありません。',
    'loeschen_frage': '完全に削除しますか？',
    'k_datei': 'ファイルを開く…',
    'k_letzte': '最近開いたファイル',
    'keine_letzte': '開いたファイルはまだありません',
    'k_text': 'テキストファイルを黒塗り',
    'k_info': '情報',
    'k_selbsttest': "自己診断…",
    'k_entfernen': '一覧から削除',
    'k_update': '更新を確認',
    'update_titel': '更新の確認',
    'update_keine_verbindung': '更新の確認にはインターネット接続が必要です。プログラム自体はネットなしで動きます。',
    'update_unbekannt': 'GitHub への問い合わせに失敗しました。',
    'update_grund': '理由',
    'update_browser_frage': 'それでもブラウザで公開ページを開きますか？',
    'update_knopf': '新着: %s — ダウンロード',
    'k_aussehen': '外観',
    'k_schliessen': '閉じる',
    'update_aktuell': 'これが最新版です（%s）。',
    'update_neuer': '新しい版が公開されました: %s\n\n現在の版は %s です。\n\n公開ページを開きますか？',
    'update_knoepfe': 'このプログラムには専用のボタンがあります。',
    'info_text': "テキストを黒塗り — このアプリのすること\n\n画像・PDF・テキストファイルの文字を黒塗りします。すべてこのパソコン内で行われ、何も送信されません。\n\n認識\nMac：Apple Vision。Windows と Linux：Tesseract とドイツ語の言語ファイル。他の言語は専用の言語ファイル（tessdata）で。\n\n黒塗りの方法\n・住所と氏名のみ — 規則に従って（メール、電話、IBAN、住所、予約番号）\n・すべて — 認識したすべての行\n・単語リスト — 認識した語をチェック。PDF ではページごと\n・枠を描く — 範囲を自分で決める\n・手で印を付ける — 長方形、スタンプ、スタイル\n・一括処理 — 複数のファイルを一度に、すべてに同じ強さ\n・確認 — 黒塗りの後：「テキストは本当に消えたか？」\n・プレビュー — 黒塗りの前に、ルールがどの種類に当たるか表示\n\nPDF の場合\n各ページを画像にして書き直します。文字は選択もコピーもできなくなります。\n希望により不可視のテキスト層を追加：PDF は検索可能なままです。\n\n開始画面\n画像・PDF・テキストの三つのカード。「最近編集したファイル」でファイルをアプリ内で直接開く。\n\n限界\n結果を一度見る必要は残ります。住所や番号のない氏名は確実には認識できません。\n\nソースコード: github.com/Suilui1/text-schwaerzen-plus\nサイト: www.julius-k.de",
    'satz_tag': '昼',
    'satz_abend': '夕方',
    'satz_nacht': '夜間',
    'satz_neutral': '人工光（ニュートラル）',
    'satz_warm': '人工光（ウォーム）',
    'titel': 'テキストを黒塗り',
    'wie_vorgehen': 'どのように進めますか？',
    'was_schwaerzen': '何を黒塗りしますか？',
    'k_auto': '自動で黒塗り',
    'k_selbst': '自分で選択',
    'k_gezielt': '住所と氏名のみ',
    'k_alles': 'すべて',
    'k_worte': '選択した語のみ',
    'k_rahmen': '枠を描く',
    'k_abbrechen': 'キャンセル',
    'k_schwaerzen': '黒塗り',
    'k_alle': 'すべて',
    'k_keine': 'なし',
    'k_ablage': '保存先フォルダを選ぶ…',
    'ablage_original': '保存先: 元のファイルの隣',
    'wort_titel': '語を選ぶ',
    'wort_text': 'チェックした語を黒塗りします — 画像ではその位置、PDF では選択したページ。',
    'start_text': '画像・PDF・テキストファイルの文字を黒塗りします。すべてこのパソコン内で行われ、何も送信されません。',
    'rahmen_titel': '読めるまま残す範囲を枠で囲んでください — Enter で残りを黒塗りします',
    'seite': 'ページ',
    'von': '/',
    'fertig': '完了',
    'bild_waehlen': 'どの画像または PDF を黒塗りしますか？',
    'k_app': 'アプリで開く',
    'datei_fehlt': 'ファイルがありません。',
    "start_frage": "何を塗りつぶしますか？",
    "k_stapel": "複数ファイルを選ぶ…（まとめて）",
    "k_alle_anzeigen": "すべて表示…",
    "art_bild": "画像",
    "art_text": "テキスト",
    "k_oeffnen": "開く…",
    "sprach_neustart": "開くダイアログを同じ言語にするには、プログラムを一度再起動する必要があります。今すぐ再起動しますか？",
    "fassung": "バージョン",
    'k_beenden': '終了',
}



# Texte für die PDF-Art und den Ergebnis-Dialog (12.12.2026).
_PDF_TEXTE = {
    "de": {"pdf_titel": "PDF speichern",
           "pdf_hinweis": "Die Vorgabe ist sicher: Jede Seite wird ein Bild. Der Text ist danach nicht mehr kopierbar.",
           "pdf_kasten": "Durchsuchbares PDF (unsichtbare Textebene)",
           "pdf_erklaerung": "Auf Wunsch bleibt das PDF durchsuchbar. Der geschwärzte Text bleibt trotzdem draußen.",
           "pdf_weiter": "Weiter",
           "ergebnis_oeffnen": "Ergebnis öffnen",
           "ergebnis_hinweis": "Bitte das Ergebnis ansehen: Namen ohne Adresse oder Nummer erkennt die Automatik nicht sicher.",
           "nichts_gefunden": "nichts Sensibles gefunden",
           "pruefen": "Prüfen", "vorschau_titel": "Vorschau", "vorschau_hinweis": "Erkannt auf der ersten Seite. Ankreuzen, was geschwärzt werden soll.", "vorschau_nichts": "Nichts erkannt — es würde nichts geschwärzt."},
    "en": {"pdf_titel": "Save the PDF",
           "pdf_hinweis": "The default is safe: every page becomes an image. The text can no longer be copied.",
           "pdf_kasten": "Searchable PDF (invisible text layer)",
           "pdf_erklaerung": "On request the PDF stays searchable. The redacted text still stays out.",
           "pdf_weiter": "Continue",
           "ergebnis_oeffnen": "Open result",
           "ergebnis_hinweis": "Please check the result: names without an address or number are not reliably detected.",
           "nichts_gefunden": "nothing sensitive found",
           "pruefen": "Check", "vorschau_titel": "Preview", "vorschau_hinweis": "Detected on the first page. Check what should be redacted.", "vorschau_nichts": "Nothing detected — nothing would be redacted."},
    "fr": {"pdf_titel": "Enregistrer le PDF",
           "pdf_hinweis": "Par défaut, c'est sûr : chaque page devient une image. Le texte n'est plus copiable.",
           "pdf_kasten": "PDF consultable (couche de texte invisible)",
           "pdf_erklaerung": "Sur demande, le PDF reste consultable. Le texte masqué reste absent.",
           "pdf_weiter": "Continuer",
           "ergebnis_oeffnen": "Ouvrir le résultat",
           "ergebnis_hinweis": "Vérifiez le résultat : les noms sans adresse ni numéro ne sont pas détectés de manière fiable.",
           "nichts_gefunden": "rien de sensible trouvé",
           "pruefen": "Vérifier", "vorschau_titel": "Aperçu", "vorschau_hinweis": "Détecté sur la première page. Cochez ce qui doit être masqué.", "vorschau_nichts": "Rien détecté — rien ne serait masqué."},
    "es": {"pdf_titel": "Guardar el PDF",
           "pdf_hinweis": "Por defecto es seguro: cada página se convierte en imagen. El texto ya no se puede copiar.",
           "pdf_kasten": "PDF buscable (capa de texto invisible)",
           "pdf_erklaerung": "Si se desea, el PDF sigue siendo buscable. El texto oculto sigue fuera.",
           "pdf_weiter": "Continuar",
           "ergebnis_oeffnen": "Abrir el resultado",
           "ergebnis_hinweis": "Revisa el resultado: los nombres sin dirección ni número no se detectan de forma fiable.",
           "nichts_gefunden": "no se encontró nada sensible",
           "pruefen": "Comprobar", "vorschau_titel": "Vista previa", "vorschau_hinweis": "Detectado en la primera página. Marca lo que debe ocultarse.", "vorschau_nichts": "Nada detectado: no se ocultaría nada."},
    "zh": {"pdf_titel": "保存 PDF",
           "pdf_hinweis": "默认为安全模式：每页都变成图片，文字之后无法复制。",
           "pdf_kasten": "可搜索的 PDF（不可见文本层）",
           "pdf_erklaerung": "如需可搜索，PDF 会保留文本层；被遮蔽的文字仍然不在其中。",
           "pdf_weiter": "继续",
           "ergebnis_oeffnen": "打开结果",
           "ergebnis_hinweis": "请检查结果：没有地址或号码的姓名无法可靠识别。",
           "nichts_gefunden": "未发现敏感内容",
           "pruefen": "检查", "vorschau_titel": "预览", "vorschau_hinweis": "在第一页上识别。勾选要遮蔽的内容。", "vorschau_nichts": "未识别到内容——不会遮蔽任何东西。"},
    "it": {"pdf_titel": "Salva il PDF",
           "pdf_hinweis": "Per impostazione predefinita è sicuro: ogni pagina diventa un'immagine. Il testo non è più copiabile.",
           "pdf_kasten": "PDF ricercabile (livello di testo invisibile)",
           "pdf_erklaerung": "Su richiesta il PDF resta ricercabile. Il testo oscurato resta fuori.",
           "pdf_weiter": "Continua",
           "ergebnis_oeffnen": "Apri il risultato",
           "ergebnis_hinweis": "Controlla il risultato: i nomi senza indirizzo o numero non vengono riconosciuti in modo affidabile.",
           "nichts_gefunden": "nessun dato sensibile trovato",
           "pruefen": "Verifica", "vorschau_titel": "Anteprima", "vorschau_hinweis": "Rilevato sulla prima pagina. Spunta ciò che va oscurato.", "vorschau_nichts": "Niente rilevato — non verrebbe oscurato nulla."},
    "pt": {"pdf_titel": "Guardar o PDF",
           "pdf_hinweis": "Por padrão é seguro: cada página vira uma imagem. O texto deixa de ser copiável.",
           "pdf_kasten": "PDF pesquisável (camada de texto invisível)",
           "pdf_erklaerung": "Se desejar, o PDF continua pesquisável. O texto tarjado continua fora.",
           "pdf_weiter": "Continuar",
           "ergebnis_oeffnen": "Abrir o resultado",
           "ergebnis_hinweis": "Confira o resultado: nomes sem endereço ou número não são reconhecidos com segurança.",
           "nichts_gefunden": "nada sensível encontrado",
           "pruefen": "Verificar", "vorschau_titel": "Pré-visualização", "vorschau_hinweis": "Detetado na primeira página. Marque o que deve ser tapado.", "vorschau_nichts": "Nada detetado — nada seria tapado."},
    "ja": {"pdf_titel": "PDF を保存",
           "pdf_hinweis": "既定は安全です：各ページが画像になり、文字はコピーできなくなります。",
           "pdf_kasten": "検索可能な PDF（不可視のテキスト層）",
           "pdf_erklaerung": "希望すると PDF は検索可能なままです。黒塗りした文字は含まれません。",
           "pdf_weiter": "続ける",
           "ergebnis_oeffnen": "結果を開く",
           "ergebnis_hinweis": "結果を確認してください：住所や番号のない氏名は確実には認識できません。",
           "nichts_gefunden": "機密情報は見つかりませんでした",
           "pruefen": "確認", "vorschau_titel": "プレビュー", "vorschau_hinweis": "1ページ目で認識しました。黒塗りする項目にチェックしてください。", "vorschau_nichts": "何も認識されませんでした — 黒塗りされません。"},
}
for _code, _pdf_texte in _PDF_TEXTE.items():
    TEXTE.setdefault(_code, {}).update(_pdf_texte)


def _ist_eigene_fassung(kennzeichnung: str) -> bool:
    """Ist diese Kennzeichnung die Fassung, die hier läuft?

    Anlaß 6.12.2026 (beim Prüfen der Veröffentlichung 2.10.78 gefunden): Verglichen
    wurde mit `__kennung__` — das ist ein FESTER Wert (»v2.10.0-beta.1«) und ändert
    sich nie. Folge: Eine frisch installierte 2.10.78 sah die Veröffentlichung
    »v2.10.78«, hielt sie für etwas anderes und bot sich selbst als Neuheit an.
    """
    from . import __fassung__, __kennung__
    if not kennzeichnung:
        return True
    eigene = {"v" + __fassung__, __fassung__, __kennung__}
    return kennzeichnung.strip() in eigene


def update_abfrage(adresse: str = "", zeitgrenze: float = 10.0) -> tuple[str, str]:
    """Fragt GitHub nach der neuesten Veröffentlichung.

    Rückgabe: (Kennzeichnung, Grund). Bei Erfolg ist der Grund ""; scheitert es, ist die
    Kennzeichnung "" und der Grund nennt die Ursache im Klartext.

    Warum der Grund mitgeliefert wird (26.11.2026): Die Windows-Fassung meldete „neuere
    Veröffentlichung ließ sich nicht lesen — die Update-Prüfung braucht eine
    Internetverbindung". Das war eine falsche Auskunft: der Satz galt für JEDE Ursache.
    Julius stand vor dem Rechner und konnte nicht wissen, was los war.

    Warum die LISTE und nicht /releases/latest: letzteres antwortet mit 404, solange alle
    Fassungen Vorab-Fassungen sind (26.11.2026 gemessen).
    """

    adresse = adresse or ("https://api.github.com/repos/Suilui1/text-schwaerzen-plus/releases")
    anfrage = urllib.request.Request(adresse, headers={
        "User-Agent": "text-schwaerzen", "Accept": "application/vnd.github+json"})
    # Zertifikatsliste mitgeben. Sie wird beim Start gelesen (15.12.2026): Im
    # gepackten Programm fehlt der Systemspeicher, und ein erst beim Klick geladener
    # certifi-Import scheiterte, wenn der PyInstaller-Ordner inzwischen weg war.
    from .aktualisierung import zertifikats_kontext
    oeffner = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=zertifikats_kontext()))
    try:
        with oeffner.open(anfrage, timeout=zeitgrenze) as antwort:
            roh = antwort.read()
    except Exception as fehler:
        return "", "%s: %s" % (type(fehler).__name__, fehler)
    try:
        liste = json.loads(roh.decode("utf-8", "replace"))
    except Exception as fehler:
        return "", "Antwort nicht lesbar (%s): %s" % (type(fehler).__name__, fehler)
    if isinstance(liste, dict) and liste.get("message"):
        # Zum Beispiel: „API rate limit exceeded"
        return "", "GitHub sagt: %s" % liste.get("message")
    if not isinstance(liste, list) or not liste:
        return "", "Die Liste der Veröffentlichungen ist leer."
    return str(liste[0].get("tag_name", "") or ""), ""


def update_assets(adresse: str = "", zeitgrenze: float = 15.0) -> list[dict]:
    """Die Dateien der neuesten Veröffentlichung (für das Herunterladen, „4b").

    Gleiche Vorsichtsmaßnahmen wie in update_abfrage: Zertifikatsliste (certifi), klare
    Fehlermeldung statt Absturz. Rückgabe: Liste mit name und browser_download_url.
    """

    adresse = adresse or ("https://api.github.com/repos/Suilui1/text-schwaerzen-plus/releases")
    anfrage = urllib.request.Request(adresse, headers={
        "User-Agent": "text-schwaerzen", "Accept": "application/vnd.github+json"})
    from .aktualisierung import zertifikats_kontext
    oeffner = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=zertifikats_kontext()))
    with oeffner.open(anfrage, timeout=zeitgrenze) as antwort:
        liste = json.loads(antwort.read().decode("utf-8", "replace"))
    if not isinstance(liste, list) or not liste:
        raise RuntimeError("Keine Veröffentlichung gefunden")
    return list(liste[0].get("assets") or [])


def neueste_fassung(adresse: str = "", zeitgrenze: float = 10.0) -> str:
    """Nur die Kennzeichnung (leer bei Fehler) — für Prüfskripte."""
    return update_abfrage(adresse, zeitgrenze)[0]


def ist_ergebnis(datei: Path) -> bool:
    """Hat die App diese Datei erzeugt? Nur solche darf die Liste löschen.

    Dieselbe Regel wie in Android (`istErgebnis = stufe.endsWith("-aus")`) und in der
    macOS-App: <name>-geschwaerzt.* oder <name>-markiert.* — Originale nie (25.11.2026).
    """
    name = datei.stem.lower()
    return namen.ist_bearbeitet(name)


def sprache_waehlen() -> str:
    """Deutsch erkennen — auf allen drei Systemen.

    Auf macOS lieferte `locale.getlocale()` nichts, deshalb erschien die Oberfläche
    englisch (24.11.2026 gesehen). Jetzt werden Umgebung, Systemsprache und der
    Windows-Name („German_Germany") geprüft.

    Seit 30.11.2026 hat eine GEWÄHLTE Sprache Vorrang (wie in der Android-Fassung):
    Julius — „die sprachauswahl nicht mehr vorhanden". Auf Android gibt es sie seit dem
    25.11.; auf dem Rechner fehlte sie ganz, die Oberfläche folgte nur dem System.
    """
    import locale
    import os
    import subprocess
    import sys

    gewaehlt = str(lade_einstellungen().get("sprache", "") or "")
    if gewaehlt in TEXTE:
        return gewaehlt

    kandidaten = [os.environ.get("LANGUAGE", ""), os.environ.get("LC_ALL", ""),
                  os.environ.get("LANG", "")]
    try:
        kandidaten.append(locale.getlocale()[0] or "")
    except Exception:
        pass
    try:
        kandidaten.append(locale.getdefaultlocale()[0] or "")
    except Exception:
        pass

    # macOS: die Systemsprache steht in den Einstellungen, nicht in der Umgebung.
    if sys.platform == "darwin":
        try:
            ausgabe = subprocess.run(["defaults", "read", "-g", "AppleLanguages"],
                                     capture_output=True, text=True, timeout=5).stdout
            # Die Ausgabe ist eine Liste: ( "de-DE" ) — deshalb jedes Wort einzeln prüfen.
            for zeile in ausgabe.replace("(", " ").replace(")", " ").replace('"', " ").split(","):
                if zeile.strip():
                    kandidaten.append(zeile.strip())
        except Exception:
            pass

    # Fünf Sprachen wie in der Mac-Fassung (27.11.2026): de, en, fr, es, zh.
    zuordnung = (
        (("de", "german", "deutsch", "ger"), "de"),
        (("fr", "french", "français", "francais", "fre"), "fr"),
        (("es", "spanish", "español", "espanol", "spa"), "es"),
        (("it", "italian", "italiano", "ita"), "it"),
        (("pt", "portuguese", "português", "portugues", "por"), "pt"),
        (("ja", "japanese", "日本語", "jpn"), "ja"),
        (("zh", "chinese", "中文", "chi"), "zh"),
        (("en", "english", "eng"), "en"),
    )
    for wert in kandidaten:
        text = (wert or "").lower().strip()
        for anf, sprache in zuordnung:
            if text.startswith(anf):
                return sprache
    return "en"


einstellungen.setze_sprachquelle(sprache_waehlen)


class App:
    """Das Fenster: Zustand, Oberfläche und die Wege zum Schwärzen."""
    def __init__(self, sprache: str = "de"):
        """Baut das Hauptfenster: Sprache, Farben, Leisten und die Dateiliste."""
        self.sprache = sprache
        self.t = TEXTE.get(sprache, TEXTE["de"])
        self.pdf_durchsuchbar = False
        # Bei zu breitem Inhalt (lange Sprache, schmaler Schirm) wird die Oberfläche
        # einmal kleiner gebaut; dieser Wert gilt dann für den zweiten Aufbau.
        self._skala_zwang: float | None = None
        self._skala_versuche = 0
        self.wurzel = tk.Tk()
        self.wurzel.minsize(440, 0)
        self._bauen()

    def _bauen(self) -> None:
        """Baut die ganze Oberfläche neu — für den Sprachwechsel am selben Fenster.

        Anlaß 30.11.2026: Der Sprachwechsel startete das Programm per
        `subprocess.Popen(sys.executable)` neu. Im PyInstaller-Paket zeigt
        `sys.executable` aber in den entpackten _MEI-Ordner — Julius sah:
        »Neustart gescheitert: [Errno 2] No such file or directory:
        /private/var/folders/…/_MEI…«. Jetzt wird das Fenster abgeräumt und
        mit der neuen Sprache neu gebaut: kein zweiter Prozeß, kein Pfad-Problem."""

        self.wurzel.title("Text schwärzen Plus")
        # Fenstersymbol (30.11.2026): Julius — »kein app symbol sichtbar«. Unter Windows
        # trug nur die EXE das Blütenbild; Fensterleiste und Taskleiste zeigten das
        # Tk-Standardsymbol. Jetzt bekommt das Fenster dasselbe Bild auf allen Systemen.
        try:
            pfad = self.symbol_pfad()
            if pfad is not None:
                self._symbol_bild = tk.PhotoImage(file=str(pfad))
                self.wurzel.iconphoto(True, self._symbol_bild)
        except Exception:
            pass

        # Tastenkürzel für den Dateidialog (14.12.2026): ⌘O / Strg+O, wie in
        # vergleichbaren Programmen. Nützlich auch, um den Systemdialog ohne Maus
        # zu prüfen (Sprache der Dateiauswahl).
        try:
            self.wurzel.bind_all("<Command-o>", lambda e: (self.datei_waehlen(), "break")[1])
            self.wurzel.bind_all("<Control-o>", lambda e: (self.datei_waehlen(), "break")[1])
        except Exception:
            pass

        # Farbsatz aus den Einstellungen („automatisch" = nach der Uhrzeit).
        from . import gestaltung as g
        gewaehlt = lade_einstellungen().get("darstellung", "automatisch")
        satz = gewaehlt if gewaehlt in g.FARBSAETZE else g.farbsatz_nach_uhrzeit()
        g.farbsatz_setzen(satz)
        try:
            g.SKALA = g.waehle_skala(None, self.wurzel.winfo_screenheight())
        except Exception:
            g.SKALA = 1.0
        # Zweiter Aufbau bei zu breitem Inhalt: die zuvor berechnete Skala gilt.
        if self._skala_zwang is not None:
            g.SKALA = self._skala_zwang
        # Schmale Schirme (14.12.2026, Intel-Mac 1280): Die Kopfleiste bleibt EINE
        # Zeile wie bisher; auf schmalen Schirmen wird die Oberfläche um 10 % kleiner,
        # damit »Beenden« nicht abgeschnitten wird. Auf breiten Schirmen ändert sich
        # nichts.
        try:
            if self.wurzel.winfo_screenwidth() < 1400:
                g.SKALA = min(g.SKALA, 0.9)
        except Exception:
            pass
        self.wurzel.configure(bg=g.FARBE_HINTERGRUND)

        # ---- Kopfleiste: Funktion zuerst, Einstellungen abgesetzt, Beenden rechts
        leiste = tk.Frame(self.wurzel, bg=g.FARBE_HINTERGRUND)
        leiste.pack(fill="x", padx=14, pady=(12, 6))
        tk.Label(leiste, text=self.t["titel"], bg=g.FARBE_HINTERGRUND,
                 fg=g.FARBE_SCHRIFT, font=g.schrift(18, fest=True, titel=True)
                 ).pack(side="left")

        def knopf(eltern, text, befehl, haupt=False, breite=None):
            """Legt einen runden Knopf rechts in eine Leiste."""
            k = g.RunderKnopf(eltern, text=text, command=befehl, haupt=haupt, breite=breite)
            k.pack(side="right", padx=(8, 0))
            return k

        knopf(leiste, self.t.get("k_beenden", "Beenden"), self.wurzel.destroy, haupt=True)

        # Einstellungen: Aussehen (Farbsatz) und Sprache
        # Die Namen der Farbsätze kommen aus dem Textkatalog — sonst stand im japanischen
        # Fenster „Abend" (29.11.2026 im Bild gesehen).
        self._satz_schluessel = list(g.FARBSAETZE)
        schluessel_namen = ("satz_tag", "satz_abend", "satz_nacht", "satz_neutral",
                            "satz_warm")
        self._satz_namen = [self.t.get(k, g.FARBSAETZE[s]["name"])
                            for s, k in zip(self._satz_schluessel, schluessel_namen)]
        # „Automatisch" gehörte von Anfang an als Vorgabe dazu (die Einstellung heißt
        # »automatisch« = nach der Uhrzeit), stand aber nicht in der Liste. Julius:
        # „beim aussehen fehlt die automatik". Jetzt der erste Eintrag.
        self._auto_name = self.t.get("satz_auto", "Automatisch")
        moeglich = [self._auto_name, *self._satz_namen]
        self.satz_var = tk.StringVar(
            value=self._satz_namen[self._satz_schluessel.index(satz)])
        auswahl = g.RundeAuswahl(leiste, self.satz_var, *moeglich,
                                 command=self.aussehen_wechseln)
        auswahl.pack(side="right")
        tk.Label(leiste, text=self.t.get("k_aussehen", "Aussehen"),
                 bg=g.FARBE_HINTERGRUND, fg=g.FARBE_LEISE,
                 font=g.schrift(10)).pack(side="right", padx=(0, 6))
        trenner = tk.Frame(leiste, width=1, bg=g.FARBE_RAHMEN, height=24)
        trenner.pack(side="right", padx=(14, 14))

        # Sprachwahl (30.11.2026). Acht Sprachen sind in TEXTE längst übersetzt — bisher
        # gab es keinen Weg, sie zu wählen; es galt nur die Systemsprache. Die Wahl wird
        # gespeichert und das Programm startet neu (wie `recreate()` auf Android).
        # Reihenfolge zählt: bei side="right" steht das ZULETZT gepackte links.
        # Deshalb erst das Feld, dann die Beschriftung — sonst stand „Deutsch  Sprache".
        sprach_wahl = g.RundeAuswahl(leiste,
                                     tk.StringVar(value=SPRACHNAMEN[self.sprache]),
                                     *SPRACHNAMEN.values(),
                                     command=self.sprache_wechseln,
                                     breite=140)
        sprach_wahl.pack(side="right", padx=(0, 6))
        tk.Label(leiste, text=self.t.get("k_sprache", "Sprache"),
                 bg=g.FARBE_HINTERGRUND, fg=g.FARBE_LEISE,
                 font=g.schrift(10)).pack(side="right", padx=(0, 6))

        # ---- Inhalt: Karten links, zuletzt bearbeitet rechts (14.12.2026)
        koerper = tk.Frame(self.wurzel, bg=g.FARBE_HINTERGRUND)
        koerper.pack(fill="both", expand=True, padx=18, pady=(8, 6))

        links = tk.Frame(koerper, bg=g.FARBE_HINTERGRUND)
        links.pack(side="left", fill="both", expand=True, padx=(0, 14))
        tk.Label(links, text=self.t["start_frage"], bg=g.FARBE_HINTERGRUND,
                 fg=g.FARBE_SCHRIFT, font=g.schrift(14, fest=True, titel=True)).pack(anchor="w")
        tk.Label(links, text=self.t.get("start_text", ""), bg=g.FARBE_HINTERGRUND,
                 fg=g.FARBE_LEISE, font=g.schrift(11), wraplength=560,
                 justify="left").pack(anchor="w", pady=(2, 10))

        karten = tk.Frame(links, bg=g.FARBE_HINTERGRUND)
        karten.pack(fill="both", expand=True)
        for art, titel, unten in (("bild", self.t["art_bild"], "JPG · PNG · TIFF"),
                ("pdf", "PDF", "A4"),
                                  ("text", self.t["art_text"], "TXT · CSV · MD")):
            self._karte(karten, art, titel, unten).pack(
                side="left", fill="both", expand=True, padx=(0, 8))

        g.RunderKnopf(links, text=self.t["k_stapel"], command=self.datei_waehlen,
                      haupt=True, breite=560).pack(anchor="w", pady=(12, 0))
        self.ablage_label = tk.Label(links, text=self.ablage_text(),
                                     bg=g.FARBE_HINTERGRUND, fg=g.FARBE_LEISE,
                                     font=g.schrift(10), wraplength=560,
                                     justify="left")
        self.ablage_label.pack(anchor="w", pady=(6, 0))
        self.update_rahmen: ttk.Frame | None = None
        self.update_knopf: ttk.Button | None = None
        self._update_eltern = links

        rechts = tk.Frame(koerper, bg=g.FARBE_KARTE)
        rechts.pack(side="right", fill="y")
        tk.Label(rechts, text=self.t["k_ergebnisse"], bg=g.FARBE_KARTE,
                 fg=g.FARBE_SCHRIFT, font=g.schrift(12, fest=True, titel=True)).pack(
                     anchor="w", padx=14, pady=(12, 6))
        self._zuletzt_buehne = tk.Frame(rechts, bg=g.FARBE_KARTE)
        self._zuletzt_buehne.pack(fill="both", expand=True)
        self._zuletzt_liste(self._zuletzt_buehne)

        # ---- Fuß
        fuss = tk.Frame(self.wurzel, bg=g.FARBE_HINTERGRUND)
        fuss.pack(fill="x", padx=18, pady=(4, 10))
        g.RunderKnopf(fuss, text=self.t["k_ablage"],
                      command=self.ablage_waehlen).pack(side="left")
        g.RunderKnopf(fuss, text=self.t.get("k_letzte", "Verlauf"),
                      command=self.letzte_zeigen).pack(side="left", padx=6)
        g.RunderKnopf(fuss, text=self.t.get("k_info", "Info"),
                      command=self.info_zeigen).pack(side="left")
        g.RunderKnopf(fuss, text=self.t.get("k_selbsttest", "Selbsttest…"),
                      command=self.selbsttest_zeigen).pack(side="left", padx=6)
        try:
            from . import __version__ as _fassung
        except Exception:
            _fassung = ""
        if _fassung:
            tk.Label(fuss, text=self.t.get("fassung", "Fassung") + " " + _fassung,
                     bg=g.FARBE_HINTERGRUND,
                     fg=g.FARBE_LEISE, font=g.schrift(9)).pack(side="right")

        self.wurzel.update_idletasks()
        platz = max(760, self.wurzel.winfo_screenwidth() - 24)
        bedarf = max(820, self.wurzel.winfo_reqwidth())
        self.wurzel.minsize(820, 540)
        breite = max(960, min(bedarf, platz))
        hoehe = max(600, min(self.wurzel.winfo_reqheight() + 12,
                             self.wurzel.winfo_screenheight() - 80))
        self.wurzel.geometry("%dx%d" % (breite, hoehe))
        self.wurzel.after(500, self.update_beim_start)

    @staticmethod
    def symbol_pfad():
        """Wo liegt das Blütenbild? Im Paket neben dem Programm, sonst im Quellordner."""
        import sys
        kandidaten = []
        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
            kandidaten.append(Path(sys._MEIPASS) / "icon.png")
            kandidaten.append(Path(sys.executable).parent / "icon.png")
        kandidaten.append(Path(__file__).resolve().parents[1] / "vorlage" / "icon.png")
        for p in kandidaten:
            if p.is_file():
                return p
        return None

    def sprache_wechseln(self, name: str, fragen: bool = True) -> None:
        """Sprache der Oberfläche wählen — gespeichert und SOFORT wirksam.

        Anlaß 30.11.2026: Die erste Fassung startete das Programm per
        `subprocess.Popen(sys.executable)` neu. Im PyInstaller-Paket zeigt
        `sys.executable` in den entpackten _MEI-Ordner; Julius sah »Neustart
        gescheitert: [Errno 2] No such file or directory: /private/var/…/_MEI…«.
        Jetzt wird das Fenster abgeräumt und mit der neuen Sprache neu gebaut:
        kein zweiter Prozeß, kein Pfad-Problem, gleiche Fensterposition.
        """
        code = next((k for k, n in SPRACHNAMEN.items() if n == name), None)
        if code is None or code == self.sprache:
            return
        daten = lade_einstellungen()
        daten["sprache"] = code
        speichere_einstellungen(daten)
        # Systemdialoge lesen die Sprache nur beim Start (macOS). Der Wechsel wird
        # deshalb nur GESCHRIEBEN; die Oberfläche wird sofort neu gebaut, der Dialog
        # folgt beim nächsten Start. Kein Neustart mitten im Betrieb — genau der
        # löste die Abstürze aus (14.12.2026: »deutsch nach englisch crash«).
        from .einstellungen import setze_apple_sprache, starte_neu
        if setze_apple_sprache(code):
            # Die Systemdialoge (Öffnen/Sichern) folgen der macOS-Sprache, die AppKit
            # nur beim Start liest. Deshalb einmal sauber neu starten — ohne Tk-Abräumen.
            instanz_freigeben()
            if starte_neu():
                import os
                os._exit(0)
        self.sprache = code
        self.t = TEXTE.get(code, TEXTE["de"])
        # Neue Sprache kann anders breit sein — Skala neu bestimmen lassen.
        self._skala_zwang = None
        self._skala_versuche = 0
        # Alles im Fenster abräumen und neu bauen (die Farbe kommt aus _bauen).
        for kind in self.wurzel.winfo_children():
            kind.destroy()
        self.wurzel.title("Text schwärzen Plus")
        self._bauen()
        self.wurzel.update_idletasks()

    # ---------------------------------------------------------------- Dialoge im Farbsatz
    def _dialog(self, titel: str, anhaengen: bool = True):
        """Ein Dialogfenster im geltenden Farbsatz (Hintergrund, Schrift, Knöpfe).

        Anlaß 29.11.2026: Stufe 2/3 — auch die Dialoge sollen aussehen wie das Hauptfenster,
        nicht wie Systemfenster.

        `anhaengen=False` (30.11.2026): Ein `transient`-Fenster FOLGT dem Hauptfenster auf
        dem Schirm. Julius: „das zuletzt bearbeitet fenster bewegt sich mir wenn text
        schwärzen fenster bewegt wird". Listen sind keine Dialoge — sie bleiben stehen.
        """
        from . import gestaltung as g
        fenster = tk.Toplevel(self.wurzel)
        fenster.title(titel)
        if anhaengen:
            fenster.transient(self.wurzel)
        fenster.configure(bg=g.FARBE_HINTERGRUND)
        rahmen = tk.Frame(fenster, bg=g.FARBE_HINTERGRUND)
        rahmen.pack(fill="both", expand=True, padx=16, pady=14)
        return fenster, rahmen

    def _klein(self, rahmen, text: str, gross: bool = False, leise: bool = False):
        """Beschriftung im Farbsatz."""
        from . import gestaltung as g
        return tk.Label(rahmen, text=text, bg=g.FARBE_HINTERGRUND,
                        fg=g.FARBE_LEISE if leise else g.FARBE_SCHRIFT,
                        font=g.schrift(15, fest=True, titel=True) if gross else g.schrift(11),
                        justify="left", wraplength=460)

    def _knopf(self, rahmen, text: str, befehl, haupt: bool = False, breite=None):
        """Legt einen runden Knopf mit der gewohnten Beschriftung an."""
        from . import gestaltung as g
        return g.RunderKnopf(rahmen, text=text, command=befehl, haupt=haupt, breite=breite)

    def _kaestchen(self, rahmen, text: str, variable):
        """Ankreuzfeld in den Farben des Farbsatzes (14.12.2026).

        Anlaß (Sichtprüfung): In der Tag-Ansicht malte `ttk.Checkbutton` einen dunklen
        Streifen hinter die Beschriftung — die Wortliste sah dadurch fleckig aus. Die
        eigenen Farben folgen Tag, Abend, Nacht und Kunstlicht.
        """
        from . import gestaltung as g
        return tk.Checkbutton(
            rahmen, text=text, variable=variable, anchor="w",
            bg=g.FARBE_HINTERGRUND, fg=g.FARBE_SCHRIFT,
            activebackground=g.FARBE_HINTERGRUND, activeforeground=g.FARBE_SCHRIFT,
            selectcolor=g.FARBE_KNOPF, highlightthickness=0, bd=0)

    def selbsttest_zeigen(self) -> None:
        """Führt den Selbsttest aus und zeigt jede Zeile im Fenster."""
        from . import gestaltung as g
        from .selbsttest import pruefe
        try:
            zeilen = pruefe()
        except Exception as fehler:
            zeilen = ["FEHL  Selbsttest nicht ausführbar: %s" % fehler]
        fenster, rahmen = self._dialog(self.t.get("k_selbsttest", "Selbsttest…"))
        tk.Label(rahmen, text="\n".join(zeilen), bg=g.FARBE_HINTERGRUND,
                 fg=g.FARBE_SCHRIFT, font=g.schrift(10), justify="left",
                 anchor="w").pack(anchor="w", pady=(0, 8))
        g.RunderKnopf(rahmen, text=self.t.get("k_schliessen", "Schließen"),
                      command=fenster.destroy).pack(anchor="e")

    def info_zeigen(self) -> None:
        """Zeigt Fassung, Fähigkeiten und Grenzen — in der gewählten Sprache."""
        from . import gestaltung as g
        fenster, rahmen = self._dialog(self.t.get("k_info", "Info"))
        try:
            from . import __version__ as fassung
        except Exception:
            fassung = "?"
        # Fester Name (30.11.2026): Julius — »verändert sich der angezeigte app name mit
        # der sprachauswahl?« Ja: hier stand self.t["titel"] (auf Spanisch »Ocultar texto«),
        # während Fenster und Ordner längst »Text schwärzen« heißen.
        self._klein(rahmen, "Text schwärzen Plus · " + str(fassung), gross=True).pack(anchor="w")
        # HÖHE NACH INHALT UND ROLLBALKEN (1.12.2026): Julius — »es kommt noch mehr«.
        # Das Feld war fest 18 Zeilen hoch und hatte keinen Rollbalken; alles darunter war
        # nicht erreichbar. Jetzt so hoch wie der Text (höchstens 28 Zeilen) und mit
        # Rollbalken, damit nichts verborgen bleibt.
        inhalt = self.t.get("info_text", "")
        zeilen = inhalt.count("\n") + 1
        hoehe = max(10, min(28, zeilen + 1))
        feld = tk.Frame(rahmen, bg=g.FARBE_LISTE, highlightthickness=0, bd=0)
        feld.pack(fill="both", expand=True, pady=(8, 8))
        text = tk.Text(feld, wrap="word", width=64, height=hoehe, relief="flat", bd=0,
                       bg=g.FARBE_LISTE, fg=g.FARBE_SCHRIFT, insertbackground=g.FARBE_SCHRIFT,
                       highlightthickness=0, font=g.schrift(11))
        rollbalken = ttk.Scrollbar(feld, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=rollbalken.set)
        rollbalken.pack(side="right", fill="y")
        text.insert("1.0", inhalt)
        # Quelltext-Verweis anklickbar (14.12.2026): öffnet den Browser nur auf Klick.
        import webbrowser
        verweise = (
            ("link_quelle", "github.com/Suilui1/text-schwaerzen-plus",
             "https://github.com/Suilui1/text-schwaerzen-plus"),
            ("link_site", "www.julius-k.de", "https://www.julius-k.de"),
        )

        def oeffne(ziel):
            def tun(_ereignis=None):
                webbrowser.open(ziel)
                return "break"
            return tun

        for marke, stelle_text, ziel in verweise:
            suche = "1.0"
            while True:
                stelle = text.search(stelle_text, suche, "end")
                if not stelle:
                    break
                ende = "%s+%dc" % (stelle, len(stelle_text))
                text.tag_add(marke, stelle, ende)
                suche = ende
            text.tag_configure(marke, foreground=g.FARBE_AUSWAHL, underline=True)
            text.tag_bind(marke, "<Button-1>", oeffne(ziel))
            text.tag_bind(marke, "<Enter>", lambda _e: text.configure(cursor="hand2"))
            text.tag_bind(marke, "<Leave>", lambda _e: text.configure(cursor=""))
        text.configure(state="disabled")
        text.pack(side="left", fill="both", expand=True)
        knoepfe = tk.Frame(rahmen, bg=g.FARBE_HINTERGRUND)
        knoepfe.pack(fill="x", pady=(4, 0))
        # Julius am 26.11.2026: „die win 10 version hat keine update funktion".
        # Jetzt dieselbe Frage wie in der Mac-App — nur über die LISTE der
        # Veröffentlichungen, weil /releases/latest bei Vorab-Fassungen 404 liefert.
        self._knopf(knoepfe, self.t.get("k_fertig", "Fertig") if "k_fertig" in self.t
                    else "OK", fenster.destroy, haupt=True).pack(side="right")
        self._knopf(knoepfe, self.t.get("k_update", "Auf Update prüfen"),
                    self.update_pruefen).pack(side="right", padx=(0, 8))
        # Spendenknopf wie im JamMan-Werkzeug (Julius, 29.11.2026) — gleicher Link.
        self._knopf(knoepfe, self.t.get("k_spenden", "Spenden"),
                    self.spenden_oeffnen).pack(side="right", padx=(0, 8))

    def spenden_oeffnen(self) -> None:
        """Öffnet den Spendenlink im Browser — derselbe wie im JamMan-Werkzeug."""
        ziel = ("https://www.paypal.com/donate/"
                "?hosted_button_id=PEJEFMSKUPA8C&currency_code=EUR")
        try:
            import webbrowser
            webbrowser.open(ziel)
        except Exception:
            from tkinter import messagebox
            messagebox.showinfo(self.t.get("k_spenden", "Spenden"), ziel)

    # ---------------------------------------------------------------- Update-Hinweis
    def aussehen_wechseln(self, name: str) -> None:
        """Farbsatz wählen — auch „Automatisch" (nach der Uhrzeit)."""
        from . import gestaltung as g
        if name == getattr(self, "_auto_name", "Automatisch"):
            satz = g.farbsatz_nach_uhrzeit()
            wert = "automatisch"
        else:
            satz = next((s for s, n in zip(self._satz_schluessel, self._satz_namen)
                         if n == name), g.farbsatz_nach_uhrzeit())
            wert = satz
        daten = lade_einstellungen()
        daten["darstellung"] = wert
        speichere_einstellungen(daten)
        g.farbsatz_setzen(satz)
        g.farbsatz_anwenden(self.wurzel)
        self.zeichne() if hasattr(self, "zeichne") else None

    def _update_hinweis_bauen(self) -> None:
        """Legt den Hinweis-Knopf beim ersten Bedarf an (über dem Beenden-Knopf)."""
        if self.update_rahmen is not None:
            return
        self.update_rahmen = ttk.Frame(self._update_eltern)
        self.update_knopf = ttk.Button(self.update_rahmen, text="",
                                       command=self.update_anspringen)
        self.update_knopf.pack(fill="x")

    def update_anspringen(self) -> None:
        """Holt die neue Fassung und setzt sie ein.

        Der Weg hängt am System: macOS hängt die DMG still ein und ersetzt die App, Windows
        startet den Installer über den Wächter, Linux entpackt das neue Paket. Gelingt das
        stille Einsetzen nicht, bleibt der alte Weg (DMG im Finder öffnen); das Programm
        schließt sich dann selbst, damit die App nicht im Weg steht.
        """
        import threading

        from . import aktualisierung as akt

        fassung = getattr(self, "_update_gezeigt", "") or ""
        if not fassung:
            import webbrowser
            try:
                webbrowser.open(akt.SEITE)
            except Exception:
                pass
            return

        stand = {"assets": [], "fehler": ""}

        def hole_liste():
            """Holt die Liste der Fassungen in einem eigenen Faden."""
            try:
                stand["assets"] = update_assets()
            except Exception as fehler:
                stand["fehler"] = "%s: %s" % (type(fehler).__name__, fehler)

        threading.Thread(target=hole_liste, daemon=True).start()

        # Kleines Fenster mit Fortschritt und klaren Meldungen.
        fenster, rahmen = self._dialog(self.t.get("update_titel", "Update-Prüfung"))
        meldung = self._klein(rahmen, self.t.get("update_holt",
                                                 "Neue Fassung %s wird geholt …") % fassung)
        meldung.pack(anchor="w")
        balken = ttk.Progressbar(rahmen, mode="determinate", maximum=100, length=380)
        balken.pack(anchor="w", pady=(8, 8))
        zustand = {"archiv": None, "ziel": None, "weg": None}

        def fortschritt(anteil: float) -> None:
            """Setzt den Fortschrittsbalken (aus dem Faden sicher über after)."""
            try:
                fenster.after(0, lambda: balken.configure(value=int(anteil * 100)))
            except Exception:
                pass

        def arbeite():
            """Läuft im Hintergrund und trägt das Ergebnis in stand ein."""
            import time
            fehlertext = ""
            while not stand["assets"] and not stand["fehler"]:
                time.sleep(0.1)
            try:
                if stand["fehler"]:
                    raise RuntimeError(stand["fehler"])
                archiv = akt.finde_installer(stand["assets"])
                if archiv is None:
                    raise RuntimeError(self.t.get("update_kein_paket",
                                                  "Für dieses System ist kein Paket dabei."))
                ziel = akt.ziel_ordner(fassung)
                datei = ziel.parent / archiv["name"]
                akt.lade(archiv["browser_download_url"], datei, fortschritt)
                # Gleich installieren statt nur entpacken (Julius, 2.12.2026:
                # »autoupdate möglich«). Der Rückgabewert sagt, welchen Weg das System geht.
                erfolg, weg = akt.installiere(datei, ziel)
                zustand["weg"] = weg if erfolg else None
                if erfolg and weg == "entpackt":
                    try:
                        datei.unlink()
                    except OSError:
                        pass
                    zustand["ziel"] = ziel
            except Exception as fehler:
                fehlertext = str(fehler)

            def fertig():
                """Setzt den Balken auf 100 Prozent, wenn die Arbeit durch ist."""
                try:
                    balken.configure(value=100)
                except Exception:
                    pass
                weg = zustand.get("weg")
                # 5.12.2026: Nach dem Ersetzen startet das Programm von selbst neu —
                # kein Ziehen im Finder, kein Suchen nach dem Neustart.
                if weg and weg.startswith("app-ersetzt:"):
                    app = weg.split(":", 1)[1]
                    meldung.config(text=self.t.get(
                        "update_neustart",
                        "Fertig. Die neue Fassung ist installiert — das Programm startet neu."))
                    akt.starte_neu(app)
                    # Die alte App schließt sich, damit der Neustart wirklich einer ist.
                    self.wurzel.after(1800, self.wurzel.destroy)
                    knopf = self._knopf(rahmen, self.t.get("k_schliessen", "Schließen"),
                                        lambda: (fenster.destroy(), self.wurzel.destroy()),
                                        haupt=True)
                    knopf.pack(anchor="w", pady=(6, 0))
                    return
                if weg == "installer":
                    # Windows: Der Installer kann die laufende EXE nicht ersetzen. Das
                    # Programm beendet sich deshalb SELBST (5.12.2026, nach Julius'
                    # Meldung »Fehlermeldung nach ›jetzt öffnen‹«) — der Wächter startet
                    # die neue Fassung, sobald der Installer fertig ist.
                    meldung.config(text=self.t.get(
                        "update_installer_laeuft",
                        "Die neue Fassung wird jetzt eingesetzt. Das Programm schließt "
                        "sich dafür und startet danach von selbst neu."))
                    knopf = self._knopf(rahmen, self.t.get("k_schliessen", "Schließen"),
                                        lambda: (fenster.destroy(), self.wurzel.destroy()),
                                        haupt=True)
                    knopf.pack(anchor="w", pady=(6, 0))
                    self.wurzel.after(1500, self.wurzel.destroy)
                    return
                if weg == "finder":
                    # Rückfallweg, wenn das stille Ersetzen nicht ging: die DMG ist im
                    # Finder offen. Das Programm schließt sich auch hier (5.12.2026, Julius:
                    # »nach update bestätigung, wenn das dmg offen ist die app schliessen«)
                    # — sonst lief die alte Fassung weiter, während der Nutzer sie ersetzen
                    # soll, und das Ersetzen scheiterte an der offenen App.
                    meldung.config(text=self.t.get(
                        "update_finder",
                        "Die neue Fassung liegt in »Downloads« und ist im Finder geöffnet. "
                        "Ziehen Sie die App in den Ordner »Programme« und bestätigen Sie "
                        "das Ersetzen. Das Programm schließt sich dafür jetzt — starten "
                        "Sie danach die neue Fassung."))
                    knopf = self._knopf(rahmen, self.t.get("k_schliessen", "Schließen"),
                                        lambda: (fenster.destroy(), self.wurzel.destroy()),
                                        haupt=True)
                    knopf.pack(anchor="w", pady=(6, 0))
                    self.wurzel.after(3000, self.wurzel.destroy)
                    return
                if zustand["ziel"] is not None:
                    neu_start = Path(zustand["ziel"]) / "start.py"
                    if neu_start.exists():
                        meldung.config(text=self.t.get(
                            "update_neustart",
                            "Fertig. Die neue Fassung ist installiert — das Programm "
                            "startet neu."))
                        akt.starte_neu(str(neu_start))
                        self.wurzel.after(1800, self.wurzel.destroy)
                        knopf = self._knopf(rahmen, self.t.get("k_schliessen", "Schließen"),
                                            lambda: (fenster.destroy(), self.wurzel.destroy()),
                                            haupt=True)
                        knopf.pack(anchor="w", pady=(6, 0))
                        return
                    meldung.config(text=self.t.get(
                        "update_fertig", "Fertig. Die neue Fassung liegt in: %s") % zustand["ziel"])
                    knopf = self._knopf(rahmen, self.t.get("update_ordner", "Ordner zeigen"),
                                        lambda: akt.ordner_zeigen(zustand["ziel"]), haupt=True)
                    knopf.pack(anchor="w", pady=(6, 0))
                else:
                    meldung.config(text=self.t.get("update_fehlgeschlagen",
                                                    "Das Holen ist gescheitert: %s") % fehlertext)
                    knopf = self._knopf(rahmen, self.t.get("update_browser", "Seite im Browser"),
                                        lambda: __import__("webbrowser").open(akt.SEITE))
                    knopf.pack(anchor="w", pady=(6, 0))
            try:
                fenster.after(0, fertig)
            except Exception:
                pass

        threading.Thread(target=arbeite, daemon=True).start()
        try:
            daten = lade_einstellungen()
            if getattr(self, "_update_gezeigt", ""):
                daten["update_angesehen"] = self._update_gezeigt
                speichere_einstellungen(daten)
        except Exception:
            pass
        if self.update_rahmen is not None:
            self.update_rahmen.pack_forget()

    def update_beim_start(self) -> None:
        """Einmal am Tag im Hintergrund nachsehen und ggf. den Hinweis zeigen.

        Der Hinweis ist ein Knopf: „Neu: <Fassung> — herunterladen". Erst der Klick holt
        und setzt die Fassung ein (seit 2.10.74 still: DMG einhängen, kopieren, neu
        starten). Ohne Klick wird nichts ersetzt.
        """
        try:
            import datetime

            daten = lade_einstellungen()
            if daten.get("update_sehen") is False:
                return
            heute = datetime.date.today().isoformat()
            if daten.get("update_geprueft") == heute:
                return
            daten["update_geprueft"] = heute
            speichere_einstellungen(daten)

            ergebnis = {"stand": None}

            def lauf():
                """Fragt die Fassungen ab (im Hintergrund)."""
                try:
                    ergebnis["stand"] = update_abfrage()
                except Exception:
                    ergebnis["stand"] = ("", "")

            threading.Thread(target=lauf, daemon=True).start()

            def nachsehen(versuche=20):
                # Fenster kann inzwischen geschlossen sein (nach dem Test oder Beenden).
                """Prüft, ob die Abfrage fertig ist, und trägt das Ergebnis ein."""
                try:
                    if not self.wurzel.winfo_exists():
                        return
                except Exception:
                    return
                if ergebnis["stand"] is None:
                    if versuche > 0:
                        self.wurzel.after(500, lambda: nachsehen(versuche - 1))
                    return
                neueste, _grund = ergebnis["stand"]
                if _ist_eigene_fassung(neueste):
                    return
                if daten.get("update_angesehen") == neueste:
                    return
                self._update_gezeigt = neueste
                self._update_hinweis_bauen()
                self.update_knopf.config(
                    text=self.t.get("update_knopf", "Neu: %s — herunterladen") % neueste)
                self.update_rahmen.pack(fill="x", pady=(8, 0))
                # Fenstergröße nachziehen (6.12.2026): Ohne das blieb der Knopf am
                # unteren Rand ABGESCHNITTEN — gemessen an 2.10.77: Fenster 1232x270,
                # vom Knopf war nur die Oberkante zu sehen, anklickbar war er nicht.
                # Die Größe wurde bisher nur beim Start und beim Sprachwechsel gesetzt.
                self.wurzel.after(60, self.groesse_nachziehen)

            self.wurzel.after(900, nachsehen)
        except Exception:
            pass

    def update_pruefen(self) -> None:
        """Fragt bei GitHub nach der neuesten Fassung und setzt sie auf Wunsch ein.

        Anlaß 6.12.2026 (Julius: »warum nicht gleich«): Der Knopf im Info-Fenster fragte
        »Jetzt herunterladen und installieren?« und öffnete bei »Ja« nur die
        Veröffentlichungsseite im Browser. Jetzt geht er denselben Weg wie der Hinweis:
        herunterladen, einsetzen, neu starten. Der Browser bleibt nur der Ausweg, wenn
        die Abfrage bei GitHub scheitert.
        """
        import webbrowser

        from . import __fassung__

        neueste, grund = update_abfrage()
        if not neueste:
            # Grund nennen UND den Ausweg anbieten: die Seite geht auch ohne Abfrage.
            frage = self.frage_knopf(
                self.t.get("update_titel", "Update-Prüfung"),
                [("ja", self.t.get("k_ja", "Ja")),
                 ("nein", self.t.get("k_nein", "Nein"))],
                text=self.t.get("update_unbekannt",
                           "Die Abfrage bei GitHub ist gescheitert.")
                + "\n\n" + self.t.get("update_grund", "Grund") + ": " + grund
                + "\n\n" + self.t.get("update_browser_frage",
                                        "Trotzdem die Veröffentlichungsseite im Browser öffnen?"))
            if frage == "ja":
                webbrowser.open("https://github.com/Suilui1/text-schwaerzen-plus/releases")
            return
        if _ist_eigene_fassung(neueste):
            messagebox.showinfo(self.t.get("update_titel", "Update-Prüfung"),
                                self.t.get("update_aktuell", "Das ist die neueste Fassung (%s).")
                                % neueste)
            return
        frage_text = self.t.get(
            "update_neuer",
            "Neu veröffentlicht: %s\n\nDiese Fassung ist %s.")
        # EIGENE KNÖPFE statt messagebox (1.12.2026): Julius' Bildschirmfoto zeigte
        # »No« und »Yes« in einer deutschen Oberfläche — messagebox beschriftet seine
        # Knöpfe in der Sprache des SYSTEMS. Außerdem war »Zur Veröffentlichung?«
        # mißverständlich: der Knopf öffnet die Veröffentlichungsseite im Browser.
        antwort = self.frage_knopf(
            self.t.get("update_titel", "Update-Prüfung"),
            [("ja", self.t.get("k_ja", "Ja")),
             ("nein", self.t.get("k_nein", "Nein"))],
            text=frage_text % (neueste, "v" + __fassung__)
                 + "\n\n" + self.t.get("update_laden_frage",
                                        "Jetzt herunterladen und installieren?"))
        if antwort == "ja":
            # Derselbe Weg wie der Hinweis: holen, einsetzen, neu starten.
            self._update_gezeigt = neueste
            self.update_anspringen()

    def groesse_nachziehen(self) -> None:
        """Vergrößert das Fenster, wenn der Inhalt nicht hineinpaßt."""
        try:
            self.wurzel.update_idletasks()
            platz = max(460, self.wurzel.winfo_screenwidth() - 24)
            breite = min(max(460, self.wurzel.winfo_reqwidth()), platz)
            hoehe = self.wurzel.winfo_reqheight() + 12
            self.wurzel.minsize(breite, hoehe)
            self.wurzel.geometry("%dx%d" % (breite, hoehe))
        except Exception:
            pass

    # ---------------------------------------------------------------- Ablage

    def ablage_text(self) -> str:
        """Meldet den eingestellten Ablageordner oder bittet, einen zu wählen."""
        ablage = lade_einstellungen().get("ablage")
        return ("Ablage: " + str(ablage)) if ablage else self.t["ablage_original"]

    def ablage_waehlen(self) -> None:
        """Fragt nach dem Ablageordner und merkt ihn in den Einstellungen."""
        ordner = filedialog.askdirectory(title=self.t["k_ablage"])
        if ordner:
            daten = lade_einstellungen()
            daten["ablage"] = ordner
            speichere_einstellungen(daten)
        self.ablage_label.config(text=self.ablage_text())

    # ---------------------------------------------------------------- Ablauf

    def datei_waehlen(self) -> None:
        """Fragt nach einer oder mehreren Dateien und öffnet sie (Stapel seit 14.12.2026)."""
        dateien = filedialog.askopenfilenames(
            title=self.t.get("k_datei", "Datei wählen"),
            filetypes=[("Bilder, PDF und Text",
                        "*.png *.jpg *.jpeg *.tif *.tiff *.webp *.pdf *.txt *.csv *.log *.md"),
                       ("Alle Dateien", "*.*")],
        )
        if not dateien:
            return
        self.dateien_oeffnen([Path(d) for d in dateien])

    def datei_waehlen_typ(self, art: str) -> None:
        """Eine Datei der gewählten Art (Bild, PDF, Text) — für die Karten."""
        filter_ = {
            "bild": ("Bilder", "*.png *.jpg *.jpeg *.tif *.tiff *.webp *.bmp"),
            "pdf": ("PDF", "*.pdf"),
            "text": ("Textdateien", "*.txt *.csv *.log *.md"),
        }.get(art)
        arten = [filter_, ("Alle Dateien", "*.*")] if filter_ else [("Alle Dateien", "*.*")]
        datei = filedialog.askopenfilename(
            title=self.t.get("k_datei", "Datei wählen"), filetypes=arten)
        if datei:
            self.dateien_oeffnen([Path(datei)])

    def _karte(self, eltern, art: str, titel: str, unten: str):
        """Große anklickbare Karte für eine Dateiart (14.12.2026)."""
        from . import gestaltung as g
        karte = tk.Frame(eltern, bg=g.FARBE_KARTE, cursor="hand2")
        tk.Frame(karte, bg=g.FARBE_KARTE).pack(expand=True)
        tk.Label(karte, text=titel, bg=g.FARBE_KARTE, fg=g.FARBE_SCHRIFT,
                 font=g.schrift(16, fest=True, titel=True), cursor="hand2").pack(pady=(20, 2))
        tk.Label(karte, text=unten, bg=g.FARBE_KARTE, fg=g.FARBE_LEISE,
                 font=g.schrift(10), cursor="hand2").pack()
        g.RunderKnopf(karte, text=self.t.get("k_oeffnen", "Öffnen…"),
                      command=lambda a=art: self.datei_waehlen_typ(a)).pack(pady=(10, 18))
        tk.Frame(karte, bg=g.FARBE_KARTE).pack(expand=True)
        for kind in (karte, *karte.winfo_children()):
            kind.bind("<Button-1>", lambda e, a=art: self.datei_waehlen_typ(a))
        return karte

    def _zuletzt_liste(self, eltern) -> None:
        """Zeigt die zuletzt bearbeiteten Dateien im rechten Kasten (14.12.2026)."""
        from . import gestaltung as g
        try:
            liste = json.loads(self._letzte_datei().read_text(encoding="utf-8"))
        except Exception:
            liste = []
        liste = [z for z in liste if Path(z).exists()]

        unten = tk.Frame(eltern, bg=g.FARBE_KARTE)
        unten.pack(side="bottom", fill="x")
        link = tk.Label(unten, text=self.t.get("k_alle_anzeigen", "Alle anzeigen…"),
                        bg=g.FARBE_KARTE, fg=g.FARBE_AUSWAHL, font=g.schrift(10),
                        cursor="hand2")
        link.pack(anchor="w", padx=14, pady=(2, 8))
        link.bind("<Button-1>", lambda e: self.ergebnisse_zeigen())

        bereich = tk.Frame(eltern, bg=g.FARBE_KARTE)
        bereich.pack(fill="both", expand=True)
        leinwand = tk.Canvas(bereich, bg=g.FARBE_KARTE, highlightthickness=0, bd=0)
        rollen = g.Rolllbalken(bereich, command=leinwand.yview)
        rollen.pack(side="right", fill="y", padx=(0, 4), pady=(0, 6))
        leinwand.configure(yscrollcommand=rollen.set)
        leinwand.pack(side="left", fill="both", expand=True)
        innen = tk.Frame(leinwand, bg=g.FARBE_KARTE)
        fenster_id = leinwand.create_window((0, 0), window=innen, anchor="nw")
        innen.bind("<Configure>",
                   lambda e: leinwand.configure(scrollregion=leinwand.bbox("all")))
        leinwand.bind("<Configure>",
                      lambda e: leinwand.itemconfigure(fenster_id, width=e.width))

        if not liste:
            tk.Label(innen, text=self.t.get("keine_letzte", "Noch keine Datei geöffnet"),
                     bg=g.FARBE_KARTE, fg=g.FARBE_LEISE, font=g.schrift(10),
                     wraplength=260, justify="left").pack(anchor="w", padx=14, pady=6)
            return
        for eintrag in reversed(liste[-8:]):
            self._zuletzt_eintrag(innen, Path(eintrag))

    def _zuletzt_eintrag(self, eltern, pfad: Path) -> None:
        """Eine Zeile: Name, Zeit, Klick öffnet sie IM PROGRAMM (14.12.2026).

        Anlaß (Julius): »wenn ich auf zuletzt bearbeitet ein dokument klicke geht ein
        anderes program auf«. Hier stand `oeffne_datei` (Systemprogramm). Jetzt gilt
        derselbe Weg wie beim Knopf »In der App öffnen«: Bild/PDF → Markier-Editor,
        Textdatei → der eigene Textweg.
        """
        from . import gestaltung as g
        zeile = tk.Frame(eltern, bg=g.FARBE_KARTE, cursor="hand2")
        zeile.pack(fill="x", padx=12, pady=2)
        # Der ganze Name bleibt sichtbar: Tk bricht an der angegebenen Breite um.
        # Vorher wurde bei 34 Zeichen mit »…« abgeschnitten; bei schmalem Feld wurde
        # der zentrierte Text zusätzlich an beiden Seiten beschnitten (15.12.2026).
        # Das Datum wird ZUERST rechts gepackt, damit es seine Breite behält; der Name
        # bekommt den Rest und setzt seine Umbruchbreite auf die eigene Breite. Sonst
        # schnitt das Datum in der gebauten App ab (15.12.2026, Tk 8.6, 960 px breit).
        tk.Label(zeile, text=self._zuletzt_wann(pfad), bg=g.FARBE_KARTE,
                 fg=g.FARBE_LEISE, font=g.schrift(9), cursor="hand2",
                 anchor="e").pack(side="right", anchor="n", padx=(8, 0))
        name = tk.Label(zeile, text=pfad.name, bg=g.FARBE_KARTE, fg=g.FARBE_SCHRIFT,
                        font=g.schrift(11, wichtig=True), cursor="hand2",
                        anchor="w", justify="left", wraplength=280)
        name.pack(side="left", fill="x", expand=True, anchor="n")

        def breite_setzen(ereignis) -> None:
            neu = max(80, ereignis.width - 4)
            if int(name.cget("wraplength")) != neu:
                name.configure(wraplength=neu)

        name.bind("<Configure>", breite_setzen)
        for kind in (zeile, *zeile.winfo_children()):
            kind.bind("<Button-1>", lambda e, p=pfad: self.in_app_oeffnen(p))

    def _zuletzt_auffrischen(self) -> None:
        """Baut die Zuletzt-Liste im laufenden Fenster neu.

        Anlaß 17.12.2026: Nach dem Speichern im Editor blieb die Liste stehen,
        weil sie nur beim ersten Aufbau gelesen wurde. Der Editor meldet eine
        erfolgreiche Speicherung über merke_datei; außerdem rufen die übrigen
        Speicherwege merke_datei auf.
        """
        buehne = getattr(self, "_zuletzt_buehne", None)
        if buehne is None:
            return
        try:
            if not buehne.winfo_exists():
                return
            for kind in buehne.winfo_children():
                kind.destroy()
        except tk.TclError:
            return
        self._zuletzt_liste(buehne)

    @staticmethod
    def _zuletzt_wann(pfad: Path) -> str:
        """Uhrzeit von heute, sonst Datum und Uhrzeit."""
        import datetime
        try:
            zeit = datetime.datetime.fromtimestamp(pfad.stat().st_mtime)
        except Exception:
            return ""
        if zeit.date() == datetime.date.today():
            return zeit.strftime("%H:%M")
        return zeit.strftime("%d.%m. %H:%M")

    def _letzte_datei(self) -> Path:
        """Pfad der Merkliste mit den zuletzt geöffneten Dateien."""
        ordner = Path.home() / ".config" / "text-schwaerzen"
        ordner.mkdir(parents=True, exist_ok=True)
        return ordner / "letzte.json"

    def merke_datei(self, datei: Path) -> None:
        """Hält die letzten acht Dateien fest (wie der Android-Verlauf)."""
        ziel = self._letzte_datei()
        try:
            liste = json.loads(ziel.read_text(encoding="utf-8"))
        except Exception:
            liste = []
        pfad = str(datei)
        liste = [z for z in liste if z != pfad]
        liste.append(pfad)
        try:
            ziel.write_text(json.dumps(liste[-8:], ensure_ascii=False, indent=1), encoding="utf-8")
        except Exception:
            pass
        self._zuletzt_auffrischen()

    def letzte_zeigen(self) -> None:
        """Zeigt die zuletzt geöffneten Dateien; ein Klick öffnet sie."""
        try:
            liste = json.loads(self._letzte_datei().read_text(encoding="utf-8"))
        except Exception:
            liste = []
        liste = [z for z in liste if Path(z).exists()]
        if not liste:
            messagebox.showinfo(self.t.get("k_letzte", "Letzte Dateien"),
                                self.t.get("keine_letzte", "Noch keine Datei geöffnet"))
            return
        from . import gestaltung as g
        fenster, rahmen = self._dialog(self.t.get("k_letzte", "Letzte Dateien"),
                                       anhaengen=False)
        for eintrag in reversed(liste):
            pfad = Path(eintrag)

            def oeffne(p: Path = pfad) -> None:
                """Öffnet die Datei aus der Merkliste und schließt das kleine Fenster."""
                fenster.destroy()
                self.datei_oeffnen(p)

            zeile = tk.Frame(rahmen, bg=g.FARBE_HINTERGRUND)
            zeile.pack(fill="x", pady=2)
            self._knopf(zeile, pfad.name, oeffne, haupt=True).pack(side="left")
            self._knopf(zeile, self.t.get("k_zeigen", "Im Dateimanager zeigen"),
                        lambda d=pfad: self.zeige_im_ordner(d)).pack(side="left", padx=6)
            # Nur den Eintrag wegnehmen — die Datei bleibt (Julius, 25.11.2026).
            ttk.Button(zeile, text=self.t.get("k_entfernen", "Aus Liste entfernen"),
                       command=lambda d=pfad, z=zeile: self.aus_liste_entfernen(d, z)   # type: ignore[misc]
                       ).pack(side="left", padx=2)
            # Löschen NUR für Ergebnisse; bei Originalen ist der Knopf grau.
            loeschen = ttk.Button(zeile, text=self.t.get("k_loeschen", "Löschen"),
                                  command=lambda d=pfad, z=zeile: self.loesche_aus_liste(d, z))   # type: ignore[misc]
            loeschen.pack(side="left", padx=2)
            if not ist_ergebnis(pfad):
                loeschen.state(["disabled"])
        ttk.Button(rahmen, text=self.t.get("k_fertig", "Fertig"),
                   command=fenster.destroy).pack(pady=(10, 0))

    def aus_liste_entfernen(self, datei: Path, zeile) -> None:
        """Nimmt den Eintrag aus der Merkliste — die Datei wird nicht angefaßt."""
        ziel = self._letzte_datei()
        try:
            liste = json.loads(ziel.read_text(encoding="utf-8"))
        except Exception:
            liste = []
        neu = [z for z in liste if z != str(datei)]
        try:
            ziel.write_text(json.dumps(neu, ensure_ascii=False, indent=1), encoding="utf-8")
        except Exception:
            pass
        zeile.destroy()

    def loesche_aus_liste(self, datei: Path, zeile) -> None:
        """Löscht ein ERGEBNIS samt Merkeintrag. Originale kommen hier nie an."""
        if not ist_ergebnis(datei):
            return
        if self.frage_knopf(
                self.t.get("k_loeschen", "Löschen"),
                [("ja", self.t.get("k_ja", "Ja")),
                 ("nein", self.t.get("k_nein", "Nein"))],
                text="%s\n\n%s" % (datei, self.t.get("loeschen_frage",
                                                      "Endgültig entfernen?"))) != "ja":
            return
        try:
            datei.unlink()
        except Exception as fehler:
            messagebox.showerror(self.t.get("k_loeschen", "Löschen"), str(fehler))
            return
        self.aus_liste_entfernen(datei, zeile)

    def ergebnisse_zeigen(self) -> None:
        """Zeigt die zuletzt bearbeiteten Dateien — auch die neben dem Original."""
        # Ablage aus den Einstellungen; ohne Angabe liegt alles neben dem Original,
        # dann suchen wir im Bilder-Ordner des Benutzers.
        eingestellt = lade_einstellungen().get("ablage")
        if eingestellt:
            ordner = Path(str(eingestellt))
        else:
            ordner = Path.home() / "Pictures"
            if not ordner.exists():
                ordner = Path.home() / "Bilder"
            if not ordner.exists():
                ordner = Path.home() / "Desktop"
        # Anlaß (27.11.2026): Julius — „sie werden auch nicht in der liste angezeigt".
        # Die Suche sah nur EINEN Ordner (Ablage oder Bilder); die Ergebnisse liegen aber
        # neben dem Original. Deshalb: Merkliste der geöffneten Dateien mitnehmen und in
        # deren Ordnern nach bearbeiteten Dateien sehen.
        kandidaten: list[Path] = []
        if Path(ordner).exists():
            kandidaten += [p for p in Path(ordner).glob("*") if namen.ist_bearbeitet(p.name)]
        try:
            gemerkt = json.loads(self._letzte_datei().read_text(encoding="utf-8"))
        except Exception:
            gemerkt = []
        for eintrag in gemerkt:
            alt_datei = Path(eintrag)
            if not alt_datei.parent.exists():
                continue
            kandidaten += [p for p in alt_datei.parent.glob(alt_datei.stem + "*")
                           if namen.ist_bearbeitet(p.name) and p.is_file()]
        # Doppelte raus, neueste zuerst
        gesehen: dict[str, Path] = {}
        for p in kandidaten:
            gesehen[str(p)] = p
        treffer = sorted(gesehen.values(), key=lambda p: p.stat().st_mtime, reverse=True)[:20]
        if not treffer:
            messagebox.showinfo(self.t.get("k_ergebnisse", "Ergebnisse"),
                                self.t.get("keine_ergebnisse",
                                           "Noch keine geschwärzte Datei in der Ablage."))
            return
        from . import gestaltung as g
        fenster, rahmen = self._dialog(self.t.get("k_ergebnisse", "Ergebnisse"),
                                       anhaengen=False)
        for datei in treffer:
            zeile = tk.Frame(rahmen, bg=g.FARBE_HINTERGRUND)
            zeile.pack(fill="x", pady=2)
            tk.Label(zeile, text=datei.name, width=42, anchor="w",
                     bg=g.FARBE_HINTERGRUND, fg=g.FARBE_SCHRIFT,
                     font=g.schrift(11, wichtig=True)).pack(side="left")
            # „In der App öffnen" statt einer fremden Anwendung (Julius, 27.11.2026:
            # „öffnen öffnet nicht in der app"). Bei Bildern und PDFs ist das der Editor.
            self._knopf(zeile, self.t.get("k_app", "In der App öffnen"),
                        lambda d=datei: self.in_app_oeffnen(d), haupt=True
                        ).pack(side="left", padx=6)
            self._knopf(zeile, self.t.get("k_zeigen", "Im Dateimanager zeigen"),
                        lambda d=datei: self.zeige_im_ordner(d)).pack(side="left", padx=6)
            self._knopf(zeile, self.t.get("k_loeschen", "Löschen"),
                        lambda d=datei, z=zeile: self.loesche_datei(d, z)).pack(side="left")
        self._knopf(rahmen, self.t.get("k_fertig", "Fertig"), fenster.destroy,
                    haupt=True).pack(anchor="e", pady=(10, 0))

    def zeige_im_ordner(self, datei: Path) -> None:
        """Oeffnet den Ordner mit der Datei - je System mit eigenem Befehl.

        Julius' Wunsch vom 25.11.2026; auf Android heisst es "Ordner im
        Dateimanager zeigen". macOS und Windows markieren die Datei gleich,
        Linux oeffnet nur den Ordner.
        """
        import subprocess
        import sys
        try:
            if sys.platform == "darwin":
                subprocess.Popen(["open", "-R", str(datei)])
            elif sys.platform.startswith("win"):
                subprocess.Popen(["explorer", "/select,", str(datei)])
            else:
                subprocess.Popen(["xdg-open", str(datei.parent)])
        except Exception as fehler:
            messagebox.showerror(self.t.get("k_zeigen", "Im Dateimanager zeigen"), str(fehler))

    def in_app_oeffnen(self, datei: Path) -> None:
        """Öffnet eine bearbeitete Datei IM PROGRAMM — nicht in einer fremden Anwendung.

        Anlaß (27.11.2026): Julius — „öffnen öffnet nicht in der app". Bei Bildern und PDFs
        ist das der Markier-Editor; Textdateien gehen an das Systemprogramm.
        """
        if not datei.exists():
            messagebox.showinfo(self.t.get("k_oeffnen", "Öffnen"),
                                str(datei) + "\n\n" + self.t.get("datei_fehlt", "Datei fehlt."))
            return
        if datei.suffix.lower() in {".txt", ".csv", ".log", ".md"}:
            # 30.11.2026: Julius — »in der app öffnen funktioniert nicht mit txt, editor
            # geht auf«. Hier stand `oeffne_extern` — das öffnete den Editor des Systems
            # (Notepad). Jetzt läuft der eigene Textdatei-Weg: schwärzen und daneben ablegen.
            self.textdatei_schwaerzen(datei)
            return
        from .editor import oeffne
        try:
            oeffne(datei, self.sprache, self.merke_datei)
        except Exception as fehler:
            messagebox.showerror(self.t.get("k_oeffnen", "Öffnen"), str(fehler))

    def oeffne_extern(self, datei: Path) -> None:
        """Öffnet eine Datei im Standardprogramm des Systems."""
        import subprocess
        import sys
        try:
            if sys.platform == "darwin":
                subprocess.Popen(["open", str(datei)])
            elif sys.platform.startswith("win"):
                import os
                os.startfile(str(datei))  # type: ignore[attr-defined]
            else:
                subprocess.Popen(["xdg-open", str(datei)])
        except Exception:
            messagebox.showinfo(self.t.get("k_oeffnen", "Öffnen"), str(datei))

    def loesche_datei(self, datei: Path, zeile) -> None:
        """Löscht eine Datei nach Rückfrage."""
        if self.frage_knopf(
                self.t.get("k_loeschen", "Löschen"),
                [("ja", self.t.get("k_ja", "Ja")),
                 ("nein", self.t.get("k_nein", "Nein"))],
                text="%s\n\n%s" % (datei.name, self.t.get("loeschen_frage",
                                                           "Endgültig entfernen?"))) != "ja":
            return
        try:
            datei.unlink()
            zeile.destroy()
        except Exception as fehler:
            messagebox.showerror(self.t.get("k_loeschen", "Löschen"), str(fehler))

    def datei_oeffnen(self, datei: Path) -> None:
        """Entscheidet an der Endung: Textdatei oder Bild/PDF."""
        self.merke_datei(datei)
        if datei.suffix.lower() in {".txt", ".csv", ".log", ".md"}:
            self.textdatei_schwaerzen(datei)
        else:
            self.verarbeite(datei)

    def dateien_oeffnen(self, dateien: list[Path]) -> None:
        """Eine Datei wie bisher, mehrere als Stapel (14.12.2026)."""
        if len(dateien) == 1:
            self.datei_oeffnen(dateien[0])
        else:
            self.verarbeite_viele(dateien)

    def verarbeite_viele(self, quellen: list[Path]) -> None:
        """Mehrere Dateien in einem Lauf — eine Stärke, Fortschritt je Datei."""
        from .stapel import bericht, verarbeite_stapel
        optionen = [("gezielt", self.t["k_gezielt"]), ("alles", self.t["k_alles"])]
        modus = self.frage_knopf(self.t["was_schwaerzen"], optionen,
                                 "%d Dateien" % len(quellen))
        if modus is None:
            return
        fenster, rahmen = self._dialog(self.t.get("fertig", "Fertig"))
        fenster.grab_set()
        beschriftung = ttk.Label(rahmen, text="…")
        beschriftung.pack(anchor="w", pady=(0, 8))
        balken = ttk.Progressbar(rahmen, length=420, maximum=len(quellen),
                                 mode="determinate")
        balken.pack(fill="x", pady=(0, 8))
        meldungen: queue.Queue = queue.Queue()

        def stand(nummer: int, gesamt: int, name: str, fertig: int,
                  seiten: int) -> None:
            meldungen.put((nummer, gesamt, name, fertig, seiten))

        ergebnis: dict = {}

        def arbeit() -> None:
            ergebnis["wert"] = verarbeite_stapel(quellen, modus, False, stand)

        faden = threading.Thread(target=arbeit, daemon=True)
        faden.start()

        def abschluss() -> None:
            fenster.destroy()
            eintraege = ergebnis.get("wert", [])
            for eintrag in eintraege:
                if eintrag.get("ziel"):
                    self.merke_datei(eintrag["ziel"])
            messagebox.showinfo(self.t.get("fertig", "Fertig"),
                                "\n".join(bericht(eintraege, self.sprache)))

        def nachsehen() -> None:
            try:
                while True:
                    nummer, gesamt, name, fertig, seiten = meldungen.get_nowait()
                    balken["value"] = max(0, nummer - 1)
                    text = "%d/%d — %s" % (nummer, gesamt, name)
                    if seiten:
                        text += "  ·  %s %d/%d" % (self.t["seite"], fertig, seiten)
                    beschriftung.config(text=text)
            except queue.Empty:
                pass
            if faden.is_alive():
                fenster.after(120, nachsehen)
            else:
                balken["value"] = len(quellen)
                fenster.after(250, abschluss)

        fenster.after(120, nachsehen)
        self.wurzel.wait_window(fenster)


    def textdatei_schwaerzen(self, datei: Path) -> None:
        """Textdatei schwärzen und daneben ablegen."""
        # PFAD statt Name (30.11.2026): Julius — »txt ansehen und suchen öffnet nichts«.
        # Der Aufruf gab nur den Dateinamen weiter; text_ansehen suchte ihn im
        # Arbeitsordner, fand nichts und kehrte still zurück.
        modus = self.frage_modus_text(str(datei))
        if modus is None:
            return
        from .textdatei import schwærze_datei
        try:
            ziel, zaehler, getroffen = schwærze_datei(Path(datei), modus)
        except Exception as fehler:
            messagebox.showerror(self.t.get("k_text", "Textdatei schwärzen"), str(fehler))
            return
        self.merke_datei(ziel)          # Ergebnis gehört in die Liste (27.11.2026)
        teile = ", ".join("%s %d" % (self.t.get("art_" + art, art), zahl)
                          for art, zahl in zaehler.items()) or self.t.get("nichts", "nichts")
        messagebox.showinfo(self.t["titel"],
                            "%s\n%s\n\n%s" % (ziel.name, teile, getroffen))

    def frage_modus_text(self, pfad: str = "") -> str | None:
        """Nur zwei Stufen — einen Rahmen und Markieren gibt es bei Text nicht.

        Dazu »Ansehen und suchen« (30.11.2026): Julius — »win10 txt weiterhin nur was
        schwärzen, kein betrachten und suchen im text möglich«. Der Knopf öffnet die Datei
        in einem eigenen Fenster: lesen, suchen, Treffer sehen. Geschwärzt wird weiter über
        die beiden Stufen — der Text wird NICHT bearbeitet, das ist Absicht.
        """
        from pathlib import Path as _Pfad
        anzeige = _Pfad(pfad).name if pfad else ""
        return self.frage_knopf(self.t["was_schwaerzen"],
                                [("gezielt", self.t["k_gezielt"]),
                                 ("alles", self.t["k_alles"]),
                                 ("ansehen", "Ansehen und suchen")], anzeige,
                                bei_ansehen=lambda: self.text_ansehen(pfad))

    def text_ansehen(self, dateiname: str) -> None:
        """Textdatei in einem eigenen Fenster zeigen und darin suchen."""
        from pathlib import Path as _Pfad

        from . import gestaltung as g
        pfad = _Pfad(dateiname)
        if not pfad.is_file():
            messagebox.showerror("Ansehen", "Datei nicht gefunden: " + str(pfad),
                                 parent=self.wurzel)
            return
        try:
            inhalt = pfad.read_text(encoding="utf-8", errors="replace")
        except Exception as fehler:
            messagebox.showerror("Ansehen", str(fehler), parent=self.wurzel)
            return
        fenster = tk.Toplevel(self.wurzel)
        fenster.title("Text ansehen — " + pfad.name)
        fenster.geometry("760x560")
        kopf = ttk.Frame(fenster, padding=8)
        kopf.pack(fill="x")
        begriff = tk.StringVar()
        g.RundesFeld(kopf, textvariable=begriff, breite=280).pack(side="left", padx=(0, 8))
        zaehler = ttk.Label(kopf, style="Palette.TLabel", text="")
        zaehler.pack(side="left", padx=8)

        rahmen = ttk.Frame(fenster, padding=(8, 0, 8, 8))
        rahmen.pack(fill="both", expand=True)
        text = tk.Text(rahmen, wrap="word", font=("Menlo", 12), bg="#faf7f3", fg="#1c1c1c",
                       insertbackground="#1c1c1c", relief="flat")
        text.insert("1.0", inhalt)
        # Quelltext-Verweis anklickbar (14.12.2026): öffnet den Browser nur auf Klick.
        import webbrowser
        verweise = (
            ("link_quelle", "github.com/Suilui1/text-schwaerzen-plus",
             "https://github.com/Suilui1/text-schwaerzen-plus"),
            ("link_site", "www.julius-k.de", "https://www.julius-k.de"),
        )

        def oeffne(ziel):
            def tun(_ereignis=None):
                webbrowser.open(ziel)
                return "break"
            return tun

        for marke, stelle_text, ziel in verweise:
            suche = "1.0"
            while True:
                stelle = text.search(stelle_text, suche, "end")
                if not stelle:
                    break
                ende = "%s+%dc" % (stelle, len(stelle_text))
                text.tag_add(marke, stelle, ende)
                suche = ende
            text.tag_configure(marke, foreground=g.FARBE_AUSWAHL, underline=True)
            text.tag_bind(marke, "<Button-1>", oeffne(ziel))
            text.tag_bind(marke, "<Enter>", lambda _e: text.configure(cursor="hand2"))
            text.tag_bind(marke, "<Leave>", lambda _e: text.configure(cursor=""))
        text.configure(state="disabled")
        balken = g.Rolllbalken(rahmen, command=text.yview)
        text.configure(yscrollcommand=balken.set)
        text.pack(side="left", fill="both", expand=True)
        balken.pack(side="right", fill="y")
        text.tag_configure("treffer", background="#ffe27a")

        def suchen() -> None:
            """Markiert alle Treffer des Suchbegriffs im Text."""
            text.configure(state="normal")
            text.tag_remove("treffer", "1.0", "end")
            wort = begriff.get()
            if not wort:
                zaehler.configure(text="")
                text.configure(state="disabled")
                return
            start = "1.0"
            zahl = 0
            erste = None
            while True:
                pos = text.search(wort, start, nocase=True, stopindex="end")
                if not pos:
                    break
                ende = "%s+%dc" % (pos, len(wort))
                text.tag_add("treffer", pos, ende)
                if erste is None:
                    erste = pos
                start = ende
                zahl += 1
            zaehler.configure(text="%d Treffer" % zahl)
            if erste:
                text.see(erste)
            text.configure(state="disabled")

        begriff.trace_add("write", lambda *_a: suchen())
        g.RunderKnopf(kopf, text="Suchen", command=suchen).pack(side="left", padx=4)
        g.RunderKnopf(kopf, text="Schließen", command=fenster.destroy).pack(side="right")

    def frage_knopf(self, titel: str, optionen: list[tuple[str, str]],
                    dateiname: str = "", bei_ansehen=None,
                    text: str = "") -> str | None:
        """Eine Rückfrage mit Knöpfen; gibt den Wert des gedrückten Knopfes zurück.

        Eigene Knöpfe statt `messagebox`: bei vier Knöpfen ist die Antwort nicht mehr
        eindeutig (so steht es auch in der macOS-Fassung). Abbrechen gibt None.
        """
        fenster, rahmen = self._dialog(titel)
        fenster.resizable(False, False)
        # Auf Windows erschien die Rückfrage HINTER dem Hauptfenster (Julius, 5.12.2026:
        # »es läßt sich nicht bearbeiten weil dialog hinter dem fenster«). Deshalb: erst
        # fertig zeichnen, dann nach vorn holen, den Fokus nehmen und kurz über allem halten.
        fenster.update_idletasks()
        fenster.lift()
        fenster.focus_force()
        fenster.attributes("-topmost", True)
        fenster.after(400, lambda: fenster.attributes("-topmost", False))
        fenster.grab_set()
        wahl: list[str | None] = [None]
        self._klein(rahmen, titel, gross=True).pack(anchor="w", pady=(0, 2))
        if text:
            # Ausführlicher Meldungstext (1.12.2026) — für Rückfragen wie die
            # Update-Prüfung, deren Inhalt mehr als eine Zeile braucht.
            ttk.Label(rahmen, text=text, style="Palette.TLabel",
                      wraplength=420, justify="left").pack(anchor="w", pady=(0, 8))
        if dateiname:
            # Der Name gehört dazu: sonst weiß niemand mehr, welche Datei gemeint ist,
            # wenn der Dateidialog geschlossen ist.
            self._klein(rahmen, dateiname, leise=True).pack(anchor="w", pady=(0, 8))

        def setze(wert: str) -> None:
            """Merkt den gewählten Wert und schließt den Dialog."""
            wahl[0] = wert
            fenster.destroy()

        for wert, text in optionen:
            if wert == "ansehen" and bei_ansehen is not None:
                # Öffnet das Textfenster, ohne die Rückfrage zu schließen (30.11.2026).
                self._knopf(rahmen, text, lambda: bei_ansehen()).pack(fill="x", pady=3)
                continue
            k = self._knopf(rahmen, text, lambda w=wert: setze(w))
            k.pack(fill="x", pady=3)
        self._knopf(rahmen, self.t["k_abbrechen"], fenster.destroy).pack(
            fill="x", pady=(10, 0))
        self.wurzel.wait_window(fenster)
        return wahl[0]

    def frage_modus(self, ist_pdf: bool, dateiname: str = "") -> str | None:
        """Fragt in zwei Schritten: erst das Vorgehen, dann die Feinheiten.

        Vorher standen vier Knöpfe auf einmal im Fenster („Wie stark schwärzen?").
        Julius hat am 25.11.2026 für die macOS-Fassung entschieden: zwei Schritte,
        alles so klar und einfach wie nötig. Die Tk-Fassung folgt jetzt nach.
        """
        erstes = self.frage_knopf(self.t["wie_vorgehen"],
                                  [("automatisch", self.t["k_auto"]),
                                   ("markieren", self.t["k_selbst"])],
                                  dateiname)
        if erstes is None:
            return None
        if erstes == "markieren":
            return "markieren"
        optionen = [("gezielt", self.t["k_gezielt"]), ("alles", self.t["k_alles"]),
                    ("worte", self.t["k_worte"])]
        if not ist_pdf:
            optionen.append(("bereich", self.t["k_rahmen"]))
        gewaehlt = self.frage_knopf(self.t["was_schwaerzen"], optionen, dateiname)
        if gewaehlt is None:
            return None
        # Nur bei PDFs: Bild-PDF (sicher) oder zusätzlich eine Textebene (durchsuchbar).
        self.pdf_durchsuchbar = False
        if ist_pdf:
            art = self.frage_pdf_art(dateiname)
            if art is None:
                return None
            self.pdf_durchsuchbar = art
        return gewaehlt

    def frage_worte(self, bildpfad: Path) -> set[str] | None:
        """Zeigt die erkannten Wörter zum Ankreuzen und gibt die Auswahl zurück."""
        woerter = erkenne_worte(bildpfad)
        zaehler: dict[str, int] = {}
        for wort in woerter:
            zaehler[wort.text] = zaehler.get(wort.text, 0) + 1
        if not zaehler:
            return set()

        from . import gestaltung as g
        fenster, rahmen_kopf = self._dialog(self.t["wort_titel"])
        fenster.grab_set()
        self._klein(rahmen_kopf, self.t["wort_text"], leise=True).pack(anchor="w", pady=(0, 8))
        rahmen_kopf.pack_forget()      # nur die Beschriftung behalten, Liste darunter

        leinwand = tk.Canvas(fenster, width=480, height=380, bg=g.FARBE_HINTERGRUND,
                             highlightthickness=0, bd=0)
        leinwand.pack(side="left", fill="both", expand=True, padx=(16, 0))
        rollbalken = ttk.Scrollbar(fenster, orient="vertical", command=leinwand.yview)
        rollbalken.pack(side="right", fill="y", padx=(0, 16))
        leinwand.configure(yscrollcommand=rollbalken.set)
        # Eigene Farbe statt ttk-Vorgabe (14.12.2026, Sichtprüfung): Der ttk-Rahmen
        # malte einen helleren Kasten hinter die Wörter, der nicht bis zum Rand ging.
        innen = tk.Frame(leinwand, bg=g.FARBE_HINTERGRUND)
        # BREITE MITNEHMEN (1.12.2026): Die Wortliste blieb ein schmaler Streifen links,
        # weil das Fenster im Canvas seine Wunschbreite behielt. Julius' Wunsch »Kästchen«
        # soll die Fläche füllen — jetzt folgt die Liste der Breite der Leinwand.
        fenster_id = leinwand.create_window((0, 0), window=innen, anchor="nw")
        leinwand.bind("<Configure>",
                      lambda ereignis: leinwand.itemconfigure(fenster_id,
                                                              width=ereignis.width))

        kaestchen: list[tuple[tk.BooleanVar, str]] = []
        for text, anzahl in sorted(zaehler.items(), key=lambda p: (-p[1], p[0])):
            var = tk.BooleanVar(value=False)
            beschriftung = "%s  (%d×)" % (text, anzahl) if anzahl > 1 else text
            self._kaestchen(innen, beschriftung, var).pack(anchor="w")
            kaestchen.append((var, text))
        innen.update_idletasks()
        leinwand.configure(scrollregion=leinwand.bbox("all"))

        ergebnis: list[set[str] | None] = [None]

        def alle(wert: bool) -> None:
            """Setzt alle Kästchen auf einmal."""
            for var, _ in kaestchen:
                var.set(wert)

        knoepfe = tk.Frame(fenster, bg=g.FARBE_HINTERGRUND)
        knoepfe.pack(side="bottom", fill="x", padx=16, pady=12)
        self._knopf(knoepfe, self.t["k_alle"], lambda: alle(True)).pack(side="left")
        self._knopf(knoepfe, self.t["k_keine"], lambda: alle(False)).pack(side="left", padx=6)

        def uebernehmen() -> None:
            """Übernimmt die angekreuzten Wörter und schließt den Dialog."""
            gewaehlt = {text for var, text in kaestchen if var.get()}
            ergebnis[0] = gewaehlt or None
            fenster.destroy()

        self._knopf(knoepfe, self.t["k_schwaerzen"], uebernehmen, haupt=True).pack(side="right")
        self._knopf(knoepfe, self.t["k_abbrechen"], fenster.destroy).pack(side="right", padx=6)
        self.wurzel.wait_window(fenster)
        return ergebnis[0]

    def frage_worte_pdf(self, quelle: Path) -> dict[int, set[str]] | None:
        """Wortliste je Seite — blättert durch das PDF und merkt die Auswahl je Seite.

        Anlaß 14.12.2026 (Julius: »Wortliste je Seite oder aus allen Seiten«):
        Bisher wurde nur Seite 1 erkannt, und die Auswahl galt für alle Seiten.
        Jetzt bleibt jede Auswahl bei ihrer Seite; die Seitenleiste zeigt »Seite X von N«.
        """
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        import tempfile
        from . import gestaltung as g

        dokument = fitz.open(quelle)
        anzahl = dokument.page_count
        auswahl: dict[int, set[str]] = {}
        kaestchen: list[tuple[tk.BooleanVar, str]] = []
        jetzt = [1]
        ergebnis: list[dict[int, set[str]] | None] = [None]
        tempdir = Path(tempfile.mkdtemp(prefix="ts-worte-"))

        fenster, rahmen = self._dialog(self.t["wort_titel"])
        fenster.grab_set()
        rahmen.pack_forget()
        kopf = tk.Frame(fenster, bg=g.FARBE_HINTERGRUND)
        kopf.pack(fill="x", padx=16, pady=(12, 0))
        self._klein(kopf, self.t["wort_text"], leise=True).pack(anchor="w")

        leiste = tk.Frame(fenster, bg=g.FARBE_HINTERGRUND)
        leiste.pack(fill="x", padx=16, pady=(8, 0))
        seite_text = tk.StringVar(value="")
        tk.Label(leiste, textvariable=seite_text, bg=g.FARBE_HINTERGRUND,
                 fg=g.FARBE_SCHRIFT, font=g.schrift(12)).pack(side="left")
        nav = tk.Frame(leiste, bg=g.FARBE_HINTERGRUND)
        nav.pack(side="right")

        leinwand = tk.Canvas(fenster, width=480, height=340, bg=g.FARBE_HINTERGRUND,
                             highlightthickness=0, bd=0)
        leinwand.pack(side="left", fill="both", expand=True, padx=(16, 0))
        rollbalken = ttk.Scrollbar(fenster, orient="vertical", command=leinwand.yview)
        rollbalken.pack(side="right", fill="y", padx=(0, 16))
        leinwand.configure(yscrollcommand=rollbalken.set)
        # Eigene Farbe statt ttk-Vorgabe (14.12.2026, Sichtprüfung): Der ttk-Rahmen
        # malte einen helleren Kasten hinter die Wörter, der nicht bis zum Rand ging.
        innen = tk.Frame(leinwand, bg=g.FARBE_HINTERGRUND)
        fenster_id = leinwand.create_window((0, 0), window=innen, anchor="nw")
        leinwand.bind("<Configure>",
                      lambda e: leinwand.itemconfigure(fenster_id, width=e.width))

        def sichern() -> None:
            auswahl[jetzt[0]] = {text for var, text in kaestchen if var.get()}

        def nav_anpassen() -> None:
            zurueck.config(state="normal" if jetzt[0] > 1 else "disabled")
            vor.config(state="normal" if jetzt[0] < anzahl else "disabled")

        def seite_zeigen(nummer: int) -> None:
            sichern()
            jetzt[0] = max(1, min(anzahl, nummer))
            seite_text.set("%s %d %s %d" % (self.t["seite"], jetzt[0],
                                            self.t["von"], anzahl))
            for kind in innen.winfo_children():
                kind.destroy()
            kaestchen.clear()
            try:
                pixmap = dokument[jetzt[0] - 1].get_pixmap(matrix=fitz.Matrix(2, 2),
                                                           alpha=False)
                bild = tempdir / ("seite-%d.png" % jetzt[0])
                pixmap.save(bild)
                woerter = erkenne_worte(bild)
            except Exception as fehler:
                self._klein(innen, "Erkennung fehlgeschlagen: %s" % fehler,
                            leise=True).pack(anchor="w")
                nav_anpassen()
                return
            zaehler: dict[str, int] = {}
            for wort in woerter:
                zaehler[wort.text] = zaehler.get(wort.text, 0) + 1
            for text, wie_oft in sorted(zaehler.items(), key=lambda p: (-p[1], p[0])):
                var = tk.BooleanVar(value=text in auswahl.get(jetzt[0], set()))
                beschriftung = ("%s  (%d×)" % (text, wie_oft) if wie_oft > 1
                                else text)
                self._kaestchen(innen, beschriftung, var).pack(anchor="w")
                kaestchen.append((var, text))
            innen.update_idletasks()
            leinwand.configure(scrollregion=leinwand.bbox("all"))
            nav_anpassen()

        zurueck = self._knopf(nav, "◀", lambda: seite_zeigen(jetzt[0] - 1))
        zurueck.pack(side="left")
        vor = self._knopf(nav, "▶", lambda: seite_zeigen(jetzt[0] + 1))
        vor.pack(side="left", padx=(6, 0))

        knoepfe = tk.Frame(fenster, bg=g.FARBE_HINTERGRUND)
        knoepfe.pack(side="bottom", fill="x", padx=16, pady=12)

        def alle(wert: bool) -> None:
            for var, _ in kaestchen:
                var.set(wert)

        self._knopf(knoepfe, self.t["k_alle"], lambda: alle(True)).pack(side="left")
        self._knopf(knoepfe, self.t["k_keine"], lambda: alle(False)).pack(side="left", padx=6)

        def uebernehmen() -> None:
            sichern()
            gewaehlt = {seite: menge for seite, menge in auswahl.items() if menge}
            ergebnis[0] = gewaehlt or None
            fenster.destroy()

        self._knopf(knoepfe, self.t["k_schwaerzen"], uebernehmen, haupt=True).pack(side="right")
        self._knopf(knoepfe, self.t["k_abbrechen"], fenster.destroy).pack(side="right", padx=6)

        seite_zeigen(1)
        try:
            self.wurzel.wait_window(fenster)
        finally:
            try:
                dokument.close()
            except Exception:
                pass
            for p in tempdir.glob("*.png"):
                p.unlink(missing_ok=True)
            try:
                tempdir.rmdir()
            except Exception:
                pass
        return ergebnis[0]

    def frage_vorschau(self, quelle: Path) -> set[str] | None:
        """Zeigt vor dem Schwärzen, welche Arten getroffen würden, und läßt sie abwählen.

        Anlaß 14.12.2026 (Julius: »Muster … mit Vorschau, damit falsche Treffer nicht
        mehr schaden«): Die Vorschau erkennt die erste Seite; angekreuzte Arten werden
        geschwärzt, abgewählte bleiben stehen. Ohne Treffer wird nichts geschrieben.
        """
        from . import gestaltung as g
        from .vorschau import sammle

        treffer = sammle(quelle)
        if not treffer:
            messagebox.showinfo(self.t.get("vorschau_titel", "Vorschau"),
                                self.t.get("vorschau_nichts",
                                           "Nichts erkannt — es würde nichts geschwärzt."))
            return None
        fenster, rahmen = self._dialog(self.t.get("vorschau_titel", "Vorschau"))
        fenster.grab_set()
        self._klein(rahmen, self.t.get("vorschau_hinweis",
                                       "Erkannt auf der ersten Seite. Ankreuzen, was "
                                       "geschwärzt werden soll."), leise=True).pack(
            anchor="w", pady=(0, 8))
        kaestchen: list[tuple[tk.BooleanVar, str]] = []
        for art, (anzahl, beispiele) in sorted(treffer.items(),
                                               key=lambda paar: (-paar[1][0], paar[0])):
            var = tk.BooleanVar(value=True)
            text = "%s (%d×)" % (regeln.bezeichnung(art, self.sprache), anzahl)
            self._kaestchen(rahmen, text, var).pack(anchor="w")
            kaestchen.append((var, art))
            if beispiele:
                self._klein(rahmen, "   " + " · ".join(beispiele), leise=True).pack(anchor="w")
        ergebnis: list[set[str] | None] = [None]
        knoepfe = tk.Frame(rahmen, bg=g.FARBE_HINTERGRUND)
        knoepfe.pack(fill="x", pady=(10, 0))

        def uebernehmen() -> None:
            gewaehlt = {art for var, art in kaestchen if var.get()}
            ergebnis[0] = gewaehlt or None
            fenster.destroy()

        self._knopf(knoepfe, self.t["k_schwaerzen"], uebernehmen, haupt=True).pack(side="left")
        self._knopf(knoepfe, self.t["k_abbrechen"], fenster.destroy).pack(side="right")
        self.wurzel.wait_window(fenster)
        return ergebnis[0]

    def frage_rahmen(self, bildpfad: Path) -> tuple[int, int, int, int] | None:
        """Läßt einen Rahmen im Bild ziehen und gibt seine Koordinaten zurück."""
        with Image.open(bildpfad) as bild:
            anzeige = bild.convert("RGB").copy()
        breite, hoehe = anzeige.size
        faktor = min(1.0, 900 / breite, 640 / hoehe)
        klein = anzeige.resize((int(breite * faktor), int(hoehe * faktor)))

        fenster = tk.Toplevel(self.wurzel)
        fenster.title(self.t["rahmen_titel"])
        fenster.transient(self.wurzel)
        fenster.grab_set()
        foto = ImageTk.PhotoImage(klein)
        leinwand = tk.Canvas(fenster, width=klein.width, height=klein.height)
        leinwand.pack()
        leinwand.create_image(0, 0, anchor="nw", image=foto)
        # Tk hält Bilder nur, wenn eine Referenz daran hängt — das ist ein Canvas-Attribut,
        # das mypy nicht kennt.
        leinwand.image = foto  # type: ignore[attr-defined]

        zustand: dict[str, float] = {}
        rechteck: list[int] = [0]

        def starten(event) -> None:
            """Merkt den Anfangspunkt beim Ziehen."""
            zustand["x"] = event.x
            zustand["y"] = event.y

        def ziehen(event) -> None:
            """Zeichnet den Rahmen während des Ziehens."""
            if "x" not in zustand:
                return
            if rechteck[0]:
                leinwand.delete(rechteck[0])
            rechteck[0] = leinwand.create_rectangle(zustand["x"], zustand["y"], event.x, event.y,
                                                    outline="green", width=2)

        leinwand.bind("<ButtonPress-1>", starten)
        leinwand.bind("<B1-Motion>", ziehen)

        ergebnis: list[tuple[int, int, int, int] | None] = [None]

        def uebernehmen(_event=None) -> None:
            """Übernimmt den gezogenen Rahmen und schließt das Fenster."""
            kasten = leinwand.coords(rechteck[0]) if rechteck[0] else None
            if not kasten:
                ergebnis[0] = None
            else:
                x1, y1, x2, y2 = kasten
                ergebnis[0] = (int(min(x1, x2) / faktor), int(min(y1, y2) / faktor),
                               int(max(x1, x2) / faktor), int(max(y1, y2) / faktor))
            fenster.destroy()

        leinwand.bind("<Return>", uebernehmen)
        ttk.Button(fenster, text=self.t["k_schwaerzen"], command=uebernehmen).pack(pady=6)
        fenster.wait_window()
        return ergebnis[0]

    def oeffne_editor(self, quelle: Path) -> None:
        """„Selbst markieren" — der Markier-Editor, mit allen PDF-Seiten.

        Fehlt PyMuPDF (nur bei PDF nötig) oder scheitert das Öffnen, erscheint eine
        Meldung statt eines Absturzes: bis 25.11.2026 wäre hier ein Traceback
        erschienen, und das Fenster hätte wortlos nichts getan.
        """
        try:
            from .editor import oeffne
            oeffne(Path(quelle), self.sprache, self.merke_datei)
        except ImportError as fehler:
            messagebox.showerror(self.t["k_selbst"],
                                 "PyMuPDF fehlt — PDFs lassen sich nicht öffnen.\n"
                                 "pip install pymupdf\n\n%s" % fehler)
        except Exception as fehler:
            messagebox.showerror(self.t["k_selbst"],
                                 "%s\n\n%s" % (quelle.name, fehler))

    def verarbeite(self, quelle: Path) -> None:
        """Führt eine Datei durch den gewählten Weg (Bild oder PDF, Stärke, Wörter)."""
        ist_pdf = quelle.suffix.lower() == ".pdf"
        modus = self.frage_modus(ist_pdf, quelle.name)
        if not modus:
            return
        if modus == "markieren":
            self.oeffne_editor(quelle)
            return

        erlaubt: set[str] | None = None
        if modus == "gezielt":
            erlaubt = self.frage_vorschau(quelle)
            if erlaubt is None:
                self.wurzel.deiconify()
                return
        worte: set[str] | dict[int, set[str]] = set()
        if modus == "worte":
            if ist_pdf:
                # WORTE JE SEITE (14.12.2026): Der Dialog blättert durch das PDF.
                gewaehlt = self.frage_worte_pdf(quelle)
            else:
                gewaehlt = self.frage_worte(quelle)
            if not gewaehlt:
                self.wurzel.deiconify()
                return
            worte = gewaehlt

        behalten = None
        if modus == "bereich":
            behalten = self.frage_rahmen(quelle)
            if behalten is None:
                return

        ziel = ziel_pfad(quelle)
        if ist_pdf:
            self.zeige_fortschritt(quelle, ziel, modus, worte, behalten,
                                   self.pdf_durchsuchbar, erlaubt)
        else:
            zahlen = schwaeze_datei(quelle, ziel, modus, worte, behalten,
                                     erlaubt=erlaubt)
            self.merke_datei(ziel)      # Ergebnis gehört in die Liste (27.11.2026)
            self.zeige_ergebnis(ziel, zahlen, {"modus": modus, "worte": worte})

    def berichts_text(self, ziel: Path, zahlen: dict) -> str:
        """Formuliert den Schlußbericht aus den gefundenen Arten."""
        if not zahlen:
            return self.t.get("nichts_gefunden",
                              "nichts Sensibles gefunden") + "\n\n" + str(ziel)
        teile = ", ".join("%s %d" % (regeln.bezeichnung(art, self.sprache), n)
                          for art, n in sorted(zahlen.items()))
        return teile + "\n\n" + str(ziel)

    def zeige_ergebnis(self, ziel: Path, zahlen: dict, pruef: dict | None = None) -> None:
        """Zeigt das Ergebnis: Bericht, Prüfhinweis und Knopf zum Öffnen.

        Anlaß 12.12.2026 (Julius: »ist die text app DAU«): Ein Laie findet die
        Ergebnisdatei neben dem Original nicht und sieht den schwarzen Balken als
        Beweis. Der Hinweis sagt, daß ein Blick nötig bleibt.
        """
        from . import gestaltung as g
        fenster, rahmen = self._dialog(self.t.get("fertig", "Fertig"))
        fenster.grab_set()
        self._klein(rahmen, self.berichts_text(ziel, zahlen)).pack(anchor="w", pady=(0, 6))
        self._klein(rahmen, self.t["ergebnis_hinweis"], leise=True).pack(anchor="w", pady=(0, 10))
        knoepfe = tk.Frame(rahmen, bg=g.FARBE_HINTERGRUND)
        knoepfe.pack(fill="x")
        self._knopf(knoepfe, self.t["ergebnis_oeffnen"],
                    lambda: self.oeffne_datei(ziel), haupt=True).pack(side="left")
        if pruef is not None:
            def pruefen() -> None:
                from .pdf import pruefe_ergebnis
                zeilen = pruefe_ergebnis(ziel, pruef.get("modus", ""),
                                         pruef.get("worte"),
                                         pruef.get("durchsuchbar", False),
                                         ui=self.sprache)
                messagebox.showinfo(self.t.get("pruefen", "Prüfen"),
                                    "\n".join(zeilen))
            self._knopf(knoepfe, self.t.get("pruefen", "Prüfen"),
                        pruefen).pack(side="left", padx=(6, 0))
        self._knopf(knoepfe, self.t.get("k_schliessen", "Schließen"),
                    fenster.destroy).pack(side="right")
        self.wurzel.wait_window(fenster)

    def oeffne_datei(self, pfad: Path) -> None:
        """Öffnet die Datei im Standardprogramm des Systems."""
        import os
        import subprocess
        import sys
        try:
            if os.name == "nt":
                os.startfile(str(pfad))  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(pfad)])
            else:
                subprocess.Popen(["xdg-open", str(pfad)])
        except Exception:
            pass

    def frage_pdf_art(self, dateiname: str = "") -> bool | None:
        """Fragt, wie das PDF gespeichert wird: sicher (Vorgabe) oder durchsuchbar.

        Anlaß 12.12.2026: Die dritte Knopffrage war für Laien zu technisch. Jetzt
        ein Kästchen mit einem Satz Erklärung; die Vorgabe bleibt das sichere Bild-PDF.
        """
        from . import gestaltung as g
        fenster, rahmen = self._dialog(self.t["pdf_titel"])
        fenster.grab_set()
        if dateiname:
            self._klein(rahmen, dateiname, gross=True).pack(anchor="w", pady=(0, 6))
        self._klein(rahmen, self.t["pdf_hinweis"]).pack(anchor="w", pady=(0, 8))
        var = tk.BooleanVar(value=False)
        self._kaestchen(rahmen, self.t["pdf_kasten"], var).pack(anchor="w")
        self._klein(rahmen, self.t["pdf_erklaerung"], leise=True).pack(anchor="w", pady=(2, 10))
        ergebnis: list[bool | None] = [None]

        def weiter() -> None:
            ergebnis[0] = bool(var.get())
            fenster.destroy()

        knoepfe = tk.Frame(rahmen, bg=g.FARBE_HINTERGRUND)
        knoepfe.pack(fill="x")
        self._knopf(knoepfe, self.t["pdf_weiter"], weiter, haupt=True).pack(side="left")
        self._knopf(knoepfe, self.t["k_abbrechen"], fenster.destroy).pack(side="right")
        self.wurzel.wait_window(fenster)
        return ergebnis[0]

    def zeige_fortschritt(self, quelle: Path, ziel: Path, modus: str,
                          worte: set[str] | dict[int, set[str]], behalten,
                          durchsuchbar: bool = False,
                          erlaubt: set[str] | None = None) -> None:
        """Zeigt den Fortschritt beim Schwärzen und fragt nach der Stärke."""
        fenster = tk.Toplevel(self.wurzel)
        # Vorher stand hier „Wie stark schwärzen?" — die Frage ist aber längst
        # beantwortet, das Fenster zeigt den Fortschritt.
        fenster.title(self.t["titel"])
        fenster.transient(self.wurzel)
        fenster.grab_set()
        beschriftung = ttk.Label(fenster, text="…")
        beschriftung.pack(padx=20, pady=(16, 6))
        balken = ttk.Progressbar(fenster, length=360, mode="determinate")
        balken.pack(padx=20, pady=(0, 16))
        meldungen: queue.Queue = queue.Queue()

        def stand(fertig: int, gesamt: int) -> None:
            """Meldet den Fortschritt aus dem Arbeitsfaden an die Oberfläche."""
            meldungen.put((fertig, gesamt))

        ergebnis: dict = {}

        def arbeit() -> None:
            """Schwärzt das PDF im Hintergrund."""
            ergebnis["wert"] = schwaeze_pdf(quelle, ziel, modus, worte, behalten,
                                            sprache="deu", stand=stand,
                                            durchsuchbar=durchsuchbar,
                                            erlaubt=erlaubt)

        faden = threading.Thread(target=arbeit, daemon=True)
        faden.start()

        def nachsehen() -> None:
            """Holt Fortschrittsmeldungen ab und zeichnet den Balken."""
            try:
                while True:
                    fertig, gesamt = meldungen.get_nowait()
                    balken["maximum"] = gesamt
                    balken["value"] = fertig
                    beschriftung.config(text="%s %d %s %d" % (self.t["seite"], fertig,
                                                              self.t["von"], gesamt))
            except queue.Empty:
                pass
            if faden.is_alive():
                fenster.after(120, nachsehen)
            else:
                fenster.destroy()
                _seiten, zahlen = ergebnis.get("wert", (0, {}))
                if ziel.exists():
                    self.merke_datei(ziel)   # Ergebnis gehört in die Liste (27.11.2026)
                self.zeige_ergebnis(ziel, zahlen, {"modus": modus, "worte": worte,
                                                   "durchsuchbar": durchsuchbar})

        fenster.after(120, nachsehen)
        self.wurzel.wait_window(fenster)

    def laufen(self) -> int:
        """Läuft, bis das Fenster geschlossen wird (mainloop)."""
        self.wurzel.mainloop()
        return 0


_SPERRE = None


def instanz_freigeben() -> None:
    """Gibt die Instanzsperre frei — für den Neustart nach einem Sprachwechsel.

    Ohne das würde die neue Instanz »läuft bereits« melden, weil die alte beim
    Start des Neustarts noch lebt (14.12.2026).
    """
    global _SPERRE
    datei = _SPERRE
    _SPERRE = None
    if datei is None:
        return
    try:
        import fcntl
        fcntl.flock(datei.fileno(), fcntl.LOCK_UN)
    except Exception:
        pass
    try:
        datei.close()
    except Exception:
        pass


def _einzelinstanz_sperre():
    """Sorgt dafür, daß nur EIN Programm läuft (5.12.2026).

    Anlaß: Julius — »die app öffnet scheinbar doppelt wenn man aus versehen doppelt
    auf icon tippt«. PyInstaller startet ohnehin zwei Prozesse (Starthilfe + Programm);
    ein zweiter Klick kam als zweites Fenster dazu — und der Installer konnte die
    Dateien danach nicht ersetzen.

    Rückgabe: (halteschluessel, schon_da) — `schon_da` heißt: es läuft bereits eines.
    Ist der Schlüssel None, konnte nichts gesperrt werden (dann läuft es wie bisher).
    """
    import os
    import tempfile
    ordner = os.path.join(tempfile.gettempdir(), "text-schwaerzen-plus")
    try:
        os.makedirs(ordner, exist_ok=True)
        pfad = os.path.join(ordner, "laeuft.lock")
        # Die Datei bleibt absichtlich offen: solange sie offen ist, hält sie die
        # Sperre. Ein `with` würde sie beim Verlassen wieder freigeben.
        datei = open(pfad, "a+b")  # noqa: SIM115
    except OSError:
        return None, False
    try:
        if os.name == "nt":
            import msvcrt
            datei.seek(0)
            msvcrt.locking(datei.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(datei.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (OSError, ImportError):
        return datei, True
    global _SPERRE
    _SPERRE = datei
    return datei, False


def laufe() -> int:
    """Startet das Fensterprogramm (nur eine Instanz) und liefert den Rückgabewert."""
    _sperre, schon_da = _einzelinstanz_sperre()
    if schon_da:
        # Beim Neustart nach einem Sprachwechsel kann die neue Instanz eine Sekunde
        # zu früh sein. Kurz warten und erneut greifen (14.12.2026).
        import time
        for _ in range(25):
            time.sleep(0.1)
            if _sperre is not None:
                try:
                    _sperre.close()
                except Exception:
                    pass
            _sperre, schon_da = _einzelinstanz_sperre()
            if not schon_da:
                break
    if schon_da:
        # Ein zweiter Klick soll kein zweites Fenster öffnen, sondern nur sagen, dass
        # das Programm schon läuft.
        try:
            from tkinter import messagebox
            fenster = tk.Tk()
            fenster.withdraw()
            messagebox.showinfo("Text schwärzen Plus",
                                "Das Programm läuft bereits.")
            fenster.destroy()
        except Exception:
            print("Text schwärzen Plus läuft bereits.")
        return 0
    app = App(sprache_waehlen())
    # Prüfweg (nicht in der Oberfläche): --sprachtest <code> löst nach dem Start
    # denselben Weg aus wie die Sprachwahl — für die automatische Prüfung.
    import sys
    if "--sprachtest" in sys.argv:
        stelle = sys.argv.index("--sprachtest")
        if stelle + 1 < len(sys.argv):
            name = SPRACHNAMEN.get(sys.argv[stelle + 1], sys.argv[stelle + 1])
            app.wurzel.after(1200, lambda: app.sprache_wechseln(name, fragen=False))
    return app.laufen()
