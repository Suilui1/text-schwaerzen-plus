; Inno-Setup-Skript für Text schwärzen (Windows)
; Anlaß 30.11.2026: Julius — „der installer von 2.10.15 hat komfortabel mit desktop symbol
; installiert". Es gab nie einen Installer; das ZIP enthielt nur die EXE. Dieses Skript
; baut einen echten Setup mit Startmenü-Eintrag, optionaler Desktop-Verknüpfung,
; Deinstallation und dem Blütenbild.
;
; Datei ist UTF-8 MIT BOM — Inno liest die Umlaute sonst falsch (der Fehler von heute).
[Setup]
AppId={{7A2C1F4E-9E41-4C7E-9C1B-3F6E2D8A5B10}
AppName=Text schwärzen Plus
AppVersion={#AppVersion}
AppVerName=Text schwärzen Plus {#AppVersion}
AppPublisher=Julius Krause
DefaultDirName={userpf}\Text schwärzen Plus
; AUSDRÜCKLICH {userpf} (7.12.2026, Julius: »die installation ist immer mit
; zugriffs problemen abgebrochen«): {autopf} blieb bei thislowest« in manchen
; Inno-Fassungen auf Program Files — dorthin darf ein normaler Benutzer nicht schreiben.
; {userpf} ist %LOCALAPPDATA%\Programs und braucht keine Rechte.
DefaultGroupName=Text schwärzen Plus
DisableProgramGroupPage=yes
OutputDir=..\dist-installer
OutputBaseFilename=Text-schwaerzen-Plus-windows-setup
SetupIconFile=..\vorlage\icon.ico
UninstallDisplayIcon={app}\Text schwärzen Plus.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
; KEINE Auswahl »für alle Benutzer« (6.12.2026, Julius: »code5 zugriff verweigert«).
; Die Abfrage führte auf den Weg mit Administratorrechten; ohne Zustimmung bricht Inno
; mit »Zugriff verweigert« (Code 5) ab. Installiert wird — wie das Selbstupdate — für
; den angemeldeten Benutzer; das braucht keine Rechte und keine Rückfrage.
PrivilegesRequiredOverridesAllowed=
; 5.12.2026 (Julius: »konnte nicht alle Anwendungen automatisch schließen«): Der
; Restart-Manager von Windows kann PyInstaller-Programme nicht beenden — die Meldung
; kam deshalb bei jeder Installation mit laufendem Programm. Das Setup beendet die
; App jetzt selbst (siehe [Code]/PrepareToInstall).
CloseApplications=no
RestartApplications=no

[Languages]
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "Eine Verknüpfung auf dem Schreibtisch anlegen"; \
    GroupDescription: "Zusätzliche Verknüpfungen"; Flags: checkedonce

[Files]
Source: "..\paket\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Text schwärzen Plus"; Filename: "{app}\Text schwärzen Plus.exe"
Name: "{group}\Text schwärzen Plus entfernen"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Text schwärzen Plus"; Filename: "{app}\Text schwärzen Plus.exe"; Tasks: desktopicon

[Run]
; OHNE skipifsilent (6.12.2026): Beim Selbstupdate läuft der Installer still (/SILENT).
; Mit skipifsilent startete danach NIEMAND das Programm — das sollte die Batchdatei tun,
; und die scheiterte am Umlaut-Pfad (»…exe konnte nicht gefunden werden«). Jetzt startet
; der Installer das Programm selbst; er kennt den Pfad, es gibt keine Codepage-Falle.
Filename: "{app}\Text schwärzen Plus.exe"; Description: "Text schwärzen Plus jetzt starten"; \
    WorkingDir: "{app}"; Flags: nowait postinstall runasoriginaluser

[UninstallDelete]
; Reste, die erst zur Laufzeit entstehen (z. B. selbsttest-bericht.txt), kennt der
; Installer nicht. Im Beleg vom 12.12.2026 blieb deshalb der Ordner stehen.
; Deshalb wird der Programmordner beim Deinstallieren vollständig entfernt.
Type: filesandordirs; Name: "{app}"

[UninstallRun]
; Beim Deinstallieren läuft die App oft noch (sie startet nach der Installation).
; Windows kann eine laufende EXE nicht löschen — im Beleg vom 12.12.2026 blieben
; Ordner und zwei Prozesse zurück. Deshalb wird sie vorher beendet.
Filename: "taskkill.exe"; Parameters: "/F /T /IM ""Text schwärzen Plus.exe"""; \
    Flags: runhidden; RunOnceId: "BeendeApp"
; 13.12.2026: Der Beleg 2.10.93 ließ den Ordner stehen — die Texterkennung (tesseract.exe)
; lief noch im Programmordner und hielt die Dateien. Sie wird jetzt mit beendet.
Filename: "taskkill.exe"; Parameters: "/F /IM ""tesseract.exe"""; \
    Flags: runhidden; RunOnceId: "BeendeTesseract"

[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Ergebnis: Integer;
begin
  { Laufende Instanzen selbst beenden (5.12.2026): Windows kann eine laufende EXE nicht
    ersetzen, und der Restart-Manager schließt PyInstaller-Programme nicht. Ohne diesen
    Schritt bleibt der Setup mit »Bitte auswählen« stehen oder bricht mit Code 5 ab. }
  Exec('taskkill.exe', '/F /T /IM "Text schwärzen Plus.exe"', '',
       SW_HIDE, ewWaitUntilTerminated, Ergebnis);
  { Kurz warten, damit Windows die Datei freigibt. }
  Sleep(1200);
  { LÄUFT ES NOCH? (6.12.2026, Julius: »einfache installation nicht möglich, als admin
    geöffnet hat funktioniert«.) War das Programm erhöht gestartet, darf ein normales
    Setup es nicht beenden; Inno meldete dann nur »Code 5 — Zugriff verweigert«.
    Jetzt wird das VORHER geprüft und in einem Satz gesagt, was zu tun ist. }
  if Exec('cmd.exe', '/c tasklist /FI "IMAGENAME eq Text schwärzen Plus.exe" | find /I "Text schwärzen"',
          '', SW_HIDE, ewWaitUntilTerminated, Ergebnis) and (Ergebnis = 0) then
    Result := 'Das Programm »Text schwärzen Plus« läuft noch und läßt sich nicht beenden. ' +
              'Bitte schließen Sie es von Hand (Fenster schließen) und starten Sie das Setup erneut.'
  else
    Result := '';
end;
