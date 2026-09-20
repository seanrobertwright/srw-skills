#!/usr/bin/env python3
"""Run v0.5 LOTO ingestion -> evaluation -> validation safety regressions."""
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
VALIDATE = HERE / "validate_ontology.py"
MANIFEST = LOTO / "ingestion-manifest-v0.5.yaml"
BASE = LOTO / "ontology-v0.4-evaluation.yaml"
POLICY = LOTO / "evaluation-policy-v0.4.yaml"

EXPECTED = {
    "OA5-AUTH-TRAINING": ("applicable", "sufficient", "appears_satisfied"),
    "OA5-AFFECTED-TRAINING": ("applicable", "partial", "undetermined"),
    "OA5-ANNUAL-INSPECTION": ("applicable", "sufficient", "appears_not_satisfied"),
    "OA5-STORED-ENERGY": ("applicable", "sufficient", "appears_not_satisfied"),
    "OA5-VERIFY-ISOLATION": ("applicable", "sufficient", "appears_satisfied"),
}
EXPECTED_COVERAGE = {
    "COL5-PROCEDURE-R4": "complete",
    "COL5-TRAINING-SEARCH": "partial",
    "COL5-INSPECTION-REGISTER": "complete",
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


def ingest(manifest: Path, output: Path, report: Path) -> subprocess.CompletedProcess[str]:
    return run([
        sys.executable, str(INGEST), str(manifest),
        "--base", str(BASE), "--output", str(output), "--report", str(report),
    ])


def main() -> int:
    source_manifest = yaml.safe_load(MANIFEST.read_text(encoding="utf-8")) or {}

    with tempfile.TemporaryDirectory(prefix="ontology-ingestion-") as tmp:
        tmpdir = Path(tmp)
        overlay = tmpdir / "ontology-v0.5-ingested.yaml"
        ingest_report = tmpdir / "ingestion-report.json"
        evaluation_report = tmpdir / "evaluation-report.json"

        # Happy path.
        result = ingest(MANIFEST, overlay, ingest_report)
        if result.returncode:
            return fail("ingestion engine returned non-zero for the valid fixture")

        report = json.loads(ingest_report.read_text(encoding="utf-8"))
        if report.get("collections") != EXPECTED_COVERAGE:
            return fail(f"coverage mismatch: {report.get('collections')!r}")
        if report.get("actual_document_counts") != {
            "COL5-PROCEDURE-R4": 1,
            "COL5-TRAINING-SEARCH": 1,
            "COL5-INSPECTION-REGISTER": 1,
        }:
            return fail(f"unexpected actual document counts: {report.get('actual_document_counts')!r}")
        warnings = "\n".join(report.get("warnings") or [])
        if "semantic_search is non-exhaustive" not in warnings:
            return fail("semantic-search completeness downgrade warning was not emitted")

        model = yaml.safe_load(overlay.read_text(encoding="utf-8")) or {}
        assertions = list(model.get("assertions") or [])
        if not assertions:
            return fail("generated overlay contains no assertions")
        if any(a.get("assertion_method") != "extracted" for a in assertions):
            return fail("ingestion generated a non-extracted assertion")
        if any(a.get("verification_state") != "not_verified" for a in assertions):
            return fail("ingestion generated a verified/non-neutral assertion")
        if any(x.get("type") == "ComplianceConclusion" for x in model.get("instances") or []):
            return fail("ingestion generated a final ComplianceConclusion")
        fragments = [x for x in model.get("instances") or [] if x.get("type") == "EvidenceFragment"]
        if len(fragments) < 6:
            return fail(f"expected at least 6 addressable EvidenceFragment objects, found {len(fragments)}")
        for fragment in fragments:
            props = fragment.get("properties") or {}
            if not any(props.get(key) not in (None, "") for key in ("locator", "page", "section", "row", "cell_range")):
                return fail(f"EvidenceFragment {fragment.get('id')} is missing a source locator")

        evaluated = run([
            sys.executable, str(EVALUATE), str(overlay), str(POLICY),
            "--json-out", str(evaluation_report),
        ])
        if evaluated.returncode:
            return fail("evaluation engine returned non-zero")
        ejson = json.loads(evaluation_report.read_text(encoding="utf-8"))
        rows = {x["assessment_id"]: x for x in ejson.get("assessments") or []}
        for aid, expected in EXPECTED.items():
            row = rows.get(aid)
            if not row:
                return fail(f"missing computed assessment {aid}")
            actual = (row.get("applicability_state"), row.get("evidence_state"), row.get("candidate_conclusion"))
            if actual != expected:
                return fail(f"{aid}: expected {expected}, got {actual}")

        validated = run([sys.executable, str(VALIDATE), str(overlay)])
        if validated.returncode:
            return fail("structural validator returned non-zero")
        if "Errors: 0" not in validated.stdout or "Warnings: 0" not in validated.stdout:
            return fail("structural validator did not report zero errors/warnings")

        # Safety regression 1: manifest-declared received count cannot overrule actual ingested files.
        bad_count = copy.deepcopy(source_manifest)
        for collection in bad_count.get("collections") or []:
            if collection.get("id") == "COL5-PROCEDURE-R4":
                collection["received_item_count"] = 2
        bad_count_manifest = tmpdir / "bad-count-manifest.yaml"
        bad_count_output = tmpdir / "bad-count-overlay.yaml"
        bad_count_report = tmpdir / "bad-count-report.json"
        write_yaml(bad_count_manifest, bad_count)
        result = ingest(bad_count_manifest, bad_count_output, bad_count_report)
        if result.returncode:
            return fail("count-mismatch fixture should downgrade coverage, not fail ingestion")
        bad_report = json.loads(bad_count_report.read_text(encoding="utf-8"))
        if bad_report.get("collections", {}).get("COL5-PROCEDURE-R4") == "complete":
            return fail("declared received count mismatch was allowed to retain complete coverage")
        if "actual ingested document count=1" not in "\n".join(bad_report.get("warnings") or []):
            return fail("actual-document-count mismatch warning was not emitted")

        # Safety regression 2: source fragments without an addressable locator must fail ingestion.
        bad_locator = copy.deepcopy(source_manifest)
        first_fragment = bad_locator["documents"][0]["fragments"][0]
        for key in ("locator", "page", "section", "row", "cell_range"):
            first_fragment[key] = None
        bad_locator_manifest = tmpdir / "bad-locator-manifest.yaml"
        bad_locator_output = tmpdir / "bad-locator-overlay.yaml"
        bad_locator_report = tmpdir / "bad-locator-report.json"
        write_yaml(bad_locator_manifest, bad_locator)
        result = ingest(bad_locator_manifest, bad_locator_output, bad_locator_report)
        if result.returncode == 0:
            return fail("fragment without an addressable source locator did not fail ingestion")
        locator_report = json.loads(bad_locator_report.read_text(encoding="utf-8"))
        if "no addressable source locator" not in "\n".join(locator_report.get("errors") or []):
            return fail("missing-locator error was not reported")

    print("LOTO v0.5 evidence-ingestion regression passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
