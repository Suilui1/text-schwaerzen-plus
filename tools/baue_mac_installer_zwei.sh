#!/bin/bash
# Baut aus ZWEI Apps (Apple Silicon und Intel) ein DMG und ein PKG.
#
# Anlaß 6.12.2026 (Julius: »es gibt keine intel version im text dmg und pkg«): Bis 2.10.73
# lagen im DMG zwei Apps — eine für M-Chips, eine für Intel. Danach baute der Mac-Auftrag
# nur noch auf einem Apple-Silicon-Läufer und packte eine App; auf einem Intel-Mac ließ
# sich die Fassung damit nicht starten. Dieses Skript stellt den alten Aufbau wieder her.
#
# Aufruf: tools/baue_mac_installer_zwei.sh <App-ARM> <App-INTEL> <Zielordner> <Fassung>
# Ergebnis: <Ziel>/Text-schwaerzen-macos.dmg und .pkg — beide mit BEIDEN Apps.
set -euo pipefail

APP_ARM="${1:?Apple-Silicon-App fehlt}"
APP_INTEL="${2:?Intel-App fehlt}"
ZIEL="${3:?Zielordner fehlt}"
FASSUNG="${4:-0.0.0}"
NAME="${5:-Text-schwaerzen-macos}"

ARM_NAME="Text schwärzen Plus (Apple Silicon).app"
INTEL_NAME="Text schwärzen Plus (Intel).app"
# pkgbuild kann keine Umlaute im Payload — deshalb ASCII einpacken, im postinstall umbenennen.
ARM_ASCII="Text schwaerzen Plus (Apple Silicon).app"
INTEL_ASCII="Text schwaerzen Plus (Intel).app"

[ -d "$APP_ARM" ] || { echo "FEHLER: $APP_ARM ist kein Bündel"; exit 1; }
[ -d "$APP_INTEL" ] || { echo "FEHLER: $APP_INTEL ist kein Bündel"; exit 1; }
mkdir -p "$ZIEL"

# ---------------------------------------------------------------- 1. DMG
echo "== 1. DMG (zwei Apps) =="
DMGORDNER="$(mktemp -d)"
trap 'rm -rf "$DMGORDNER"' EXIT
cp -R "$APP_ARM" "$DMGORDNER/$ARM_NAME"
cp -R "$APP_INTEL" "$DMGORDNER/$INTEL_NAME"
ln -s /Applications "$DMGORDNER/Programme"
cat > "$DMGORDNER/So installieren.txt" <<TEXT
Text schwärzen Plus $FASSUNG — so installieren
================================================

In diesem Image liegen ZWEI Apps. Bitte die passende in den Ordner »Programme« ziehen:

  $ARM_NAME      für Macs mit M1/M2/M3/M4
  $INTEL_NAME    für Macs mit Intel-Prozessor

Welcher Mac es ist: Apfelmenü → »Über diesen Mac«. Steht dort »Chip: Apple M…«,
die erste nehmen; steht dort »Prozessor: Intel«, die zweite.

Beim ersten Start fragt macOS einmal nach dem Öffnen (das Programm ist nicht bei Apple
beglaubigt): Rechtsklick auf die App → »Öffnen« → »Öffnen« bestätigen. Danach startet es
per Doppelklick.

Die Texterkennung nutzt Apple Vision — es muß nichts nachinstalliert werden.

Das .pkg (neben diesem Image) installiert BEIDE Apps und fragt dabei nach dem Paßwort.
TEXT
xattr -cr "$DMGORDNER" 2>/dev/null || true

rm -f "$ZIEL/$NAME.dmg"
if ! hdiutil create -quiet -volname "Text schwärzen Plus" -srcfolder "$DMGORDNER" \
        -fs HFS+ -format UDZO -ov "$ZIEL/$NAME.dmg" 2>/dev/null; then
  echo "   hdiutil create scheiterte — makehybrid (ohne Einhängen)"
  rm -f "$ZIEL/$NAME.dmg"
  hdiutil makehybrid -hfs -hfs-volume-name "Text schwärzen Plus" \
                     -o "$ZIEL/$NAME.dmg" "$DMGORDNER" >/dev/null
fi
echo "   $(ls -lh "$ZIEL/$NAME.dmg" | awk '{print $5}')  $NAME.dmg"

# ---------------------------------------------------------------- 2. PKG
echo "== 2. PKG (zwei Apps) =="
PKGORDNER="$(mktemp -d)"
SKRIPTE="$(mktemp -d)"
mkdir -p "$PKGORDNER/Applications"
cp -R "$APP_ARM" "$PKGORDNER/Applications/$ARM_ASCII"
cp -R "$APP_INTEL" "$PKGORDNER/Applications/$INTEL_ASCII"
chmod -R u+rwX,go+rX "$PKGORDNER"

cat > "$SKRIPTE/postinstall" <<SKRIPT
#!/bin/bash
# Nach der Installation: Quarantäne entfernen und die ASCII-Namen in die richtigen
# (mit Umlaut) umbenennen. Dieses Skript endet IMMER mit 0 — ein Umbenennfehler darf die
# Installation nicht scheitern lassen; schlimmstenfalls steht die App unter dem ASCII-Namen.
ZIEL="\$2"
[ -n "\$ZIEL" ] || ZIEL="/"

