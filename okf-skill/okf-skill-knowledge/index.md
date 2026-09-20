---
okf_version: "0.2"
---

# okf-skill — Derived Knowledge Bundle

A knowledge bundle **derived** from the
[okf-skill directory](https://github.com/seanrobertwright/srw-skills/tree/main/okf-skill)
of the srw-skills repository by the `okf-ingest` skill. It captures knowledge
*about* the skill package — its architecture, components, example bundles, and
vocabulary — rather than copying source files. Each concept's `resource` points
back to its origin, and each concept's `sources` name the files it was derived from.

Provenance: first derived 2026-06-24 (OKF v0.1) from the standalone okf-skill
repository; regenerated 2026-09-20 in OKF v0.2 form after the skill package was
updated to the v0.2 specification. Nothing here has been human-verified yet; the
validator's trust summary reports every concept as unverified.

# Subdirectories

* [architecture](architecture/index.md) - How the skill package fits together at a high level.
* [components](components/index.md) - The two skills and the three supporting scripts.
* [bundles](bundles/index.md) - The example OKF bundles shipped alongside the skills.
* [references](references/index.md) - Glossary of OKF v0.2 terms used throughout.
