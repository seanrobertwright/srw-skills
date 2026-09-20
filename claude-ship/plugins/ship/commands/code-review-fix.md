---
name: code-review-fix
description: "Process to fix bugs found in manual/AI code review Triggers: /ship:code-review-fix, /code-review-fix, /ship-code-review-fix."
---

<!-- VENDORED from the `lril` command set — see VENDORED.md. Re-sync rather than hand-edit:
     project-specific values belong in the profile (.claude/post-execute.json), not in this file. -->

# Ship: Code Review Fix

I ran/performed a code review and found these issues:

Code-review (file or description of issues): $1

Please fix these issues one by one. If the Code-review is a file read the entire file first to understand all of the issue(s) presented there.

Scope: $2

For each fix:
1. Explain what was wrong
2. Show the fix
3. Create and run relevant tests to verify

After all fixes, run the project's full verification gate to finalize them — `gate.full` from the
resolved profile (`.claude/post-execute.json`), e.g. `npm run repo-health` or `npm test`. If no
profile is present, ask which command verifies this repo rather than guessing; reporting a fix as
verified against the wrong gate is worse than reporting it unverified.
