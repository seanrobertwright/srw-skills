# Ontology Engineering Roadmap

## Phase 0 — Portable skill foundation

- [x] Define the portable `ontology-engineer` skill.
- [x] Support Claude Code and Codex installation paths.
- [x] Define competency-question-first workflow.
- [x] Add provenance and uncertainty guidance.
- [x] Add portable YAML validation.
- [x] Add a fictional EH&S / LOTO example.

## Phase 1 — LOTO vertical slice v0.2

- [x] Expand the domain model to Facility, Department, Equipment, Task, EnergySource, EnergyIsolationDevice, Hazard, Control, Employee, LOTOEmployeeRole, EnergyControlProcedure, ProcedureStep, TrainingRecord, PeriodicInspection, Regulation, Requirement, Evidence, and Finding.
- [x] Define stable IDs and controlled verification/assertion vocabularies.
- [x] Decompose a core subset of OSHA 29 CFR 1910.147 into 30 atomic modeled requirements with section-level provenance.
- [x] Create 18 competency questions.
- [x] Add explicit verified / not-verified / unknown / not-applicable / conflicting / invalidated / overdue reasoning states.
- [x] Add deterministic validation for energy-source coverage, employee-role training, procedure verification, periodic-inspection age, evidence links, and inspection independence.
- [x] Add richer fictional facility data and expected findings.
- [x] Record and document a repeatable local validation baseline.
- [ ] Restore GitHub Actions CI once the repository/account runner executes workflow steps successfully (currently runner-blocked before step execution).

## Phase 1.5 — LOTO vertical slice v0.3

- [x] Add first-class `ObligationAssessment`, `EvidenceRequirement`, `HumanReview`, and `ComplianceConclusion` objects.
- [x] Separate applicability state, evidence sufficiency, candidate conclusion, human review, and final compliance conclusion.
- [x] Add requirement-to-evidence coverage matrix documentation.
- [x] Add finding lifecycle vocabulary: open, accepted, remediated, superseded, closed.
- [x] Add deterministic human-review and final-conclusion gates for high-impact conclusions.
- [x] Add recursive ontology `imports:` so later slices can extend earlier models without copying them.
- [x] Add a safe v0.3 fixture and a deliberately unsafe adverse-conclusion regression fixture.
- [x] Add a local regression runner for the v0.3 fixtures.
- [ ] Model contractor coordination, group LOTO, testing/positioning, and shift/personnel-change provisions from 1910.147(f).

## Phase 1.6 — Computed evidence and applicability engine (v0.4)

- [x] Evaluate obligation criteria directly instead of manually assigning meaningful applicability/evidence conclusions.
- [x] Add versioned declarative applicability rules separate from Python engine code.
- [x] Add versioned evidence profiles separate from ontology instance data.
- [x] Support relationship, inverse-relationship, minimum-count, freshness/date, required-field, and document-section/value criteria.
- [x] Add first-class `EvidenceCollection` with explicit complete / partial / unknown / conflicting evidence-scope semantics.
- [x] Prevent missing applicability data from being treated as `not_applicable`.
- [x] Require complete evidence scope before a failed criterion may support `appears_not_satisfied`.
- [x] Produce criterion-level reasoning traces and JSON evaluation reports programmatically.
- [x] Add conflicting-evidence regression behavior that remains `undetermined`.
- [x] Add computed fixtures covering sufficient, partial, insufficient, conflicting, not-required, and unknown evidence states.
- [x] Add computed fixtures covering applicable, not-applicable, and unknown applicability states.
- [x] Preserve human review and final compliance conclusion as separate downstream gates.
- [x] Add reviewer identity/qualification references and review-policy rules in v0.6.

## Phase 1.7 — Evidence ingestion (v0.5)

- [x] Define a normalized extraction-manifest contract between document readers and ontology ingestion.
- [x] Convert document extraction results into provenance-backed `SourceArtifact`, `Evidence`, `EvidenceFragment`, and `EvidenceCollection` objects.
- [x] Convert extracted records into candidate domain entities with source locator and extraction confidence.
- [x] Convert extracted relationships into `extracted / not_verified` ontology assertions.
- [x] Define how retrieval/export processes are allowed to assert evidence-collection completeness.
- [x] Automatically downgrade semantic search, RAG retrieval, keyword search, ad-hoc uploads, and samples to non-exhaustive coverage.
- [x] Require bounded scope and coverage basis before controlled revisions/complete exports/register snapshots may become `complete`.
- [x] Preserve page/section/row/cell-style provenance through `EvidenceFragment`.
- [x] Generate computed ObligationAssessment requests from ingested evidence without generating final conclusions.
- [x] Add end-to-end ingestion -> evaluation -> structural-validation regression expectations.
- [x] Add a reusable evidence-ingestion manifest template for Claude/Codex.
- [x] Materialize approved computed assessment states into a reviewed ontology overlay in v0.6.
- [ ] Add regression fixtures for contradictory source documents and duplicate-entity resolution.
- [ ] Add direct source adapters for common file/export types and connected repositories.

