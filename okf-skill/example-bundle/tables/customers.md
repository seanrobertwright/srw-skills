---
type: Warehouse Table
title: Customers
description: One row per registered customer account.
resource: warehouse://shop/public/customers
tags:
- customers
- ecommerce
- accounts
timestamp: '2026-06-24T00:00:00+00:00'
---

# Overview

The `customers` table holds one row per registered account. It is the dimension
that orders are attributed to, and the basis for any per-customer aggregation
such as repeat-purchase behaviour.

# Schema

- `customer_id` (STRING): Primary key. Unique identifier for the customer.
- `email` (STRING): Account email address (lowercased).
- `country` (STRING): ISO 3166-1 alpha-2 country code of the billing address.
- `created_at` (TIMESTAMP): When the account was created (UTC).

# Examples

New customers per month:

```sql
SELECT FORMAT_TIMESTAMP('%Y-%m', created_at) AS month, COUNT(*) AS new_customers
FROM customers
GROUP BY month
ORDER BY month;
```

# Related

- [Orders](/tables/orders.md) — a customer **has many** orders; join on
  `customers.customer_id = orders.customer_id`.
- [Repeat Purchase Rate](/references/metrics/repeat_purchase_rate.md) — metric
  computed over customers and their order counts.

# Citations

[1] [Customer data dictionary](https://example.com/docs/customers)
