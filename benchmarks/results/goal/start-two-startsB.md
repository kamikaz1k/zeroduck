### start-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-27-exact | 891.16 | 342.77 | 813.79 | 1.09× | 0.41× | 7/12 | 0/12 |
| large-17-group | 404.91 | 261.29 | 395.58 | 1.05× | 0.65× | 7/12 | 0/12 |
| large-8-exact | 135.76 | 99.00 | 139.09 | 1.00× | 0.67× | 5/12 | 3/12 |
| large-4-exact | 54.65 | 40.63 | 53.40 | 1.02× | 0.77× | 6/12 | 0/12 |
| short-collisions-exact | 2.65 | 3.28 | 2.65 | 0.99× | 1.23× | 5/12 | 10/12 |
| self-spread-group | 12.92 | 19.10 | 12.56 | 0.98× | 1.48× | 4/12 | 12/12 |
| self-many-group | 47.59 | 45.06 | 48.94 | 1.03× | 0.94× | 9/12 | 4/12 |
| self-hot-group | 15.32 | 21.81 | 14.35 | 1.01× | 1.51× | 7/12 | 9/12 |
| self-many-exact | 36.79 | 47.44 | 38.79 | 1.01× | 1.32× | 6/12 | 10/12 |
| short-be3-exact | 1.56 | 3.47 | 1.56 | 1.01× | 2.24× | 7/12 | 12/12 |
| exact-Referer-8 | 111.59 | 160.96 | 117.45 | 0.96× | 1.40× | 4/12 | 10/12 |
| exact-URL-8 | 103.53 | 151.49 | 112.18 | 0.96× | 1.31× | 4/12 | 11/12 |
| exact-Title-8 | 115.81 | 170.46 | 117.11 | 1.01× | 1.42× | 7/12 | 11/12 |
| Q38 Title ranking | 13.64 | 37.82 | 14.34 | 1.00× | 2.64× | 6/12 | 12/12 |
| Q37 URL ranking | 26.45 | 55.35 | 27.17 | 0.96× | 2.00× | 3/12 | 12/12 |
| top8 | 32.52 | 39.63 | 35.39 | 0.92× | 1.12× | 2/12 | 12/12 |
| phrases8 | 28.55 | 35.85 | 30.70 | 0.92× | 1.16× | 1/12 | 12/12 |
| report-Q15-100 | 515.62 | 665.81 | 457.08 | 1.15× | 1.68× | 9/12 | 12/12 |
| report-Q14-100 | 390.01 | 870.80 | 360.32 | 1.03× | 2.24× | 8/12 | 12/12 |
| Q13 phrase ranking | 301.70 | 435.51 | 285.91 | 1.06× | 1.45× | 7/12 | 10/12 |
| Q6 distinct phrases | 236.58 | 399.23 | 253.11 | 0.96× | 1.58× | 5/12 | 12/12 |

[starts48-b](starts48-b.csv)

