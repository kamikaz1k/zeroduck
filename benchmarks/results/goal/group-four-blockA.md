### group-four versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 385.77 | 507.73 | 292.84 | 1.10× | 1.74× | 6/10 | 7/10 |
| report-Q9-8 | 33.31 | 47.13 | 34.10 | 1.00× | 1.38× | 5/10 | 8/10 |
| pairs-refresh | 36.90 | 42.41 | 32.58 | 1.21× | 1.32× | 9/10 | 10/10 |
| pairs-regions | 24.51 | 20.32 | 23.00 | 1.07× | 0.88× | 8/10 | 0/10 |
| pairs-counter | 21.66 | 40.06 | 20.80 | 1.05× | 2.00× | 7/10 | 10/10 |
| pairs-engine | 27.32 | 47.72 | 26.39 | 1.12× | 1.74× | 7/10 | 8/10 |
| pairs-taxi | 232.65 | 155.94 | 241.63 | 1.00× | 0.57× | 5/10 | 1/10 |
| pairs-runs | 8.12 | 18.02 | 7.92 | 1.02× | 2.36× | 7/10 | 10/10 |
| pairs-shuffled | 24.99 | 32.38 | 25.32 | 0.93× | 1.33× | 4/10 | 9/10 |

[four46-a](four46-a.csv)

