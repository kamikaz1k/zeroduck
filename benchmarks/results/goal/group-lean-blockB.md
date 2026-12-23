### group-lean versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-shuffled | 53.18 | 51.18 | 31.69 | 1.21× | 1.39× | 5/10 | 7/10 |
| pairs-runs | 9.45 | 20.24 | 9.77 | 0.98× | 2.18× | 5/10 | 10/10 |
| pairs-taxi | 491.83 | 249.09 | 439.37 | 0.99× | 0.48× | 5/10 | 0/10 |
| pairs-engine | 37.40 | 57.03 | 39.55 | 1.10× | 1.35× | 7/10 | 6/10 |
| pairs-counter | 28.72 | 63.04 | 24.44 | 1.07× | 2.23× | 7/10 | 9/10 |
| pairs-regions | 75.58 | 31.42 | 31.64 | 1.68× | 0.88× | 7/10 | 3/10 |
| pairs-refresh | 38.92 | 46.69 | 37.54 | 1.05× | 1.15× | 7/10 | 9/10 |
| report-Q9-8 | 32.40 | 38.96 | 29.35 | 1.08× | 1.30× | 9/10 | 9/10 |
| report-Q9-100 | 400.20 | 769.18 | 376.13 | 1.05× | 2.10× | 6/10 | 8/10 |

[four46-b](four46-b.csv)

