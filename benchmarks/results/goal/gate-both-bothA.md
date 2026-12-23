### gate-both versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-one | 23.19 | 21.44 | 23.76 | 1.06× | 0.88× | 5/9 | 0/9 |
| composite-wide | 30.74 | 16.68 | 29.05 | 1.06× | 0.59× | 6/9 | 0/9 |
| composite-sparse | 5.96 | 5.81 | 5.23 | 1.12× | 1.10× | 8/9 | 8/9 |
| composite-hot | 5.70 | 7.18 | 5.48 | 1.01× | 1.26× | 5/9 | 9/9 |
| distinct-one | 22.41 | 25.86 | 22.62 | 1.03× | 1.12× | 5/9 | 9/9 |
| distinct-wide | 13.39 | 18.02 | 16.24 | 0.78× | 1.19× | 3/9 | 6/9 |
| distinct-sparse | 6.87 | 6.20 | 6.23 | 1.10× | 1.04× | 7/9 | 7/9 |
| distinct-hot | 9.74 | 18.08 | 9.62 | 1.03× | 1.91× | 5/9 | 9/9 |
| report-Q11-8 | 9.76 | 12.43 | 9.87 | 0.99× | 1.28× | 2/9 | 9/9 |
| report-Q14-8 | 53.62 | 77.81 | 52.98 | 1.01× | 1.49× | 5/9 | 8/9 |
| report-Q15-8 | 54.49 | 56.10 | 51.77 | 1.05× | 1.08× | 8/9 | 8/9 |
| report-Q11-100 | 61.36 | 116.81 | 63.23 | 0.99× | 1.87× | 3/9 | 9/9 |
| report-Q14-100 | 432.44 | 785.75 | 438.63 | 1.06× | 1.83× | 6/9 | 9/9 |
| report-Q15-100 | 524.61 | 609.24 | 440.57 | 1.09× | 1.28× | 8/9 | 8/9 |

[both46a](both46a.csv)

