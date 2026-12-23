### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.98 | 3.77 | 3.75 | 1.03× | 0.97× | 7/12 | 4/12 |
| exact-Title-8 | 148.96 | 249.08 | 139.61 | 1.07× | 1.68× | 8/12 | 12/12 |
| exact-URL-8 | 122.57 | 157.92 | 120.78 | 1.09× | 1.37× | 7/12 | 12/12 |
| self-spread-group | 15.56 | 21.21 | 15.11 | 1.03× | 1.49× | 7/12 | 12/12 |
| self-hot-group | 14.53 | 21.33 | 14.96 | 0.98× | 1.40× | 5/12 | 12/12 |
| self-many-group | 57.05 | 48.78 | 55.18 | 1.14× | 0.96× | 7/12 | 6/12 |
| self-many-exact | 34.88 | 46.02 | 39.49 | 1.03× | 1.29× | 8/12 | 12/12 |
| distinct-sparse | 6.13 | 6.73 | 6.21 | 0.94× | 1.06× | 4/12 | 8/12 |
| distinct-hot | 9.63 | 18.96 | 9.68 | 0.99× | 1.93× | 4/12 | 12/12 |
| distinct-wide | 10.81 | 21.56 | 10.57 | 1.13× | 2.17× | 9/12 | 12/12 |
| distinct-one | 24.73 | 30.37 | 24.34 | 0.97× | 1.22× | 5/12 | 12/12 |
| composite-wide | 29.55 | 21.57 | 28.76 | 1.01× | 0.78× | 7/12 | 1/12 |
| composite-hot | 6.61 | 7.85 | 6.58 | 1.00× | 1.19× | 6/12 | 12/12 |
| composite-one | 22.31 | 24.87 | 24.87 | 0.91× | 0.97× | 4/12 | 5/12 |
| composite-sparse | 6.28 | 7.24 | 6.17 | 0.96× | 1.02× | 6/12 | 6/12 |
| mix-both | 18.61 | 11.43 | 17.35 | 1.01× | 0.64× | 6/12 | 0/12 |
| mix-many | 21.18 | 13.18 | 21.74 | 1.00× | 0.64× | 5/12 | 0/12 |
| mix-long | 18.91 | 20.58 | 18.65 | 1.01× | 1.03× | 6/12 | 8/12 |
| mix-low | 20.41 | 13.51 | 20.34 | 1.11× | 0.68× | 8/12 | 0/12 |
| mix-dense | 12.59 | 6.65 | 13.68 | 0.93× | 0.50× | 4/12 | 0/12 |
| mix-high | 16.97 | 12.23 | 16.58 | 1.01× | 0.72× | 8/12 | 1/12 |
| report-Q15-8 | 51.04 | 63.80 | 49.99 | 0.98× | 1.20× | 6/12 | 10/12 |
| report-Q14-8 | 49.60 | 83.18 | 44.59 | 1.07× | 1.88× | 10/12 | 12/12 |
| report-Q11-100 | 64.12 | 161.88 | 72.93 | 0.91× | 2.19× | 4/12 | 11/12 |
| Q13 phrase ranking | 338.42 | 514.09 | 319.40 | 1.06× | 1.52× | 8/12 | 12/12 |
| Q6 distinct phrases | 303.72 | 484.86 | 334.35 | 0.95× | 1.43× | 6/12 | 10/12 |
| report-Q15-100 | 417.75 | 707.82 | 437.07 | 1.01× | 1.67× | 6/12 | 12/12 |
| report-Q14-100 | 542.21 | 1150.69 | 491.83 | 1.13× | 2.41× | 8/12 | 11/12 |

[stream48-b](stream48-b.csv)

