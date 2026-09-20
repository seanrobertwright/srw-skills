# Reviewed-State Materialization

Use this reference when extracted ontology content or computed obligation assessments must become an authoritative **reviewed internal state**.

## Purpose

The ontology project keeps four layers separate:

```text
Source material
    ↓
Extraction layer
    ↓
Computed evaluation layer
    ↓
Qualified review layer
    ↓
Reviewed projection / final conclusion
```

The reviewed layer is not an edit of the extraction layer. It is a new append-only projection whose lineage points back to the immutable source artifacts, extraction run, and evaluation report.

## Core invariants

1. **Do not mutate extraction output.** Accepted, rejected, and corrected facts remain traceable to the original extracted candidates.
2. **Do not import rejected facts into the reviewed projection.** The reviewed projection imports the stable base ontology, not the raw ingestion overlay.
3. **A human identity is not enough.** The reviewer must hold the qualification required by review policy on the review date.
4. **Corrections create reviewed state; they do not rewrite history.** The extracted candidate remains unchanged in its source overlay.
5. **Re-evaluate after review changes.** If a reviewer changes evidence scope, entity properties, or semantic assertions, recompute the obligation assessment before finalizing it.
6. **Evidence completeness can be downgraded, not upgraded.** Review cannot turn a partial search/RAG result into a complete population.
7. **Final compliance conclusions remain gated.** An approved final `compliant` or `noncompliant` conclusion must satisfy the configured applicability/evidence gate after reviewed-state recomputation.

## Review policy

Review authority is versioned separately from the manifest.

Typical qualification scopes:

```yaml
required_qualifications:
  evidence_collection: evidence_scope_reviewer
  extracted_entity: domain_reviewer
  extracted_assertion: domain_reviewer
  obligation_assessment: compliance_reviewer
  supersession: document_control_reviewer
```

A qualification should normally include:

- stable qualification code;
- status;
- valid-from date;
- valid-until date when applicable;
- basis or authorization source.

The materializer checks qualification status and date validity before promoting the related decision.

## Review decisions

### Evidence collection

Allowed actions:

- `accept`
- `reject`
- `downgrade`

`downgrade` requires a `coverage_override` such as `partial` or `unknown`.

Never allow review to upgrade a collection from partial/unknown to complete. Completeness comes from a bounded acquisition process, not reviewer preference.

### Extracted entity

Allowed actions:

- `accept`
- `reject`
- `correct`

Accepted/corrected entities are copied into the reviewed projection with the same domain identifier and explicit review metadata. A correction changes the projected property value while retaining `source_candidate_id`, review decision ID, reviewer, and date.

### Extracted assertion

Allowed actions:

- `accept`
- `reject`
- `correct`

Accepted/corrected assertions are materialized as **new** assertions:

```yaml
assertion_method: human_asserted
verification_state: verified
review_decision_id: RD-...
derived_from_assertion_id: ING-...
derived_from_source_id: SRC-...
```

The source extracted assertion is never overwritten.

Evidence plumbing such as `contains_evidence`, `extracted_from`, `has_fragment`, and `produced_by` is reviewed through the collection decision rather than one assertion at a time.

### Obligation assessment

Allowed actions:

- `approve`
- `reject`
- `needs_more_evidence`

The materializer first creates a provisional reviewed projection and then reruns the deterministic evaluation engine against that projection.

Only the **recomputed reviewed result** may be finalized.

Example:

```text
Pre-review:
  evidence scope = complete
  candidate = appears_not_satisfied

Reviewer downgrades scope to partial

Reviewed recomputation:
  evidence = partial
  candidate = undetermined

Attempted approval of old adverse candidate
  → BLOCKED
```

This prevents stale evaluation output from surviving a material review correction.

## HumanReview and ComplianceConclusion

For an approved assessment, v0.6 materializes the existing v0.3 review/conclusion objects:

```text
ObligationAssessment
    ↓ has_review
HumanReview
    ↓ results_in
ComplianceConclusion
```

Typical mapping:

| Reviewed candidate | Applicability | Evidence | Final state |
|---|---|---|---|
| `appears_satisfied` | applicable | sufficient | `compliant` |
| `appears_not_satisfied` | applicable | sufficient | `noncompliant` |
| `not_applicable` | not_applicable | not_required | `not_applicable` |
| `undetermined` | any | any | no final approval |

A `reject` or `needs_more_evidence` review creates a `HumanReview` record but no final compliance conclusion.

## Reviewed projection

The reviewed projection deliberately **does not import the raw ingestion overlay**.

Instead it:

1. imports the stable base ontology used by the ingestion overlay;
2. copies accepted evidence infrastructure;
3. copies accepted/corrected domain entities;
4. materializes accepted/corrected semantic assertions as human-asserted/verified statements;
5. recreates assessment scope/configuration;
6. reruns deterministic evaluation;
7. records qualified review decisions;
8. creates final conclusions only when policy gates pass.

This design prevents a rejected extracted assertion from remaining reachable simply because the raw ingestion overlay was imported.

## Lineage hashes

The reviewed projection records SHA-256 hashes of:

- ingestion overlay;
- pre-review evaluation report;
- evaluation policy;
- review manifest;
- review policy.

These hashes provide evidence that the reviewed state was derived from specific immutable inputs.

## Supersession

A reviewed state may record that a current controlled object supersedes an earlier revision.

When both revisions are modeled, use a `supersedes` relationship.

When the prior revision is external or intentionally not loaded, use a `SupersessionRecord` containing:

- replacement object ID;
- prior external ID;
- prior URI/location;
- reviewer;
- review date;
- rationale.

Do not delete the prior source from external recordkeeping systems merely because it is superseded in the active reviewed state.

## Claude/Codex workflow

When asked to review extracted ontology content:

1. Read the immutable ingestion overlay and evaluation report.
2. Read the applicable review policy.
3. Create a review manifest using `assets/templates/review-manifest.yaml`.
4. Record the actual reviewer identity and qualification basis supplied by the user/system; do not invent reviewer qualifications for operational use.
5. Use `accept`, `reject`, `correct`, `approve`, or `needs_more_evidence` explicitly.
6. Run `scripts/materialize_reviewed_state.py`.
7. Run structural validation on the generated reviewed projection.
8. Report any recomputation drift between pre-review and reviewed states.
9. Do not manually edit the ingestion overlay to make the review pass.

## Boundary with the LLM

The LLM may help:

- prepare a review manifest;
- compare extracted claims to source fragments;
- explain why a review gate failed;
- propose corrections for a qualified reviewer to approve;
- explain final reviewed conclusions.

The LLM must not:

- impersonate a qualified reviewer;
- invent qualifications or authorization;
- silently promote an extracted assertion to verified;
- upgrade evidence completeness;
- approve a stale pre-review conclusion after the reviewed projection changed;
- rewrite the immutable extraction/evaluation layers.
