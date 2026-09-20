---
type: Glossary
title: OKF Glossary
description: Open Knowledge Format v0.2 terms used throughout this bundle.
resource: https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/SPEC.md
tags:
- glossary
- okf
- reference
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
sources:
- id: okf-spec
  resource: https://github.com/GoogleCloudPlatform/open-knowledge-format/blob/main/SPEC.md
  title: Open Knowledge Format specification (v0.2)
---

# Format terms

Definitions follow the upstream specification.[^okf-spec]

- **OKF (Open Knowledge Format)** — A vendor-neutral format for representing
  knowledge as plain markdown files with YAML frontmatter, organized into bundles.
- **Bundle** — A directory tree of `.md` files that forms one knowledge unit; the
  unit of distribution (git repo, archive, or subdirectory).
- **Concept document** — A single non-reserved `.md` file: queryable frontmatter
  plus a free-form markdown body. Must have a non-empty `type`.
- **Concept ID** — The concept's path within the bundle without the `.md` suffix.
- **Frontmatter** — The YAML block delimited by `---` at the top of a concept doc
  (`type`, `title`, `description`, `resource`, `tags`, plus the families below).
- **Reserved filenames** — `index.md` (directory navigation) and `log.md`
  (changelog); `index.md` carries no frontmatter, except a root `index.md` may
  declare `okf_version`.
- **`okf_version`** — Optional frontmatter key on the bundle-root `index.md`
  declaring the target spec version (e.g. `"0.2"`).
- **Untyped link graph** — OKF's model where markdown links assert that a
  relationship exists; the relationship's meaning lives in the surrounding prose.

# Provenance, trust, and lifecycle (v0.2)

- **`sources`** — Frontmatter list of the materials a concept derives from; each
  entry has a `resource` (URL, bundle path, or scope descriptor) and optionally
  an `id`, `title`, and the credibility signals `author`, `usage_count`,
  `last_modified` (framed by a sibling `usage_window`).
- **Footnote attribution** — A body footnote `[^id]` whose label is a
  `sources[].id`; replaces the v0.1 `# Citations` list.
- **Actor** — An identity string: `<producer>/<version>` for agents and tools,
  `human:<id>` for people, `process:<id>` for automation.
- **`generated`** — `{ by: <actor>, at: <ISO 8601> }`: who produced the current
  content and when it last meaningfully changed; replaces the v0.1 `timestamp`.
- **`verified`** — A list of `{ by, at }` events recording who or what confirmed
  the content against its sources or resource. A bare mapping counts as a
  one-element list.
- **Trust tier** — Derived, not stored: *unverified* (no `verified`),
  *machine-confirmed* (only non-`human:` verifiers), *human-reviewed* (any
  `human:` verifier).
- **`status`** — `draft` | `stable` (default) | `deprecated`.
- **`stale_after`** — An absolute instant after which the concept is stale
  (`now >= stale_after`).

# Attestation (v0.2)

- **Attested Computation** — A concept of that `type` carrying a sanctioned way
  to compute a value: `runtime`, typed `parameters`, the computation (a fenced
  block under `# Computation` or a `computation:` file), an `executor`, and an
  `attester`.
- **Executor** — Run instructions or code (`executor.resource`) that executes a
  computation and returns a **receipt** shaped by `executor.receipt`.
- **Attester** — Deterministic, no-LLM code (`attester.resource`) that inspects a
  receipt and returns a verdict; runs consumer-side.
- **Receipt / verdict** — Runtime artifacts of one run; never stored in the bundle.

# Ingest terms

- **Sidecar vs. in-place** — Ingest modes: *sidecar* writes a new bundle beside an
  untouched source (default, safest); *in-place* adds frontmatter / restructures
  the source itself.
- **Full / partial-derived / none** — The three ingest verdicts: map ~1:1,
  extract latent knowledge into new concepts, or skip.

# Related

- [okf skill](/components/okf-skill.md) — enforces these terms.
- [okf-ingest skill](/components/okf-ingest-skill.md) — uses sidecar/in-place and the verdicts.

[^okf-spec]: Open Knowledge Format specification (v0.2)
