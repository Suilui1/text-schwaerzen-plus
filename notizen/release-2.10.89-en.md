# Text schwärzen Plus 2.10.89 — fully documented

This version changes nothing in the way the tool works. It makes the source
code fully readable and tidies up:

- **All missing docstrings added** — every function and every class now carries
  a short description.
- **Circular imports resolved:** the settings live in a module of their own.
  The program therefore starts in a clear order.
- **A line lost during the refactoring restored:** reports are written to the
  requested file again.
- **Thirteen style findings in the program fixed** (unused imports, redundant
  conversions).

If you have 2.10.88 installed, there is no need to update.
