### tag-eight versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 245.03 | 82.43 | 129.06 | 1.84× | 0.63× | 10/12 | 1/12 |
| large-17-group | 752.19 | 214.55 | 425.73 | 1.65× | 0.51× | 10/12 | 0/12 |
| large-24-exact | 1376.75 | 306.78 | 766.72 | 1.76× | 0.39× | 12/12 | 0/12 |
| Q6 distinct phrases | 248.40 | 402.79 | 252.35 | 1.06× | 1.60× | 8/12 | 11/12 |
| Q13 phrase ranking | 268.90 | 408.48 | 247.34 | 1.11× | 1.68× | 11/12 | 12/12 |
| report-Q14-100 | 454.68 | 942.11 | 448.04 | 1.00× | 2.12× | 7/12 | 12/12 |
| report-Q15-100 | 417.02 | 740.81 | 391.89 | 1.05× | 1.71× | 7/12 | 12/12 |
| Q37 URL ranking | 26.88 | 55.38 | 27.07 | 1.00× | 2.08× | 6/12 | 12/12 |
| Q38 Title ranking | 14.07 | 37.43 | 14.48 | 0.94× | 2.62× | 4/12 | 12/12 |
| phrases8 | 28.63 | 35.84 | 28.36 | 1.00× | 1.26× | 6/12 | 12/12 |
| top8 | 32.81 | 41.14 | 32.72 | 1.00× | 1.23× | 6/12 | 11/12 |
| report-Q14-8 | 50.60 | 85.90 | 51.29 | 1.00× | 1.52× | 6/12 | 9/12 |
| report-Q15-8 | 55.02 | 63.56 | 52.54 | 1.00× | 1.21× | 7/12 | 12/12 |
| self-spread-group | 12.84 | 20.40 | 12.64 | 1.00× | 1.51× | 6/12 | 12/12 |
| self-many-group | 50.17 | 42.11 | 46.89 | 1.03× | 0.90× | 8/12 | 2/12 |
| self-hot-group | 14.85 | 22.78 | 15.39 | 0.96× | 1.52× | 4/12 | 12/12 |
| self-many-exact | 32.78 | 39.59 | 29.82 | 1.11× | 1.35× | 8/12 | 11/12 |
| many-dense-SNAPPY-group | 88.38 | 48.88 | 78.97 | 1.16× | 0.66× | 9/12 | 0/12 |
| exact-Title-8 | 127.49 | 170.92 | 121.39 | 1.04× | 1.40× | 7/12 | 10/12 |
| exact-URL-8 | 120.30 | 152.42 | 110.56 | 1.11× | 1.36× | 9/12 | 11/12 |
| exact-Referer-8 | 134.02 | 175.44 | 113.84 | 1.13× | 1.44× | 11/12 | 12/12 |
| short-be7-group | 3.25 | 4.60 | 3.13 | 1.04× | 1.56× | 9/12 | 12/12 |
| short-collisions-exact | 3.59 | 3.66 | 3.62 | 1.00× | 1.03× | 6/12 | 8/12 |

[tag47-a](tag47-a.csv) · [tag47-b](tag47-b.csv)

