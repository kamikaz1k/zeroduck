### atom-byte versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 289.63 | 508.34 | 278.08 | 1.00× | 1.74× | 10/20 | 19/20 |
| Q13 phrase ranking | 304.38 | 506.33 | 282.50 | 1.05× | 1.77× | 13/20 | 18/20 |
| report-Q14-100 | 502.94 | 1291.27 | 528.63 | 0.99× | 2.36× | 9/20 | 18/20 |
| report-Q15-100 | 453.10 | 717.06 | 450.57 | 0.93× | 1.48× | 8/20 | 18/20 |
| Q37 URL ranking | 28.15 | 60.56 | 29.27 | 0.96× | 2.05× | 6/20 | 19/20 |
| Q38 Title ranking | 13.37 | 35.86 | 13.55 | 0.98× | 2.61× | 5/20 | 20/20 |
| phrases8 | 30.28 | 42.09 | 30.94 | 0.97× | 1.40× | 7/20 | 17/20 |
| top8 | 33.92 | 49.13 | 34.84 | 0.97× | 1.38× | 5/20 | 19/20 |
| report-Q14-8 | 56.78 | 88.50 | 60.51 | 0.95× | 1.59× | 7/20 | 15/20 |
| report-Q15-8 | 56.48 | 66.60 | 55.56 | 1.03× | 1.19× | 12/20 | 18/20 |
| self-many-exact | 32.01 | 37.82 | 32.46 | 0.97× | 1.18× | 8/20 | 19/20 |
| self-many-group | 56.58 | 51.44 | 53.69 | 0.99× | 0.91× | 10/20 | 5/20 |
| self-spread-group | 14.82 | 22.33 | 15.16 | 0.97× | 1.49× | 6/20 | 18/20 |
| self-dict-group | 4.40 | 6.69 | 4.46 | 0.98× | 1.47× | 8/20 | 19/20 |
| self-hot-group | 14.63 | 22.40 | 16.64 | 0.89× | 1.39× | 4/20 | 19/20 |
| many-sparse-SNAPPY-group | 23.05 | 20.16 | 22.06 | 1.06× | 0.91× | 15/20 | 4/20 |
| many-dense-SNAPPY-group | 94.11 | 49.32 | 85.33 | 1.04× | 0.56× | 13/20 | 1/20 |
| spread-dense-NONE-group | 17.24 | 22.90 | 16.99 | 1.02× | 1.29× | 12/20 | 19/20 |
| exact-Title-8 | 132.58 | 201.54 | 147.61 | 0.94× | 1.35× | 9/20 | 19/20 |
| exact-URL-8 | 114.42 | 155.46 | 119.59 | 0.95× | 1.28× | 9/20 | 16/20 |
| composite-wide | 31.72 | 26.71 | 33.11 | 0.98× | 0.74× | 8/20 | 2/20 |
| composite-sparse | 7.36 | 6.87 | 7.22 | 0.97× | 1.10× | 9/20 | 15/20 |
| composite-hot | 6.95 | 7.89 | 7.01 | 0.97× | 1.12× | 6/20 | 18/20 |
| composite-one | 20.52 | 19.12 | 21.14 | 0.98× | 0.91× | 7/20 | 1/20 |
| mix-high | 18.84 | 12.29 | 17.40 | 1.05× | 0.68× | 14/20 | 3/20 |
| mix-dense | 12.00 | 6.82 | 12.47 | 0.93× | 0.54× | 5/20 | 0/20 |
| mix-many | 19.76 | 12.29 | 20.59 | 1.01× | 0.61× | 10/20 | 2/20 |
| distinct-wide | 13.37 | 19.57 | 12.41 | 1.01× | 1.79× | 11/20 | 20/20 |
| distinct-sparse | 8.53 | 9.25 | 8.14 | 0.95× | 1.17× | 9/20 | 15/20 |

[atom46-a](atom46-a.csv) · [atom46-b](atom46-b.csv)

