### atom-pair versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 274.79 | 560.91 | 286.39 | 0.94× | 1.69× | 4/10 | 10/10 |
| Q13 phrase ranking | 287.28 | 488.83 | 342.84 | 0.88× | 1.43× | 3/10 | 9/10 |
| report-Q14-100 | 547.34 | 1118.18 | 574.67 | 1.01× | 2.02× | 5/10 | 9/10 |
| report-Q15-100 | 456.77 | 675.95 | 449.35 | 1.04× | 1.55× | 6/10 | 10/10 |
| Q37 URL ranking | 28.27 | 58.75 | 29.66 | 0.96× | 2.09× | 2/10 | 10/10 |
| Q38 Title ranking | 13.27 | 35.54 | 12.80 | 1.03× | 2.67× | 7/10 | 10/10 |
| phrases8 | 29.34 | 40.29 | 29.77 | 0.99× | 1.34× | 5/10 | 9/10 |
| top8 | 39.17 | 61.37 | 36.47 | 0.99× | 1.34× | 4/10 | 10/10 |
| report-Q14-8 | 73.75 | 134.44 | 122.28 | 0.77× | 1.22× | 3/10 | 6/10 |
| report-Q15-8 | 58.62 | 71.76 | 66.84 | 0.91× | 1.00× | 2/10 | 5/10 |
| self-many-exact | 31.50 | 38.11 | 31.52 | 1.01× | 1.21× | 6/10 | 10/10 |
| self-many-group | 57.16 | 56.03 | 55.82 | 1.03× | 0.93× | 6/10 | 3/10 |
| self-spread-group | 13.99 | 21.49 | 13.81 | 0.99× | 1.44× | 4/10 | 10/10 |
| self-dict-group | 4.43 | 6.82 | 4.47 | 1.00× | 1.52× | 6/10 | 10/10 |
| self-hot-group | 14.54 | 22.40 | 16.11 | 0.91× | 1.38× | 3/10 | 10/10 |
| many-sparse-SNAPPY-group | 24.71 | 21.01 | 24.13 | 0.98× | 0.88× | 4/10 | 0/10 |
| many-dense-SNAPPY-group | 88.33 | 49.32 | 84.40 | 1.04× | 0.56× | 7/10 | 0/10 |
| spread-dense-NONE-group | 17.31 | 23.10 | 17.13 | 0.98× | 1.24× | 4/10 | 8/10 |
| exact-Title-8 | 138.96 | 242.66 | 138.71 | 1.07× | 1.65× | 6/10 | 10/10 |
| exact-URL-8 | 138.62 | 160.84 | 121.93 | 1.11× | 1.34× | 5/10 | 10/10 |
| composite-wide | 48.02 | 34.77 | 43.34 | 0.96× | 0.85× | 4/10 | 2/10 |
| composite-sparse | 10.76 | 12.76 | 9.15 | 1.09× | 1.18× | 5/10 | 6/10 |
| composite-hot | 6.82 | 7.79 | 6.34 | 1.08× | 1.23× | 9/10 | 10/10 |
| composite-one | 20.54 | 19.55 | 20.00 | 1.01× | 0.96× | 6/10 | 3/10 |
| mix-high | 17.95 | 11.55 | 16.98 | 1.02× | 0.62× | 6/10 | 0/10 |
| mix-dense | 11.13 | 6.88 | 11.15 | 1.00× | 0.59× | 5/10 | 0/10 |
| mix-many | 18.44 | 12.76 | 20.80 | 0.99× | 0.62× | 5/10 | 0/10 |
| distinct-wide | 9.99 | 18.38 | 8.95 | 1.15× | 2.05× | 8/10 | 10/10 |
| distinct-sparse | 9.51 | 9.58 | 8.32 | 1.20× | 1.12× | 7/10 | 8/10 |

[atom46-a](atom46-a.csv)

