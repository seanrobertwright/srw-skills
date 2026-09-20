#!/usr/bin/env python3
"""Portable validator for ontology-engineer YAML models.

Requires PyYAML (`python -m pip install pyyaml`). This is deliberately not a
full OWL/SHACL reasoner. It validates the portable YAML representation,
recursive ontology imports, external requirement catalogs, provenance,
domain/range usage, epistemic state, and the deterministic rule kinds used by
this project's vertical-slice fixtures.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required. Install with: python -m pip install pyyaml", file=sys.stderr)
    sys.exit(2)

ALLOWED_VERIFICATION_STATES = {
    "verified", "not_verified", "unknown", "not_applicable",
    "conflicting", "invalidated", "overdue",
}
ALLOWED_ASSERTION_METHODS = {"observed", "extracted", "human_asserted", "inferred"}
ALLOWED_APPLICABILITY_STATES = {"applicable", "not_applicable", "unknown", "pending"}
ALLOWED_EVIDENCE_STATES = {
    "sufficient", "partial", "insufficient", "conflicting", "not_required", "unknown",
}
ALLOWED_ASSESSMENT_STATES = {"draft", "evidence_review", "review_required", "reviewed", "closed"}
ALLOWED_CANDIDATE_CONCLUSIONS = {
    "appears_satisfied", "appears_not_satisfied", "undetermined", "not_applicable",
}
ALLOWED_REVIEW_DECISIONS = {"approved", "rejected", "needs_more_evidence"}
ALLOWED_COMPLIANCE_CONCLUSIONS = {"compliant", "noncompliant", "not_applicable", "undetermined"}
ALLOWED_FINDING_STATUSES = {"open", "accepted", "remediated", "superseded", "closed"}
MERGE_SECTIONS = (
    "classes", "predicates", "sources", "instances", "assertions",
    "rules", "competency_questions",
)


def load_yaml(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def merge_models(base: dict, extra: dict) -> dict:
    out = dict(base)
    for section in MERGE_SECTIONS:
        out[section] = list(base.get(section, []) or []) + list(extra.get(section, []) or [])
    reqs = list(base.get("_requirement_catalog_paths", []) or [])
    reqs.extend(extra.get("_requirement_catalog_paths", []) or [])
    out["_requirement_catalog_paths"] = reqs
    meta = dict(base.get("ontology", {}) or {})
    meta.update(extra.get("ontology", {}) or {})
    out["ontology"] = meta
    return out


def load_model(path: Path, seen: set[Path] | None = None) -> dict:
    path = path.resolve()
    seen = set() if seen is None else set(seen)
    if path in seen:
        raise ValueError(f"Circular ontology import detected at {path}")
    seen.add(path)

    raw = load_yaml(path)
    model = {section: [] for section in MERGE_SECTIONS}
    model["ontology"] = {}
    model["_requirement_catalog_paths"] = []

    for rel in raw.get("imports", []) or []:
        imported_path = (path.parent / rel).resolve()
        if not imported_path.exists():
            raise FileNotFoundError(f"Ontology import not found: {rel} (from {path})")
        model = merge_models(model, load_model(imported_path, seen))

    local = {section: list(raw.get(section, []) or []) for section in MERGE_SECTIONS}
    local["ontology"] = dict(raw.get("ontology", {}) or {})
    local["_requirement_catalog_paths"] = [
        (path.parent / rel).resolve() for rel in (raw.get("requirement_catalogs", []) or [])
    ]
    return merge_models(model, local)


def duplicates(values):
    c = Counter(v for v in values if v)
    return sorted(k for k, n in c.items() if n > 1)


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


def prop(obj, key, default=None):
    return (obj.get("properties") or {}).get(key, default)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ontology", type=Path)
    args = ap.parse_args()

    errors: list[str] = []
    warnings: list[str] = []
    findings: list[str] = []

    try:
        data = load_model(args.ontology)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    classes = list(data.get("classes", []) or [])
    predicates = list(data.get("predicates", []) or [])
    sources = list(data.get("sources", []) or [])
    instances = list(data.get("instances", []) or [])
    assertions = list(data.get("assertions", []) or [])
    rules = list(data.get("rules", []) or [])
    cqs = list(data.get("competency_questions", []) or [])
    requirements = []

    for catalog_path in data.get("_requirement_catalog_paths", []) or []:
        if not catalog_path.exists():
            errors.append(f"Requirement catalog not found: {catalog_path}")
            continue
        catalog = load_yaml(catalog_path)
        sources.extend(catalog.get("sources", []) or [])
        for req in catalog.get("requirements", []) or []:
            req = dict(req)
            req.setdefault("type", "Requirement")
            requirements.append(req)
            instances.append(req)

    class_ids = {x.get("id") for x in classes if x.get("id")}
    pred_map = {x.get("id"): x for x in predicates if x.get("id")}
    source_ids = {x.get("id") for x in sources if x.get("id")}
    inst_map = {x.get("id"): x for x in instances if x.get("id")}

    all_ids = []
    for section in (classes, predicates, sources, instances, assertions, rules, cqs):
        all_ids.extend(x.get("id") for x in section if isinstance(x, dict) and x.get("id"))
    for dup in duplicates(all_ids):
        errors.append(f"Duplicate ID: {dup}")

    for c in classes:
        cid = c.get("id", "<missing-id>")
        if not c.get("id"):
            errors.append("Class missing id")
        if not c.get("definition"):
            warnings.append(f"Class {cid} has no definition")

    for p in predicates:
        pid = p.get("id", "<missing-id>")
        if not p.get("definition"):
            warnings.append(f"Predicate {pid} has no definition")
        for t in (p.get("domain") or []) + (p.get("range") or []):
            if t not in class_ids:
                errors.append(f"Predicate {pid} references undefined class {t}")

    for inst in instances:
        iid = inst.get("id", "<missing-id>")
        itype = inst.get("type")
        if not inst.get("id"):
            errors.append("Instance missing id")
        if itype not in class_ids:
            errors.append(f"Instance {iid} has undefined type {itype}")

        if itype == "ObligationAssessment":
            vocab = {
                "applicability_state": ALLOWED_APPLICABILITY_STATES,
                "evidence_state": ALLOWED_EVIDENCE_STATES,
                "assessment_state": ALLOWED_ASSESSMENT_STATES,
                "candidate_conclusion": ALLOWED_CANDIDATE_CONCLUSIONS,
            }
            for key, allowed in vocab.items():
                value = prop(inst, key)
                if value not in allowed:
                    warnings.append(f"ObligationAssessment {iid} has unsupported {key} {value!r}")
        elif itype == "HumanReview":
            value = prop(inst, "decision")
            if value not in ALLOWED_REVIEW_DECISIONS:
                warnings.append(f"HumanReview {iid} has unsupported decision {value!r}")
        elif itype == "ComplianceConclusion":
            value = prop(inst, "conclusion_state")
            if value not in ALLOWED_COMPLIANCE_CONCLUSIONS:
                warnings.append(f"ComplianceConclusion {iid} has unsupported conclusion_state {value!r}")
        elif itype == "Finding":
            value = prop(inst, "status")
            if value is not None and value not in ALLOWED_FINDING_STATUSES:
                warnings.append(f"Finding {iid} has unsupported status {value!r}")

    for req in requirements:
        rid = req.get("id", "<missing-id>")
        if not req.get("section"):
            warnings.append(f"Requirement {rid} has no section-level provenance")
        src = req.get("source_id")
        if not src:
            warnings.append(f"Requirement {rid} has no source_id")
        elif src not in source_ids:
            errors.append(f"Requirement {rid} has unresolved source_id {src}")

    out_by_subject = defaultdict(list)
    in_by_object = defaultdict(list)
    for a in assertions:
        aid = a.get("id", "<missing-id>")
        s, p, o = a.get("subject"), a.get("predicate"), a.get("object")
        if s not in inst_map:
            errors.append(f"Assertion {aid} has unresolved subject {s}")
            continue
        if o not in inst_map:
            errors.append(f"Assertion {aid} has unresolved object {o}")
            continue
        if p not in pred_map:
            errors.append(f"Assertion {aid} has undefined predicate {p}")
            continue

        src = a.get("source_id")
        if src and src not in source_ids:
            errors.append(f"Assertion {aid} has unresolved source_id {src}")
        if not src:
            warnings.append(f"Assertion {aid} has no source_id")

        method = a.get("assertion_method")
        if method not in ALLOWED_ASSERTION_METHODS:
            warnings.append(f"Assertion {aid} has unsupported assertion_method {method!r}")
        state = a.get("verification_state")
        if state not in ALLOWED_VERIFICATION_STATES:
            warnings.append(f"Assertion {aid} has unsupported verification_state {state!r}")

        subj_type = inst_map[s].get("type")
        obj_type = inst_map[o].get("type")
        allowed_domain = pred_map[p].get("domain") or []
        allowed_range = pred_map[p].get("range") or []
        if allowed_domain and subj_type not in allowed_domain:
            errors.append(f"Assertion {aid}: subject type {subj_type} not allowed for {p}")
        if allowed_range and obj_type not in allowed_range:
            errors.append(f"Assertion {aid}: object type {obj_type} not allowed for {p}")

        out_by_subject[s].append((p, o, aid))
        in_by_object[o].append((p, s, aid))

    assessment_date = parse_date((data.get("ontology") or {}).get("assessment_date"))

    def emit(rule, subject, detail):
        state = rule.get("result_state", "not_verified")
        sev = rule.get("severity", "warning")
        findings.append(f"{rule.get('id')} [{sev}/{state}] {subject}: {detail}")

    def outgoing(subject, predicate):
        return [o for p, o, _ in out_by_subject[subject] if p == predicate]

    for r in rules:
        rid = r.get("id", "<missing-id>")
        kind = r.get("kind")

        if kind in {"relation_coverage", "inverse_relation_coverage"}:
            source_class = r.get("source_class")
            candidates = [iid for iid, obj in inst_map.items() if obj.get("type") == source_class]
            if kind == "relation_coverage":
                pred = r.get("predicate")
                if pred not in pred_map:
                    errors.append(f"Rule {rid} references undefined predicate {pred}")
                    continue
                for iid in candidates:
                    if not outgoing(iid, pred):
                        emit(r, iid, f"no outgoing {pred} assertion")
            else:
                pred = r.get("via_predicate")
                if pred not in pred_map:
                    errors.append(f"Rule {rid} references undefined predicate {pred}")
                    continue
                for iid in candidates:
                    if not any(p == pred for p, _, _ in in_by_object[iid]):
                        emit(r, iid, f"not the object of any {pred} assertion")

        elif kind == "related_target_property":
            source_class = r.get("source_class")
            pred = r.get("predicate")
            pkey = r.get("target_property")
            expected = r.get("expected_value")
            candidates = [iid for iid, obj in inst_map.items() if obj.get("type") == source_class]
            for iid in candidates:
                if not any(prop(inst_map[o], pkey) == expected for o in outgoing(iid, pred)):
                    emit(r, iid, f"no {pred} target has {pkey}={expected!r}")

        elif kind == "role_training_coverage":
            employee_class = r.get("employee_class", "Employee")
            role_pred = r.get("role_predicate")
            role_prop = r.get("role_property")
            role_val = r.get("role_value")
            training_pred = r.get("training_predicate")
            employees = [iid for iid, obj in inst_map.items() if obj.get("type") == employee_class]
            for eid in employees:
                roles = outgoing(eid, role_pred)
                matches_role = any(prop(inst_map[x], role_prop) == role_val for x in roles)
                if matches_role and not outgoing(eid, training_pred):
                    emit(r, eid, f"role {role_val!r} is modeled but no {training_pred} assertion exists")

        elif kind == "related_date_max_age":
            if not assessment_date:
                warnings.append(f"Rule {rid} skipped because ontology.assessment_date is missing/invalid")
                continue
            source_class = r.get("source_class")
            pred = r.get("predicate")
            pkey = r.get("date_property")
            max_days = int(r.get("max_age_days", 0))
            candidates = [iid for iid, obj in inst_map.items() if obj.get("type") == source_class]
            for iid in candidates:
                dates = []
                for oid in outgoing(iid, pred):
                    parsed = parse_date(prop(inst_map[oid], pkey))
                    if parsed:
                        dates.append(parsed)
                if not dates:
                    emit(r, iid, f"no dated {pred} record with property {pkey}")
                    continue
                newest = max(dates)
                age = (assessment_date - newest).days
                if age > max_days:
                    emit(r, iid, f"newest {pred} date {newest.isoformat()} is {age} days old (limit {max_days})")

        elif kind == "inspection_independence":
            proc_class = r.get("procedure_class", "EnergyControlProcedure")
            inspection_pred = r.get("inspection_predicate")
            inspector_prop = r.get("inspector_property")
            task_proc_pred = r.get("task_procedure_predicate")
            task_emp_pred = r.get("task_employee_predicate")
            procedures = [iid for iid, obj in inst_map.items() if obj.get("type") == proc_class]
            for proc in procedures:
                using_tasks = [s for p, s, _ in in_by_object[proc] if p == task_proc_pred]
                users = set()
                for task in using_tasks:
                    users.update(outgoing(task, task_emp_pred))
                for insp in outgoing(proc, inspection_pred):
                    inspector = prop(inst_map[insp], inspector_prop)
                    if inspector and inspector in users:
                        emit(r, insp, f"inspector {inspector} is also modeled as an employee using the inspected procedure")

        elif kind == "obligation_assessment_integrity":
            req_pred = r.get("requirement_predicate", "assesses_requirement")
            subject_pred = r.get("subject_predicate", "assesses_subject")
            evidence_pred = r.get("evidence_requirement_predicate", "requires_evidence")
            assessments = [iid for iid, obj in inst_map.items() if obj.get("type") == "ObligationAssessment"]
            for aid in assessments:
                reqs = outgoing(aid, req_pred)
                subjects = outgoing(aid, subject_pred)
                evidence_reqs = outgoing(aid, evidence_pred)
                if len(reqs) != 1:
                    emit(r, aid, f"expected exactly one {req_pred} target, found {len(reqs)}")
                if not subjects:
                    emit(r, aid, f"no {subject_pred} target")
                if prop(inst_map[aid], "applicability_state") == "applicable" and not evidence_reqs:
                    emit(r, aid, f"applicable assessment has no {evidence_pred} target")

        elif kind == "evidence_requirement_coverage":
            req_pred = r.get("evidence_requirement_predicate", "requires_evidence")
            satisfied_pred = r.get("satisfied_by_predicate", "satisfied_by")
            assessments = [iid for iid, obj in inst_map.items() if obj.get("type") == "ObligationAssessment"]
            for aid in assessments:
                if prop(inst_map[aid], "applicability_state") != "applicable":
                    continue
                for erid in outgoing(aid, req_pred):
                    if not outgoing(erid, satisfied_pred):
                        emit(r, aid, f"evidence requirement {erid} has no {satisfied_pred} evidence")

        elif kind == "review_required_for_candidate":
            review_pred = r.get("review_predicate", "has_review")
            candidate_states = set(r.get("candidate_states") or ["appears_satisfied", "appears_not_satisfied"])
            assessments = [iid for iid, obj in inst_map.items() if obj.get("type") == "ObligationAssessment"]
            for aid in assessments:
                obj = inst_map[aid]
                if not prop(obj, "human_review_required", False):
                    continue
                if prop(obj, "candidate_conclusion") not in candidate_states:
                    continue
                reviews = outgoing(aid, review_pred)
                approved = any(prop(inst_map[x], "decision") == "approved" for x in reviews)
                if not approved:
                    emit(r, aid, "candidate conclusion requires an approved human review before finalization")

        elif kind == "final_conclusion_gate":
            review_pred = r.get("review_predicate", "has_review")
            results_pred = r.get("results_predicate", "results_in")
            assessments = [iid for iid, obj in inst_map.items() if obj.get("type") == "ObligationAssessment"]
            linked_conclusions = set()
            for aid in assessments:
                aobj = inst_map[aid]
                reviews = outgoing(aid, review_pred)
                conclusions = []
                approved_reviews = []
                for review in reviews:
                    if prop(inst_map[review], "decision") == "approved":
                        approved_reviews.append(review)
                    for conclusion in outgoing(review, results_pred):
                        conclusions.append(conclusion)
                        linked_conclusions.add(conclusion)

                for cid in conclusions:
                    cstate = prop(inst_map[cid], "conclusion_state")
                    if not approved_reviews:
                        emit(r, aid, f"final conclusion {cid} exists without an approved human review")
                    if cstate in {"compliant", "noncompliant"}:
                        if prop(aobj, "applicability_state") != "applicable":
                            emit(r, aid, f"{cstate} conclusion requires applicability_state='applicable'")
                        if prop(aobj, "evidence_state") != "sufficient":
                            emit(r, aid, f"{cstate} conclusion requires evidence_state='sufficient'")
                    elif cstate == "not_applicable":
                        if prop(aobj, "applicability_state") != "not_applicable":
                            emit(r, aid, "not_applicable conclusion requires applicability_state='not_applicable'")

            for cid, obj in inst_map.items():
                if obj.get("type") == "ComplianceConclusion" and cid not in linked_conclusions:
                    emit(r, cid, "compliance conclusion is not linked from an assessment human review")

        elif kind == "finding_lifecycle":
            finding_instances = [iid for iid, obj in inst_map.items() if obj.get("type") == "Finding"]
            for fid in finding_instances:
                status = prop(inst_map[fid], "status")
                if status == "closed" and not prop(inst_map[fid], "closed_date"):
                    emit(r, fid, "closed finding has no closed_date")
                if status == "remediated" and not prop(inst_map[fid], "remediated_date"):
                    emit(r, fid, "remediated finding has no remediated_date")

        else:
            warnings.append(f"Rule {rid} uses unsupported validator kind {kind}; review manually")

    print(f"Ontology: {(data.get('ontology') or {}).get('name', args.ontology.name)}")
    print(
        f"Classes: {len(classes)} | Predicates: {len(predicates)} | "
        f"Instances: {len(instances)} | Requirements: {len(requirements)} | Assertions: {len(assertions)}"
    )
    print(f"Competency questions: {len(cqs)} | Rules: {len(rules)}")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)} | Findings: {len(findings)}")

    if errors:
        print("\nERRORS")
        for x in errors:
            print(f"- {x}")
    if warnings:
        print("\nWARNINGS")
        for x in warnings:
            print(f"- {x}")
    if findings:
        print("\nFINDINGS")
        for x in findings:
            print(f"- {x}")

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
