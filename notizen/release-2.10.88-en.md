# Text schwärzen Plus 2.10.88 — tidied up, nothing new

This version changes nothing in the way the tool works. It tidies up:

- **Fifteen style findings from the code analysis fixed** — unused imports and
  variables, modules imported twice, an unnecessary lambda, a return with
  varying length, and a confusing notation in the Android app.
- **Fifty-eight deliberately silent exceptions** were looked at one by one and
  dismissed with a reason.
- **Four circular imports remain** as a task for a separate refactoring.

If you have 2.10.87 installed, there is no need to update.
