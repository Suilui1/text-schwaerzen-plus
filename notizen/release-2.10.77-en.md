# Text schwärzen Plus 2.10.77

## Two causes that together produced the update error

**A second click opened a second program.** Double-clicking the icon started two windows;
since every build consists of two processes, the installer saw three running programs in the
end. There is now a lock: if the program is already running, only "The program is already
running" appears and nothing second opens.

**The installer asks Windows to close it — which does not work.** Windows' Restart Manager
cannot terminate a program built this way. That is why "Setup was unable to automatically
close all applications" appeared — and skipping it made the replacement fail with "access
denied". The installer now terminates the program **itself** before replacing files and then
starts it with normal rights.

Plus from 2.10.76: the program quits itself during a self-update, and the restart waits for
the process to end.

## Not verified

- The installer was not run here (Inno Setup only builds on Windows); it is compiled during
  the build and the build job's check has to pass.
