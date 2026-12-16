# Text schwärzen Plus 2.10.104 — Windows update restarts cleanly

- **Windows: after an update, the program starts again by itself.** Previously a window
  reading “Failed to load Python DLL” could appear after the new version was installed,
  and the app had to be started by hand. The automatic restart now works.
- **Windows package:** the setup still installs everything and creates the shortcuts.
  If you use the ZIP without installation, unpack it as before and keep its files
  together (the `_internal` folder is new).
- The interface is unchanged; the other systems do not need this update.
