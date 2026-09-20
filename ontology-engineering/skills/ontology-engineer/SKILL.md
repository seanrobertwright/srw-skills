---
name: ontology-engineer
description: This skill should be used when the user asks to "create an ontology", "build an ontology", "design a knowledge graph schema", "define classes and relationships", "model a domain for AI", "extract an ontology from documents", "ingest evidence into an ontology", "review or promote extracted ontology facts", "govern reviewed conclusions", "manage finding remediation or closure", "extend or review an ontology", "create competency questions", "define ontology validation rules", or convert domain knowledge into a structured semantic model for Claude, Codex, RAG, knowledge graphs, RDF/OWL, SHACL, or other AI systems.
---

# Ontology Engineer

Build ontologies as testable semantic models, not as vocabulary dumps. Start from the decisions and questions the ontology must support, then define concepts, relations, constraints, provenance, examples, validation, review, and governance evidence.

## Core Principles

1. **Scope before taxonomy.** Define the domain boundary, users, decisions, and excluded concerns before inventing classes.
2. **Competency questions before classes.** Treat the questions the system must answer as executable requirements for the ontology.
3. **Relationships are first-class.** Prefer meaningful predicates over deep class hierarchies.
4. **Separate schema from instances.** Keep class/predicate definitions distinct from real-world entities and assertions.
5. **Separate fact from inference.** Mark whether a statement is observed, sourced, asserted, inferred, or unknown.
6. **Preserve provenance.** Important assertions must point to their source, version, date, and authority when available.
7. **Do not equate missing evidence with falsehood.** Use explicit states such as `verified`, `not_verified`, `unknown`, `not_applicable`, and `conflicting` where the domain requires them.
8. **Use stable identifiers.** Give important concepts, predicates, requirements, instances, and rules machine-stable IDs independent of display labels.
9. **Model only what earns its keep.** Every class, predicate, and constraint should help answer a competency question, support validation, enable retrieval, or improve interoperability.
10. **Validate with examples.** Instantiate a small vertical slice and test the competency questions before expanding the ontology.
11. **Compute consequential states when possible.** Prefer versioned applicability/evidence policy and deterministic evaluation over manually assigning high-impact assessment states.
12. **Extraction is not verification.** Source-document extraction creates candidate evidence/entities/assertions. Preserve the extraction layer and require an explicit review/promotion step before treating extracted claims as verified.
13. **Review is append-only.** Do not edit extraction history to represent review. Materialize a separate reviewed projection with qualified reviewer decisions and source lineage.
14. **Governance is separate from qualified review.** A qualified reviewer-level conclusion is not automatically an organization-level governed conclusion when policy requires quorum, role composition, independence, attestation, or reconciliation.

## Operating Modes

Select the smallest mode that satisfies the request:

- **Create** — design a new ontology from a domain or problem statement.
- **Extend** — add concepts, relationships, rules, or source material to an existing ontology without breaking established semantics.
- **Review** — find ambiguity, duplication, invalid hierarchy, weak predicates, provenance gaps, or competency-question coverage gaps.
- **Extract** — derive candidate concepts and assertions from supplied documents while preserving source citations and uncertainty.
- **Ingest** — convert normalized extraction results into provenance-backed Evidence, EvidenceCollection, EvidenceFragment, candidate entities/assertions, and computed-assessment requests.
- **Evaluate** — compute scoped applicability, evidence sufficiency, and candidate conclusions from ontology facts plus declarative evaluation policy.
- **Materialize Review** — apply qualified accept/reject/correct/approve decisions to create a separate reviewed projection and reviewer-level conclusions only after recomputation.
- **Govern** — apply organizational quorum, segregation-of-duties, attestation, reconciliation, remediation, and finding-closure policy to reviewed state.
- **Formalize** — map a validated conceptual model into RDF/OWL, SKOS, SHACL, JSON-LD, a property graph, or another requested representation.
- **Instantiate** — populate the ontology with example or operational data and test it against competency questions.

## Workflow

### 1. Establish the ontology charter

Capture or infer:

