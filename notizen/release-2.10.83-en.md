# Text schwärzen Plus 2.10.83

## Downloading a new version did not work

Checking for a new version on macOS showed:

    Fetching failed: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED]
    certificate verify failed: unable to get local issuer certificate>

The **query** for the newest version used the bundled certificate list; the **download**
did not. The packaged program has no access to the system trust store — so the download
aborted and the program only offered "Open page in browser".

The download now uses the bundled list (`certifi`) as well. Verification stays strict —
only a different store is used, nothing is disabled.

## What this means for you

If you still run an older version, the update may **not** arrive through the button in the
program; download the file from the release page once and install it. After that,
updating works as usual.

## Verified

A real download through the new path in a source run: 84,952 bytes, complete. The package
contains the certificate list (the self test reports "certificates present"). Clicking
"Update" inside an installed version was not performed — that would require a newer
version to be available.

## Unchanged

Both Mac apps (Apple Silicon and Intel), the Windows fix from 2.10.82 and everything else.
