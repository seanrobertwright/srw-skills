#!/usr/bin/env python3
"""Convert a structured extraction manifest into a provenance-safe ontology overlay.

The extractor (Claude, Codex, or another tool) reads source files and emits the
normalized manifest. This script performs deterministic ingestion only.

Safety invariants:
- every generated assertion is `assertion_method: extracted`;
- every generated assertion is `verification_state: not_verified`;
- search/RAG/ad-hoc retrieval can never claim complete evidence coverage;
- complete coverage requires a bounded scope and an exhaustiveness-capable method;
- declared collection counts must agree with the artifacts actually ingested;
- every EvidenceFragment must retain an addressable source locator;
- ingestion never creates final ComplianceConclusion objects.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required. Install with: python -m pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)

SAFE_COMPLETE_METHODS = {
    "controlled_document_revision",
    "complete_export",
    "authoritative_register_snapshot",
    "explicit_complete_file_set",
}
NON_EXHAUSTIVE_METHODS = {
    "semantic_search", "keyword_search", "rag_retrieval", "search_results",
    "ad_hoc_upload", "sample",
}


def load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def dump_yaml(data: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)


def slug(value: str) -> str:
    text = "".join(ch if ch.isalnum() else "-" for ch in str(value).upper())
    return "-".join(filter(None, text.split("-")))[:80]


def stable_id(prefix: str, *parts: str) -> str:
    digest = hashlib.sha1("|".join(map(str, parts)).encode("utf-8")).hexdigest()[:10].upper()
    return f"{prefix}-{digest}"


def source_id(doc_id: str) -> str:
    return f"SRC-{slug(doc_id)}"


def extracted_assertion(source: str, subject: str, predicate: str, obj: str, *, aid=None, confidence=None, locator=None) -> dict:
    item = {
        "id": aid or stable_id("ING-A", source, subject, predicate, obj),
        "subject": subject,
        "predicate": predicate,
        "object": obj,
        "assertion_method": "extracted",
        "verification_state": "not_verified",
        "source_id": source,
    }
    if confidence is not None:
        item["confidence"] = confidence
    if locator:
        item["source_locator"] = locator
    return item


def compute_coverage(collection: dict, actual_count: int) -> tuple[str, list[str]]:
    requested = collection.get("requested_coverage", "unknown")
    method = collection.get("acquisition_method", "unknown")
    notes: list[str] = []

    if method in NON_EXHAUSTIVE_METHODS:
        if requested == "complete":
            notes.append(f"downgraded requested complete coverage because {method} is non-exhaustive")
        return "partial", notes

    if requested != "complete":
        if requested in {"partial", "unknown", "conflicting"}:
            return requested, notes
        notes.append(f"unsupported requested_coverage {requested!r}; using unknown")
        return "unknown", notes

    if method not in SAFE_COMPLETE_METHODS:
        notes.append(f"complete coverage rejected because acquisition_method {method!r} is not approved")
        return "unknown", notes
    if not (collection.get("bounded_scope") or "").strip():
        notes.append("complete coverage rejected because bounded_scope is missing")
        return "unknown", notes
    if not (collection.get("coverage_basis") or "").strip():
        notes.append("complete coverage rejected because coverage_basis is missing")
        return "unknown", notes
    if actual_count <= 0:
        notes.append("complete coverage rejected because no source artifacts were actually ingested")
        return "unknown", notes

    expected = collection.get("expected_item_count")
    received = collection.get("received_item_count")
    if received is not None and int(received) != actual_count:
        notes.append(f"complete coverage rejected because received_item_count={received} but actual ingested document count={actual_count}")
        return "partial", notes
    if expected is not None and int(expected) != actual_count:
        notes.append(f"complete coverage rejected because expected_item_count={expected} but actual ingested document count={actual_count}")
        return "partial", notes
    return "complete", notes


def has_fragment_locator(fragment: dict) -> bool:
    return any(fragment.get(key) not in (None, "") for key in ("locator", "page", "section", "row", "cell_range"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--report", type=Path)
    args = ap.parse_args()

    manifest = load_yaml(args.manifest)
    meta = manifest.get("ingestion") or {}
    run_id = meta.get("id") or stable_id("RUN", args.manifest.name)
    run_sid = f"SRC-{slug(run_id)}"
    run_date = meta.get("run_date")
    extractor = meta.get("extractor", "unspecified")
    warnings: list[str] = []
    errors: list[str] = []

    collections = list(manifest.get("collections") or [])
    documents = list(manifest.get("documents") or [])
    entities = list(manifest.get("entities") or [])
    facts = list(manifest.get("facts") or [])
    assessments = list(manifest.get("assessments") or [])
    collection_ids = {x.get("id") for x in collections if x.get("id")}
    document_ids = {x.get("id") for x in documents if x.get("id")}
    if len(collection_ids) != len(collections):
        errors.append("every collection must have a unique id")
    if len(document_ids) != len(documents):
        errors.append("every document must have a unique id")

    actual_counts = {
        cid: sum(1 for doc in documents if doc.get("collection_id") == cid)
        for cid in collection_ids
    }

    base_import = Path(os.path.relpath(args.base.resolve(), args.output.parent.resolve())).as_posix()
    overlay = {
        "ontology": {
            "id": meta.get("ontology_id", f"evidence-ingestion-{run_id.lower()}"),
            "name": meta.get("ontology_name", "Evidence ingestion overlay"),
            "version": meta.get("schema_version", "0.5.0"),
            "status": "generated-ingestion-overlay",
            "assessment_date": run_date,
        },
        "imports": [base_import],
        "classes": [
            {"id": "SourceArtifact", "label": "Source Artifact", "definition": "A bounded source file, record, export, or document supplied to an extraction run."},
            {"id": "EvidenceFragment", "label": "Evidence Fragment", "definition": "An addressable fragment of a source artifact with a page, section, row, cell, or equivalent locator."},
            {"id": "ExtractionRun", "label": "Extraction Run", "definition": "A recorded ingestion/extraction execution that produced candidate evidence and assertions."},
        ],
        "predicates": [
            {"id": "extracted_from", "label": "extracted from", "definition": "Links Evidence to its source artifact.", "domain": ["Evidence"], "range": ["SourceArtifact"]},
            {"id": "has_fragment", "label": "has fragment", "definition": "Links Evidence to an addressable source fragment.", "domain": ["Evidence"], "range": ["EvidenceFragment"]},
            {"id": "fragment_of", "label": "fragment of", "definition": "Links an evidence fragment to its source artifact.", "domain": ["EvidenceFragment"], "range": ["SourceArtifact"]},
            {"id": "produced_by", "label": "produced by", "definition": "Links ingested evidence or fragments to the extraction run that produced them.", "domain": ["Evidence", "EvidenceFragment"], "range": ["ExtractionRun"]},
        ],
        "sources": [{
            "id": run_sid,
            "title": meta.get("label", run_id),
            "type": "extraction-run",
            "authority_level": "derived",
            "version": meta.get("extractor_version"),
            "retrieved_date": run_date,
        }],
        "instances": [], "assertions": [], "competency_questions": [], "rules": [],
        "ingestion_metadata": {"manifest": args.manifest.name, "run_id": run_id, "extractor": extractor},
    }

    overlay["instances"].append({
        "id": run_id, "type": "ExtractionRun", "label": meta.get("label", run_id),
        "properties": {
            "run_date": run_date,
            "extractor": extractor,
            "extractor_version": meta.get("extractor_version"),
            "manifest_schema": meta.get("schema_version", "0.5.0"),
            "review_state": "unreviewed",
        },
    })

    coverage_by_collection: dict[str, str] = {}
    for coll in collections:
        cid = coll.get("id")
        coverage, notes = compute_coverage(coll, actual_counts.get(cid, 0))
        coverage_by_collection[cid] = coverage
        warnings.extend(f"{cid}: {n}" for n in notes)
        overlay["instances"].append({
            "id": cid, "type": "EvidenceCollection", "label": coll.get("label", cid),
            "properties": {
                "coverage": coverage,
                "requested_coverage": coll.get("requested_coverage", "unknown"),
                "acquisition_method": coll.get("acquisition_method"),
                "bounded_scope": coll.get("bounded_scope"),
                "coverage_basis": coll.get("coverage_basis"),
                "expected_item_count": coll.get("expected_item_count"),
                "received_item_count": coll.get("received_item_count"),
                "actual_ingested_item_count": actual_counts.get(cid, 0),
                "source_system": coll.get("source_system"),
                "retrieval_query": coll.get("retrieval_query"),
                "coverage_asserted_by": coll.get("coverage_asserted_by"),
                "ingestion_run_id": run_id,
            },
        })

    for doc in documents:
        did = doc.get("id")
        cid = doc.get("collection_id")
        if cid not in collection_ids:
            errors.append(f"document {did} references unknown collection {cid}")
            continue
        sid = source_id(did)
        artifact_id = doc.get("artifact_id") or f"ART-{slug(did)}"
        evidence_id = doc.get("evidence_id") or f"EVID-{slug(did)}"
        overlay["sources"].append({
            "id": sid, "title": doc.get("title", did),
            "type": doc.get("source_type", "document"),
            "authority_level": doc.get("authority_level", "internal-record"),
            "version": doc.get("revision") or doc.get("version"),
            "retrieved_date": doc.get("retrieved_date") or run_date,
            "source_uri": doc.get("source_uri"), "sha256": doc.get("sha256"),
        })
        overlay["instances"].append({
            "id": artifact_id, "type": "SourceArtifact", "label": doc.get("title", did),
            "properties": {
                "document_id": did, "document_type": doc.get("document_type"),
                "revision": doc.get("revision"), "effective_date": doc.get("effective_date"),
                "retrieved_date": doc.get("retrieved_date") or run_date,
                "source_uri": doc.get("source_uri"), "sha256": doc.get("sha256"),
                "collection_id": cid,
            },
        })
        eprops = dict(doc.get("evidence_properties") or {})
        eprops.update({
            "evidence_type": doc.get("evidence_type", doc.get("document_type", "document")),
            "source_document_id": did, "document_title": doc.get("title", did),
            "revision": doc.get("revision"), "effective_date": doc.get("effective_date"),
            "retrieved_date": doc.get("retrieved_date") or run_date,
            "source_uri": doc.get("source_uri"), "sha256": doc.get("sha256"),
            "normalized_sections": list(doc.get("normalized_sections") or []),
            "extraction_state": "candidate",
        })
        overlay["instances"].append({"id": evidence_id, "type": "Evidence", "label": doc.get("title", evidence_id), "properties": eprops})
        overlay["assertions"].extend([
            extracted_assertion(sid, cid, "contains_evidence", evidence_id),
            extracted_assertion(sid, evidence_id, "extracted_from", artifact_id),
            extracted_assertion(sid, evidence_id, "produced_by", run_id),
        ])
        for idx, frag in enumerate(doc.get("fragments") or [], start=1):
            if not has_fragment_locator(frag):
                errors.append(f"document {did} fragment {frag.get('id') or idx} has no addressable source locator")
                continue
            fid = frag.get("id") or f"FRAG-{slug(did)}-{idx:03d}"
            overlay["instances"].append({
                "id": fid, "type": "EvidenceFragment", "label": frag.get("label", fid),
                "properties": {
                    "locator": frag.get("locator"), "page": frag.get("page"),
                    "section": frag.get("section"), "heading": frag.get("heading"),
                    "row": frag.get("row"), "cell_range": frag.get("cell_range"),
                    "normalized_claim": frag.get("normalized_claim"),
                    "normalized_values": frag.get("normalized_values") or {},
                    "text_digest": frag.get("text_digest"), "confidence": frag.get("confidence"),
                },
            })
            overlay["assertions"].extend([
                extracted_assertion(sid, evidence_id, "has_fragment", fid, confidence=frag.get("confidence")),
                extracted_assertion(sid, fid, "fragment_of", artifact_id, confidence=frag.get("confidence")),
                extracted_assertion(sid, fid, "produced_by", run_id, confidence=frag.get("confidence")),
            ])

    for entity in entities:
        eid, etype = entity.get("id"), entity.get("type")
        if not eid or not etype:
            errors.append("each entity candidate requires id and type")
            continue
        entity_doc = entity.get("source_document_id")
        if entity_doc and entity_doc not in document_ids:
            errors.append(f"entity {eid} references unknown source_document_id {entity_doc}")
            continue
        props = dict(entity.get("properties") or {})
        props.update({
            "ingestion_state": "candidate",
            "source_document_id": entity_doc,
            "source_locator": entity.get("source_locator"),
            "extraction_confidence": entity.get("confidence"),
        })
        overlay["instances"].append({"id": eid, "type": etype, "label": entity.get("label", eid), "properties": props})

    for fact in facts:
        did = fact.get("source_document_id")
        if did and did not in document_ids:
            errors.append(f"fact {fact.get('id')} references unknown source_document_id {did}")
            continue
        if not all(fact.get(k) for k in ("subject", "predicate", "object")):
            errors.append(f"fact {fact.get('id')} requires subject, predicate, and object")
            continue
        overlay["assertions"].append(extracted_assertion(
            source_id(did) if did else run_sid,
            fact["subject"], fact["predicate"], fact["object"],
            aid=fact.get("id"), confidence=fact.get("confidence"), locator=fact.get("source_locator"),
        ))

    for spec in assessments:
        aid = spec.get("id")
        if not aid:
            errors.append("assessment requires id")
            continue
        overlay["instances"].append({
            "id": aid, "type": "ObligationAssessment", "label": spec.get("label", aid),
            "properties": {
                "evaluation_mode": "computed",
                "applicability_rule": spec.get("applicability_rule"),
                "evidence_profile": spec.get("evidence_profile"),
                "applicability_state": "pending", "evidence_state": "unknown",
                "assessment_state": "draft", "candidate_conclusion": "undetermined",
                "human_review_required": True, "ingestion_run_id": run_id,
            },
        })
        if spec.get("requirement"):
            overlay["assertions"].append(extracted_assertion(run_sid, aid, "assesses_requirement", spec["requirement"]))
        for subject in spec.get("subjects") or []:
            overlay["assertions"].append(extracted_assertion(run_sid, aid, "assesses_subject", subject))
        for cid in spec.get("evidence_collections") or []:
            if cid not in collection_ids:
                errors.append(f"assessment {aid} references unknown evidence collection {cid}")
            else:
                overlay["assertions"].append(extracted_assertion(run_sid, aid, "uses_evidence_collection", cid))

    overlay["ingestion_metadata"].update({
        "computed_collection_coverage": coverage_by_collection,
        "actual_document_counts": actual_counts,
        "warnings": warnings, "errors": errors,
    })
    report = {
        "run_id": run_id, "collections": coverage_by_collection,
        "actual_document_counts": actual_counts,
        "documents": len(documents), "entity_candidates": len(entities),
        "fact_candidates": len(facts), "assessment_requests": len(assessments),
        "warnings": warnings, "errors": errors,
    }
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    dump_yaml(overlay, args.output)

    print(f"Ingestion run: {run_id}")
    print(f"Collections: {len(collections)} | Documents: {len(documents)} | Entity candidates: {len(entities)} | Facts: {len(facts)} | Assessments: {len(assessments)}")
    for cid, coverage in coverage_by_collection.items():
        print(f"- {cid}: coverage={coverage} | actual_documents={actual_counts.get(cid, 0)}")
    print(f"Warnings: {len(warnings)} | Errors: {len(errors)}")
    for x in warnings:
        print(f"WARNING: {x}")
    for x in errors:
        print(f"ERROR: {x}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
