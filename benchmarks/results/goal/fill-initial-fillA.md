### fill-initial versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 278.45 | 447.72 | 293.43 | 0.87× | 1.74× | 3/10 | 10/10 |
| Q13 phrase ranking | 306.14 | 587.08 | 305.81 | 1.03× | 1.65× | 5/10 | 9/10 |
| report-Q14-100 | 572.81 | 1239.54 | 540.11 | 1.00× | 2.16× | 6/10 | 10/10 |
| report-Q15-100 | 466.46 | 813.17 | 519.14 | 0.94× | 1.52× | 4/10 | 10/10 |
| Q37 URL ranking | 37.36 | 65.52 | 36.00 | 0.98× | 2.16× | 4/10 | 9/10 |
| Q38 Title ranking | 13.54 | 37.61 | 14.49 | 0.96× | 2.68× | 3/10 | 10/10 |
| phrases8 | 33.24 | 41.74 | 35.59 | 0.98× | 1.26× | 5/10 | 7/10 |
| top8 | 38.83 | 47.65 | 34.55 | 1.04× | 1.32× | 7/10 | 10/10 |
| report-Q14-8 | 49.38 | 90.86 | 51.28 | 0.96× | 1.68× | 3/10 | 9/10 |
| report-Q15-8 | 54.45 | 66.93 | 53.80 | 0.99× | 1.21× | 5/10 | 7/10 |
| self-spread-group | 13.31 | 19.73 | 13.46 | 0.99× | 1.46× | 5/10 | 10/10 |
| self-many-group | 50.28 | 44.70 | 52.51 | 0.93× | 0.85× | 2/10 | 0/10 |
| self-many-exact | 38.13 | 40.98 | 34.12 | 0.98× | 1.24× | 4/10 | 8/10 |
| many-dense-SNAPPY-group | 89.55 | 54.54 | 96.14 | 0.98× | 0.56× | 4/10 | 0/10 |
| many-sparse-SNAPPY-group | 23.44 | 18.32 | 23.10 | 0.99× | 0.81× | 5/10 | 0/10 |
| exact-Title-8 | 148.66 | 222.11 | 140.72 | 0.99× | 1.45× | 5/10 | 8/10 |
| exact-URL-8 | 129.99 | 178.05 | 128.35 | 1.12× | 1.34× | 7/10 | 10/10 |
| exact-Referer-8 | 138.87 | 205.51 | 138.84 | 1.03× | 1.61× | 6/10 | 10/10 |
| exact-MobilePhoneModel-8 | 1.47 | 6.08 | 1.57 | 0.95× | 3.91× | 3/10 | 10/10 |
| short-be7-exact | 2.53 | 4.78 | 2.44 | 1.06× | 2.05× | 7/10 | 10/10 |
| self-hot-exact | 11.72 | 26.73 | 10.88 | 1.04× | 2.11× | 7/10 | 9/10 |

[fill46-a](fill46-a.csv)

