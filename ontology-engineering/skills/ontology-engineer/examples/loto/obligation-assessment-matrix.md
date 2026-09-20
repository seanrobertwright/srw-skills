# LOTO v0.3 Obligation Assessment Matrix

This matrix summarizes the fictional v0.3 assessment state. It is an acceptance artifact for the ontology, not a real-world compliance determination.

| Assessment | Requirement | Subject | Applicability | Evidence | Candidate | Human review | Final conclusion |
|---|---|---|---|---|---|---|---|
| `OA-AUTH-TRAINING` | `REQ-LOTO-016` Authorized employee training | Jane Technician | applicable | sufficient | appears_satisfied | approved | compliant |
| `OA-AFFECTED-TRAINING` | `REQ-LOTO-017` Affected employee instruction | Bob Operator | applicable | insufficient | undetermined | none | none |
| `OA-ANNUAL-INSPECTION` | `REQ-LOTO-010` Annual periodic inspection | LOTO-COATER-002 Rev 4 | applicable | partial | appears_not_satisfied | needs_more_evidence | none |
| `OA-STORED-ENERGY` | `REQ-LOTO-027` Render stored energy safe | Stored mechanical web tension | applicable | insufficient | undetermined | none | none |
| `OA-VERIFY-ISOLATION` | `REQ-LOTO-029` Verify isolation before work | LOTO-COATER-002 Rev 4 | applicable | sufficient | appears_satisfied | approved | compliant |

## Why the matrix matters

The same requirement can eventually have many obligation assessments across equipment, employees, tasks, sites, revisions, and time periods. The matrix therefore represents the bridge between **regulatory knowledge** and **operational evidence**.

A future EH&S application can generate views such as:

- requirements with no assessment;
- applicable obligations with insufficient evidence;
- assessments awaiting human review;
- final conclusions by site/equipment/employee;
- open findings tied to an obligation;
- evidence that supports multiple obligations;
- requirements whose evidence is stale or conflicting.

## Important distinction

`evidence_state: insufficient` does **not** mean `noncompliant`.

It means the assessment cannot support a final compliant/noncompliant conclusion from the evidence currently modeled. The negative regression fixture `ontology-v0.3-unsafe-conclusion.yaml` deliberately violates this rule so the validator can demonstrate the conclusion gate.
