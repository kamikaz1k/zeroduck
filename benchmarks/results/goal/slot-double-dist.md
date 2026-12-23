### slot-double versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 307.77 | 500.57 | 280.68 | 1.15× | 1.94× | 13/20 | 19/20 |
| Q13 phrase ranking | 270.29 | 446.81 | 259.42 | 1.05× | 1.62× | 15/20 | 20/20 |
| report-Q14-100 | 530.04 | 1126.43 | 464.51 | 1.13× | 2.20× | 13/20 | 20/20 |
| report-Q15-100 | 447.50 | 663.16 | 428.95 | 1.06× | 1.61× | 14/20 | 19/20 |
| Q37 URL ranking | 28.33 | 64.16 | 29.70 | 0.97× | 2.13× | 8/20 | 19/20 |
| Q38 Title ranking | 13.51 | 36.33 | 13.82 | 0.99× | 2.69× | 10/20 | 20/20 |
| phrases8 | 29.18 | 42.53 | 30.88 | 0.95× | 1.35× | 7/20 | 17/20 |
| top8 | 35.38 | 45.80 | 33.27 | 1.04× | 1.30× | 11/20 | 19/20 |
| report-Q14-8 | 48.92 | 78.11 | 49.42 | 1.00× | 1.56× | 8/20 | 19/20 |
| report-Q15-8 | 54.12 | 62.91 | 54.42 | 1.00× | 1.11× | 10/20 | 17/20 |
| self-spread-group | 12.64 | 20.09 | 12.33 | 1.00× | 1.54× | 9/20 | 20/20 |
| self-many-group | 54.09 | 48.78 | 51.36 | 0.99× | 0.91× | 8/20 | 6/20 |
| self-many-exact | 32.02 | 40.07 | 35.25 | 0.93× | 1.14× | 6/20 | 16/20 |
| many-dense-SNAPPY-group | 91.72 | 58.59 | 100.19 | 0.99× | 0.57× | 9/20 | 2/20 |
| many-sparse-SNAPPY-group | 21.51 | 20.37 | 21.59 | 1.01× | 0.92× | 10/20 | 5/20 |
| exact-Title-8 | 121.84 | 178.69 | 120.40 | 1.03× | 1.48× | 12/20 | 19/20 |
| exact-URL-8 | 119.56 | 183.04 | 123.07 | 1.02× | 1.32× | 13/20 | 17/20 |
| exact-MobilePhoneModel-8 | 1.67 | 6.78 | 1.61 | 0.99× | 4.30× | 10/20 | 20/20 |
| short-le3-group | 3.42 | 5.97 | 3.58 | 0.92× | 1.69× | 6/20 | 19/20 |
| mix-many | 17.26 | 10.73 | 16.96 | 1.01× | 0.62× | 13/20 | 0/20 |
| composite-wide | 27.29 | 21.15 | 28.72 | 0.99× | 0.74× | 10/20 | 0/20 |
| distinct-hot | 9.57 | 19.47 | 9.48 | 0.99× | 1.99× | 8/20 | 20/20 |

[near46-a](near46-a.csv) · [near46-b](near46-b.csv)

