# Queries

| Query | Source | What it does | Scans | Joins | Aggregates | Exchanges | Category |
|---|---|---|---|---|---|---|---|
| s1 | custom | Counts and totals store sales for a quantity range | 1 | 0 | 2 | 1 | Scan |
| q9 | Spark TPC-DS suite | Averages for five quantity ranges (about 15 passes over store_sales) | 16 | 0 | 30 | 15 | Scan |
| q28 | Spark TPC-DS suite | Averages, counts and distinct counts for six quantity bands | 6 | 5 | 24 | 17 | Scan + aggregation |
| j1 | custom | Joins store_sales to store_returns on item and ticket number | 2 | 1 | 2 | 2 | Join |
| q19 | Spark TPC-DS suite | Top brands by revenue (five-way star join) | 6 | 5 | 2 | 6 | Join |
| q25 | Spark TPC-DS suite | Items bought in store, returned, then bought again through the catalog | 8 | 7 | 2 | 9 | Join |
| a1 | custom | Totals, averages and counts per customer | 1 | 0 | 2 | 1 | Aggregation |
| a2 | custom | Per item and store totals with COUNT(DISTINCT) | 1 | 0 | 4 | 2 | Aggregation |
| q1 | Spark TPC-DS suite | Customers whose returns at a store are well above the store average | 6 | 5 | 6 | 8 | Mixed |
| q22 | Spark TPC-DS suite | Average inventory with ROLLUP subtotals | 4 | 3 | 2 | 4 | Join + rollup |

Operator counts come from `scripts/explain_queries.py` (Spark physical plans at SF 1). They show which operators are in
a plan, not which dominate the run time, so the categories are approximate.
