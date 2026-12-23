### reduce-offset versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 270.04 | 525.01 | 232.71 | 1.08× | 2.15× | 15/24 | 24/24 |
| report-Q11-100 | 62.84 | 164.63 | 61.96 | 0.96× | 2.51× | 11/24 | 24/24 |
| report-Q14-100 | 438.10 | 970.23 | 441.78 | 1.02× | 2.23× | 14/24 | 24/24 |
| report-Q9-8 | 30.49 | 41.06 | 27.72 | 1.02× | 1.45× | 16/24 | 23/24 |
| report-Q11-8 | 10.48 | 13.92 | 10.09 | 1.05× | 1.38× | 16/24 | 24/24 |
| report-Q14-8 | 47.86 | 86.76 | 48.41 | 0.98× | 1.71× | 9/24 | 24/24 |
| pairs-runs | 7.47 | 16.44 | 7.14 | 1.04× | 2.28× | 20/24 | 24/24 |
| pairs-shuffled | 22.34 | 29.81 | 20.41 | 1.07× | 1.44× | 20/24 | 20/24 |
| pairs-taxi | 183.66 | 106.81 | 191.29 | 0.96× | 0.57× | 11/24 | 0/24 |
| pairs-quantity | 580.99 | 539.73 | 564.57 | 1.01× | 0.96× | 13/24 | 9/24 |
| pairs-regions | 21.76 | 17.29 | 21.09 | 1.00× | 0.81× | 12/24 | 1/24 |
| pairs-engine | 21.46 | 39.35 | 21.00 | 1.02× | 1.84× | 17/24 | 23/24 |
| pairs-counter | 15.68 | 31.22 | 15.70 | 1.02× | 1.97× | 16/24 | 24/24 |
| pairs-refresh | 26.69 | 37.60 | 24.90 | 1.03× | 1.49× | 15/24 | 23/24 |
| distinct-wide | 12.18 | 19.53 | 11.99 | 1.03× | 1.95× | 14/24 | 24/24 |
| distinct-sparse | 6.66 | 6.68 | 6.23 | 1.05× | 1.13× | 15/24 | 20/24 |
| distinct-hot | 10.18 | 20.66 | 10.70 | 0.99× | 1.94× | 11/24 | 24/24 |
| users8 | 9.69 | 24.74 | 9.78 | 0.97× | 2.48× | 9/24 | 24/24 |
| distinct-one | 23.74 | 29.47 | 23.81 | 1.03× | 1.27× | 15/24 | 24/24 |
| report-Q15-8 | 49.63 | 59.31 | 49.00 | 0.99× | 1.20× | 10/24 | 24/24 |

[repeatindex48-a](repeatindex48-a.csv) · [repeatindex48-b](repeatindex48-b.csv)

