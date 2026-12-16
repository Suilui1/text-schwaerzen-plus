# Text schwärzen Plus 2.10.103 — Linux .deb package fixed

- **The Linux .deb package now installs its Tk image component.** It now depends on
  `python3-pil.imagetk`, which was missing before; a fresh .deb installation could
  therefore fail to start.
- **The Snap Store package was not affected.**
- The application itself and the other operating systems are unchanged; this is a
  maintenance release.
