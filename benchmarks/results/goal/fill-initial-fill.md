### fill-initial versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 307.30 | 504.45 | 294.41 | 1.00× | 1.72× | 10/20 | 20/20 |
| Q13 phrase ranking | 305.70 | 567.78 | 322.64 | 0.94× | 1.61× | 7/20 | 17/20 |
| report-Q14-100 | 566.81 | 1226.09 | 517.21 | 1.03× | 2.18× | 13/20 | 20/20 |
| report-Q15-100 | 490.86 | 792.91 | 517.40 | 0.95× | 1.52× | 9/20 | 20/20 |
| Q37 URL ranking | 34.01 | 70.15 | 33.54 | 1.00× | 2.18× | 10/20 | 19/20 |
| Q38 Title ranking | 14.23 | 39.41 | 14.51 | 0.99× | 2.62× | 9/20 | 20/20 |
| phrases8 | 31.06 | 44.99 | 35.15 | 1.00× | 1.35× | 11/20 | 17/20 |
| top8 | 35.92 | 48.17 | 36.02 | 1.01× | 1.32× | 10/20 | 19/20 |
| report-Q14-8 | 49.93 | 84.15 | 50.54 | 1.00× | 1.64× | 10/20 | 18/20 |
| report-Q15-8 | 55.38 | 65.12 | 54.22 | 1.02× | 1.17× | 11/20 | 16/20 |
| self-spread-group | 13.61 | 20.52 | 13.70 | 1.00× | 1.50× | 11/20 | 20/20 |
| self-many-group | 51.47 | 47.68 | 53.82 | 0.99× | 0.88× | 10/20 | 4/20 |
| self-many-exact | 35.74 | 41.23 | 34.74 | 0.97× | 1.22× | 7/20 | 17/20 |
| many-dense-SNAPPY-group | 89.09 | 49.08 | 91.85 | 0.97× | 0.54× | 7/20 | 0/20 |
| many-sparse-SNAPPY-group | 24.32 | 19.05 | 24.52 | 0.98× | 0.81× | 9/20 | 2/20 |
| exact-Title-8 | 158.05 | 244.37 | 144.66 | 1.04× | 1.52× | 12/20 | 17/20 |
| exact-URL-8 | 124.09 | 179.61 | 126.67 | 1.06× | 1.44× | 12/20 | 19/20 |
| exact-Referer-8 | 132.73 | 197.47 | 135.78 | 0.99× | 1.52× | 10/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.45 | 6.04 | 1.56 | 0.97× | 3.96× | 8/20 | 20/20 |
| short-be7-exact | 2.23 | 4.36 | 2.15 | 1.02× | 2.11× | 12/20 | 20/20 |
| self-hot-exact | 9.85 | 20.78 | 9.56 | 1.01× | 2.03× | 12/20 | 19/20 |

[fill46-a](fill46-a.csv) · [fill46-b](fill46-b.csv)

