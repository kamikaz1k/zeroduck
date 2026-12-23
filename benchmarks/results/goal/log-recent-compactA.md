### log-recent versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 257.39 | 445.89 | 270.31 | 0.98× | 1.71× | 4/10 | 10/10 |
| report-Q9-8 | 31.47 | 38.10 | 29.55 | 1.03× | 1.23× | 7/10 | 9/10 |
| report-Q11-8 | 11.88 | 16.92 | 11.24 | 0.99× | 1.27× | 5/10 | 8/10 |
| report-Q14-8 | 55.06 | 83.19 | 54.21 | 1.02× | 1.52× | 7/10 | 10/10 |
| pairs-runs | 7.88 | 16.81 | 8.38 | 0.96× | 2.02× | 1/10 | 10/10 |
| pairs-shuffled | 22.54 | 30.52 | 21.50 | 1.04× | 1.47× | 7/10 | 10/10 |
| pairs-taxi | 204.06 | 103.55 | 94.13 | 2.22× | 1.15× | 9/10 | 8/10 |
| pairs-regions | 24.02 | 19.20 | 22.15 | 1.11× | 0.86× | 10/10 | 2/10 |
| pairs-refresh | 34.88 | 40.03 | 29.95 | 1.18× | 1.42× | 8/10 | 9/10 |
| pairs-counter | 18.89 | 31.79 | 19.15 | 0.98× | 1.64× | 4/10 | 9/10 |
| pairs-engine | 23.87 | 38.15 | 23.81 | 1.01× | 1.64× | 5/10 | 10/10 |
| distinct-hot | 10.07 | 18.52 | 9.93 | 1.03× | 1.89× | 6/10 | 10/10 |
| distinct-one | 25.06 | 29.87 | 25.30 | 0.98× | 1.16× | 3/10 | 10/10 |
| distinct-wide | 15.93 | 18.37 | 14.08 | 1.08× | 1.31× | 7/10 | 10/10 |
| distinct-sparse | 7.36 | 7.45 | 7.36 | 1.01× | 0.99× | 7/10 | 4/10 |

[dense46a](dense46a.csv)

