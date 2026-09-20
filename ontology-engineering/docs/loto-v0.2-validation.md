# LOTO v0.2 Validation Baseline

The v0.2 ontology fixture and validator were executed together before the feature branch was finalized.

Command:

```bash
python skills/ontology-engineer/scripts/validate_ontology.py \
  skills/ontology-engineer/examples/loto/ontology.yaml
```

Expected baseline:

```text
Ontology: EH&S LOTO Demo Ontology
Classes: 18 | Predicates: 18 | Instances: 58 | Requirements: 30 | Assertions: 52
Competency questions: 18 | Rules: 10
Errors: 0 | Warnings: 0 | Findings: 5

FINDINGS
- RULE-ENERGY-ISOLATION-COVERAGE [high/not_verified] ES-MECHANICAL-001: no outgoing isolated_by assertion
- RULE-PROCEDURE-ENERGY-COVERAGE [high/not_verified] ES-MECHANICAL-001: not the object of any controls_energy_source assertion
- RULE-AFFECTED-TRAINING [medium/not_verified] EMP-BOB: role 'affected' is modeled but no has_training_record assertion exists
- RULE-ANNUAL-INSPECTION [high/overdue] PROC-COATER-002-R4: newest inspected_by date 2025-06-30 is 421 days old (limit 365)
- RULE-INSPECTION-INDEPENDENCE [high/not_verified] INSP-2025-COATER-002: inspector EMP-JANE is also modeled as an employee using the inspected procedure
```

## Interpretation

The five findings are deliberately embedded in the fictional fixture to exercise deterministic validation. They are not automatically legal compliance conclusions.

- The two stored-energy findings demonstrate model/procedure coverage gaps.
- The affected-employee finding demonstrates missing evidence semantics.
- The date finding demonstrates temporal validation.
- The inspection-independence finding demonstrates relationship conflict detection.

## GitHub Actions note

A repository validation workflow was tested during development, but the GitHub Actions runner failed before executing any workflow step. Because the failure was runner-level rather than validator-level, the workflow was removed from v0.2 instead of leaving the pull request with a permanently failing unrelated check. CI can be restored once Actions execution is available for the repository/account.
