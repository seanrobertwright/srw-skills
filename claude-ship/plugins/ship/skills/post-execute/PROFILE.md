# The project profile

Everything repo-specific the pipeline needs, in one optional file:
**`.claude/post-execute.json`**, committed in the target repo.

Nothing here is required. An absent file means every field falls back to auto-detection, then to a
documented default, then to **asking you**. The file exists so the pipeline stops guessing about the
things that are expensive to get wrong — the gate command and the merge strategy above all.

## Resolution order

1. `.claude/post-execute.json` in the repo — wins outright, field by field.
2. Auto-detection (see the table in [`SKILL.md`](./SKILL.md#auto-detection-rules)).
3. A documented default.
4. **STOP and ask** — for any field whose phase is about to run and which is still unresolved.

`CLAUDE.md` outranks a profile that contradicts it. If the profile says `squash` and `CLAUDE.md` says
"this repo uses merge commits", the profile is stale — say so rather than silently obeying it.

## Schema

Every field is optional.

```jsonc
{
  // The PR target. Auto-detected from the repo's default branch.
  "baseBranch": "main",

  // Local verification. `fast` runs pre-commit; `full` is the complete gate.
  "gate": {
    "fast": "npm run repo-health:fast",
    "full": "npm run repo-health"
  },

  // Extra checks CI runs that the local gate does NOT. Run before pushing.
  // Each is a shell command, executed in order; any non-zero exit stops the pipeline.
  "prePush": ["npm run lint", "npm run format:check", "npm run typecheck:dashboard"],

  // A gate layer that SELF-SKIPS without infrastructure — the "skipped ≠ passed" case.
  // Omit entirely when the repo has none.
  "dbGate": {
    "up": "npm run db:up",
    "migrate": "npm run db:migrate",
    "verify": "npm run repo-health -- --require-db"
  },

  // Where the pipeline reads and writes its artifacts.
  "paths": {
    "plans": ".agents/plans",
    "codeReviews": ".agents/code-reviews",
    "executionReports": ".agents/execution-reports"
  },

  // A status file that must stay in sync with shipped work, and often has a CI check
  // enforcing it. Omit when the repo has no such projection.
  "projection": {
    "file": "SUMMARY.md",
    "note": "Flip the slice to ✅ in BOTH the §0 status block and the §6 roadmap, in the same commit as the execution report."
  },

  // Required check names, for reporting. Omit to use whatever `gh pr checks` reports.
  "checks": ["repo-health", "Lint, Test, Build"],

  // How the PR is merged. `admin` bypasses the approving-review requirement and is for
  // SOLO repos only — on a team repo it overrides a real human gate.
  "merge": {
    "strategy": "merge", // "merge" | "squash" | "rebase"
    "admin": true,
    "deleteBranch": true
  },

  // Slash commands to delegate to. OMIT THIS BLOCK to use the bundled /ship:* commands —
  // it exists to OVERRIDE them with a different reviewer, not to enable them.
  "commands": {
    "commit": "/lril:commit",
    "codeReview": "/lril:code-review",
    "codeReviewFix": "/lril:code-review-fix",
    "executionReport": "/lril:execution-report",
    "prReview": "/lril:prp-review <pr-number> --agents all"
  }
}
```

## Field notes

**`gate.fast` vs `gate.full`.** The fast gate runs before every commit, so it must be quick and must
not need infrastructure. The full gate runs once before the push. If the repo has only one, set
`gate.full` and leave `fast` out — the pipeline will use `full` in both places rather than skipping
the pre-commit check.

**`prePush` is where most red PRs come from.** Formatters and linters are frequently outside the main
gate but inside CI. The single most common failure is a formatter that also lints Markdown, tripping
on the report file the pipeline itself just wrote.

**`dbGate.migrate` and test databases.** A dev-database migrate command usually does *not* touch a
separate test database. If yours needs a second invocation, put both in the string:
`"migrate": "npm run db:migrate && DATABASE_URL=$TEST_URL npm run db:migrate"`.

**`merge.admin` is a real bypass.** It is correct for a solo repo where branch protection requires an
approval GitHub will not let you give yourself. It is wrong anywhere a second person is expected to
review. Default is `false`; set it deliberately.

**`commands.*` is an override block, not a dependency list.** The five commands it names are
**bundled with this plugin** ([`VENDORED.md`](../../VENDORED.md)), so omitting the block gives you the
working `/ship:*` set. Set it only to point at a *different* reviewer. If an override names something
uninstalled, the pipeline still runs — it does the reading inline and says so, because a specialist
fan-out and a self-review are different levels of evidence.

## Examples

- [`examples/420ai.json`](../../examples/420ai.json) — the full worked example this pipeline was
  extracted from: a solo monorepo with a `repo-health` gate, a `SUMMARY.md` projection enforced by
  CI, a self-skipping Postgres integration layer, and merge-commit history.
- [`examples/minimal.json`](../../examples/minimal.json) — a small repo with a test script and squash
  merges.
