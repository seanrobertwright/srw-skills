---
type: Claude Code Skill
title: okf skill
description: The format authority — produce, maintain, attest, validate, migrate, and consume OKF v0.2 bundles.
resource: https://github.com/seanrobertwright/srw-skills/tree/main/okf-skill/okf
tags:
- claude-code-skill
- okf
- authoring
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
sources:
- id: okf-skill-md
  resource: https://github.com/seanrobertwright/srw-skills/blob/main/okf-skill/okf/SKILL.md
  title: okf/SKILL.md
- id: okf-spec-ref
  resource: https://github.com/seanrobertwright/srw-skills/blob/main/okf-skill/okf/reference/spec.md
  title: okf/reference/spec.md (condensed v0.2 reference)
---

# Overview

The `okf` skill is the package's authority on the Open Knowledge Format v0.2. It
teaches Claude Code to produce new bundles, maintain existing ones, give metrics
attested computations, validate conformance, migrate v0.1 bundles, and consume
bundles — weighing what it reads by trust tier and freshness. Other skills
depend on it rather than re-implementing the spec.[^okf-skill-md]

# Structure

- `SKILL.md` — trigger and operating guide: the mental model, the hard rules, a
  table of which trust/lifecycle/provenance fields to write and when, and six
  workflows (produce / add-update / attest / validate / migrate / consume).
- `reference/spec.md` — a condensed, normative restatement of OKF v0.2 including
  the changes from v0.1, loaded on demand (progressive disclosure) so the trigger
  stays cheap.[^okf-spec-ref]
- `templates/` — drop-in scaffolds: `concept.md`, `attested-computation.md`,
  `index.md`, `log.md`.
- `scripts/validate_okf.py` — the conformance [validator](/components/validate-okf-script.md).
- `scripts/migrate_okf_v01_to_v02.py` — the [migrator](/components/migrate-okf-script.md).

# Key rules it enforces

Every non-reserved `.md` opens with YAML frontmatter containing a non-empty
`type`; `index.md` carries no frontmatter (except a root `index.md` may declare
`okf_version`); timestamps are ISO 8601 with an explicit offset; identities use
the actor convention (`<producer>/<version>`, `human:<id>`, `process:<id>`) with
`human:` reserved for real people; provenance lives in `sources` with keyed
`[^id]` footnotes, not a `# Citations` list; links are preferably
bundle-relative; unknown keys and broken links are tolerated, never rejected.

# Trust discipline

When the agent writes content it stamps `generated` with its own actor, cites
`sources`, and never invents a `verified` event — `verified` is appended only
when a human confirms (their `human:<id>`) or the agent itself re-checks the
resource (machine-confirmed). Synthesized, unconfirmed knowledge is
`status: draft`; retired knowledge is `status: deprecated`, never deleted.

# Related

- [okf-ingest skill](/components/okf-ingest-skill.md) — depends on this skill for the format.
- [Architecture Overview](/architecture/overview.md) — where this fits.
- [Glossary](/references/glossary.md) — terms this skill defines.

[^okf-skill-md]: okf/SKILL.md
[^okf-spec-ref]: okf/reference/spec.md (condensed v0.2 reference)
