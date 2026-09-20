# LOTO v0.6 Reviewed-State Regression Baseline

v0.6 adds qualified review and reviewed-state materialization on top of the v0.5 ingestion and v0.4 evaluation pipeline.

## End-to-end command

```bash
python skills/ontology-engineer/scripts/run_loto_review_regressions.py
```

The regression runner executes:

```text
v0.5 ingestion
    ↓
pre-review v0.4 evaluation
    ↓
v0.6 qualified review/materialization
    ↓
reviewed-projection v0.4 re-evaluation
    ↓
final review/conclusion gate
    ↓
structural validation
```

## Expected reviewed assessment states

After accepted/corrected facts are materialized and the reviewed projection is recomputed:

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

## Expected final conclusions

Only three assessments are approved into final conclusions:

```text
OA5-AUTH-TRAINING
  → compliant

OA5-ANNUAL-INSPECTION
  → noncompliant

OA5-VERIFY-ISOLATION
  → compliant
```

The following must not produce final conclusions:

```text
OA5-AFFECTED-TRAINING
  review = needs_more_evidence

OA5-STORED-ENERGY
  review = rejected
```

## Expected HumanReview distribution

```text
approved: 3
rejected: 1
needs_more_evidence: 1
```

## Entity review expectations

`TRN5-JANE-2026`
: materialized with `review_state: accept`.

`INSP5-2025-COATER-002`
: materialized with `review_state: correct` and reviewed `certification_complete: false`.

The immutable v0.5 candidate remains unchanged outside the reviewed projection.

## Assertion expectations

All assertions local to the reviewed projection must be:

```yaml
assertion_method: human_asserted
verification_state: verified
```

Reviewed semantic assertions must retain the originating extracted assertion/source IDs when applicable.

The reviewed projection must **not** import the raw v0.5 ingestion overlay.

## Input immutability

The runner snapshots bytes for:

- the generated v0.5 ingestion overlay;
- the pre-review evaluation report.

After reviewed-state materialization, those bytes must be identical.

The reviewed projection also records SHA-256 lineage hashes for its immutable inputs.

## Supersession

At least one `SupersessionRecord` must exist, recording fictional LOTO procedure Rev 4 as superseding external Rev 3.

## Structural validation

The reviewed projection must report:

```text
Errors: 0
Warnings: 0
```

Findings may remain because findings are modeled assurance/compliance observations and do not represent structural validation failure.

## Negative safety regression 1 — reviewer qualification

A fictional junior reviewer with only `loto_domain_reviewer` attempts to approve `OA5-ANNUAL-INSPECTION`.

Expected result:

```text
FAIL
qualification loto_compliance_reviewer not found
```

No finalization should be permitted.

## Negative safety regression 2 — completeness upgrade

The review tries to change:

```text
COL5-TRAINING-SEARCH
partial → complete
```

Expected result:

```text
FAIL
review cannot upgrade coverage
```

Review may downgrade evidence completeness but may not upgrade it.

## Negative safety regression 3 — stale pre-review candidate

Pre-review stored-energy result:

```text
complete evidence scope
sufficient
appears_not_satisfied
```

Synthetic review changes the controlled-procedure evidence collection:

```text
complete → partial
```

and then attempts to approve the old adverse candidate.

The reviewed projection must be recomputed first, producing:

```text
partial
undetermined
```

Expected result:

```text
FAIL FINALIZATION
```

This proves finalization uses **reviewed-state recomputation**, not a stale pre-review evaluation.

## Validation confidence note

The repository includes executable local regressions, but the repository's GitHub Actions runner has previously failed before executing workflow steps. Do not represent v0.6 as GitHub-CI-verified until the runner is functioning and the regression is executed there.
