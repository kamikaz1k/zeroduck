### double-header versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 307.30 | 504.45 | 292.95 | 1.07× | 1.65× | 12/20 | 20/20 |
| Q13 phrase ranking | 305.70 | 567.78 | 337.82 | 0.87× | 1.64× | 7/20 | 17/20 |
| report-Q14-100 | 566.81 | 1226.09 | 561.40 | 0.96× | 2.15× | 9/20 | 19/20 |
| report-Q15-100 | 490.86 | 792.91 | 549.88 | 0.94× | 1.70× | 9/20 | 18/20 |
| Q37 URL ranking | 34.01 | 70.15 | 34.42 | 1.00× | 2.26× | 10/20 | 20/20 |
| Q38 Title ranking | 14.23 | 39.41 | 14.99 | 0.96× | 2.53× | 7/20 | 19/20 |
| phrases8 | 31.06 | 44.99 | 30.98 | 1.06× | 1.45× | 14/20 | 20/20 |
| top8 | 35.92 | 48.17 | 38.54 | 0.97× | 1.28× | 8/20 | 18/20 |
| report-Q14-8 | 49.93 | 84.15 | 50.87 | 0.99× | 1.65× | 10/20 | 20/20 |
| report-Q15-8 | 55.38 | 65.12 | 55.61 | 0.96× | 1.10× | 9/20 | 16/20 |
| self-spread-group | 13.61 | 20.52 | 13.44 | 1.02× | 1.50× | 14/20 | 20/20 |
| self-many-group | 51.47 | 47.68 | 53.99 | 0.98× | 0.89× | 7/20 | 4/20 |
| self-many-exact | 35.74 | 41.23 | 35.62 | 0.98× | 1.19× | 9/20 | 17/20 |
| many-dense-SNAPPY-group | 89.09 | 49.08 | 87.48 | 1.02× | 0.54× | 12/20 | 1/20 |
| many-sparse-SNAPPY-group | 24.32 | 19.05 | 23.93 | 1.06× | 0.84× | 13/20 | 2/20 |
| exact-Title-8 | 158.05 | 244.37 | 183.25 | 0.79× | 1.20× | 5/20 | 13/20 |
| exact-URL-8 | 124.09 | 179.61 | 126.59 | 1.04× | 1.44× | 12/20 | 17/20 |
| exact-Referer-8 | 132.73 | 197.47 | 135.09 | 0.93× | 1.45× | 8/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.45 | 6.04 | 1.44 | 1.04× | 4.18× | 12/20 | 20/20 |
| short-be7-exact | 2.23 | 4.36 | 2.24 | 0.98× | 2.05× | 8/20 | 19/20 |
| self-hot-exact | 9.85 | 20.78 | 11.06 | 0.96× | 2.05× | 8/20 | 19/20 |

[fill46-a](fill46-a.csv) · [fill46-b](fill46-b.csv)

