# claude-ship

Sean Wright's Claude Code command set, as a marketplace with **two plugins**:

| Plugin | What it is | Invoke |
| --- | --- | --- |
| **`lril`** | The full second-brain command set — 64 commands covering planning, execution, review, PRD/spec authoring, content and writing | `/lril:plan-feature`, `/lril:execute`, … |
| **`ship`** | The post-execute pipeline: finished work → merged PR, without losing the review gates | `/ship:post-execute` |

Install one or both. They're independent — `ship` bundles the five commands it delegates to, so it
works with `lril` absent.

---

## `ship` — the pipeline

Takes finished work from a dirty tree to a merged PR — **without losing the review gates**.

```
commit → code-review → execution-report → TRIAGE → fix
      → push → PR → CI green
      → deep PR review → TRIAGE → fix → PR comment → CI green
      → merge → delete branch
```

The two triage gates are the point. At each review pass the pipeline presents **every** finding with
a recommendation and a one-line reason, and **you** choose what gets fixed, deferred or declined — via
`AskUserQuestion`, not a decorative markdown checklist. It then reports what actually happened, not
what it intended, including the findings you skipped.

Extracted from a private `/lril:post-execute` command and generalized so it works in any repo.

## Install

**As a plugin (recommended)**

```
/plugin marketplace add seanrobertwright/claude-ship
/plugin install lril@claude-ship      # the 64-command set
/plugin install ship@claude-ship      # the pipeline
```

Then use `/ship:post-execute` in any project, or just say "ship it" — the skill auto-activates.

**Manually** — if you'd rather not use the plugin system, or the marketplace step misbehaves:

```bash
git clone https://github.com/seanrobertwright/claude-ship ~/dev/claude-ship

# every project at once (user level)
cp -r ~/dev/claude-ship/plugins/lril/commands/*        ~/.claude/commands/
cp -r ~/dev/claude-ship/plugins/ship/commands/*        ~/.claude/commands/
cp -r ~/dev/claude-ship/plugins/ship/skills/post-execute ~/.claude/skills/

# or a single project — same paths, into that repo's .claude/
```

Note the flat-copy route drops the plugin namespace: commands become `/plan-feature` rather than
`/lril:plan-feature`, and the two sets can then collide on the five shared names (`commit`,
`code-review`, …). The marketplace route keeps them namespaced and is the reason to prefer it.

## Configure

Nothing is required. Run it and it auto-detects the gate command, the plan/review directories, the
base branch and the merge strategy, telling you what it resolved before it acts.

To stop it guessing, drop a profile in the target repo at **`.claude/post-execute.json`**:

```json
{
  "gate": { "fast": "npm run check:fast", "full": "npm run check" },
  "prePush": ["npm run lint", "npm run format:check"],
  "merge": { "strategy": "squash", "admin": false, "deleteBranch": true }
}
```

Full schema and field notes: [`plugins/ship/skills/post-execute/PROFILE.md`](plugins/ship/skills/post-execute/PROFILE.md).
Worked examples: [`examples/`](plugins/ship/examples/).

Resolution order is **profile → auto-detect → documented default → ask you**. A field that is still
unresolved when the phase needing it arrives is a stop, not a guess — running the wrong gate command
and reporting it as passed is the worst thing this pipeline could do.

`CLAUDE.md` outranks the profile. If they disagree, the profile is stale.

## What it depends on

- **`gh`**, authenticated (`gh auth login`) — Phases 4 onward.
- **`git`**, on a feature branch that is not the base branch.

**That's it — no plugin dependencies.** The five commands the pipeline delegates to are bundled:

| Command | Used at |
| --- | --- |
| `/ship:commit` | Phases 1, 3, 7 |
| `/ship:code-review` | Phase 2 |
| `/ship:code-review-fix` | Phases 3, 7 |
| `/ship:execution-report` | Phase 2 |
| `/ship:prp-review` | Phase 6 — multi-agent fan-out over the PR diff |

They're vendored copies, with the provenance, the four changes made on the way in, and the re-sync
procedure recorded in [`VENDORED.md`](plugins/ship/VENDORED.md). Point `commands.*` in your profile at a different
reviewer to override any of them.

## Two things it will not do

- **Merge with `--admin` unless you say so.** That flag exists for the solo-maintainer case, where
  branch protection wants an approving review GitHub won't let you give yourself. On a team repo it
  overrides a real human gate, so it defaults to `false`.
- **Report a phase as done that was skipped.** If an integration layer self-skipped, if CI wasn't
  watched to a terminal state, or if a finding was quietly dropped, it says so in the final summary.

## Layout

```
.claude-plugin/
  marketplace.json          # lists both plugins below
plugins/
  lril/
    .claude-plugin/plugin.json
    commands/               # all 64 — plan-feature, execute, prime, triage, …
  ship/
    .claude-plugin/plugin.json
    commands/
      post-execute.md       # /ship:post-execute — a thin wrapper over the skill
      commit.md             # ┐
      code-review.md        # │ vendored from plugins/lril/commands/ so `ship`
      code-review-fix.md    # │ stands alone with `lril` uninstalled
      execution-report.md   # │
      prp-review.md         # ┘
    skills/post-execute/
      SKILL.md              # the pipeline — single source of truth
      PROFILE.md            # profile schema + field notes
    examples/
      420ai.json            # full worked example (monorepo, DB gate, CI-enforced projection)
      minimal.json          # small repo, npm test, squash merges
    VENDORED.md             # provenance, what was changed, how to re-sync
```

`post-execute.md` is deliberately a **three-line wrapper** around the skill rather than a second copy
of the phases. One source of truth; two entry points that cannot drift.

The vendored five *are* copies and will drift from `plugins/lril/commands/` — that's the accepted cost
of `ship` standing alone. Because both sides now live in this repo, the drift is a one-command `diff`
rather than a comparison against someone's machine; [`plugins/ship/VENDORED.md`](plugins/ship/VENDORED.md)
has the exact invocation and lists the four differences that are supposed to be there.

## Provenance

The `lril` set is described in its own manifest as deriving from the Dynamous
*claude-code-second-brain* workshop. This repository is **private**. Confirm the redistribution terms
of that material before making it public — vendoring into a private repo for your own use across
machines is a different question from publishing it.
