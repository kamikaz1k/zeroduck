### group-four versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-shuffled | 53.18 | 51.18 | 40.48 | 1.03× | 1.10× | 5/10 | 5/10 |
| pairs-runs | 9.45 | 20.24 | 8.89 | 1.03× | 2.24× | 6/10 | 10/10 |
| pairs-taxi | 491.83 | 249.09 | 863.98 | 0.55× | 0.32× | 3/10 | 0/10 |
| pairs-engine | 37.40 | 57.03 | 36.15 | 1.07× | 1.63× | 5/10 | 7/10 |
| pairs-counter | 28.72 | 63.04 | 26.62 | 1.13× | 1.90× | 6/10 | 8/10 |
| pairs-regions | 75.58 | 31.42 | 40.77 | 1.79× | 0.85× | 7/10 | 3/10 |
| pairs-refresh | 38.92 | 46.69 | 34.99 | 1.26× | 1.30× | 8/10 | 9/10 |
| report-Q9-8 | 32.40 | 38.96 | 31.48 | 1.02× | 1.25× | 6/10 | 9/10 |
| report-Q9-100 | 400.20 | 769.18 | 553.51 | 0.79× | 1.53× | 2/10 | 6/10 |

[four46-b](four46-b.csv)

