# Text schwärzen Plus 2.10.80

## Both buttons do the same thing

The info window has a "Check for updates" button. It asked "Download and install now?" —
and then only opened the release page in the browser. Saying "yes" meant carrying on by
hand: download the file, drag the app into the folder, replace the old one.

This button now takes the same path as the hint at the top of the window: it fetches the
version, installs it and restarts the program. The browser remains only the way out when
the query to GitHub fails.

So there are two ways to the same goal — one at the top of the window when a new version
is ready, one in the info window when you want to look yourself.

## Unchanged

Text recognition (Apple Vision on macOS, Tesseract on Windows and Linux), the redaction
tool with its solid black fill, the self test as a button and via `--selbsttest`, the
package source for Ubuntu (`apt update && apt upgrade`) and Android (unchanged).

## Not verified

- The click inside the built program was not performed. What was tested is the wiring in
  three cases (new version and "yes", new version and "no", own version) and the
  installation using the program code of 2.10.77 against a neutral target.
