### tag-four versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 245.03 | 82.43 | 125.35 | 1.84× | 0.63× | 11/12 | 1/12 |
| large-17-group | 752.19 | 214.55 | 375.57 | 1.98× | 0.56× | 11/12 | 2/12 |
| large-24-exact | 1376.75 | 306.78 | 664.13 | 2.25× | 0.40× | 11/12 | 0/12 |
| Q6 distinct phrases | 248.40 | 402.79 | 243.04 | 1.03× | 1.71× | 8/12 | 11/12 |
| Q13 phrase ranking | 268.90 | 408.48 | 247.91 | 1.04× | 1.66× | 9/12 | 12/12 |
| report-Q14-100 | 454.68 | 942.11 | 430.66 | 1.05× | 2.25× | 7/12 | 12/12 |
| report-Q15-100 | 417.02 | 740.81 | 399.32 | 1.09× | 1.57× | 7/12 | 10/12 |
| Q37 URL ranking | 26.88 | 55.38 | 27.83 | 1.00× | 2.05× | 6/12 | 12/12 |
| Q38 Title ranking | 14.07 | 37.43 | 14.29 | 1.01× | 2.74× | 6/12 | 12/12 |
| phrases8 | 28.63 | 35.84 | 28.70 | 0.99× | 1.26× | 5/12 | 12/12 |
| top8 | 32.81 | 41.14 | 33.77 | 0.99× | 1.24× | 3/12 | 12/12 |
| report-Q14-8 | 50.60 | 85.90 | 49.54 | 1.03× | 1.66× | 9/12 | 12/12 |
| report-Q15-8 | 55.02 | 63.56 | 53.62 | 1.00× | 1.16× | 6/12 | 10/12 |
| self-spread-group | 12.84 | 20.40 | 13.37 | 1.02× | 1.56× | 7/12 | 12/12 |
| self-many-group | 50.17 | 42.11 | 44.15 | 1.12× | 0.97× | 12/12 | 3/12 |
| self-hot-group | 14.85 | 22.78 | 14.38 | 0.97× | 1.48× | 4/12 | 12/12 |
| self-many-exact | 32.78 | 39.59 | 28.95 | 1.13× | 1.32× | 11/12 | 11/12 |
| many-dense-SNAPPY-group | 88.38 | 48.88 | 80.08 | 1.03× | 0.60× | 8/12 | 0/12 |
| exact-Title-8 | 127.49 | 170.92 | 130.16 | 1.01× | 1.39× | 6/12 | 10/12 |
| exact-URL-8 | 120.30 | 152.42 | 115.18 | 1.04× | 1.25× | 7/12 | 12/12 |
| exact-Referer-8 | 134.02 | 175.44 | 127.25 | 1.12× | 1.50× | 8/12 | 10/12 |
| short-be7-group | 3.25 | 4.60 | 2.97 | 1.01× | 1.66× | 6/12 | 12/12 |
| short-collisions-exact | 3.59 | 3.66 | 3.52 | 1.03× | 1.03× | 7/12 | 8/12 |

[tag47-a](tag47-a.csv) · [tag47-b](tag47-b.csv)

