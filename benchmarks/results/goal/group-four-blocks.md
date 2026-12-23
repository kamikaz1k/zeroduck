### group-four versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 400.20 | 678.07 | 409.61 | 0.83× | 1.74× | 8/20 | 13/20 |
| report-Q9-8 | 32.91 | 41.62 | 32.72 | 1.01× | 1.31× | 11/20 | 17/20 |
| pairs-refresh | 37.77 | 42.96 | 33.91 | 1.23× | 1.32× | 17/20 | 19/20 |
| pairs-regions | 26.26 | 22.15 | 26.47 | 1.11× | 0.88× | 15/20 | 3/20 |
| pairs-counter | 24.40 | 43.33 | 23.02 | 1.05× | 1.96× | 13/20 | 18/20 |
| pairs-engine | 32.44 | 50.30 | 32.08 | 1.12× | 1.67× | 12/20 | 15/20 |
| pairs-taxi | 278.49 | 169.26 | 497.66 | 0.91× | 0.37× | 8/20 | 1/20 |
| pairs-runs | 8.77 | 19.22 | 8.38 | 1.02× | 2.30× | 13/20 | 20/20 |
| pairs-shuffled | 28.37 | 37.63 | 28.92 | 0.93× | 1.32× | 9/20 | 14/20 |

[four46-a](four46-a.csv) · [four46-b](four46-b.csv)

