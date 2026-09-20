# Obligation Assessment Semantics

Use this model when an ontology must support compliance, assurance, audit, certification, or other high-impact conclusions.

The core principle is that a regulatory `Requirement` is **not** itself a compliance result. A result must be scoped to a subject, evaluated for applicability, checked against explicit evidence criteria, and—when the conclusion is high-impact—reviewed by a qualified human before it becomes final.

## Core chain

```text
Requirement
    |
    v
ObligationAssessment
    |-- assesses_subject --> Equipment / Task / Employee / Procedure / Record
    |-- requires_evidence --> EvidenceRequirement -- satisfied_by --> Evidence
    |-- has_finding -------> Finding
    |-- has_review --------> HumanReview -- results_in --> ComplianceConclusion
```

## ObligationAssessment states

### applicability_state

- `applicable` — the modeled facts support applying the requirement to this scoped subject.
- `not_applicable` — applicability was evaluated and excluded.
- `unknown` — the available model cannot determine applicability.
- `pending` — applicability evaluation is not complete.

### evidence_state

- `sufficient` — all evidence criteria required for the scoped candidate conclusion are satisfied.
- `partial` — some relevant evidence exists, but at least one material criterion is not satisfied.
- `insufficient` — the current evidence cannot support the candidate conclusion.
- `conflicting` — relevant evidence sources materially disagree.
- `not_required` — no evidence is required because the obligation is not applicable or the assessment type does not require it.
- `unknown` — evidence status cannot be determined.

### candidate_conclusion

Candidate conclusions are machine/analyst assessment states, not final legal conclusions:

- `appears_satisfied`
- `appears_not_satisfied`
- `undetermined`
- `not_applicable`

### assessment_state

- `draft`
- `evidence_review`
- `review_required`
- `reviewed`
- `closed`

## Human review gate

For high-impact compliance use, set `human_review_required: true`.

An LLM, extractor, rules engine, or deterministic validator may propose a candidate conclusion and findings. It must not manufacture a final `ComplianceConclusion` on its own when human review is required.

A `HumanReview` records:

- reviewer role/identity reference where appropriate;
- review date;
- decision: `approved`, `rejected`, or `needs_more_evidence`;
- rationale.

## Final compliance conclusions

Allowed final states are:

- `compliant`
- `noncompliant`
- `not_applicable`
- `undetermined`

The portable validator enforces these gates:

1. A final conclusion must be linked from a human review.
2. The review must be `approved`.
3. `compliant` or `noncompliant` requires `applicability_state: applicable`.
4. `compliant` or `noncompliant` requires `evidence_state: sufficient`.
5. `not_applicable` requires `applicability_state: not_applicable`.

This deliberately prevents a reviewer—or an AI acting through a reviewer-like object—from converting missing evidence into a final adverse conclusion.

## EvidenceRequirement

An `EvidenceRequirement` states what must be demonstrated before evidence can be treated as sufficient. Useful properties include:

- `evidence_kind`
- `minimum_count`
- `max_age_days`
- `criterion`
- source/authority for the criterion when normative

`satisfied_by` should be used only when the linked `Evidence` actually satisfies the modeled criterion. Merely finding a related document is not enough.

Example:

```text
OA-ANNUAL-INSPECTION
    requires_evidence -> ER-ANNUAL-INSPECTION

ER-ANNUAL-INSPECTION
    criterion = inspection no more than 365 days old

EVID-INSPECTION-2025
    exists, but is older than 365 days

Therefore:
    evidence_state = partial
    candidate_conclusion = appears_not_satisfied
    final conclusion = NONE until qualified review
```

## Finding lifecycle

Findings are first-class objects, not prose buried in an answer.

Recommended lifecycle states:

- `open`
- `accepted`
- `remediated`
- `superseded`
- `closed`

A `closed` finding should include `closed_date`. A `remediated` finding should include `remediated_date`.

A finding is not automatically a legal noncompliance conclusion. It may represent:

- missing evidence;
- stale evidence;
- inconsistent evidence;
- missing model coverage;
- a deterministic adverse condition;
- a review concern.

## Safe vs unsafe example

Safe:

```text
Affected employee instruction
  applicability = applicable
  evidence = insufficient
  candidate = undetermined
  finding = missing evidence
  final conclusion = none
```

Unsafe:

```text
Affected employee instruction
  applicability = applicable
  evidence = insufficient
  reviewer approves noncompliant
  final conclusion = noncompliant
```

The second pattern must be blocked because the final adverse conclusion is stronger than the available evidence supports.

## Design rule

Keep these layers separate:

```text
source fact
  -> extracted assertion
  -> verified assertion
  -> applicability assessment
  -> evidence sufficiency assessment
  -> deterministic finding
  -> candidate conclusion
  -> human review
  -> final compliance conclusion
```

Collapsing those layers into a single LLM answer defeats the purpose of the ontology.
