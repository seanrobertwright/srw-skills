# LOTO Vertical Slice v0.5 — Evidence Ingestion

## Goal

Connect real source material to the ontology/evaluation pipeline without allowing document extraction to masquerade as verification.

v0.5 turns this:

```text
PDF / DOCX / XLSX / export / search result
```

into:

```text
SourceArtifact
  -> Evidence
      -> EvidenceFragment
  -> candidate domain entities
  -> candidate assertions
  -> EvidenceCollection
  -> computed ObligationAssessment
```

The output can then be consumed by the v0.4 evaluation engine and the v0.3 human-review/final-conclusion gates.

## Architectural flow

```text
Source systems / files
        |
        v
Claude / Codex / parser
        |
        v
Normalized ingestion manifest
        |
        v
ingest_evidence.py
        |
        +---- SourceArtifact
        +---- Evidence
        +---- EvidenceFragment
        +---- EvidenceCollection
        +---- candidate entities
        +---- candidate assertions
        +---- computed assessment requests
        |
        v
evaluate_obligations.py
        |
        v
Candidate conclusion
        |
        v
Qualified human review
        |
        v
ComplianceConclusion
```

## Non-negotiable epistemic boundary

Ingestion never creates verified facts.

Every generated semantic assertion is:

```yaml
assertion_method: extracted
verification_state: not_verified
```

Extraction confidence is preserved separately and cannot substitute for verification.

## Evidence completeness

The most consequential v0.5 decision is that evidence completeness belongs to the **acquisition process**, not the LLM.

A document reader can know what it extracted from the files it received. It generally cannot know whether the supplied files are the complete evidence population.

Therefore v0.5 distinguishes acquisition methods.

### Exhaustiveness-capable methods

A bounded collection may become `complete` when acquired through:

- controlled document revision;
- complete source-system export;
- authoritative register snapshot;
- explicitly enumerated complete file set.

The collection must also record the bounded scope and basis for completeness.

### Non-exhaustive methods

These are always treated as partial:

- semantic search;
- RAG retrieval;
- keyword search;
- generic search results;
- ad-hoc uploads;
- samples.

This prevents `no result returned` from becoming `record does not exist`.

## Demonstration scenario

The fictional v0.5 manifest contains three acquisition paths.

### Controlled procedure revision

`LOTO-COATER-002 Rev 4` is supplied as the full active controlled revision.

Computed collection coverage:

```text
complete
```

Its normalized procedure sections contain verification but do not contain a stored-energy-control section.

### Training semantic search

A semantic search returns Jane Technician's authorized-employee training record but no Bob Operator record.

Although the manifest deliberately requests `complete`, ingestion must compute:

```text
partial
```

Therefore Jane's positive record may still support her scoped assessment, while Bob's missing result remains `partial / undetermined`.

### Periodic-inspection register

An authoritative bounded register snapshot contains the only inspection record through the assessment date.

Computed collection coverage:

```text
complete
```

Because the record is older than the configured interval, the evaluation layer may produce an adverse candidate for the scoped annual-inspection obligation. Human review is still required before any final conclusion.

## First-class source objects

### SourceArtifact

Represents a bounded file/export/record supplied to extraction.

Typical properties:

- document ID;
- type;
- revision;
- effective date;
- retrieval date;
- URI;
- SHA-256;
- EvidenceCollection membership.

### EvidenceFragment

Represents a page/section/row/cell-addressable fragment.

It preserves normalized claims and values without requiring the ontology to store the complete source text.

### ExtractionRun

Captures the extraction execution:

- date;
- extractor/model/tool;
- extractor version;
- manifest version;
- review state.

## Entity extraction

v0.5 can create candidate domain entities such as:

- `TrainingRecord`;
- `PeriodicInspection`;
- later: procedures, equipment, employees, chemicals, permits, audit findings, incidents, and controls.

Candidate entity properties include the source document, source locator, extraction confidence, and `ingestion_state: candidate`.

## Assertion extraction

Candidate relationships are represented as normal ontology assertions with strong epistemic marking.

Example:

```text
EMP-JANE
  -- has_training_record -->
TRN5-JANE-2026
```

but the assertion remains `extracted / not_verified`.

## Why a manifest instead of direct LLM writes

A structured intermediate manifest provides:

1. schema validation before ontology mutation;
2. repeatable ingestion;
3. provenance preservation;
4. separation between extraction and semantic promotion;
5. an auditable record of collection completeness assumptions;
6. compatibility with non-LLM extractors later.

This means a future SharePoint connector, network-drive crawler, training-system export, or database adapter can emit the same manifest format without changing ontology semantics.

## Acceptance criteria

v0.5 is successful when the regression proves:

1. the controlled procedure collection becomes `complete`;
2. semantic-search results are downgraded to `partial`;
3. the authoritative inspection register becomes `complete`;
4. all generated assertions remain extracted/not-verified;
5. all evidence fragments preserve source locators;
6. no final ComplianceConclusion is produced by ingestion;
7. the v0.4 evaluator can consume the generated overlay;
8. Jane evaluates `applicable / sufficient / appears_satisfied`;
9. Bob evaluates `applicable / partial / undetermined`;
10. the annual inspection evaluates `applicable / sufficient / appears_not_satisfied`;
11. stored-energy control evaluates `applicable / sufficient / appears_not_satisfied`;
12. verification of isolation evaluates `applicable / sufficient / appears_satisfied`;
13. the generated ontology passes structural validation with zero errors and warnings.

## Deferred work

v0.5 does not yet attempt to:

- parse every binary document type itself;
- perform OCR as a default path;
- automatically resolve duplicate extracted entities;
- promote extracted facts to verified facts;
- materialize evaluator results into a reviewed overlay;
- connect directly to SharePoint, network drives, LMS systems, or EHS platforms.

Those are later adapters/workflows built on this ingestion contract.
