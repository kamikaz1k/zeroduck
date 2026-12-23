### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 651.96 | 1512.46 | 650.05 | 1.13× | 2.24× | 8/12 | 12/12 |
| report-Q15-100 | 474.38 | 714.33 | 493.65 | 0.99× | 1.43× | 6/12 | 10/12 |
| Q6 distinct phrases | 309.26 | 553.42 | 352.27 | 0.94× | 1.63× | 5/12 | 11/12 |
| Q13 phrase ranking | 317.59 | 534.13 | 411.21 | 0.80× | 1.27× | 4/12 | 8/12 |
| report-Q11-100 | 57.57 | 141.23 | 62.31 | 0.98× | 2.34× | 6/12 | 12/12 |
| report-Q14-8 | 50.25 | 95.28 | 48.51 | 0.98× | 1.87× | 6/12 | 12/12 |
| report-Q15-8 | 60.93 | 69.38 | 51.11 | 1.07× | 1.29× | 8/12 | 11/12 |
| mix-high | 21.66 | 13.46 | 18.21 | 1.01× | 0.69× | 6/12 | 3/12 |
| mix-dense | 13.10 | 7.04 | 13.84 | 0.95× | 0.50× | 6/12 | 0/12 |
| mix-low | 18.04 | 11.74 | 17.66 | 1.00× | 0.64× | 6/12 | 0/12 |
| mix-long | 20.81 | 20.11 | 19.82 | 0.99× | 0.97× | 6/12 | 3/12 |
| mix-many | 18.22 | 13.44 | 18.08 | 1.01× | 0.75× | 6/12 | 1/12 |
| mix-both | 16.56 | 11.39 | 16.61 | 1.03× | 0.65× | 8/12 | 1/12 |
| composite-sparse | 6.27 | 7.02 | 7.23 | 0.89× | 1.03× | 5/12 | 7/12 |
| composite-one | 20.71 | 19.11 | 19.58 | 1.04× | 0.95× | 7/12 | 3/12 |
| composite-hot | 7.03 | 8.42 | 7.01 | 0.98× | 1.19× | 5/12 | 10/12 |
| composite-wide | 35.50 | 20.28 | 28.34 | 1.25× | 0.73× | 9/12 | 0/12 |
| distinct-one | 23.96 | 30.88 | 24.06 | 1.01× | 1.29× | 8/12 | 12/12 |
| distinct-wide | 10.95 | 20.94 | 14.23 | 0.73× | 1.78× | 5/12 | 12/12 |
| distinct-hot | 10.30 | 20.08 | 10.35 | 0.99× | 1.96× | 6/12 | 11/12 |
| distinct-sparse | 6.70 | 8.39 | 7.53 | 0.95× | 1.08× | 5/12 | 9/12 |
| self-many-exact | 36.77 | 52.14 | 43.48 | 0.89× | 1.15× | 3/12 | 10/12 |
| self-many-group | 50.95 | 48.10 | 52.87 | 1.00× | 0.94× | 6/12 | 4/12 |
| self-hot-group | 14.69 | 20.77 | 15.03 | 0.96× | 1.40× | 4/12 | 12/12 |
| self-spread-group | 14.99 | 20.50 | 14.52 | 1.00× | 1.38× | 5/12 | 12/12 |
| exact-URL-8 | 119.49 | 148.91 | 113.57 | 1.03× | 1.32× | 8/12 | 11/12 |
| exact-Title-8 | 141.15 | 213.47 | 138.90 | 0.95× | 1.39× | 5/12 | 10/12 |
| short-collisions-exact | 3.42 | 3.36 | 3.44 | 1.01× | 0.95× | 6/12 | 3/12 |

[stream48-a](stream48-a.csv)

