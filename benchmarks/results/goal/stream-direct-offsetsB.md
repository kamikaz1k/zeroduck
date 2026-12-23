### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-27-exact | 879.44 | 396.40 | 830.58 | 1.03× | 0.44× | 13/20 | 0/20 |
| large-17-group | 406.21 | 237.81 | 436.72 | 0.99× | 0.57× | 10/20 | 0/20 |
| large-8-exact | 130.91 | 79.32 | 130.96 | 1.00× | 0.62× | 10/20 | 0/20 |
| large-4-exact | 50.95 | 39.61 | 49.99 | 1.01× | 0.79× | 11/20 | 1/20 |
| self-dict-group | 4.00 | 6.10 | 3.92 | 1.04× | 1.57× | 12/20 | 20/20 |
| self-spread-group | 12.19 | 19.74 | 12.58 | 0.97× | 1.59× | 7/20 | 20/20 |
| self-hot-group | 13.62 | 20.24 | 13.99 | 0.99× | 1.51× | 10/20 | 20/20 |
| self-many-group | 44.73 | 40.85 | 45.46 | 1.00× | 0.90× | 10/20 | 1/20 |
| self-many-exact | 29.27 | 36.94 | 29.05 | 1.00× | 1.28× | 10/20 | 16/20 |
| distinct-sparse | 5.73 | 6.49 | 5.83 | 0.97× | 1.11× | 9/20 | 16/20 |
| distinct-hot | 10.20 | 25.14 | 10.12 | 1.01× | 2.13× | 10/20 | 20/20 |
| distinct-wide | 12.98 | 20.65 | 12.53 | 0.94× | 1.69× | 8/20 | 20/20 |
| distinct-one | 24.53 | 31.58 | 24.09 | 1.00× | 1.29× | 12/20 | 20/20 |
| composite-wide | 26.12 | 20.31 | 26.58 | 0.99× | 0.76× | 10/20 | 1/20 |
| composite-hot | 5.81 | 7.68 | 5.98 | 0.98× | 1.24× | 8/20 | 18/20 |
| composite-one | 18.08 | 17.70 | 18.08 | 1.00× | 0.96× | 9/20 | 3/20 |
| mix-many | 18.04 | 11.64 | 17.57 | 1.02× | 0.65× | 14/20 | 0/20 |
| mix-low | 15.23 | 11.03 | 15.43 | 0.98× | 0.72× | 9/20 | 0/20 |
| mix-high | 16.34 | 12.06 | 17.18 | 0.98× | 0.66× | 9/20 | 0/20 |
| short-collisions-exact | 3.12 | 3.23 | 3.04 | 1.00× | 1.03× | 10/20 | 11/20 |
| exact-Title-8 | 139.05 | 191.61 | 136.60 | 0.99× | 1.41× | 9/20 | 18/20 |
| exact-URL-8 | 121.55 | 161.43 | 113.18 | 0.99× | 1.35× | 9/20 | 18/20 |
| Q38 Title ranking | 12.89 | 34.89 | 13.08 | 1.01× | 2.66× | 13/20 | 20/20 |
| Q37 URL ranking | 26.38 | 59.75 | 26.05 | 1.01× | 2.15× | 12/20 | 20/20 |
| top8 | 32.71 | 42.29 | 33.45 | 1.00× | 1.25× | 10/20 | 20/20 |
| phrases8 | 28.28 | 38.66 | 28.64 | 1.00× | 1.32× | 7/20 | 20/20 |
| report-Q15-8 | 49.47 | 61.92 | 47.04 | 1.03× | 1.32× | 13/20 | 18/20 |
| report-Q14-8 | 44.65 | 76.13 | 43.73 | 1.03× | 1.75× | 17/20 | 20/20 |
| report-Q11-100 | 54.94 | 130.36 | 55.13 | 1.03× | 2.37× | 12/20 | 20/20 |
| Q13 phrase ranking | 279.28 | 449.03 | 268.89 | 1.07× | 1.57× | 12/20 | 17/20 |
| Q6 distinct phrases | 247.09 | 427.55 | 265.05 | 1.02× | 1.66× | 11/20 | 20/20 |
| report-Q15-100 | 399.72 | 662.15 | 359.28 | 1.05× | 1.68× | 13/20 | 20/20 |
| report-Q14-100 | 472.61 | 1177.27 | 418.03 | 1.08× | 2.64× | 13/20 | 20/20 |

[offsets48-b](offsets48-b.csv)

