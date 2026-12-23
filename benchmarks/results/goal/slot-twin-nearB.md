### slot-twin versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-hot | 11.17 | 21.23 | 9.72 | 1.06× | 2.14× | 8/10 | 10/10 |
| composite-wide | 26.45 | 20.63 | 29.26 | 0.89× | 0.74× | 3/10 | 0/10 |
| mix-many | 16.96 | 11.40 | 17.56 | 0.97× | 0.63× | 3/10 | 0/10 |
| short-le3-group | 3.45 | 5.98 | 3.35 | 0.99× | 1.72× | 4/10 | 10/10 |
| exact-MobilePhoneModel-8 | 1.67 | 6.82 | 1.90 | 0.93× | 3.73× | 4/10 | 10/10 |
| exact-URL-8 | 169.22 | 199.11 | 144.08 | 1.00× | 1.35× | 5/10 | 8/10 |
| exact-Title-8 | 126.39 | 172.33 | 130.91 | 1.01× | 1.39× | 6/10 | 9/10 |
| many-sparse-SNAPPY-group | 20.88 | 20.18 | 24.26 | 0.90× | 0.83× | 2/10 | 0/10 |
| many-dense-SNAPPY-group | 149.09 | 81.18 | 132.97 | 1.28× | 0.57× | 6/10 | 2/10 |
| self-many-exact | 35.89 | 44.34 | 36.94 | 1.01× | 1.21× | 5/10 | 8/10 |
| self-many-group | 52.36 | 49.90 | 51.63 | 1.03× | 0.98× | 5/10 | 5/10 |
| self-spread-group | 12.60 | 20.07 | 12.08 | 1.01× | 1.53× | 6/10 | 10/10 |
| report-Q15-8 | 53.94 | 63.39 | 58.08 | 0.88× | 1.07× | 2/10 | 7/10 |
| report-Q14-8 | 48.05 | 80.77 | 52.04 | 0.93× | 1.47× | 2/10 | 10/10 |
| top8 | 33.28 | 42.62 | 35.24 | 0.93× | 1.21× | 3/10 | 10/10 |
| phrases8 | 28.98 | 40.10 | 31.24 | 0.92× | 1.23× | 2/10 | 8/10 |
| Q38 Title ranking | 13.06 | 34.56 | 13.26 | 0.97× | 2.65× | 4/10 | 10/10 |
| Q37 URL ranking | 27.60 | 62.92 | 29.59 | 0.93× | 2.09× | 1/10 | 10/10 |
| report-Q15-100 | 447.50 | 652.92 | 434.87 | 1.08× | 1.61× | 7/10 | 10/10 |
| report-Q14-100 | 530.04 | 1069.20 | 472.69 | 0.99× | 2.33× | 4/10 | 10/10 |
| Q13 phrase ranking | 282.80 | 490.84 | 258.81 | 1.09× | 1.85× | 8/10 | 10/10 |
| Q6 distinct phrases | 375.78 | 618.25 | 289.42 | 1.24× | 1.79× | 6/10 | 10/10 |

[near46-b](near46-b.csv)

