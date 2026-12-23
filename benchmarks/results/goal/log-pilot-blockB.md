### log-pilot versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-shuffled | 53.18 | 51.18 | 61.04 | 0.70× | 1.03× | 4/10 | 5/10 |
| pairs-runs | 9.45 | 20.24 | 9.57 | 1.00× | 2.22× | 5/10 | 10/10 |
| pairs-taxi | 491.83 | 249.09 | 527.02 | 1.52× | 0.52× | 6/10 | 2/10 |
| pairs-engine | 37.40 | 57.03 | 32.56 | 1.10× | 1.77× | 8/10 | 10/10 |
| pairs-counter | 28.72 | 63.04 | 32.71 | 1.10× | 1.68× | 6/10 | 9/10 |
| pairs-regions | 75.58 | 31.42 | 36.89 | 1.29× | 0.72× | 6/10 | 3/10 |
| pairs-refresh | 38.92 | 46.69 | 35.66 | 1.10× | 1.25× | 6/10 | 7/10 |
| report-Q9-8 | 32.40 | 38.96 | 33.23 | 0.99× | 1.22× | 4/10 | 10/10 |
| report-Q9-100 | 400.20 | 769.18 | 738.42 | 0.60× | 1.36× | 3/10 | 7/10 |

[four46-b](four46-b.csv)

