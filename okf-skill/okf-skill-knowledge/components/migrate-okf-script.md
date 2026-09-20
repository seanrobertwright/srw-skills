---
type: Tool
title: migrate_okf_v01_to_v02.py
description: Stdlib rewriter that brings an OKF v0.1 bundle into v0.2 form while preserving every other frontmatter key verbatim.
resource: https://github.com/seanrobertwright/srw-skills/blob/main/okf-skill/okf/scripts/migrate_okf_v01_to_v02.py
tags:
- tool
- migration
- python
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
sources:
- id: migrator-src
  resource: https://github.com/seanrobertwright/srw-skills/blob/main/okf-skill/okf/scripts/migrate_okf_v01_to_v02.py
  title: migrate_okf_v01_to_v02.py source
---

# Overview

`migrate_okf_v01_to_v02.py` applies the two breaking changes of OKF v0.2 (§13)
to a v0.1 bundle. It edits frontmatter as text rather than re-serializing it, so
key order, comments, and unknown keys survive untouched.[^migrator-src]

# Usage

```
python migrate_okf_v01_to_v02.py <bundle_root> --by <actor> [--dry-run] [--keep-timestamp]
```

`--by` is the actor performing the migration, in the OKF actor convention; it
becomes `generated.by` on every migrated concept.

# Behavior

1. `timestamp: <value>` → `generated: { by: <actor>, at: <value as ISO 8601 UTC> }`
   when no `generated` exists. The original instant is kept so freshness is not
   falsely reset.
2. A body `# Citations` section → `sources` entries (`id`, `resource`, `title`).
   Positional references such as `[2]` become keyed `[^id]` footnotes with
   matching definitions; citations nobody references become uncited `sources`
   entries and no footnote is invented.
3. Root `index.md`: `okf_version` → `"0.2"`.
4. Root `log.md`: a dated `**Update**` entry is prepended.

The run is idempotent (a second pass reports every concept as already v0.2) and
never adds `verified` — a migration confirms nothing.

# Related

- [okf skill](/components/okf-skill.md) — ships and invokes this tool in its "Migrate" workflow.
- [validate_okf.py](/components/validate-okf-script.md) — run after migrating; flags any v0.1 leftovers.

[^migrator-src]: migrate_okf_v01_to_v02.py source
