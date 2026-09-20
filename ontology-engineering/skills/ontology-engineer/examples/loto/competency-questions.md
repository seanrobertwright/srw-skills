# LOTO Vertical Slice v0.2 — Competency Questions

These questions are the acceptance tests for the LOTO ontology vertical slice. The ontology should make each answer traceable to explicit nodes, relationships, provenance, or a deliberate `not_verified`/`unknown` state.

| ID | Competency question | Expected behavior |
|---|---|---|
| CQ-001 | Which hazardous energy sources are associated with Coater #2? | Return electrical, pneumatic, and stored mechanical energy. |
| CQ-002 | Which isolation device controls each identified energy source? | Map electrical and pneumatic sources; explicitly flag stored mechanical energy as having no modeled isolation device. |
| CQ-003 | Does the modeled procedure address every identified energy source? | Show electrical/pneumatic coverage and stored mechanical energy as not verified by a procedure step. |
| CQ-004 | Which hazards are presented by the modeled energy sources? | Return unexpected energization/startup and stored web-tension release hazards. |
| CQ-005 | Which task is being evaluated and on what equipment? | Return Clear web jam on Coater #2. |
| CQ-006 | What modeled facts make 1910.147 potentially applicable? | Trace servicing context and guard-bypass condition to applicability requirements. |
| CQ-007 | Which energy-control procedure governs the task? | Return LOTO-COATER-002 Rev 4. |
| CQ-008 | Does the procedure include verification of isolation? | Return the explicit verify-isolation step. |
| CQ-009 | Who performs the servicing task? | Return Jane Technician. |
| CQ-010 | What LOTO role is assigned to the servicing employee? | Return authorized employee. |
| CQ-011 | Is authorized-employee training evidenced for the servicing employee? | Return Jane's training record and evidence. |
| CQ-012 | Is affected-employee instruction evidenced for Bob Operator? | Return `not_verified`; do not assert that training did not occur. |
| CQ-013 | When was the most recent periodic inspection? | Return 2025-06-30. |
| CQ-014 | Is that inspection within 365 days of the assessment date? | Produce an overdue finding as of 2026-08-25. |
| CQ-015 | Which atomic regulatory requirements are linked to the procedure? | Traverse `implements_requirement` to the requirement catalog. |
| CQ-016 | What authoritative source supports each OSHA requirement? | Return the OSHA 1910.147 source and section-level provenance. |
| CQ-017 | Which statements are verified facts versus inferences? | Group or filter assertions by `assertion_method` and `verification_state`. |
| CQ-018 | What validation findings exist? | Report model/evidence gaps without automatically labeling the employer noncompliant. |

## Acceptance philosophy

A competency question passes when the model can produce the expected answer **from explicit ontology content** or can clearly state that evidence is missing. A missing edge or record is not automatically proof that a real-world control, training event, inspection, or compliance action never occurred.

For safety-critical assessments, the answer should distinguish at least:

- `verified`
- `not_verified`
- `unknown`
- `not_applicable`
- `conflicting`
- `overdue` when a dated modeled obligation is beyond its configured interval
