# LOTO Vertical Slice v0.7 — Governance Workflows

## Goal

Add an organizational governance layer above v0.6 qualified review so enterprise policy can require quorum, cross-functional independence, attestations, conflict reconciliation, and governed finding closure.

## Architectural boundary

```text
v0.5 Evidence ingestion
        ↓
v0.4 Deterministic evaluation
        ↓
v0.6 Qualified reviewed projection
        ↓
ComplianceConclusion (reviewer-level)
        ↓
v0.7 Governance policy
        ↓
GovernedConclusion (organization-level)
```

v0.7 does not mutate v0.6 reviewer-level conclusions. It creates an append-only governance overlay importing the reviewed state.

## Why a second approval layer exists

A technically qualified EH&S reviewer may be authorized to reach a scoped compliance conclusion, while enterprise policy may still require:

- Operations concurrence;
- an independent reviewer;
- two-person quorum for adverse conclusions;
- explicit reviewer attestations;
- documented resolution of conflicting reviews;
- remediation ownership and closure verification by different people.

This is organizational governance, not ontology inference.

## v0.7 concepts

- `GovernanceCase`
- `GovernanceVote`
- `GovernanceAttestation`
- `GovernedConclusion`
- `GovernanceReconciliation`
- `FindingWorkflow`
- `RemediationAction`
- `FindingClosureDecision`

## Conclusion governance

The fictional policy treats conclusion states differently.

### Compliant

A compliant reviewer-level conclusion requires one qualified governance approval in the demonstration.

### Noncompliant

A noncompliant reviewer-level conclusion requires:

- quorum of 2;
- unanimous counted approvals;
- EH&S Manager participation;
- Operations Manager participation;
- at least one approver independent of the source v0.6 reviewer;
- an attestation for every counted vote.

This makes the annual-inspection adverse conclusion a cross-functional organizational decision rather than the unilateral output of the EH&S reviewer.

## Contested case

The verification-of-isolation case deliberately produces:

```text
EH&S Manager: approve
Independent Auditor: reject
```

The disagreement is not silently collapsed into a majority result. A separately qualified governance reconciler records:

```text
needs_more_evidence
```

The governance case remains deferred and no `GovernedConclusion` is generated.

## Finding lifecycle

v0.7 governs findings through a separate workflow:

```text
source Finding.status = open       ← preserved
        ↓
FindingWorkflow
        ↓
accepted
        ↓
remediation_in_progress
        ↓
remediated
        ↓
closure quorum
        ↓
closed
```

The original finding remains unchanged for historical traceability.

## Remediation evidence

The overdue-inspection finding uses a separately reviewed fictional 2026 inspection record. The governance engine requires evidence to already be reviewed/accepted and source-addressable.

Governance cannot create its own remediation proof.

## Segregation of duties

For the high-severity inspection finding:

- Operations owns remediation;
- the Operations remediation owner cannot vote to verify closure;
- closure requires two distinct qualified reviewers;
- EH&S and an independent auditor provide the closure votes.

## Attestation

Each governance vote/reconciliation/closure decision carries an explicit attestation record. The demonstration checks required fields and ISO timestamp format.

The demonstration is **not** a digital-signature implementation. A production system should bind attestations to authenticated identity and tamper-evident records.

## Lineage

The governance overlay records SHA-256 fingerprints for:

- composed reviewed input;
- governance manifest;
- governance policy.

The v0.6 reviewed input itself already preserves hashes back to ingestion, evaluation, review manifest, and review policy. This creates a traceable chain across layers.

## Fictional expected governance results

| Case | Reviewer-level state | Governance result |
|---|---|---|
| Jane authorized training | compliant | governed compliant |
| Annual periodic inspection | noncompliant | governed noncompliant after EH&S + Operations quorum |
| Verification of isolation | compliant | contested → needs more evidence → no governed conclusion |

Finding workflow expectations:

| Finding | Governance result |
|---|---|
| Periodic inspection overdue | remediated with reviewed evidence → closed after two independent closure votes |
| Affected employee evidence gap | accepted; remains unresolved |

## Safety regressions

v0.7 intentionally tests:

1. high-impact adverse conclusion without quorum;
2. missing vote attestation;
3. remediation owner attempting to verify their own closure;
4. unreviewed remediation evidence;
5. conflicting governance votes without reconciliation.

## Deferred

Later governance slices can add:

- authenticated identities and cryptographic/durable attestations;
- organization directory integration;
- delegated authority chains;
- explicit conflict-of-interest declarations;
- voting deadlines and escalation paths;
- policy exceptions and exception approvals;
- reconciliation across multiple prior governance runs;
- enterprise dashboards and workflow notifications.