## Phase 1.8 — Reviewed state materialization (v0.6)

- [x] Define a review-decision manifest separate from the extraction manifest.
- [x] Define a versioned review policy mapping review scopes to required reviewer qualifications.
- [x] Add `Reviewer`, `ReviewerQualification`, `ReviewRun`, `ReviewDecision`, and `SupersessionRecord` concepts.
- [x] Promote accepted candidate entities/assertions into a reviewed projection while preserving the immutable extraction layer.
- [x] Materialize corrected entity/assertion state without rewriting the source candidate.
- [x] Exclude rejected semantic candidates from the reviewed projection.
- [x] Record reviewer identity, qualification basis, decision, rationale, and review timestamp.
- [x] Prevent reviewers from upgrading evidence completeness.
- [x] Recompute obligation assessments on the reviewed projection before final approval.
- [x] Block stale pre-review conclusions when reviewed facts/evidence scope change.
- [x] Materialize approved `HumanReview` and `ComplianceConclusion` objects only when the reviewed-state policy gate passes.
- [x] Preserve rejected and `needs_more_evidence` assessment decisions without creating final conclusions.
- [x] Add controlled revision/supersession records without deleting prior history.
- [x] Add SHA-256 lineage fingerprints for ingestion, evaluation, and review inputs.
- [x] Add negative regressions for under-qualified approval, completeness upgrade, and stale-evaluation approval.
- [x] Add a reusable review-manifest template and Claude/Codex workflow guidance.
- [ ] Add cryptographic signatures or enterprise identity-provider-backed reviewer attestation.

## Phase 1.9 — Governance workflows (v0.7)

- [x] Separate reviewer-level `ComplianceConclusion` from organization-level `GovernedConclusion`.
- [x] Add versioned governance policy and governance manifest contracts.
- [x] Add `GovernanceCase`, `GovernanceVote`, `GovernanceAttestation`, `GovernedConclusion`, and `GovernanceReconciliation` concepts.
- [x] Add conclusion-specific quorum policies.
- [x] Require EH&S + Operations role composition for the fictional high-impact adverse conclusion.
- [x] Require at least one governance approver independent from the source v0.6 reviewer where configured.
- [x] Preserve conflicting qualified votes and require explicit reconciliation.
- [x] Add a `needs_more_evidence` reconciliation path that produces no governed conclusion.
- [x] Add `FindingWorkflow`, `RemediationAction`, and `FindingClosureDecision` concepts.
- [x] Add append-only finding lifecycle transitions from open through remediation and closure.
- [x] Require remediation evidence to already be reviewed/accepted and source-addressable.
- [x] Add owner/verifier segregation of duties for finding closure.
- [x] Add severity-dependent closure quorum requirements.
- [x] Add explicit vote/reconciliation/closure attestations with timestamp validation.
- [x] Add negative regressions for missing quorum, missing attestation, owner self-verification, unreviewed remediation evidence, and unresolved voting conflict.
- [x] Add a reusable governance-manifest template and Claude/Codex governance guidance.
- [ ] Bind reviewer attestations to authenticated enterprise identity and tamper-evident records.
- [ ] Add explicit conflict-of-interest declarations and delegated-authority chains.
- [ ] Add reconciliation/supersession across multiple historical governance runs.
- [ ] Add policy-exception workflows, deadlines, escalation, and notification adapters.

## Phase 2 — Formal semantic outputs

- [ ] Generate RDF/Turtle from the validated conceptual model.
- [ ] Add SHACL shapes for structural and semantic constraints.
- [ ] Add JSON-LD context generation.
- [ ] Define property-graph mapping for Neo4j or equivalent.

## Phase 3 — AI-assisted extraction and review

- [x] Define the structured contract for extracting candidate concepts/assertions from EH&S documents.
- [x] Preserve document/section-level provenance in the ingestion model.
- [x] Keep extracted statements separate from verified facts.
- [x] Add a qualified human-review workflow before authoritative assertions are promoted.
- [x] Add an organizational governance workflow above qualified review.
- [ ] Add conflict detection across document revisions during ingestion/entity resolution.
- [ ] Add connectors/adapters for SharePoint, file systems, LMS/EHS exports, and other evidence sources.

## Phase 4 — Additional EH&S domain packs

Candidate vertical slices:

- HazCom / chemical safety
- Machine guarding
- PPE
- Respiratory protection
- Confined space
- Training and qualification
- Incident / corrective action
- Environmental permits and obligations

## Architectural rule

The LLM may read, extract, normalize, propose, and explain. Extracted assertions remain unverified. High-impact compliance conclusions should be grounded in modeled requirements, scoped obligation assessments, versioned evaluation policy, bounded evidence collections, immutable source/extraction layers, deterministic recomputation, qualified human review, and—where organizational policy requires it—append-only governance with quorum, independence, attestation, remediation evidence, and explicit conflict reconciliation.
