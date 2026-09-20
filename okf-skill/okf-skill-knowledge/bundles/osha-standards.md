---
type: Example Bundle
title: osha-standards
description: A structural catalog of all OSHA 29 CFR standards Parts, in OKF v0.2 form.
resource: https://github.com/seanrobertwright/srw-skills/tree/main/okf-skill/osha-standards
tags:
- example
- okf-bundle
- osha
- compliance
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
sources:
- id: osha-bundle-src
  resource: https://github.com/seanrobertwright/srw-skills/tree/main/okf-skill/osha-standards
  title: osha-standards in the repository
---

# Overview

`osha-standards` is a larger, real-world bundle: a complete structural catalog of
the six OSHA standards Parts in 29 CFR Chapter XVII (general industry,
construction, the three maritime sectors, and agriculture). Each Part is a concept
enumerating all of its subparts; bodies summarize scope and cite the authoritative
eCFR / osha.gov text — as `sources` entries with `[^osha-index]` / `[^ecfr]`
footnotes — rather than reproducing regulation.[^osha-bundle-src]

# Contents

- `parts/` — Parts 1910, 1915, 1917, 1918, 1926, 1928, each with a full subpart table.
- `references/` — how OSHA standards are organized (horizontal vs. vertical, the General Duty Clause).

# Trust state

All seven concepts are `generated` by the skill and remain **unverified**; a
compliance professional confirming a Part against osha.gov would append a
`verified: { by: human:<id>, at: ... }` event.

# Related

- [example-bundle](/bundles/example-bundle.md) — the smaller example bundle.
- [okf skill](/components/okf-skill.md) — the skill used to author it.

[^osha-bundle-src]: osha-standards in the repository