- Domain and subdomain
- Primary users or agents
- Decisions/questions the ontology must support
- In-scope and out-of-scope concepts
- Authoritative and non-authoritative source types
- Intended runtime: prompt context, RAG, graph database, rules engine, RDF/OWL, SHACL, analytics, or mixed
- Required level of formality

If important information is missing, ask only questions that materially change the model. When a productive vertical slice can be built with reasonable assumptions, state those assumptions and proceed.

Use `assets/templates/ontology-project.yaml` when creating a persistent ontology project.

### 2. Write competency questions

Create 5–15 concrete questions before defining the schema. Each question should be answerable from explicit ontology content or should reveal a deliberate external-data dependency.

Good competency questions:

- "Which hazardous energy sources must be controlled before Task X on Equipment Y?"
- "Which controls satisfy Requirement R, and what evidence verifies them?"
- "Which systems depend on Component C through at most two relationship hops?"

Weak competency questions:

- "What do we know about safety?"
- "Tell me everything about this domain."

For each competency question, record:

- ID
- Question
- Required concepts
- Required predicates
- Required evidence or source type
- Expected answer shape
- Pass/fail test or acceptance criterion

### 3. Build the concept inventory

Extract candidate nouns and normalize them into concepts. For each candidate:

- Decide whether it is a **class**, **instance**, **attribute/value**, **controlled term**, **event**, **document/source**, or **requirement/rule**.
- Define a preferred label and concise semantic definition.
- Record synonyms separately from the canonical identifier.
- Avoid creating a class merely because a noun appears in source text.
- Prefer composition and relationships over deep subclass trees.

Read `references/modeling-rules.md` for classification patterns and anti-patterns.

### 4. Define predicates and cardinality

Define relationships explicitly with:

- Stable predicate ID
- Human label
- Meaning
- Domain class(es)
- Range class(es) or value type
- Cardinality when justified
- Inverse predicate when useful
- Directionality
- Temporal qualification when relevant

Favor precise predicates such as `controlled_by`, `requires_training`, `applies_to`, or `verified_by` over vague predicates such as `related_to`.

### 5. Model constraints and validation rules

Turn important domain expectations into machine-checkable rules where possible. Distinguish:

- **Structural constraints** — required fields, allowed values, domain/range, cardinality
- **Semantic constraints** — incompatible states, valid relation combinations
- **Completeness rules** — required supporting relations/evidence for a declared state
- **Business/compliance rules** — domain-specific conditions that generate findings
- **Temporal rules** — expiration, supersession, review intervals, valid-from/to

Do not encode a rule merely because it is common practice. Tie normative rules to an explicit source or project policy.

Read `references/validation.md` before creating high-impact rules.

### 6. Add provenance and epistemic state

For important assertions capture, where available:

- `source_id`
- source type and title
- source locator (section, page, URL, record ID, etc.)
- version/revision
- publication/effective/retrieval date as relevant
- authority level
- assertion method (`observed`, `extracted`, `human_asserted`, `inferred`)
- confidence when extraction or inference is probabilistic
- verification state

Use `references/provenance-and-uncertainty.md` for the evidence model.

### 7. Ingest operational source evidence when documents/records are supplied

Do not let a document-reading step write verified ontology facts directly.

Use this sequence:

1. read/extract the supplied source material;
2. create a normalized ingestion manifest using `assets/templates/evidence-ingestion-manifest.yaml`;
3. preserve document ID, revision, retrieval date, URI/digest, and addressable page/section/row/cell locators;
4. record how each EvidenceCollection was acquired and what bounded scope it represents;
5. do **not** claim `complete` evidence coverage from semantic search, RAG retrieval, keyword search, samples, or ad-hoc uploads;
6. represent extracted domain objects as candidate entities;
7. represent extracted relationships as candidate facts;
8. run `scripts/ingest_evidence.py` to create the ontology overlay;
9. keep every generated semantic assertion `extracted / not_verified`;
10. run evaluation/validation after ingestion rather than promoting results directly.

Read `references/evidence-ingestion.md` before operational evidence ingestion.

A bounded controlled revision, complete export, authoritative register snapshot, or explicit complete file set may support `EvidenceCollection.coverage: complete` only when the bounded scope and coverage basis are recorded and any expected/received counts agree.

