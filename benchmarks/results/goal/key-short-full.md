### key-short versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 256.83 | 393.81 | 261.96 | 0.98× | 1.48× | 4/10 | 8/10 |
| Q13 phrase ranking | 288.09 | 391.35 | 299.99 | 0.98× | 1.32× | 4/10 | 10/10 |
| report-Q14-100 | 479.12 | 817.69 | 532.43 | 0.85× | 1.50× | 3/10 | 10/10 |
| report-Q15-100 | 478.36 | 578.89 | 449.89 | 1.06× | 1.29× | 6/10 | 9/10 |
| composite-one | 21.20 | 17.47 | 20.88 | 0.98× | 0.80× | 3/10 | 0/10 |
| composite-wide | 30.71 | 18.67 | 31.69 | 0.99× | 0.60× | 4/10 | 0/10 |
| composite-sparse | 6.22 | 5.90 | 5.94 | 1.03× | 0.99× | 7/10 | 4/10 |
| composite-hot | 5.60 | 7.83 | 5.46 | 1.02× | 1.40× | 8/10 | 10/10 |
| distinct-one | 22.57 | 26.95 | 23.19 | 0.97× | 1.18× | 3/10 | 9/10 |
| distinct-hot | 9.78 | 17.29 | 9.99 | 0.92× | 1.76× | 4/10 | 10/10 |
| self-dict-exact | 2.28 | 5.66 | 3.12 | 0.72× | 1.84× | 2/10 | 10/10 |
| self-dict-group | 3.68 | 6.07 | 4.40 | 0.84× | 1.41× | 1/10 | 10/10 |
| self-hot-group | 14.34 | 20.57 | 13.92 | 0.99× | 1.49× | 5/10 | 10/10 |
| self-many-exact | 31.13 | 36.07 | 26.73 | 1.16× | 1.33× | 8/10 | 10/10 |
| self-many-group | 42.34 | 41.93 | 38.69 | 1.11× | 1.13× | 8/10 | 7/10 |
| self-spread-group | 12.45 | 17.47 | 11.42 | 1.10× | 1.52× | 8/10 | 10/10 |
| exact-URL-8 | 128.35 | 140.30 | 120.47 | 1.04× | 1.15× | 8/10 | 9/10 |
| exact-Title-8 | 134.31 | 167.07 | 131.15 | 1.01× | 1.28× | 5/10 | 9/10 |
| exact-Referer-8 | 153.03 | 160.11 | 133.86 | 0.98× | 1.22× | 5/10 | 7/10 |
| phrases8 | 32.49 | 46.08 | 33.69 | 0.99× | 1.31× | 5/10 | 10/10 |
| top8 | 36.71 | 40.55 | 36.23 | 1.04× | 1.12× | 7/10 | 8/10 |
| report-Q11-100 | 66.15 | 153.03 | 67.22 | 0.97× | 2.00× | 4/10 | 10/10 |
| report-Q14-8 | 53.20 | 82.31 | 53.93 | 1.01× | 1.52× | 6/10 | 10/10 |
| report-Q15-8 | 54.98 | 59.68 | 55.03 | 1.00× | 1.10× | 5/10 | 8/10 |

[short46](short46.csv)

