---
name: create-uat
description: "Generate a complete, beginner-proof manual UAT checklist for the app's current state Triggers: /lril:create-uat, /create-uat, /lril-create-uat."
argument-hint: ['output-filename.md']
---

# Create UAT: Comprehensive Manual Acceptance Checklist

## Output file: $ARGUMENTS

## Mission

Produce a **COMPLETE, comprehensive User Acceptance Test (UAT) checklist** that covers **every
user-facing aspect of the application in its current built state** and can be executed **by hand** by
a person who has **never used a computer before**. The checklist is the deliverable; it must be so
clear that a total beginner can complete every test without asking a single question.

**Core principle: make NO assumptions.** If anything about scope, environment, or what is already set
up is unclear, **ask the user first** (see Phase 1). A wrong assumption produces a UAT that tests the
wrong thing or skips a real surface.

**Write the file to the path in `$ARGUMENTS`.** If `$ARGUMENTS` is empty, ask the user what to name
the file before doing anything else. If they give a bare name with no extension, append `.md`. If they
give no directory, default to the repo root and confirm.

---

## Phase 1: Clarify before generating (REQUIRED — do not skip)

Ask the user the questions below **before** discovering surfaces or writing anything. Use the
`AskUserQuestion` tool with concrete options so the user just picks. Only skip a question if the user
already answered it in their prompt. Recommended questions:

1. **Scope** — which parts of the app should the UAT cover? (e.g. full stack from scratch / only the
   parts that are already running / a specific subset). Offer "Everything (full stack, from a clean
   machine)" as the recommended default.
2. **Starting state** — what does the tester already have set up? (nothing / Docker + archive running /
   collector already paired / desktop app already installed). This decides whether the UAT must include
   install-and-setup steps or assume them done.
3. **Environment** — confirm the operating system and shell the tester will use (this repo is
   **Windows-first**; confirm before writing Windows-only or POSIX-only commands).
4. **Destructive tests** — should the UAT include risky/irreversible procedures (database restore from
   backup, encryption-key rotation, migration rollback, retention prune that deletes data)? Offer
   "Include them, clearly flagged as destructive" vs "Exclude / mark as optional".
5. **Desktop app** — should the Tauri desktop app be tested? It requires building/installing an
   installer; ask whether the tester will do that or skip it.
6. **Reader level** — confirm the "never used a computer" standard (this is the default the user asked
   for), or whether some baseline can be assumed.

If the user's answers leave a genuine ambiguity that changes the checklist, ask one more targeted
follow-up. Do not invent an answer.

---

## Phase 2: Discover the current surfaces (do NOT hardcode — read the repo)

The app changes over time, so **discover the live surface area every run** rather than trusting any
prior list. Read the orienting docs first, then map every user-facing surface. Fan this out with
parallel `Explore`/`general-purpose` agents so it stays fast and exhaustive.

**Orient (always read these first):**
- `SUMMARY.md` (status section — what is actually built vs deferred *right now*), `docs/PRD.md`,
  `docs/CONTEXT.md` (domain glossary — name tests after these terms), `CLAUDE.md` (conventions,
  Windows tooling gotchas), and the newest file in `.agents/system-reviews/`.
- **Only test what is built.** Cross-check every candidate test against `SUMMARY.md`'s current status
  and the M-slice plans in `.agents/plans/`. Anything marked deferred / parked / DEFER (e.g.
  Cursor/Antigravity connectors, MSI/code-signing, SMTP email delivery, re-PARSE replay) must NOT
  appear as a passing test — either omit it or list it under an explicit "Not in scope (deferred)"
  section so the tester knows it was intentionally excluded.

**Map every surface (cover ALL of these that exist in the repo):**
- **Setup / operations** — `README.md`, `docker-compose.yml`, `docs/guide/operations.md`, `.env.example`
  (every env var + what it configures), and **every script in the root `package.json`** (db:up,
  db:migrate, repo-health, backup, restore, retention, db:rotate-key, db:rollback, db:reprice, etc.).
- **Collector** — `apps/collector/src/cli.ts` and what it dispatches to: every CLI subcommand with
  exact syntax/flags, the pairing flow, the `serve` daemon, every connector (Claude Code, Codex,
  Gemini, custom file/log) and how they're enabled/approved, and the `~/.420ai/` local state layout.
- **Ingest API** — `apps/ingest/src` routes: every HTTP endpoint (method, path, auth tier, success +
  error statuses), health/metrics, pairing, and every admin-gated feature endpoint.
- **Dashboard** — `apps/dashboard/app`: every page/route, every button/form/mutation, every read
  surface, how it's started, and the env it needs. Include the security check that `ADMIN_TOKEN` never
  appears in served HTML.
- **Desktop app** — `apps/desktop`: every screen/control in the webview, every Tauri command, the
  build/install path, tray, autostart, keychain secrets, restore UI, auto-update.

For each surface, capture the **exact** command strings, routes, button labels, env var names, and
file paths a user would touch. Vague is useless — a beginner cannot fill in a blank.

---

## Phase 3: Write the UAT file

Write the checklist to `$ARGUMENTS` using the structure below.

### Document structure

