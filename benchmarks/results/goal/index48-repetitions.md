# Repeating `reduce-index` against v47

6 orders, 88 paired rounds per shared input. 20 inputs appear in every run. 3 are in the expanded suite. Only these common inputs appear here. The experiments use different sets of readers and run under different host loads. Each order has equal weight in the cross-run comparisons. No measurements from the warmups enter the table.

## Time across the shared panel subset

Times are sums of per-query medians in milliseconds within each order. Host load is the range of one-minute averages over that whole order. Neither the per-order ratios nor the query scores are a complete release result.

| Order | Pairs | Host load | v47 | Reader | DuckDB | vs v47 | vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| [index48-a](index48-summary.md) | 12 | 14–460 | 806.4 | 801.0 | 1636.3 | 1.007× | 2.043× |
| [index48-b](index48-summary.md) | 12 | 375–515 | 834.8 | 885.7 | 1999.3 | 0.943× | 2.257× |
| [repeatindex48-a](repeatindex48-summary.md) | 12 | 15–21 | 744.1 | 713.5 | 1621.4 | 1.043× | 2.272× |
| [repeatindex48-b](repeatindex48-summary.md) | 12 | 14–27 | 809.4 | 748.0 | 1678.1 | 1.082× | 2.243× |
| [stamp48-a](stamp48-summary.md) | 20 | 12–34 | 722.8 | 697.5 | 1655.1 | 1.036× | 2.373× |
| [stamp48-b](stamp48-summary.md) | 20 | 14–21 | 735.3 | 688.8 | 1784.1 | 1.068× | 2.590× |

## Repeated effects

The table reports medians of paired effects from each order. The range spans all orders. Saved time is the paired v47 time minus reader time. CPU is a ratio of whole-guest CPU times. Disk counts all calls with guest reads, in v47 / DuckDB / reader order. These counts can include other guest work. The counts describe repeatability. They do not establish significance.

| Input | Won orders | vs v47 | Range | Saved ms | CPU | vs DuckDB | Disk |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q9 distinct users by region | 6/6 | 1.131× | 1.044–1.286× | +24.91 | 1.130× | 2.107× | 0 / 0 / 0 |
| Q11 distinct users by model | 6/6 | 1.017× | 1.001–1.081× | +0.83 | 1.013× | 2.363× | 1 / 4 / 0 |
| Q14 distinct users by phrase | 3/6 | 0.982× | 0.912–1.123× | -8.44 | 0.981× | 2.232× | 9 / 67 / 7 |
| report-Q9-8 | 5/6 | 1.013× | 0.880–1.031× | +0.28 | 1.006× | 1.370× | 1 / 0 / 0 |
| report-Q11-8 | 5/6 | 1.036× | 0.979–1.094× | +0.33 | 1.008× | 1.427× | 0 / 0 / 0 |
| report-Q14-8 | 2/6 | 0.990× | 0.967–1.005× | -0.55 | 0.996× | 1.659× | 0 / 1 / 0 |
| pairs-runs | 5/6 | 1.034× | 0.974–1.070× | +0.25 | 1.033× | 2.317× | 0 / 0 / 0 |
| pairs-shuffled | 6/6 | 1.097× | 1.074–1.129× | +1.93 | 1.072× | 1.483× | 0 / 0 / 0 |
| pairs-taxi | 5/6 | 1.030× | 0.948–1.085× | +5.33 | 1.019× | 0.581× | 0 / 0 / 0 |
| pairs-quantity | 3/6 | 1.000× | 0.876–1.066× | +0.62 | 0.999× | 0.935× | 0 / 0 / 0 |
| pairs-regions | 5/6 | 1.042× | 0.981–1.062× | +0.88 | 1.039× | 0.845× | 0 / 0 / 0 |
| pairs-engine | 6/6 | 1.064× | 1.032–1.161× | +1.22 | 1.058× | 1.859× | 0 / 0 / 0 |
| pairs-counter | 4/6 | 1.016× | 0.944–1.047× | +0.36 | 1.009× | 1.966× | 0 / 0 / 0 |
| pairs-refresh | 4/6 | 1.029× | 0.966–1.068× | +0.68 | 1.038× | 1.370× | 0 / 0 / 0 |
| distinct-wide | 5/6 | 1.080× | 0.941–1.254× | +0.76 | 1.075× | 1.933× | 0 / 15 / 0 |
| distinct-sparse | 4/6 | 1.019× | 0.937–1.085× | +0.08 | 1.003× | 1.085× | 0 / 12 / 0 |
| distinct-hot | 5/6 | 1.068× | 0.987–1.207× | +0.59 | 1.056× | 2.045× | 0 / 20 / 0 |
| users8 | 2/6 | 0.984× | 0.915–1.031× | -0.15 | 1.006× | 2.569× | 0 / 0 / 0 |
| distinct-one | 4/6 | 1.019× | 0.978–1.052× | +0.60 | 1.001× | 1.207× | 0 / 19 / 0 |
| report-Q15-8 | 3/6 | 1.001× | 0.979–1.069× | +0.03 | 1.000× | 1.200× | 0 / 0 / 0 |

