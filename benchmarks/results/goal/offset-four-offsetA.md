### offset-four versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 472.52 | 970.52 | 415.31 | 1.01× | 2.20× | 6/12 | 12/12 |
| report-Q15-100 | 363.12 | 589.27 | 361.14 | 0.99× | 1.64× | 5/12 | 11/12 |
| Q6 distinct phrases | 243.91 | 380.44 | 251.16 | 0.97× | 1.56× | 5/12 | 12/12 |
| Q13 phrase ranking | 262.49 | 451.07 | 253.93 | 1.04× | 1.67× | 8/12 | 11/12 |
| report-Q11-100 | 54.46 | 126.41 | 52.72 | 1.00× | 2.44× | 6/12 | 12/12 |
| report-Q14-8 | 47.93 | 84.50 | 51.99 | 0.98× | 1.76× | 5/12 | 11/12 |
| report-Q15-8 | 56.35 | 65.33 | 57.45 | 1.03× | 1.23× | 7/12 | 10/12 |
| mix-high | 16.87 | 11.68 | 17.94 | 0.94× | 0.65× | 5/12 | 2/12 |
| mix-dense | 11.60 | 6.61 | 11.21 | 1.01× | 0.54× | 6/12 | 0/12 |
| mix-low | 15.16 | 10.46 | 15.11 | 1.02× | 0.70× | 7/12 | 0/12 |
| mix-long | 20.73 | 20.89 | 22.66 | 1.00× | 0.95× | 6/12 | 5/12 |
| mix-many | 16.77 | 11.47 | 16.87 | 1.01× | 0.67× | 7/12 | 0/12 |
| mix-both | 15.30 | 9.81 | 15.07 | 1.02× | 0.64× | 8/12 | 0/12 |
| composite-sparse | 5.29 | 5.99 | 5.45 | 0.99× | 1.08× | 4/12 | 7/12 |
| composite-one | 18.85 | 18.72 | 18.75 | 1.00× | 0.97× | 6/12 | 5/12 |
| composite-hot | 8.98 | 10.97 | 8.81 | 0.99× | 1.20× | 6/12 | 9/12 |
| composite-wide | 34.02 | 24.03 | 32.89 | 1.02× | 0.71× | 7/12 | 0/12 |
| distinct-one | 25.52 | 34.96 | 27.00 | 0.99× | 1.28× | 6/12 | 10/12 |
| distinct-wide | 10.25 | 18.36 | 11.86 | 0.85× | 1.54× | 5/12 | 11/12 |
| distinct-hot | 9.07 | 17.32 | 8.89 | 1.01× | 1.97× | 7/12 | 12/12 |
| distinct-sparse | 6.00 | 6.22 | 5.81 | 1.03× | 1.11× | 8/12 | 11/12 |
| self-many-exact | 27.48 | 36.53 | 29.24 | 0.98× | 1.27× | 4/12 | 12/12 |
| self-many-group | 51.25 | 44.99 | 51.13 | 1.01× | 0.91× | 6/12 | 3/12 |
| self-hot-group | 14.26 | 21.69 | 14.71 | 0.99× | 1.45× | 6/12 | 12/12 |
| self-spread-group | 12.28 | 18.87 | 12.35 | 0.98× | 1.48× | 4/12 | 12/12 |
| exact-URL-8 | 109.00 | 150.83 | 107.76 | 1.05× | 1.37× | 8/12 | 12/12 |
| exact-Title-8 | 122.21 | 176.31 | 128.97 | 0.93× | 1.35× | 4/12 | 12/12 |
| short-collisions-exact | 2.58 | 3.02 | 2.55 | 1.04× | 1.21× | 8/12 | 12/12 |
| degree-single | 18.99 | 23.81 | 18.50 | 1.02× | 1.26× | 8/12 | 9/12 |
| degree-common | 12.27 | 17.06 | 12.77 | 1.02× | 1.42× | 6/12 | 12/12 |

[offset48-a](offset48-a.csv)

