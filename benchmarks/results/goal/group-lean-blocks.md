### group-lean versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 400.20 | 678.07 | 394.43 | 1.05× | 1.81× | 11/20 | 15/20 |
| report-Q9-8 | 32.91 | 41.62 | 31.83 | 1.02× | 1.30× | 15/20 | 18/20 |
| pairs-refresh | 37.77 | 42.96 | 33.76 | 1.06× | 1.28× | 17/20 | 19/20 |
| pairs-regions | 26.26 | 22.15 | 27.31 | 1.04× | 0.86× | 13/20 | 3/20 |
| pairs-counter | 24.40 | 43.33 | 22.04 | 1.12× | 2.14× | 15/20 | 18/20 |
| pairs-engine | 32.44 | 50.30 | 31.69 | 1.07× | 1.59× | 12/20 | 16/20 |
| pairs-taxi | 278.49 | 169.26 | 291.93 | 1.01× | 0.54× | 10/20 | 1/20 |
| pairs-runs | 8.77 | 19.22 | 8.21 | 1.01× | 2.19× | 10/20 | 20/20 |
| pairs-shuffled | 28.37 | 37.63 | 26.12 | 0.99× | 1.36× | 9/20 | 16/20 |

[four46-a](four46-a.csv) · [four46-b](four46-b.csv)

