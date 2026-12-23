### slot-twin versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 282.70 | 492.13 | 286.33 | 1.06× | 1.57× | 8/10 | 10/10 |
| Q13 phrase ranking | 264.95 | 424.43 | 263.34 | 1.04× | 1.62× | 6/10 | 10/10 |
| report-Q14-100 | 537.36 | 1148.80 | 474.87 | 1.12× | 2.16× | 5/10 | 10/10 |
| report-Q15-100 | 457.54 | 701.68 | 482.35 | 1.15× | 1.55× | 7/10 | 10/10 |
| Q37 URL ranking | 28.40 | 65.45 | 31.04 | 0.96× | 2.02× | 3/10 | 10/10 |
| Q38 Title ranking | 22.78 | 66.64 | 25.79 | 0.99× | 2.47× | 5/10 | 10/10 |
| phrases8 | 30.64 | 49.10 | 35.01 | 0.83× | 1.21× | 1/10 | 7/10 |
| top8 | 38.66 | 48.90 | 39.55 | 0.91× | 1.16× | 4/10 | 7/10 |
| report-Q14-8 | 49.41 | 78.11 | 51.79 | 0.96× | 1.55× | 3/10 | 10/10 |
| report-Q15-8 | 54.12 | 58.68 | 55.66 | 0.96× | 1.05× | 3/10 | 9/10 |
| self-spread-group | 12.68 | 20.32 | 12.42 | 0.98× | 1.51× | 4/10 | 10/10 |
| self-many-group | 58.28 | 46.94 | 51.42 | 1.10× | 0.97× | 8/10 | 4/10 |
| self-many-exact | 31.92 | 39.62 | 32.34 | 1.03× | 1.23× | 6/10 | 8/10 |
| many-dense-SNAPPY-group | 80.41 | 46.28 | 77.77 | 1.00× | 0.59× | 5/10 | 0/10 |
| many-sparse-SNAPPY-group | 25.49 | 21.93 | 23.96 | 0.94× | 0.87× | 3/10 | 1/10 |
| exact-Title-8 | 119.10 | 178.69 | 119.99 | 0.98× | 1.53× | 3/10 | 10/10 |
| exact-URL-8 | 116.11 | 150.33 | 107.69 | 1.09× | 1.44× | 8/10 | 9/10 |
| exact-MobilePhoneModel-8 | 1.70 | 6.78 | 1.72 | 0.89× | 4.20× | 3/10 | 10/10 |
| short-le3-group | 3.36 | 5.97 | 3.42 | 1.06× | 1.90× | 6/10 | 10/10 |
| mix-many | 17.69 | 10.73 | 16.82 | 1.03× | 0.61× | 7/10 | 0/10 |
| composite-wide | 29.06 | 23.40 | 26.36 | 1.10× | 0.81× | 7/10 | 1/10 |
| distinct-hot | 9.13 | 17.66 | 9.39 | 0.97× | 1.90× | 2/10 | 10/10 |

[near46-a](near46-a.csv)

