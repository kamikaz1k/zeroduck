### ahead-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-27-exact | 879.44 | 396.40 | 884.36 | 0.99× | 0.42× | 9/20 | 0/20 |
| large-17-group | 406.21 | 237.81 | 366.57 | 1.22× | 0.65× | 17/20 | 1/20 |
| large-8-exact | 130.91 | 79.32 | 115.12 | 1.15× | 0.69× | 19/20 | 4/20 |
| large-4-exact | 50.95 | 39.61 | 51.26 | 0.98× | 0.77× | 8/20 | 0/20 |
| self-dict-group | 4.00 | 6.10 | 3.98 | 1.01× | 1.52× | 11/20 | 20/20 |
| self-spread-group | 12.19 | 19.74 | 13.00 | 0.97× | 1.52× | 6/20 | 20/20 |
| self-hot-group | 13.62 | 20.24 | 14.11 | 0.95× | 1.45× | 5/20 | 20/20 |
| self-many-group | 44.73 | 40.85 | 45.67 | 1.00× | 0.89× | 10/20 | 2/20 |
| self-many-exact | 29.27 | 36.94 | 29.22 | 0.97× | 1.28× | 6/20 | 18/20 |
| distinct-sparse | 5.73 | 6.49 | 5.71 | 0.99× | 1.11× | 6/20 | 17/20 |
| distinct-hot | 10.20 | 25.14 | 10.51 | 1.03× | 2.16× | 11/20 | 20/20 |
| distinct-wide | 12.98 | 20.65 | 11.73 | 1.08× | 1.85× | 12/20 | 20/20 |
| distinct-one | 24.53 | 31.58 | 25.73 | 0.98× | 1.27× | 7/20 | 18/20 |
| composite-wide | 26.12 | 20.31 | 28.74 | 0.94× | 0.73× | 7/20 | 3/20 |
| composite-hot | 5.81 | 7.68 | 6.03 | 0.98× | 1.20× | 9/20 | 19/20 |
| composite-one | 18.08 | 17.70 | 18.37 | 0.99× | 0.95× | 7/20 | 3/20 |
| mix-many | 18.04 | 11.64 | 17.25 | 1.03× | 0.66× | 13/20 | 0/20 |
| mix-low | 15.23 | 11.03 | 15.36 | 1.00× | 0.70× | 10/20 | 0/20 |
| mix-high | 16.34 | 12.06 | 17.39 | 0.97× | 0.69× | 6/20 | 0/20 |
| short-collisions-exact | 3.12 | 3.23 | 2.99 | 0.99× | 1.00× | 9/20 | 10/20 |
| exact-Title-8 | 139.05 | 191.61 | 125.20 | 0.97× | 1.38× | 8/20 | 19/20 |
| exact-URL-8 | 121.55 | 161.43 | 117.44 | 0.99× | 1.33× | 7/20 | 18/20 |
| Q38 Title ranking | 12.89 | 34.89 | 12.89 | 1.00× | 2.63× | 11/20 | 19/20 |
| Q37 URL ranking | 26.38 | 59.75 | 26.18 | 1.01× | 2.17× | 13/20 | 20/20 |
| top8 | 32.71 | 42.29 | 32.60 | 1.00× | 1.27× | 10/20 | 18/20 |
| phrases8 | 28.28 | 38.66 | 28.71 | 0.98× | 1.36× | 8/20 | 20/20 |
| report-Q15-8 | 49.47 | 61.92 | 48.65 | 1.02× | 1.26× | 12/20 | 19/20 |
| report-Q14-8 | 44.65 | 76.13 | 46.17 | 0.98× | 1.65× | 8/20 | 20/20 |
| report-Q11-100 | 54.94 | 130.36 | 52.71 | 1.00× | 2.33× | 10/20 | 19/20 |
| Q13 phrase ranking | 279.28 | 449.03 | 256.77 | 1.06× | 1.67× | 12/20 | 18/20 |
| Q6 distinct phrases | 247.09 | 427.55 | 240.25 | 1.05× | 1.62× | 12/20 | 17/20 |
| report-Q15-100 | 399.72 | 662.15 | 403.32 | 1.04× | 1.67× | 13/20 | 20/20 |
| report-Q14-100 | 472.61 | 1177.27 | 429.41 | 1.06× | 2.55× | 12/20 | 19/20 |

[offsets48-b](offsets48-b.csv)

