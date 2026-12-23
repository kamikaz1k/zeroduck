### reduce-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 270.04 | 525.01 | 231.58 | 1.07× | 2.07× | 15/24 | 21/24 |
| report-Q11-100 | 62.84 | 164.63 | 55.54 | 1.04× | 2.51× | 14/24 | 24/24 |
| report-Q14-100 | 438.10 | 970.23 | 423.91 | 1.11× | 2.24× | 15/24 | 24/24 |
| report-Q9-8 | 30.49 | 41.06 | 28.45 | 1.03× | 1.44× | 15/24 | 20/24 |
| report-Q11-8 | 10.48 | 13.92 | 9.96 | 1.09× | 1.45× | 16/24 | 24/24 |
| report-Q14-8 | 47.86 | 86.76 | 48.63 | 0.99× | 1.70× | 11/24 | 23/24 |
| pairs-runs | 7.47 | 16.44 | 7.06 | 1.05× | 2.32× | 19/24 | 24/24 |
| pairs-shuffled | 22.34 | 29.81 | 20.08 | 1.11× | 1.49× | 20/24 | 23/24 |
| pairs-taxi | 183.66 | 106.81 | 201.28 | 0.99× | 0.56× | 12/24 | 0/24 |
| pairs-quantity | 580.99 | 539.73 | 620.48 | 1.02× | 0.87× | 13/24 | 9/24 |
| pairs-regions | 21.76 | 17.29 | 20.47 | 1.04× | 0.83× | 22/24 | 2/24 |
| pairs-engine | 21.46 | 39.35 | 20.03 | 1.04× | 1.87× | 17/24 | 24/24 |
| pairs-counter | 15.68 | 31.22 | 15.45 | 1.01× | 1.96× | 13/24 | 24/24 |
| pairs-refresh | 26.69 | 37.60 | 25.75 | 1.03× | 1.43× | 17/24 | 22/24 |
| distinct-wide | 12.18 | 19.53 | 11.06 | 1.03× | 1.82× | 14/24 | 24/24 |
| distinct-sparse | 6.66 | 6.68 | 6.45 | 1.09× | 1.10× | 16/24 | 16/24 |
| distinct-hot | 10.18 | 20.66 | 9.90 | 1.06× | 2.00× | 16/24 | 24/24 |
| users8 | 9.69 | 24.74 | 9.96 | 1.01× | 2.59× | 13/24 | 24/24 |
| distinct-one | 23.74 | 29.47 | 23.07 | 1.05× | 1.27× | 16/24 | 24/24 |
| report-Q15-8 | 49.63 | 59.31 | 48.91 | 1.00× | 1.22× | 12/24 | 24/24 |

[repeatindex48-a](repeatindex48-a.csv) · [repeatindex48-b](repeatindex48-b.csv)

