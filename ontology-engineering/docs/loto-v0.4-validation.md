# LOTO v0.4 Evaluation Regression Baseline

v0.4 adds computed applicability/evidence evaluation on top of the v0.3 obligation-assessment model.

## Commands

Evaluation engine:

```bash
python skills/ontology-engineer/scripts/evaluate_obligations.py \
  skills/ontology-engineer/examples/loto/ontology-v0.4-evaluation.yaml \
  skills/ontology-engineer/examples/loto/evaluation-policy-v0.4.yaml
```

Combined evaluation + structural regression:

```bash
python skills/ontology-engineer/scripts/run_loto_evaluation_regressions.py
```

## Expected computed results

The regression runner asserts these nine state triples:

```text
OA4-AUTH-TRAINING
  applicable | sufficient | appears_satisfied

OA4-AFFECTED-TRAINING
  applicable | partial | undetermined

OA4-ANNUAL-INSPECTION
  applicable | sufficient | appears_not_satisfied

OA4-STORED-ENERGY
  applicable | sufficient | appears_not_satisfied

OA4-VERIFY-ISOLATION
  applicable | sufficient | appears_satisfied

OA4-NOT-APPLICABLE
  not_applicable | not_required | not_applicable

OA4-CONFLICTING-TRAINING
  applicable | conflicting | undetermined

OA4-STORED-ENERGY-UNBOUNDED
  applicable | insufficient | undetermined

OA4-UNKNOWN-APPLICABILITY
  unknown | unknown | undetermined
```

Expected aggregate state counts:

```text
Evaluated assessments: 9

Applicability:
  applicable: 7
  not_applicable: 1
  unknown: 1

Evidence:
  sufficient: 4
  partial: 1
  insufficient: 1
  conflicting: 1
  not_required: 1
  unknown: 1

Candidate conclusions:
  appears_satisfied: 2
  appears_not_satisfied: 2
  undetermined: 4
  not_applicable: 1
```

## Expected structural-validator baseline

Because `ontology-v0.4-evaluation.yaml` imports the complete v0.3 fixture, the expected merged model is:

```text
Classes: 23
Predicates: 29
Instances: 100
Requirements: 30
Assertions: 130
Competency questions: 34
Rules: 15
Errors: 0
Warnings: 0
Findings: 9
```

The nine validator findings are the intentional inherited v0.3 model/evidence findings. The v0.4 computed assessments remain in neutral `pending` / `unknown` / `undetermined` initialization states, so they do not create final compliance findings before evaluation and review.

## Criteria types exercised

The v0.4 policy deliberately tests several evidence mechanisms needed for real EH&S data:

- relationship existence;
- inverse relationship existence;
- minimum-count checks;
- required fields on related records;
- evidence freshness / maximum age;
- required properties on evidence artifacts;
- document-section/value presence;
- collection-level property consensus / conflict detection.

## Safety regressions exercised

### Partial evidence scope

Bob's affected-employee training collection is `partial`. No modeled training record therefore produces:

```text
partial | undetermined
```

not an adverse candidate.

### Unknown evidence scope

The unbounded stored-energy assessment has no EvidenceCollection. Missing procedure coverage therefore produces:

```text
insufficient | undetermined
```

### Complete evidence scope

The scoped current procedure collection is explicitly `complete`. Missing stored-energy procedure coverage and the absence of a `stored_energy_control` section may therefore produce:

```text
sufficient | appears_not_satisfied
```

The complete inspection register similarly allows the stale most-recent inspection to support an adverse candidate after its required fields are verified.

### Explicit non-applicability versus missing data

Alice has an explicit `other` LOTO role, so the affected-employee rule fails with positive contradictory information and returns `not_applicable`.

Eric has no modeled role information, so the same rule returns `unknown` rather than treating missing data as an exemption.

### Conflicting evidence

Chris has two fictional training evidence records whose `training_status` values disagree. The engine returns:

```text
conflicting | undetermined
```

and does not choose a preferred record.

### Document structure

The fictional procedure collection contains an indexed evidence artifact with required `revision` and `document_sections` fields. The verification profile requires a `verification` section and passes; the stored-energy profile looks for `stored_energy_control` and fails within the complete procedure scope.

## Execution note

The repository includes an executable regression runner that performs these checks in a cloned checkout. The private repository cannot be executed from the local sandbox used to author this change, and the repository's GitHub Actions runner remains blocked before executing workflow steps. Therefore these are committed **regression expectations**, not a claim that GitHub-hosted CI executed successfully during this change.
