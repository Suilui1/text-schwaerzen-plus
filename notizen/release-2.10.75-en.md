# Text schwärzen Plus 2.10.75

## Two bugs from 2.10.74

**Text recognition was missing on the Mac.** The self-test said "text recognition missing
(neither Tesseract nor the Vision helper)". The cause was the build: for macOS the program
ships its own helper (Apple Vision), but the build never included it — it was only named in
the build recipe that the automation does not use. It is now packed in explicitly. Verified:
without Tesseract on the system the self-test reports "Text recognition: Apple Vision" —
at the same place it previously said "missing".

**Light edges around buttons in day mode.** The close dialog used the system background,
while the buttons painted their corners with the program's colour — in light mode that left
a bright rim around every button. The button now takes its background colour from the
surface it sits on.

## Not verified

- A build on a machine **without** Homebrew Tesseract was simulated (PATH without
  Tesseract); a fresh Mac without developer tools was not tested.
