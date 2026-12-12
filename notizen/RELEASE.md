# Text schwärzen Plus 2.10.91 — searchable PDFs on request

When you redact a PDF, the program now asks how to save it. The default stays the
safe image PDF: every page becomes a picture, and its text can be neither selected
nor copied.

The new option adds an invisible text layer. The PDF stays searchable — for your
archive, for finding a word — while the redacted text stays gone. The text layer is
built by recognising the already-redacted page: redacted areas are black and yield
no words.

- Choose per PDF: image PDF (safe) or searchable (text layer).
- Command line: `--durchsuchbar`.
- The self-test checks both: visible text stays searchable, redacted text does not
  come back.

Limit, named openly: the text layer depends on text recognition. Always look at the
result.

Windows, Linux, macOS and Android — same source, one build.
