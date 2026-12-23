### direct-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-27-exact | 879.44 | 396.40 | 823.74 | 1.04× | 0.43× | 10/20 | 1/20 |
| large-17-group | 406.21 | 237.81 | 364.87 | 1.11× | 0.64× | 19/20 | 0/20 |
| large-8-exact | 130.91 | 79.32 | 109.91 | 1.21× | 0.69× | 18/20 | 4/20 |
| large-4-exact | 50.95 | 39.61 | 50.69 | 1.00× | 0.77× | 10/20 | 1/20 |
| self-dict-group | 4.00 | 6.10 | 4.02 | 1.00× | 1.56× | 10/20 | 20/20 |
| self-spread-group | 12.19 | 19.74 | 12.94 | 0.94× | 1.45× | 2/20 | 19/20 |
| self-hot-group | 13.62 | 20.24 | 14.27 | 0.94× | 1.44× | 3/20 | 20/20 |
| self-many-group | 44.73 | 40.85 | 45.51 | 0.98× | 0.88× | 7/20 | 3/20 |
| self-many-exact | 29.27 | 36.94 | 29.78 | 0.97× | 1.26× | 9/20 | 20/20 |
| distinct-sparse | 5.73 | 6.49 | 5.72 | 1.00× | 1.17× | 10/20 | 17/20 |
| distinct-hot | 10.20 | 25.14 | 10.75 | 0.98× | 2.10× | 8/20 | 20/20 |
| distinct-wide | 12.98 | 20.65 | 10.73 | 1.09× | 1.92× | 13/20 | 20/20 |
| distinct-one | 24.53 | 31.58 | 24.00 | 1.00× | 1.25× | 10/20 | 16/20 |
| composite-wide | 26.12 | 20.31 | 26.80 | 0.99× | 0.75× | 9/20 | 2/20 |
| composite-hot | 5.81 | 7.68 | 5.86 | 1.00× | 1.21× | 10/20 | 20/20 |
| composite-one | 18.08 | 17.70 | 18.55 | 0.98× | 0.96× | 6/20 | 5/20 |
| mix-many | 18.04 | 11.64 | 17.78 | 0.96× | 0.62× | 7/20 | 0/20 |
| mix-low | 15.23 | 11.03 | 15.27 | 1.00× | 0.70× | 10/20 | 0/20 |
| mix-high | 16.34 | 12.06 | 17.30 | 1.01× | 0.71× | 10/20 | 0/20 |
| short-collisions-exact | 3.12 | 3.23 | 3.00 | 0.98× | 1.04× | 8/20 | 11/20 |
| exact-Title-8 | 139.05 | 191.61 | 123.83 | 1.01× | 1.43× | 11/20 | 20/20 |
| exact-URL-8 | 121.55 | 161.43 | 116.09 | 1.00× | 1.39× | 9/20 | 18/20 |
| Q38 Title ranking | 12.89 | 34.89 | 12.99 | 0.98× | 2.60× | 9/20 | 19/20 |
| Q37 URL ranking | 26.38 | 59.75 | 26.41 | 0.99× | 2.10× | 9/20 | 20/20 |
| top8 | 32.71 | 42.29 | 32.92 | 0.99× | 1.26× | 9/20 | 19/20 |
| phrases8 | 28.28 | 38.66 | 29.22 | 0.98× | 1.30× | 7/20 | 20/20 |
| report-Q15-8 | 49.47 | 61.92 | 47.42 | 1.04× | 1.30× | 12/20 | 18/20 |
| report-Q14-8 | 44.65 | 76.13 | 43.92 | 1.03× | 1.74× | 15/20 | 20/20 |
| report-Q11-100 | 54.94 | 130.36 | 51.09 | 1.01× | 2.52× | 11/20 | 19/20 |
| Q13 phrase ranking | 279.28 | 449.03 | 263.24 | 1.07× | 1.62× | 13/20 | 20/20 |
| Q6 distinct phrases | 247.09 | 427.55 | 249.50 | 1.06× | 1.75× | 14/20 | 20/20 |
| report-Q15-100 | 399.72 | 662.15 | 393.12 | 1.00× | 1.67× | 10/20 | 18/20 |
| report-Q14-100 | 472.61 | 1177.27 | 418.27 | 1.06× | 2.85× | 12/20 | 20/20 |

[offsets48-b](offsets48-b.csv)

