#!/usr/bin/env python3
"""Run the LOTO v0.4 computed-evaluation regression fixture."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOTO = ROOT / "examples" / "loto"
EVALUATOR = Path(__file__).resolve().parent / "evaluate_obligations.py"
VALIDATOR = Path(__file__).resolve().parent / "validate_ontology.py"
ONTOLOGY = LOTO / "ontology-v0.4-evaluation.yaml"
POLICY = LOTO / "evaluation-policy-v0.4.yaml"

EXPECTED = {
    "OA4-AUTH-TRAINING": ("applicable", "sufficient", "appears_satisfied"),
    "OA4-AFFECTED-TRAINING": ("applicable", "partial", "undetermined"),
    "OA4-ANNUAL-INSPECTION": ("applicable", "sufficient", "appears_not_satisfied"),
    "OA4-STORED-ENERGY": ("applicable", "sufficient", "appears_not_satisfied"),
    "OA4-VERIFY-ISOLATION": ("applicable", "sufficient", "appears_satisfied"),
    "OA4-NOT-APPLICABLE": ("not_applicable", "not_required", "not_applicable"),
    "OA4-CONFLICTING-TRAINING": ("applicable", "conflicting", "undetermined"),
    "OA4-STORED-ENERGY-UNBOUNDED": ("applicable", "insufficient", "undetermined"),
    "OA4-UNKNOWN-APPLICABILITY": ("unknown", "unknown", "undetermined"),
}


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def main() -> int:
    failures: list[str] = []

    with tempfile.TemporaryDirectory() as tmp:
        report_path = Path(tmp) / "evaluation.json"
        evaluation = run([
            sys.executable,
            str(EVALUATOR),
            str(ONTOLOGY),
            str(POLICY),
            "--json-out",
            str(report_path),
        ])
        print(evaluation.stdout, end="")
        if evaluation.stderr:
            print(evaluation.stderr, file=sys.stderr, end="")
        if evaluation.returncode != 0:
            failures.append(f"evaluator returned {evaluation.returncode}")
        elif not report_path.exists():
            failures.append("evaluator did not write JSON report")
        else:
            report = json.loads(report_path.read_text(encoding="utf-8"))
            rows = {item["assessment_id"]: item for item in report.get("assessments", [])}
            if report.get("evaluated_assessments") != len(EXPECTED):
                failures.append(
                    f"expected {len(EXPECTED)} evaluated assessments, got {report.get('evaluated_assessments')}"
                )
            for aid, expected in EXPECTED.items():
                row = rows.get(aid)
                if not row:
                    failures.append(f"missing evaluation result for {aid}")
                    continue
                actual = (
                    row.get("applicability_state"),
                    row.get("evidence_state"),
                    row.get("candidate_conclusion"),
                )
                if actual != expected:
                    failures.append(f"{aid}: expected {expected}, got {actual}")

    validation = run([sys.executable, str(VALIDATOR), str(ONTOLOGY)])
    print("\nSTRUCTURAL VALIDATION")
    print(validation.stdout, end="")
    if validation.stderr:
        print(validation.stderr, file=sys.stderr, end="")
    if validation.returncode != 0:
        failures.append(f"validator returned {validation.returncode}")
    if "Errors: 0" not in validation.stdout:
        failures.append("structural validator did not report Errors: 0")
    if "Warnings: 0" not in validation.stdout:
        failures.append("structural validator did not report Warnings: 0")

    if failures:
        print("\nREGRESSION FAILURES")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("\nLOTO v0.4 evaluation regressions passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
