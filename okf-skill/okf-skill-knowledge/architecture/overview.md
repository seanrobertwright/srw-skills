---
type: Architecture Overview
title: okf-skill Architecture Overview
description: What the okf-skill package is and how its parts relate.
resource: https://github.com/seanrobertwright/srw-skills/tree/main/okf-skill
tags:
- architecture
- okf
- claude-code-skill
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
sources:
- id: okf-skill-readme
  resource: https://github.com/seanrobertwright/srw-skills/blob/main/okf-skill/README.md
  title: okf-skill README
- id: okf-spec
  resource: https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/SPEC.md
  title: Open Knowledge Format specification (v0.2)
---

# Overview

The okf-skill package bundles **two complementary Claude Code skills** for the
Open Knowledge Format (OKF) v0.2, plus example bundles and supporting scripts.
It has no runtime service or build step — it is a collection of skill
definitions (markdown + small standard-library Python scripts) meant to be
copied into a Claude Code skills directory.[^okf-skill-readme]

# Components and data flow

There are two skills with a clear dependency direction:

- **[okf](/components/okf-skill.md)** is the *format authority*: it owns the
  condensed OKF v0.2 spec, the document templates (including one for an
  `Attested Computation`), the conformance
  [validator](/components/validate-okf-script.md), and the v0.1 → v0.2
  [migrator](/components/migrate-okf-script.md). It handles producing,
  maintaining, attesting, validating, migrating, and consuming bundles.
- **[okf-ingest](/components/okf-ingest-skill.md)** is the *migration engine*: it
  analyzes an existing source (using the
  [analyzer](/components/analyze-source-script.md)), recommends a conversion
  verdict, asks the user how to proceed, and implements the choice — **delegating
  to `okf`** for the spec, templates, migrator, and validation.

The typical flow for an ingest:

```
source (repo / docs / vault / URL / v0.1 bundle)
   → okf-ingest: analyze (analyze_source.py — incl. okf_version + v0.1 leftovers)
   → okf-ingest: summarize + recommend (decision-framework)
   → user selects scope/mode/depth
   → okf-ingest: implement using okf templates (generated + sources on every concept)
   → okf: migrate_okf_v01_to_v02.py when the source is a v0.1 bundle
   → okf: validate (validate_okf.py — conformance, family checks, trust summary)
   → conformant OKF v0.2 bundle
```

# What v0.2 adds

The package tracks the upstream specification, which in v0.2 makes provenance
(`sources`), trust (`generated`, `verified`), lifecycle (`status`,
`stale_after`), and attestation (`Attested Computation`) first-class frontmatter
families.[^okf-spec] Every part of the package that touched the retired v0.1
fields (`timestamp`, body `# Citations`) was updated accordingly.

# Knowledge artifacts

The package also ships two example bundles that double as documentation of the
format: a small [example bundle](/bundles/example-bundle.md) and a larger
[OSHA standards catalog](/bundles/osha-standards.md).

# Related

- [okf skill](/components/okf-skill.md) — the dependency that defines the format.
- [okf-ingest skill](/components/okf-ingest-skill.md) — the consumer of that format.

[^okf-skill-readme]: okf-skill README
[^okf-spec]: Open Knowledge Format specification (v0.2)
