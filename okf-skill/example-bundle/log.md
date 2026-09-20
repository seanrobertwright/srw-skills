# Directory Update Log

## 2026-09-20
* **Update**: Migrated the bundle from OKF v0.1 to v0.2 (4 concept documents; `timestamp` -> `generated`, `# Citations` -> `sources`) by `claude-code/okf-skill`.
* **Creation**: Added the [total revenue computation](/references/computations/total_revenue.md) as an `Attested Computation` (runtime postgres) with its [executor skill](/references/skills/run-sql.md) and [attester](/references/attesters/sql_equality.py); the [Total Revenue](/references/metrics/total_revenue.md) metric now links to it and carries `stale_after` for the policy's annual review.
* **Update**: Attached keyed footnotes to the claims each source backs.

## 2026-06-24
* **Initialization**: Created the shop example bundle.
* **Creation**: Added `orders` and `customers` tables.
* **Creation**: Added `total_revenue` and `repeat_purchase_rate` metrics.
