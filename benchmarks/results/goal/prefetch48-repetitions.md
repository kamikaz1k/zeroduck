# Repeating `direct-index-next` against v47

4 orders, 80 paired rounds per shared input. 8 inputs appear in every run. 8 are in the expanded suite. Only these common inputs appear here. The experiments use different sets of readers and run under different host loads. Each order has equal weight in the cross-run comparisons. No measurements from the warmups enter the table.

## Time across the shared panel subset

Times are sums of per-query medians in milliseconds within each order. Host load is the range of one-minute averages over that whole order. Neither the per-order ratios nor the query scores are a complete release result.

| Order | Pairs | Host load | v47 | Reader | DuckDB | vs v47 | vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| [combined48-a](combined48-summary.md) | 20 | 11–19 | 1647.6 | 1529.1 | 2943.7 | 1.077× | 1.925× |
| [combined48-b](combined48-summary.md) | 20 | 12–17 | 1664.0 | 1594.2 | 3299.1 | 1.044× | 2.069× |
| [quiet48-a](quiet48-summary.md) | 20 | 10–19 | 1725.5 | 1529.1 | 3071.6 | 1.128× | 2.009× |
| [quiet48-b](quiet48-summary.md) | 20 | 14–28 | 1628.5 | 1541.7 | 2928.6 | 1.056× | 1.900× |

## Repeated effects

The table reports medians of paired effects from each order. The range spans all orders. Saved time is the paired v47 time minus reader time. CPU is a ratio of whole-guest CPU times. Disk counts all calls with guest reads, in v47 / DuckDB / reader order. These counts can include other guest work. The counts describe repeatability. They do not establish significance.

| Input | Won orders | vs v47 | Range | Saved ms | CPU | vs DuckDB | Disk |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q9 distinct users by region | 4/4 | 1.125× | 1.028–1.155× | +25.43 | 1.113× | 2.098× | 1 / 0 / 3 |
| Q11 distinct users by model | 3/4 | 1.013× | 0.984–1.024× | +0.74 | 1.008× | 2.404× | 0 / 2 / 0 |
| Q14 distinct users by phrase | 4/4 | 1.109× | 1.024–1.179× | +38.14 | 1.101× | 2.429× | 7 / 56 / 6 |
| Q15 engine and phrase ranking | 3/4 | 1.072× | 0.992–1.123× | +25.00 | 1.078× | 1.658× | 0 / 0 / 0 |
| Q6 distinct phrases | 4/4 | 1.053× | 1.020–1.058× | +11.89 | 1.050× | 1.680× | 0 / 0 / 0 |
| Q13 phrase ranking | 4/4 | 1.048× | 1.039–1.065× | +12.32 | 1.038× | 1.650× | 1 / 0 / 0 |
| Q37 URL ranking | 3/4 | 1.001× | 0.987–1.008× | +0.04 | 1.001× | 2.107× | 0 / 0 / 0 |
| Q38 Title ranking | 2/4 | 1.000× | 0.987–1.021× | -0.01 | 0.986× | 2.643× | 0 / 0 / 0 |

## Each order

The same v47 executable is the reference in every column.

| Input | [combined48-a](combined48-a.csv) | [combined48-b](combined48-b.csv) | [quiet48-a](quiet48-a.csv) | [quiet48-b](quiet48-b.csv) |
|---|---:|---:|---:|---:|
| Q9 distinct users by region | 1.155× | 1.028× | 1.109× | 1.141× |
| Q11 distinct users by model | 1.012× | 0.984× | 1.024× | 1.014× |
| Q14 distinct users by phrase | 1.179× | 1.046× | 1.171× | 1.024× |
| Q15 engine and phrase ranking | 0.992× | 1.085× | 1.123× | 1.060× |
| Q6 distinct phrases | 1.057× | 1.048× | 1.058× | 1.020× |
| Q13 phrase ranking | 1.065× | 1.039× | 1.053× | 1.042× |
| Q37 URL ranking | 1.002× | 1.001× | 1.008× | 0.987× |
| Q38 Title ranking | 0.995× | 1.021× | 0.987× | 1.004× |
