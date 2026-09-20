---
type: Tool
title: analyze_source.py
description: Stdlib source inventory and source-type detector for ingest.
resource: https://github.com/seanrobertwright/okf-skill/blob/main/okf-ingest/scripts/analyze_source.py
tags:
- tool
- analysis
- python
- ingest
timestamp: '2026-06-24T00:00:00+00:00'
---

# Overview

`analyze_source.py` performs a deterministic scan of a source tree to inform an
OKF ingest decision. Pure standard library.

# Usage

```
python analyze_source.py <path> [--json] [--top N]
```

# Output

- File and extension counts and sizes; markdown stats (how many have frontmatter,
  how many use `[[wikilinks]]`); a code/doc/data content mix.
- Source-type **signals** (`.obsidian`, `mkdocs.yml`, `package.json`, `.git`, …)
  and a heuristic `source_type_guess`.
- Top-level structure and **likely excludes** (build output, vendored deps, VCS,
  large binaries, possible secrets).

It deliberately stops at *signals*; the verdict (full / partial / none) is decided
by the [okf-ingest skill](/components/okf-ingest-skill.md) using its decision
framework, because heuristics alone misfire (e.g. docs that mention `[[wikilinks]]`
look like a vault but are not).

# Related

- [okf-ingest skill](/components/okf-ingest-skill.md) — ships and invokes this tool.
- [validate_okf.py](/components/validate-okf-script.md) — the okf-side counterpart.

# Citations

[1] [analyze_source.py source](https://github.com/seanrobertwright/okf-skill/blob/main/okf-ingest/scripts/analyze_source.py)
