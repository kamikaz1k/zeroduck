### group-mark versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 323.08 | 557.86 | 298.55 | 1.16× | 1.71× | 5/8 | 7/8 |
| report-Q9-8 | 48.60 | 42.63 | 38.31 | 1.05× | 1.12× | 5/8 | 6/8 |
| pairs-refresh | 48.23 | 55.69 | 37.10 | 1.09× | 1.24× | 4/8 | 7/8 |
| pairs-counter | 44.57 | 61.54 | 26.40 | 1.74× | 2.07× | 7/8 | 8/8 |
| pairs-engine | 33.75 | 45.46 | 25.00 | 1.27× | 1.87× | 8/8 | 8/8 |
| pairs-regions | 26.79 | 21.94 | 24.49 | 1.10× | 0.88× | 6/8 | 1/8 |
| pairs-quantity | 936.03 | 1237.28 | 1394.99 | 0.67× | 0.85× | 3/8 | 3/8 |
| pairs-taxi | 256.56 | 134.37 | 290.03 | 0.92× | 0.51× | 3/8 | 0/8 |
| pairs-shuffled | 29.50 | 38.73 | 33.82 | 0.96× | 1.29× | 3/8 | 6/8 |
| pairs-runs | 7.98 | 18.11 | 8.04 | 0.95× | 2.34× | 3/8 | 8/8 |

[idmap46b](idmap46b.csv)

