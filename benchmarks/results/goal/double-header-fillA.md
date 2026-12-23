### double-header versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 278.45 | 447.72 | 257.88 | 1.06× | 1.65× | 6/10 | 10/10 |
| Q13 phrase ranking | 306.14 | 587.08 | 287.73 | 0.96× | 1.89× | 4/10 | 8/10 |
| report-Q14-100 | 572.81 | 1239.54 | 505.45 | 1.18× | 2.44× | 6/10 | 10/10 |
| report-Q15-100 | 466.46 | 813.17 | 587.36 | 0.93× | 1.59× | 4/10 | 8/10 |
| Q37 URL ranking | 37.36 | 65.52 | 33.36 | 1.00× | 2.13× | 5/10 | 10/10 |
| Q38 Title ranking | 13.54 | 37.61 | 14.00 | 0.96× | 2.57× | 3/10 | 10/10 |
| phrases8 | 33.24 | 41.74 | 29.59 | 1.12× | 1.44× | 8/10 | 10/10 |
| top8 | 38.83 | 47.65 | 38.54 | 1.02× | 1.20× | 5/10 | 9/10 |
| report-Q14-8 | 49.38 | 90.86 | 50.66 | 0.97× | 1.74× | 4/10 | 10/10 |
| report-Q15-8 | 54.45 | 66.93 | 55.26 | 1.00× | 1.15× | 5/10 | 8/10 |
| self-spread-group | 13.31 | 19.73 | 13.29 | 1.01× | 1.46× | 7/10 | 10/10 |
| self-many-group | 50.28 | 44.70 | 51.38 | 0.96× | 0.85× | 2/10 | 1/10 |
| self-many-exact | 38.13 | 40.98 | 36.06 | 0.99× | 1.19× | 5/10 | 8/10 |
| many-dense-SNAPPY-group | 89.55 | 54.54 | 90.06 | 0.99× | 0.59× | 5/10 | 1/10 |
| many-sparse-SNAPPY-group | 23.44 | 18.32 | 22.93 | 1.02× | 0.81× | 6/10 | 0/10 |
| exact-Title-8 | 148.66 | 222.11 | 200.16 | 0.71× | 1.00× | 2/10 | 5/10 |
| exact-URL-8 | 129.99 | 178.05 | 118.66 | 1.06× | 1.47× | 8/10 | 8/10 |
| exact-Referer-8 | 138.87 | 205.51 | 133.16 | 1.00× | 1.47× | 5/10 | 9/10 |
| exact-MobilePhoneModel-8 | 1.47 | 6.08 | 1.43 | 1.04× | 4.16× | 7/10 | 10/10 |
| short-be7-exact | 2.53 | 4.78 | 2.54 | 1.01× | 2.15× | 5/10 | 9/10 |
| self-hot-exact | 11.72 | 26.73 | 13.92 | 0.93× | 1.82× | 4/10 | 9/10 |

[fill46-a](fill46-a.csv)

