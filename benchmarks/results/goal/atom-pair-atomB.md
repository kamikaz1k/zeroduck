### atom-pair versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-sparse | 7.95 | 8.93 | 7.74 | 0.96× | 1.00× | 5/10 | 5/10 |
| distinct-wide | 15.13 | 23.46 | 13.19 | 1.03× | 1.98× | 5/10 | 10/10 |
| mix-many | 20.45 | 12.29 | 19.34 | 1.06× | 0.68× | 7/10 | 1/10 |
| mix-dense | 12.56 | 6.82 | 13.43 | 1.01× | 0.49× | 5/10 | 0/10 |
| mix-high | 25.51 | 18.24 | 22.36 | 1.13× | 0.66× | 8/10 | 2/10 |
| composite-one | 20.44 | 18.75 | 20.29 | 1.01× | 0.90× | 5/10 | 3/10 |
| composite-hot | 7.00 | 8.01 | 6.49 | 1.07× | 1.28× | 8/10 | 9/10 |
| composite-sparse | 5.65 | 6.27 | 5.78 | 0.98× | 1.06× | 2/10 | 7/10 |
| composite-wide | 27.96 | 21.21 | 27.64 | 1.03× | 0.75× | 7/10 | 1/10 |
| exact-URL-8 | 112.49 | 152.21 | 117.43 | 0.98× | 1.28× | 4/10 | 10/10 |
| exact-Title-8 | 130.40 | 201.54 | 125.52 | 1.05× | 1.56× | 6/10 | 10/10 |
| spread-dense-NONE-group | 17.20 | 22.26 | 16.84 | 1.00× | 1.28× | 5/10 | 9/10 |
| many-dense-SNAPPY-group | 95.55 | 49.96 | 82.67 | 1.07× | 0.56× | 6/10 | 1/10 |
| many-sparse-SNAPPY-group | 22.24 | 18.70 | 24.00 | 0.98× | 0.81× | 3/10 | 2/10 |
| self-hot-group | 14.64 | 22.57 | 16.83 | 0.89× | 1.38× | 2/10 | 10/10 |
| self-dict-group | 4.38 | 6.43 | 4.23 | 1.03× | 1.53× | 8/10 | 10/10 |
| self-spread-group | 15.76 | 23.66 | 15.33 | 1.04× | 1.61× | 6/10 | 10/10 |
| self-many-group | 53.80 | 48.03 | 51.45 | 1.04× | 0.86× | 6/10 | 0/10 |
| self-many-exact | 32.54 | 37.80 | 31.88 | 0.99× | 1.19× | 4/10 | 8/10 |
| report-Q15-8 | 52.40 | 63.00 | 54.66 | 1.00× | 1.20× | 5/10 | 7/10 |
| report-Q14-8 | 49.12 | 80.74 | 48.78 | 1.01× | 1.65× | 6/10 | 9/10 |
| top8 | 32.92 | 47.21 | 32.41 | 1.02× | 1.43× | 6/10 | 9/10 |
| phrases8 | 32.74 | 59.43 | 36.44 | 0.94× | 1.53× | 3/10 | 9/10 |
| Q38 Title ranking | 13.71 | 36.74 | 13.31 | 0.96× | 2.71× | 3/10 | 10/10 |
| Q37 URL ranking | 27.98 | 63.76 | 28.94 | 0.96× | 2.17× | 3/10 | 10/10 |
| report-Q15-100 | 447.05 | 742.38 | 446.22 | 0.94× | 1.56× | 4/10 | 8/10 |
| report-Q14-100 | 467.93 | 1349.60 | 520.14 | 0.87× | 2.68× | 4/10 | 10/10 |
| Q13 phrase ranking | 320.31 | 553.55 | 357.69 | 0.98× | 1.66× | 4/10 | 10/10 |
| Q6 distinct phrases | 303.44 | 463.64 | 302.41 | 0.91× | 1.61× | 3/10 | 8/10 |

[atom46-b](atom46-b.csv)

