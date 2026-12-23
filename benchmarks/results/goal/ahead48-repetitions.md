# Repeating `ahead-next` against v47

4 orders, 64 paired rounds per shared input. 19 inputs appear in every run. 6 are in the expanded suite. Only these common inputs appear here. The experiments use different sets of readers and run under different host loads. Each order has equal weight in the cross-run comparisons. No measurements from the warmups enter the table.

## Time across the shared panel subset

Times are sums of per-query medians in milliseconds within each order. Host load is the range of one-minute averages over that whole order. Neither the per-order ratios nor the query scores are a complete release result.

| Order | Pairs | Host load | v47 | Reader | DuckDB | vs v47 | vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| [ahead48-a](ahead48-summary.md) | 12 | 13–39 | 1575.1 | 1444.4 | 2985.4 | 1.090× | 2.067× |
| [ahead48-b](ahead48-summary.md) | 12 | 14–20 | 1404.6 | 1346.7 | 2746.9 | 1.043× | 2.040× |
| [offsets48-a](offsets48-summary.md) | 20 | 12–37 | 1503.2 | 1478.8 | 2744.3 | 1.016× | 1.856× |
| [offsets48-b](offsets48-summary.md) | 20 | 11–20 | 1438.0 | 1368.8 | 2810.6 | 1.051× | 2.053× |

## Repeated effects

The table reports medians of paired effects from each order. The range spans all orders. Saved time is the paired v47 time minus reader time. CPU is a ratio of whole-guest CPU times. Disk counts all calls with guest reads, in v47 / DuckDB / reader order. These counts can include other guest work. The counts describe repeatability. They do not establish significance.

| Input | Won orders | vs v47 | Range | Saved ms | CPU | vs DuckDB | Disk |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 3/4 | 1.074× | 0.995–1.108× | +16.69 | 1.076× | 1.683× | 0 / 0 / 0 |
| Q13 phrase ranking | 3/4 | 1.069× | 0.983–1.096× | +18.24 | 1.064× | 1.621× | 1 / 0 / 0 |
| Q14 distinct users by phrase | 4/4 | 1.056× | 1.028–1.082× | +21.01 | 1.040× | 2.354× | 3 / 51 / 7 |
| Q15 engine and phrase ranking | 3/4 | 1.032× | 0.964–1.059× | +12.24 | 1.038× | 1.700× | 0 / 0 / 0 |
| phrases8 | 2/4 | 0.997× | 0.979–1.023× | -0.10 | 0.999× | 1.307× | 0 / 0 / 0 |
| top8 | 2/4 | 0.999× | 0.966–1.001× | -0.02 | 0.988× | 1.261× | 0 / 0 / 0 |
| Q37 URL ranking | 3/4 | 1.011× | 0.995–1.045× | +0.31 | 1.022× | 2.143× | 0 / 0 / 0 |
| Q38 Title ranking | 4/4 | 1.026× | 1.004–1.052× | +0.33 | 1.014× | 2.641× | 0 / 0 / 0 |
| exact-Title-8 | 2/4 | 0.989× | 0.963–1.077× | -1.40 | 0.988× | 1.399× | 0 / 0 / 0 |
| exact-URL-8 | 0/4 | 0.990× | 0.944–0.999× | -1.15 | 0.985× | 1.304× | 0 / 0 / 0 |
| self-many-exact | 2/4 | 1.008× | 0.946–1.060× | +0.24 | 1.000× | 1.261× | 0 / 0 / 0 |
| self-hot-group | 0/4 | 0.957× | 0.954–0.991× | -0.61 | 0.947× | 1.435× | 0 / 0 / 0 |
| self-many-group | 0/4 | 0.984× | 0.890–0.999× | -0.78 | 0.989× | 0.908× | 0 / 0 / 0 |
| self-spread-group | 0/4 | 0.966× | 0.941–1.000× | -0.42 | 0.962× | 1.517× | 0 / 0 / 0 |
| short-collisions-exact | 3/4 | 1.033× | 0.988–1.076× | +0.09 | 0.994× | 1.154× | 0 / 0 / 0 |
| large-4-exact | 1/4 | 0.980× | 0.928–1.004× | -1.11 | 0.970× | 0.746× | 0 / 0 / 0 |
| large-8-exact | 4/4 | 1.165× | 1.076–1.205× | +18.00 | 1.159× | 0.695× | 0 / 0 / 0 |
| large-17-group | 4/4 | 1.150× | 1.029–1.222× | +50.96 | 1.168× | 0.630× | 0 / 0 / 0 |
| large-27-exact | 3/4 | 1.090× | 0.988–1.159× | +68.58 | 1.105× | 0.435× | 0 / 0 / 0 |

## Each order

The same v47 executable is the reference in every column.

| Input | [ahead48-a](ahead48-a.csv) | [ahead48-b](ahead48-b.csv) | [offsets48-a](offsets48-a.csv) | [offsets48-b](offsets48-b.csv) |
|---|---:|---:|---:|---:|
| Q6 distinct phrases | 0.995× | 1.100× | 1.108× | 1.049× |
| Q13 phrase ranking | 0.983× | 1.074× | 1.096× | 1.064× |
| Q14 distinct users by phrase | 1.028× | 1.082× | 1.054× | 1.057× |
| Q15 engine and phrase ranking | 1.025× | 1.059× | 0.964× | 1.039× |
| phrases8 | 1.010× | 1.023× | 0.983× | 0.979× |
| top8 | 0.966× | 1.001× | 1.001× | 0.997× |
| Q37 URL ranking | 1.045× | 0.995× | 1.010× | 1.013× |
| Q38 Title ranking | 1.035× | 1.052× | 1.017× | 1.004× |
| exact-Title-8 | 1.077× | 0.963× | 1.008× | 0.969× |
| exact-URL-8 | 0.999× | 0.944× | 0.991× | 0.990× |
| self-many-exact | 1.042× | 1.060× | 0.946× | 0.974× |
| self-hot-group | 0.991× | 0.958× | 0.957× | 0.954× |
| self-many-group | 0.890× | 0.996× | 0.972× | 0.999× |
| self-spread-group | 0.941× | 0.965× | 1.000× | 0.968× |
| short-collisions-exact | 1.076× | 1.032× | 1.033× | 0.988× |
| large-4-exact | 0.977× | 0.928× | 1.004× | 0.984× |
| large-8-exact | 1.076× | 1.205× | 1.176× | 1.155× |
| large-17-group | 1.029× | 1.080× | 1.222× | 1.220× |
| large-27-exact | 1.114× | 1.159× | 1.067× | 0.988× |
