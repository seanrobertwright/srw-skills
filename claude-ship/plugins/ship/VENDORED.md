# Vendored commands

`claude-ship` bundles five commands so the pipeline is **self-contained** — it runs end to end on a
machine with nothing else installed, and the Phase 6 deep review is a real specialist fan-out rather
than a self-review.

| Vendored file | Used by | Upstream |
| --- | --- | --- |
| `commands/commit.md` | Phase 1, 3, 7 | `lril` command set |
| `commands/code-review.md` | Phase 2 | `lril` command set |
| `commands/code-review-fix.md` | Phase 3, 7 | `lril` command set |
| `commands/execution-report.md` | Phase 2 | `lril` command set |
| `commands/prp-review.md` | Phase 6 | `lril` command set |

**Upstream now lives in this repository**, at [`plugins/lril/commands/`](../lril/commands/) — the full
`lril` set ships as the second plugin in this marketplace. That makes the drift below *visible*: it is
a `diff` between two paths in one checkout, not a comparison against a machine-local directory that
may itself have moved on.

Original source on the author's machine: `~/.claude/skills/lril/commands/`. The `lril` set is
described in its own manifest as deriving from the Dynamous *claude-code-second-brain* workshop.

> **Before making this repository public**, confirm the redistribution terms of that workshop
> material. Vendoring into a private repo for your own use is a different question from publishing
> it. Nothing here is a legal opinion — it is a flag so the decision is deliberate.

## What was changed on the way in

Copies, not forks — the edits are the minimum needed to make them repo-agnostic and namespaced:

1. **Trigger namespace.** `/lril:*` → `/ship:*` throughout, so the vendored copies do not collide
   with an installed `lril` and it is obvious which set is running.
2. **`code-review.md`** — the hardcoded `.agents/code-reviews/` output path now reads
   `<paths.codeReviews>` from the profile, defaulting to the same value.
3. **`execution-report.md`** — same change for `<paths.executionReports>`.
4. **`code-review-fix.md`** — its trailing `/lril:validate` call (a sixth command that is *not*
   vendored, and would have been a dangling reference) now runs the profile's `gate.full`, which is
   the same concept this plugin already resolves.
5. A provenance comment at the top of each file.

Nothing else was touched. The review philosophy, severity taxonomy and the `--agents` fan-out in
`prp-review.md` are upstream's.

## The cost of vendoring, stated plainly

**These copies will drift.** Improve `lril`'s `prp-review` and this one does not change; improve this
one and `lril` does not. That is the accepted trade for self-containment, but it only stays acceptable
if the drift is deliberate rather than discovered a year later.

So: **fix bugs upstream first, then re-sync here.** Do not treat these files as the place to make a
change for one project — project-specific values belong in `.claude/post-execute.json`, which is
exactly why the three hardcoded paths above were lifted out.

## Re-syncing

Both sides are in this repo, so this runs from the repo root with no external checkout:

```bash
SRC=plugins/lril/commands          # upstream, in-repo
DST=plugins/ship/commands          # the vendored copies

# 1. See what actually diverged, ignoring the namespace rewrite and the provenance header
for f in commit code-review code-review-fix execution-report prp-review; do
  echo "=== $f ==="
  diff <(sed 's|/ship:|/lril:|g; s|/ship-|/lril-|g' "$DST/$f.md" \
          | grep -v '^<!-- VENDORED' | grep -v '^     project-specific') \
       "$SRC/$f.md"
done

# 2. Re-copy, re-apply the namespace rewrite, then RE-APPLY edits 2-4 above by hand.
```

A clean run of step 1 prints only the four intentional differences. Anything else is drift.

Step 2's "by hand" is not laziness: a blind re-copy silently reintroduces the hardcoded `.agents/`
paths and the dangling `/ship:validate` reference, and both fail quietly — the pipeline writes to a
directory the profile said not to use, or calls a command that does not exist. Diff first.

## If you would rather not carry copies

Install the `lril` plugin from this same marketplace, point the profile at it, and the vendored files
are ignored entirely:

```json
{
  "commands": {
    "commit": "/lril:commit",
    "codeReview": "/lril:code-review",
    "codeReviewFix": "/lril:code-review-fix",
    "executionReport": "/lril:execution-report",
    "prReview": "/lril:prp-review <pr-number> --agents all"
  }
}
```

This is what `examples/420ai.json` does, since `lril` is installed on that machine.
