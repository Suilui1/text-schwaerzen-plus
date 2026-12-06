# Text schwärzen Plus 2.10.84

## The Windows update now runs without an error box and without a black window

Updating from 2.10.82 to 2.10.83 showed this again:

    "…\Text schwärzen Plus\Text schwärzen Plus.exe" could not be found.

The cause: the small wait loop that restarts the program after the installer contained the
path with **ä**. Windows reads such batch files in its legacy code page — "schwärzen"
became "schwÃ¤rzen", and that path does not exist. Switching the code page *inside* the
file did not help.

The path is now **not in the file at all**: the file only runs the installer, and the
installer starts the program itself — it knows its own path.

That file also ran in a **black console window** that stayed open during the whole update.
It is now started hidden.

## Verified

The file contains no path with an umlaut any more (only the installer call), and the launch
command hides the window. This will be checked on a real Windows machine with this version.

## Unchanged

Both Mac apps (Apple Silicon and Intel), the certificate fix from 2.10.83 and everything
else.
