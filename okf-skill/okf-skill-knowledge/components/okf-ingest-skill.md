---
type: Claude Code Skill
title: okf-ingest skill
description: The migration engine — convert existing sources into OKF v0.2 compliance with provenance recorded on every concept.
resource: https://github.com/seanrobertwright/srw-skills/tree/main/okf-skill/okf-ingest
tags:
- claude-code-skill
- okf
- migration
- ingest
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
sources:
- id: ingest-skill-md
  resource: https://github.com/seanrobertwright/srw-skills/blob/main/okf-skill/okf-ingest/SKILL.md
  title: okf-ingest/SKILL.md
- id: source-adapters
  resource: https://github.com/seanrobertwright/srw-skills/blob/main/okf-skill/okf-ingest/reference/source-adapters.md
  title: okf-ingest/reference/source-adapters.md
---

# Overview

The `okf-ingest` skill brings *existing* material — a code repository, a docs set,
an existing/partial bundle (including a v0.1 bundle), or a second brain
(Obsidian/Logseq/Notion) — into OKF v0.2 compliance. It accepts either a local
path or a URL.[^ingest-skill-md]

# Workflow

It runs a fixed five-step process, where the fourth step is mandatory:

1. **Analyze** — inventory the source with
   [analyze_source.py](/components/analyze-source-script.md) and read high-signal files.
2. **Summarize** — report source type, volume, knowledge-bearing content,
   reusable metadata (authors and dates become provenance), and exclusions.
3. **Recommend** — a per-segment verdict (full / partial-derived / none).
4. **Query** — ask the user to choose scope, mode (sidecar vs. in-place), and depth.
5. **Implement** — convert the selection non-destructively, then validate.

# Provenance rules

Every emitted concept carries `generated` (the agent's actor, or the original
author's `human:<id>` in in-place mode with an untouched body) and a `sources`
entry for its origin, with `author` and `last_modified` when the source carries
them. Derived-from-code concepts are `status: draft`; `verified` is never set
during an ingest. A v0.1 bundle is routed through the `okf` skill's
[migrator](/components/migrate-okf-script.md) before normalization.[^source-adapters]

# Structure

- `SKILL.md` — the five-step workflow and path/URL input handling.
- `reference/decision-framework.md` — the scoring rubric behind the verdict.
- `reference/source-adapters.md` — detection signals and conversion recipes per source type.
- `scripts/analyze_source.py` — the source [analyzer](/components/analyze-source-script.md).

# Design note

It deliberately **delegates to the [okf skill](/components/okf-skill.md)** for the
spec, templates, migrator, and validator, so the format lives in exactly one
place. The analyzer only emits *signals*; classification and the convert/skip
decision are made with judgment (e.g. documentation that merely mentions
`[[wikilinks]]` is not a second brain).

# Related

- [okf skill](/components/okf-skill.md) — its dependency.
- [Architecture Overview](/architecture/overview.md)

[^ingest-skill-md]: okf-ingest/SKILL.md
[^source-adapters]: okf-ingest/reference/source-adapters.md
