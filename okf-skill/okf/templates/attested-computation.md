---
type: Attested Computation
title: <What the computation produces, e.g. Revenue for fiscal year>
description: <One sentence: the sanctioned way to compute X, per which policy/definition.>
tags:
- <tag>
status: stable                       # draft | stable | deprecated
runtime: <bigquery | postgres | dbt | python | Looker | ...>   # REQUIRED for this type
parameters:                          # the ONLY holes an agent may fill
- { name: <name>, type: <integer | string | date | ...>, required: true }
# computation: /references/computations/<file>.sql   # use INSTEAD of the body fence for long/shared code
executor:
  resource: /references/skills/<run-instructions>.md   # how to run it (skill, script, container)
  receipt: [<field>, <field>, <field>]                 # e.g. [job_id, executed_sql, result]
attester:
  resource: /references/attesters/<check>.py           # deterministic, no-LLM verdict over a receipt
generated: { by: <actor>, at: <ISO 8601 with offset> }
# verified: [{ by: human:<id>, at: <ISO 8601> }]
# stale_after: <ISO 8601 instant; e.g. the next policy review date>
sources:
- id: <policy-id>
  resource: <URL | /bundle/relative/path.md>
  title: <Policy or definition this computation implements>
---

# Computation

```sql
-- exactly one fenced block here (omit this section if `computation:` names a file)
SELECT ...
WHERE fiscal_year = @<name>
```

<One paragraph on what the computation implements and which rules it follows.>[^<policy-id>]

# What the attester checks

<Provenance: what ran equals the sanctioned computation bound with the declared
parameters. Fidelity: the displayed value matches the receipt's authoritative
result. A failing verdict MUST NOT be displayed.>

[^<policy-id>]: <Policy or definition title>
