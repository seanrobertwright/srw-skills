---
type: Example Bundle
title: example-bundle
description: A tiny, conformant demo bundle modeling an e-commerce shop.
resource: https://github.com/seanrobertwright/okf-skill/tree/main/example-bundle
tags:
- example
- okf-bundle
- ecommerce
timestamp: '2026-06-24T00:00:00+00:00'
---

# Overview

`example-bundle` is the smallest demonstration of the format: an e-commerce shop's
warehouse documented as OKF. It exercises every core feature — a root `index.md`
with `okf_version`, a `log.md`, nested subdirectories, concept docs with
`# Schema`/`# Examples`/`# Citations`, and bundle-relative cross-links.

# Contents

- `tables/` — `orders` and `customers` warehouse tables.
- `references/metrics/` — `total_revenue` and `repeat_purchase_rate` derived metrics.

# Related

- [osha-standards](/bundles/osha-standards.md) — the larger example bundle.
- [okf skill](/components/okf-skill.md) — produced and validates bundles like this.

# Citations

[1] [example-bundle in the repository](https://github.com/seanrobertwright/okf-skill/tree/main/example-bundle)
