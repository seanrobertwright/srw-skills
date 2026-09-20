# ontology-engineering

A portable ontology-engineering project for Claude Code and OpenAI Codex.

The project teaches coding agents to build **testable semantic models** from domain intent, competency questions, provenance, evidence, deterministic evaluation, qualified review, and organizational governance rather than producing uncontrolled taxonomies or unsupported compliance claims.

EH&S / Lockout-Tagout (LOTO) is the first vertical-slice domain example.

## Core architecture

```text
Source material
    ↓
Extraction / normalization
    ↓
Evidence ingestion
    ↓
Deterministic applicability + evidence evaluation
    ↓
Candidate conclusion
    ↓
Qualified human review
    ↓
Reviewer-level ComplianceConclusion
    ↓
Organizational governance when policy requires it
    ↓
GovernedConclusion
```

The layers are intentionally separate and append-only.

## Project goals

1. Maintain one reusable `ontology-engineer` Agent Skill for Claude Code and Codex.
2. Make ontology development competency-question driven.
3. Treat provenance, uncertainty, evidence scope, and evidence completeness as first-class concerns.
4. Separate extraction, verification, evaluation, review, and governance.
5. Use deterministic gates for consequential state transitions wherever practical.
6. Preserve immutable source/extraction/evaluation history.
7. Require real reviewer identity/authority rather than invented AI personas.
8. Support enterprise governance controls such as quorum, segregation of duties, attestation, conflict reconciliation, remediation, and closure.
9. Expand later to RDF/OWL, SHACL, JSON-LD, and property graphs after the conceptual model stabilizes.

## Repository layout

```text
ontology-engineering/
├── README.md
├── install.ps1
├── install.sh
├── docs/
│   ├── roadmap.md
│   ├── loto-v0.2-design.md
│   ├── loto-v0.3-design.md
│   ├── loto-v0.4-design.md
│   ├── loto-v0.5-design.md
│   ├── loto-v0.6-design.md
│   └── loto-v0.7-design.md
└── skills/
    └── ontology-engineer/
        ├── SKILL.md
        ├── assets/templates/
        │   ├── evidence-ingestion-manifest.yaml
        │   ├── review-manifest.yaml
        │   └── governance-manifest.yaml
        ├── examples/loto/
        │   ├── ontology.yaml
        │   ├── ontology-v0.3.yaml
        │   ├── ontology-v0.4-evaluation.yaml
        │   ├── evaluation-policy-v0.4.yaml
        │   ├── ingestion-manifest-v0.5.yaml
        │   ├── review-policy-v0.6.yaml
        │   ├── review-manifest-v0.6.yaml
        │   ├── governance-policy-v0.7.yaml
        │   ├── governance-manifest-v0.7.yaml
        │   └── remediation-evidence-v0.7.yaml
        ├── references/
        │   ├── obligation-assessment.md
        │   ├── evaluation-engine.md
        │   ├── evidence-ingestion.md
        │   ├── reviewed-state.md
        │   └── governance-workflows.md
        └── scripts/
            ├── validate_ontology.py
            ├── evaluate_obligations.py
            ├── ingest_evidence.py
            ├── materialize_reviewed_state.py
            ├── apply_governance.py
            ├── run_loto_evaluation_regressions.py
            ├── run_loto_ingestion_regressions.py
            ├── run_loto_review_regressions.py
            └── run_loto_governance_regressions.py
```

## Install the skill

### Windows / PowerShell

```powershell
.\install.ps1 -ProjectRoot "D:\path\to\project"
```

### Linux / macOS / WSL

```bash
./install.sh /path/to/project both
```

The installer copies the canonical skill to:

```text
<project>/.claude/skills/ontology-engineer/
<project>/.agents/skills/ontology-engineer/
```

## LOTO vertical-slice progression

### v0.2 — Core ontology

Established the facility/equipment/task/energy/procedure/training/inspection model, 30 atomic 29 CFR 1910.147 requirements, provenance, competency questions, and deterministic findings.

### v0.3 — Obligation assessment

Separated:

```text
Requirement
→ ObligationAssessment
→ EvidenceRequirement
→ Finding
→ candidate conclusion
→ HumanReview
→ ComplianceConclusion
```

Core invariant:

> Missing or insufficient evidence cannot be promoted directly into a final adverse conclusion.

