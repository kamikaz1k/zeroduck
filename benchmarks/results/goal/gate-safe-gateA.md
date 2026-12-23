### gate-safe versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 26.69 | 57.20 | 26.15 | 1.01× | 2.16× | 8/12 | 12/12 |
| Q38 Title ranking | 12.51 | 31.98 | 12.53 | 0.99× | 2.55× | 6/12 | 12/12 |
| phrases8 | 31.63 | 38.12 | 29.04 | 1.12× | 1.33× | 12/12 | 12/12 |
| top8 | 35.63 | 39.42 | 35.69 | 1.00× | 1.10× | 6/12 | 12/12 |
| self-many-exact | 33.59 | 37.99 | 31.33 | 1.06× | 1.21× | 12/12 | 12/12 |
| self-many-group | 42.07 | 39.82 | 41.79 | 1.01× | 0.92× | 8/12 | 0/12 |
| self-dict-group | 3.91 | 6.36 | 3.80 | 1.00× | 1.55× | 6/12 | 12/12 |
| self-dict-exact | 2.03 | 4.70 | 2.09 | 0.96× | 2.27× | 4/12 | 12/12 |
| self-spread-group | 12.54 | 20.45 | 12.88 | 0.99× | 1.59× | 4/12 | 12/12 |
| self-spread-exact | 8.20 | 17.65 | 8.37 | 0.99× | 2.09× | 3/12 | 12/12 |
| self-hot-group | 13.51 | 19.11 | 13.82 | 1.00× | 1.37× | 6/12 | 12/12 |
| self-hot-exact | 8.25 | 17.51 | 8.31 | 0.99× | 2.08× | 2/12 | 12/12 |
| many-dense-NONE-group | 66.76 | 44.29 | 66.15 | 0.99× | 0.68× | 5/12 | 0/12 |
| many-sparse-SNAPPY-group | 20.53 | 17.29 | 19.18 | 1.03× | 0.89× | 8/12 | 1/12 |
| exact-URL-8 | 124.72 | 139.40 | 106.05 | 1.16× | 1.34× | 11/12 | 11/12 |
| exact-Title-8 | 127.47 | 171.57 | 118.51 | 1.07× | 1.40× | 9/12 | 10/12 |
| exact-Referer-8 | 133.43 | 155.36 | 117.26 | 1.13× | 1.24× | 8/12 | 8/12 |
| Q6 distinct phrases | 263.44 | 384.98 | 254.75 | 1.04× | 1.55× | 7/12 | 12/12 |
| Q13 phrase ranking | 294.52 | 395.99 | 291.61 | 1.01× | 1.34× | 6/12 | 11/12 |

[arena46](arena46.csv)

