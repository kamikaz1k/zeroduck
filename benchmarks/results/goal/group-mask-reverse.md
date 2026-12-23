### group-mask versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-100 | 67.02 | 162.04 | 69.27 | 0.98× | 2.10× | 3/10 | 9/10 |
| report-Q9-100 | 251.84 | 410.91 | 238.02 | 1.04× | 1.66× | 7/10 | 10/10 |
| report-Q11-8 | 9.80 | 12.50 | 9.64 | 1.03× | 1.34× | 7/10 | 10/10 |
| report-Q9-8 | 27.98 | 34.36 | 27.68 | 1.01× | 1.23× | 7/10 | 10/10 |
| report-Q14-8 | 52.17 | 73.97 | 52.49 | 0.99× | 1.40× | 4/10 | 9/10 |
| report-Q15-8 | 57.85 | 63.23 | 58.36 | 0.98× | 1.02× | 4/10 | 7/10 |
| pairs-shuffled | 22.79 | 29.47 | 21.26 | 1.00× | 1.35× | 5/10 | 10/10 |
| pairs-runs | 7.76 | 16.58 | 7.65 | 1.02× | 2.16× | 7/10 | 10/10 |
| distinct-one | 23.57 | 26.48 | 23.94 | 0.97× | 1.14× | 4/10 | 8/10 |
| distinct-hot | 9.57 | 17.39 | 9.62 | 1.00× | 1.88× | 5/10 | 10/10 |
| distinct-wide | 13.46 | 17.89 | 14.27 | 1.00× | 1.45× | 5/10 | 10/10 |
| distinct-sparse | 6.11 | 6.08 | 6.24 | 0.97× | 0.96× | 3/10 | 3/10 |
| Q5 distinct users | 104.02 | 295.32 | 99.51 | 1.03× | 2.94× | 6/10 | 10/10 |
| Q8 grouped count | 3.15 | 29.65 | 3.29 | 0.97× | 9.50× | 3/10 | 10/10 |
| Hits regions | 3.92 | 8.20 | 3.94 | 0.99× | 2.03× | 3/10 | 10/10 |
| Q37 URL ranking | 26.16 | 56.44 | 25.61 | 1.02× | 2.20× | 6/10 | 10/10 |
| Q38 Title ranking | 12.71 | 32.77 | 12.57 | 1.01× | 2.64× | 6/10 | 10/10 |
| report-Q14-100 | 516.20 | 793.70 | 512.46 | 0.98× | 1.63× | 4/10 | 10/10 |

[ids46](ids46.csv)

