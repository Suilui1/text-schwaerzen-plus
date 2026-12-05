# Text schwärzen Plus 2.10.74

## Updating without dragging in the Finder

On the Mac the update used to only show the DMG in the Finder — you had to drag the app
into "Applications" yourself, and the old one kept running.

Now the program does it: mount the DMG silently, copy the app, unmount, **restart**. The
running app quits for that. If something fails, the Finder opens as before — the familiar
route stays as a fallback.

## Windows and Linux

- **Windows:** the installer closes the app as before; afterwards it starts again by itself.
- **Linux:** the package is unpacked, then the new version starts from its folder.

## Not verified

- The flow with a **real** new version was not played through; the steps themselves were
  tested with a test DMG (mount, copy, replace, unmount, restart).
