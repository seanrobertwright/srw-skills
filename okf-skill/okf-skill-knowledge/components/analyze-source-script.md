---
type: Tool
title: analyze_source.py
description: Stdlib source inventory and source-type detector for ingest, including OKF version and v0.1-leftover signals.
resource: https://github.com/seanrobertwright/srw-skills/blob/main/okf-skill/okf-ingest/scripts/analyze_source.py
tags:
- tool
- analysis
- python
- ingest
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
sources:
- id: analyzer-src
  resource: https://github.com/seanrobertwright/srw-skills/blob/main/okf-skill/okf-ingest/scripts/analyze_source.py
  title: analyze_source.py source
---

# Overview

`analyze_source.py` performs a deterministic scan of a source tree to inform an
OKF ingest decision. Pure standard library.[^analyzer-src]

# Usage

```
python analyze_source.py <path> [--json] [--top N]
```

# Output

- File and extension counts and sizes; markdown stats (how many have frontmatter,
  how many use `[[wikilinks]]`); a code/doc/data content mix.
- Source-type **signals** (`.obsidian`, `mkdocs.yml`, `package.json`, `.git`, …)
  and a heuristic `source_type_guess`.
- **OKF signals**: the `okf_version` declared by a root `index.md`, and counts
  of v0.1 leftovers (`timestamp` keys, `# Citations` sections); when present the
  guess adds "needs v0.1 → v0.2 migration".
- Top-level structure and **likely excludes** (build output, vendored deps, VCS,
  large binaries, possible secrets).

It deliberately stops at *signals*; the verdict (full / partial / none) is decided
by the [okf-ingest skill](/components/okf-ingest-skill.md) using its decision
framework, because heuristics alone misfire (e.g. docs that mention `[[wikilinks]]`
look like a vault but are not).

# Related

- [okf-ingest skill](/components/okf-ingest-skill.md) — ships and invokes this tool.
- [validate_okf.py](/components/validate-okf-script.md) — the okf-side counterpart.

[^analyzer-src]: analyze_source.py source
