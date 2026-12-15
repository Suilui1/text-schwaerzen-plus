# Text schwärzen Plus 2.10.98 — update and display fixes

- **The program restarts by itself after an update (macOS).** The new version no longer
  inherits the old program's temporary folder.
- **Buttons and labels stay readable on small screens.** On a 1280×800 display the button
  labels were cut off and “Language” and “Appearance” were much too small. Both now use
  the same scaled font as the rest of the window.
- **The update check no longer blames GitHub for a missing temporary folder.** The
  certificate list is loaded at startup, so a temporary folder that has been cleaned up
  does not break the first update check.

Android: only the version number was updated; the app is unchanged.