### v0.4 — Computed evaluation

`evaluate_obligations.py` computes applicability, evidence sufficiency, candidate conclusions, and reasoning traces from ontology facts plus versioned evaluation policy.

A missing record supports an adverse candidate only when the assessed evidence scope is explicitly complete.

### v0.5 — Evidence ingestion

`ingest_evidence.py` converts normalized source extraction manifests into provenance-backed evidence, evidence fragments, collections, candidate entities, and candidate assertions.

Every generated semantic assertion remains:

```yaml
assertion_method: extracted
verification_state: not_verified
```

Search/RAG/ad-hoc retrieval cannot claim complete evidence coverage.

### v0.6 — Qualified reviewed state

`materialize_reviewed_state.py` creates a separate reviewed projection with reviewer qualifications, accept/reject/correct decisions, recomputation after review changes, reviewer-level `ComplianceConclusion` objects, supersession records, and immutable lineage hashes.

Core invariants:

```text
Human identity ≠ review authority
Review correction ≠ rewrite history
Pre-review result ≠ reviewed result
Partial evidence cannot be upgraded to complete by review
```

### v0.7 — Governance workflows

`apply_governance.py` adds enterprise assurance above qualified review:

```text
ComplianceConclusion
        ↓
GovernanceCase
        ↓
qualified + attested votes
        ↓
quorum + role composition + independence
        ↓
conflict reconciliation if necessary
        ↓
GovernedConclusion
```

The fictional policy demonstrates:

- one-person governance for a scoped compliant training conclusion;
- two-person EH&S + Operations unanimous quorum for a noncompliant annual-inspection conclusion;
- independence from the source reviewer for the adverse conclusion;
- explicit attestations;
- a contested verification-of-isolation case reconciled to `needs_more_evidence` with no governed conclusion;
- finding acceptance, remediation, reviewed remediation evidence, and closure;
- remediation-owner / closure-verifier segregation of duties;
- two-person closure quorum for a high-severity finding.

Reviewer-level `ComplianceConclusion` history is preserved. v0.7 creates separate `GovernedConclusion` objects rather than rewriting it.

## Run the complete v0.7 regression

```bash
python skills/ontology-engineer/scripts/run_loto_governance_regressions.py
```

It exercises:

```text
v0.5 ingestion
→ v0.4 evaluation
→ v0.6 reviewed-state materialization
→ reviewed remediation evidence
→ v0.7 governance
→ structural validation
```

The expected successful governance outcome is:

```text
Jane authorized training → governed compliant
Annual periodic inspection → governed noncompliant
Verification of isolation → contested / needs_more_evidence / no governed conclusion
Periodic inspection finding → remediated and closed
Affected-training evidence finding → accepted, still unresolved
```

Negative regressions test:

1. insufficient adverse quorum;
2. missing governance attestation;
3. remediation owner attempting to verify their own closure;
4. unreviewed remediation evidence;
5. conflicting votes without reconciliation.

See `docs/loto-v0.7-validation.md`.

## Earlier regression runners

```bash
python skills/ontology-engineer/scripts/run_loto_evaluation_regressions.py
python skills/ontology-engineer/scripts/run_loto_ingestion_regressions.py
python skills/ontology-engineer/scripts/run_loto_review_regressions.py
```

## Important boundary

The bundled LOTO data and requirement catalog are modeling fixtures, not a substitute for current legal analysis. Real-world use requires current authoritative regulatory sources, site-specific applicability, current reviewed evidence, qualified reviewers, and whatever organizational governance policy actually applies.

The LLM may read, extract, normalize, propose, and explain. It must not invent reviewer identities, qualifications, votes, attestations, quorum, remediation evidence, or closure authority.

## CI note

GitHub Actions has previously created jobs for this repository without executing workflow steps. Local regression runners remain the repeatable validation path until hosted Actions actually executes successfully.

## Next directions

The next major choices are:

- strengthen enterprise governance with authenticated identities, delegated authority, conflict-of-interest declarations, durable attestations, escalation/deadline workflows, and historical governance-run reconciliation;
- or move into **Phase 2 formal semantics**: RDF/Turtle, SHACL, JSON-LD, and property-graph mappings;
- or expand the EH&S ontology into another domain such as HazCom or machine guarding.
