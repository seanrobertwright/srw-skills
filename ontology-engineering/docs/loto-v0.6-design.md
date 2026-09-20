# LOTO Vertical Slice v0.6 — Reviewed-State Materialization

## Goal

Turn extracted candidates and computed obligation assessments into a **qualified, auditable reviewed state** without overwriting the immutable extraction or evaluation layers.

v0.6 closes the gap between:

```text
machine-generated candidate
```

and:

```text
reviewed internal fact / final reviewed conclusion
```

## Architectural flow

```text
Source documents / exports
        ↓
Extraction manifest
        ↓
Immutable v0.5 ingestion overlay
        ↓
Immutable pre-review evaluation report
        ↓
Review manifest + review policy
        ↓
Accepted / rejected / corrected facts
        ↓
Provisional reviewed projection
        ↓
RE-EVALUATE reviewed projection
        ↓
Qualified assessment review
        ↓
Reviewed projection + HumanReview + ComplianceConclusion
```

## Why a reviewed projection instead of importing the ingestion overlay

The raw ingestion overlay contains extracted, unverified candidate assertions.

If the reviewed model simply imported that overlay, rejected assertions would still exist in the graph and could still influence evaluation.

Therefore the v0.6 reviewed projection:

1. imports only the stable base ontology referenced by the ingestion overlay;
2. copies accepted evidence infrastructure;
3. copies accepted/corrected candidate entities;
4. materializes accepted/corrected semantic assertions as new human-asserted/verified assertions;
5. excludes rejected semantic candidates;
6. records review decisions separately.

The extraction overlay remains immutable historical evidence.

## Review authority model

v0.6 introduces:

- `Reviewer`
- `ReviewerQualification`
- `ReviewRun`
- `ReviewDecision`
- `SupersessionRecord`

The review policy maps review scopes to required qualifications.

For the fictional LOTO slice:

```text
Evidence collection review
  → evidence_scope_reviewer

Extracted entity/assertion review
  → loto_domain_reviewer

Obligation assessment approval
  → loto_compliance_reviewer

Revision/supersession review
  → document_control_reviewer
```

Qualification status and validity dates are checked at materialization time.

## Decision semantics

### Collection decisions

`accept`
: retain the ingestion-computed coverage state.

`reject`
: exclude the collection from the reviewed projection.

`downgrade`
: lower coverage, for example `complete → partial`.

Coverage upgrades are forbidden.

### Entity decisions

`accept`
: copy the candidate into the reviewed projection.

`reject`
: omit the candidate from the reviewed projection.

`correct`
: copy the entity with reviewer-approved property corrections while retaining the source-candidate ID and review lineage.

### Assertion decisions

`accept`
: create a new human-asserted/verified assertion derived from the extracted assertion.

`reject`
: create the review-decision record but no promoted semantic assertion.

`correct`
: create a new reviewed assertion with corrected subject/predicate/object while retaining the source assertion ID.

### Assessment decisions

`approve`
: may create a final `ComplianceConclusion`, but only after reviewed-state re-evaluation and gate checks.

`reject`
: records a rejected `HumanReview`; no final conclusion.

`needs_more_evidence`
: records the review state; no final conclusion.

## Re-evaluation is mandatory

The most important v0.6 design rule is:

> A pre-review evaluation result cannot be finalized after review changes until the reviewed projection has been recomputed.

Example:

```text
Pre-review stored-energy assessment
  collection coverage = complete
  evidence = sufficient
  candidate = appears_not_satisfied

Reviewer changes procedure evidence scope
  complete → partial

Reviewed recomputation
  evidence = partial
  candidate = undetermined

Old adverse candidate
  cannot be approved
```

This prevents a stale evaluation from surviving a material review change.

## Final conclusion mapping

The fictional LOTO review policy allows:

```text
appears_satisfied
+ applicable
+ sufficient
+ qualified approval
→ compliant

appears_not_satisfied
+ applicable
+ sufficient
+ qualified approval
→ noncompliant

not_applicable
+ not_applicable
+ not_required
+ qualified approval
→ not_applicable

undetermined
→ no approved final conclusion
```

The policy is versioned and separate from the materializer code.

## Fictional v0.6 demonstration

### Reviewers

The main fixture uses one fictional EH&S Manager with active qualifications for:

- LOTO domain review;
- evidence-scope review;
- compliance assessment review;
- document-control/supersession review.

### Evidence collection decisions

- controlled LOTO procedure: accepted as complete;
- semantic training search: accepted as partial;
- authoritative inspection register: accepted as complete.

### Entity decisions

- Jane training record: accepted;
- periodic inspection record: corrected because the fictional reviewer determines the extracted `certification_complete` field was misread.

The source candidate remains unchanged in the ingestion layer.

### Assertion decisions

The Jane training relationships and procedure-to-inspection relationship are accepted and materialized as human-asserted/verified reviewed assertions.

### Assessment decisions

| Assessment | Review action | Final result |
|---|---|---|
| Jane authorized training | approve | compliant |
| Bob affected instruction | needs_more_evidence | none |
| Annual inspection | approve | noncompliant |
| Stored-energy control | reject | none |
| Verification of isolation | approve | compliant |

The stored-energy reviewer deliberately rejects finalization pending physical verification even though the deterministic candidate remains adverse.

## Supersession

The fixture records that the active controlled LOTO procedure Rev 4 supersedes external Rev 3.

Because Rev 3 is not loaded as an active ontology instance, v0.6 materializes a `SupersessionRecord` with:

- current replacement ID;
- prior external ID;
- prior URI;
- reviewer/date/rationale.

If both versions are modeled later, the reviewed projection may additionally create a `supersedes` relationship.

## Lineage

The reviewed overlay records SHA-256 fingerprints for:

- ingestion overlay;
- pre-review evaluation report;
- evaluation policy;
- review manifest;
- review policy.

The fingerprints make the reviewed state reproducible and tie it to immutable input artifacts.

## Safety regressions

v0.6 includes negative tests for:

1. under-qualified reviewer attempting compliance approval;
2. reviewer attempting to upgrade partial evidence to complete;
3. reviewer changing evidence scope after pre-review evaluation and attempting to approve the stale prior conclusion.

All must fail materialization/finalization.

## Acceptance criteria

v0.6 is successful when:

1. ingestion/evaluation input bytes remain unchanged after review;
2. the reviewed projection does not import the raw ingestion overlay;
3. local reviewed assertions are human-asserted and verified;
4. accepted/corrected entities retain source-candidate lineage;
5. rejected semantic facts are not promoted;
6. reviewer qualifications are enforced by date and scope;
7. reviewed evidence completeness cannot be upgraded;
8. reviewed assessments are recomputed before finalization;
9. three fictional approved assessments create the expected final conclusions;
10. rejected/needs-more-evidence assessments create no final conclusion;
11. supersession history is preserved;
12. structural validation reports zero errors and warnings.

## Deferred work

v0.6 does not yet provide:

- cryptographic reviewer signatures;
- enterprise identity-provider integration;
- segregation-of-duties policies requiring multiple reviewers;
- approval quorum or dual-control workflows;
- automatic conflict resolution across multiple review runs;
- long-term event sourcing/database persistence;
- formal RDF named-graph provenance.

Those become candidates for later governance/runtime milestones.
