---
type: Warehouse Table
title: Orders
description: One row per placed order, including status and total amount.
resource: warehouse://shop/public/orders
tags:
- orders
- ecommerce
- transactions
generated: { by: claude-code/okf-skill, at: 2026-06-24T00:00:00Z }
sources:
- id: orders-runbook
  resource: https://example.com/runbooks/orders
  title: Order lifecycle internal runbook
---

# Overview

The `orders` table records every order placed in the store, one row per order. It
is the transactional grain that revenue and conversion metrics are built on. Each
order belongs to exactly one customer.

# Schema

- `order_id` (STRING): Primary key. Unique identifier for the order.
- `customer_id` (STRING): Foreign key to [customers](/tables/customers.md).
- `status` (STRING): One of `pending`, `paid`, `shipped`, `delivered`, `cancelled`, `refunded`.[^orders-runbook]
- `total_amount` (NUMERIC): Order total in USD, including tax and shipping.
- `currency` (STRING): ISO 4217 currency code; always `USD` in this example.
- `created_at` (TIMESTAMP): When the order was placed (UTC).

# Examples

Daily gross revenue from completed orders:

```sql
SELECT DATE(created_at) AS day, SUM(total_amount) AS revenue
FROM orders
WHERE status IN ('paid', 'shipped', 'delivered')
GROUP BY day
ORDER BY day;
```

# Related

- [Customers](/tables/customers.md) — each order **belongs to** one customer via
  `customer_id`; join on `orders.customer_id = customers.customer_id`.
- [Total Revenue](/references/metrics/total_revenue.md) — metric **derived from**
  this table's `total_amount`, with a sanctioned
  [attested computation](/references/computations/total_revenue.md).
- [Repeat Purchase Rate](/references/metrics/repeat_purchase_rate.md) — metric
  **derived from** order counts per customer.

[^orders-runbook]: Order lifecycle internal runbook
