### atom-pair versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 289.63 | 508.34 | 286.39 | 0.92× | 1.63× | 7/20 | 18/20 |
| Q13 phrase ranking | 304.38 | 506.33 | 344.64 | 0.93× | 1.53× | 7/20 | 19/20 |
| report-Q14-100 | 502.94 | 1291.27 | 522.54 | 0.94× | 2.29× | 9/20 | 19/20 |
| report-Q15-100 | 453.10 | 717.06 | 446.22 | 0.99× | 1.55× | 10/20 | 18/20 |
| Q37 URL ranking | 28.15 | 60.56 | 29.15 | 0.96× | 2.11× | 5/20 | 20/20 |
| Q38 Title ranking | 13.37 | 35.86 | 13.08 | 1.00× | 2.70× | 10/20 | 20/20 |
| phrases8 | 30.28 | 42.09 | 30.50 | 0.97× | 1.42× | 8/20 | 18/20 |
| top8 | 33.92 | 49.13 | 34.13 | 1.00× | 1.40× | 10/20 | 19/20 |
| report-Q14-8 | 56.78 | 88.50 | 65.45 | 1.00× | 1.59× | 9/20 | 15/20 |
| report-Q15-8 | 56.48 | 66.60 | 62.08 | 0.93× | 1.11× | 7/20 | 12/20 |
| self-many-exact | 32.01 | 37.82 | 31.65 | 0.99× | 1.19× | 10/20 | 18/20 |
| self-many-group | 56.58 | 51.44 | 54.87 | 1.03× | 0.90× | 12/20 | 3/20 |
| self-spread-group | 14.82 | 22.33 | 14.20 | 1.00× | 1.52× | 10/20 | 20/20 |
| self-dict-group | 4.40 | 6.69 | 4.32 | 1.03× | 1.52× | 14/20 | 20/20 |
| self-hot-group | 14.63 | 22.40 | 16.48 | 0.90× | 1.38× | 5/20 | 20/20 |
| many-sparse-SNAPPY-group | 23.05 | 20.16 | 24.00 | 0.98× | 0.85× | 7/20 | 2/20 |
| many-dense-SNAPPY-group | 94.11 | 49.32 | 83.89 | 1.05× | 0.56× | 13/20 | 1/20 |
| spread-dense-NONE-group | 17.24 | 22.90 | 16.93 | 0.98× | 1.26× | 9/20 | 17/20 |
| exact-Title-8 | 132.58 | 201.54 | 129.73 | 1.05× | 1.59× | 12/20 | 20/20 |
| exact-URL-8 | 114.42 | 155.46 | 120.40 | 0.99× | 1.33× | 9/20 | 20/20 |
| composite-wide | 31.72 | 26.71 | 29.55 | 1.01× | 0.80× | 11/20 | 3/20 |
| composite-sparse | 7.36 | 6.87 | 6.52 | 0.98× | 1.09× | 7/20 | 13/20 |
| composite-hot | 6.95 | 7.89 | 6.40 | 1.07× | 1.25× | 17/20 | 19/20 |
| composite-one | 20.52 | 19.12 | 20.13 | 1.01× | 0.94× | 11/20 | 6/20 |
| mix-high | 18.84 | 12.29 | 17.93 | 1.06× | 0.64× | 14/20 | 2/20 |
| mix-dense | 12.00 | 6.82 | 11.75 | 1.00× | 0.55× | 10/20 | 0/20 |
| mix-many | 19.76 | 12.29 | 19.80 | 1.02× | 0.66× | 12/20 | 1/20 |
| distinct-wide | 13.37 | 19.57 | 10.20 | 1.08× | 2.04× | 13/20 | 20/20 |
| distinct-sparse | 8.53 | 9.25 | 8.07 | 1.05× | 1.10× | 12/20 | 13/20 |

[atom46-a](atom46-a.csv) · [atom46-b](atom46-b.csv)

