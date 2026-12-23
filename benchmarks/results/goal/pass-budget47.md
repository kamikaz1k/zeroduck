# How far from 2× on complete passes?

The [original 12 passes](sweep47.md) and [12 passes with counters](press47.md) ran under different conditions. Each row asks what would happen if the selected ZeroLang queries took a uniform percentage less time. All DuckDB times and other ZeroLang times stay fixed. These are hypothetical savings on recorded observations. They are separate from the release measures. Nine passes illustrates 75% coverage.

For one pass, subtract half of DuckDB’s elapsed total from ZeroLang’s total. Divide any positive shortfall by the ZeroLang time for the selected queries. The ninth smallest fraction gives the cut needed in nine passes. A dash means even eliminating the selected time would leave the target out of reach.

| Scope | Standard 9/12 | With counters 9/12 | Standard 12/12 | With counters 12/12 |
|---|---:|---:|---:|---:|
| All 18 | 4.42% | 6.24% | 24.05% | 41.34% |
| Q6, Q13, Q14 and Q15 | 8.21% | 13.41% | 45.21% | 98.86% |
| Four added reports | 10.37% | 14.17% | 42.93% | 97.60% |
| NYC taxi | — | — | — | — |
| Hits regions | — | — | — | — |
| SF10 lineitem | 75.61% | — | — | — |
| Q2 count | — | — | — | — |
| Q8 grouped count | — | — | — | — |
| URL nonempty | — | — | — | — |
| Title nonempty | — | — | — | — |
| Model nonempty | — | — | — | — |
| Q37 URL ranking | — | — | — | — |
| Q38 Title ranking | — | — | — | — |
| Q5 distinct users | 92.50% | — | — | — |
| Q6 distinct phrases | 36.85% | 95.48% | — | — |
| Q13 phrase ranking | 53.32% | 87.56% | — | — |
| Q21 URL contains | 24.16% | 38.99% | — | — |
| Q9 distinct users by region | 62.61% | 75.70% | — | — |
| Q11 distinct users by model | — | — | — | — |
| Q14 distinct users by phrase | 22.11% | 60.24% | — | — |
| Q15 engine and phrase ranking | 32.53% | 40.16% | — | — |

## Standard

A positive gap in milliseconds is time still to save. Each query’s gap uses its own DuckDB time. A surplus elsewhere can offset a shortfall.

| Pass | ZeroLang ms | DuckDB ms | Speedup | Gap ms | Cut across all |
|---|---:|---:|---:|---:|---:|
| A1 | 3212.09 | 10411.38 | 3.24× | -1993.59 | 0.00% |
| A2 | 4559.19 | 8317.00 | 1.82× | +400.69 | 8.79% |
| A3 | 3513.19 | 8066.17 | 2.30× | -519.90 | 0.00% |
| A4 | 2912.30 | 9241.56 | 3.17× | -1708.48 | 0.00% |
| A5 | 5126.45 | 7786.82 | 1.52× | +1233.04 | 24.05% |
| A6 | 3994.90 | 9681.80 | 2.42× | -846.00 | 0.00% |
| B1 | 3415.26 | 9433.27 | 2.76× | -1301.37 | 0.00% |
| B2 | 5475.24 | 11052.03 | 2.02× | -50.77 | 0.00% |
| B3 | 3964.59 | 9345.53 | 2.36× | -708.18 | 0.00% |
| B4 | 2924.28 | 8653.95 | 2.96× | -1402.70 | 0.00% |
| B5 | 4211.70 | 8050.89 | 1.91× | +186.26 | 4.42% |
| B6 | 3884.05 | 6416.37 | 1.65× | +675.86 | 17.40% |

## With counters

A positive gap in milliseconds is time still to save. Each query’s gap uses its own DuckDB time. A surplus elsewhere can offset a shortfall.

| Pass | ZeroLang ms | DuckDB ms | Speedup | Gap ms | Cut across all |
|---|---:|---:|---:|---:|---:|
| A1 | 4949.75 | 10346.65 | 2.09× | -223.58 | 0.00% |
| A2 | 4624.44 | 8672.03 | 1.88× | +288.42 | 6.24% |
| A3 | 7356.55 | 8630.94 | 1.17× | +3041.08 | 41.34% |
| A4 | 5770.75 | 11002.58 | 1.91× | +269.46 | 4.67% |
| A5 | 5265.89 | 10274.28 | 1.95× | +128.75 | 2.45% |
| A6 | 3882.82 | 10492.73 | 2.70× | -1363.54 | 0.00% |
| B1 | 4724.23 | 12107.07 | 2.56× | -1329.30 | 0.00% |
| B2 | 3090.72 | 9785.85 | 3.17× | -1802.20 | 0.00% |
| B3 | 5618.59 | 10654.25 | 1.90× | +291.46 | 5.19% |
| B4 | 4350.14 | 7581.23 | 1.74× | +559.52 | 12.86% |
| B5 | 7902.23 | 11798.73 | 1.49× | +2002.86 | 25.35% |
| B6 | 2795.46 | 10609.72 | 3.80× | -2509.40 | 0.00% |
