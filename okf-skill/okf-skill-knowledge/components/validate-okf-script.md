---
type: Tool
title: validate_okf.py
description: Stdlib OKF v0.2 conformance checker with trust, lifecycle, provenance, and attestation advisories.
resource: https://github.com/seanrobertwright/srw-skills/blob/main/okf-skill/okf/scripts/validate_okf.py
tags:
- tool
- validation
- python
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
sources:
- id: validator-src
  resource: https://github.com/seanrobertwright/srw-skills/blob/main/okf-skill/okf/scripts/validate_okf.py
  title: validate_okf.py source
---

# Overview

`validate_okf.py` checks whether a directory conforms to OKF v0.2 and reports
how trustworthy and fresh its contents are. It is pure Python standard library —
no dependencies — so it runs anywhere Python 3 is available. It reads
frontmatter with a small built-in YAML subset (block and flow mappings/lists,
quoted and wrapped scalars) that covers every construct the spec uses.[^validator-src]

# Usage

```
python validate_okf.py <bundle_root> [--strict] [--quiet]
```

# Behavior

- **Errors** (non-zero exit) — true conformance failures: a concept doc missing a
  parseable leading frontmatter block or a non-empty `type`; an `index.md` with
  frontmatter where it is not allowed.
- **Warnings** (advisory, never fail by default) — broken links, missing
  `index.md`, missing `title`/`description`; v0.1 leftovers (`timestamp`,
  `# Citations`, `okf_version` other than `"0.2"`); malformed families
  (`generated` without `by`, non-convention actors, timestamps without an
  offset, `status` outside draft|stable|deprecated, `sources` entries without
  `resource`, footnotes matching no `sources[].id`); Attested Computations
  missing `runtime`, a computation, an executor, or an attester; path-valued
  fields naming missing bundle files. `--strict` makes warnings fail too.
- **Info** — concepts past their `stale_after`.
- **Summary** — counts of trust tiers (human-reviewed / machine-confirmed /
  unverified) and statuses, so a reader sees what still needs a human look.

Broken links are intentionally warnings, matching the spec's rule that consumers
must not reject bundles for them. Path-valued fields written relative to the
bundle root (as the upstream reference bundle does) are accepted as well as
file-relative ones.

# Related

- [okf skill](/components/okf-skill.md) — ships and invokes this tool.
- [migrate_okf_v01_to_v02.py](/components/migrate-okf-script.md) — fixes the v0.1 leftovers this tool flags.
- [analyze_source.py](/components/analyze-source-script.md) — the ingest-side counterpart.

[^validator-src]: validate_okf.py source
