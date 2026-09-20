# Evidence Ingestion

Use this reference when converting source documents, exports, spreadsheets, records, or retrieval results into ontology evidence.

## Architectural boundary

Evidence ingestion has three distinct stages:

```text
Source files / records
        |
        v
Document reader / extractor
(Claude, Codex, parser, OCR only if required)
        |
        v
Normalized ingestion manifest
        |
        v
ingest_evidence.py
        |
        v
Evidence + EvidenceCollection
+ EvidenceFragment
+ candidate entities/assertions
        |
        v
evaluate_obligations.py
        |
        v
Candidate assessment
        |
        v
Human review
        |
        v
Final conclusion
```

Do not collapse extraction, verification, evaluation, and review into one LLM step.

## Core ingestion rule

Everything extracted from source material is a **candidate** until reviewed or otherwise verified.

Generated semantic assertions must use:

```yaml
assertion_method: extracted
verification_state: not_verified
```

An extraction confidence score is not a verification state.

## Source provenance

Every source document should preserve, when available:

- stable document ID;
- title;
- document type;
- revision/version;
- effective date;
- retrieval date;
- source URI or repository locator;
- cryptographic digest such as SHA-256;
- authority level;
- collection/acquisition context.

The ingestion layer represents the source as `SourceArtifact` and the derived candidate evidence as `Evidence`.

## Addressable fragments

Important extracted claims should retain a source locator through `EvidenceFragment`.

Useful locators include:

- PDF page + section heading;
- DOCX heading + paragraph identifier;
- spreadsheet sheet + row/cell range;
- database/export record ID;
- controlled-document section number;
- source-system object ID.

Example:

```yaml
fragments:
  - id: FRAG-PROC-VERIFY
    locator: section 3.4
    page: 3
    section: verification
    heading: Verification
    normalized_claim: Isolation is verified before servicing begins.
    confidence: 0.98
```

Avoid copying large source passages into the ontology. Preserve the locator, normalized claim/value, and a digest where useful; retrieve the original source when a reviewer needs context.

## EvidenceCollection completeness

Absence is only meaningful inside a bounded evidence scope.

`EvidenceCollection.coverage` is computed by ingestion as one of:

- `complete`
- `partial`
- `unknown`
- `conflicting`

### Methods that may establish complete coverage

v0.5 allows `complete` only for bounded scopes acquired through:

- `controlled_document_revision`
- `complete_export`
- `authoritative_register_snapshot`
- `explicit_complete_file_set`

A complete claim also requires:

- a non-empty `bounded_scope`;
- a non-empty `coverage_basis`;
- expected/received counts to agree when both are supplied.

### Methods that are always non-exhaustive

These methods are automatically downgraded from requested `complete` coverage:

- `semantic_search`
- `keyword_search`
- `rag_retrieval`
- `search_results`
- `ad_hoc_upload`
- `sample`

A RAG or search pipeline returning zero additional records does **not** prove that no additional records exist.

## Manifest contract

Use `assets/templates/evidence-ingestion-manifest.yaml` as the starting structure.

A manifest contains:

```text
ingestion
collections
  -> bounded acquisition scopes
documents
  -> source artifacts + evidence + fragments
entities
  -> candidate domain instances extracted from sources
facts
  -> candidate graph assertions
assessments
  -> computed ObligationAssessment requests
```

### Collections

Each collection records the evidence-acquisition process, not merely the documents found.

Required fields for a strong bounded collection include:

```yaml
id: COL-...
requested_coverage: complete | partial | unknown
acquisition_method: controlled_document_revision | complete_export | ...
bounded_scope: ...
coverage_basis: ...
expected_item_count: ...
received_item_count: ...
source_system: ...
coverage_asserted_by: ...
```

### Documents

Each document may provide normalized evidence properties used by evaluation profiles:

```yaml
evidence_type: procedure_index
evidence_properties:
  document_sections:
    - shutdown
    - isolation
    - verification
```

Normalized values should be traceable to fragments.

### Candidate entities

Use `entities` when a source establishes a candidate domain object such as a training record or inspection record:

```yaml
entities:
  - id: INSP-EXTRACTED-001
    type: PeriodicInspection
    source_document_id: DOC-001
    source_locator: record header
    confidence: 0.97
    properties:
      inspection_date: '2026-01-15'
      certification_complete: true
```

The generated entity receives `ingestion_state: candidate`.

### Candidate facts

Use `facts` to connect known or candidate entities:

```yaml
facts:
  - id: FACT-001
    subject: PROC-001
    predicate: inspected_by
    object: INSP-EXTRACTED-001
    source_document_id: DOC-001
    source_locator: record header
    confidence: 0.97
```

The ingestion engine will not promote the assertion to verified.

## CLI

```bash
python scripts/ingest_evidence.py \
  examples/loto/ingestion-manifest-v0.5.yaml \
  --base examples/loto/ontology-v0.4-evaluation.yaml \
  --output examples/loto/generated-v0.5-overlay.yaml \
  --report ingestion-report.json
```

Then evaluate the generated overlay:

```bash
python scripts/evaluate_obligations.py \
  examples/loto/generated-v0.5-overlay.yaml \
  examples/loto/evaluation-policy-v0.4.yaml
```

Run the bundled end-to-end regression:

```bash
python scripts/run_loto_ingestion_regressions.py
```

## LLM responsibilities

Claude/Codex may:

- identify source type and revision;
- extract candidate entities, values, and relationships;
- normalize sections and controlled terms;
- create page/section/row/cell locators;
- assign extraction confidence;
- propose the bounded scope and acquisition metadata.

Claude/Codex must not:

- mark an extracted assertion `verified`;
- declare a search/RAG result set complete;
- silently merge conflicting records;
- infer that a missing record means the underlying action never occurred;
- create a final compliance conclusion during ingestion.

## Human-review boundary

Verification or promotion should happen in a separate reviewed overlay. Preserve the extraction layer unchanged so the system can always reconstruct:

```text
what the source said
-> what the extractor proposed
-> what deterministic evaluation computed
-> what the reviewer accepted
```
