### gate-alias versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 26.69 | 57.20 | 27.34 | 0.97× | 2.07× | 3/12 | 12/12 |
| Q38 Title ranking | 12.51 | 31.98 | 12.75 | 0.98× | 2.58× | 5/12 | 12/12 |
| phrases8 | 31.63 | 38.12 | 28.82 | 1.08× | 1.31× | 11/12 | 12/12 |
| top8 | 35.63 | 39.42 | 32.91 | 1.09× | 1.19× | 10/12 | 12/12 |
| self-many-exact | 33.59 | 37.99 | 32.98 | 1.03× | 1.21× | 7/12 | 8/12 |
| self-many-group | 42.07 | 39.82 | 40.10 | 1.05× | 0.97× | 12/12 | 4/12 |
| self-dict-group | 3.91 | 6.36 | 3.81 | 1.03× | 1.63× | 9/12 | 12/12 |
| self-dict-exact | 2.03 | 4.70 | 2.09 | 0.97× | 2.23× | 3/12 | 12/12 |
| self-spread-group | 12.54 | 20.45 | 13.01 | 0.99× | 1.58× | 3/12 | 12/12 |
| self-spread-exact | 8.20 | 17.65 | 8.32 | 0.98× | 2.06× | 2/12 | 12/12 |
| self-hot-group | 13.51 | 19.11 | 13.91 | 1.00× | 1.42× | 6/12 | 12/12 |
| self-hot-exact | 8.25 | 17.51 | 8.32 | 0.99× | 2.08× | 4/12 | 12/12 |
| many-dense-NONE-group | 66.76 | 44.29 | 67.87 | 0.94× | 0.62× | 3/12 | 0/12 |
| many-sparse-SNAPPY-group | 20.53 | 17.29 | 19.81 | 1.02× | 0.87× | 7/12 | 1/12 |
| exact-URL-8 | 124.72 | 139.40 | 116.37 | 1.10× | 1.22× | 8/12 | 11/12 |
| exact-Title-8 | 127.47 | 171.57 | 125.98 | 1.10× | 1.35× | 8/12 | 10/12 |
| exact-Referer-8 | 133.43 | 155.36 | 122.82 | 1.12× | 1.25× | 8/12 | 10/12 |
| Q6 distinct phrases | 263.44 | 384.98 | 243.24 | 1.10× | 1.62× | 10/12 | 12/12 |
| Q13 phrase ranking | 294.52 | 395.99 | 266.37 | 1.07× | 1.46× | 8/12 | 12/12 |

[arena46](arena46.csv)

