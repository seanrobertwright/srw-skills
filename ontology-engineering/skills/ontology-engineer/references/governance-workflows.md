# Governance Workflows

Use this reference when reviewed ontology state must pass an organizational assurance process before it is treated as enterprise-authoritative.

## Layer boundary

v0.7 deliberately separates qualified review from organizational governance:

```text
source / evidence
  -> extracted candidate
  -> deterministic assessment
  -> qualified reviewed state (v0.6)
  -> reviewer-level ComplianceConclusion
  -> governance case (v0.7)
  -> quorum / independence / attestation / reconciliation
  -> GovernedConclusion
```

A `ComplianceConclusion` is a qualified reviewer-level conclusion. A `GovernedConclusion` means the organization-specific governance policy has also been satisfied.

## Core invariants

1. **Qualification is necessary but may not be sufficient.** High-risk decisions can require multiple independently qualified reviewers.
2. **Quorum is policy-driven.** Do not infer quorum from how many people happen to be available.
3. **Segregation of duties is explicit.** A remediation owner should not verify their own closure when policy requires independence.
4. **Attestation is explicit.** Votes and closure decisions must carry the configured attestation fields; a bare name is not an attestation.
5. **Conflicting qualified votes are preserved.** Do not silently majority-vote a conflict unless policy explicitly allows it.
6. **Governance never rewrites reviewed history.** It creates an append-only overlay.
7. **Closure evidence must already be reviewed.** Governance cannot invent or self-certify remediation evidence.

## GovernanceCase

A governance case references one reviewer-level `ComplianceConclusion` and records the organizational decision process.

Typical states:

- `pending`
- `pending_quorum`
- `contested`
- `deferred`
- `rejected`
- `approved`

## GovernanceVote

A vote should record:

- reviewer ID and organizational role;
- vote: `approve`, `reject`, or `abstain`;
- rationale;
- governance date;
- an attached `GovernanceAttestation`.

The reviewer must hold the qualification required by the governance policy on the governance date.

## Quorum and role composition

Quorum is more than a number. Policies may also require role composition.

Example:

```yaml
noncompliant:
  quorum: 2
  approval_mode: unanimous
  required_roles: [ehs_manager, operations_manager]
  require_independent_from_source_review: true
```

This prevents two reviewers from the same function from satisfying a policy intended to require cross-functional concurrence.

## Independence from source review

For a high-impact conclusion, policy may require at least one approving governance reviewer to be different from the v0.6 reviewer who created the reviewer-level conclusion.

This is a minimum independence control, not a full conflict-of-interest system.

## Attestation

v0.7 requires an explicit attestation object when configured:

```yaml
attestation:
  method: typed_acknowledgement
  signed_at: '2026-08-25T15:25:00-04:00'
  statement: I attest that I independently reviewed the governed conclusion and supporting reviewed state.
```

The demonstration validates presence and timestamp shape. Production deployments should bind attestations to authenticated identities and tamper-evident records rather than treating typed text as a cryptographic signature.

## Conflict and reconciliation

If qualified reviewers disagree, preserve the disagreement.

A policy may require a `GovernanceReconciliation` performed by a separately qualified reconciler. Supported demonstration dispositions are:

- `uphold_approval`
- `uphold_rejection`
- `needs_more_evidence`

`needs_more_evidence` leaves the case deferred and produces no `GovernedConclusion`.

## FindingWorkflow

Findings use an append-only governance lifecycle rather than overwriting the source finding:

```text
open
  -> accepted
  -> remediation_in_progress
  -> remediated
  -> closed
```

The source `Finding` remains historically intact. `FindingWorkflow` records the governed lifecycle state.

## Remediation ownership

A remediation owner must hold the configured ownership qualification. Ownership does not authorize closure verification.

When policy requires segregation of duties:

```text
remediation owner != closure verifier
```

## Remediation evidence

A `remediated` action must reference reviewed evidence when policy requires it. Governance should verify that each evidence object:

- exists in the composed reviewed ontology;
- is an `Evidence` object;
- has `review_state: accepted`;
- has source provenance such as locator and URI.

Do not place raw or unreviewed evidence directly into a governance manifest to obtain closure.

## Finding closure

Closure can require its own quorum and independent reviewers. High-severity findings can therefore require more governance than medium-severity findings.

Example:

```yaml
high:
  closure_quorum: 2
  require_owner_verifier_separation: true
  require_distinct_closure_reviewers: true
  require_remediation_evidence: true
```

## GovernedConclusion

A `GovernedConclusion` is generated only when:

- the reviewer-level `ComplianceConclusion` exists;
- all counted voters are qualified;
- attestations are present;
- quorum is satisfied;
- required role composition is satisfied;
- required independence from the source reviewer is satisfied;
- no unresolved conflicting vote blocks the case.

It references the source assessment/conclusion rather than replacing it.

## LLM boundary

The LLM may help prepare a governance manifest, summarize evidence, explain policy, and identify missing governance requirements.

The LLM must not:

- invent reviewer identity, authority, qualifications, votes, or attestations;
- manufacture quorum;
- suppress or resolve conflicting votes silently;
- mark remediation evidence reviewed when it has not passed the review layer;
- close a finding merely because a remediation description sounds plausible;
- treat a reviewer-level conclusion as governed when policy requires additional approval.

## CLI

```bash
python scripts/apply_governance.py \
  --reviewed reviewed-root.yaml \
  --governance-manifest governance-manifest.yaml \
  --governance-policy governance-policy.yaml \
  --output governed-overlay.yaml \
  --report governance-report.json
```

Run the LOTO vertical-slice regression with:

```bash
python scripts/run_loto_governance_regressions.py
```
