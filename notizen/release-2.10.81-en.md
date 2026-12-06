# Text schwärzen Plus 2.10.81

## Two apps in the Mac package again — Intel included

Up to 2.10.73 the disk image contained two apps: one for Macs with an M-series chip, one
for Intel Macs. After that it was built only on an Apple Silicon machine, so the image held
a single app — on an Intel Mac it would not start at all.

Now both are back, in the disk image and in the installer package:

    Text schwärzen Plus (Apple Silicon).app     for M1/M2/M3/M4
    Text schwärzen Plus (Intel).app             for Intel Macs

Which Mac you have: Apple menu → "About This Mac". If it says "Chip: Apple M…", take the
first; if it says "Processor: Intel", take the second. The note inside the image repeats
this.

## Verified

Both apps were built and started individually: the self test reports "everything in order"
for each (version, build type, text recognition, redaction, image library, PDF,
certificates). The same test file produces the **same** redacted image with both. The disk
image verifiably contains both apps with the right architectures (arm64 and x86_64),
together with the "Applications" link and the instructions.

## Unchanged

Everything else: text recognition, redaction, the self test, the eight languages and the
self-update paths.
