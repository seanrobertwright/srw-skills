---
type: Claude Code Skill
title: okf-ingest skill
description: The migration engine — convert existing sources into OKF compliance.
resource: https://github.com/seanrobertwright/okf-skill/tree/main/okf-ingest
tags:
- claude-code-skill
- okf
- migration
- ingest
timestamp: '2026-06-24T00:00:00+00:00'
---

# Overview

The `okf-ingest` skill brings *existing* material — a code repository, a docs set,
an existing/partial bundle, or a second brain (Obsidian/Logseq/Notion) — into OKF
compliance. It accepts either a local path or a URL.

# Workflow

It runs a fixed five-step process, where the fourth step is mandatory:

1. **Analyze** — inventory the source with
   [analyze_source.py](/components/analyze-source-script.md) and read high-signal files.
2. **Summarize** — report source type, volume, knowledge-bearing content, and exclusions.
3. **Recommend** — a per-segment verdict (full / partial-derived / none).
4. **Query** — ask the user to choose scope, mode (sidecar vs. in-place), and depth.
5. **Implement** — convert the selection non-destructively, then validate.

# Structure

- `SKILL.md` — the five-step workflow and path/URL input handling.
- `reference/decision-framework.md` — the scoring rubric behind the verdict.
- `reference/source-adapters.md` — detection signals and conversion recipes per source type.
- `scripts/analyze_source.py` — the source [analyzer](/components/analyze-source-script.md).

# Design note

It deliberately **delegates to the [okf skill](/components/okf-skill.md)** for the
spec, templates, and validator, so the format lives in exactly one place. The
analyzer only emits *signals*; classification and the convert/skip decision are
made with judgment (e.g. documentation that merely mentions `[[wikilinks]]` is not
a second brain).

# Related

- [okf skill](/components/okf-skill.md) — its dependency.
- [Architecture Overview](/architecture/overview.md)

# Citations

[1] [okf-ingest/ in the repository](https://github.com/seanrobertwright/okf-skill/tree/main/okf-ingest)
