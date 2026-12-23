### slot-double versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 282.70 | 492.13 | 264.96 | 1.12× | 1.89× | 6/10 | 10/10 |
| Q13 phrase ranking | 264.95 | 424.43 | 248.66 | 1.04× | 1.61× | 7/10 | 10/10 |
| report-Q14-100 | 537.36 | 1148.80 | 462.53 | 1.10× | 2.31× | 6/10 | 10/10 |
| report-Q15-100 | 457.54 | 701.68 | 523.08 | 1.01× | 1.39× | 5/10 | 10/10 |
| Q37 URL ranking | 28.40 | 65.45 | 30.38 | 0.98× | 2.04× | 5/10 | 10/10 |
| Q38 Title ranking | 22.78 | 66.64 | 23.23 | 0.99× | 2.72× | 5/10 | 10/10 |
| phrases8 | 30.64 | 49.10 | 33.61 | 0.91× | 1.35× | 2/10 | 8/10 |
| top8 | 38.66 | 48.90 | 39.20 | 1.05× | 1.24× | 6/10 | 9/10 |
| report-Q14-8 | 49.41 | 78.11 | 49.36 | 0.99× | 1.56× | 4/10 | 10/10 |
| report-Q15-8 | 54.12 | 58.68 | 52.70 | 1.04× | 1.11× | 6/10 | 8/10 |
| self-spread-group | 12.68 | 20.32 | 12.98 | 0.99× | 1.58× | 4/10 | 10/10 |
| self-many-group | 58.28 | 46.94 | 51.44 | 0.97× | 0.90× | 4/10 | 2/10 |
| self-many-exact | 31.92 | 39.62 | 35.25 | 0.88× | 1.07× | 2/10 | 8/10 |
| many-dense-SNAPPY-group | 80.41 | 46.28 | 87.20 | 0.99× | 0.55× | 4/10 | 0/10 |
| many-sparse-SNAPPY-group | 25.49 | 21.93 | 23.22 | 1.03× | 0.95× | 6/10 | 2/10 |
| exact-Title-8 | 119.10 | 178.69 | 129.74 | 0.94× | 1.46× | 4/10 | 9/10 |
| exact-URL-8 | 116.11 | 150.33 | 117.52 | 0.98× | 1.23× | 5/10 | 8/10 |
| exact-MobilePhoneModel-8 | 1.70 | 6.78 | 1.52 | 1.04× | 4.49× | 6/10 | 10/10 |
| short-le3-group | 3.36 | 5.97 | 3.64 | 0.96× | 1.92× | 3/10 | 10/10 |
| mix-many | 17.69 | 10.73 | 17.05 | 1.01× | 0.63× | 6/10 | 0/10 |
| composite-wide | 29.06 | 23.40 | 31.45 | 1.04× | 0.77× | 7/10 | 0/10 |
| distinct-hot | 9.13 | 17.66 | 9.24 | 1.00× | 1.99× | 4/10 | 10/10 |

[near46-a](near46-a.csv)

