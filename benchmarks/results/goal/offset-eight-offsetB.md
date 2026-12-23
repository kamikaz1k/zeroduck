### offset-eight versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| degree-common | 11.99 | 15.93 | 10.85 | 1.06× | 1.52× | 7/12 | 12/12 |
| degree-single | 17.98 | 17.81 | 18.46 | 0.96× | 0.96× | 6/12 | 4/12 |
| short-collisions-exact | 2.60 | 3.25 | 2.62 | 1.03× | 1.21× | 9/12 | 9/12 |
| exact-Title-8 | 136.92 | 178.03 | 119.80 | 1.14× | 1.48× | 7/12 | 11/12 |
| exact-URL-8 | 113.67 | 144.20 | 122.33 | 0.97× | 1.13× | 5/12 | 11/12 |
| self-spread-group | 11.99 | 18.53 | 12.13 | 0.99× | 1.53× | 3/12 | 12/12 |
| self-hot-group | 13.17 | 20.54 | 13.69 | 0.97× | 1.51× | 5/12 | 12/12 |
| self-many-group | 44.10 | 41.49 | 44.70 | 1.00× | 0.90× | 6/12 | 0/12 |
| self-many-exact | 28.80 | 36.35 | 27.89 | 1.01× | 1.25× | 6/12 | 11/12 |
| distinct-sparse | 5.67 | 6.17 | 5.73 | 0.99× | 1.07× | 3/12 | 10/12 |
| distinct-hot | 9.32 | 17.85 | 9.20 | 1.02× | 1.98× | 9/12 | 12/12 |
| distinct-wide | 11.13 | 22.55 | 14.04 | 0.77× | 1.69× | 2/12 | 11/12 |
| distinct-one | 22.99 | 27.25 | 23.09 | 1.01× | 1.18× | 8/12 | 12/12 |
| composite-wide | 34.53 | 26.43 | 37.28 | 0.91× | 0.69× | 4/12 | 0/12 |
| composite-hot | 7.20 | 9.25 | 7.05 | 0.98× | 1.19× | 6/12 | 12/12 |
| composite-one | 18.99 | 17.92 | 19.29 | 1.04× | 0.96× | 7/12 | 4/12 |
| composite-sparse | 5.30 | 5.80 | 4.88 | 1.06× | 1.18× | 10/12 | 12/12 |
| mix-both | 14.79 | 9.66 | 15.41 | 0.98× | 0.62× | 3/12 | 0/12 |
| mix-many | 16.87 | 10.43 | 17.55 | 0.98× | 0.59× | 5/12 | 0/12 |
| mix-long | 18.09 | 17.34 | 17.26 | 1.01× | 0.87× | 6/12 | 3/12 |
| mix-low | 15.06 | 11.10 | 15.05 | 1.00× | 0.70× | 6/12 | 0/12 |
| mix-dense | 10.74 | 5.57 | 10.61 | 1.00× | 0.52× | 7/12 | 0/12 |
| mix-high | 16.06 | 10.54 | 16.11 | 0.97× | 0.64× | 4/12 | 0/12 |
| report-Q15-8 | 48.68 | 61.90 | 48.20 | 1.02× | 1.25× | 8/12 | 9/12 |
| report-Q14-8 | 44.91 | 77.20 | 44.97 | 0.99× | 1.66× | 5/12 | 12/12 |
| report-Q11-100 | 54.47 | 133.88 | 53.24 | 1.07× | 2.28× | 7/12 | 11/12 |
| Q13 phrase ranking | 276.24 | 438.17 | 281.21 | 1.02× | 1.65× | 7/12 | 11/12 |
| Q6 distinct phrases | 246.17 | 381.78 | 293.43 | 0.91× | 1.42× | 4/12 | 8/12 |
| report-Q15-100 | 359.91 | 626.77 | 383.09 | 0.94× | 1.67× | 4/12 | 12/12 |
| report-Q14-100 | 421.23 | 978.58 | 464.76 | 0.93× | 2.20× | 4/12 | 11/12 |

[offset48-b](offset48-b.csv)

