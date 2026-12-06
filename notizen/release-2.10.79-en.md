# Text schwärzen Plus 2.10.79

## The update button was out of sight

When a new version is available, the program shows a button at the top: "New: … —
download". The button was created, but the window did not grow with it — it sat below the
bottom edge, with only a thin line visible. It could not be clicked, so it could not update.

Now the program resizes the window as soon as the button appears. It is fully visible and
can be clicked.

Measured: with the old version the button was 4 pixels high (just its top edge) and the
window kept its old height; with this version it is 28 pixels high and the window grows by
its height.

## A fresh version offered itself

The program compared the newest release with a fixed identifier that never changes. So a
version that had just been installed could report that a newer one exists — namely itself.
Now the program compares with the version that is actually running.

## Unchanged

Text recognition (Apple Vision on macOS, Tesseract on Windows and Linux), the redaction
tool with its solid black fill, the self test as a button and via `--selbsttest`, the
package source for Ubuntu (`apt update && apt upgrade`), and the way a new version installs
itself.

## Not verified

- Clicking the button inside an installed version was not performed; what was tested is the
  installation using the program code of 2.10.77 against a neutral target.
- Android: remains unchanged; not tested on a real device.
