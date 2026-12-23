### fill-slab versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 307.30 | 504.45 | 277.64 | 1.01× | 1.76× | 10/20 | 20/20 |
| Q13 phrase ranking | 305.70 | 567.78 | 317.02 | 0.93× | 1.67× | 7/20 | 17/20 |
| report-Q14-100 | 566.81 | 1226.09 | 611.65 | 0.94× | 2.03× | 9/20 | 19/20 |
| report-Q15-100 | 490.86 | 792.91 | 512.31 | 0.92× | 1.64× | 8/20 | 18/20 |
| Q37 URL ranking | 34.01 | 70.15 | 33.76 | 0.95× | 2.09× | 8/20 | 19/20 |
| Q38 Title ranking | 14.23 | 39.41 | 14.75 | 1.01× | 2.67× | 10/20 | 19/20 |
| phrases8 | 31.06 | 44.99 | 31.62 | 0.99× | 1.42× | 9/20 | 19/20 |
| top8 | 35.92 | 48.17 | 37.11 | 1.00× | 1.36× | 10/20 | 18/20 |
| report-Q14-8 | 49.93 | 84.15 | 49.59 | 1.00× | 1.68× | 10/20 | 19/20 |
| report-Q15-8 | 55.38 | 65.12 | 53.91 | 1.00× | 1.20× | 10/20 | 18/20 |
| self-spread-group | 13.61 | 20.52 | 13.65 | 1.02× | 1.46× | 11/20 | 20/20 |
| self-many-group | 51.47 | 47.68 | 53.22 | 0.99× | 0.92× | 10/20 | 7/20 |
| self-many-exact | 35.74 | 41.23 | 31.99 | 1.05× | 1.25× | 13/20 | 18/20 |
| many-dense-SNAPPY-group | 89.09 | 49.08 | 95.21 | 0.92× | 0.51× | 7/20 | 0/20 |
| many-sparse-SNAPPY-group | 24.32 | 19.05 | 24.01 | 1.02× | 0.80× | 11/20 | 4/20 |
| exact-Title-8 | 158.05 | 244.37 | 152.02 | 1.05× | 1.53× | 13/20 | 18/20 |
| exact-URL-8 | 124.09 | 179.61 | 120.08 | 1.07× | 1.44× | 12/20 | 18/20 |
| exact-Referer-8 | 132.73 | 197.47 | 148.17 | 0.94× | 1.39× | 8/20 | 17/20 |
| exact-MobilePhoneModel-8 | 1.45 | 6.04 | 1.64 | 0.88× | 3.58× | 2/20 | 20/20 |
| short-be7-exact | 2.23 | 4.36 | 2.19 | 0.94× | 2.01× | 6/20 | 18/20 |
| self-hot-exact | 9.85 | 20.78 | 10.74 | 0.97× | 1.97× | 8/20 | 20/20 |

[fill46-a](fill46-a.csv) · [fill46-b](fill46-b.csv)