### 8. Create a vertical-slice instance dataset

Instantiate the smallest scenario that exercises the important relationships. Deliberately include at least one incomplete, unknown, conflicting, or invalid case so the validation behavior can be demonstrated.

Keep fictional demonstration data clearly labeled as fictional.

### 9. Validate

Validate in this order:

1. IDs and references resolve.
2. Classes and predicates have definitions.
3. Predicate domain/range usage is coherent.
4. Required cardinalities and constraints are satisfied or intentionally produce findings.
5. Synonyms do not create duplicate canonical concepts.
6. Important assertions have sufficient provenance.
7. Every competency question has a traceable path through the model.
8. Example data produces the expected answer/findings.

Run `scripts/validate_ontology.py <ontology.yaml>` for the portable YAML model when possible.

### 10. Evaluate applicability and evidence when the domain uses obligation assessments

For high-impact obligation/compliance models, do not manually promote `pending` or `unknown` states merely because an LLM found a related document.

Instead:

1. define versioned applicability rules;
2. define evidence profiles with machine-checkable criteria;
3. bound the searched evidence with `EvidenceCollection` and explicit completeness/provenance;
4. run `scripts/evaluate_obligations.py <ontology.yaml> <policy.yaml>`;
5. preserve the criterion-level reasoning trace;
6. treat the result as a **candidate** conclusion only;
7. require the configured human-review gate before any reviewer-level high-impact conclusion.

Read `references/evaluation-engine.md` and `references/obligation-assessment.md` before creating or interpreting these states.

A failed evidence criterion may support an adverse candidate only when the assessed evidence scope is explicitly complete. Missing applicability facts remain `unknown`; they do not establish `not_applicable`.

### 11. Materialize qualified reviewed state when candidates need promotion

Do not edit an extraction overlay to mark candidate facts verified.

Use this sequence:

1. keep the ingestion overlay and pre-review evaluation immutable;
2. read the applicable review policy;
3. create a review manifest with `assets/templates/review-manifest.yaml`;
4. record actual reviewer identity, required qualifications, validity dates, and qualification basis supplied by the user/system;
5. use explicit decisions: `accept`, `reject`, `correct`, `approve`, `needs_more_evidence`, or a permitted evidence-scope downgrade;
6. never invent reviewer identity, qualifications, or delegated authority;
7. run `scripts/materialize_reviewed_state.py` with the ingestion overlay, pre-review evaluation, evaluation policy, review manifest, and review policy;
8. ensure the reviewed projection imports the stable base ontology rather than the raw ingestion overlay;
9. recompute obligation assessments on the reviewed projection before finalizing any approved reviewer-level conclusion;
10. validate the reviewed projection structurally;
11. report any pre-review versus reviewed-state drift.

Read `references/reviewed-state.md` before operational fact promotion or compliance approval.

A reviewer may downgrade evidence completeness but must not upgrade it. A rejected or `needs_more_evidence` assessment must not produce a reviewer-level `ComplianceConclusion`.

### 12. Apply organizational governance when policy requires it

Do not equate a qualified reviewer-level `ComplianceConclusion` with an organization-level governed disposition when enterprise policy requires additional controls.

Use this sequence:

1. read the applicable governance policy;
2. create a governance manifest using `assets/templates/governance-manifest.yaml`;
3. use only actual reviewer identities, roles, qualifications, votes, and attestations supplied by the user/system;
4. never manufacture quorum or fill missing votes on behalf of reviewers;
5. apply conclusion-specific quorum, required-role, and independence rules;
6. preserve conflicting qualified votes rather than silently resolving them;
7. require a separately qualified reconciliation record when policy requires conflict resolution;
8. keep finding remediation ownership separate from closure verification when segregation of duties is configured;
9. require remediation evidence to already exist as reviewed/accepted evidence with source provenance;
10. run `scripts/apply_governance.py` to create an append-only governance overlay;
11. validate the governance overlay structurally and report pending, contested, deferred, governed, remediated, and closed states separately.

Read `references/governance-workflows.md` before organizational approval, finding remediation, or closure work.

