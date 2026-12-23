### atom-byte versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 274.79 | 560.91 | 273.35 | 1.00× | 1.90× | 5/10 | 10/10 |
| Q13 phrase ranking | 287.28 | 488.83 | 273.93 | 1.04× | 1.80× | 6/10 | 9/10 |
| report-Q14-100 | 547.34 | 1118.18 | 479.54 | 1.04× | 2.36× | 7/10 | 10/10 |
| report-Q15-100 | 456.77 | 675.95 | 437.93 | 1.00× | 1.49× | 5/10 | 10/10 |
| Q37 URL ranking | 28.27 | 58.75 | 31.40 | 0.90× | 1.95× | 3/10 | 9/10 |
| Q38 Title ranking | 13.27 | 35.54 | 13.55 | 0.99× | 2.56× | 3/10 | 10/10 |
| phrases8 | 29.34 | 40.29 | 30.06 | 0.98× | 1.38× | 3/10 | 9/10 |
| top8 | 39.17 | 61.37 | 44.23 | 0.91× | 1.40× | 3/10 | 9/10 |
| report-Q14-8 | 73.75 | 134.44 | 125.11 | 0.62× | 1.28× | 3/10 | 6/10 |
| report-Q15-8 | 58.62 | 71.76 | 57.93 | 1.05× | 1.17× | 7/10 | 9/10 |
| self-many-exact | 31.50 | 38.11 | 32.09 | 0.98× | 1.20× | 4/10 | 10/10 |
| self-many-group | 57.16 | 56.03 | 58.20 | 0.99× | 0.92× | 5/10 | 3/10 |
| self-spread-group | 13.99 | 21.49 | 14.59 | 0.97× | 1.45× | 2/10 | 10/10 |
| self-dict-group | 4.43 | 6.82 | 4.55 | 0.95× | 1.52× | 4/10 | 10/10 |
| self-hot-group | 14.54 | 22.40 | 16.22 | 0.90× | 1.42× | 2/10 | 10/10 |
| many-sparse-SNAPPY-group | 24.71 | 21.01 | 22.48 | 1.14× | 0.97× | 9/10 | 2/10 |
| many-dense-SNAPPY-group | 88.33 | 49.32 | 84.56 | 1.04× | 0.57× | 7/10 | 0/10 |
| spread-dense-NONE-group | 17.31 | 23.10 | 17.33 | 1.01× | 1.29× | 6/10 | 10/10 |
| exact-Title-8 | 138.96 | 242.66 | 151.38 | 0.98× | 1.59× | 5/10 | 10/10 |
| exact-URL-8 | 138.62 | 160.84 | 118.78 | 0.99× | 1.30× | 5/10 | 8/10 |
| composite-wide | 48.02 | 34.77 | 49.90 | 0.91× | 0.81× | 4/10 | 1/10 |
| composite-sparse | 10.76 | 12.76 | 11.77 | 0.93× | 1.15× | 4/10 | 7/10 |
| composite-hot | 6.82 | 7.79 | 6.89 | 0.98× | 1.18× | 2/10 | 9/10 |
| composite-one | 20.54 | 19.55 | 21.16 | 0.98× | 0.94× | 3/10 | 1/10 |
| mix-high | 17.95 | 11.55 | 16.52 | 1.03× | 0.68× | 7/10 | 0/10 |
| mix-dense | 11.13 | 6.88 | 12.21 | 0.91× | 0.52× | 1/10 | 0/10 |
| mix-many | 18.44 | 12.76 | 19.79 | 1.01× | 0.60× | 5/10 | 1/10 |
| distinct-wide | 9.99 | 18.38 | 10.50 | 0.95× | 1.72× | 4/10 | 10/10 |
| distinct-sparse | 9.51 | 9.58 | 7.88 | 1.16× | 1.21× | 6/10 | 8/10 |

[atom46-a](atom46-a.csv)

