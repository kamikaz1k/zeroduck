### gate-alias versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q13 phrase ranking | 310.23 | 403.35 | 271.57 | 1.08× | 1.42× | 8/12 | 12/12 |
| Q6 distinct phrases | 268.43 | 358.77 | 250.72 | 1.05× | 1.48× | 7/12 | 11/12 |
| exact-Referer-8 | 128.25 | 140.16 | 112.63 | 1.13× | 1.25× | 10/12 | 11/12 |
| exact-Title-8 | 127.64 | 169.63 | 115.76 | 1.10× | 1.42× | 9/12 | 12/12 |
| exact-URL-8 | 137.39 | 149.77 | 115.41 | 1.17× | 1.36× | 11/12 | 12/12 |
| many-sparse-SNAPPY-group | 19.71 | 17.56 | 19.82 | 1.02× | 0.86× | 8/12 | 1/12 |
| many-dense-NONE-group | 74.32 | 45.53 | 71.28 | 1.00× | 0.67× | 5/12 | 0/12 |
| self-hot-exact | 10.59 | 23.54 | 10.49 | 0.97× | 2.18× | 3/12 | 12/12 |
| self-hot-group | 16.16 | 25.87 | 16.43 | 1.01× | 1.61× | 6/12 | 12/12 |
| self-spread-exact | 9.35 | 18.90 | 9.05 | 0.99× | 2.03× | 3/12 | 12/12 |
| self-spread-group | 13.85 | 19.04 | 12.75 | 1.03× | 1.48× | 9/12 | 12/12 |
| self-dict-exact | 2.02 | 4.54 | 2.08 | 0.97× | 2.19× | 2/12 | 12/12 |
| self-dict-group | 3.67 | 5.48 | 3.70 | 0.99× | 1.44× | 5/12 | 12/12 |
| self-many-group | 43.36 | 42.28 | 46.31 | 1.04× | 0.98× | 8/12 | 5/12 |
| self-many-exact | 31.36 | 36.49 | 29.82 | 1.06× | 1.17× | 11/12 | 12/12 |
| top8 | 37.38 | 43.52 | 33.34 | 1.09× | 1.27× | 12/12 | 12/12 |
| phrases8 | 30.78 | 37.13 | 28.32 | 1.09× | 1.30× | 11/12 | 12/12 |
| Q38 Title ranking | 12.56 | 33.47 | 12.61 | 1.00× | 2.65× | 5/12 | 12/12 |
| Q37 URL ranking | 26.02 | 52.44 | 26.05 | 1.01× | 2.02× | 7/12 | 12/12 |

[arena46b](arena46b.csv)

