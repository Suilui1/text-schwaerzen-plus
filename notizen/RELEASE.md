# Text schwärzen Plus 2.10.88

## Aufgeräumt, nichts Neues

Diese Fassung bringt das Programm auf denselben Stand wie 2.10.87 — nur sauberer:

- **Fünfzehn Stilbefunde der Code-Analyse behoben:** unbenutzte Importe und Variablen,
  doppelt eingebundene Module, ein unnötiges Lambda, eine Rückgabe mit wechselnder
  Länge und eine mißverständliche Schreibweise in der Android-App.
- **Achtundfünfzig bewußt stille Ausnahmen wurden einzeln angesehen** und mit
  Begründung als gewollt abgewiesen. Dort wird zum Beispiel geprüft, ob ein
  Fenster eine Farbe hat, oder ein Prozess beim Aufräumen beendet — ein Fehler
  hat dort keine Folge, und lautes Melden wäre nur Lärm.
- **Vier zyklische Importe bleiben offen.** Sie funktionieren, sind aber ein
  Umbau für einen eigenen Tag — nicht für eine Aufräumfassung.
