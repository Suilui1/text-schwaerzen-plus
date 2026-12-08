# Text schwärzen Plus 2.10.86

## Windows: installation without access errors

The setup aborted while installing with an access error. It tried to use a
folder that only an administrator may write to.

It now installs explicitly into the user profile (%LOCALAPPDATA%\Programs),
which needs no special rights and no prompt. Uninstalling uses the same path.
