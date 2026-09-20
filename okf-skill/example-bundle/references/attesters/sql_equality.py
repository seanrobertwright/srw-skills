"""Deterministic attester for Attested Computations with a SQL runtime.

Given the sanctioned SQL from a concept's `# Computation` block, the receipt an
executor returned, and the value a caller is about to display, returns a verdict:

    {"ok": bool, "reason": str | None}

Two checks (OKF v0.2 §10.5):

1. Provenance — the SQL that ran equals the sanctioned SQL after canonicalization
   (comments stripped, whitespace collapsed, keywords upper-cased). Bind
   variables (`:name` or `@name`) are compared symbolically.
2. Fidelity — `claimed_value` equals the first cell of `receipt["result"]`.

No LLM, no network; safe to run consumer-side. Pure standard library.
"""
from __future__ import annotations

import re
from typing import Any

_COMMENT_LINE = re.compile(r"--[^\n]*")
_COMMENT_BLOCK = re.compile(r"/\*.*?\*/", re.S)
_WS = re.compile(r"\s+")
_WORD = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
_KEYWORDS = frozenset({
    "SELECT", "FROM", "WHERE", "GROUP", "BY", "ORDER", "HAVING", "JOIN", "LEFT",
    "RIGHT", "INNER", "OUTER", "ON", "AS", "AND", "OR", "NOT", "IN", "SUM",
    "COUNT", "AVG", "MIN", "MAX", "CASE", "WHEN", "THEN", "ELSE", "END", "WITH",
    "UNION", "ALL", "DISTINCT", "LIMIT", "OFFSET", "BETWEEN", "IS", "NULL",
})


def canonicalize(sql: str) -> str:
    s = _COMMENT_BLOCK.sub(" ", sql)
    s = _COMMENT_LINE.sub(" ", s)
    s = _WS.sub(" ", s).strip().rstrip(";").strip()
    s = re.sub(r"\s*([(),])\s*", r"\1", s)
    return _WORD.sub(lambda m: m.group(0).upper() if m.group(0).upper() in _KEYWORDS else m.group(0), s)


def attest(*, sanctioned_sql: str, receipt: dict[str, Any], claimed_value: Any) -> dict[str, Any]:
    executed = receipt.get("executed_sql")
    if not isinstance(executed, str) or not executed.strip():
        return {"ok": False, "reason": "receipt has no executed_sql"}
    if canonicalize(executed) != canonicalize(sanctioned_sql):
        return {"ok": False, "reason": "executed SQL does not match the sanctioned computation"}
    result = receipt.get("result")
    if not isinstance(result, (list, tuple)) or not result:
        return {"ok": False, "reason": "receipt has no result row"}
    if str(claimed_value) != str(result[0]):
        return {"ok": False, "reason": f"claimed value {claimed_value!r} != receipt result {result[0]!r}"}
    return {"ok": True, "reason": None}


if __name__ == "__main__":  # tiny self-check
    sql = "SELECT SUM(total_amount) AS total_revenue FROM orders WHERE status IN ('paid') AND created_at >= :start_date"
    good = {"executed_sql": "select sum(total_amount) as total_revenue\n  from orders -- c\n where status in ('paid') and created_at >= :start_date;", "result": [42]}
    bad = {"executed_sql": sql.replace("'paid'", "'paid','refunded'"), "result": [42]}
    assert attest(sanctioned_sql=sql, receipt=good, claimed_value=42)["ok"]
    assert not attest(sanctioned_sql=sql, receipt=bad, claimed_value=42)["ok"]
    assert not attest(sanctioned_sql=sql, receipt=good, claimed_value=41)["ok"]
    print("attester self-check OK")
