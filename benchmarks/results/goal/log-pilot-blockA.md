### log-pilot versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 385.77 | 507.73 | 290.86 | 0.99× | 1.58× | 5/10 | 10/10 |
| report-Q9-8 | 33.31 | 47.13 | 38.46 | 1.02× | 1.39× | 5/10 | 8/10 |
| pairs-refresh | 36.90 | 42.41 | 29.60 | 1.27× | 1.43× | 10/10 | 10/10 |
| pairs-regions | 24.51 | 20.32 | 22.15 | 1.12× | 0.92× | 10/10 | 0/10 |
| pairs-counter | 21.66 | 40.06 | 24.41 | 0.93× | 1.66× | 3/10 | 10/10 |
| pairs-engine | 27.32 | 47.72 | 26.36 | 1.02× | 1.66× | 5/10 | 10/10 |
| pairs-taxi | 232.65 | 155.94 | 186.72 | 1.32× | 0.86× | 8/10 | 3/10 |
| pairs-runs | 8.12 | 18.02 | 7.95 | 1.01× | 2.32× | 5/10 | 10/10 |
| pairs-shuffled | 24.99 | 32.38 | 25.94 | 1.04× | 1.39× | 7/10 | 9/10 |

[four46-a](four46-a.csv)

