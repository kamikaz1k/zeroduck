### keys-tier versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 256.83 | 393.81 | 275.60 | 0.91× | 1.48× | 1/10 | 10/10 |
| Q13 phrase ranking | 288.09 | 391.35 | 340.45 | 0.85× | 1.20× | 2/10 | 8/10 |
| report-Q14-100 | 479.12 | 817.69 | 576.39 | 0.80× | 1.44× | 3/10 | 10/10 |
| report-Q15-100 | 478.36 | 578.89 | 436.96 | 1.11× | 1.29× | 9/10 | 10/10 |
| composite-one | 21.20 | 17.47 | 20.02 | 1.01× | 0.82× | 6/10 | 0/10 |
| composite-wide | 30.71 | 18.67 | 30.15 | 1.02× | 0.60× | 6/10 | 0/10 |
| composite-sparse | 6.22 | 5.90 | 6.24 | 0.98× | 0.95× | 4/10 | 1/10 |
| composite-hot | 5.60 | 7.83 | 5.84 | 0.97× | 1.36× | 3/10 | 10/10 |
| distinct-one | 22.57 | 26.95 | 23.10 | 0.98× | 1.17× | 2/10 | 10/10 |
| distinct-hot | 9.78 | 17.29 | 10.08 | 0.95× | 1.79× | 3/10 | 10/10 |
| self-dict-exact | 2.28 | 5.66 | 2.16 | 0.98× | 2.51× | 4/10 | 10/10 |
| self-dict-group | 3.68 | 6.07 | 3.58 | 1.02× | 1.68× | 6/10 | 10/10 |
| self-hot-group | 14.34 | 20.57 | 14.44 | 0.97× | 1.52× | 4/10 | 10/10 |
| self-many-exact | 31.13 | 36.07 | 30.45 | 1.09× | 1.26× | 7/10 | 9/10 |
| self-many-group | 42.34 | 41.93 | 45.08 | 0.97× | 0.95× | 2/10 | 2/10 |
| self-spread-group | 12.45 | 17.47 | 12.45 | 1.00× | 1.41× | 5/10 | 10/10 |
| exact-URL-8 | 128.35 | 140.30 | 123.54 | 1.06× | 1.13× | 8/10 | 8/10 |
| exact-Title-8 | 134.31 | 167.07 | 129.00 | 1.04× | 1.30× | 7/10 | 10/10 |
| exact-Referer-8 | 153.03 | 160.11 | 136.59 | 0.97× | 1.17× | 4/10 | 8/10 |
| phrases8 | 32.49 | 46.08 | 35.79 | 0.97× | 1.24× | 3/10 | 8/10 |
| top8 | 36.71 | 40.55 | 35.64 | 1.02× | 1.14× | 9/10 | 10/10 |
| report-Q11-100 | 66.15 | 153.03 | 68.39 | 0.95× | 1.88× | 3/10 | 10/10 |
| report-Q14-8 | 53.20 | 82.31 | 56.24 | 1.01× | 1.50× | 6/10 | 9/10 |
| report-Q15-8 | 54.98 | 59.68 | 56.29 | 0.99× | 1.09× | 5/10 | 8/10 |

[short46](short46.csv)

