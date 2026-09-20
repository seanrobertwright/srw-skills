---
type: Glossary
title: OKF Glossary
description: Open Knowledge Format terms used throughout this bundle.
resource: https://github.com/GoogleCloudPlatform/knowledge-catalog/tree/main/okf
tags:
- glossary
- okf
- reference
timestamp: '2026-06-24T00:00:00+00:00'
---

# Terms

- **OKF (Open Knowledge Format)** — A vendor-neutral format for representing
  knowledge as plain markdown files with YAML frontmatter, organized into bundles.
- **Bundle** — A directory tree of `.md` files that forms one knowledge unit; the
  unit of distribution (git repo, archive, or subdirectory).
- **Concept document** — A single non-reserved `.md` file: queryable frontmatter
  plus a free-form markdown body. Must have a non-empty `type`.
- **Frontmatter** — The YAML block delimited by `---` at the top of a concept doc
  (`type`, `title`, `description`, `resource`, `tags`, `timestamp`, …).
- **Reserved filenames** — `index.md` (directory navigation) and `log.md`
  (changelog); they carry no frontmatter, except a root `index.md` may declare
  `okf_version`.
- **`okf_version`** — Optional frontmatter key on the bundle-root `index.md`
  declaring the target spec version (e.g. `"0.1"`).
- **Untyped link graph** — OKF's model where markdown links assert that a
  relationship exists; the relationship's meaning lives in the surrounding prose.
- **Sidecar vs. in-place** — Ingest modes: *sidecar* writes a new bundle beside an
  untouched source (default, safest); *in-place* adds frontmatter / restructures
  the source itself.
- **Full / partial-derived / none** — The three ingest verdicts: map ~1:1,
  extract latent knowledge into new concepts, or skip.

# Related

- [okf skill](/components/okf-skill.md) — enforces these terms.
- [okf-ingest skill](/components/okf-ingest-skill.md) — uses sidecar/in-place and the verdicts.

# Citations

[1] [Open Knowledge Format specification](https://github.com/GoogleCloudPlatform/knowledge-catalog/tree/main/okf)
