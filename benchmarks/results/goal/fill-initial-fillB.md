### fill-initial versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-hot-exact | 9.32 | 19.97 | 9.31 | 1.00× | 2.03× | 5/10 | 10/10 |
| short-be7-exact | 2.00 | 4.06 | 2.01 | 1.00× | 2.11× | 5/10 | 10/10 |
| exact-MobilePhoneModel-8 | 1.43 | 6.02 | 1.51 | 1.01× | 4.18× | 5/10 | 10/10 |
| exact-Referer-8 | 127.69 | 181.70 | 130.34 | 0.95× | 1.47× | 4/10 | 9/10 |
| exact-URL-8 | 118.76 | 183.74 | 123.68 | 0.99× | 1.49× | 5/10 | 9/10 |
| exact-Title-8 | 171.04 | 262.67 | 147.29 | 1.08× | 1.56× | 7/10 | 9/10 |
| many-sparse-SNAPPY-group | 27.75 | 23.70 | 27.41 | 0.97× | 0.79× | 4/10 | 2/10 |
| many-dense-SNAPPY-group | 87.31 | 45.80 | 88.87 | 0.96× | 0.52× | 3/10 | 0/10 |
| self-many-exact | 34.24 | 42.42 | 34.74 | 0.96× | 1.18× | 3/10 | 9/10 |
| self-many-group | 59.87 | 52.20 | 55.61 | 1.02× | 0.96× | 8/10 | 4/10 |
| self-spread-group | 14.05 | 22.32 | 14.40 | 1.00× | 1.55× | 6/10 | 10/10 |
| report-Q15-8 | 55.75 | 60.87 | 54.22 | 1.02× | 1.13× | 6/10 | 9/10 |
| report-Q14-8 | 51.76 | 82.42 | 50.54 | 1.03× | 1.61× | 7/10 | 9/10 |
| top8 | 35.39 | 48.75 | 39.27 | 0.95× | 1.32× | 3/10 | 9/10 |
| phrases8 | 30.66 | 50.58 | 34.34 | 1.02× | 1.42× | 6/10 | 10/10 |
| Q38 Title ranking | 14.78 | 39.80 | 14.51 | 1.03× | 2.59× | 6/10 | 10/10 |
| Q37 URL ranking | 33.31 | 77.62 | 32.47 | 1.03× | 2.20× | 6/10 | 10/10 |
| report-Q15-100 | 510.61 | 789.19 | 515.78 | 1.02× | 1.54× | 5/10 | 10/10 |
| report-Q14-100 | 566.81 | 1148.26 | 512.46 | 1.10× | 2.21× | 7/10 | 10/10 |
| Q13 phrase ranking | 303.42 | 532.13 | 338.68 | 0.90× | 1.56× | 2/10 | 8/10 |
| Q6 distinct phrases | 376.27 | 550.74 | 333.96 | 1.10× | 1.71× | 7/10 | 10/10 |

[fill46-b](fill46-b.csv)

