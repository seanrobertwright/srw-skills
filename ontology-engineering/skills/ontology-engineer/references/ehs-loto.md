# EH&S / LOTO Domain Pack

Use this reference when modeling control of hazardous energy / lockout-tagout scenarios.

## v0.2 core domain

The LOTO vertical slice models these first-class concepts:

- Facility
- Department
- Equipment
- Task
- EnergySource
- EnergyIsolationDevice
- Hazard
- Control
- Employee
- LOTOEmployeeRole
- EnergyControlProcedure
- ProcedureStep
- TrainingRecord
- PeriodicInspection
- Regulation
- Requirement
- Evidence
- Finding

## Core reasoning graph

```text
Facility -> contains -> Department -> contains -> Equipment
Equipment -> has_task -> Task
Task -> performed_by -> Employee
Equipment -> has_energy_source -> EnergySource
EnergySource -> presents_hazard -> Hazard
EnergySource -> isolated_by -> EnergyIsolationDevice
Hazard -> controlled_by -> Control
Equipment/Task -> controlled_by_procedure -> EnergyControlProcedure
EnergyControlProcedure -> has_step -> ProcedureStep
ProcedureStep -> controls_energy_source -> EnergySource
Employee -> has_role -> LOTOEmployeeRole
Employee -> has_training_record -> TrainingRecord
TrainingRecord -> training_for_role -> LOTOEmployeeRole
EnergyControlProcedure -> inspected_by -> PeriodicInspection
Procedure/Training/Inspection/Control -> implements_requirement -> Requirement
Requirement -> applies_to -> Equipment/Task/Employee/Procedure
Modeled entities -> supported_by -> Evidence
```

## Regulatory representation

The requirement catalog is stored at:

`references/requirements/osha-1910.147.yaml`

It contains 30 atomic requirements verified against OSHA's primary 29 CFR 1910.147 page on 2026-08-25. Requirements are modeled atomically rather than treating 1910.147 as one giant rule. Each requirement retains a stable ID, section-level citation, normalized statement, category, authoritative source ID, and normative flag.

The first catalog focuses on applicability, the energy-control program, lockout selection, procedure content, periodic inspections, employee training, isolation/application sequence, stored energy, verification, and release. Contractors, group LOTO, testing/positioning, and shift/personnel changes are deferred to later slices.

## Epistemic safety rule

Never convert an absent record or missing relationship into an unsupported claim that a real-world action did not occur.

Distinguish:

- `verified` — evidence supports the modeled assertion;
- `not_verified` — the current evidence/model does not establish the assertion;
- `unknown` — the underlying state is unknown;
- `not_applicable` — applicability has been evaluated and excluded;
- `conflicting` — sources disagree;
- `invalidated` — a previously asserted state has been refuted;
- `overdue` — a dated modeled obligation is outside its configured interval.

A validator finding is a **model/evidence finding**, not automatically a legal compliance determination.

## v0.2 deterministic rules

The bundled validator demonstrates:

1. energy-source to isolation-device coverage;
2. energy-source to procedure-step coverage;
3. presence of a verification-of-isolation step;
4. authorized-employee training-record coverage;
5. affected-employee instruction/training-record coverage;
6. annual inspection recency;
7. evidence links for procedures, training, and inspections;
8. inspection independence relative to employees modeled as using the procedure.

The fictional Coater #2 fixture intentionally produces five findings:

1. stored mechanical web tension has no modeled isolation device;
2. stored mechanical web tension has no modeled procedure step;
3. the affected employee has no modeled instruction/training record;
4. the periodic inspection is older than 365 days at the assessment date;
5. the fictional inspector is also modeled as the employee using the inspected procedure.

These conditions exist so the validator can demonstrate `not_verified` and `overdue` behavior. They are not claims about a real facility.

## Applicability modeling

Applicability should be represented as an inference supported by modeled facts, not as an unexplained boolean. In the fixture, the jam-clearing task is modeled as servicing during normal production with guard bypass required. Candidate regulatory applicability edges are therefore marked `inferred` and `not_verified` until a qualified assessment validates the conclusion.

## v0.3 obligation-assessment layer

When a question moves from "what does the regulation require?" to "is this scoped subject compliant?", use the first-class obligation-assessment model in `references/obligation-assessment.md`.

The v0.3 layer adds:

- `ObligationAssessment`
- `EvidenceRequirement`
- `HumanReview`
- `ComplianceConclusion`

The intended reasoning chain is:

```text
Requirement
  -> ObligationAssessment
       -> applicability_state
       -> EvidenceRequirement -> satisfied_by -> Evidence
       -> evidence_state
       -> Finding
       -> candidate_conclusion
       -> HumanReview
       -> ComplianceConclusion
```

The validator enforces the key safety gate: a final `compliant` or `noncompliant` conclusion requires all of the following:

1. the obligation is modeled as `applicable`;
2. evidence is modeled as `sufficient`;
3. a human review exists;
4. that review is `approved`;
5. the final conclusion is linked from the approved review.

The safe fixture is `examples/loto/ontology-v0.3.yaml`. The negative regression fixture `examples/loto/ontology-v0.3-unsafe-conclusion.yaml` deliberately creates an approved `noncompliant` conclusion while evidence remains insufficient; validation must block that conclusion.

For high-impact EH&S work, treat candidate conclusions as machine/analyst hypotheses and final conclusions as reviewed artifacts. Do not collapse applicability, evidence sufficiency, findings, and compliance outcome into one LLM-generated answer.

## Regulatory safety

The bundled regulatory catalog is a structured modeling artifact, not legal advice. Before using it for a current compliance decision, verify the controlling regulation and any applicable interpretations, state-plan requirements, consensus standards, company rules, and site-specific facts from authoritative sources.
