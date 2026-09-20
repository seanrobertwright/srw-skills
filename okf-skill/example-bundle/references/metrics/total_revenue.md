---
type: Metric
title: Total Revenue
description: Sum of order totals for completed orders.
tags:
- metric
- revenue
timestamp: '2026-06-24T00:00:00+00:00'
---

Total revenue is the sum of `total_amount` across orders considered completed
(`paid`, `shipped`, or `delivered`). Cancelled and refunded orders are excluded.

```sql
SELECT SUM(total_amount) AS total_revenue
FROM orders
WHERE status IN ('paid', 'shipped', 'delivered');
```

# Related

- [Orders](/tables/orders.md) — source table; this metric aggregates its
  `total_amount` column.

# Citations

[1] [Revenue recognition policy](https://example.com/finance/revenue)
