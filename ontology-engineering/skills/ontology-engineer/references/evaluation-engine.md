# Obligation Evaluation Engine

Use this reference when an ontology project needs to **compute** applicability, evidence sufficiency, and candidate conclusions rather than manually assigning those states.

## Purpose

The evaluation engine sits between the ontology/evidence layer and the human-review/final-conclusion layer:

```text
Requirement + Subject + Ontology Facts
                 |
                 v
        Applicability Policy
                 |
                 v
      applicability_state
                 |
                 v
 Evidence Criteria + EvidenceCollection
                 |
                 v
          evidence_state
                 |
                 v
       candidate_conclusion
                 |
                 v
           Human Review
                 |
                 v
       ComplianceConclusion
```

The evaluator **does not create final compliance conclusions**. Final `compliant` or `noncompliant` conclusions remain subject to the human-review gates defined in `obligation-assessment.md` and validated by `validate_ontology.py`.

## Core safety invariant

```text
Missing evidence != adverse evidence
```

A failed criterion may support `appears_not_satisfied` only when the assessed evidence scope is explicitly modeled as `complete`.

Examples:

- A **partial** training export contains no record for an employee -> `partial` / `undetermined`.
- A **complete** procedure revision has no required stored-energy control step -> the absence may support `sufficient` / `appears_not_satisfied` for that scoped procedure assessment.
- No role information exists for a worker -> applicability is `unknown`, not `not_applicable`.
- An explicit role of `other` evaluated against an affected-employee rule may support `not_applicable`.

## EvidenceCollection

`EvidenceCollection` is a bounded evidence inventory used to determine whether absence is meaningful.

Recommended properties:

```yaml
properties:
  coverage: complete | partial | unknown | conflicting
  source_id: <provenance source>
  coverage_basis: <why this collection can be treated as complete/partial>
```

A `complete` claim is itself a high-impact assertion and should have provenance. Do not mark a collection complete merely because the retrieval process returned no additional results.

Typical examples:

- complete export of training records for one employee and defined date range;
- full controlled revision of one procedure;
- complete inspection register for one procedure through the assessment date;
- partial document search whose recall is not known.

## Computed ObligationAssessment

A computed assessment carries neutral pre-evaluation states and references policy IDs:

```yaml
- id: OA4-EXAMPLE
  type: ObligationAssessment
  properties:
    evaluation_mode: computed
    applicability_rule: APP-EXAMPLE
    evidence_profile: EVP-EXAMPLE
    applicability_state: pending
    evidence_state: unknown
    assessment_state: draft
    candidate_conclusion: undetermined
    human_review_required: true
```

The `pending`/`unknown` values are initialization states, not human conclusions. `evaluate_obligations.py` derives the actual evaluation result from the model and policy.

## Applicability policy

Applicability rules are stored outside the ontology instance data so they can be reviewed, versioned, and reused.

Supported graph condition kinds in v0.4:

- `property_equals`
- `relation_exists`
- `related_target_property`
- `related_target_required_properties`
- `two_hop_target_property`
- `inverse_relation_exists`
- `related_date_max_age`

Applicability aggregation supports `all` and `any`.

For relationship-based applicability, absence should normally use `missing_result: unknown`. Explicit contradictory facts may produce `fail`, which can support `not_applicable`.

Example:

```yaml
- id: APP-AFFECTED-EMPLOYEE
  mode: all
  conditions:
    - id: AFFECTED-ROLE
      kind: related_target_property
      predicate: has_role
      target_property: role_code
      equals: affected
      missing_result: unknown
```

## Evidence profiles

Evidence profiles define the machine-checkable criteria needed for one kind of obligation assessment.

Evidence profiles may use the graph conditions above plus collection criteria:

- `collection_min_count`
- `collection_required_properties`
- `collection_contains_value`
- `collection_property_consensus`

This allows a domain pack to check, for example:

- a training record exists;
- required fields such as training date/status are present;
- an inspection is no older than a configured interval;
- a procedure graph contains a required control relationship;
- a fully indexed document exposes a required section such as `verification`;
- multiple evidence records agree on a controlled value.

For evidence criteria, absence that would violate the criterion normally uses `missing_result: fail`. Whether that failure is strong enough to support an adverse candidate is decided by evidence-collection completeness.

## Aggregation semantics

### Applicability

| Condition result | Computed applicability |
|---|---|
| all required conditions pass | `applicable` |
| an explicit condition fails | `not_applicable` |
| required information is missing/unknown | `unknown` |

### Evidence and candidate conclusion

| Applicability | Criteria | Collection coverage | Evidence state | Candidate |
|---|---|---|---|---|
| not_applicable | any | any | `not_required` | `not_applicable` |
| unknown | any | any | `unknown` | `undetermined` |
| applicable | all pass | any | `sufficient` | `appears_satisfied` |
| applicable | conflict | any | `conflicting` | `undetermined` |
| applicable | failure | complete | `sufficient` | `appears_not_satisfied` |
| applicable | failure | partial | `partial` | `undetermined` |
| applicable | failure | unknown/no collection | `insufficient` | `undetermined` |
| applicable | unknown criterion | complete/partial | `partial` | `undetermined` |
| applicable | unknown criterion | unknown | `insufficient` | `undetermined` |

The important point is that **evidence sufficiency means sufficient to support the candidate either way**. Evidence may be sufficient to support a positive candidate or sufficient to support an adverse candidate. It does not mean the obligation is satisfied.

## Document-section evidence

The evaluator does not parse document text itself. Instead, an extraction/indexing step may create provenance-backed Evidence properties such as:

```yaml
properties:
  evidence_type: procedure_index
  revision: '4'
  document_sections:
    - intended_use
    - shutdown
    - isolation
    - verification
```

`collection_required_properties` can confirm the index carries the required metadata, while `collection_contains_value` can test for a normalized section marker. Future document-ingestion work must preserve the original source locator used to derive these normalized section values.

## State drift

The evaluator reports differences between initialized/declarative states and computed states as `declared_state_drift`.

This allows the ontology to retain neutral initialization values while the engine shows the transition:

```text
pending -> applicable
unknown -> sufficient
undetermined -> appears_satisfied
```

Use `--fail-on-drift` only when declared states are expected to have already been materialized and must match recomputation.

## CLI

```bash
python scripts/evaluate_obligations.py \
  examples/loto/ontology-v0.4-evaluation.yaml \
  examples/loto/evaluation-policy-v0.4.yaml
```

Machine-readable output:

```bash
python scripts/evaluate_obligations.py \
  examples/loto/ontology-v0.4-evaluation.yaml \
  examples/loto/evaluation-policy-v0.4.yaml \
  --json-out evaluation-report.json
```

Run the bundled regression:

```bash
python scripts/run_loto_evaluation_regressions.py
```

## Boundary with the LLM

The LLM may:

- help author candidate applicability rules and evidence profiles;
- extract facts and evidence candidates;
- explain computed results;
- identify policy gaps requiring human modeling decisions.

The LLM should not:

- silently change evidence-collection completeness;
- convert an `unknown`, `partial`, or `insufficient` state into an adverse conclusion;
- promote a candidate conclusion into a final compliance conclusion without the required human-review gate.
