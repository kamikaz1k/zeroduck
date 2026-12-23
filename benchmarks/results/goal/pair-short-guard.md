### pair-short-mix versus pair-hot and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-hot | DuckDB | Candidate | vs pair-hot | vs DuckDB | Wins vs pair-hot | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q13 phrase ranking | 497.39 | 457.07 | 410.08 | 1.00× | 1.17× | 4/9 | 6/9 |
| Q6 distinct phrases | 509.11 | 502.92 | 382.99 | 1.16× | 1.21× | 7/9 | 8/9 |
| report-Q15-100 | 731.08 | 732.04 | 641.79 | 1.10× | 1.14× | 6/9 | 7/9 |
| report-Q14-100 | 871.07 | 1512.87 | 1057.01 | 0.96× | 1.45× | 4/9 | 7/9 |
| report-Q11-100 | 106.69 | 148.95 | 99.26 | 0.99× | 1.36× | 4/9 | 9/9 |
| report-Q9-100 | 397.01 | 745.93 | 467.55 | 0.94× | 1.62× | 4/9 | 9/9 |
| report-Q15-8 | 125.27 | 77.26 | 96.68 | 1.15× | 0.79× | 7/9 | 2/9 |
| report-Q14-8 | 82.36 | 98.86 | 88.37 | 0.91× | 1.24× | 3/9 | 6/9 |
| report-Q11-8 | 16.79 | 16.64 | 14.24 | 1.03× | 1.10× | 5/9 | 8/9 |
| report-Q9-8 | 43.75 | 49.86 | 39.42 | 1.10× | 1.15× | 6/9 | 5/9 |
| Q38 Title ranking | 13.79 | 35.51 | 13.21 | 1.03× | 2.62× | 7/9 | 9/9 |
| Q37 URL ranking | 28.48 | 58.29 | 28.26 | 0.98× | 2.10× | 3/9 | 9/9 |
| top8 | 37.53 | 43.81 | 37.45 | 0.97× | 1.17× | 4/9 | 8/9 |
| phrases8 | 33.21 | 47.08 | 38.72 | 0.93× | 1.20× | 1/9 | 8/9 |
| exact-Title-8 | 203.66 | 222.70 | 214.72 | 0.85× | 1.04× | 3/9 | 6/9 |
| exact-Referer-8 | 228.20 | 180.66 | 175.73 | 0.99× | 0.98× | 4/9 | 4/9 |
| exact-URL-8 | 202.85 | 239.50 | 183.89 | 1.08× | 1.18× | 5/9 | 6/9 |
| self-many-group | 71.19 | 50.35 | 57.38 | 1.29× | 0.88× | 7/9 | 2/9 |
| self-many-exact | 46.50 | 37.11 | 33.34 | 1.36× | 1.11× | 9/9 | 8/9 |
| composite-wide | 32.78 | 19.12 | 32.13 | 1.02× | 0.61× | 6/9 | 0/9 |
| composite-hot | 9.22 | 10.06 | 7.61 | 1.06× | 1.29× | 6/9 | 8/9 |
| composite-sparse | 11.65 | 8.22 | 10.49 | 1.04× | 0.88× | 6/9 | 1/9 |
| composite-one | 69.24 | 18.91 | 26.90 | 2.54× | 0.73× | 9/9 | 0/9 |

[pair-short-guard](pair-short-guard.csv)

