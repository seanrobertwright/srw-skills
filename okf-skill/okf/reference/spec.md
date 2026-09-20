# OKF v0.2 — Condensed Normative Reference

This is a working condensation of the Open Knowledge Format v0.2 specification
(GoogleCloudPlatform/open-knowledge-format, `SPEC.md`). When in doubt, the
upstream `SPEC.md` is authoritative. What changed from v0.1 is in §13.

## 1. Frontmatter fields

### Required
- **`type`** — short string naming the concept kind (e.g. `BigQuery Table`,
  `API Endpoint`, `Metric`, `Playbook`, `Reference`, `Attested Computation`).
  Free-form, not centrally registered; consumers must tolerate unknown types.
  A concept carrying only `type` is fully conformant.

### Recommended
- **`title`** — human-readable display name; may be derived from filename if absent.
- **`description`** — single-sentence summary, used for previews / search / index entries.
- **`resource`** — URI uniquely identifying the underlying asset (omit for abstract concepts).
- **`tags`** — YAML list of short strings, cross-cutting categorization.

### Optional families (§5, §10)
- **Provenance:** `sources`, `usage_window`.
- **Trust:** `generated`, `verified`.
- **Lifecycle:** `status`, `stale_after`.
- **Computation** (Attested Computation only): `runtime`, `parameters`,
  `computation`, `executor`, `attester`.

### Extensions
Producers MAY add arbitrary additional key-value pairs. Consumers MUST preserve
unknown keys on round-trip and MUST accept documents with unrecognized fields.

### Timestamps
Every timestamp-valued key (`generated.at`, `verified[].at`, `stale_after`,
`sources[].last_modified`, `usage_window.from/to`) is an ISO 8601 datetime **with
an explicit UTC offset**, e.g. `2026-06-30T14:00:00Z`. A date-only value names a
different instant in every timezone and is not a valid OKF timestamp.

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
subdirectory inside a larger repo. A `references/` subdirectory conventionally
mirrors external material, run instructions, or code as first-class concepts
(sources, executors, and attesters commonly point into it); it is a naming
convention, not a requirement.

## 3. Reserved filenames

| Filename   | Purpose                                            |
|------------|----------------------------------------------------|
| `index.md` | Directory listing for progressive disclosure (§6)  |
| `log.md`   | Update history at any hierarchy level (§7)         |

All other `.md` files are concept documents. Tags are aggregated by consumers
at read time from the `tags` field; there is no tag file format.

## 4. Concept document structure

1. **YAML frontmatter** delimited by `---` lines (metadata).
2. **Markdown body** — free-form; structural markdown (headings, lists, tables,
   code blocks) encouraged.

Conventional body sections:

| Heading         | Purpose                                                     |
|-----------------|-------------------------------------------------------------|
| `# Schema`      | Structured field/column descriptions                        |
| `# Examples`    | Concrete usage examples                                     |
| `# Computation` | The sanctioned computation of an Attested Computation (§10) |

Other headings (`# Overview`, `# Related`, `# Definition`, …) are fine. Per-claim
attribution uses **markdown footnotes keyed to `sources[].id`** (§5.1), not a
body citations list.

## 5. Provenance, trust, and lifecycle

All optional. Absence carries meaning (an unverified concept is distinguishable
from a verified one) but is never rejected.

### 5.1 Provenance: `sources` and `usage_window`

```yaml
sources:
  - id: ga4-schema                      # optional; SHOULD be present when the body cites it
    resource: https://developers.google.com/analytics/bigquery/export-schema   # REQUIRED per entry
    title: GA4 BigQuery Export schema   # optional
    author: team:ga4-docs               # optional credibility signal (actor, §8)
    usage_count: 5000                   # optional credibility signal
    last_modified: 2026-05-30T00:00:00Z # optional credibility signal
usage_window: { from: 2026-06-01T00:00:00Z, to: 2026-06-30T00:00:00Z }
```

