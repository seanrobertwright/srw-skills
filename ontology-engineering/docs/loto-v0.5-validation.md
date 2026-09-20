# LOTO v0.5 Evidence-Ingestion Regression Baseline

v0.5 adds a deterministic bridge from a structured extraction manifest into ontology evidence and then into the v0.4 obligation evaluator.

## End-to-end command

```bash
python skills/ontology-engineer/scripts/run_loto_ingestion_regressions.py
```

The runner performs:

```text
ingestion-manifest-v0.5.yaml
        |
        v
ingest_evidence.py
        |
        v
generated ontology overlay
        |
        +--> evaluate_obligations.py
        |
        +--> validate_ontology.py
```

It then executes negative safety fixtures for collection-count mismatch and missing source locators.

## Expected ingestion coverage

```text
COL5-PROCEDURE-R4
  complete

COL5-TRAINING-SEARCH
  partial

COL5-INSPECTION-REGISTER
  complete
```

The training manifest deliberately requests `complete` coverage despite using `semantic_search`. The ingestion engine must emit a downgrade warning and compute the collection as `partial`.

Expected warning contains:

```text
semantic_search is non-exhaustive
```

## Extraction-safety assertions

The regression checks that:

- every generated assertion has `assertion_method: extracted`;
- every generated assertion has `verification_state: not_verified`;
- no `ComplianceConclusion` instance is generated;
- at least six `EvidenceFragment` objects are generated;
- every generated EvidenceFragment has an addressable source locator;
- actual document counts are recorded for every EvidenceCollection.

## Negative safety regression: declared count mismatch

The procedure collection normally declares and contains one source document. The negative fixture changes:

```yaml
received_item_count: 2
```

while only one source artifact is actually ingested.

Expected behavior:

```text
COL5-PROCEDURE-R4 != complete
```

and the warning must identify the mismatch between the declared count and the actual ingested document count.

This prevents a malformed or overconfident manifest from manufacturing evidence completeness.

## Negative safety regression: missing source locator

The second negative fixture removes every locator field from one EvidenceFragment:

```text
locator
page
section
row
cell_range
```

Expected behavior:

```text
ingestion exits non-zero
```

with an error containing:

```text
no addressable source locator
```

A normalized claim without a route back to its source is not accepted as an EvidenceFragment.

## Expected v0.5 computed assessments

```text
OA5-AUTH-TRAINING
  applicable | sufficient | appears_satisfied

OA5-AFFECTED-TRAINING
  applicable | partial | undetermined

OA5-ANNUAL-INSPECTION
  applicable | sufficient | appears_not_satisfied

OA5-STORED-ENERGY
  applicable | sufficient | appears_not_satisfied

OA5-VERIFY-ISOLATION
  applicable | sufficient | appears_satisfied
```

### Jane authorized training

The semantic-search collection is partial, but it contains a positive extracted training record with the required fields and authorized-role relationship. Positive evidence can therefore be sufficient for this scoped assessment even though the broader search is not exhaustive.

### Bob affected training

No Bob record is returned by a partial semantic search. The absence cannot support an adverse candidate:

```text
applicable | partial | undetermined
```

### Annual inspection

The authoritative register snapshot is complete for the bounded procedure/date scope. Its only record is older than 365 days. The evidence is therefore sufficient to support the candidate:

```text
appears_not_satisfied
```

This remains a candidate until human review.

### Stored mechanical energy

The entire controlled procedure revision is available. It lacks both a modeled procedure step controlling stored web tension and the normalized `stored_energy_control` section. Because the evidence scope is complete, those failures can support:

```text
appears_not_satisfied
```

### Verification of isolation

The controlled procedure contains a verify-isolation step and a normalized verification section, supporting:

```text
appears_satisfied
```

## Structural validation

The generated overlay must pass:

```bash
python skills/ontology-engineer/scripts/validate_ontology.py <generated-overlay>
```

with:

```text
Errors: 0
Warnings: 0
```

The inherited fictional LOTO model intentionally contains assessment findings, so the regression does not require `Findings: 0`.

## Current execution limitation

The repository's GitHub Actions runner has previously failed before executing workflow steps. The regression suite is therefore committed as an executable local test and this document records its expected results. Do not represent GitHub-hosted CI as passing until the runner actually executes the suite.
