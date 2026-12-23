### id-high versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-100 | 67.02 | 162.04 | 63.39 | 1.10× | 2.55× | 7/10 | 10/10 |
| report-Q9-100 | 251.84 | 410.91 | 232.86 | 1.09× | 1.79× | 8/10 | 10/10 |
| report-Q11-8 | 9.80 | 12.50 | 9.27 | 1.06× | 1.33× | 8/10 | 10/10 |
| report-Q9-8 | 27.98 | 34.36 | 27.75 | 1.02× | 1.21× | 6/10 | 10/10 |
| report-Q14-8 | 52.17 | 73.97 | 52.23 | 0.99× | 1.41× | 5/10 | 9/10 |
| report-Q15-8 | 57.85 | 63.23 | 57.71 | 0.99× | 1.06× | 4/10 | 6/10 |
| pairs-shuffled | 22.79 | 29.47 | 22.33 | 1.01× | 1.28× | 6/10 | 10/10 |
| pairs-runs | 7.76 | 16.58 | 7.69 | 1.03× | 2.16× | 7/10 | 10/10 |
| distinct-one | 23.57 | 26.48 | 22.70 | 1.02× | 1.16× | 6/10 | 9/10 |
| distinct-hot | 9.57 | 17.39 | 9.82 | 0.98× | 1.77× | 4/10 | 10/10 |
| distinct-wide | 13.46 | 17.89 | 13.55 | 1.04× | 1.40× | 6/10 | 10/10 |
| distinct-sparse | 6.11 | 6.08 | 6.31 | 0.95× | 0.96× | 3/10 | 3/10 |
| Q5 distinct users | 104.02 | 295.32 | 104.22 | 1.01× | 2.79× | 5/10 | 10/10 |
| Q8 grouped count | 3.15 | 29.65 | 3.15 | 0.96× | 9.04× | 2/10 | 10/10 |
| Hits regions | 3.92 | 8.20 | 3.94 | 0.99× | 2.06× | 3/10 | 10/10 |
| Q37 URL ranking | 26.16 | 56.44 | 25.98 | 1.01× | 2.22× | 5/10 | 10/10 |
| Q38 Title ranking | 12.71 | 32.77 | 12.67 | 1.01× | 2.67× | 6/10 | 10/10 |
| report-Q14-100 | 516.20 | 793.70 | 445.98 | 1.08× | 1.72× | 6/10 | 10/10 |

[ids46](ids46.csv)

