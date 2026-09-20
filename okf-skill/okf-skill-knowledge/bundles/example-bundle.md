---
type: Example Bundle
title: example-bundle
description: A tiny, conformant OKF v0.2 demo bundle modeling an e-commerce shop, including one attested computation.
resource: https://github.com/seanrobertwright/srw-skills/tree/main/okf-skill/example-bundle
tags:
- example
- okf-bundle
- ecommerce
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
sources:
- id: example-bundle-src
  resource: https://github.com/seanrobertwright/srw-skills/tree/main/okf-skill/example-bundle
  title: example-bundle in the repository
---

# Overview

`example-bundle` is the smallest demonstration of the format: an e-commerce
shop's warehouse documented as OKF v0.2. It exercises every core feature — a root
`index.md` with `okf_version`, a `log.md`, nested subdirectories, concept docs
with `# Schema`/`# Examples`, `generated` stamps, `sources` with keyed `[^id]`
footnotes, bundle-relative cross-links — and one `Attested Computation` with its
executor skill and attester so a consumer can check that the revenue figure was
produced the sanctioned way.[^example-bundle-src]

# Contents

- `tables/` — `orders` and `customers` warehouse tables.
- `references/metrics/` — `total_revenue` (links to its computation, carries
  `stale_after`) and `repeat_purchase_rate` derived metrics.
- `references/computations/` — `total_revenue`, an `Attested Computation`
  (`runtime: postgres`, two date parameters).
- `references/skills/` — `run-sql`, the executor instructions.
- `references/attesters/` — `sql_equality.py`, the deterministic receipt check.

# Related

- [osha-standards](/bundles/osha-standards.md) — the larger example bundle.
- [okf skill](/components/okf-skill.md) — produces and validates bundles like this.

[^example-bundle-src]: example-bundle in the repository
