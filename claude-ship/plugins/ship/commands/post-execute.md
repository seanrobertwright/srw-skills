---
name: post-execute
description: "End-to-end ship pipeline for a finished slice: commit → code-review → execution-report → triage + fix → PR → CI → deep PR review → triage + fix → CI → merge. Triggers: /ship:post-execute."
argument-hint: "[slice-name] — optional; inferred from the branch when omitted"
---

Invoke the Skill tool with `skill: "ship:post-execute"`, passing `$ARGUMENTS` through as `args`.

Follow that skill's instructions exactly and in order. **Do not re-derive the pipeline here** — the
skill is the single source of truth, and a second copy of these phases would drift from it.

If the skill cannot be loaded, say so plainly and stop rather than improvising a ship pipeline from
memory: the phases this command exists for are the review gates, and a from-memory version reliably
drops them.
