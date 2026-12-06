# Text schwärzen Plus 2.10.84

## Windows: installation and updates work without administrator rights

Updating from 2.10.82 to 2.10.83 showed this again:

    "…\Text schwärzen Plus\Text schwärzen Plus.exe" could not be found.

And starting the setup from the USB stick showed:

    Code 5 — Access denied

**Both had the same root.** The small wait loop that restarts the program after the
installer contained the path with **ä** — Windows reads such batch files in its legacy code
page, and "schwärzen" becomes "schwÃ¤rzen". Switching the code page *inside* the file did not
help.

The path is now **not in the file at all**: the file only runs the installer, and the
installer starts the program itself.

Second cause: the setup asked whether to install "for all users". That path requires
administrator rights — without them it ended with "Code 5". The question is gone. The setup
installs for the signed-in user, without a prompt and without elevated rights.

In addition: if the program is still running when the setup starts, the setup now says so in
one sentence instead of reporting "Code 5". And the program is never started elevated —
otherwise a normal setup could no longer close it.

The black console window during self-updates is gone as well.

## Verified

On a real Windows machine with the rights of a normal double-click
("User privileges: None"):

- installation: successful
- the program starts by itself afterwards: yes
- version reported by Windows: 2.10.84
- if the program is still running, the clear hint appears instead of "Code 5".

## Unchanged

Both Mac apps (Apple Silicon and Intel), the certificate fix from 2.10.83 and everything
else.
