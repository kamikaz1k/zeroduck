# Repeating `stream-direct` against v47

8 orders, 152 paired rounds per shared input. 7 inputs appear in every run. 5 are in the expanded suite. Only these common inputs appear here. The experiments use different sets of readers and run under different host loads. Each order has equal weight in the cross-run comparisons. No measurements from the warmups enter the table.

## Time across the shared panel subset

Times are sums of per-query medians in milliseconds within each order. Host load is the range of one-minute averages over that whole order. Neither the per-order ratios nor the query scores are a complete release result.

| Order | Pairs | Host load | v47 | Reader | DuckDB | vs v47 | vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| [stream48-a](stream48-summary.md) | 12 | 19–50 | 1810.8 | 1969.5 | 3455.6 | 0.919× | 1.755× |
| [stream48-b](stream48-summary.md) | 12 | 18–34 | 1666.2 | 1655.6 | 3019.3 | 1.006× | 1.824× |
| [noise48-a](noise48-summary.md) | 24 | 10–17 | 1295.3 | 1272.8 | 2360.6 | 1.018× | 1.855× |
| [noise48-b](noise48-summary.md) | 24 | 11–22 | 1372.0 | 1334.7 | 2391.2 | 1.028× | 1.792× |
| [offsets48-a](offsets48-summary.md) | 20 | 12–37 | 1515.1 | 1552.6 | 2784.8 | 0.976× | 1.794× |
| [offsets48-b](offsets48-summary.md) | 20 | 11–20 | 1453.6 | 1366.4 | 2846.4 | 1.064× | 2.083× |
| [combined48-a](combined48-summary.md) | 20 | 11–19 | 1365.6 | 1359.0 | 2434.4 | 1.005× | 1.791× |
| [combined48-b](combined48-summary.md) | 20 | 12–17 | 1406.4 | 1416.8 | 2763.3 | 0.993× | 1.950× |

## Repeated effects

The table reports medians of paired effects from each order. The range spans all orders. Saved time is the paired v47 time minus reader time. CPU is a ratio of whole-guest CPU times. Disk counts all calls with guest reads, in v47 / DuckDB / reader order. These counts can include other guest work. The counts describe repeatability. They do not establish significance.

| Input | Won orders | vs v47 | Range | Saved ms | CPU | vs DuckDB | Disk |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q14 distinct users by phrase | 7/8 | 1.077× | 0.977–1.132× | +29.00 | 1.073× | 2.384× | 13 / 109 / 18 |
| Q15 engine and phrase ranking | 5/8 | 1.010× | 0.972–1.071× | +3.76 | 1.015× | 1.678× | 1 / 0 / 0 |
| Q6 distinct phrases | 3/8 | 0.983× | 0.936–1.017× | -3.96 | 0.979× | 1.576× | 0 / 0 / 0 |
| Q13 phrase ranking | 6/8 | 1.025× | 0.804–1.076× | +6.33 | 1.026× | 1.533× | 2 / 1 / 1 |
| Q11 distinct users by model | 3/8 | 0.996× | 0.894–1.032× | -0.22 | 0.996× | 2.332× | 0 / 4 / 0 |
| report-Q14-8 | 7/8 | 1.037× | 0.985–1.070× | +1.60 | 1.053× | 1.750× | 0 / 2 / 0 |
| report-Q15-8 | 7/8 | 1.044× | 0.978–1.074× | +2.04 | 1.040× | 1.258× | 0 / 0 / 0 |

## Each order

The same v47 executable is the reference in every column.

| Input | [stream48-a](stream48-a.csv) | [stream48-b](stream48-b.csv) | [noise48-a](noise48-a.csv) | [noise48-b](noise48-b.csv) | [offsets48-a](offsets48-a.csv) | [offsets48-b](offsets48-b.csv) | [combined48-a](combined48-a.csv) | [combined48-b](combined48-b.csv) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Q14 distinct users by phrase | 1.129× | 1.132× | 1.075× | 1.079× | 1.059× | 1.083× | 1.068× | 0.977× |
| Q15 engine and phrase ranking | 0.991× | 1.012× | 1.071× | 1.053× | 1.008× | 1.054× | 0.972× | 0.979× |
| Q6 distinct phrases | 0.936× | 0.947× | 1.010× | 0.968× | 0.942× | 1.017× | 0.999× | 1.013× |
| Q13 phrase ranking | 0.804× | 1.065× | 1.011× | 1.023× | 1.028× | 1.072× | 0.953× | 1.076× |
| Q11 distinct users by model | 0.980× | 0.914× | 0.997× | 1.001× | 0.894× | 1.032× | 1.010× | 0.994× |
| report-Q14-8 | 0.985× | 1.070× | 1.037× | 1.036× | 1.045× | 1.031× | 1.043× | 1.037× |
| report-Q15-8 | 1.074× | 0.978× | 1.049× | 1.046× | 1.041× | 1.027× | 1.046× | 1.026× |