## Each order

The same v47 executable is the reference in every column.

| Input | [index48-a](index48-a.csv) | [index48-b](index48-b.csv) | [repeatindex48-a](repeatindex48-a.csv) | [repeatindex48-b](repeatindex48-b.csv) | [stamp48-a](stamp48-a.csv) | [stamp48-b](stamp48-b.csv) |
|---|---:|---:|---:|---:|---:|---:|
| Q9 distinct users by region | 1.147× | 1.286× | 1.096× | 1.044× | 1.196× | 1.116× |
| Q11 distinct users by model | 1.006× | 1.001× | 1.037× | 1.081× | 1.008× | 1.026× |
| Q14 distinct users by phrase | 0.956× | 0.956× | 1.110× | 1.123× | 1.007× | 0.912× |
| report-Q9-8 | 0.880× | 1.017× | 1.012× | 1.031× | 1.013× | 1.009× |
| report-Q11-8 | 1.000× | 1.061× | 1.094× | 1.067× | 1.011× | 0.979× |
| report-Q14-8 | 0.967× | 0.983× | 1.001× | 0.990× | 1.005× | 0.990× |
| pairs-runs | 0.974× | 1.049× | 1.041× | 1.070× | 1.027× | 1.027× |
| pairs-shuffled | 1.106× | 1.089× | 1.129× | 1.074× | 1.124× | 1.076× |
| pairs-taxi | 1.085× | 1.023× | 0.948× | 1.001× | 1.036× | 1.050× |
| pairs-quantity | 0.876× | 1.004× | 0.996× | 1.066× | 1.054× | 0.933× |
| pairs-regions | 1.034× | 0.981× | 1.048× | 1.037× | 1.062× | 1.060× |
| pairs-engine | 1.120× | 1.161× | 1.050× | 1.032× | 1.050× | 1.079× |
| pairs-counter | 0.944× | 1.011× | 0.994× | 1.047× | 1.031× | 1.021× |
| pairs-refresh | 1.045× | 0.966× | 1.039× | 0.992× | 1.018× | 1.068× |
| distinct-wide | 1.254× | 1.081× | 0.941× | 1.031× | 1.080× | 1.141× |
| distinct-sparse | 0.937× | 1.080× | 1.037× | 1.085× | 0.976× | 1.001× |
| distinct-hot | 1.112× | 1.207× | 1.085× | 0.987× | 1.051× | 1.022× |
| users8 | 0.915× | 0.976× | 1.031× | 0.987× | 1.002× | 0.982× |
| distinct-one | 0.978× | 1.013× | 1.025× | 1.052× | 0.998× | 1.030× |
| report-Q15-8 | 0.979× | 1.069× | 0.982× | 1.023× | 0.997× | 1.004× |