- `resource` names a concrete artifact (absolute URL, bundle-relative path, or
  path into `references/`) **or** a population/scope descriptor a consumer cannot
  follow (e.g. `all queries in BigQuery project X`).
- Credibility signals are objective per-source facts; OKF records the signals,
  never a score. `author` = authority; `usage_count` over `usage_window` =
  adoption/liveness (coarse — order of magnitude and trend, not a ranking);
  `last_modified` = source recency (distinct from `generated.at`).
- `usage_window` is written once as a sibling of `sources`; a single entry MAY
  carry its own to override.
- Lineage is expressed through links: when a `resource` points at another OKF
  concept, consumers MAY recurse into that concept's own `sources`. Explicit
  `derived_from` / data lineage is out of scope for v0.2.

**Per-claim attribution** — a footnote whose label is a `sources[].id`:

```markdown
The `events_` table is sharded daily as `events_YYYYMMDD`.[^ga4-schema]

[^ga4-schema]: GA4 BigQuery Export schema
```

The label is the join key into `sources`; labels are keyed (stable across
reordering), never positional.

### 5.2 Trust: `generated` and `verified`

```yaml
generated: { by: reference_agent/gemini-2.5-pro, at: 2026-06-20T22:53:05Z }
verified:
  - { by: human:ahormati, at: 2026-06-25T09:00:00Z }
  - { by: process:finance-nightly, at: 2026-06-26T02:00:00Z }
```

- `generated.by` (REQUIRED within `generated`): the actor (§8) that produced the
  current content. `generated.at`: the content's last meaningful change.
- `verified`: list of `{ by, at }` verification events (independent checks). "How
  recently verified" is the latest `at`. Independent of `generated.at`.
- A single verifier MAY be a bare `{ by, at }` mapping; consumers MUST treat it
  as a one-element list.

### 5.3 Trust tiers (derived, advisory)

- No `verified` ⇒ **unverified**.
- `verified` by non-`human:` actors only ⇒ **machine-confirmed**.
- `verified` by any `human:<id>` actor ⇒ **human-reviewed**.

Trust tiers are advisory signals, not access control; consumers MUST NOT reject
a concept for lacking them.

### 5.4 Lifecycle: `status`

`status: draft | stable | deprecated`. Absent ⇒ `stable`. `draft` = not yet
reviewed / possibly incomplete; `deprecated` = kept for links and history, no
longer current.

### 5.5 Lifecycle: `stale_after`

`stale_after: 2026-09-23T00:00:00Z` — an absolute instant (never a relative
TTL). Stale when `now >= stale_after`.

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
`**Creation**`, `**Deprecation**`, `**Verified**`) are conventional, not required.

## 8. Actor convention

Identity-valued fields (`generated.by`, `verified[].by`, and by convention
`sources[].author`) use one convention:

- `<producer>/<version>` — agents and tools, e.g. `reference_agent/gemini-2.5-pro`.
- `human:<id>` — a person, e.g. `human:ahormati`.
- `process:<id>` — an automated process, e.g. `process:finance-nightly`.

Trust classification keys off the `human:` prefix, so producers MUST use it for
hand-authored or human-confirmed content — and MUST NOT use it for anything else.

## 9. Cross-linking and path-valued fields

- **Absolute (bundle-relative)** — start with `/`, resolved from bundle root.
  `[customers table](/tables/customers.md)`. **Recommended** — stable across moves.
- **Relative** — standard markdown relative paths. `[neighbor](./other.md)`.
- A link only asserts *that* a relationship exists; the *kind* is conveyed by
  surrounding prose. Consumers build untyped directed graphs. **Broken links are
  tolerated** — they may represent not-yet-written knowledge.
- Path-valued fields (`resource`, `sources[].resource`, `computation`,
  `executor.resource`, `attester.resource`) accept an absolute URL, a
  bundle-relative path beginning with `/`, or a relative path.

## 10. Attested Computation

