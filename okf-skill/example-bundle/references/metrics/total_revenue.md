---
type: Metric
title: Total Revenue
description: Sum of order totals for completed orders, produced by a sanctioned attested computation.
tags:
- metric
- revenue
status: stable
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
stale_after: 2027-01-01T00:00:00Z
sources:
- id: revenue-policy
  resource: https://example.com/finance/revenue
  title: Revenue recognition policy
---

# Definition

Total revenue is the sum of `total_amount` across orders considered completed
(`paid`, `shipped`, or `delivered`). Cancelled and refunded orders are
excluded.[^revenue-policy]

The number is produced by the
[total revenue computation](/references/computations/total_revenue.md), an
`Attested Computation`. Consumers run and attest that computation rather than
composing their own `SUM`; the attester rejects a receipt whose executed SQL does
not match the sanctioned form.

# Freshness

The revenue recognition policy is reviewed each January, so this definition is
stale on 2027-01-01 until re-verified against the reissued policy.

# Related

- [Orders](/tables/orders.md) — source table; this metric aggregates its
  `total_amount` column.
- [Total revenue computation](/references/computations/total_revenue.md) — the
  sanctioned SQL and its attester.

[^revenue-policy]: Revenue recognition policy
