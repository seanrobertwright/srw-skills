---
type: Attested Computation
title: Total revenue for a date range
description: Sanctioned SQL that produces total revenue over completed orders placed in a date range, per the revenue recognition policy.
tags:
- metric
- revenue
- attested
status: stable
runtime: postgres
parameters:
- { name: start_date, type: date, required: true }
- { name: end_date, type: date, required: true }
executor:
  resource: /references/skills/run-sql.md
  receipt: [query_id, executed_sql, result]
attester:
  resource: /references/attesters/sql_equality.py
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
stale_after: 2027-01-01T00:00:00Z
sources:
- id: revenue-policy
  resource: https://example.com/finance/revenue
  title: Revenue recognition policy
- id: orders-table
  resource: /tables/orders.md
  title: Orders warehouse table
---

# Computation

```sql
SELECT SUM(total_amount) AS total_revenue
FROM orders
WHERE status IN ('paid', 'shipped', 'delivered')
  AND created_at >= :start_date
  AND created_at <  :end_date
```

The computation implements the policy's completion rule (`paid`, `shipped`, or
`delivered`; cancelled and refunded orders excluded)[^revenue-policy] over the
`orders` table's `status`, `total_amount`, and `created_at` columns.[^orders-table]
An agent may supply values for `start_date` and `end_date` only; it must not
rewrite the SQL.

# What the attester checks

[`sql_equality.py`](/references/attesters/sql_equality.py) receives the receipt
returned by the [run-sql executor](/references/skills/run-sql.md) and verifies:

1. **Provenance** — `receipt.executed_sql`, canonicalized (comments stripped,
   whitespace collapsed, keywords upper-cased), equals the SQL above canonicalized
   the same way, with bind variables compared symbolically.
2. **Fidelity** — the value about to be displayed equals `receipt.result[0]`.

A receipt that fails either check is unattested; the consumer must not display
the value.

# Freshness

`stale_after` mirrors the revenue recognition policy's annual review. After
2027-01-01 a consumer should flag results for re-verification before serving them.

[^revenue-policy]: Revenue recognition policy
[^orders-table]: Orders warehouse table
