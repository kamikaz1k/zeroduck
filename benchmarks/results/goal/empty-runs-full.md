### empty-runs versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 256.83 | 393.81 | 251.58 | 1.00× | 1.53× | 5/10 | 9/10 |
| Q13 phrase ranking | 288.09 | 391.35 | 300.46 | 1.01× | 1.32× | 6/10 | 9/10 |
| report-Q14-100 | 479.12 | 817.69 | 492.50 | 0.93× | 1.65× | 3/10 | 10/10 |
| report-Q15-100 | 478.36 | 578.89 | 472.36 | 1.01× | 1.23× | 5/10 | 8/10 |
| composite-one | 21.20 | 17.47 | 20.52 | 0.98× | 0.83× | 4/10 | 0/10 |
| composite-wide | 30.71 | 18.67 | 31.74 | 0.97× | 0.59× | 3/10 | 0/10 |
| composite-sparse | 6.22 | 5.90 | 6.04 | 1.05× | 0.97× | 6/10 | 3/10 |
| composite-hot | 5.60 | 7.83 | 6.04 | 0.97× | 1.31× | 3/10 | 10/10 |
| distinct-one | 22.57 | 26.95 | 22.50 | 1.00× | 1.18× | 5/10 | 8/10 |
| distinct-hot | 9.78 | 17.29 | 9.54 | 0.98× | 1.77× | 4/10 | 10/10 |
| self-dict-exact | 2.28 | 5.66 | 2.32 | 0.98× | 2.47× | 5/10 | 10/10 |
| self-dict-group | 3.68 | 6.07 | 3.72 | 0.99× | 1.61× | 5/10 | 10/10 |
| self-hot-group | 14.34 | 20.57 | 14.58 | 0.96× | 1.41× | 4/10 | 10/10 |
| self-many-exact | 31.13 | 36.07 | 31.97 | 1.00× | 1.18× | 5/10 | 7/10 |
| self-many-group | 42.34 | 41.93 | 43.05 | 1.00× | 0.99× | 4/10 | 4/10 |
| self-spread-group | 12.45 | 17.47 | 12.70 | 0.99× | 1.37× | 3/10 | 10/10 |
| exact-URL-8 | 128.35 | 140.30 | 125.47 | 1.02× | 1.10× | 5/10 | 8/10 |
| exact-Title-8 | 134.31 | 167.07 | 132.10 | 1.00× | 1.25× | 5/10 | 7/10 |
| exact-Referer-8 | 153.03 | 160.11 | 149.23 | 0.95× | 1.06× | 4/10 | 7/10 |
| phrases8 | 32.49 | 46.08 | 32.11 | 1.00× | 1.39× | 6/10 | 10/10 |
| top8 | 36.71 | 40.55 | 36.99 | 1.01× | 1.11× | 6/10 | 9/10 |
| report-Q11-100 | 66.15 | 153.03 | 70.65 | 0.99× | 1.85× | 4/10 | 10/10 |
| report-Q14-8 | 53.20 | 82.31 | 54.20 | 0.96× | 1.48× | 3/10 | 9/10 |
| report-Q15-8 | 54.98 | 59.68 | 55.61 | 0.99× | 1.05× | 2/10 | 7/10 |

[short46](short46.csv)

