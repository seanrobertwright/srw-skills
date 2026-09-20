# OKF v0.1 — Condensed Normative Reference

This is a working condensation of the Open Knowledge Format v0.1 specification
(GoogleCloudPlatform/knowledge-catalog, `okf/SPEC.md`). When in doubt, the
upstream `SPEC.md` is authoritative.

## 1. Frontmatter fields

### Required
- **`type`** — short string naming the concept kind (e.g. `BigQuery Table`,
  `API Endpoint`, `Playbook`, `Reference`). Free-form, not centrally registered;
  consumers must tolerate unknown types.

### Recommended (priority order)
- **`title`** — human-readable display name; may be derived from filename if absent.
- **`description`** — single-sentence summary, used for previews / search / index entries.
- **`resource`** — URI uniquely identifying the underlying asset (omit for abstract concepts).
- **`tags`** — YAML list of strings, cross-cutting categorization.
- **`timestamp`** — ISO 8601 datetime of last meaningful modification.

### Extensions
Producers MAY add arbitrary additional key-value pairs. Consumers MUST preserve
unknown keys on round-trip and MUST accept documents with unrecognized fields.

## 2. Bundle directory structure

```
bundle_root/
├── index.md                 # optional: directory listing (may hold okf_version frontmatter at root only)
├── log.md                   # optional: chronological history
├── <concept>.md             # concept documents
└── <subdirectory>/          # arbitrary hierarchical nesting
    ├── index.md
    ├── <concept>.md
    └── <subdirectory>/...
```

Distribution: git repo (recommended for history/attribution), tarball/zip, or a
subdirectory inside a larger repo.

## 3. Reserved filenames

| Filename   | Purpose                                            |
|------------|----------------------------------------------------|
| `index.md` | Directory listing for progressive disclosure       |
| `log.md`   | Update history at any hierarchy level              |

All other `.md` files are concept documents.

## 4. Concept document structure

1. **YAML frontmatter** delimited by `---` lines (metadata).
2. **Markdown body** — free-form; structural markdown (headings, lists, tables,
   code blocks) encouraged.

Conventional body sections:

| Heading       | Purpose                                  |
|---------------|------------------------------------------|
| `# Schema`    | Structured field/column descriptions     |
| `# Examples`  | Concrete usage examples                   |
| `# Citations` | External sources backing claims          |

(Other headings — `# Overview`, `# Metrics`, etc. — are fine; these three are
just conventional.)

## 5. Cross-linking

- **Absolute (bundle-relative)** — start with `/`, resolved from bundle root.
  `[customers table](/tables/customers.md)`. **Recommended** — stable across moves.
- **Relative** — standard markdown relative paths. `[neighbor](./other.md)`.
- **Semantics** — a link only asserts *that* a relationship exists; the *kind*
  (parent/child, references, joins-with, depends-on) is conveyed by surrounding
  prose, not the link. Consumers build untyped directed graphs. **Broken links
  are tolerated** — they may represent not-yet-written knowledge.

## 6. `index.md`

No frontmatter permitted (EXCEPT bundle-root `index.md`, which may carry
`okf_version`). Body is grouped link sections:

```markdown
# Section Heading

* [Title 1](relative-url-1) - short description
* [Title 2](relative-url-2) - short description

# Another Section

* [Subdirectory](subdir/) - subdirectory description
```

Descriptions should match the linked concept's `description` frontmatter. May be
auto-generated or synthesized at consumption time.

## 7. `log.md`

Optional chronological history, **newest first**:

```markdown
# Directory Update Log

## 2026-05-22
* **Update**: Description of change
* **Creation**: Description of new concept

## 2026-05-15
* **Initialization**: Initial setup
```

Date headings use ISO 8601 `YYYY-MM-DD`. Bold category words (`**Update**`,
`**Creation**`, `**Deprecation**`, `**Initialization**`) are conventional, not required.

## 8. Citations

Under a `# Citations` heading; may be numbered or bulleted:

```markdown
# Citations

[1] [External source title](https://url)
[2] [Internal reference](/path/to/concept.md)
```

May link to absolute URLs, bundle-relative paths, or `references/` concepts.

## 9. Conformance

A bundle conforms to OKF v0.1 if:
1. Every non-reserved `.md` file contains parseable YAML frontmatter.
2. Every frontmatter block contains a non-empty `type` field.
3. Reserved filenames (`index.md`, `log.md`) follow §6 / §7 structure when present.

Consumers MUST NOT reject a bundle for: missing optional fields; unknown `type`
values; unknown additional frontmatter keys; broken cross-links; missing `index.md`.

## 10. Versioning

Version `<major>.<minor>`. Minor bump = backward-compatible additions; major bump
= breaking changes. Bundles MAY declare a target version via `okf_version: "0.1"`
in the bundle-root `index.md` frontmatter (the only place root-index frontmatter
is permitted). Consumers should attempt best-effort consumption, not reject
unknown versions.
