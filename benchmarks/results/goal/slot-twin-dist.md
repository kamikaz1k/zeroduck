### slot-twin versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 307.77 | 500.57 | 286.56 | 1.07× | 1.73× | 14/20 | 20/20 |
| Q13 phrase ranking | 270.29 | 446.81 | 258.81 | 1.06× | 1.64× | 14/20 | 20/20 |
| report-Q14-100 | 530.04 | 1126.43 | 474.87 | 0.99× | 2.21× | 9/20 | 20/20 |
| report-Q15-100 | 447.50 | 663.16 | 448.82 | 1.10× | 1.55× | 14/20 | 20/20 |
| Q37 URL ranking | 28.33 | 64.16 | 30.15 | 0.93× | 2.08× | 4/20 | 20/20 |
| Q38 Title ranking | 13.51 | 36.33 | 14.75 | 0.97× | 2.64× | 9/20 | 20/20 |
| phrases8 | 29.18 | 42.53 | 34.07 | 0.87× | 1.23× | 3/20 | 15/20 |
| top8 | 35.38 | 45.80 | 37.34 | 0.93× | 1.19× | 7/20 | 17/20 |
| report-Q14-8 | 48.92 | 78.11 | 51.91 | 0.94× | 1.49× | 5/20 | 20/20 |
| report-Q15-8 | 54.12 | 62.91 | 56.20 | 0.95× | 1.06× | 5/20 | 16/20 |
| self-spread-group | 12.64 | 20.09 | 12.18 | 1.00× | 1.51× | 10/20 | 20/20 |
| self-many-group | 54.09 | 48.78 | 51.63 | 1.08× | 0.97× | 13/20 | 9/20 |
| self-many-exact | 32.02 | 40.07 | 33.82 | 1.03× | 1.23× | 11/20 | 16/20 |
| many-dense-SNAPPY-group | 91.72 | 58.59 | 104.87 | 1.04× | 0.58× | 11/20 | 2/20 |
| many-sparse-SNAPPY-group | 21.51 | 20.37 | 24.26 | 0.91× | 0.84× | 5/20 | 1/20 |
| exact-Title-8 | 121.84 | 178.69 | 124.42 | 0.99× | 1.49× | 9/20 | 19/20 |
| exact-URL-8 | 119.56 | 183.04 | 116.09 | 1.08× | 1.35× | 13/20 | 17/20 |
| exact-MobilePhoneModel-8 | 1.67 | 6.78 | 1.78 | 0.89× | 3.76× | 7/20 | 20/20 |
| short-le3-group | 3.42 | 5.97 | 3.41 | 1.00× | 1.77× | 10/20 | 20/20 |
| mix-many | 17.26 | 10.73 | 17.22 | 1.00× | 0.62× | 10/20 | 0/20 |
| composite-wide | 27.29 | 21.15 | 27.77 | 1.01× | 0.77× | 10/20 | 1/20 |
| distinct-hot | 9.57 | 19.47 | 9.55 | 1.00× | 2.00× | 10/20 | 20/20 |

[near46-a](near46-a.csv) · [near46-b](near46-b.csv)

