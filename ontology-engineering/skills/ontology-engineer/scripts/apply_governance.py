#!/usr/bin/env python3
"""Apply enterprise governance policy to a reviewed ontology projection.

v0.7 does not change reviewed facts or reviewer-level ComplianceConclusion objects.
It creates an append-only governance overlay containing quorum decisions, attestations,
governed conclusions, finding lifecycle actions, remediation records, closure decisions,
and reconciliation records.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import date, datetime
from pathlib import Path
import sys

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required. Install with: python -m pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)

from evaluate_obligations import load_model


def yload(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def ydump(data: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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


def props(obj: dict) -> dict:
    return dict(obj.get("properties") or {})


def qualification_ok(reviewer: dict, code: str, asof: date | None) -> tuple[bool, str]:
    for q in reviewer.get("qualifications") or []:
        if q.get("code") != code:
            continue
        if q.get("status") != "active":
            return False, f"qualification {code} is not active"
        start, end = parse_date(q.get("valid_from")), parse_date(q.get("valid_until"))
        if asof and start and asof < start:
            return False, f"qualification {code} is not yet valid"
        if asof and end and asof > end:
            return False, f"qualification {code} expired on {end.isoformat()}"
        return True, "active qualification found"
    return False, f"qualification {code} not found"


def attestation_ok(att: dict) -> tuple[bool, str]:
    if not isinstance(att, dict):
        return False, "attestation is required"
    for key in ("method", "signed_at", "statement"):
        if not att.get(key):
            return False, f"attestation.{key} is required"
    try:
        datetime.fromisoformat(str(att["signed_at"]).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return False, "attestation.signed_at must be ISO-8601"
    return True, "attestation present"


def assertion(source: str, decision_id: str, subject: str, predicate: str, obj: str) -> dict:
    return {
        "id": stable_id("GOV-A", decision_id, subject, predicate, obj),
        "subject": subject,
        "predicate": predicate,
        "object": obj,
        "assertion_method": "human_asserted",
        "verification_state": "verified",
        "source_id": source,
        "governance_decision_id": decision_id,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reviewed", type=Path, required=True, help="Root reviewed ontology, which may import supplemental reviewed evidence")
    ap.add_argument("--governance-manifest", type=Path, required=True)
    ap.add_argument("--governance-policy", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--report", type=Path)
    args = ap.parse_args()

    model = load_model(args.reviewed)
    manifest = yload(args.governance_manifest)
    policy_doc = yload(args.governance_policy)
    policy = policy_doc.get("policy") or {}
    meta = manifest.get("governance") or {}
    run_id = meta.get("id") or stable_id("GOVRUN", args.governance_manifest.name)
    run_date = parse_date(meta.get("governance_date"))
    source_id = f"SRC-{run_id}"
    errors: list[str] = []
    warnings: list[str] = []

    if meta.get("policy_id") != policy.get("id"):
        errors.append(f"governance policy mismatch: manifest={meta.get('policy_id')!r}, policy={policy.get('id')!r}")
    if not run_date:
        errors.append("governance.governance_date is required and must be ISO-8601")

    reviewers = {x.get("id"): x for x in manifest.get("reviewers") or [] if x.get("id")}
    required_quals = policy.get("required_qualifications") or {}
    inst = {x.get("id"): x for x in model.get("instances") or [] if x.get("id")}
    conclusions = [x for x in model.get("instances") or [] if x.get("type") == "ComplianceConclusion"]

    def authorize(reviewer_id: str, kind: str, decision_id: str) -> dict | None:
        reviewer = reviewers.get(reviewer_id)
        if not reviewer:
            errors.append(f"{decision_id}: reviewer {reviewer_id!r} not found")
            return None
        code = required_quals.get(kind)
        if code:
            ok, detail = qualification_ok(reviewer, code, run_date)
            if not ok:
                errors.append(f"{decision_id}: reviewer {reviewer_id} not authorized for {kind}: {detail}")
                return None
        return reviewer

    reviewed_import = Path(os.path.relpath(args.reviewed.resolve(), args.output.parent.resolve())).as_posix()
    overlay = {
        "ontology": {
            "id": f"governed-{run_id.lower()}",
            "name": meta.get("label", "Governed ontology overlay"),
            "version": "0.7.0",
            "status": "governance-overlay",
            "assessment_date": meta.get("governance_date"),
        },
        "imports": [reviewed_import],
        "classes": [
            {"id": "GovernanceCase", "label": "Governance Case", "definition": "A policy-governed organizational assurance decision about a reviewer-level conclusion."},
            {"id": "GovernanceVote", "label": "Governance Vote", "definition": "A qualified, attested reviewer vote in a governance case."},
            {"id": "GovernanceAttestation", "label": "Governance Attestation", "definition": "An explicit attestation bound to a governance vote, reconciliation, or closure decision."},
            {"id": "GovernedConclusion", "label": "Governed Conclusion", "definition": "An organizationally governed disposition produced only after policy quorum and segregation-of-duties gates pass."},
            {"id": "GovernanceReconciliation", "label": "Governance Reconciliation", "definition": "A qualified disposition of a contested governance case."},
            {"id": "FindingWorkflow", "label": "Finding Workflow", "definition": "The append-only governance lifecycle of a structured finding."},
            {"id": "RemediationAction", "label": "Remediation Action", "definition": "A recorded remediation lifecycle action for a finding."},
            {"id": "FindingClosureDecision", "label": "Finding Closure Decision", "definition": "A qualified, attested vote to close a remediated finding."},
        ],
        "predicates": [
            {"id": "governs_conclusion", "label": "governs conclusion", "definition": "Links a governance case to its reviewer-level conclusion.", "domain": ["GovernanceCase"], "range": ["ComplianceConclusion"]},
            {"id": "has_governance_vote", "label": "has governance vote", "definition": "Links a governance case to a governance vote.", "domain": ["GovernanceCase"], "range": ["GovernanceVote"]},
            {"id": "has_attestation", "label": "has attestation", "definition": "Links a governed decision object to its attestation.", "domain": ["GovernanceVote", "GovernanceReconciliation", "FindingClosureDecision"], "range": ["GovernanceAttestation"]},
            {"id": "governance_results_in", "label": "governance results in", "definition": "Links a governance case to an organizational governed conclusion.", "domain": ["GovernanceCase"], "range": ["GovernedConclusion"]},
            {"id": "governance_reconciled_by", "label": "governance reconciled by", "definition": "Links a contested governance case to its reconciliation record.", "domain": ["GovernanceCase"], "range": ["GovernanceReconciliation"]},
            {"id": "workflow_for_finding", "label": "workflow for finding", "definition": "Links a finding workflow to the finding it governs.", "domain": ["FindingWorkflow"], "range": ["Finding"]},
            {"id": "has_remediation_action", "label": "has remediation action", "definition": "Links a finding workflow to a remediation action.", "domain": ["FindingWorkflow"], "range": ["RemediationAction"]},
            {"id": "uses_remediation_evidence", "label": "uses remediation evidence", "definition": "Links a remediation action to reviewed evidence supporting remediation.", "domain": ["RemediationAction"], "range": ["Evidence"]},
            {"id": "has_closure_decision", "label": "has closure decision", "definition": "Links a finding workflow to a closure decision.", "domain": ["FindingWorkflow"], "range": ["FindingClosureDecision"]},
        ],
        "sources": [{
            "id": source_id,
            "title": meta.get("label", run_id),
            "type": "governance-run",
            "authority_level": "internal-governance",
            "version": policy.get("version"),
            "retrieved_date": meta.get("governance_date"),
        }],
        "instances": [], "assertions": [], "competency_questions": [], "rules": [],
        "governance_metadata": {
            "governance_run_id": run_id,
            "governance_policy_id": policy.get("id"),
            "source_reviewed_sha256": digest(args.reviewed),
            "source_manifest_sha256": digest(args.governance_manifest),
            "source_policy_sha256": digest(args.governance_policy),
        },
    }

    governed: list[dict] = []
    contested: list[str] = []

    for case in manifest.get("conclusion_cases") or []:
        cid = case.get("id")
        aid = case.get("assessment_id")
        matches = [c for c in conclusions if props(c).get("source_assessment_id") == aid]
        if len(matches) != 1:
            errors.append(f"{cid}: expected exactly one reviewer-level ComplianceConclusion for assessment {aid}, found {len(matches)}")
            continue
        conclusion = matches[0]
        state = props(conclusion).get("conclusion_state")
        rule = (policy.get("conclusion_rules") or {}).get(state)
        if rule is None:
            errors.append(f"{cid}: no governance rule exists for conclusion state {state!r}")
            continue
        if rule.get("governable") is False:
            errors.append(f"{cid}: conclusion state {state!r} is not governable")
            continue

        case_obj = {"id": cid, "type": "GovernanceCase", "label": case.get("label", cid), "properties": {"assessment_id": aid, "source_conclusion_id": conclusion.get("id"), "source_conclusion_state": state, "governance_state": "pending", "policy_id": policy.get("id")}}
        overlay["instances"].append(case_obj)
        overlay["assertions"].append(assertion(source_id, cid, cid, "governs_conclusion", conclusion["id"]))

        seen: set[str] = set()
        approval_reviewers: list[dict] = []
        approve_count = reject_count = 0
        for vote in case.get("votes") or []:
            vid, rid = vote.get("id"), vote.get("reviewer_id")
            reviewer = authorize(rid, "conclusion_vote", vid)
            if not reviewer:
                continue
            if policy.get("require_distinct_voters") and rid in seen:
                errors.append(f"{cid}: duplicate governance voter {rid}")
                continue
            seen.add(rid)
            if policy.get("require_attestation"):
                ok, detail = attestation_ok(vote.get("attestation"))
                if not ok:
                    errors.append(f"{vid}: {detail}")
                    continue
            choice = vote.get("vote")
            if choice not in {"approve", "reject", "abstain"}:
                errors.append(f"{vid}: unsupported vote {choice!r}")
                continue
            if choice == "approve":
                approve_count += 1
                approval_reviewers.append(reviewer)
            elif choice == "reject":
                reject_count += 1
            overlay["instances"].append({"id": vid, "type": "GovernanceVote", "label": vote.get("label", vid), "properties": {"reviewer_id": rid, "reviewer_role": reviewer.get("role"), "vote": choice, "rationale": vote.get("rationale"), "governance_date": meta.get("governance_date")}})
            overlay["assertions"].append(assertion(source_id, vid, cid, "has_governance_vote", vid))
            if vote.get("attestation"):
                attid = stable_id("GOVATT7", vid)
                overlay["instances"].append({"id": attid, "type": "GovernanceAttestation", "label": f"Attestation for {vid}", "properties": dict(vote["attestation"], reviewer_id=rid)})
                overlay["assertions"].append(assertion(source_id, vid, vid, "has_attestation", attid))

        conflict = approve_count > 0 and reject_count > 0
        if conflict:
            contested.append(cid)
            case_obj["properties"]["governance_state"] = "contested"
            recon = case.get("reconciliation")
            if not recon and (policy.get("conflict_policy") or {}).get("reconciliation_required_for_conflict"):
                errors.append(f"{cid}: conflicting qualified votes require reconciliation")
                continue
            if recon:
                reviewer = authorize(recon.get("reviewer_id"), "reconciliation", recon.get("id"))
                if not reviewer:
                    continue
                ok, detail = attestation_ok(recon.get("attestation"))
                if policy.get("require_attestation") and not ok:
                    errors.append(f"{recon.get('id')}: {detail}")
                    continue
                action = recon.get("action")
                allowed = (policy.get("conflict_policy") or {}).get("allowed_reconciliation_actions") or []
                if action not in allowed:
                    errors.append(f"{recon.get('id')}: unsupported reconciliation action {action!r}")
                    continue
                overlay["instances"].append({"id": recon["id"], "type": "GovernanceReconciliation", "label": recon.get("label", recon["id"]), "properties": {"reviewer_id": reviewer["id"], "action": action, "rationale": recon.get("rationale"), "governance_date": meta.get("governance_date")}})
                overlay["assertions"].append(assertion(source_id, recon["id"], cid, "governance_reconciled_by", recon["id"]))
                attid = stable_id("GOVATT7", recon["id"])
                overlay["instances"].append({"id": attid, "type": "GovernanceAttestation", "label": f"Attestation for {recon['id']}", "properties": dict(recon.get("attestation") or {}, reviewer_id=reviewer["id"])})
                overlay["assertions"].append(assertion(source_id, recon["id"], recon["id"], "has_attestation", attid))
                if action == "needs_more_evidence":
                    case_obj["properties"]["governance_state"] = "deferred"
                    continue
                if action == "uphold_rejection":
                    case_obj["properties"]["governance_state"] = "rejected"
                    continue
                if action == "uphold_approval":
                    reject_count = 0

        quorum = int(rule.get("quorum", 0))
        if approve_count < quorum:
            case_obj["properties"]["governance_state"] = "pending_quorum"
            continue
        if rule.get("approval_mode") == "unanimous" and reject_count:
            case_obj["properties"]["governance_state"] = "rejected"
            continue
        required_roles = set(rule.get("required_roles") or [])
        roles = {r.get("role") for r in approval_reviewers}
        if required_roles - roles:
            errors.append(f"{cid}: approval quorum missing required roles {sorted(required_roles - roles)}")
            continue
        source_reviewer = props(conclusion).get("reviewer_id")
        if rule.get("require_independent_from_source_review") and not any(r.get("id") != source_reviewer for r in approval_reviewers):
            errors.append(f"{cid}: policy requires at least one approving reviewer independent from source reviewer {source_reviewer}")
            continue

        gcid = stable_id("GOVCON7", cid, conclusion["id"], state)
        overlay["instances"].append({"id": gcid, "type": "GovernedConclusion", "label": f"Governed conclusion for {aid}", "properties": {"conclusion_state": state, "source_conclusion_id": conclusion["id"], "source_assessment_id": aid, "governance_case_id": cid, "governance_date": meta.get("governance_date"), "quorum_achieved": approve_count, "status": "governed"}})
        overlay["assertions"].append(assertion(source_id, cid, cid, "governance_results_in", gcid))
        case_obj["properties"]["governance_state"] = "approved"
        governed.append({"case_id": cid, "assessment_id": aid, "state": state, "governed_conclusion_id": gcid})

    closed_findings: list[str] = []
    contested_findings: list[str] = []
    for workflow in manifest.get("finding_workflows") or []:
        wid, fid = workflow.get("id"), workflow.get("finding_id")
        finding = inst.get(fid)
        if not finding or finding.get("type") != "Finding":
            errors.append(f"{wid}: finding {fid!r} not found")
            continue
        severity = workflow.get("severity") or props(finding).get("severity") or "medium"
        frule = (policy.get("finding_rules") or {}).get(severity)
        if frule is None:
            errors.append(f"{wid}: no finding governance rule exists for severity {severity!r}")
            continue
        owner = authorize(workflow.get("owner_id"), "finding_owner", wid)
        if not owner:
            continue
        wobj = {"id": wid, "type": "FindingWorkflow", "label": workflow.get("label", wid), "properties": {"finding_id": fid, "severity": severity, "owner_id": owner["id"], "lifecycle_state": props(finding).get("status", "open"), "governance_date": meta.get("governance_date")}}
        overlay["instances"].append(wobj)
        overlay["assertions"].append(assertion(source_id, wid, wid, "workflow_for_finding", fid))

        last_state = wobj["properties"]["lifecycle_state"]
        remediation_evidence: list[str] = []
        allowed_transitions = {
            "open": {"accepted"}, "accepted": {"remediation_in_progress", "remediated"},
            "remediation_in_progress": {"remediated"}, "remediated": set(), "closed": set(),
        }
        for idx, action in enumerate(workflow.get("actions") or [], start=1):
            state = action.get("state")
            if state not in allowed_transitions.get(last_state, set()):
                errors.append(f"{wid}: invalid finding transition {last_state!r} -> {state!r}")
                break
            refs = list(action.get("evidence_refs") or [])
            if state == "remediated" and frule.get("require_remediation_evidence") and not refs:
                errors.append(f"{wid}: remediated state requires reviewed remediation evidence")
                break
            valid_refs: list[str] = []
            for ref in refs:
                evidence = inst.get(ref)
                if not evidence or evidence.get("type") != "Evidence":
                    errors.append(f"{wid}: remediation evidence {ref!r} not found")
                    continue
                ep = props(evidence)
                if ep.get("review_state") != "accepted":
                    errors.append(f"{wid}: remediation evidence {ref} is not reviewed/accepted")
                    continue
                if not ep.get("source_locator") or not ep.get("source_uri"):
                    errors.append(f"{wid}: remediation evidence {ref} lacks source provenance")
                    continue
                valid_refs.append(ref)
                remediation_evidence.append(ref)
            if state == "remediated" and frule.get("require_remediation_evidence") and len(valid_refs) != len(refs):
                continue
            raid = stable_id("REMACT7", wid, idx, state)
            overlay["instances"].append({"id": raid, "type": "RemediationAction", "label": f"{fid} {state}", "properties": {"state": state, "date": action.get("date"), "rationale": action.get("rationale"), "owner_id": owner["id"], "evidence_refs": valid_refs}})
            overlay["assertions"].append(assertion(source_id, raid, wid, "has_remediation_action", raid))
            for ref in valid_refs:
                overlay["assertions"].append(assertion(source_id, raid, raid, "uses_remediation_evidence", ref))
            last_state = state
            wobj["properties"]["lifecycle_state"] = state

        votes = workflow.get("closure_votes") or []
        if votes:
            if last_state != "remediated":
                errors.append(f"{wid}: closure voting requires finding lifecycle state remediated, got {last_state!r}")
                continue
            if frule.get("require_remediation_evidence") and not remediation_evidence:
                errors.append(f"{wid}: closure requires accepted remediation evidence")
                continue
            approvals: list[dict] = []
            reject_count = 0
            seen: set[str] = set()
            for vote in votes:
                reviewer = authorize(vote.get("reviewer_id"), "finding_closure", vote.get("id"))
                if not reviewer:
                    continue
                rid = reviewer["id"]
                if frule.get("require_distinct_closure_reviewers") and rid in seen:
                    errors.append(f"{wid}: duplicate closure reviewer {rid}")
                    continue
                seen.add(rid)
                if frule.get("require_owner_verifier_separation") and rid == owner["id"]:
                    errors.append(f"{wid}: remediation owner {rid} cannot verify closure")
                    continue
                ok, detail = attestation_ok(vote.get("attestation"))
                if policy.get("require_attestation") and not ok:
                    errors.append(f"{vote.get('id')}: {detail}")
                    continue
                choice = vote.get("vote")
                if choice not in {"approve", "reject", "abstain"}:
                    errors.append(f"{vote.get('id')}: unsupported closure vote {choice!r}")
                    continue
                if choice == "approve":
                    approvals.append(reviewer)
                elif choice == "reject":
                    reject_count += 1
                overlay["instances"].append({"id": vote["id"], "type": "FindingClosureDecision", "label": vote.get("label", vote["id"]), "properties": {"reviewer_id": rid, "reviewer_role": reviewer.get("role"), "vote": choice, "rationale": vote.get("rationale"), "closure_date": meta.get("governance_date")}})
                overlay["assertions"].append(assertion(source_id, vote["id"], wid, "has_closure_decision", vote["id"]))
                if vote.get("attestation"):
                    attid = stable_id("GOVATT7", vote["id"])
                    overlay["instances"].append({"id": attid, "type": "GovernanceAttestation", "label": f"Attestation for {vote['id']}", "properties": dict(vote.get("attestation") or {}, reviewer_id=rid)})
                    overlay["assertions"].append(assertion(source_id, vote["id"], vote["id"], "has_attestation", attid))
            if frule.get("closure_approval_mode") == "unanimous" and reject_count:
                wobj["properties"]["lifecycle_state"] = "closure_contested"
                contested_findings.append(fid)
            elif len(approvals) >= int(frule.get("closure_quorum", 1)):
                wobj["properties"]["lifecycle_state"] = "closed"
                wobj["properties"]["closed_date"] = meta.get("governance_date")
                closed_findings.append(fid)
            else:
                wobj["properties"]["lifecycle_state"] = "closure_pending"

    report = {
        "governance_run_id": run_id,
        "governance_policy_id": policy.get("id"),
        "governed_conclusions": governed,
        "contested_cases": contested,
        "closed_findings": closed_findings,
        "contested_findings": contested_findings,
        "errors": errors,
        "warnings": warnings,
    }
    overlay["governance_metadata"].update({"governed_conclusions": len(governed), "contested_cases": len(contested), "closed_findings": len(closed_findings), "contested_findings": len(contested_findings), "errors": errors, "warnings": warnings})

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    ydump(overlay, args.output)

    print(f"Governance run: {run_id}")
    print(f"Governed conclusions: {len(governed)} | Contested cases: {len(contested)} | Closed findings: {len(closed_findings)} | Contested findings: {len(contested_findings)}")
    for item in governed:
        print(f"- {item['assessment_id']}: {item['state']} ({item['governed_conclusion_id']})")
    print(f"Warnings: {len(warnings)} | Errors: {len(errors)}")
    for x in warnings:
        print(f"WARNING: {x}")
    for x in errors:
        print(f"ERROR: {x}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
