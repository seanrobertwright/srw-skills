# LOTO v0.7 Governance Workflow Regression Baseline

## Command

```bash
python skills/ontology-engineer/scripts/run_loto_governance_regressions.py
```

## Pipeline exercised

```text
v0.5 ingestion
  -> v0.4 evaluation
  -> v0.6 reviewed-state materialization
  -> compose reviewed remediation evidence
  -> v0.7 governance
  -> structural validation
```

## Expected successful governance results

### Governed conclusions

Exactly two organization-level `GovernedConclusion` objects are expected:

1. `OA5-AUTH-TRAINING` → `compliant`
2. `OA5-ANNUAL-INSPECTION` → `noncompliant`

`OA5-VERIFY-ISOLATION` must **not** produce a governed conclusion because its qualified governance votes conflict and reconciliation resolves the case to `needs_more_evidence`.

### Contested case

Expected contested case:

```text
GOVCASE7-VERIFY-ISOLATION
```

The case remains deferred after reconciliation.

### Finding workflows

Expected lifecycle results:

```text
FIND-INSPECTION-OVERDUE -> closed
FIND-AFFECTED-EVIDENCE -> accepted
```

The overdue-inspection finding may close only because:

- it reaches `remediated` through valid state transitions;
- reviewed remediation evidence `EVID7-INSPECTION-2026` exists;
- the remediation owner is not a closure verifier;
- two distinct qualified closure reviewers approve;
- each closure vote carries an attestation.

## Immutability expectation

The v0.7 governance engine must not alter the v0.6 reviewed projection. It writes a new governance overlay importing the reviewed input.

## Structural validation

The successful governance overlay should pass:

```bash
python skills/ontology-engineer/scripts/validate_ontology.py <governed-overlay.yaml>
```

Expected structural result:

```text
Errors: 0
Warnings: 0
```

## Negative regression 1 — insufficient adverse quorum

Remove the Operations Manager vote from the annual-inspection noncompliance case.

Expected behavior:

- governance engine does not crash;
- annual-inspection case remains `pending_quorum`;
- no `GovernedConclusion` is created for the adverse conclusion.

## Negative regression 2 — missing attestation

Remove an attestation from a counted annual-inspection governance vote.

Expected behavior:

```text
ERROR: attestation is required
```

Governance returns non-zero.

## Negative regression 3 — remediation owner self-verifies closure

Change a closure vote so the Operations remediation owner also attempts closure verification.

Expected behavior:

```text
ERROR: remediation owner ... cannot verify closure
```

Governance returns non-zero.

## Negative regression 4 — unreviewed remediation evidence

Change the remediation evidence from:

```yaml
review_state: accepted
```

to:

```yaml
review_state: candidate
```

Expected behavior:

```text
ERROR: remediation evidence ... is not reviewed/accepted
```

The finding cannot close.

## Negative regression 5 — conflict without reconciliation

Keep qualified approve/reject votes for verification-of-isolation but remove the reconciliation record.

Expected behavior:

```text
ERROR: conflicting qualified votes require reconciliation
```

No governed conclusion may be generated.

## CI note

As with earlier slices, this file defines an executable local regression contract. Do not claim GitHub-hosted CI passed unless the repository's Actions runner actually executes the workflow steps successfully.
