### log-recent versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-sparse | 7.24 | 7.12 | 7.64 | 0.96× | 0.93× | 2/10 | 2/10 |
| distinct-wide | 15.59 | 18.91 | 16.08 | 0.98× | 1.22× | 4/10 | 10/10 |
| distinct-one | 25.64 | 29.59 | 25.28 | 1.00× | 1.11× | 4/10 | 10/10 |
| distinct-hot | 10.28 | 19.41 | 10.18 | 0.97× | 1.89× | 5/10 | 10/10 |
| pairs-engine | 23.88 | 36.96 | 22.30 | 1.07× | 1.61× | 8/10 | 10/10 |
| pairs-counter | 18.88 | 33.06 | 19.47 | 0.97× | 1.60× | 3/10 | 10/10 |
| pairs-refresh | 27.29 | 36.04 | 22.31 | 1.23× | 1.61× | 9/10 | 9/10 |
| pairs-regions | 23.38 | 17.83 | 20.93 | 1.13× | 0.86× | 9/10 | 1/10 |
| pairs-taxi | 180.40 | 97.20 | 91.14 | 2.00× | 1.08× | 10/10 | 10/10 |
| pairs-shuffled | 21.81 | 32.90 | 21.72 | 1.01× | 1.49× | 6/10 | 9/10 |
| pairs-runs | 8.31 | 16.78 | 8.37 | 1.00× | 2.09× | 4/10 | 10/10 |
| report-Q14-8 | 53.14 | 81.25 | 57.62 | 0.93× | 1.45× | 2/10 | 9/10 |
| report-Q11-8 | 10.00 | 13.83 | 10.31 | 0.96× | 1.33× | 3/10 | 10/10 |
| report-Q9-8 | 29.48 | 33.23 | 28.95 | 1.02× | 1.15× | 7/10 | 10/10 |
| report-Q9-100 | 274.34 | 552.05 | 292.55 | 0.97× | 1.70× | 5/10 | 10/10 |

[dense46b](dense46b.csv)