A concept of `type: Attested Computation` carries a sanctioned way to *compute*
a value, so a consumer can confirm a number was produced the blessed way rather
than improvised. One computation per concept; concepts that need the value
(a `Metric`, a table) link to it with a normal markdown link.

Contract fields (top-level frontmatter, alongside §5 families):

- **`runtime`** — REQUIRED for this type. How the computation runs and what
  `parameters` mean: `bigquery`, `postgres`, `dbt`, `python`, `Looker`, …
- **`parameters`** — list of `{ name, type, required }` — the only holes an agent
  may fill. The agent MUST NOT author or edit the computation.
- **`computation`** — optional path to a file holding the computation. Absent ⇒
  the single fenced block under the body's `# Computation` heading is it.
- **`executor`** — `{ resource, receipt }`: `resource` names run instructions or
  code; `receipt` lists the fields a run must return (e.g. `[job_id,
  executed_sql, result]`).
- **`attester`** — `{ resource }`: deterministic, no-LLM code that takes a receipt
  and returns a verdict. Runs consumer-side.

```yaml
type: Attested Computation
runtime: bigquery
parameters:
  - { name: year, type: integer, required: true }
executor:
  resource: references/skills/run-on-bq.md
  receipt: [job_id, executed_sql, result]
attester:
  resource: references/attesters/revenue.py
```

Consumer flow (informative): discover by `type` → load contract + computation →
parameterize → execute (get receipt) → attest (compare what ran against
`computation` bound with the claimed parameters; re-read the value from the
receipt's authoritative source) → gate (refuse a failing attestation; warn or
refuse when `now >= stale_after`). Receipts and verdicts are runtime artifacts,
**not** stored in the bundle.

`verified` (definition still matches policy; doc-level, stored) and attestation
(one run produced the value the sanctioned way; per-call, not stored) are
distinct and both needed.

## 11. Conformance

A bundle conforms to OKF v0.2 if:
1. Every non-reserved `.md` file contains parseable YAML frontmatter.
2. Every frontmatter block contains a non-empty `type` field.
3. Reserved filenames (`index.md`, `log.md`) follow §6 / §7 structure when present.

When optional families are present, producers SHOULD follow §5–§10, and consumers
MUST treat a bare `verified` mapping as a one-element list, MUST NOT reject a
concept for missing any optional family, SHOULD derive trust tiers and staleness
only from the specified fields, and SHOULD surface (not drop) a failing attestation.

Consumers MUST NOT reject a bundle for: missing optional fields; unknown `type`
values; unknown additional frontmatter keys; broken cross-links; missing `index.md`.

## 12. Versioning

Version `<major>.<minor>`. Minor bump = backward-compatible additions; major bump
= breaking changes. Bundles MAY declare a target version via `okf_version: "0.2"`
in the bundle-root `index.md` frontmatter (the only place index frontmatter is
permitted). Consumers should attempt best-effort consumption, not reject unknown
versions.

Deferred to a future revision: the runtime protocol (receipt/verdict wire
formats), the attester ABI and sandboxing, attestation caching, and
semantic-layer templates (Looker, dbt).

## 13. Changes from v0.1

**Breaking (renamed / retired fields):**
- `timestamp` → **`generated: { by, at }`**. Consumers MAY fall back to a legacy
  `timestamp` when `generated` is absent.
- body `# Citations` list → **`sources`** frontmatter with footnote attribution.
  Consumers SHOULD read `sources` and MAY still parse a legacy `# Citations` list.

**Additive:** `sources` (+ `author`, `usage_count`, `last_modified`,
`usage_window`); `generated`, `verified`; `status`, `stale_after`; the
`Attested Computation` type with `runtime`, `parameters`, `computation`,
`executor`, `attester`; the `# Computation` heading; the actor convention.

Everything else (bundle structure, reserved filenames, required `type`,
recommended `title`/`description`/`resource`/`tags`, cross-linking, index and
log files, permissive conformance) is carried forward unchanged.
