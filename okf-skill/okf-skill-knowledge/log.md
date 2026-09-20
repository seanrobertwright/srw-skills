# Directory Update Log

## 2026-09-20
* **Update**: Migrated the bundle from OKF v0.1 to v0.2 (8 concept documents; `timestamp` -> `generated`, `# Citations` -> `sources`) by `claude-code/okf-skill`.
* **Update**: Regenerated every concept to describe the v0.2 skill package (validator, templates, spec reference, ingest recipes); `generated` now records `claude-code/claude-fable-5-1`; `resource` and `sources` repointed at the okf-skill directory inside the srw-skills repository, where this version lives.
* **Creation**: Added the [migrate_okf_v01_to_v02.py](/components/migrate-okf-script.md) component concept.
* **Update**: Glossary extended with the v0.2 vocabulary (sources, generated, verified, trust tier, status, stale_after, Attested Computation, executor, attester, receipt, actor).

## 2026-06-24
* **Initialization**: Derived this bundle from the okf-skill repository via the okf-ingest skill (derived extraction, sidecar mode).
* **Creation**: Added architecture overview, four component concepts, two bundle concepts, and a glossary.
