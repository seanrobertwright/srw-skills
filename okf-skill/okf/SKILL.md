---
name: okf
description: >-
  Create, maintain, validate, migrate, and consume Open Knowledge Format (OKF)
  v0.2 bundles — vendor-neutral knowledge directories made of plain markdown
  files with YAML frontmatter that carry provenance (sources), trust (generated,
  verified), lifecycle (status, stale_after), and attested computations. Use when
  the user wants to capture a project's datasets, schemas, APIs, architecture,
  domain concepts, metrics, or playbooks as a durable OKF bundle; add or update
  OKF concept documents; build or refresh index.md / log.md; validate a bundle
  for conformance; migrate a v0.1 bundle to v0.2; or read an existing OKF bundle
  (and judge how much to trust it) to inform work. Triggers on "OKF", "open
  knowledge format", "knowledge bundle", "knowledge catalog", "attested
  computation".
---

# Open Knowledge Format (OKF) v0.2

OKF is a **universal, vendor-neutral format for representing knowledge as plain
markdown files with YAML frontmatter**, organized into directory "bundles". No
SDK, database, or query language is required to produce or consume it — anything
that can read markdown can read OKF, and bundles live naturally in git for
versioning, review, and collaborative curation. Version 0.2 adds what an
**agent-maintained** corpus needs to stay trustable: where a concept came from
(`sources`), who wrote and who confirmed it (`generated`, `verified`), whether it
is still current (`status`, `stale_after`), and — for numbers — a sanctioned,
checkable way to compute them (`Attested Computation`).

This file is the operating guide. The exact normative rules live in
[reference/spec.md](reference/spec.md) — **read it before producing or editing a
bundle**, and load the ready-made [templates/](templates/) rather than writing
structure from memory. The upstream specification is
`GoogleCloudPlatform/open-knowledge-format` (`SPEC.md`).

## When to use this skill

- **Produce**: "Document this dataset / API / service as an OKF bundle", "capture
  our domain concepts as knowledge", "start a knowledge catalog for this repo".
- **Maintain**: add a concept doc, update a schema, refresh `index.md`, append to
  `log.md`, reorganize a bundle, record a verification, deprecate a concept.
- **Attest**: give a metric a sanctioned computation an agent can run but not rewrite.
- **Validate**: check a directory conforms to OKF v0.2 and surface trust/freshness gaps.
- **Migrate**: bring a v0.1 bundle (`timestamp`, `# Citations`) up to v0.2.
- **Consume**: read an existing OKF bundle and use it to answer questions, write
  queries, or guide a change — weighting what you read by its trust tier.

## The mental model (read this first)

A bundle is just a directory tree of `.md` files. Three ideas carry the format:

1. **Hybrid documents** — each concept is one `.md` file: queryable YAML
   frontmatter on top, free-form markdown prose below (schemas, examples, SQL).
2. **Untyped link graph** — concepts reference each other with ordinary markdown
   links. The *meaning* of a link (joins-with, depends-on, parent/child) lives in
   the surrounding prose, not the link. Consumers build a directed graph; broken
   links are tolerated (they may point at not-yet-written knowledge).
3. **Trust is derived, not declared** — frontmatter records objective facts (who
   generated, who verified, when, from which sources); consumers *derive* a trust
   tier (unverified → machine-confirmed → human-reviewed) and staleness from them.
   Nobody writes a score.

Two filenames are reserved: `index.md` (a directory listing for navigation) and
`log.md` (a chronological changelog). Everything else `.md` is a concept.

## The hard rules (must follow — full detail in reference/spec.md)

- Every non-reserved `.md` file MUST open with a parseable YAML frontmatter block
  delimited by `---`, and that block MUST contain a **non-empty `type`** field.
  `type` is a free string (e.g. `BigQuery Table`, `API Endpoint`, `Metric`,
  `Playbook`, `Reference`, `Attested Computation`) — not a fixed enum.
- `index.md` carries **no frontmatter** — with one exception: the bundle-root
  `index.md` MAY declare `okf_version: "0.2"`. `log.md` is a plain dated list.
- Every timestamp (`generated.at`, `verified[].at`, `stale_after`,
  `sources[].last_modified`, `usage_window`) is an **ISO 8601 datetime with an
  explicit UTC offset** (`2026-06-24T00:00:00Z`). Never a bare date.
- Every identity (`generated.by`, `verified[].by`) uses the **actor convention**:
  `<producer>/<version>` for agents and tools, `human:<id>` for people,
  `process:<id>` for automation. `human:` is reserved for actual humans.
- Provenance goes in **`sources`** frontmatter (each entry needs `resource`), and
  per-claim attribution is a footnote keyed to a `sources[].id`
  (`...claim.[^my-source]`). No body `# Citations` list (that is v0.1).
