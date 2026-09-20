---
type: <Concept kind, e.g. BigQuery Table | API Endpoint | Metric | Playbook | Reference>
title: <Human-readable display name>
description: <One sentence summary, used in index entries and search.>
resource: <URI uniquely identifying the underlying asset; delete if abstract>
tags:
- <tag>
- <tag>
status: stable                       # draft | stable | deprecated (absent = stable)
generated: { by: <actor, e.g. claude-code/<model> | human:<id> | process:<id>>, at: <ISO 8601 with offset, e.g. 2026-06-24T00:00:00Z> }
# verified: [{ by: human:<id>, at: <ISO 8601> }]   # ONLY when someone/something actually confirmed the content
# stale_after: <ISO 8601 instant after which this is stale>
sources:
- id: <short-stable-id>              # footnote key used in the body: [^short-stable-id]
  resource: <URL | /bundle/relative/path.md | scope descriptor>
  title: <Human-readable source label>
  # author: <actor>                  # optional credibility signals
  # last_modified: <ISO 8601>
  # usage_count: <integer over usage_window>
---

# Overview

<One short paragraph describing what this concept is and why it matters. Attach
a footnote to claims that come from a source.>[^short-stable-id]

# Schema

<Use for structured field/column descriptions. Delete if not applicable.>

- `field_name` (TYPE): description.
- `field_name` (TYPE): description.

# Examples

<Concrete usage. Code/SQL blocks encouraged. Delete if not applicable.>

```sql
-- example query
```

# Related

<Cross-link related concepts; describe the RELATIONSHIP in prose (the link type
is carried by these words, not the link itself). Prefer bundle-relative links.>

- [Other concept](/path/to/other.md) — how it relates (joins-with, depends-on, ...).

[^short-stable-id]: <Human-readable source label, matching sources[].title>
