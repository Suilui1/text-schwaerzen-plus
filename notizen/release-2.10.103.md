# Text schwärzen Plus 2.10.103 — Linux-Paket .deb korrigiert

- **Das Linux-Paket (.deb) installiert die Tk-Bildkomponente jetzt mit.** Es hängt jetzt
  von `python3-pil.imagetk` ab; dieses Paket fehlte bisher, deshalb konnte eine frische
  .deb-Installation beim Start scheitern.
- **Das Snap-Paket war nicht betroffen.**
- Die Anwendung selbst und die anderen Betriebssysteme bleiben unverändert; dies ist
  eine Wartungsfassung.
