### gate-both versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 506.92 | 554.85 | 426.33 | 1.19× | 1.29× | 7/9 | 8/9 |
| report-Q14-100 | 461.41 | 836.10 | 418.40 | 1.06× | 2.04× | 6/9 | 9/9 |
| report-Q11-100 | 63.31 | 120.65 | 67.20 | 1.01× | 1.68× | 5/9 | 9/9 |
| report-Q15-8 | 55.02 | 55.57 | 51.76 | 1.07× | 1.08× | 9/9 | 9/9 |
| report-Q14-8 | 53.23 | 72.75 | 54.83 | 1.05× | 1.43× | 6/9 | 8/9 |
| report-Q11-8 | 9.67 | 12.37 | 9.74 | 1.01× | 1.25× | 5/9 | 9/9 |
| distinct-hot | 9.98 | 18.16 | 10.10 | 1.00× | 1.80× | 4/9 | 9/9 |
| distinct-sparse | 6.58 | 6.00 | 5.63 | 1.17× | 1.05× | 8/9 | 8/9 |
| distinct-wide | 14.72 | 17.53 | 18.44 | 0.84× | 1.00× | 2/9 | 5/9 |
| distinct-one | 22.35 | 26.39 | 21.87 | 1.03× | 1.21× | 7/9 | 9/9 |
| composite-hot | 5.54 | 6.96 | 5.53 | 1.04× | 1.26× | 6/9 | 9/9 |
| composite-sparse | 6.04 | 5.74 | 5.09 | 1.14× | 1.13× | 9/9 | 8/9 |
| composite-wide | 31.23 | 18.46 | 28.11 | 1.06× | 0.60× | 7/9 | 0/9 |
| composite-one | 21.20 | 18.51 | 19.38 | 1.06× | 0.88× | 8/9 | 1/9 |

[both46b](both46b.csv)