- Prefer **bundle-relative links** that start with `/` (e.g.
  `[customers](/tables/customers.md)`) — they survive file moves. Relative links
  (`./other.md`) are also valid.
- Never reject or drop unknown frontmatter keys, unknown `type` values, missing
  optional fields, broken links, or missing `index.md`. Preserve unknown keys on
  round-trip.

## Frontmatter you write (priority order)

`type` (required) → `title` → `description` (one sentence, used for previews and
index entries) → `resource` (a URI uniquely identifying the underlying asset;
omit for abstract concepts) → `tags` (YAML list) → then the v0.2 families:

| Family | Keys | When you write it |
|---|---|---|
| Trust | `generated: { by, at }` | **Always**, on every concept you create or meaningfully change. `by` is *you*: `claude-code/<your model id>`. `at` is now, UTC. |
| Trust | `verified: [{ by, at }]` | **Only** when someone or something actually confirmed the content against its sources/resource. A user telling you "yes, that's right" ⇒ `human:<their id>`. You re-checking a schema against the live resource ⇒ your own actor (machine-confirmed). Never invent a `human:` verifier. |
| Lifecycle | `status` | `draft` when you synthesized something you could not confirm; `deprecated` (keep the file) instead of deleting; omit or `stable` otherwise. |
| Lifecycle | `stale_after` | When the knowledge has a known review cycle or expiry (a policy's next review date, a quarterly schema snapshot). Absolute instant, not a TTL. |
| Provenance | `sources` (+ `usage_window`) | Whenever the content derives from anything: docs, a wiki page, a schema dump, another concept in the bundle, or a scope like `all queries in project X`. Give each an `id` you then cite with `[^id]`. Add `author` / `last_modified` / `usage_count` when you actually know them. |

Add any extra producer-specific keys freely.

## Workflows

### Produce a new bundle

1. **Decide the root.** Default to `knowledge/` (or `okf/`) at the repo root, or
   a path the user names. Ask only if ambiguous.
2. **Inventory the knowledge.** Identify the concepts worth capturing — tables,
   datasets, endpoints, services, metrics, joins, playbooks, glossary terms —
   and group them into subdirectories by kind (e.g. `tables/`, `datasets/`,
   `references/metrics/`, `references/joins/`, `computations/`). Mirror the
   project's real structure; don't invent taxonomy.
3. **Write concept docs** from `templates/concept.md`. One concept per file, with
   a precise one-sentence `description`, a `generated` stamp, and `sources` for
   anything you derived. Use conventional body headings where they fit:
   `# Schema`, `# Examples`, `# Computation`. Cross-link related concepts and
   describe the relationship in prose. Attach footnotes to sourced claims.
4. **Give metrics a computation** (see below) when the user has, or wants, a
   sanctioned definition an agent must not improvise around.
5. **Write `index.md`** at every directory level from `templates/index.md` —
   grouped link lists whose descriptions match each concept's `description`.
   Put `okf_version: "0.2"` frontmatter only on the root `index.md`.
6. **Start `log.md`** at the root from `templates/log.md` with an
   `**Initialization**` entry (use the real current date, ISO `YYYY-MM-DD`).
7. **Validate** (see below) and report the tree — including how many concepts
   are unverified / draft, so the user knows what still needs a human look.

### Add or update a concept

- Create/edit the concept file; keep `description` accurate; set `generated`
  (`by` = you, `at` = now) on any meaningful content change. Do **not** touch
  existing `verified` entries — a content change silently invalidates nothing, but
  it does mean the latest verification predates the change, which the consumer
  can see from the timestamps.
- If the user confirms the change, append a `verified` event with their
  `human:<id>` actor and the current time. If you re-checked it against the
  resource yourself, append one with your own actor.
- Deprecate rather than delete: `status: deprecated`, a `# Deprecated` note
  pointing at the replacement, keep the file so links resolve.
- Update the enclosing `index.md` entry to match.
- Prepend a dated entry to the nearest `log.md` (`**Creation**`, `**Update**`,
  `**Verified**`, or `**Deprecation**`).
- Re-validate.

### Give a metric an Attested Computation

When a number must be produced *the sanctioned way* (finance figures, SLAs,
anything a policy defines), split it out:

1. Create `computations/<name>.md` from `templates/attested-computation.md`:
   `type: Attested Computation`, a `runtime` (`bigquery`, `postgres`, `dbt`,
   `python`, …), the typed `parameters` an agent may fill, the computation as
   **one fenced block under `# Computation`** (or a `computation:` file path for
   long/shared code), an `executor` (`resource` = run instructions; `receipt` =
   the fields a run must return, e.g. `[job_id, executed_sql, result]`), and an
   `attester` (`resource` = deterministic, no-LLM code that checks a receipt).
2. Point the executor and attester at real files in the bundle (conventionally
   `references/skills/…` and `references/attesters/…`; the validator warns when
   they are missing). Write them if the user has nothing yet — an executor is
   plain run instructions; an attester canonicalizes what ran and compares it to
   the sanctioned computation bound with the claimed parameters.
3. Link from the `Metric` (or table, report) concept to the computation with a
   normal markdown link, and cite the policy it implements in `sources`.
4. Set `stale_after` to the policy's next review date if there is one.

An agent consuming the computation supplies parameter **values** only. Never
rewrite the sanctioned SQL/code to "help".

### Validate a bundle

Run the bundled checker (pure Python stdlib, no install needed). Try `python`,
then `py`, then `python3` — on Windows the bare `python` may be a Store stub:

```
python <skill_dir>/scripts/validate_okf.py <bundle_root> [--strict] [--quiet]
```

It reports **errors** for true conformance failures (missing/empty `type`,
unparseable or wrongly-placed frontmatter) and **warnings** for everything the
spec tolerates but you should fix: broken links, missing `index.md`, missing
`title`/`description`, v0.1 leftovers (`timestamp`, `# Citations`, an old
`okf_version`), malformed trust/lifecycle/provenance fields (bad timestamps,
non-convention actors, `generated` without `by`, `sources` without `resource`,
footnotes that match no source id), and Attested Computations missing
`runtime`, a computation, an executor, or an attester. **Info** lines flag
concepts past their `stale_after`, and the summary counts trust tiers and
statuses so you can tell the user what is still unverified. `--strict` fails on
warnings too. Broken links are warnings, never errors — that's intentional per
spec.

**If no Python is available**, validate by inspection instead: confirm each
non-reserved `.md` opens with a closed `---` frontmatter block containing a
non-empty `type`; that `index.md` carries no frontmatter (except a root
`index.md` with only `okf_version`); that timestamps carry an offset and actors
follow the convention; and flag broken links as advisories. The rules are in
[reference/spec.md](reference/spec.md) §11.

### Migrate a v0.1 bundle to v0.2

Signs of v0.1: a `timestamp` key, a body `# Citations` section, or
`okf_version: "0.1"`. Run:

```
python <skill_dir>/scripts/migrate_okf_v01_to_v02.py <bundle_root> --by <actor> [--dry-run]
```

`--by` is the actor doing the migration (you: `claude-code/<model id>`). It
rewrites `timestamp` → `generated: { by, at }` (keeping the original instant so
freshness is not faked), turns each `# Citations` entry into a `sources` entry,
converts positional `[1]` references into keyed `[^id]` footnotes, bumps
`okf_version` to `"0.2"`, and prepends a log entry. Everything else in the
frontmatter is preserved verbatim. Then **read the diff**: attach `[^id]`
footnotes where a source actually backs a claim, replace machine-made ids with
better ones if you like, and re-validate. Do not add `verified` entries during a
migration — nothing was re-confirmed.

### Consume an existing bundle

Start at the root `index.md`, descend through directory `index.md` files
(progressive disclosure), then read individual concepts. Treat frontmatter as the
queryable layer (filter by `type`/`tags`/`resource`) and the body as the detail.
Follow cross-links to build context; tolerate broken ones. Then weigh what you
read:

- Derive the **trust tier**: no `verified` ⇒ unverified; only non-`human:`
  verifiers ⇒ machine-confirmed; any `human:` verifier ⇒ human-reviewed. Prefer
  higher tiers when concepts disagree, and say which tier your answer rests on.
- Check **freshness**: `now >= stale_after` ⇒ stale — warn, and prefer a fresher
  source. `status: deprecated` ⇒ follow the pointer to the replacement.
  `status: draft` ⇒ treat as a hypothesis.
- Read **`sources`** (and follow footnotes) before repeating a claim; when a
  source is another concept, its own `sources` and `verified` carry the lineage.
- For an **Attested Computation**: load the contract, supply only parameter
  values, run it through the named executor, and hand the receipt to the
  attester. Refuse to present a value whose attestation failed or that you
  computed some other way. Receipts and verdicts are runtime artifacts — do not
  write them into the bundle.

## Notes

- Bundles are portable: a git repo (recommended), a tarball/zip, or a
  subdirectory of a larger repo are all valid distributions. Existing markdown
  tools (Obsidian, MkDocs, Notion) can render them as-is.
- This skill is provider-neutral, but when *you* generate the prose, stamp it
  `generated` with your own actor, cite `sources`, and leave `verified` for the
  people and processes that actually checked it — that is what keeps an
  agent-written corpus trustable.
