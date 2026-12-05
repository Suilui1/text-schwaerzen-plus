# Text schwärzen Plus 2.10.78

## The program gets itself out of the way

On macOS the program fetches the new version and installs it itself: it mounts the disk
image silently, copies the app into place and restarts. If that does not work — for example
because the image cannot be mounted — the image opens in Finder. Until now the program kept
running, and dragging the new version into "Applications" hit an obstacle: the app was in
use.

In that case the program now closes itself, after saying so. The new version can then be
installed without an obstacle and started from "Applications". The silent way stays the
first one; the way through Finder is only the fallback.

## Unchanged

Text recognition (Apple Vision on macOS, Tesseract on Windows and Linux), the redaction
tool with its solid black fill, the self test as a button and via `--selbsttest`, and the
package source for Ubuntu (`apt update && apt upgrade`).

## Not verified

- The fallback through Finder was not triggered — it only occurs when the silent mount
  fails.
- Android: not tested on a real device (emulator only).
