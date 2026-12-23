### group-queue versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 293.64 | 431.49 | 311.88 | 1.09× | 1.40× | 5/8 | 7/8 |
| report-Q11-100 | 94.84 | 124.81 | 67.73 | 1.33× | 1.84× | 7/8 | 7/8 |
| report-Q14-100 | 711.27 | 811.85 | 487.02 | 1.46× | 1.70× | 8/8 | 8/8 |
| report-Q15-100 | 621.75 | 644.19 | 498.03 | 1.20× | 1.36× | 8/8 | 7/8 |
| Q6 distinct phrases | 275.73 | 379.94 | 253.38 | 1.08× | 1.45× | 7/8 | 7/8 |
| Q13 phrase ranking | 474.73 | 536.27 | 333.25 | 1.14× | 1.69× | 6/8 | 6/8 |
| report-Q9-8 | 30.23 | 33.51 | 28.14 | 1.07× | 1.16× | 7/8 | 8/8 |
| report-Q11-8 | 13.64 | 13.57 | 10.50 | 1.21× | 1.25× | 8/8 | 8/8 |
| report-Q14-8 | 60.26 | 74.12 | 52.70 | 1.14× | 1.38× | 7/8 | 8/8 |
| report-Q15-8 | 69.35 | 59.04 | 59.63 | 1.19× | 1.00× | 7/8 | 4/8 |
| composite-hot | 5.83 | 7.68 | 5.87 | 1.03× | 1.28× | 5/8 | 8/8 |
| composite-one | 25.18 | 17.31 | 19.89 | 1.26× | 0.87× | 8/8 | 1/8 |
| composite-wide | 36.88 | 20.24 | 37.86 | 0.95× | 0.62× | 4/8 | 0/8 |
| composite-sparse | 5.88 | 5.75 | 6.02 | 0.97× | 0.92× | 1/8 | 2/8 |
| pairs-runs | 7.51 | 15.25 | 7.56 | 1.02× | 2.10× | 5/8 | 8/8 |
| pairs-shuffled | 21.71 | 29.18 | 21.40 | 1.03× | 1.37× | 5/8 | 7/8 |
| distinct-one | 27.56 | 27.21 | 23.39 | 1.12× | 1.17× | 7/8 | 5/8 |
| distinct-sparse | 6.56 | 6.26 | 6.48 | 1.00× | 0.98× | 4/8 | 3/8 |
| distinct-hot | 9.07 | 16.88 | 9.07 | 0.99× | 1.91× | 3/8 | 8/8 |
| distinct-wide | 14.32 | 17.73 | 15.15 | 0.98× | 1.13× | 4/8 | 7/8 |
| exact-URL-8 | 135.07 | 158.96 | 134.69 | 0.98× | 1.25× | 3/8 | 7/8 |
| exact-Title-8 | 163.32 | 202.38 | 138.07 | 1.05× | 1.41× | 6/8 | 8/8 |
| self-hot-group | 13.94 | 20.86 | 14.83 | 0.95× | 1.40× | 1/8 | 8/8 |
| self-dict-group | 4.89 | 7.85 | 5.11 | 1.01× | 1.58× | 4/8 | 8/8 |
| self-many-group | 51.90 | 48.14 | 51.70 | 0.97× | 0.94× | 3/8 | 1/8 |
| self-spread-group | 14.07 | 21.46 | 14.37 | 1.01× | 1.49× | 5/8 | 8/8 |

[queue-candidates](queue-candidates.csv)