umbenennen() {
  QUELLE="\$ZIEL/Applications/\$1"
  ZIELNAME="\$ZIEL/Applications/\$2"
  if [ -d "\$QUELLE" ] && [ "\$QUELLE" != "\$ZIELNAME" ]; then
    /bin/rm -rf "\$ZIELNAME" 2>/dev/null
    if ! /bin/mv "\$QUELLE" "\$ZIELNAME" 2>/dev/null; then
      /bin/cp -R "\$QUELLE" "\$ZIELNAME" 2>/dev/null && /bin/rm -rf "\$QUELLE" 2>/dev/null
    fi
  fi
  /usr/bin/xattr -dr com.apple.quarantine "\$ZIELNAME" 2>/dev/null
  /usr/bin/xattr -dr com.apple.quarantine "\$QUELLE" 2>/dev/null
}

umbenennen "$ARM_ASCII" "$ARM_NAME"
umbenennen "$INTEL_ASCII" "$INTEL_NAME"

# ALTE APP ENTFERNEN (9.12.2026): Neben den beiden neuen Apps blieb die alte
# »Text schwärzen Plus.app« (ohne Architektur-Namen) liegen — drei Icons für
# ein Programm. Sie wandert in den Papierkorb des angemeldeten Nutzers.
NUTZER_ALT="\$(/usr/bin/stat -f%Su /dev/console 2>/dev/null)"
PAPIER="\$ZIEL/Users/\$NUTZER_ALT/.Trash"
for ALT in "\$ZIEL/Applications/Text schwärzen Plus.app" "\$ZIEL/Applications/Text-schwaerzen-Plus.app"; do
  if [ -d "\$ALT" ]; then
    /bin/mkdir -p "\$PAPIER" 2>/dev/null
    if /bin/mv "\$ALT" "\$PAPIER/" 2>/dev/null; then
      /usr/sbin/chown -R "\$NUTZER_ALT" "\$PAPIER/\$(basename "\$ALT")" 2>/dev/null
    else
      /bin/rm -rf "\$ALT" 2>/dev/null
    fi
  fi
done

# Besitz an den angemeldeten Nutzer (2.12.2026): Das Installationsprogramm läuft als root,
# sonst gehörte die App root:wheel und ließe sich nur mit Paßwort ersetzen.
NUTZER="\$(/usr/bin/stat -f%Su /dev/console 2>/dev/null)"
case "\$NUTZER" in
  ""|root|loginwindow) ;;
  *) /usr/sbin/chown -R "\$NUTZER" "\$ZIEL/Applications/$ARM_NAME" "\$ZIEL/Applications/$INTEL_NAME" 2>/dev/null ;;
esac
exit 0
SKRIPT
chmod 755 "$SKRIPTE/postinstall"

rm -f "$ZIEL/$NAME.pkg"
pkgbuild --quiet --root "$PKGORDNER" --identifier "de.julius-k.text-schwaerzen-rechner" \
         --version "$FASSUNG" --install-location "/" --scripts "$SKRIPTE" \
         "$ZIEL/$NAME.pkg"
rm -rf "$PKGORDNER" "$SKRIPTE"
echo "   $(ls -lh "$ZIEL/$NAME.pkg" | awk '{print $5}')  $NAME.pkg"

# ---------------------------------------------------------------- 3. Kontrolle
echo "== 3. Kontrolle =="
VOL="$(hdiutil attach -nobrowse -readonly "$ZIEL/$NAME.dmg" 2>/dev/null \
       | sed -n 's|^.*\(/Volumes/.*\)$|\1|p' | head -1)"
if [ -n "$VOL" ] && [ -d "$VOL" ]; then
  ANZAHL="$(ls -1 "$VOL" | wc -l | tr -d ' ')"
  LINK="$(ls -l "$VOL" | grep -c 'Programme -> /Applications' || true)"
  ARMDATEI="$(ls -d "$VOL"/*Apple\ Silicon*.app 2>/dev/null | wc -l | tr -d ' ')"
  INTELDATEI="$(ls -d "$VOL"/*Intel*.app 2>/dev/null | wc -l | tr -d ' ')"
  echo "   DMG: $ANZAHL Einträge · Verknüpfung: $LINK · Apple Silicon: $ARMDATEI · Intel: $INTELDATEI"
  hdiutil detach "$VOL" >/dev/null 2>&1
  if [ "$ANZAHL" -lt 4 ] || [ "$LINK" -lt 1 ] || [ "$ARMDATEI" -lt 1 ] || [ "$INTELDATEI" -lt 1 ]; then
    echo "   FEHLER: DMG unvollständig (beide Apps müssen drin sein)"; exit 1
  fi
else
  echo "   FEHLER: DMG ließ sich nicht einhängen"; exit 1
fi
# Inhalt EINMAL holen (15.12.2026): Mit `pkgutil | grep -q` und `pipefail` brach die
# Prüfung bei der großen onedir-App ab — grep schloß zu früh, pkgutil bekam SIGPIPE.
PAKETINHALT="$(pkgutil --payload-files "$ZIEL/$NAME.pkg")"
case "$PAKETINHALT" in
  *"$ARM_ASCII"*) ;;
  *) echo "   FEHLER: PKG ohne Apple-Silicon-App"; exit 1 ;;
esac
case "$PAKETINHALT" in
  *"$INTEL_ASCII"*) ;;
  *) echo "   FEHLER: PKG ohne Intel-App"; exit 1 ;;
esac
echo "   PKG: beide Apps unter Applications/"
echo "   fertig"
