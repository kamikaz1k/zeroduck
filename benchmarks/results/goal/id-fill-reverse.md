### id-fill versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-100 | 67.02 | 162.04 | 66.71 | 1.06× | 2.31× | 6/10 | 10/10 |
| report-Q9-100 | 251.84 | 410.91 | 250.32 | 1.02× | 1.66× | 7/10 | 10/10 |
| report-Q11-8 | 9.80 | 12.50 | 9.46 | 1.03× | 1.32× | 9/10 | 10/10 |
| report-Q9-8 | 27.98 | 34.36 | 27.73 | 1.02× | 1.26× | 7/10 | 10/10 |
| report-Q14-8 | 52.17 | 73.97 | 54.30 | 0.98× | 1.33× | 3/10 | 9/10 |
| report-Q15-8 | 57.85 | 63.23 | 59.72 | 0.96× | 1.00× | 3/10 | 5/10 |
| pairs-shuffled | 22.79 | 29.47 | 22.27 | 0.96× | 1.32× | 3/10 | 9/10 |
| pairs-runs | 7.76 | 16.58 | 7.51 | 1.08× | 2.27× | 7/10 | 10/10 |
| distinct-one | 23.57 | 26.48 | 22.89 | 1.01× | 1.15× | 5/10 | 8/10 |
| distinct-hot | 9.57 | 17.39 | 9.32 | 1.03× | 1.86× | 6/10 | 10/10 |
| distinct-wide | 13.46 | 17.89 | 15.42 | 0.88× | 1.33× | 3/10 | 10/10 |
| distinct-sparse | 6.11 | 6.08 | 6.33 | 0.95× | 0.97× | 4/10 | 2/10 |
| Q5 distinct users | 104.02 | 295.32 | 99.72 | 1.03× | 2.90× | 6/10 | 10/10 |
| Q8 grouped count | 3.15 | 29.65 | 3.28 | 0.97× | 9.30× | 4/10 | 10/10 |
| Hits regions | 3.92 | 8.20 | 3.91 | 1.00× | 2.07× | 5/10 | 10/10 |
| Q37 URL ranking | 26.16 | 56.44 | 26.33 | 1.01× | 2.24× | 6/10 | 10/10 |
| Q38 Title ranking | 12.71 | 32.77 | 12.67 | 1.00× | 2.66× | 5/10 | 10/10 |
| report-Q14-100 | 516.20 | 793.70 | 454.80 | 1.12× | 1.68× | 6/10 | 10/10 |

[ids46](ids46.csv)

