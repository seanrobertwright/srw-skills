---
type: Warehouse Table
title: Customers
description: One row per registered customer account.
resource: warehouse://shop/public/customers
tags:
- customers
- ecommerce
- accounts
generated: { by: claude-code/okf-skill, at: 2026-06-24T00:00:00Z }
sources:
- id: customers-dictionary
  resource: https://example.com/docs/customers
  title: Customer data dictionary
---

# Overview

The `customers` table holds one row per registered account. It is the dimension
that orders are attributed to, and the basis for any per-customer aggregation
such as repeat-purchase behaviour.

# Schema

Column definitions follow the customer data dictionary.[^customers-dictionary]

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

[^customers-dictionary]: Customer data dictionary
