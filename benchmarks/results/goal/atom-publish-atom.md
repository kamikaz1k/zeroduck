### atom-publish versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 289.63 | 508.34 | 291.73 | 0.95× | 1.56× | 8/20 | 17/20 |
| Q13 phrase ranking | 304.38 | 506.33 | 302.84 | 1.04× | 1.72× | 14/20 | 20/20 |
| report-Q14-100 | 502.94 | 1291.27 | 516.86 | 0.94× | 2.16× | 9/20 | 20/20 |
| report-Q15-100 | 453.10 | 717.06 | 440.07 | 0.99× | 1.57× | 10/20 | 17/20 |
| Q37 URL ranking | 28.15 | 60.56 | 28.84 | 0.98× | 2.08× | 6/20 | 18/20 |
| Q38 Title ranking | 13.37 | 35.86 | 13.35 | 1.02× | 2.66× | 13/20 | 20/20 |
| phrases8 | 30.28 | 42.09 | 32.30 | 0.92× | 1.34× | 5/20 | 18/20 |
| top8 | 33.92 | 49.13 | 34.43 | 0.97× | 1.33× | 4/20 | 17/20 |
| report-Q14-8 | 56.78 | 88.50 | 50.46 | 1.00× | 1.71× | 10/20 | 18/20 |
| report-Q15-8 | 56.48 | 66.60 | 58.19 | 0.95× | 1.12× | 6/20 | 17/20 |
| self-many-exact | 32.01 | 37.82 | 32.13 | 0.99× | 1.17× | 9/20 | 17/20 |
| self-many-group | 56.58 | 51.44 | 55.64 | 0.99× | 0.90× | 8/20 | 4/20 |
| self-spread-group | 14.82 | 22.33 | 14.50 | 0.99× | 1.48× | 8/20 | 20/20 |
| self-dict-group | 4.40 | 6.69 | 4.37 | 1.03× | 1.50× | 12/20 | 20/20 |
| self-hot-group | 14.63 | 22.40 | 14.58 | 1.00× | 1.53× | 10/20 | 19/20 |
| many-sparse-SNAPPY-group | 23.05 | 20.16 | 22.18 | 1.01× | 0.88× | 10/20 | 2/20 |
| many-dense-SNAPPY-group | 94.11 | 49.32 | 86.19 | 0.99× | 0.56× | 9/20 | 1/20 |
| spread-dense-NONE-group | 17.24 | 22.90 | 17.03 | 1.01× | 1.29× | 11/20 | 20/20 |
| exact-Title-8 | 132.58 | 201.54 | 148.68 | 0.92× | 1.41× | 6/20 | 19/20 |
| exact-URL-8 | 114.42 | 155.46 | 114.56 | 0.99× | 1.38× | 10/20 | 19/20 |
| composite-wide | 31.72 | 26.71 | 36.95 | 0.91× | 0.73× | 7/20 | 1/20 |
| composite-sparse | 7.36 | 6.87 | 7.16 | 1.01× | 1.10× | 11/20 | 15/20 |
| composite-hot | 6.95 | 7.89 | 6.79 | 1.01× | 1.19× | 12/20 | 19/20 |
| composite-one | 20.52 | 19.12 | 21.42 | 0.95× | 0.90× | 8/20 | 5/20 |
| mix-high | 18.84 | 12.29 | 17.69 | 1.04× | 0.66× | 13/20 | 1/20 |
| mix-dense | 12.00 | 6.82 | 12.25 | 0.97× | 0.54× | 8/20 | 0/20 |
| mix-many | 19.76 | 12.29 | 19.99 | 0.96× | 0.59× | 10/20 | 0/20 |
| distinct-wide | 13.37 | 19.57 | 13.26 | 1.00× | 1.52× | 10/20 | 20/20 |
| distinct-sparse | 8.53 | 9.25 | 9.54 | 0.98× | 1.08× | 9/20 | 11/20 |

[atom46-a](atom46-a.csv) · [atom46-b](atom46-b.csv)

