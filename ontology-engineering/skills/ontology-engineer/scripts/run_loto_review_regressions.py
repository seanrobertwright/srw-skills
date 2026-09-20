#!/usr/bin/env python3
"""Run v0.6 LOTO ingestion -> evaluation -> review -> re-evaluation regressions."""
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
VALIDATE = HERE / "validate_ontology.py"
INGEST_MANIFEST = LOTO / "ingestion-manifest-v0.5.yaml"
BASE = LOTO / "ontology-v0.4-evaluation.yaml"
EVAL_POLICY = LOTO / "evaluation-policy-v0.4.yaml"
REVIEW_MANIFEST = LOTO / "review-manifest-v0.6.yaml"
REVIEW_POLICY = LOTO / "review-policy-v0.6.yaml"

EXPECTED_REVIEWED = {
    "OA5-AUTH-TRAINING": ("applicable", "sufficient", "appears_satisfied"),
    "OA5-AFFECTED-TRAINING": ("applicable", "partial", "undetermined"),
    "OA5-ANNUAL-INSPECTION": ("applicable", "sufficient", "appears_not_satisfied"),
    "OA5-STORED-ENERGY": ("applicable", "sufficient", "appears_not_satisfied"),
    "OA5-VERIFY-ISOLATION": ("applicable", "sufficient", "appears_satisfied"),
}
EXPECTED_FINALS = {
    "OA5-AUTH-TRAINING": "compliant",
    "OA5-ANNUAL-INSPECTION": "noncompliant",
    "OA5-VERIFY-ISOLATION": "compliant",
}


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


def run_review(ingestion: Path, evaluation: Path, manifest: Path, output: Path, report: Path) -> subprocess.CompletedProcess[str]:
    return run([
        sys.executable, str(REVIEW),
        "--ingestion", str(ingestion),
        "--evaluation", str(evaluation),
        "--evaluation-policy", str(EVAL_POLICY),
        "--review-manifest", str(manifest),
        "--review-policy", str(REVIEW_POLICY),
        "--output", str(output),
        "--report", str(report),
    ])


