# Text schwärzen Plus 2.10.82

## No Windows error box after the update

Updating from 2.10.80 to 2.10.81 showed this box on Windows:

    "C:\…\Text schwärzen Plus\Text schwärzen Plus.exe" could not be found.

The small wait script that restarts the program after the installer was to blame. It
contains the path with **ä** ("Text schwärzen"). The script was written as UTF-8, but
Windows reads batch files in its legacy code page — "schwärzen" became "schwÃ¤rzen", and
that path does not exist.

The script now switches to UTF-8 first (`chcp 65001`), so it reads the path correctly. It
also waits up to a minute for the program file to actually appear after the installation.
If it is still missing, **nothing** happens — better no restart than an error box.

## Verified

The script was generated and read back: it waits for the program to end, runs the
installer, waits for the new file and starts it — with the correct path and self-deletion.
It was not executed here (that needs Windows).

## Unchanged

Both Mac apps (Apple Silicon and Intel) and everything else from 2.10.81.
