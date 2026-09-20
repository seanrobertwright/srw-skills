---
type: Claude Code Skill
title: okf skill
description: The format authority — produce, maintain, validate, and consume OKF bundles.
resource: https://github.com/seanrobertwright/okf-skill/tree/main/okf
tags:
- claude-code-skill
- okf
- authoring
timestamp: '2026-06-24T00:00:00+00:00'
---

# Overview

The `okf` skill is the repository's authority on the Open Knowledge Format. It
teaches Claude Code to produce new bundles, maintain existing ones, validate
conformance, and consume bundles to inform other work. Other skills depend on it
rather than re-implementing the spec.

# Structure

- `SKILL.md` — trigger and operating guide: the mental model, the hard rules, and
  four workflows (produce / add-update / validate / consume).
- `reference/spec.md` — a condensed, normative restatement of OKF v0.1, loaded on
  demand (progressive disclosure) so the trigger stays cheap.
- `templates/` — drop-in scaffolds: `concept.md`, `index.md`, `log.md`.
- `scripts/validate_okf.py` — the conformance [validator](/components/validate-okf-script.md).

# Key rules it enforces

Every non-reserved `.md` opens with YAML frontmatter containing a non-empty
`type`; `index.md`/`log.md` carry no frontmatter (except a root `index.md` may
declare `okf_version`); links are preferably bundle-relative; unknown keys and
broken links are tolerated, never rejected.

# Related

- [okf-ingest skill](/components/okf-ingest-skill.md) — depends on this skill for the format.
- [Architecture Overview](/architecture/overview.md) — where this fits.
- [Glossary](/references/glossary.md) — terms this skill defines.

# Citations

[1] [okf/ in the repository](https://github.com/seanrobertwright/okf-skill/tree/main/okf)