def main() -> int:
    review_fixture = yaml.safe_load(REVIEW_MANIFEST.read_text(encoding="utf-8")) or {}

    with tempfile.TemporaryDirectory(prefix="ontology-review-") as tmp:
        tmpdir = Path(tmp)
        ingestion = tmpdir / "ontology-v0.5-ingested.yaml"
        ingestion_report = tmpdir / "ingestion-report.json"
        pre_eval = tmpdir / "pre-review-evaluation.json"
        reviewed = tmpdir / "ontology-v0.6-reviewed.yaml"
        review_report = tmpdir / "review-report.json"

        result = run([
            sys.executable, str(INGEST), str(INGEST_MANIFEST),
            "--base", str(BASE), "--output", str(ingestion), "--report", str(ingestion_report),
        ])
        if result.returncode:
            return fail("v0.5 ingestion failed")

        result = run([
            sys.executable, str(EVALUATE), str(ingestion), str(EVAL_POLICY),
            "--json-out", str(pre_eval),
        ])
        if result.returncode:
            return fail("pre-review evaluation failed")

        ingestion_before = ingestion.read_bytes()
        pre_eval_before = pre_eval.read_bytes()

        result = run_review(ingestion, pre_eval, REVIEW_MANIFEST, reviewed, review_report)
        if result.returncode:
            return fail("review materializer returned non-zero for valid fixture")
        if ingestion.read_bytes() != ingestion_before:
            return fail("review materialization mutated the ingestion layer")
        if pre_eval.read_bytes() != pre_eval_before:
            return fail("review materialization mutated the pre-review evaluation layer")

        report = json.loads(review_report.read_text(encoding="utf-8"))
        if report.get("errors"):
            return fail(f"valid review fixture reported errors: {report['errors']!r}")
        if len(report.get("final_conclusions") or []) != 3:
            return fail(f"expected 3 final conclusions, got {report.get('final_conclusions')!r}")
        finals = {x.get("assessment"): x.get("state") for x in report.get("final_conclusions") or []}
        if finals != EXPECTED_FINALS:
            return fail(f"final conclusion mismatch: expected {EXPECTED_FINALS!r}, got {finals!r}")

        reval = report.get("reviewed_evaluation") or {}
        rows = {x.get("assessment_id"): x for x in reval.get("assessments") or []}
        for aid, expected in EXPECTED_REVIEWED.items():
            row = rows.get(aid)
            if not row:
                return fail(f"reviewed re-evaluation missing {aid}")
            actual = (row.get("applicability_state"), row.get("evidence_state"), row.get("candidate_conclusion"))
            if actual != expected:
                return fail(f"{aid}: expected reviewed state {expected}, got {actual}")

        model = yaml.safe_load(reviewed.read_text(encoding="utf-8")) or {}
        if any(Path(x).name == ingestion.name for x in model.get("imports") or []):
            return fail("reviewed projection imports the raw ingestion overlay")
        local_assertions = list(model.get("assertions") or [])
        if any(a.get("assertion_method") != "human_asserted" for a in local_assertions):
            return fail("reviewed projection contains a non-human-asserted local assertion")
        if any(a.get("verification_state") != "verified" for a in local_assertions):
            return fail("reviewed projection contains an unverified local assertion")

        inst = {x.get("id"): x for x in model.get("instances") or [] if x.get("id")}
        jane = inst.get("TRN5-JANE-2026")
        inspection = inst.get("INSP5-2025-COATER-002")
        if not jane or (jane.get("properties") or {}).get("review_state") != "accept":
            return fail("accepted Jane training entity was not materialized as reviewed")
        if not inspection or (inspection.get("properties") or {}).get("review_state") != "correct":
            return fail("corrected inspection entity was not materialized")
        if (inspection.get("properties") or {}).get("certification_complete") is not False:
            return fail("inspection correction did not override certification_complete")

        reviews = [x for x in model.get("instances") or [] if x.get("type") == "HumanReview"]
        review_decisions = sorted((x.get("properties") or {}).get("decision") for x in reviews)
        if review_decisions.count("approved") != 3 or review_decisions.count("rejected") != 1 or review_decisions.count("needs_more_evidence") != 1:
            return fail(f"unexpected HumanReview decision distribution: {review_decisions!r}")
        if any((x.get("properties") or {}).get("source_assessment_id") in {"OA5-AFFECTED-TRAINING", "OA5-STORED-ENERGY"} for x in model.get("instances") or [] if x.get("type") == "ComplianceConclusion"):
            return fail("rejected/needs-more-evidence assessment produced a final conclusion")
        if not any(x.get("type") == "SupersessionRecord" for x in model.get("instances") or []):
            return fail("supersession record was not materialized")

        validated = run([sys.executable, str(VALIDATE), str(reviewed)])
        if validated.returncode:
            return fail("reviewed projection failed structural validation")
        if "Errors: 0" not in validated.stdout or "Warnings: 0" not in validated.stdout:
            return fail("reviewed projection did not validate with zero errors/warnings")

        bad_qual = copy.deepcopy(review_fixture)
        bad_qual["reviewers"].append({
            "id": "REVIEWER-JUNIOR",
            "label": "Fictional Junior Reviewer",
            "role": "safety_coordinator",
            "qualifications": [{
                "code": "loto_domain_reviewer", "status": "active",
                "valid_from": "2026-01-01", "valid_until": "2027-12-31",
                "basis": "Fictional limited domain qualification",
            }],
        })
        for decision in bad_qual.get("assessment_decisions") or []:
            if decision.get("target_id") == "OA5-ANNUAL-INSPECTION":
                decision["reviewer_id"] = "REVIEWER-JUNIOR"
        bad_qual_manifest = tmpdir / "bad-qualification-review.yaml"
        bad_qual_output = tmpdir / "bad-qualification-output.yaml"
        bad_qual_report = tmpdir / "bad-qualification-report.json"
        write_yaml(bad_qual_manifest, bad_qual)
        result = run_review(ingestion, pre_eval, bad_qual_manifest, bad_qual_output, bad_qual_report)
        if result.returncode == 0:
            return fail("under-qualified assessment reviewer was allowed to finalize review")
        qreport = json.loads(bad_qual_report.read_text(encoding="utf-8"))
        if "qualification loto_compliance_reviewer not found" not in "\n".join(qreport.get("errors") or []):
            return fail("under-qualified reviewer error was not reported")

        bad_upgrade = copy.deepcopy(review_fixture)
        for decision in bad_upgrade.get("collection_decisions") or []:
            if decision.get("target_id") == "COL5-TRAINING-SEARCH":
                decision["action"] = "downgrade"
                decision["coverage_override"] = "complete"
        bad_upgrade_manifest = tmpdir / "bad-upgrade-review.yaml"
        bad_upgrade_output = tmpdir / "bad-upgrade-output.yaml"
        bad_upgrade_report = tmpdir / "bad-upgrade-report.json"
        write_yaml(bad_upgrade_manifest, bad_upgrade)
        result = run_review(ingestion, pre_eval, bad_upgrade_manifest, bad_upgrade_output, bad_upgrade_report)
        if result.returncode == 0:
            return fail("review was allowed to upgrade partial evidence to complete")
        ureport = json.loads(bad_upgrade_report.read_text(encoding="utf-8"))
        if "cannot upgrade coverage" not in "\n".join(ureport.get("errors") or []):
            return fail("coverage-upgrade error was not reported")

        # Safety regression 3: the reviewed evidence scope changes after pre-review evaluation.
        # Downgrading the controlled procedure collection from complete to partial must turn the
        # stored-energy adverse candidate into undetermined. Trying to approve the stale
        # pre-review candidate must therefore fail.
        stale_approval = copy.deepcopy(review_fixture)
        for decision in stale_approval.get("collection_decisions") or []:
            if decision.get("target_id") == "COL5-PROCEDURE-R4":
                decision["action"] = "downgrade"
                decision["coverage_override"] = "partial"
                decision["rationale"] = "Synthetic regression: reviewer determines procedure evidence scope is only partial."
        for decision in stale_approval.get("assessment_decisions") or []:
            if decision.get("target_id") == "OA5-STORED-ENERGY":
                decision["action"] = "approve"
                decision["rationale"] = "Synthetic regression: attempt to approve the stale pre-review adverse candidate."
        stale_manifest = tmpdir / "stale-approval-review.yaml"
        stale_output = tmpdir / "stale-approval-output.yaml"
        stale_report = tmpdir / "stale-approval-report.json"
        write_yaml(stale_manifest, stale_approval)
        result = run_review(ingestion, pre_eval, stale_manifest, stale_output, stale_report)
        if result.returncode == 0:
            return fail("stale pre-review adverse candidate was approved after evidence scope was downgraded")
        sreport = json.loads(stale_report.read_text(encoding="utf-8"))
        text = "\n".join(sreport.get("errors") or [])
        if "cannot be approved into a final conclusion" not in text and "approval requires" not in text:
            return fail("reviewed-state re-evaluation gate did not report the stale-approval error")
        reviewed_rows = {x.get("assessment_id"): x for x in (sreport.get("reviewed_evaluation") or {}).get("assessments") or []}
        stored_after_downgrade = reviewed_rows.get("OA5-STORED-ENERGY") or {}
        if stored_after_downgrade.get("evidence_state") != "partial" or stored_after_downgrade.get("candidate_conclusion") != "undetermined":
            return fail(f"stored-energy assessment should become partial/undetermined after downgrade, got {stored_after_downgrade!r}")

    print("LOTO v0.6 reviewed-state materialization regression passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
