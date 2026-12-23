### tag-sixteen versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 245.03 | 82.43 | 123.65 | 1.91× | 0.64× | 11/12 | 2/12 |
| large-17-group | 752.19 | 214.55 | 507.29 | 1.53× | 0.44× | 12/12 | 0/12 |
| large-24-exact | 1376.75 | 306.78 | 886.95 | 1.51× | 0.33× | 12/12 | 0/12 |
| Q6 distinct phrases | 248.40 | 402.79 | 267.14 | 0.95× | 1.49× | 3/12 | 10/12 |
| Q13 phrase ranking | 268.90 | 408.48 | 251.53 | 1.08× | 1.65× | 9/12 | 12/12 |
| report-Q14-100 | 454.68 | 942.11 | 437.95 | 1.00× | 2.28× | 6/12 | 12/12 |
| report-Q15-100 | 417.02 | 740.81 | 477.11 | 0.93× | 1.42× | 4/12 | 12/12 |
| Q37 URL ranking | 26.88 | 55.38 | 26.82 | 1.01× | 2.08× | 7/12 | 12/12 |
| Q38 Title ranking | 14.07 | 37.43 | 13.69 | 0.96× | 2.73× | 4/12 | 12/12 |
| phrases8 | 28.63 | 35.84 | 28.24 | 1.01× | 1.27× | 8/12 | 12/12 |
| top8 | 32.81 | 41.14 | 34.12 | 1.00× | 1.23× | 5/12 | 11/12 |
| report-Q14-8 | 50.60 | 85.90 | 50.83 | 1.02× | 1.65× | 6/12 | 12/12 |
| report-Q15-8 | 55.02 | 63.56 | 53.73 | 1.03× | 1.13× | 7/12 | 11/12 |
| self-spread-group | 12.84 | 20.40 | 12.99 | 1.00× | 1.53× | 6/12 | 12/12 |
| self-many-group | 50.17 | 42.11 | 44.79 | 1.08× | 0.95× | 10/12 | 3/12 |
| self-hot-group | 14.85 | 22.78 | 14.56 | 1.00× | 1.61× | 6/12 | 12/12 |
| self-many-exact | 32.78 | 39.59 | 30.70 | 1.07× | 1.30× | 8/12 | 11/12 |
| many-dense-SNAPPY-group | 88.38 | 48.88 | 75.50 | 1.13× | 0.66× | 8/12 | 0/12 |
| exact-Title-8 | 127.49 | 170.92 | 131.42 | 1.02× | 1.37× | 7/12 | 11/12 |
| exact-URL-8 | 120.30 | 152.42 | 108.70 | 1.11× | 1.41× | 9/12 | 11/12 |
| exact-Referer-8 | 134.02 | 175.44 | 113.11 | 1.13× | 1.49× | 11/12 | 11/12 |
| short-be7-group | 3.25 | 4.60 | 2.80 | 1.06× | 1.64× | 8/12 | 12/12 |
| short-collisions-exact | 3.59 | 3.66 | 3.68 | 0.99× | 1.01× | 6/12 | 8/12 |

[tag47-a](tag47-a.csv) · [tag47-b](tag47-b.csv)

