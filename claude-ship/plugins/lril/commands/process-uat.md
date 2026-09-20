---
name: process-uat
description: "Work through a completed UAT file interactively — diagnose and fix every issue found Triggers: /lril:process-uat, /process-uat, /lril-process-uat."
argument-hint: ['path-to-existing-uat.md']
---

# Process UAT: Interactive Diagnose-and-Fix Loop

## UAT file: $ARGUMENTS

## Mission

Take an **existing UAT checklist** (the file at `$ARGUMENTS`, produced by `/lril:create-uat` and run by
hand by a tester) and **find and correct every issue it surfaced** — interactively, with the user in the
loop on each decision. The goal is to drive the UAT from "has failures" to "all green", fixing the
**root cause** of each failure (never papering over a symptom) and keeping the UAT file updated as you go.

**This is interactive.** Confirm with the user before each fix, ask when a failure is ambiguous, and
never make a code or configuration change without explaining what and why first.

---

## Phase 0: Load and validate

1. Read the file at `$ARGUMENTS`.
   - If `$ARGUMENTS` is empty, ask the user which UAT file to process.
   - If the file does not exist, say so and stop (offer `/lril:create-uat <name>` to generate one).
   - If it exists but is not a UAT checklist (no `[]`/`[x]`/`[!]` items), tell the user and ask whether
     to proceed anyway.
2. Read the orienting context so fixes respect project conventions: `CLAUDE.md` (the gate, Windows
   gotchas, invariants you must NOT change), `SUMMARY.md` (current state), and `docs/CONTEXT.md` (name
   things using the domain glossary).
3. **Branch first if needed.** Fixes are real code changes. If the current branch is the default
   (`main`/`master`), create a feature branch (e.g. `uat-fixes-<short-desc>`) before editing — match the
   project's branching convention in CLAUDE.md/memory. Do this without being asked.

---

## Phase 1: Parse results and triage

Parse every checklist item and classify it by its marker and **Result:** line:

- **Failed** — `[!]`, an `[]` left unchecked with a Result describing a problem, or any note like
  "error", "crash", "didn't work", a red error string, a wrong value.
- **Passed** — `[x]` with no problem noted. Leave these alone.
- **Blocked / not run** — `[]` with no result, or a note that the tester couldn't get to it.
- **Ambiguous** — a Result that is unclear about whether it passed.

Build a short triage list of everything that is **not** a clean pass. Present it to the user as a
numbered list (test id + one-line summary of the problem) and **ask how they want to proceed**: work
through all failures in order, pick specific ones, or start with the most severe. For ambiguous or
blocked items, ask the user to clarify what they actually saw before treating them as failures.

Use the task tools (`TaskCreate`/`TaskUpdate`) to track each issue through investigate → fix → verify if
the list is long, so progress is visible.

---

## Phase 2: For each issue — the diagnose-and-fix loop

Work issues one at a time (or in a small batch the user approves). For each:

### a. Reproduce & understand
- Re-read the failing UAT step and its expected PASS. Restate, in plain words, what the tester did and
  what went wrong.
- Ask the user for any missing detail (exact error text, what screen they were on, what they typed) if
  the Result line is thin. Do not guess at the symptom.
- Reproduce it yourself where possible (run the same command, hit the same endpoint, read the same code
  path). Follow the **Iron Law: no fix without a confirmed root cause.** If you cannot find the root
  cause, say so and investigate further rather than applying a speculative change.

### b. Diagnose root cause
- Trace to the actual cause in the code/config — read the relevant `apps/*`/`packages/*` files. Decide:
  is this a **product bug** (the app is wrong), a **test-instruction bug** (the UAT step is wrong/unclear
  and the app is fine), an **environment/setup issue** (something not configured), or **deferred/expected**
  (the feature isn't built — the UAT shouldn't have tested it)?
- State the cause and the category to the user before changing anything.

### c. Propose and confirm
- Propose the specific fix (which files, what change) and **get the user's go-ahead.** For anything
  destructive or outward-facing, confirm explicitly.
- If the right resolution is to **correct the UAT file itself** (bad/unclear instruction, or a test for a
  deferred feature), say so and fix the checklist wording instead of the product.

### d. Implement
- Make the change following project conventions (ESM `.js` specifiers, `import type`, library files never
  log/exit, additive migrations, guard write paths, the Drizzle/SQL gotchas in `CLAUDE.md`). Match the
  surrounding code.
- Add or update a co-located test (`*.test.ts`, or `*.int.test.ts` for DB/infra) that would have caught
  this, so the failure can't silently return.

### e. Verify (this is a GATE)
- Re-run the exact UAT step and show it now produces the expected PASS — paste the real output/evidence.
- Run the project gate before considering the issue closed: `npm run repo-health` (and
  `npm run repo-health -- --require-db` if the fix touches `@420ai/db` or `apps/ingest`, after
  `npm run db:up && npm run db:migrate`). Show the result; a level is green only when its command exits 0.
- For UI/visual fixes, capture evidence per the Windows screenshot recipe in `CLAUDE.md` (headless Edge)
  plus an HTTP-layer assertion (and re-confirm `ADMIN_TOKEN` count == 0 in served HTML if relevant).

### f. Update the UAT file
- Edit `$ARGUMENTS`: change the item's marker from `[!]`/`[]` to `[x]`, and append a short note on the
  Result line: what the root cause was, what was fixed, and the commit (if committed). Keep the tester's
  original observation — append, don't erase it.

Then move to the next issue.

---

## Phase 3: Wrap up

- Summarize: every issue, its root cause + category (product bug / test bug / env / deferred), the fix,
  and the file(s) touched. List anything still open (couldn't reproduce, awaiting user input, or
  intentionally deferred) and why.
- Confirm the gate is green (`repo-health`, with `--require-db` if applicable) and show the evidence.
- Recommend next steps: `/lril:code-review` on the changes, then `/lril:commit`. Do not commit unless the
  user asks.
- If multiple failures shared one root cause, note the pattern — it may belong in `CLAUDE.md` or a system
  review so it doesn't recur.

## Rules

- **Interactive, always.** Never batch-fix silently. The user decides what gets fixed and how.
- **Root cause or nothing.** No symptom-patching; if you can't find the cause, keep digging or escalate.
- **Faithful reporting.** If a fix doesn't fully work, say so with the evidence. "Verified" means you ran
  it and saw it pass.
- **Keep the UAT honest.** A test for a deferred feature gets the instruction fixed (moved to "Not in
  scope"), not a fake pass.