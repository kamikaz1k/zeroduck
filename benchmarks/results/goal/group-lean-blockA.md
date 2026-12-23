### group-lean versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 385.77 | 507.73 | 394.43 | 1.02× | 1.65× | 5/10 | 7/10 |
| report-Q9-8 | 33.31 | 47.13 | 35.60 | 1.01× | 1.28× | 6/10 | 9/10 |
| pairs-refresh | 36.90 | 42.41 | 32.34 | 1.06× | 1.32× | 10/10 | 10/10 |
| pairs-regions | 24.51 | 20.32 | 23.88 | 1.02× | 0.86× | 6/10 | 0/10 |
| pairs-counter | 21.66 | 40.06 | 20.26 | 1.14× | 2.05× | 8/10 | 9/10 |
| pairs-engine | 27.32 | 47.72 | 29.19 | 0.99× | 1.65× | 5/10 | 10/10 |
| pairs-taxi | 232.65 | 155.94 | 250.80 | 1.01× | 0.62× | 5/10 | 1/10 |
| pairs-runs | 8.12 | 18.02 | 8.03 | 1.02× | 2.23× | 5/10 | 10/10 |
| pairs-shuffled | 24.99 | 32.38 | 25.76 | 0.99× | 1.35× | 4/10 | 9/10 |

[four46-a](four46-a.csv)

