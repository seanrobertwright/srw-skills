#!/usr/bin/env python3
"""Materialize a reviewed ontology projection from immutable ingestion/evaluation layers.

Inputs:
- a v0.5 ingestion overlay;
- the pre-review v0.4 evaluation report (retained for lineage/drift);
- the v0.4 evaluation policy (used to re-evaluate the reviewed projection);
- a v0.6 review manifest;
- a v0.6 review policy.

The output deliberately does NOT import the raw ingestion overlay. It imports the
stable base ontology referenced by that overlay, then copies approved evidence
infrastructure and materializes only accepted/corrected semantic facts.

Safety invariants:
- source ingestion/evaluation files are never modified;
- reviewer qualifications are checked at the review date;
- rejected/unreviewed semantic assertions are not promoted;
- corrected facts are new reviewed materializations with source-candidate links;
- the reviewed projection is re-evaluated before assessment approval is finalized;
- approved high-impact conclusions must satisfy the recomputed state gate;
- an `undetermined` candidate cannot be approved into a final conclusion;
- evidence completeness can be retained or downgraded by review, never upgraded.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from datetime import date, datetime
from pathlib import Path
import sys

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required. Install with: python -m pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)

from evaluate_obligations import evaluate as evaluate_model
from evaluate_obligations import load_model as load_evaluation_model
from evaluate_obligations import yload as load_evaluation_policy

PLUMBING_PREDICATES = {
    "contains_evidence", "extracted_from", "has_fragment", "fragment_of", "produced_by"
}
ASSESSMENT_PREDICATES = {"assesses_requirement", "assesses_subject", "uses_evidence_collection"}
COVERAGE_RANK = {"unknown": 0, "partial": 1, "conflicting": 1, "complete": 2}


def yload(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def ydump(data: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def slug(value: str) -> str:
    text = "".join(ch if ch.isalnum() else "-" for ch in str(value).upper())
    return "-".join(filter(None, text.split("-")))[:80]


def stable_id(prefix: str, *parts: str) -> str:
    raw = "|".join(map(str, parts))
    return f"{prefix}-{hashlib.sha1(raw.encode('utf-8')).hexdigest()[:10].upper()}"


def parse_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return None
    return None


def properties(obj: dict) -> dict:
    return dict(obj.get("properties") or {})


def reviewer_has_qualification(reviewer: dict, code: str, review_date: date | None) -> tuple[bool, str]:
    for q in reviewer.get("qualifications") or []:
        if q.get("code") != code:
            continue
        if q.get("status") != "active":
            return False, f"qualification {code} is not active"
        start = parse_date(q.get("valid_from"))
        end = parse_date(q.get("valid_until"))
        if review_date and start and review_date < start:
            return False, f"qualification {code} is not yet valid"
        if review_date and end and review_date > end:
            return False, f"qualification {code} expired on {end.isoformat()}"
        return True, "active qualification found"
    return False, f"qualification {code} not found"


def reviewed_assertion(review_source: str, source_assertion: dict, decision_id: str, *, subject=None, predicate=None, obj=None) -> dict:
    s = subject or source_assertion.get("subject")
    p = predicate or source_assertion.get("predicate")
    o = obj or source_assertion.get("object")
    return {
        "id": stable_id("REV-A", decision_id, s, p, o),
        "subject": s,
        "predicate": p,
        "object": o,
        "assertion_method": "human_asserted",
        "verification_state": "verified",
        "source_id": review_source,
        "review_decision_id": decision_id,
        "derived_from_assertion_id": source_assertion.get("id"),
        "derived_from_source_id": source_assertion.get("source_id"),
        "source_locator": source_assertion.get("source_locator"),
    }


def direct_assertion(review_source: str, decision_id: str, subject: str, predicate: str, obj: str) -> dict:
    return {
        "id": stable_id("REV-A", decision_id, subject, predicate, obj),
        "subject": subject,
        "predicate": predicate,
        "object": obj,
        "assertion_method": "human_asserted",
        "verification_state": "verified",
        "source_id": review_source,
        "review_decision_id": decision_id,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ingestion", type=Path, required=True)
    ap.add_argument("--evaluation", type=Path, required=True, help="Pre-review evaluation report retained for lineage/drift")
    ap.add_argument("--evaluation-policy", type=Path, required=True, help="Policy used to recompute the reviewed projection")
    ap.add_argument("--review-manifest", type=Path, required=True)
    ap.add_argument("--review-policy", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--report", type=Path)
    args = ap.parse_args()

    ingestion = yload(args.ingestion)
    pre_review_evaluation = json.loads(args.evaluation.read_text(encoding="utf-8"))
    manifest = yload(args.review_manifest)
    review_policy_doc = yload(args.review_policy)
    review_policy = review_policy_doc.get("policy") or {}
    review = manifest.get("review") or {}
    review_id = review.get("id") or stable_id("REVIEW-RUN", args.review_manifest.name)
    review_date = parse_date(review.get("review_date"))
    review_source = f"SRC-{slug(review_id)}"
    errors: list[str] = []
    warnings: list[str] = []

    if review.get("policy_id") != review_policy.get("id"):
        errors.append(f"review policy mismatch: manifest={review.get('policy_id')!r}, policy={review_policy.get('id')!r}")
    if not review_date:
        errors.append("review.review_date is required and must be ISO-8601")

    reviewers = {x.get("id"): x for x in manifest.get("reviewers") or [] if x.get("id")}
    required = review_policy.get("required_qualifications") or {}
    inst_map = {x.get("id"): x for x in ingestion.get("instances") or [] if x.get("id")}
    assertion_map = {x.get("id"): x for x in ingestion.get("assertions") or [] if x.get("id")}
    pre_eval_map = {x.get("assessment_id"): x for x in pre_review_evaluation.get("assessments") or [] if x.get("assessment_id")}

    def authorize(decision: dict, kind: str) -> dict | None:
        reviewer_id = decision.get("reviewer_id")
        reviewer = reviewers.get(reviewer_id)
        if not reviewer:
            errors.append(f"{decision.get('id')}: reviewer {reviewer_id!r} not found")
            return None
        code = required.get(kind)
        if code:
            ok, detail = reviewer_has_qualification(reviewer, code, review_date)
            if not ok:
                errors.append(f"{decision.get('id')}: reviewer {reviewer_id} not authorized for {kind}: {detail}")
                return None
        return reviewer

    output_imports = []
    for rel in ingestion.get("imports") or []:
        resolved = (args.ingestion.parent / rel).resolve()
        output_imports.append(Path(os.path.relpath(resolved, args.output.parent.resolve())).as_posix())

    evaluation_policy = load_evaluation_policy(args.evaluation_policy)
    overlay = {
        "ontology": {
            "id": f"reviewed-{review_id.lower()}",
            "name": review.get("ontology_name", "Reviewed ontology projection"),
            "version": "0.6.0",
            "status": "reviewed-projection",
            "assessment_date": review.get("review_date"),
        },
        "imports": output_imports,
        "classes": list(ingestion.get("classes") or []) + [
            {"id": "Reviewer", "label": "Reviewer", "definition": "A human identity authorized to perform a scoped review."},
            {"id": "ReviewerQualification", "label": "Reviewer Qualification", "definition": "A time-bounded qualification authorizing a reviewer for a review scope."},
            {"id": "ReviewRun", "label": "Review Run", "definition": "An append-only reviewed-state materialization event."},
            {"id": "ReviewDecision", "label": "Review Decision", "definition": "A recorded accept, reject, correct, approve, or needs-more-evidence decision."},
            {"id": "SupersessionRecord", "label": "Supersession Record", "definition": "A reviewed statement that one controlled revision or reviewed state supersedes an earlier one."},
        ],
        "predicates": list(ingestion.get("predicates") or []) + [
            {"id": "has_qualification", "label": "has qualification", "definition": "Links a reviewer to a qualification record.", "domain": ["Reviewer"], "range": ["ReviewerQualification"]},
            {"id": "decision_by", "label": "decision by", "definition": "Links a review decision to its reviewer.", "domain": ["ReviewDecision"], "range": ["Reviewer"]},
            {"id": "records_decision", "label": "records decision", "definition": "Links a review run to a decision recorded in that run.", "domain": ["ReviewRun"], "range": ["ReviewDecision"]},
            {"id": "supersedes", "label": "supersedes", "definition": "Links a replacement controlled object to an earlier modeled object when both are present.", "domain": ["SourceArtifact", "Evidence", "TrainingRecord", "PeriodicInspection", "EnergyControlProcedure"], "range": ["SourceArtifact", "Evidence", "TrainingRecord", "PeriodicInspection", "EnergyControlProcedure"]},
        ],
        "sources": list(ingestion.get("sources") or []) + [{
            "id": review_source,
            "title": review.get("label", review_id),
            "type": "qualified-human-review",
            "authority_level": "internal-reviewed",
            "retrieved_date": review.get("review_date"),
            "version": review_policy.get("version"),
        }],
        "instances": [],
        "assertions": [],
        "competency_questions": [],
        "rules": [],
        "review_metadata": {
            "review_run_id": review_id,
            "review_policy_id": review_policy.get("id"),
            "evaluation_policy_id": (evaluation_policy.get("policy") or {}).get("id"),
            "source_ingestion_sha256": digest(args.ingestion),
            "source_pre_review_evaluation_sha256": digest(args.evaluation),
            "source_evaluation_policy_sha256": digest(args.evaluation_policy),
            "source_review_manifest_sha256": digest(args.review_manifest),
            "source_review_policy_sha256": digest(args.review_policy),
        },
    }

    projected_ids: set[str] = set()
    review_decision_ids: list[str] = []

    overlay["instances"].append({
        "id": review_id, "type": "ReviewRun", "label": review.get("label", review_id),
        "properties": {"review_date": review.get("review_date"), "policy_id": review_policy.get("id"), "source_ingestion_run": review.get("source_ingestion_run"), "append_only": True},
    })
    projected_ids.add(review_id)

    for reviewer in reviewers.values():
        rid = reviewer["id"]
        overlay["instances"].append({"id": rid, "type": "Reviewer", "label": reviewer.get("label", rid), "properties": {"role": reviewer.get("role"), "identity_state": "declared-for-review"}})
        projected_ids.add(rid)
        for q in reviewer.get("qualifications") or []:
            qid = stable_id("QUAL", rid, q.get("code"), q.get("valid_from"), q.get("valid_until"))
            overlay["instances"].append({"id": qid, "type": "ReviewerQualification", "label": q.get("code", qid), "properties": dict(q)})
            projected_ids.add(qid)
            overlay["assertions"].append(direct_assertion(review_source, review_id, rid, "has_qualification", qid))

    def record_decision(decision: dict, kind: str, status: str = "materialized") -> None:
        did = decision.get("id") or stable_id("RD", kind, decision.get("target_id"), decision.get("reviewer_id"))
        review_decision_ids.append(did)
        overlay["instances"].append({
            "id": did, "type": "ReviewDecision", "label": decision.get("label", did),
            "properties": {"target_kind": kind, "target_id": decision.get("target_id"), "action": decision.get("action"), "rationale": decision.get("rationale"), "review_date": review.get("review_date"), "reviewer_id": decision.get("reviewer_id"), "status": status},
        })
        projected_ids.add(did)
        if decision.get("reviewer_id") in reviewers:
            overlay["assertions"].append(direct_assertion(review_source, did, did, "decision_by", decision["reviewer_id"]))
        overlay["assertions"].append(direct_assertion(review_source, did, review_id, "records_decision", did))

    accepted_collections: set[str] = set()
    collection_props: dict[str, dict] = {}
    for decision in manifest.get("collection_decisions") or []:
        reviewer = authorize(decision, "evidence_collection")
        target = inst_map.get(decision.get("target_id"))
        if not target or target.get("type") != "EvidenceCollection":
            errors.append(f"{decision.get('id')}: evidence collection {decision.get('target_id')!r} not found")
            continue
        if not reviewer:
            continue
        action = decision.get("action")
        original = properties(target)
        if action == "accept":
            accepted_collections.add(target["id"])
            collection_props[target["id"]] = original
        elif action == "downgrade":
            override = decision.get("coverage_override")
            if override not in COVERAGE_RANK:
                errors.append(f"{decision.get('id')}: unsupported coverage_override {override!r}")
                continue
            current = original.get("coverage", "unknown")
            if review_policy.get("allow_completeness_upgrade") is False and COVERAGE_RANK.get(override, 0) > COVERAGE_RANK.get(current, 0):
                errors.append(f"{decision.get('id')}: review cannot upgrade coverage {current!r} -> {override!r}")
                continue
            revised = dict(original)
            revised["coverage"] = override
            revised["review_coverage_override"] = True
            accepted_collections.add(target["id"])
            collection_props[target["id"]] = revised
        elif action == "reject":
            pass
        else:
            errors.append(f"{decision.get('id')}: unsupported collection action {action!r}")
            continue
        record_decision(decision, "evidence_collection")

    artifact_ids: set[str] = set()
    doc_ids: set[str] = set()
    evidence_ids: set[str] = set()
    fragment_ids: set[str] = set()
    for iid, obj in inst_map.items():
        if obj.get("type") == "SourceArtifact" and properties(obj).get("collection_id") in accepted_collections:
            artifact_ids.add(iid)
            if properties(obj).get("document_id"):
                doc_ids.add(properties(obj)["document_id"])
    for iid, obj in inst_map.items():
        if obj.get("type") == "Evidence" and properties(obj).get("source_document_id") in doc_ids:
            evidence_ids.add(iid)
    for a in ingestion.get("assertions") or []:
        if a.get("predicate") == "has_fragment" and a.get("subject") in evidence_ids:
            fragment_ids.add(a.get("object"))

    infrastructure_ids = {iid for iid, obj in inst_map.items() if obj.get("type") == "ExtractionRun"}
    infrastructure_ids |= accepted_collections | artifact_ids | evidence_ids | fragment_ids
    for iid in infrastructure_ids:
        obj = inst_map.get(iid)
        if not obj:
            continue
        copied = {"id": obj.get("id"), "type": obj.get("type"), "label": obj.get("label"), "properties": properties(obj)}
        if iid in collection_props:
            copied["properties"] = collection_props[iid]
        copied["properties"]["review_projection_state"] = "included"
        overlay["instances"].append(copied)
        projected_ids.add(iid)
    for a in ingestion.get("assertions") or []:
        if a.get("predicate") in PLUMBING_PREDICATES and a.get("subject") in projected_ids and a.get("object") in projected_ids:
            overlay["assertions"].append(reviewed_assertion(review_source, a, review_id))

    for decision in manifest.get("entity_decisions") or []:
        reviewer = authorize(decision, "extracted_entity")
        target = inst_map.get(decision.get("target_id"))
        if not target:
            errors.append(f"{decision.get('id')}: entity {decision.get('target_id')!r} not found")
            continue
        if not reviewer:
            continue
        action = decision.get("action")
        if action in {"accept", "correct"}:
            p = properties(target)
            if action == "correct":
                p.update(decision.get("corrections") or {})
            p.update({"ingestion_state": "reviewed", "review_state": action, "review_decision_id": decision.get("id"), "reviewed_by": reviewer.get("id"), "review_date": review.get("review_date"), "source_candidate_id": target.get("id")})
            overlay["instances"].append({"id": target["id"], "type": target.get("type"), "label": target.get("label"), "properties": p})
            projected_ids.add(target["id"])
        elif action != "reject":
            errors.append(f"{decision.get('id')}: unsupported entity action {action!r}")
            continue
        record_decision(decision, "extracted_entity")

    for decision in manifest.get("assertion_decisions") or []:
        reviewer = authorize(decision, "extracted_assertion")
        target = assertion_map.get(decision.get("target_id"))
        if not target:
            errors.append(f"{decision.get('id')}: assertion {decision.get('target_id')!r} not found")
            continue
        if target.get("predicate") in PLUMBING_PREDICATES:
            errors.append(f"{decision.get('id')}: evidence plumbing must be reviewed through collection decisions")
            continue
        if not reviewer:
            continue
        action = decision.get("action")
        if action in {"accept", "correct"}:
            correction = decision.get("correction") or {}
            overlay["assertions"].append(reviewed_assertion(review_source, target, decision.get("id"), subject=correction.get("subject"), predicate=correction.get("predicate"), obj=correction.get("object")))
        elif action != "reject":
            errors.append(f"{decision.get('id')}: unsupported assertion action {action!r}")
            continue
        record_decision(decision, "extracted_assertion")

    valid_assessment_decisions: list[tuple[dict, dict]] = []
    for decision in manifest.get("assessment_decisions") or []:
        reviewer = authorize(decision, "obligation_assessment")
        aid = decision.get("target_id")
        target = inst_map.get(aid)
        if not target or target.get("type") != "ObligationAssessment":
            errors.append(f"{decision.get('id')}: obligation assessment {aid!r} not found")
            continue
        if aid not in pre_eval_map:
            errors.append(f"{decision.get('id')}: pre-review evaluation for {aid!r} not found")
            continue
        if not reviewer:
            continue
        action = decision.get("action")
        if action not in {"approve", "reject", "needs_more_evidence"}:
            errors.append(f"{decision.get('id')}: unsupported assessment action {action!r}")
            continue
        p = properties(target)
        p.update({"applicability_state": "pending", "evidence_state": "unknown", "candidate_conclusion": "undetermined", "assessment_state": "evidence_review", "reviewed_by": reviewer.get("id"), "review_date": review.get("review_date"), "review_decision_id": decision.get("id")})
        overlay["instances"].append({"id": aid, "type": "ObligationAssessment", "label": target.get("label"), "properties": p})
        projected_ids.add(aid)
        for a in ingestion.get("assertions") or []:
            if a.get("subject") == aid and a.get("predicate") in ASSESSMENT_PREDICATES:
                if a.get("predicate") == "uses_evidence_collection" and a.get("object") not in accepted_collections:
                    errors.append(f"{decision.get('id')}: assessment {aid} relies on unaccepted evidence collection {a.get('object')}")
                    continue
                overlay["assertions"].append(reviewed_assertion(review_source, a, decision.get("id")))
        valid_assessment_decisions.append((decision, reviewer))

    reviewed_evaluation = {"assessments": [], "errors": ["not run"]}
    if not errors:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".yaml", prefix=".reviewed-provisional-", dir=args.output.parent, delete=False) as tmp:
                yaml.safe_dump(overlay, tmp, sort_keys=False, allow_unicode=True)
                tmp_path = Path(tmp.name)
            reviewed_evaluation = evaluate_model(load_evaluation_model(tmp_path), evaluation_policy)
        finally:
            if tmp_path and tmp_path.exists():
                tmp_path.unlink()
        if reviewed_evaluation.get("errors"):
            errors.extend(f"reviewed re-evaluation: {x}" for x in reviewed_evaluation.get("errors") or [])

    reviewed_eval_map = {x.get("assessment_id"): x for x in reviewed_evaluation.get("assessments") or [] if x.get("assessment_id")}
    gate = review_policy.get("assessment_gate") or {}
    overlay_instance_map = {x.get("id"): x for x in overlay["instances"] if x.get("id")}

    for decision, reviewer in valid_assessment_decisions:
        aid = decision.get("target_id")
        computed = reviewed_eval_map.get(aid)
        if not computed:
            errors.append(f"{decision.get('id')}: reviewed re-evaluation for {aid!r} not found")
            continue
        target = overlay_instance_map[aid]
        p = target["properties"]
        p.update({"applicability_state": computed.get("applicability_state"), "evidence_state": computed.get("evidence_state"), "candidate_conclusion": computed.get("candidate_conclusion"), "assessment_state": "reviewed" if decision.get("action") in {"approve", "reject"} else "review_required"})
        pre = pre_eval_map.get(aid) or {}
        if any(pre.get(k) != computed.get(k) for k in ("applicability_state", "evidence_state", "candidate_conclusion")):
            p["review_recalculation_changed_state"] = True
            warnings.append(f"{aid}: reviewed projection recomputation differs from pre-review evaluation")

        hrid = stable_id("HR6", decision.get("id"), aid)
        review_value = {"approve": "approved", "reject": "rejected", "needs_more_evidence": "needs_more_evidence"}[decision.get("action")]
        overlay["instances"].append({"id": hrid, "type": "HumanReview", "label": f"Review of {aid}", "properties": {"decision": review_value, "review_date": review.get("review_date"), "reviewer_id": reviewer.get("id"), "rationale": decision.get("rationale"), "review_policy_id": review_policy.get("id"), "review_decision_id": decision.get("id")}})
        projected_ids.add(hrid)
        overlay["assertions"].append(direct_assertion(review_source, decision.get("id"), aid, "has_review", hrid))

        if decision.get("action") == "approve":
            candidate = computed.get("candidate_conclusion")
            rule = gate.get(candidate) or {}
            final_state = rule.get("final_state")
            if not final_state:
                errors.append(f"{decision.get('id')}: candidate {candidate!r} cannot be approved into a final conclusion")
            else:
                req_app = rule.get("required_applicability")
                req_ev = rule.get("required_evidence")
                if req_app and computed.get("applicability_state") != req_app:
                    errors.append(f"{decision.get('id')}: approval requires applicability {req_app!r}, got {computed.get('applicability_state')!r}")
                elif req_ev and computed.get("evidence_state") != req_ev:
                    errors.append(f"{decision.get('id')}: approval requires evidence {req_ev!r}, got {computed.get('evidence_state')!r}")
                else:
                    ccid = stable_id("CC6", decision.get("id"), aid, final_state)
                    overlay["instances"].append({"id": ccid, "type": "ComplianceConclusion", "label": f"Reviewed conclusion for {aid}", "properties": {"conclusion_state": final_state, "conclusion_date": review.get("review_date"), "reviewer_id": reviewer.get("id"), "review_id": hrid, "source_assessment_id": aid, "source_candidate_conclusion": candidate}})
                    projected_ids.add(ccid)
                    overlay["assertions"].append(direct_assertion(review_source, decision.get("id"), hrid, "results_in", ccid))
        record_decision(decision, "obligation_assessment")

    for decision in manifest.get("supersessions") or []:
        reviewer = authorize(decision, "supersession")
        replacement = decision.get("replacement_id")
        if not reviewer:
            continue
        if replacement not in projected_ids:
            errors.append(f"{decision.get('id')}: replacement {replacement!r} is not present in reviewed projection")
            continue
        srid = stable_id("SUPER6", decision.get("id"), replacement, decision.get("prior_external_id") or decision.get("prior_id"))
        overlay["instances"].append({"id": srid, "type": "SupersessionRecord", "label": decision.get("label", srid), "properties": {"replacement_id": replacement, "prior_id": decision.get("prior_id"), "prior_external_id": decision.get("prior_external_id"), "prior_uri": decision.get("prior_uri"), "action": decision.get("action"), "reviewer_id": reviewer.get("id"), "review_date": review.get("review_date"), "rationale": decision.get("rationale")}})
        projected_ids.add(srid)
        if decision.get("prior_id") and decision.get("prior_id") in projected_ids:
            overlay["assertions"].append(direct_assertion(review_source, decision.get("id"), replacement, "supersedes", decision["prior_id"]))
        record_decision(decision, "supersession")

    ids = [x.get("id") for x in overlay["instances"] if x.get("id")]
    duplicates = sorted({x for x in ids if ids.count(x) > 1})
    if duplicates:
        errors.append(f"reviewed projection contains duplicate instance IDs: {duplicates}")

    final_conclusions = [{"id": x.get("id"), "state": properties(x).get("conclusion_state"), "assessment": properties(x).get("source_assessment_id")} for x in overlay["instances"] if x.get("type") == "ComplianceConclusion"]
    overlay["review_metadata"].update({"decisions_materialized": len(review_decision_ids), "pre_review_evaluation_summary": pre_review_evaluation.get("summary"), "reviewed_evaluation_summary": reviewed_evaluation.get("summary"), "errors": errors, "warnings": warnings})
    report = {"review_run_id": review_id, "review_policy_id": review_policy.get("id"), "evaluation_policy_id": overlay["review_metadata"].get("evaluation_policy_id"), "accepted_collections": sorted(accepted_collections), "reviewed_instances": len(overlay["instances"]), "reviewed_assertions": len(overlay["assertions"]), "reviewed_evaluation": reviewed_evaluation, "final_conclusions": final_conclusions, "errors": errors, "warnings": warnings}

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    ydump(overlay, args.output)

    print(f"Review run: {review_id}")
    print(f"Review policy: {review_policy.get('id')} | Decisions: {len(review_decision_ids)}")
    print(f"Reviewed instances: {len(overlay['instances'])} | Reviewed assertions: {len(overlay['assertions'])}")
    print(f"Re-evaluated assessments: {reviewed_evaluation.get('evaluated_assessments', 0)}")
    print(f"Final conclusions: {len(final_conclusions)}")
    for item in final_conclusions:
        print(f"- {item['assessment']}: {item['state']} ({item['id']})")
    print(f"Warnings: {len(warnings)} | Errors: {len(errors)}")
    for x in warnings:
        print(f"WARNING: {x}")
    for x in errors:
        print(f"ERROR: {x}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
