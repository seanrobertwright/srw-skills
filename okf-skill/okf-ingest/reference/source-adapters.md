# Source Adapters — detection & conversion recipes

How to recognize each source type and convert it into a conformant OKF bundle.
The inventory script (`scripts/analyze_source.py`) reports most of the detection
signals below; confirm by reading the named files.

For every adapter: emit concepts from the `okf` skill's `templates/concept.md`,
set each concept's `resource` to its origin (path/URL) for provenance, generate
`index.md` per directory + a root `log.md`, put `okf_version: "0.1"` only on the
root `index.md`, and validate with the `okf` validator when done.

---

## Existing / partial OKF bundle

**Signals:** `.md` files with YAML frontmatter; an `index.md`/`log.md`; maybe
`okf_version`. **Verdict:** usually Full (normalize).

**Recipe — normalize to compliance:**
1. For every non-reserved `.md` missing frontmatter or a non-empty `type`, infer
   and add it (don't discard existing keys).
2. Ensure `index.md` and `log.md` carry no frontmatter (except root `index.md`
   may have `okf_version`); generate any missing `index.md`.
3. Repair links toward bundle-relative (`/...`) form; leave genuinely-broken ones
   but list them.
4. Validate; report what changed.

---

## Second brain — Obsidian

**Signals:** an `.obsidian/` directory; `[[wikilinks]]`; `![[embeds]]`; optional
YAML frontmatter; `#tags` inline. **Verdict:** Full, Sidecar by default.

**Recipe:**
1. Each note → one concept doc. Derive `type` from the note's folder, an existing
   `type`/`category` field, or content (`Note`, `Person`, `Project`, `MOC`, …).
2. Map existing frontmatter keys (`aliases`→keep, `tags`→`tags`, `created`/
   `updated`→`timestamp`). Derive `title` from H1 or filename; `description` from
   the first sentence.
3. Rewrite `[[Note Name]]` → `[Note Name](/path/to/note.md)` resolving by note
   name (Obsidian resolves by basename); rewrite `![[x]]` embeds to links.
   Unresolved wikilinks become broken links (allowed) — record them.
4. A "Map of Content" note maps naturally to an `index.md`.

## Second brain — Logseq

**Signals:** `journals/` + `pages/` dirs; block bullets; `[[links]]` and
`#tags`; `property:: value` lines. **Verdict:** Full, Sidecar.

**Recipe:** pages → concepts; convert `property:: value` block properties into
frontmatter (`type`, `tags`, etc.); flatten outliner bullets into markdown lists;
rewrite `[[links]]` as above; journals are usually Low value → skip or a single
chronological concept.

## Second brain — Notion export

**Signals:** `.md` files with trailing hex IDs in names; per-page subfolders;
`.csv` for databases. **Verdict:** Full, Sidecar.

**Recipe:** strip the hex hash from file/dir names (keep a slug); each page →
concept; each database `.csv` row → a concept (or one concept summarizing the DB
with a `# Schema`); map Notion properties to frontmatter; rewrite intra-export
links to bundle-relative.

---

## Documentation site (MkDocs / Docusaurus / Jekyll / Sphinx)

**Signals:** `mkdocs.yml`, `docusaurus.config.js`, `_config.yml`+`Gemfile`,
`conf.py`+`.rst`. **Verdict:** Full.

**Recipe:**
1. Use the site's nav/sidebar config as the bundle hierarchy → directory
   `index.md` files.
2. Each content page → concept; map front-matter (title, description, tags).
   Convert `.rst` to markdown prose if Sphinx.
3. Keep `# Schema`/`# Examples`/`# Citations` where the page already has those
   shapes (API refs, tutorials).

---

## Code repository

**Signals:** `.git/`, `package.json`/`pyproject.toml`/`go.mod`/`Cargo.toml`/
`pom.xml`, a `src/` tree, source extensions dominate. **Verdict:** Derived
(sidecar bundle); convert docs fully; skip source/build/deps.

**Recipe — derive a knowledge bundle (do NOT turn source files into concepts):**
1. **Convert fully:** `README*`, `docs/`, `ADR`/`adr/` decision records,
   `CONTRIBUTING`, design docs.
2. **Derive concepts** by reading the code (don't paste it):
   - `Architecture Overview` — components, data flow, key boundaries.
   - `Module/Service Catalog` — one concept per significant package/service, with
     responsibility, entry points, and `resource` → its path.
   - `API / Endpoint` docs — from routers/OpenAPI/handler signatures.
   - `Data Schema` docs — from models/migrations/DDL, using `# Schema`.
   - `Domain Glossary` — recurring domain terms.
   - `Runbooks/Playbooks` — from ops scripts, CI, deployment configs.
3. **Skip / exclude:** the source tree itself, `dist/`/`build/`/`target/`,
   `node_modules/`/vendor dirs, lockfiles, `.git/`, secrets.
4. Cross-link derived concepts (module → its schema → its endpoints) and describe
   the relationship in prose. Place the bundle in a sidecar dir (e.g.
   `knowledge/`) so it lives alongside, not inside, the code.

---

## Generic markdown/docs folder (no tooling signals)

**Signals:** many `.md`/`.txt`, no config, no frontmatter. **Verdict:** Full or
Partial depending on knowledge density.

**Recipe:** each doc → concept with inferred frontmatter; group into
subdirectories by topic; synthesize `index.md` per group from the docs'
descriptions.

## Single large document

**Signals:** one big `.md`/`.txt`/exported doc. **Verdict:** Partial (split).

**Recipe:** split along top-level headings into one concept per section; the
document's intro/TOC becomes the root `index.md`; cross-link sequential sections.

---

## Frontmatter inference cheatsheet (all adapters)

- `type` — required, free string. Prefer a concrete noun: `Note`, `Architecture
  Overview`, `Module`, `API Endpoint`, `Data Schema`, `Runbook`, `Glossary Term`,
  `Decision Record`, `Reference`.
- `title` — H1 → existing title field → humanized filename.
- `description` — first declarative sentence, trimmed to one line.
- `tags` — carry over existing tags / inline `#tags`; add a couple of obvious ones.
- `timestamp` — existing modified date, else file mtime, else today (ISO 8601).
- `resource` — the origin path or URL (provenance). Omit only for truly abstract
  synthesized concepts.
- Always preserve unknown source keys rather than dropping them.
