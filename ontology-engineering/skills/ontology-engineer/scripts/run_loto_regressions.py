#!/usr/bin/env python3
"""Run the LOTO v0.3 validator regression fixtures.

The repository's GitHub Actions runner is currently unavailable, so this script
provides one repeatable local command for validating the safe and deliberately
unsafe v0.3 fixtures.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = Path(__file__).resolve().parent / "validate_ontology.py"
LOTO = ROOT / "examples" / "loto"

CASES = [
    {
        "name": "v0.3 safe assessment model",
        "file": LOTO / "ontology-v0.3.yaml",
        "expected": {
            "Classes": 22,
            "Predicates": 27,
            "Requirements": 30,
            "Competency questions": 26,
            "Rules": 15,
            "Errors": 0,
            "Warnings": 0,
            "Findings": 9,
        },
        "required_text": [
            "RULE-OA-EVIDENCE-COVERAGE",
            "OA-AFFECTED-TRAINING",
            "OA-ANNUAL-INSPECTION",
            "OA-STORED-ENERGY",
            "RULE-OA-REVIEW-GATE",
        ],
    },
    {
        "name": "v0.3 unsafe conclusion regression",
        "file": LOTO / "ontology-v0.3-unsafe-conclusion.yaml",
        "expected": {
            "Classes": 22,
            "Predicates": 27,
            "Requirements": 30,
            "Competency questions": 26,
            "Rules": 15,
            "Errors": 0,
            "Warnings": 0,
            "Findings": 10,
        },
        "required_text": [
            "RULE-OA-FINAL-CONCLUSION-GATE",
            "noncompliant conclusion requires evidence_state='sufficient'",
        ],
    },
]


def metric(output: str, label: str) -> int | None:
    match = re.search(rf"(?:^|\|\s*){re.escape(label)}:\s*(\d+)", output, flags=re.MULTILINE)
    return int(match.group(1)) if match else None


def run_case(case: dict) -> bool:
    result = subprocess.run(
        [sys.executable, str(VALIDATOR), str(case["file"])],
        capture_output=True,
        text=True,
    )
    output = result.stdout + result.stderr
    print(f"\n=== {case['name']} ===")
    print(output.rstrip())

    ok = result.returncode == 0
    for label, expected in case["expected"].items():
        actual = metric(output, label)
        if actual != expected:
            print(f"REGRESSION: {label} expected {expected}, got {actual}")
            ok = False

    for text in case.get("required_text", []):
        if text not in output:
            print(f"REGRESSION: expected output to contain: {text}")
            ok = False

    return ok


def main() -> int:
    passed = all(run_case(case) for case in CASES)
    print("\nLOTO v0.3 regression suite: " + ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
