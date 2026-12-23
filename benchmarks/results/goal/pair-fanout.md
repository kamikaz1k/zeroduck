### pair-primary versus pair-cache and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-cache | DuckDB | Candidate | vs pair-cache | vs DuckDB | Wins vs pair-cache | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-one | 92.91 | 17.85 | 71.20 | 1.30× | 0.26× | 8/9 | 0/9 |
| composite-wide | 29.95 | 18.51 | 33.01 | 0.97× | 0.55× | 4/9 | 0/9 |
| composite-hot | 27.22 | 6.92 | 36.64 | 0.77× | 0.19× | 0/9 | 0/9 |
| composite-sparse | 10.44 | 6.05 | 6.58 | 1.64× | 0.94× | 9/9 | 1/9 |
| report-Q15-8 | 80.77 | 63.22 | 62.20 | 1.20× | 0.94× | 8/9 | 4/9 |
| report-Q15-100 | 863.66 | 829.25 | 742.13 | 1.09× | 1.14× | 8/9 | 6/9 |

[pair-fanout](pair-fanout.csv)

