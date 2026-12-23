### stream-runs versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.98 | 3.77 | 4.36 | 0.93× | 0.90× | 4/12 | 2/12 |
| exact-Title-8 | 148.96 | 249.08 | 163.62 | 1.11× | 1.57× | 7/12 | 11/12 |
| exact-URL-8 | 122.57 | 157.92 | 121.24 | 1.00× | 1.35× | 6/12 | 11/12 |
| self-spread-group | 15.56 | 21.21 | 14.46 | 1.04× | 1.39× | 6/12 | 12/12 |
| self-hot-group | 14.53 | 21.33 | 14.45 | 1.00× | 1.48× | 6/12 | 12/12 |
| self-many-group | 57.05 | 48.78 | 54.00 | 1.05× | 0.95× | 9/12 | 5/12 |
| self-many-exact | 34.88 | 46.02 | 40.90 | 1.01× | 1.24× | 7/12 | 11/12 |
| distinct-sparse | 6.13 | 6.73 | 6.67 | 0.89× | 0.99× | 5/12 | 6/12 |
| distinct-hot | 9.63 | 18.96 | 9.64 | 0.97× | 1.97× | 5/12 | 12/12 |
| distinct-wide | 10.81 | 21.56 | 12.94 | 0.90× | 1.93× | 3/12 | 12/12 |
| distinct-one | 24.73 | 30.37 | 24.39 | 0.97× | 1.23× | 3/12 | 11/12 |
| composite-wide | 29.55 | 21.57 | 31.23 | 0.95× | 0.73× | 5/12 | 1/12 |
| composite-hot | 6.61 | 7.85 | 6.64 | 1.00× | 1.22× | 7/12 | 12/12 |
| composite-one | 22.31 | 24.87 | 25.88 | 1.05× | 0.95× | 7/12 | 5/12 |
| composite-sparse | 6.28 | 7.24 | 6.38 | 1.00× | 1.07× | 6/12 | 8/12 |
| mix-both | 18.61 | 11.43 | 17.55 | 1.00× | 0.61× | 7/12 | 0/12 |
| mix-many | 21.18 | 13.18 | 19.70 | 1.09× | 0.70× | 9/12 | 0/12 |
| mix-long | 18.91 | 20.58 | 22.70 | 0.91× | 0.88× | 3/12 | 4/12 |
| mix-low | 20.41 | 13.51 | 19.04 | 0.94× | 0.64× | 5/12 | 0/12 |
| mix-dense | 12.59 | 6.65 | 12.53 | 0.98× | 0.53× | 6/12 | 0/12 |
| mix-high | 16.97 | 12.23 | 17.52 | 1.00× | 0.70× | 6/12 | 0/12 |
| report-Q15-8 | 51.04 | 63.80 | 49.48 | 1.03× | 1.26× | 8/12 | 12/12 |
| report-Q14-8 | 49.60 | 83.18 | 48.16 | 1.03× | 1.76× | 8/12 | 11/12 |
| report-Q11-100 | 64.12 | 161.88 | 78.52 | 0.91× | 2.31× | 5/12 | 12/12 |
| Q13 phrase ranking | 338.42 | 514.09 | 334.68 | 1.09× | 1.57× | 7/12 | 11/12 |
| Q6 distinct phrases | 303.72 | 484.86 | 289.23 | 1.00× | 1.54× | 6/12 | 10/12 |
| report-Q15-100 | 417.75 | 707.82 | 451.77 | 0.99× | 1.57× | 6/12 | 12/12 |
| report-Q14-100 | 542.21 | 1150.69 | 466.31 | 1.04× | 2.28× | 7/12 | 12/12 |

[stream48-b](stream48-b.csv)

