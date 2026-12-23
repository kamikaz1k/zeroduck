### rank-early versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 257.59 | 355.28 | 256.55 | 1.02× | 1.39× | 7/10 | 10/10 |
| Q13 phrase ranking | 297.36 | 381.31 | 280.91 | 1.01× | 1.32× | 6/10 | 8/10 |
| report-Q14-100 | 434.84 | 782.94 | 456.25 | 0.97× | 1.79× | 3/10 | 9/10 |
| report-Q15-100 | 454.04 | 564.23 | 446.58 | 1.06× | 1.27× | 7/10 | 8/10 |
| composite-one | 20.01 | 17.57 | 20.04 | 1.01× | 0.87× | 6/10 | 0/10 |
| composite-wide | 31.58 | 18.88 | 32.42 | 0.96× | 0.59× | 4/10 | 0/10 |
| composite-sparse | 6.46 | 6.46 | 5.81 | 1.07× | 1.05× | 6/10 | 7/10 |
| composite-hot | 6.54 | 7.51 | 6.28 | 1.03× | 1.19× | 6/10 | 10/10 |
| distinct-one | 24.47 | 28.17 | 23.04 | 1.07× | 1.21× | 9/10 | 10/10 |
| distinct-hot | 9.52 | 19.61 | 9.44 | 1.04× | 2.09× | 7/10 | 10/10 |
| self-dict-exact | 2.34 | 5.18 | 2.23 | 1.04× | 2.36× | 6/10 | 10/10 |
| self-dict-group | 3.96 | 5.90 | 4.03 | 0.97× | 1.52× | 3/10 | 10/10 |
| self-hot-group | 13.16 | 19.99 | 13.36 | 0.97× | 1.48× | 1/10 | 9/10 |
| self-many-exact | 30.97 | 36.70 | 30.98 | 0.99× | 1.15× | 4/10 | 9/10 |
| self-many-group | 42.04 | 40.36 | 44.88 | 0.97× | 0.89× | 4/10 | 1/10 |
| self-spread-group | 12.64 | 18.72 | 12.64 | 0.99× | 1.44× | 3/10 | 10/10 |
| exact-URL-8 | 125.45 | 148.93 | 120.47 | 1.00× | 1.14× | 5/10 | 7/10 |
| exact-Title-8 | 141.64 | 198.47 | 142.63 | 1.01× | 1.37× | 6/10 | 8/10 |
| exact-Referer-8 | 139.85 | 156.90 | 134.82 | 1.08× | 1.15× | 6/10 | 7/10 |
| phrases8 | 33.52 | 45.40 | 33.57 | 1.01× | 1.35× | 5/10 | 8/10 |
| top8 | 36.65 | 43.96 | 37.11 | 1.00× | 1.16× | 5/10 | 9/10 |
| report-Q11-100 | 64.90 | 121.98 | 65.30 | 0.99× | 1.78× | 4/10 | 10/10 |
| report-Q14-8 | 51.67 | 76.93 | 49.98 | 1.02× | 1.55× | 7/10 | 9/10 |
| report-Q15-8 | 56.04 | 60.97 | 54.69 | 1.03× | 1.11× | 8/10 | 10/10 |

[records46](records46.csv)

