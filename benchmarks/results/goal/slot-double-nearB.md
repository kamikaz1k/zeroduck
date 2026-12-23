### slot-double versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-hot | 11.17 | 21.23 | 10.90 | 0.92× | 1.94× | 4/10 | 10/10 |
| composite-wide | 26.45 | 20.63 | 27.09 | 0.94× | 0.73× | 3/10 | 0/10 |
| mix-many | 16.96 | 11.40 | 16.60 | 1.01× | 0.62× | 7/10 | 0/10 |
| short-le3-group | 3.45 | 5.98 | 3.53 | 0.89× | 1.55× | 3/10 | 9/10 |
| exact-MobilePhoneModel-8 | 1.67 | 6.82 | 1.69 | 0.95× | 4.23× | 4/10 | 10/10 |
| exact-URL-8 | 169.22 | 199.11 | 127.00 | 1.15× | 1.58× | 8/10 | 9/10 |
| exact-Title-8 | 126.39 | 172.33 | 116.40 | 1.06× | 1.52× | 8/10 | 10/10 |
| many-sparse-SNAPPY-group | 20.88 | 20.18 | 20.88 | 0.96× | 0.90× | 4/10 | 3/10 |
| many-dense-SNAPPY-group | 149.09 | 81.18 | 141.96 | 0.97× | 0.57× | 5/10 | 2/10 |
| self-many-exact | 35.89 | 44.34 | 35.25 | 0.96× | 1.17× | 4/10 | 8/10 |
| self-many-group | 52.36 | 49.90 | 51.36 | 0.99× | 0.92× | 4/10 | 4/10 |
| self-spread-group | 12.60 | 20.07 | 11.94 | 1.03× | 1.52× | 5/10 | 10/10 |
| report-Q15-8 | 53.94 | 63.39 | 56.04 | 0.99× | 1.10× | 4/10 | 9/10 |
| report-Q14-8 | 48.05 | 80.77 | 49.60 | 1.00× | 1.59× | 4/10 | 9/10 |
| top8 | 33.28 | 42.62 | 32.47 | 1.03× | 1.32× | 5/10 | 10/10 |
| phrases8 | 28.98 | 40.10 | 29.36 | 0.99× | 1.35× | 5/10 | 9/10 |
| Q38 Title ranking | 13.06 | 34.56 | 13.18 | 0.99× | 2.64× | 5/10 | 10/10 |
| Q37 URL ranking | 27.60 | 62.92 | 29.70 | 0.97× | 2.20× | 3/10 | 9/10 |
| report-Q15-100 | 447.50 | 652.92 | 386.05 | 1.14× | 1.74× | 9/10 | 9/10 |
| report-Q14-100 | 530.04 | 1069.20 | 467.69 | 1.13× | 2.06× | 7/10 | 10/10 |
| Q13 phrase ranking | 282.80 | 490.84 | 262.05 | 1.10× | 1.62× | 8/10 | 10/10 |
| Q6 distinct phrases | 375.78 | 618.25 | 285.88 | 1.18× | 2.16× | 7/10 | 9/10 |

[near46-b](near46-b.csv)

