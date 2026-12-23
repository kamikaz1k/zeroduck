### offset-eight versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 472.52 | 970.52 | 477.41 | 0.84× | 1.90× | 4/12 | 11/12 |
| report-Q15-100 | 363.12 | 589.27 | 362.89 | 1.01× | 1.58× | 7/12 | 12/12 |
| Q6 distinct phrases | 243.91 | 380.44 | 233.91 | 1.05× | 1.59× | 8/12 | 12/12 |
| Q13 phrase ranking | 262.49 | 451.07 | 280.13 | 1.00× | 1.68× | 6/12 | 11/12 |
| report-Q11-100 | 54.46 | 126.41 | 55.28 | 0.99× | 2.37× | 5/12 | 12/12 |
| report-Q14-8 | 47.93 | 84.50 | 46.39 | 1.01× | 1.76× | 7/12 | 12/12 |
| report-Q15-8 | 56.35 | 65.33 | 50.88 | 1.00× | 1.24× | 6/12 | 11/12 |
| mix-high | 16.87 | 11.68 | 19.37 | 0.92× | 0.64× | 4/12 | 0/12 |
| mix-dense | 11.60 | 6.61 | 12.73 | 0.99× | 0.53× | 6/12 | 0/12 |
| mix-low | 15.16 | 10.46 | 15.04 | 1.03× | 0.69× | 7/12 | 0/12 |
| mix-long | 20.73 | 20.89 | 19.23 | 1.15× | 1.14× | 8/12 | 8/12 |
| mix-many | 16.77 | 11.47 | 16.58 | 1.01× | 0.68× | 7/12 | 0/12 |
| mix-both | 15.30 | 9.81 | 15.18 | 1.02× | 0.64× | 8/12 | 0/12 |
| composite-sparse | 5.29 | 5.99 | 5.27 | 1.01× | 1.12× | 7/12 | 8/12 |
| composite-one | 18.85 | 18.72 | 18.69 | 1.01× | 1.02× | 6/12 | 7/12 |
| composite-hot | 8.98 | 10.97 | 9.90 | 1.01× | 1.12× | 6/12 | 9/12 |
| composite-wide | 34.02 | 24.03 | 31.92 | 1.05× | 0.73× | 7/12 | 0/12 |
| distinct-one | 25.52 | 34.96 | 25.57 | 1.04× | 1.35× | 8/12 | 11/12 |
| distinct-wide | 10.25 | 18.36 | 10.89 | 0.96× | 1.77× | 5/12 | 12/12 |
| distinct-hot | 9.07 | 17.32 | 8.72 | 1.01× | 2.00× | 8/12 | 12/12 |
| distinct-sparse | 6.00 | 6.22 | 5.76 | 1.01× | 1.08× | 7/12 | 9/12 |
| self-many-exact | 27.48 | 36.53 | 28.95 | 0.99× | 1.27× | 4/12 | 12/12 |
| self-many-group | 51.25 | 44.99 | 53.86 | 0.99× | 0.88× | 6/12 | 3/12 |
| self-hot-group | 14.26 | 21.69 | 14.28 | 0.99× | 1.64× | 5/12 | 12/12 |
| self-spread-group | 12.28 | 18.87 | 12.36 | 0.98× | 1.53× | 3/12 | 12/12 |
| exact-URL-8 | 109.00 | 150.83 | 106.09 | 1.00× | 1.32× | 6/12 | 12/12 |
| exact-Title-8 | 122.21 | 176.31 | 126.06 | 0.97× | 1.34× | 3/12 | 11/12 |
| short-collisions-exact | 2.58 | 3.02 | 2.52 | 1.05× | 1.18× | 8/12 | 11/12 |
| degree-single | 18.99 | 23.81 | 19.91 | 0.97× | 1.14× | 4/12 | 8/12 |
| degree-common | 12.27 | 17.06 | 13.83 | 1.06× | 1.41× | 7/12 | 11/12 |

[offset48-a](offset48-a.csv)

