### atom-byte versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-sparse | 7.95 | 8.93 | 9.82 | 0.85× | 1.13× | 3/10 | 7/10 |
| distinct-wide | 15.13 | 23.46 | 14.59 | 1.08× | 1.94× | 7/10 | 10/10 |
| mix-many | 20.45 | 12.29 | 21.08 | 0.99× | 0.61× | 5/10 | 1/10 |
| mix-dense | 12.56 | 6.82 | 12.54 | 0.96× | 0.56× | 4/10 | 0/10 |
| mix-high | 25.51 | 18.24 | 19.89 | 1.20× | 0.68× | 7/10 | 3/10 |
| composite-one | 20.44 | 18.75 | 21.02 | 0.98× | 0.89× | 4/10 | 0/10 |
| composite-hot | 7.00 | 8.01 | 7.08 | 0.95× | 1.09× | 4/10 | 9/10 |
| composite-sparse | 5.65 | 6.27 | 5.68 | 1.01× | 1.10× | 5/10 | 8/10 |
| composite-wide | 27.96 | 21.21 | 29.27 | 0.99× | 0.73× | 4/10 | 1/10 |
| exact-URL-8 | 112.49 | 152.21 | 120.84 | 0.92× | 1.23× | 4/10 | 8/10 |
| exact-Title-8 | 130.40 | 201.54 | 142.76 | 0.94× | 1.34× | 4/10 | 9/10 |
| spread-dense-NONE-group | 17.20 | 22.26 | 16.89 | 1.03× | 1.30× | 6/10 | 9/10 |
| many-dense-SNAPPY-group | 95.55 | 49.96 | 93.80 | 1.04× | 0.56× | 6/10 | 1/10 |
| many-sparse-SNAPPY-group | 22.24 | 18.70 | 21.29 | 1.01× | 0.88× | 6/10 | 2/10 |
| self-hot-group | 14.64 | 22.57 | 16.75 | 0.88× | 1.30× | 2/10 | 9/10 |
| self-dict-group | 4.38 | 6.43 | 4.31 | 0.98× | 1.42× | 4/10 | 9/10 |
| self-spread-group | 15.76 | 23.66 | 15.82 | 0.97× | 1.54× | 4/10 | 8/10 |
| self-many-group | 53.80 | 48.03 | 50.70 | 0.99× | 0.90× | 5/10 | 2/10 |
| self-many-exact | 32.54 | 37.80 | 32.96 | 0.97× | 1.17× | 4/10 | 9/10 |
| report-Q15-8 | 52.40 | 63.00 | 53.85 | 0.99× | 1.19× | 5/10 | 9/10 |
| report-Q14-8 | 49.12 | 80.74 | 50.31 | 0.98× | 1.62× | 4/10 | 9/10 |
| top8 | 32.92 | 47.21 | 33.38 | 0.99× | 1.35× | 2/10 | 10/10 |
| phrases8 | 32.74 | 59.43 | 34.91 | 0.91× | 1.51× | 4/10 | 8/10 |
| Q38 Title ranking | 13.71 | 36.74 | 13.83 | 0.96× | 2.71× | 2/10 | 10/10 |
| Q37 URL ranking | 27.98 | 63.76 | 28.97 | 0.97× | 2.12× | 3/10 | 10/10 |
| report-Q15-100 | 447.05 | 742.38 | 518.08 | 0.84× | 1.41× | 3/10 | 8/10 |
| report-Q14-100 | 467.93 | 1349.60 | 712.61 | 0.69× | 2.10× | 2/10 | 8/10 |
| Q13 phrase ranking | 320.31 | 553.55 | 336.61 | 1.07× | 1.71× | 7/10 | 9/10 |
| Q6 distinct phrases | 303.44 | 463.64 | 278.08 | 1.00× | 1.64× | 5/10 | 9/10 |

[atom46-b](atom46-b.csv)

