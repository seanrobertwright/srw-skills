# Conversion Decision Framework

How to decide whether a source — or a *segment* of it — should be converted to
OKF **fully**, **partially (derived)**, or **not at all**. Evaluate per segment
(e.g. `docs/`, `src/`, `notes/`, `assets/`), then compose the recommendations.

## Step 1 — Score each segment on five dimensions

Rate each High / Medium / Low:

1. **Knowledge density** — how much of the content is durable, reusable *knowledge*
   (concepts, decisions, schemas, domain facts) vs. mechanism (raw code), data, or
   noise? Source code is usually **Low** as direct content but the knowledge
   *about* it can be **High**.
2. **Consumption value** — will humans and agents actually query this as knowledge
   (to answer questions, write code, onboard)? Or is it write-once/never-read?
3. **Convertibility** — how close is it already? Markdown + frontmatter is **High**;
   markdown without metadata is **Medium**; code/binary/proprietary is **Low**.
4. **Stability** — does the content change slowly (good to snapshot) or churn daily
   (a static snapshot rots fast)?
5. **Provenance/authority** — is this the source of truth, or a stale copy of
   something better maintained elsewhere? Does it carry an author and a
   modified date you can record as `sources[].author` / `last_modified`? A
   segment with no recoverable provenance converts to `status: draft` concepts
   at best.

## Step 2 — Map scores to a verdict

- **Full conversion** — Convertibility High **and** Knowledge density Medium+ **and**
  Consumption value Medium+. The content *is* knowledge expressed as documents;
  map it ~1:1 into OKF concepts.
  - Typical: existing/partial OKF bundle, Obsidian/Logseq/Notion export, a curated
    docs site, an ADR collection, a glossary/wiki.

- **Partial / derived conversion** — Knowledge density or Consumption value is
  High but Convertibility is Low (the knowledge is *latent* in code/config), or the
  segment is a mix. Don't convert the raw files; **derive** new concept docs that
  capture the knowledge and point `resource` back at the source.
  - Typical: a code repository → architecture overview, module/service catalog,
    public API & endpoint docs, data schemas, domain glossary, runbooks/playbooks.
    Convert `README`/`docs/`/ADRs fully; derive the rest; skip the source tree.

- **Not at all (or thin index only)** — Knowledge density Low **or** Stability Low
  **or** Provenance Low (stale/duplicate). Recommend skipping, or at most a shallow
  `index.md` that links out to where the content actually lives.
  - Typical: build output, vendored dependencies, lockfiles, generated API dumps,
    binaries/media, CI logs, anything secret, fast-churning scratch notes.

## Step 3 — Compose and recommend

Real sources are mixes. Produce a per-segment table, e.g.:

| Segment | Verdict | Why |
|---------|---------|-----|
| `docs/` | Full | Curated markdown, high consumption value |
| `src/` | Derived | Knowledge is latent; extract architecture + API docs |
| `adr/` | Full | Decisions are durable knowledge |
| `dist/`, `node_modules/` | None | Generated / vendored |
| `.env`, `secrets/` | None (exclude) | Sensitive; never ingest |

Pick a **recommended overall plan** (usually "full for docs, derived for code,
skip the rest") to offer first in the AskUserQuestion step.

## Default recommendations by source type

- **Existing/partial OKF bundle** → Full (normalize to compliance: add missing
  `type`, fix `index.md`/`log.md`, repair links). A v0.1 bundle (`timestamp`,
  `# Citations`, `okf_version: "0.1"`) goes through the `okf` skill's
  `migrate_okf_v01_to_v02.py` first. Often the cheapest, highest-value ingest.
- **Second brain** (Obsidian/Logseq/Notion/plain notes) → Full, **Sidecar** by
  default (convert a copy; offer in-place only if they want to OKF-ify the vault
  itself).
- **Documentation site** (MkDocs/Docusaurus/Jekyll) → Full; map the nav to
  `index.md` hierarchy.
- **Code repository** → Derived (sidecar bundle), converting `README`/`docs`/ADRs
  fully and skipping the source tree, build output, and deps.
- **Single large document** → Partial: split into concept docs along its headings.

## Hard exclusions (never ingest, regardless of verdict)

Secrets/credentials/keys, large binaries and media blobs, build artifacts and
generated code, vendored dependencies, VCS internals (`.git/`), and anything the
user flags as private. If the scan surfaces these, exclude them and say so
explicitly in the summary.

## When to recommend "not at all" for the whole source

If every segment scores Low on knowledge density or consumption value — e.g. a
pure data dump, a binary asset library, or a repo that's all generated code — say
so plainly and recommend against conversion rather than producing a hollow bundle.
A good "no" is more valuable than a bundle nobody will read.
