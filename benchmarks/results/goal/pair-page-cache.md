### pair-hot versus pair-primary and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-primary | DuckDB | Candidate | vs pair-primary | vs DuckDB | Wins vs pair-primary | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-one | 112.97 | 32.22 | 111.60 | 1.09× | 0.20× | 6/9 | 0/9 |
| composite-wide | 35.00 | 18.11 | 35.81 | 0.98× | 0.56× | 3/9 | 0/9 |
| composite-hot | 35.08 | 7.59 | 6.85 | 5.35× | 1.06× | 9/9 | 6/9 |
| composite-sparse | 6.48 | 6.29 | 6.25 | 1.00× | 0.98× | 6/9 | 2/9 |
| report-Q15-8 | 69.96 | 61.78 | 65.40 | 1.03× | 0.93× | 6/9 | 2/9 |
| report-Q15-100 | 653.15 | 735.91 | 908.15 | 0.89× | 1.00× | 2/9 | 5/9 |

[pair-page-cache](pair-page-cache.csv)

