### fill-slab versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-hot-exact | 9.32 | 19.97 | 10.22 | 0.93× | 2.05× | 2/10 | 10/10 |
| short-be7-exact | 2.00 | 4.06 | 2.00 | 0.95× | 2.01× | 4/10 | 10/10 |
| exact-MobilePhoneModel-8 | 1.43 | 6.02 | 1.63 | 0.88× | 3.58× | 0/10 | 10/10 |
| exact-Referer-8 | 127.69 | 181.70 | 137.41 | 0.91× | 1.34× | 4/10 | 8/10 |
| exact-URL-8 | 118.76 | 183.74 | 120.08 | 1.07× | 1.48× | 6/10 | 10/10 |
| exact-Title-8 | 171.04 | 262.67 | 169.40 | 1.04× | 1.49× | 7/10 | 8/10 |
| many-sparse-SNAPPY-group | 27.75 | 23.70 | 25.31 | 1.19× | 0.87× | 7/10 | 4/10 |
| many-dense-SNAPPY-group | 87.31 | 45.80 | 92.62 | 0.95× | 0.50× | 4/10 | 0/10 |
| self-many-exact | 34.24 | 42.42 | 35.78 | 1.02× | 1.25× | 6/10 | 8/10 |
| self-many-group | 59.87 | 52.20 | 53.22 | 1.08× | 1.01× | 8/10 | 5/10 |
| self-spread-group | 14.05 | 22.32 | 14.37 | 1.02× | 1.51× | 7/10 | 10/10 |
| report-Q15-8 | 55.75 | 60.87 | 53.59 | 1.03× | 1.13× | 6/10 | 9/10 |
| report-Q14-8 | 51.76 | 82.42 | 53.53 | 0.97× | 1.66× | 5/10 | 9/10 |
| top8 | 35.39 | 48.75 | 35.33 | 1.00× | 1.43× | 5/10 | 9/10 |
| phrases8 | 30.66 | 50.58 | 34.00 | 0.94× | 1.42× | 4/10 | 10/10 |
| Q38 Title ranking | 14.78 | 39.80 | 14.45 | 1.01× | 2.59× | 5/10 | 9/10 |
| Q37 URL ranking | 33.31 | 77.62 | 33.76 | 1.05× | 2.47× | 6/10 | 10/10 |
| report-Q15-100 | 510.61 | 789.19 | 515.59 | 0.90× | 1.64× | 4/10 | 9/10 |
| report-Q14-100 | 566.81 | 1148.26 | 644.63 | 0.90× | 1.79× | 3/10 | 9/10 |
| Q13 phrase ranking | 303.42 | 532.13 | 377.40 | 0.89× | 1.59× | 2/10 | 7/10 |
| Q6 distinct phrases | 376.27 | 550.74 | 284.87 | 1.08× | 1.70× | 6/10 | 10/10 |

[fill46-b](fill46-b.csv)

