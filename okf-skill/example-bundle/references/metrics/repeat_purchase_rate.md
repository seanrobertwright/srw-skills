---
type: Metric
title: Repeat Purchase Rate
description: Share of customers with more than one completed order.
tags:
- metric
- retention
generated: { by: claude-code/okf-skill, at: 2026-06-24T00:00:00Z }
sources:
- id: retention-glossary
  resource: https://example.com/analytics/retention
  title: Retention metrics glossary
---

Repeat purchase rate is the fraction of customers who have placed more than one
completed order, among all customers with at least one completed order. It is a
simple retention signal.[^retention-glossary]

```sql
WITH per_customer AS (
  SELECT customer_id, COUNT(*) AS order_count
  FROM orders
  WHERE status IN ('paid', 'shipped', 'delivered')
  GROUP BY customer_id
)
SELECT
  COUNTIF(order_count > 1) / COUNT(*) AS repeat_purchase_rate
FROM per_customer;
```

# Related

- [Orders](/tables/orders.md) — source of order counts per customer.
- [Customers](/tables/customers.md) — the population this rate is measured over.

[^retention-glossary]: Retention metrics glossary
