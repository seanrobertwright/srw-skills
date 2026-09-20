---
type: Tool
title: validate_okf.py
description: Stdlib OKF v0.1 conformance checker.
resource: https://github.com/seanrobertwright/okf-skill/blob/main/okf/scripts/validate_okf.py
tags:
- tool
- validation
- python
timestamp: '2026-06-24T00:00:00+00:00'
---

# Overview

`validate_okf.py` checks whether a directory conforms to OKF v0.1. It is pure
Python standard library — no dependencies — so it runs anywhere Python 3 is
available.

# Usage

```
python validate_okf.py <bundle_root> [--strict]
```

# Behavior

- **Errors** (non-zero exit) — true conformance failures: a concept doc missing a
  parseable leading frontmatter block or a non-empty `type`; a reserved file with
  frontmatter where it is not allowed.
- **Warnings** (advisory, never fail by default) — broken intra-bundle links,
  missing `index.md`, missing recommended fields. `--strict` makes warnings fail too.

Broken links are intentionally warnings, matching the spec's rule that consumers
must not reject bundles for them.

# Related

- [okf skill](/components/okf-skill.md) — ships and invokes this tool.
- [analyze_source.py](/components/analyze-source-script.md) — the ingest-side counterpart.

# Citations

[1] [validate_okf.py source](https://github.com/seanrobertwright/okf-skill/blob/main/okf/scripts/validate_okf.py)