```markdown
# <App> — Manual UAT Checklist

> Generated <!-- ask the user for the date or leave a fill-in --> against <git branch/commit>.
> Covers the app's current built state. Items marked **(deferred)** are intentionally out of scope.

## How to use this checklist
- Work top to bottom. Do not skip a section — later tests assume earlier ones passed.
- Each test starts with `[]`. When you finish it, change `[]` to `[x]` if it passed, or `[!]` if it
  failed. Write what you saw on the **Result:** line.
- If a test fails, STOP and note it, then continue only if the section says it is safe to.
- "Type" means use the keyboard. "Click" means press the left mouse button once. A **terminal** is the
  black window where you type commands — instructions for opening one are in Section 0.

## Glossary (plain words for the jargon in this document)
<!-- define: terminal, command, archive, collector, dashboard, ingest, pairing, token, Docker, etc. -->

## Section 0 — Before you start (prerequisites)
<!-- how to open a terminal on Windows, how to get to the project folder, what must be installed -->

## Section 1 — <first surface> ...
## Section 2 — <next surface> ...
...

## Not in scope (deferred features — do NOT test)
<!-- list deferred/parked items so the tester knows they were excluded on purpose -->

## Sign-off
- [] All sections completed
- [] All failures recorded with details
- Tester name: ____   Date: ____
```

### Every test item MUST follow this exact shape

```markdown
### 1.3  Pair the collector with the archive
- **Goal (plain words):** Connect the program that watches your AI tools to the database that stores the data.
- **Before you start this test:** Section 1.1 and 1.2 are done and show `[x]`.
- **Steps:**
  1. Open a terminal (see Section 0 if you don't know how).
  2. Type exactly this and press Enter:  `npm run pair`
  3. Wait until you see the words `Pairing code:` followed by six characters.
  ... (one physical action per numbered step)
- **What you should see (PASS):** The terminal prints `Paired successfully` and a green checkmark.
- **If it does not work (FAIL):** Write down the EXACT red error text on the Result line below.
- [] **Result:** ________________________________________________
```

### Writing rules (the "never used a computer" standard — enforce ALL of these)

1. **One physical action per numbered step.** "Open the terminal" and "type the command" are two steps,
   not one.
2. **Give the EXACT command/text to type**, in backticks, complete — never `npm run <something>`. If a
   value must be filled in (a token, a path), show a clearly-marked placeholder and tell them where to
   get the real value.
3. **Say where to click and what it's called.** Use the real on-screen button/label text discovered in
   Phase 2 (e.g. "Click the blue **Generate report** button near the top-right").
4. **Describe what they should SEE**, not just what to do — the expected screen, text, color, or output.
   The tester verifies by comparing.
5. **Define every technical word** the first time it appears, and collect them in the Glossary.
6. **Spell out navigation.** "Open your web browser, click the address bar at the top, type
   `http://localhost:3000` and press Enter" — never "go to the dashboard".
7. **Each item is independently checkable** with a clear binary PASS/FAIL, an `[]` checkbox, and a
   **Result:** line for the tester to write on.
8. **Order tests so prerequisites come first** (install → configure → start services → use features →
   operational/destructive last). State each test's preconditions explicitly.
9. **Flag every destructive/irreversible step** with a bold warning and a safety note (back up first,
   what is lost, how to undo) — and only include them per the Phase 1 answer.
10. **No assumptions.** If a step depends on something the tester might not have, add a check-and-branch
    ("If you do not see X, do Y first").

### Windows / PowerShell command gotchas (this repo is Windows-first — bake these in)

When the tester's shell is PowerShell (the default here), **verify generated commands actually run in
PowerShell**, not just bash. The recurring traps:

- **Use `curl.exe`, never bare `curl`.** In Windows PowerShell 5.1, `curl` is an alias for
  `Invoke-WebRequest`, which does NOT understand `-X`/`-H`/`-d`/`-i`/`-s`/`-o`. Writing `curl.exe`
  forces the real tool and works in both PowerShell 5.1 and 7. (`curl.exe` ships at
  `C:\Windows\System32\curl.exe`.)
- **Never put a JSON body inline with `\"`-escaping.** `-d '{\"k\":\"v\"}'` is a bash/cmd idiom;
  PowerShell single-quotes are literal, so curl receives the backslashes and the server gets invalid
  JSON. Instead write the JSON to a file with single-quoted `Set-Content file.json '{"k":"v"}'`, then
  send `-d "@file.json"`. (A body with no string values, like `-d '{}'`, is fine as-is.)
- **Guard destructive setup steps.** `Copy-Item .env.example .env` silently overwrites an existing
  `.env`. Gate it behind a `Test-Path .env` check and tell the tester to STOP if it already exists.
- Prefer PowerShell-native verbs the tester already has (`Test-Path`, `Get-Content`, `Copy-Item`,
  `Set-Content`, `Get-ChildItem`) over Unix `cat`/`cp`/`ls`/`touch`.
- If a command must run long-lived (a server, a watcher), tell the tester to open a **separate**
  terminal for later steps and leave the first one running — and how to stop it (`Ctrl`+`C`).

If you can, **dry-run the foundational setup commands** (prerequisite checks, key generation, the first
authenticated request) in the actual shell before finalizing, and correct anything that doesn't resolve.

### Coverage requirement

The checklist is **COMPLETE** only when every surface mapped in Phase 2 has at least one test, including
the unhappy paths that matter to a user (wrong token → rejected; unknown id → clean 404 not a crash;
disconnect/teardown; `ADMIN_TOKEN` absent from served HTML). Group by surface, number sections and items
(`N.M`) so results are easy to report back. Err on the side of MORE tests — this is meant to be exhaustive.

---

## Phase 4: Verify and hand off

- Re-read the generated file as if you were the beginner: can every step be done with zero outside
  knowledge? Fix any step that assumes something.
- Confirm every checklist item starts with `[]`, has a Goal, Steps, expected PASS, and a Result line.
- Confirm nothing deferred is presented as testable.
- Report to the user: the file path, the number of sections/items, which surfaces are covered, and any
  area you could not fully map (so they can decide whether to extend it).
- Tell the user they can run the tests by hand and then use **`/lril:process-uat $ARGUMENTS`** to
  interactively diagnose and fix anything that failed.