### log-pilot versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 400.20 | 678.07 | 432.29 | 0.97× | 1.55× | 8/20 | 17/20 |
| report-Q9-8 | 32.91 | 41.62 | 33.68 | 1.00× | 1.24× | 9/20 | 18/20 |
| pairs-refresh | 37.77 | 42.96 | 30.30 | 1.23× | 1.39× | 16/20 | 17/20 |
| pairs-regions | 26.26 | 22.15 | 23.84 | 1.12× | 0.91× | 16/20 | 3/20 |
| pairs-counter | 24.40 | 43.33 | 24.82 | 0.97× | 1.67× | 9/20 | 19/20 |
| pairs-engine | 32.44 | 50.30 | 28.44 | 1.06× | 1.71× | 13/20 | 20/20 |
| pairs-taxi | 278.49 | 169.26 | 322.52 | 1.36× | 0.70× | 14/20 | 5/20 |
| pairs-runs | 8.77 | 19.22 | 8.67 | 1.01× | 2.25× | 10/20 | 20/20 |
| pairs-shuffled | 28.37 | 37.63 | 28.93 | 1.02× | 1.27× | 11/20 | 14/20 |

[four46-a](four46-a.csv) · [four46-b](four46-b.csv)

