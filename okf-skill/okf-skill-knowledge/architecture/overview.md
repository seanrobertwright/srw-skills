---
type: Architecture Overview
title: okf-skill Architecture Overview
description: What the okf-skill repository is and how its parts relate.
resource: https://github.com/seanrobertwright/okf-skill
tags:
- architecture
- okf
- claude-code-skill
timestamp: '2026-06-24T00:00:00+00:00'
---

# Overview

The okf-skill repository packages **two complementary Claude Code skills** for the
Open Knowledge Format (OKF), plus example bundles and supporting scripts. It has
no runtime service or build step — it is a collection of skill definitions
(markdown + small standard-library Python scripts) meant to be copied into a
Claude Code skills directory.

# Components and data flow

There are two skills with a clear dependency direction:

- **[okf](/components/okf-skill.md)** is the *format authority*: it owns the
  condensed OKF spec, the document templates, and the conformance
  [validator](/components/validate-okf-script.md). It handles producing,
  maintaining, validating, and consuming bundles.
- **[okf-ingest](/components/okf-ingest-skill.md)** is the *migration engine*: it
  analyzes an existing source (using the
  [analyzer](/components/analyze-source-script.md)), recommends a conversion
  verdict, asks the user how to proceed, and implements the choice — **delegating
  to `okf`** for the spec, templates, and validation.

The typical flow for an ingest:

```
source (repo / docs / vault / URL)
   → okf-ingest: analyze (analyze_source.py)
   → okf-ingest: summarize + recommend (decision-framework)
   → user selects scope/mode/depth
   → okf-ingest: implement using okf templates
   → okf: validate (validate_okf.py)
   → conformant OKF bundle
```

# Knowledge artifacts

The repo also ships two example bundles that double as documentation of the
format: a small [example bundle](/bundles/example-bundle.md) and a larger
[OSHA standards catalog](/bundles/osha-standards.md).

# Related

- [okf skill](/components/okf-skill.md) — the dependency that defines the format.
- [okf-ingest skill](/components/okf-ingest-skill.md) — the consumer of that format.

# Citations

[1] [okf-skill repository](https://github.com/seanrobertwright/okf-skill)
[2] [Open Knowledge Format (upstream spec)](https://github.com/GoogleCloudPlatform/knowledge-catalog/tree/main/okf)
