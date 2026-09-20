# LOTO Vertical Slice v0.4 — Computed Evaluation Engine

## Goal

Move LOTO obligation assessment from manually assigned states to deterministic computation from:

1. ontology facts;
2. declarative applicability rules;
3. declarative evidence criteria;
4. bounded evidence-collection completeness;
5. assessment date.

v0.4 intentionally stops at a **candidate conclusion**. Human review and final `ComplianceConclusion` remain separate v0.3 gates.

## Architecture

```text
Atomic Requirement
       |
       v
ObligationAssessment
       |
       +---- assesses_subject ----> Ontology facts
       |
       +---- applicability_rule ---> Evaluation policy
       |
       +---- evidence_profile -----> Evaluation policy
       |
       +---- uses_evidence_collection ---> EvidenceCollection
       |
       v
 evaluate_obligations.py
       |
       +--> applicability_state
       +--> evidence_state
       +--> candidate_conclusion
       +--> criterion-level reasoning trace
       |
       v
Human Review / Final Conclusion Gate
```

## Why policy is separate from the ontology fixture

The ontology stores domain facts and assessment scope. The policy stores **how those facts should be evaluated**.

This keeps the generic evaluator reusable. A future HazCom or environmental-permit domain pack can define different applicability rules and evidence profiles without changing the Python engine.

`examples/loto/evaluation-policy-v0.4.yaml` is therefore a versioned policy artifact rather than Python code.

## Evidence completeness

The most important v0.4 addition is `EvidenceCollection`.

A missing relationship or record is ambiguous unless the system knows what evidence universe was searched. v0.4 therefore requires the evaluator to distinguish:

```text
partial evidence scope
    + missing required record
    -> partial / undetermined

unknown evidence scope
    + missing required record
    -> insufficient / undetermined

complete evidence scope
    + failed required criterion
    -> sufficient / appears_not_satisfied
```

The final line may look counterintuitive: `sufficient` means **sufficient evidence to support the candidate conclusion**, not “the requirement is satisfied.”

## Applicability safety

Applicability uses the same missing-information discipline.

- Explicit `affected` role -> affected-employee requirement can be `applicable`.
- Explicit `other` role -> affected-employee requirement can be `not_applicable` for that scoped subject.
- No role information -> `unknown`, not `not_applicable`.

The policy uses `missing_result: unknown` for applicability relationships to prevent missing ontology data from being treated as an exemption.

## v0.4 fixture states

The fictional fixture contains nine computed assessment scenarios:

| Assessment | Expected applicability | Expected evidence | Expected candidate |
|---|---|---|---|
| Jane authorized training | applicable | sufficient | appears_satisfied |
| Bob affected instruction | applicable | partial | undetermined |
| Annual inspection | applicable | sufficient | appears_not_satisfied |
| Stored-energy control with complete procedure | applicable | sufficient | appears_not_satisfied |
| Verification of isolation | applicable | sufficient | appears_satisfied |
| Alice affected-training rule with explicit other role | not_applicable | not_required | not_applicable |
| Chris conflicting training records | applicable | conflicting | undetermined |
| Stored-energy control with unbounded evidence scope | applicable | insufficient | undetermined |
| Eric affected-training rule with no role information | unknown | unknown | undetermined |

## Why the annual-inspection result can be adverse

The base v0.3 fixture contains an inspection dated 2025-06-30. The v0.4 assessment date is 2026-08-25, so the record is older than 365 days.

An old record alone does **not** prove that no newer inspection occurred. v0.4 only permits an `appears_not_satisfied` candidate because the fictional `EC-COATER-INSPECTIONS` collection explicitly claims complete coverage through the assessment date.

If that collection were partial or absent, the same date failure would remain `partial` or `insufficient` and `undetermined`.

## Why stored-energy coverage can be adverse

The fictional current procedure revision is modeled as a complete procedure-content evidence collection. The graph contains no `ProcedureStep -> controls_energy_source -> ES-MECHANICAL-001` relationship.

Within that explicitly complete procedure scope, the missing relationship may support an `appears_not_satisfied` candidate for the scoped requirement.

It still does not create a final legal conclusion.

## Conflict handling

Chris Technician intentionally has two fictional evidence records with contradictory training-status values.

The policy checks collection-level consensus and produces:

```text
evidence_state = conflicting
candidate_conclusion = undetermined
```

Conflicting evidence is never resolved by majority vote or LLM preference.

## State transition model

Computed assessments begin with neutral initialization states:

```text
applicability_state = pending
evidence_state = unknown
candidate_conclusion = undetermined
assessment_state = draft
```

The evaluator derives a report rather than silently rewriting authoritative ontology state. The report includes `declared_state_drift` so a later materialization workflow can explicitly promote computed states after review.

## CLI

```bash
python skills/ontology-engineer/scripts/evaluate_obligations.py \
  skills/ontology-engineer/examples/loto/ontology-v0.4-evaluation.yaml \
  skills/ontology-engineer/examples/loto/evaluation-policy-v0.4.yaml
```

Machine-readable report:

```bash
python skills/ontology-engineer/scripts/evaluate_obligations.py \
  skills/ontology-engineer/examples/loto/ontology-v0.4-evaluation.yaml \
  skills/ontology-engineer/examples/loto/evaluation-policy-v0.4.yaml \
  --json-out evaluation-report.json
```

Regression runner:

```bash
python skills/ontology-engineer/scripts/run_loto_evaluation_regressions.py
```

## Boundary for future work

v0.4 does not yet:

- materialize computed states back into an approved ontology overlay;
- validate reviewer qualifications;
- evaluate arbitrary document text directly;
- determine retrieval completeness automatically;
- generate final compliance conclusions;
- implement all 1910.147(f) special cases.

Those boundaries are deliberate. The next useful slice is to connect document extraction/evidence ingestion to these deterministic evaluation criteria while preserving provenance and human review.
