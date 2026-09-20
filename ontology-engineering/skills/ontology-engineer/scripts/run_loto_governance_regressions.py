#!/usr/bin/env python3
"""Run the LOTO v0.7 governance workflow regression suite end to end."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required. Install with: python -m pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
LOTO = SKILL / "examples" / "loto"
INGEST = HERE / "ingest_evidence.py"
EVALUATE = HERE / "evaluate_obligations.py"
REVIEW = HERE / "materialize_reviewed_state.py"
GOVERN = HERE / "apply_governance.py"
VALIDATE = HERE / "validate_ontology.py"
BASE = LOTO / "ontology-v0.4-evaluation.yaml"
INGEST_MANIFEST = LOTO / "ingestion-manifest-v0.5.yaml"
EVAL_POLICY = LOTO / "evaluation-policy-v0.4.yaml"
REVIEW_MANIFEST = LOTO / "review-manifest-v0.6.yaml"
REVIEW_POLICY = LOTO / "review-policy-v0.6.yaml"
GOV_MANIFEST = LOTO / "governance-manifest-v0.7.yaml"
GOV_POLICY = LOTO / "governance-policy-v0.7.yaml"
REMEDIATION = LOTO / "remediation-evidence-v0.7.yaml"


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(cmd, text=True, capture_output=True)
    print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    return result


def fail(message: str) -> int:
    print(f"REGRESSION FAILURE: {message}", file=sys.stderr)
    return 1


def write_yaml(path: Path, data: dict) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")


def govern(root: Path, manifest: Path, output: Path, report: Path) -> subprocess.CompletedProcess[str]:
    return run([
        sys.executable, str(GOVERN),
        "--reviewed", str(root),
        "--governance-manifest", str(manifest),
        "--governance-policy", str(GOV_POLICY),
        "--output", str(output),
        "--report", str(report),
    ])


def main() -> int:
    fixture = yaml.safe_load(GOV_MANIFEST.read_text(encoding="utf-8")) or {}
    remediation_fixture = yaml.safe_load(REMEDIATION.read_text(encoding="utf-8")) or {}

    with tempfile.TemporaryDirectory(prefix="ontology-governance-") as tmp:
        t = Path(tmp)
        ingested = t / "v05-ingested.yaml"
        ingest_report = t / "ingestion.json"
        pre_eval = t / "pre-eval.json"
        reviewed = t / "v06-reviewed.yaml"
        review_report = t / "review.json"
        root = t / "governance-input.yaml"
        governed = t / "v07-governed.yaml"
        gov_report = t / "governance.json"

        if run([sys.executable, str(INGEST), str(INGEST_MANIFEST), "--base", str(BASE), "--output", str(ingested), "--report", str(ingest_report)]).returncode:
            return fail("v0.5 ingestion failed")
        if run([sys.executable, str(EVALUATE), str(ingested), str(EVAL_POLICY), "--json-out", str(pre_eval)]).returncode:
            return fail("v0.4 evaluation failed")
        if run([
            sys.executable, str(REVIEW), "--ingestion", str(ingested), "--evaluation", str(pre_eval),
            "--evaluation-policy", str(EVAL_POLICY), "--review-manifest", str(REVIEW_MANIFEST),
            "--review-policy", str(REVIEW_POLICY), "--output", str(reviewed), "--report", str(review_report),
        ]).returncode:
            return fail("v0.6 reviewed-state materialization failed")

        write_yaml(root, {
            "ontology": {"id": "governance-input-v07", "name": "Governance input root", "version": "0.7.0", "status": "composed-reviewed-input"},
            "imports": [str(reviewed), str(REMEDIATION.resolve())],
            "classes": [], "predicates": [], "sources": [], "instances": [], "assertions": [], "competency_questions": [], "rules": [],
        })

        reviewed_before = reviewed.read_bytes()
        result = govern(root, GOV_MANIFEST, governed, gov_report)
        if result.returncode:
            return fail("valid governance fixture returned non-zero")
        if reviewed.read_bytes() != reviewed_before:
            return fail("governance mutated the v0.6 reviewed projection")

        report = json.loads(gov_report.read_text(encoding="utf-8"))
        if report.get("errors"):
            return fail(f"valid governance fixture reported errors: {report['errors']!r}")
        governed_rows = {(x.get("assessment_id"), x.get("state")) for x in report.get("governed_conclusions") or []}
        expected = {("OA5-AUTH-TRAINING", "compliant"), ("OA5-ANNUAL-INSPECTION", "noncompliant")}
        if governed_rows != expected:
            return fail(f"governed conclusion mismatch: expected {expected!r}, got {governed_rows!r}")
        if "GOVCASE7-VERIFY-ISOLATION" not in report.get("contested_cases", []):
            return fail("conflicting verification-of-isolation case was not marked contested")
        if report.get("closed_findings") != ["FIND-INSPECTION-OVERDUE"]:
            return fail(f"expected overdue-inspection finding closure, got {report.get('closed_findings')!r}")

        model = yaml.safe_load(governed.read_text(encoding="utf-8")) or {}
        governed_conclusions = [x for x in model.get("instances") or [] if x.get("type") == "GovernedConclusion"]
        if len(governed_conclusions) != 2:
            return fail(f"expected exactly 2 GovernedConclusion objects, found {len(governed_conclusions)}")
        workflows = {x.get("id"): x for x in model.get("instances") or [] if x.get("type") == "FindingWorkflow"}
        if (workflows.get("GOVFIND7-INSPECTION", {}).get("properties") or {}).get("lifecycle_state") != "closed":
            return fail("inspection finding did not reach closed state")
        if (workflows.get("GOVFIND7-AFFECTED-EVIDENCE", {}).get("properties") or {}).get("lifecycle_state") != "accepted":
            return fail("affected-training evidence finding should remain accepted/open")
        attestations = [x for x in model.get("instances") or [] if x.get("type") == "GovernanceAttestation"]
        if len(attestations) < 7:
            return fail(f"expected at least 7 governance attestations, found {len(attestations)}")

        validated = run([sys.executable, str(VALIDATE), str(governed)])
        if validated.returncode or "Errors: 0" not in validated.stdout or "Warnings: 0" not in validated.stdout:
            return fail("governance overlay failed structural validation")

        # Safety regression 1: remove the Operations vote; the adverse conclusion must not become governed.
        no_quorum = copy.deepcopy(fixture)
        for case in no_quorum.get("conclusion_cases") or []:
            if case.get("assessment_id") == "OA5-ANNUAL-INSPECTION":
                case["votes"] = [v for v in case.get("votes") or [] if v.get("reviewer_id") != "REVIEWER-OPS-MGR"]
        m = t / "no-quorum.yaml"; o = t / "no-quorum-out.yaml"; r = t / "no-quorum.json"
        write_yaml(m, no_quorum)
        if govern(root, m, o, r).returncode:
            return fail("missing-quorum case should remain pending rather than crash governance")
        jr = json.loads(r.read_text(encoding="utf-8"))
        if any(x.get("assessment_id") == "OA5-ANNUAL-INSPECTION" for x in jr.get("governed_conclusions") or []):
            return fail("high-risk adverse conclusion was governed without required quorum")

        # Safety regression 2: remove an attestation from a governance vote.
        no_att = copy.deepcopy(fixture)
        for case in no_att.get("conclusion_cases") or []:
            if case.get("assessment_id") == "OA5-ANNUAL-INSPECTION":
                case["votes"][1].pop("attestation", None)
        m = t / "no-attestation.yaml"; o = t / "no-attestation-out.yaml"; r = t / "no-attestation.json"
        write_yaml(m, no_att)
        result = govern(root, m, o, r)
        if result.returncode == 0:
            return fail("missing governance attestation did not fail policy validation")
        if "attestation is required" not in "\n".join(json.loads(r.read_text(encoding="utf-8")).get("errors") or []):
            return fail("missing-attestation error was not reported")

        # Safety regression 3: remediation owner attempts to verify closure.
        owner_closes = copy.deepcopy(fixture)
        wf = next(x for x in owner_closes["finding_workflows"] if x["finding_id"] == "FIND-INSPECTION-OVERDUE")
        wf["closure_votes"][0]["reviewer_id"] = "REVIEWER-OPS-MGR"
        m = t / "owner-closes.yaml"; o = t / "owner-closes-out.yaml"; r = t / "owner-closes.json"
        write_yaml(m, owner_closes)
        result = govern(root, m, o, r)
        if result.returncode == 0:
            return fail("remediation owner was allowed to verify their own finding closure")
        if "cannot verify closure" not in "\n".join(json.loads(r.read_text(encoding="utf-8")).get("errors") or []):
            return fail("owner/verifier segregation error was not reported")

        # Safety regression 4: remediation evidence loses reviewed acceptance.
        bad_rem = copy.deepcopy(remediation_fixture)
        bad_rem["instances"][0]["properties"]["review_state"] = "candidate"
        bad_rem_path = t / "bad-remediation-evidence.yaml"
        write_yaml(bad_rem_path, bad_rem)
        bad_root = t / "bad-remediation-root.yaml"
        write_yaml(bad_root, {
            "ontology": {"id": "bad-remediation-root", "name": "Bad remediation root", "version": "0.7.0"},
            "imports": [str(reviewed), str(bad_rem_path)], "classes": [], "predicates": [], "sources": [], "instances": [], "assertions": [], "competency_questions": [], "rules": [],
        })
        o = t / "bad-remediation-out.yaml"; r = t / "bad-remediation.json"
        result = govern(bad_root, GOV_MANIFEST, o, r)
        if result.returncode == 0:
            return fail("unreviewed remediation evidence was allowed to support closure")
        if "not reviewed/accepted" not in "\n".join(json.loads(r.read_text(encoding="utf-8")).get("errors") or []):
            return fail("unreviewed-remediation-evidence error was not reported")

        # Safety regression 5: conflicting votes without reconciliation must fail.
        no_recon = copy.deepcopy(fixture)
        for case in no_recon.get("conclusion_cases") or []:
            if case.get("assessment_id") == "OA5-VERIFY-ISOLATION":
                case.pop("reconciliation", None)
        m = t / "no-reconciliation.yaml"; o = t / "no-reconciliation-out.yaml"; r = t / "no-reconciliation.json"
        write_yaml(m, no_recon)
        result = govern(root, m, o, r)
        if result.returncode == 0:
            return fail("conflicting governance votes were allowed without reconciliation")
        if "require reconciliation" not in "\n".join(json.loads(r.read_text(encoding="utf-8")).get("errors") or []):
            return fail("missing-reconciliation error was not reported")

        # Safety regression 6: numeric closure quorum cannot override a qualified rejection under unanimous policy.
        closure_dissent = copy.deepcopy(fixture)
        wf = next(x for x in closure_dissent["finding_workflows"] if x["finding_id"] == "FIND-INSPECTION-OVERDUE")
        wf["closure_votes"].append({
            "id": "GOVCLOSE7-INSPECTION-DISSENT",
            "reviewer_id": "REVIEWER-GOV-DIRECTOR",
            "vote": "reject",
            "rationale": "Synthetic regression: governance dissent blocks unanimous closure.",
            "attestation": {"method": "typed_acknowledgement", "signed_at": "2026-08-25T15:45:00-04:00", "statement": "I attest that I reject closure pending additional verification."},
        })
        # Give the reconciler a closure qualification only for this synthetic regression.
        reviewer = next(x for x in closure_dissent["reviewers"] if x["id"] == "REVIEWER-GOV-DIRECTOR")
        reviewer["qualifications"].append({"code": "finding_closure_reviewer", "status": "active", "valid_from": "2026-01-01", "valid_until": "2027-12-31", "basis": "Synthetic closure qualification for dissent regression"})
        m = t / "closure-dissent.yaml"; o = t / "closure-dissent-out.yaml"; r = t / "closure-dissent.json"
        write_yaml(m, closure_dissent)
        result = govern(root, m, o, r)
        if result.returncode:
            return fail("qualified closure dissent should produce a contested workflow, not a governance engine error")
        dr = json.loads(r.read_text(encoding="utf-8"))
        if "FIND-INSPECTION-OVERDUE" in dr.get("closed_findings", []):
            return fail("finding closed despite qualified rejection under unanimous closure policy")
        if "FIND-INSPECTION-OVERDUE" not in dr.get("contested_findings", []):
            return fail("qualified closure rejection was not preserved as a contested finding")

    print("LOTO v0.7 governance workflow regression passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
