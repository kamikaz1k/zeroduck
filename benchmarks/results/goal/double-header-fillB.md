### double-header versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-hot-exact | 9.32 | 19.97 | 9.42 | 0.97× | 2.12× | 4/10 | 10/10 |
| short-be7-exact | 2.00 | 4.06 | 2.05 | 0.98× | 1.93× | 3/10 | 10/10 |
| exact-MobilePhoneModel-8 | 1.43 | 6.02 | 1.46 | 1.01× | 4.18× | 5/10 | 10/10 |
| exact-Referer-8 | 127.69 | 181.70 | 142.02 | 0.84× | 1.42× | 3/10 | 10/10 |
| exact-URL-8 | 118.76 | 183.74 | 133.10 | 0.97× | 1.27× | 4/10 | 9/10 |
| exact-Title-8 | 171.04 | 262.67 | 178.54 | 0.84× | 1.43× | 3/10 | 8/10 |
| many-sparse-SNAPPY-group | 27.75 | 23.70 | 26.87 | 1.09× | 0.86× | 7/10 | 2/10 |
| many-dense-SNAPPY-group | 87.31 | 45.80 | 83.16 | 1.03× | 0.54× | 7/10 | 0/10 |
| self-many-exact | 34.24 | 42.42 | 35.13 | 0.96× | 1.20× | 4/10 | 9/10 |
| self-many-group | 59.87 | 52.20 | 56.97 | 1.02× | 0.94× | 5/10 | 3/10 |
| self-spread-group | 14.05 | 22.32 | 14.10 | 1.03× | 1.58× | 7/10 | 10/10 |
| report-Q15-8 | 55.75 | 60.87 | 57.14 | 0.95× | 1.07× | 4/10 | 8/10 |
| report-Q14-8 | 51.76 | 82.42 | 51.49 | 1.01× | 1.58× | 6/10 | 10/10 |
| top8 | 35.39 | 48.75 | 38.18 | 0.93× | 1.33× | 3/10 | 9/10 |
| phrases8 | 30.66 | 50.58 | 32.94 | 1.03× | 1.46× | 6/10 | 10/10 |
| Q38 Title ranking | 14.78 | 39.80 | 15.97 | 0.91× | 2.44× | 4/10 | 9/10 |
| Q37 URL ranking | 33.31 | 77.62 | 34.42 | 1.02× | 2.30× | 5/10 | 10/10 |
| report-Q15-100 | 510.61 | 789.19 | 442.22 | 1.04× | 1.70× | 5/10 | 10/10 |
| report-Q14-100 | 566.81 | 1148.26 | 686.85 | 0.89× | 1.84× | 3/10 | 9/10 |
| Q13 phrase ranking | 303.42 | 532.13 | 357.53 | 0.84× | 1.52× | 3/10 | 9/10 |
| Q6 distinct phrases | 376.27 | 550.74 | 326.58 | 1.19× | 1.74× | 6/10 | 10/10 |

[fill46-b](fill46-b.csv)

