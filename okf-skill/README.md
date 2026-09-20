# okf-skill

![OKF: Open Knowledge Format — LLM-wiki standard & agent skill tool](assets/okf-overview.jpeg)

Two [Claude Code](https://docs.claude.com/en/docs/claude-code) **skills** for working
with the [Open Knowledge Format (OKF) v0.2](https://github.com/GoogleCloudPlatform/open-knowledge-format)
— a universal, vendor-neutral format for representing knowledge as plain markdown
files with YAML frontmatter, organized into directory "bundles", with first-class
provenance, trust, lifecycle, and attestation.

- **`okf`** — produce, maintain, attest, validate, migrate, and consume OKF
  bundles: turn what a project knows (datasets, schemas, APIs, architecture,
  domain concepts, metrics, playbooks) into a durable, git-versioned knowledge
  layer that humans and agents can read — and can tell how much to trust.
- **`okf-ingest`** — bring *existing* material into OKF compliance: point it at a
  repo, docs set, second brain (Obsidian/Logseq/Notion), or a v0.1 bundle and it
  analyzes the source, recommends whether to convert fully / partially / not at
  all, asks how you want to proceed, then implements your choice non-destructively
  with provenance recorded on every concept.

No SDK, database, or query language required.

## What's in here

```
okf/                       # SKILL 1 — the format authority
├── SKILL.md               # trigger + operating guide (mental model, rules, workflows)
├── reference/spec.md      # condensed normative OKF v0.2 spec, incl. changes from v0.1
├── templates/             # concept.md / attested-computation.md / index.md / log.md
└── scripts/
    ├── validate_okf.py            # stdlib OKF v0.2 conformance checker + trust summary
    └── migrate_okf_v01_to_v02.py  # stdlib v0.1 -> v0.2 rewriter

okf-ingest/                # SKILL 2 — convert existing sources into OKF
├── SKILL.md               # analyze → summarize → recommend → ask → implement
├── reference/decision-framework.md  # the full / partial / none rubric
├── reference/source-adapters.md     # detection + conversion recipes per source type
└── scripts/analyze_source.py        # stdlib source inventory / type detector

example-bundle/            # a tiny, conformant v0.2 demo bundle (e-commerce shop) with one attested computation
osha-standards/            # a larger real-world bundle: a catalog of all OSHA 29 CFR standards Parts
okf-skill-knowledge/       # a derived bundle: okf-ingest run on THIS package (knowledge about itself)
```

## Install

Copy whichever skill directories you want into your Claude Code skills folder:

- **Personal (all projects):** `~/.claude/skills/<skill>/`
  - Windows: `C:\Users\<you>\.claude\skills\<skill>\`
- **Project-local (this repo only):** `<repo>/.claude/skills/<skill>/`

```bash
# personal install of both skills
git clone https://github.com/seanrobertwright/srw-skills
cp -r srw-skills/okf-skill/okf         ~/.claude/skills/okf
cp -r srw-skills/okf-skill/okf-ingest  ~/.claude/skills/okf-ingest
```

`okf-ingest` defers to `okf` for the spec, templates, migrator, and validator,
so install both for the full ingest experience. Then run `/reload-skills` (or
restart). The skills trigger on phrases like "OKF", "knowledge bundle",
"attested computation", or "convert this to OKF".

## Usage

In any project, ask Claude Code things like:

- *"Use the okf skill to start a knowledge bundle for this repo."*
- *"Document this dataset as OKF."*
- *"Add an OKF concept doc for the orders table and refresh the index."*
- *"Give the revenue metric an attested computation."*
- *"Validate this OKF bundle"* — and see what is still unverified or stale.
- *"Migrate this v0.1 bundle to v0.2."*
- *"Use the okf-ingest skill on this: `<path or URL>`"* — analyze an existing
  repo / docs / vault and convert it to OKF on your terms.

## The okf-ingest skill

`okf-ingest` brings *existing* material into OKF compliance. Point it at a local
path **or a URL** (it shallow-clones repos, fetches pages, or expands archives
into a scratch area first):

```
Use the okf-ingest skill on this: <path or URL>
```

It runs a fixed five-step flow — **step 4 is mandatory**, so nothing is converted
until you choose:

1. **Analyze** — `analyze_source.py` inventories the source (file/extension mix,
   markdown frontmatter & `[[wikilink]]` stats, source-type signals, a declared
   `okf_version` and any v0.1 leftovers, likely excludes), supplemented by
   reading high-signal files.
2. **Summarize** — source type, volume, what's knowledge-bearing vs. noise,
   reusable metadata (authors and dates become provenance), and what to exclude.
3. **Recommend** — a **per-segment** verdict, not one global call:
   - **Full** — already knowledge-as-markdown (existing bundle, Obsidian/Logseq/
     Notion, a docs site) → map ~1:1. A v0.1 bundle goes through the migrator.
   - **Partial / derived** — a code repo → *extract* knowledge (architecture,
     module catalog, API & schema docs, glossary, pinned metric queries as
     attested computations) into a sidecar bundle; don't convert source files.
   - **None** — generated output, vendored deps, binaries, secrets → skip.
4. **Query** — it asks you to choose **scope**, **mode** (sidecar vs. in-place),
   **depth**, and output path, with the recommended option first.
5. **Implement** — converts only what you selected, **non-destructively by
   default**, stamps every concept with `generated` and a `sources` entry for
   its origin, rewrites links to bundle-relative form, generates
   `index.md`/`log.md`, then validates with `okf`'s checker and reports a
   conversion log and trust summary.

Example recommendation table for a typical code repo:

| Segment | Verdict | Why |
|---------|---------|-----|
| `docs/`, `README` | Full | Curated markdown, high consumption value |
| `src/` | Derived | Knowledge is latent — extract architecture + API docs |
| `adr/` | Full | Decisions are durable knowledge |
| `dist/`, `node_modules/` | None | Generated / vendored |
| `.env`, `secrets/` | None (exclude) | Sensitive — never ingested |

The verdict rubric lives in
[`okf-ingest/reference/decision-framework.md`](okf-ingest/reference/decision-framework.md)
and the per-source recipes in
[`okf-ingest/reference/source-adapters.md`](okf-ingest/reference/source-adapters.md).
`okf-ingest` delegates to the `okf` skill for the spec, templates, and validation,
so install both.

## Validate a bundle

```bash
python okf/scripts/validate_okf.py <bundle_root>   # or: py / python3
```

Reports **errors** for real conformance failures (missing/empty `type`,
misplaced frontmatter) and **warnings** for advisories: broken links, missing
`index.md`, v0.1 leftovers, malformed trust/lifecycle/provenance fields,
footnotes that match no source, and incomplete attested computations. It prints
a trust-tier and status summary and flags concepts past their `stale_after`. Add
`--strict` to fail on warnings too. Broken links are warnings, never errors —
that is intentional per the spec.

## Migrate a v0.1 bundle

```bash
python okf/scripts/migrate_okf_v01_to_v02.py <bundle_root> --by <actor> --dry-run
python okf/scripts/migrate_okf_v01_to_v02.py <bundle_root> --by <actor>
```

`timestamp` becomes `generated: { by, at }` (keeping the original instant), each
`# Citations` entry becomes a `sources` entry, positional `[1]` references become
keyed `[^id]` footnotes, `okf_version` is bumped, and a log entry is prepended.
Every other frontmatter key is preserved verbatim. `<actor>` follows the OKF
convention: `claude-code/<model>`, `human:<id>`, or `process:<id>`.

## The format in one breath

- Each concept is one `.md` file: queryable YAML frontmatter (`type` required) +
  free-form markdown body (`# Schema`, `# Examples`, `# Computation`).
- Frontmatter carries provenance (`sources`, cited in the body with `[^id]`
  footnotes), trust (`generated`, `verified` — from which a consumer derives
  unverified / machine-confirmed / human-reviewed), and lifecycle (`status`,
  `stale_after`). Identities use `<producer>/<version>`, `human:<id>`, or
  `process:<id>`; timestamps are ISO 8601 with an offset.
- A number that must be produced the sanctioned way lives in an `Attested
  Computation` concept: `runtime`, `parameters`, the computation, an `executor`
  that returns a receipt, and an `attester` that checks it.
- Concepts link to each other with ordinary markdown links; the relationship's
  *meaning* lives in the surrounding prose, not the link. Broken links are OK.
- `index.md` (navigation) and `log.md` (changelog) are reserved filenames;
  `index.md` carries no frontmatter except a bundle-root `okf_version`.

See [`okf/reference/spec.md`](okf/reference/spec.md) for the full condensed spec.

## Credit

OKF is a specification from Google Cloud, now maintained in
[open-knowledge-format](https://github.com/GoogleCloudPlatform/open-knowledge-format)
(it began in the [knowledge-catalog](https://github.com/GoogleCloudPlatform/knowledge-catalog)
repository). This directory only packages Claude Code skills around that format;
it is not affiliated with or endorsed by Google.