Governance must not upgrade unreviewed evidence, invent authority, suppress dissent, or rewrite the v0.6 reviewed projection.

### 13. Report coverage before expanding

Before adding more domain breadth, produce:

- Competency-question coverage
- Validation errors
- Warnings and unknowns
- Modeling decisions
- Open assumptions
- Evidence acquisition/completeness assumptions when ingestion was used
- Computed applicability/evidence state and reasoning traces when evaluation policy exists
- Reviewed-state decisions, reviewer qualification scope, and recomputation drift when review materialization was used
- Governance quorum, role-composition, independence, attestation, reconciliation, remediation, and closure state when governance was used
- Recommended next vertical slice

Only formalize into OWL/SHACL/RDF or a graph database after the conceptual model passes the intended questions unless the user explicitly requests formalization earlier.

## Default Deliverables

For a new ontology project, create or propose this structure:

```text
ontology/
├── ontology.yaml
├── competency-questions.md
├── decisions.md
├── validation-report.md
├── sources.yaml
└── examples/
```

For an ontology that ingests operational evidence, also create or propose:

```text
evidence-ingestion-manifest.yaml
ingestion-report.json
```

For an ontology that computes high-impact obligation states, also create or propose:

```text
evaluation-policy.yaml
evaluation-report.json
```

For reviewed operational state, additionally create or propose:

```text
review-policy.yaml
review-manifest.yaml
review-report.json
reviewed-ontology.yaml
```

For organizational governance, additionally create or propose:

```text
governance-policy.yaml
governance-manifest.yaml
governance-report.json
governed-ontology.yaml
```

When the user wants formal semantic-web artifacts, additionally produce the requested subset of:

```text
ontology.ttl
shapes.ttl
vocabulary.ttl
context.jsonld
```

When the user wants a property graph, additionally define node labels, edge types, constraints/indexes, and import mappings.

## Output Contract

For each substantive ontology result, make clear:

- **What was modeled**
- **Why each major concept/relationship exists**
- **Which competency question it supports**
- **What is sourced vs extracted vs inferred vs verified**
- **What remains unknown or unresolved**
- **How the evidence collection was acquired and whether absence is meaningful**
- **What validation was performed**
- **What was computed by policy versus approved by a qualified reviewer**
- **Whether review changed facts/evidence scope and triggered recomputation**
- **Whether a reviewer-level conclusion is also organization-governed, and which quorum/independence/attestation rules were satisfied**

Never present an extracted or inferred compliance, safety, legal, medical, financial, or other high-impact conclusion as a verified or governed fact without the required evidence, provenance, deterministic gates, review, and governance required by project policy.

## Domain Packs

Use domain-specific references only when relevant.

- For EH&S / occupational safety / LOTO ontology work, read `references/ehs-loto.md`, `references/obligation-assessment.md`, `references/evaluation-engine.md`, `references/evidence-ingestion.md`, `references/reviewed-state.md`, and `references/governance-workflows.md`, then inspect the current LOTO examples.

Treat bundled examples as modeling patterns, not authoritative legal advice. Verify current laws, standards, and regulatory text from authoritative sources when the user's task depends on current requirements.

## Additional Resources

- `references/modeling-rules.md` — class, instance, predicate, hierarchy, terminology, temporal modeling patterns
- `references/provenance-and-uncertainty.md` — source, evidence, confidence, unknown, conflicting information
- `references/validation.md` — ontology QA and rule design
- `references/obligation-assessment.md` — applicability, evidence sufficiency, human review, reviewer-level conclusion gates
- `references/evaluation-engine.md` — computed applicability/evidence policy, evidence completeness, aggregation semantics
- `references/evidence-ingestion.md` — extraction manifests, EvidenceCollection coverage, EvidenceFragment provenance, candidate facts/entities
- `references/reviewed-state.md` — reviewer qualifications, append-only reviewed projections, promotion/correction/rejection, recomputation, supersession
- `references/governance-workflows.md` — quorum, segregation of duties, attestations, conflict reconciliation, remediation evidence, and finding closure
- `references/output-formats.md` — when to use YAML, JSON-LD, RDF/OWL, SHACL, or property graphs
