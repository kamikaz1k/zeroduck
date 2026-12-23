### fill-slab versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 278.45 | 447.72 | 273.47 | 0.98× | 1.76× | 4/10 | 10/10 |
| Q13 phrase ranking | 306.14 | 587.08 | 301.38 | 0.99× | 2.05× | 5/10 | 10/10 |
| report-Q14-100 | 572.81 | 1239.54 | 555.71 | 1.12× | 2.36× | 6/10 | 10/10 |
| report-Q15-100 | 466.46 | 813.17 | 512.31 | 0.94× | 1.64× | 4/10 | 9/10 |
| Q37 URL ranking | 37.36 | 65.52 | 34.28 | 0.91× | 1.97× | 2/10 | 9/10 |
| Q38 Title ranking | 13.54 | 37.61 | 15.18 | 1.01× | 2.73× | 5/10 | 10/10 |
| phrases8 | 33.24 | 41.74 | 30.34 | 1.00× | 1.41× | 5/10 | 9/10 |
| top8 | 38.83 | 47.65 | 39.10 | 1.02× | 1.24× | 5/10 | 9/10 |
| report-Q14-8 | 49.38 | 90.86 | 49.45 | 1.00× | 1.83× | 5/10 | 10/10 |
| report-Q15-8 | 54.45 | 66.93 | 54.92 | 0.98× | 1.24× | 4/10 | 9/10 |
| self-spread-group | 13.31 | 19.73 | 13.44 | 0.98× | 1.46× | 4/10 | 10/10 |
| self-many-group | 50.28 | 44.70 | 52.96 | 0.96× | 0.86× | 2/10 | 2/10 |
| self-many-exact | 38.13 | 40.98 | 31.83 | 1.12× | 1.26× | 7/10 | 10/10 |
| many-dense-SNAPPY-group | 89.55 | 54.54 | 111.43 | 0.90× | 0.55× | 3/10 | 0/10 |
| many-sparse-SNAPPY-group | 23.44 | 18.32 | 23.98 | 0.98× | 0.78× | 4/10 | 0/10 |
| exact-Title-8 | 148.66 | 222.11 | 141.42 | 1.06× | 1.53× | 6/10 | 10/10 |
| exact-URL-8 | 129.99 | 178.05 | 120.23 | 1.08× | 1.42× | 6/10 | 8/10 |
| exact-Referer-8 | 138.87 | 205.51 | 152.20 | 0.96× | 1.48× | 4/10 | 9/10 |
| exact-MobilePhoneModel-8 | 1.47 | 6.08 | 1.66 | 0.90× | 3.54× | 2/10 | 10/10 |
| short-be7-exact | 2.53 | 4.78 | 2.48 | 0.93× | 1.96× | 2/10 | 8/10 |
| self-hot-exact | 11.72 | 26.73 | 13.72 | 1.05× | 1.96× | 6/10 | 10/10 |

[fill46-a](fill46-a.csv)

