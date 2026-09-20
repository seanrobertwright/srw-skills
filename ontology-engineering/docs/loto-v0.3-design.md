# LOTO Vertical Slice v0.3 — Obligation Assessment Design

## Goal

v0.3 introduces the missing semantic layer between **regulatory requirements** and **compliance conclusions**.

v0.2 can answer questions such as:

- what requirements exist;
- what evidence is modeled;
- what deterministic gaps are visible;
- what facts are verified versus inferred.

That is not enough to safely answer:

> Is this specific equipment, employee, procedure, or task compliant with this requirement?

v0.3 therefore introduces a scoped `ObligationAssessment` and makes final compliance conclusions gated artifacts rather than direct LLM outputs.

## Core architecture

```text
Authoritative Requirement
        |
        v
ObligationAssessment
        |
        +--> Applicability State
        |
        +--> EvidenceRequirement(s)
        |        |
        |        +--> satisfied_by --> Evidence
        |
        +--> Evidence Sufficiency State
        |
        +--> Finding(s)
        |
        +--> Candidate Conclusion
        |
        v
HumanReview
        |
        v
ComplianceConclusion
```

## Why this layer exists

A regulatory requirement is generic. Compliance is always scoped.

For example, `REQ-LOTO-016` represents the OSHA authorized-employee training obligation. The ontology should not attach one global boolean such as:

```text
REQ-LOTO-016 = compliant
```

Instead it creates an assessment such as:

```text
OA-AUTH-TRAINING
  assesses_requirement -> REQ-LOTO-016
  assesses_subject -> EMP-JANE
  applicability_state = applicable
  evidence_state = sufficient
  candidate_conclusion = appears_satisfied
```

That assessment can later be reviewed and finalized without changing the meaning of the underlying regulation.

## New first-class concepts

### ObligationAssessment

A scoped evaluation of exactly one atomic requirement against one or more subjects.

Important properties:

- `applicability_state`
- `evidence_state`
- `assessment_state`
- `candidate_conclusion`
- `human_review_required`
- `assessment_date`

### EvidenceRequirement

Defines the evidence criterion that must be met before evidence can be treated as sufficient.

Examples:

- training record identifying employee and date;
- periodic inspection no more than 365 days old;
- procedure step controlling a specific stored-energy source;
- explicit verify-isolation step.

A related document does not automatically satisfy an `EvidenceRequirement`. The `satisfied_by` edge should exist only when the evidence meets the criterion.

### HumanReview

A recorded qualified-person decision:

- `approved`
- `rejected`
- `needs_more_evidence`

A human review is separate from the candidate conclusion so reviewer action remains auditable.

### ComplianceConclusion

The final reviewed result for one scoped obligation assessment.

Allowed states:

- `compliant`
- `noncompliant`
- `not_applicable`
- `undetermined`

The model deliberately distinguishes this object from a `Finding`.

## Finding versus compliance conclusion

A finding is evidence about an assessment state; it is not necessarily the assessment outcome.

Examples:

```text
Finding:
  no affected-employee training record found

Possible assessment state:
  evidence_state = insufficient
  candidate_conclusion = undetermined
  final compliance conclusion = NONE
```

This prevents the common AI failure mode:

```text
search returned no record
        ->
AI claims training never happened
        ->
AI declares noncompliance
```

The ontology instead preserves the weaker, defensible statement:

> The current evidence does not verify the obligation.

## Final conclusion gate

The portable validator now enforces these invariants:

### `compliant` or `noncompliant`

Requires:

1. `applicability_state = applicable`
2. `evidence_state = sufficient`
3. a linked `HumanReview`
4. `HumanReview.decision = approved`
5. the `ComplianceConclusion` is linked from that review

### `not_applicable`

Requires:

1. `applicability_state = not_applicable`
2. an approved review when human review is required

### `undetermined`

May be used when evidence remains partial, insufficient, unknown, or conflicting.

## Demonstration assessments

The v0.3 fixture contains five assessments:

| Assessment | Result pattern |
|---|---|
| Jane authorized-employee training | applicable + sufficient + approved review -> final compliant |
| Bob affected-employee instruction | applicable + insufficient -> undetermined; no final conclusion |
| annual periodic inspection | applicable + partial + appears_not_satisfied -> review requests more evidence; no final conclusion |
| stored mechanical energy | applicable + insufficient -> undetermined; no final conclusion |
| verification of isolation | applicable + sufficient + approved review -> final compliant |

These are fictional modeling examples only.

## Negative regression fixture

`ontology-v0.3-unsafe-conclusion.yaml` deliberately adds this sequence:

```text
OA-AFFECTED-TRAINING
  evidence_state = insufficient
        |
        v
HumanReview = approved
        |
        v
ComplianceConclusion = noncompliant
```

The validator must reject the final conclusion because `noncompliant` is stronger than the modeled evidence supports.

This test is important because human review alone must not be a mechanism for bypassing evidence sufficiency.

## Ontology imports

v0.3 also adds recursive `imports:` support to the portable YAML validator.

This allows ontology slices to extend previous versions without copying hundreds of classes, requirements, assertions, and fixtures:

```yaml
imports:
  - ontology.yaml
```

The v0.3 negative fixture then imports v0.3 itself:

```yaml
imports:
  - ontology-v0.3.yaml
```

This is the beginning of a reusable modular domain-pack architecture.

## Human-in-the-loop boundary

The intended runtime boundary is:

```text
LLM / extractor
  -> propose assertions
  -> propose applicability
  -> summarize evidence
  -> propose findings/candidate conclusion

Deterministic validator
  -> verify graph invariants
  -> calculate modeled coverage/date conflicts
  -> block invalid finalization paths

Qualified human
  -> review evidence and candidate conclusion
  -> approve/reject/request more evidence

System
  -> persist final ComplianceConclusion
```

The LLM can explain the conclusion. It does not get to silently create the conclusion.

## Next work after v0.3

1. evaluate `EvidenceRequirement` criteria directly rather than manually assigning evidence sufficiency;
2. add applicability rule objects and explainable applicability paths;
3. implement requirement-to-evidence coverage reports programmatically;
4. add finding remediation/supersession regression fixtures;
5. add deferred 1910.147(f) special-case obligations;
6. begin RDF/SHACL export once the assessment semantics stabilize.
