# Text schwärzen Plus 2.10.76

## The self-update completes on Windows

Windows cannot replace a **running** `.exe`. During an update the installer therefore failed
to delete the old file, aborted — and its rollback even **removed** the program. Measured in
the installer log:

    Failed to replace an existing file:
    DeleteFile failed; Code 5. Access denied.
    User canceled the installation process.
    Rolling back changes. … Starting the uninstallation process.

Two changes:

- **The program quits itself** as soon as it starts the installer. It no longer waits for a
  click on "Close".
- **The restart waits for the old process to end** before the installer runs — and then
  starts the new version.

Plus, from 2.10.75: text recognition in the Mac package (Apple Vision) and the light edges
around buttons in day mode.

## Not verified

- A full self-update from 2.10.76 to a newer version can only be checked once that newer
  version exists; the restart helper was tested on its own (wait for the process, installer,
  restart) and so was the installer run against a running app.
