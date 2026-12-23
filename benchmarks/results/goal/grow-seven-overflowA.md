### grow-seven versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 137.23 | 89.08 | 131.60 | 1.03× | 0.75× | 7/12 | 1/12 |
| large-17-group | 403.84 | 264.83 | 310.38 | 1.30× | 0.81× | 9/12 | 1/12 |
| large-24-exact | 693.53 | 393.91 | 636.38 | 1.15× | 0.60× | 8/12 | 2/12 |
| Q6 distinct phrases | 242.47 | 387.12 | 240.29 | 0.98× | 1.63× | 5/12 | 12/12 |
| Q13 phrase ranking | 274.52 | 432.68 | 271.11 | 1.00× | 1.47× | 6/12 | 12/12 |
| report-Q14-100 | 474.07 | 1237.02 | 469.87 | 0.95× | 2.10× | 4/12 | 11/12 |
| report-Q15-100 | 398.41 | 567.27 | 391.98 | 1.03× | 1.46× | 8/12 | 11/12 |
| Q37 URL ranking | 27.55 | 56.27 | 27.14 | 1.00× | 2.06× | 8/12 | 12/12 |
| Q38 Title ranking | 13.62 | 38.43 | 14.78 | 0.98× | 2.61× | 5/12 | 12/12 |
| phrases8 | 35.01 | 48.28 | 37.81 | 1.00× | 1.31× | 6/12 | 10/12 |
| top8 | 39.40 | 61.45 | 45.69 | 0.91× | 1.39× | 4/12 | 10/12 |
| report-Q14-8 | 50.64 | 85.23 | 67.01 | 0.83× | 1.39× | 1/12 | 10/12 |
| report-Q15-8 | 62.37 | 67.07 | 64.47 | 0.99× | 1.12× | 5/12 | 10/12 |
| self-spread-group | 12.46 | 19.78 | 12.21 | 1.02× | 1.59× | 7/12 | 12/12 |
| self-many-group | 47.88 | 49.28 | 48.31 | 1.00× | 1.02× | 6/12 | 6/12 |
| self-hot-group | 15.44 | 22.20 | 15.65 | 0.97× | 1.49× | 5/12 | 12/12 |
| self-many-exact | 32.24 | 41.12 | 32.35 | 0.93× | 1.29× | 5/12 | 8/12 |
| many-dense-SNAPPY-group | 86.95 | 48.22 | 84.69 | 1.05× | 0.56× | 7/12 | 0/12 |
| exact-Title-8 | 150.96 | 177.28 | 137.72 | 0.93× | 1.28× | 5/12 | 11/12 |
| exact-URL-8 | 115.54 | 173.47 | 139.43 | 0.89× | 1.29× | 5/12 | 11/12 |
| exact-Referer-8 | 115.94 | 166.56 | 132.42 | 0.92× | 1.32× | 2/12 | 10/12 |
| short-be7-group | 2.70 | 3.94 | 2.74 | 1.00× | 1.44× | 6/12 | 12/12 |
| short-collisions-exact | 3.55 | 3.60 | 3.66 | 1.04× | 1.19× | 9/12 | 10/12 |
| large-1-exact | 14.62 | 11.88 | 14.91 | 0.99× | 0.70× | 6/12 | 1/12 |
| large-2-exact | 29.00 | 23.30 | 26.51 | 1.03× | 0.79× | 6/12 | 2/12 |
| large-4-exact | 58.71 | 42.93 | 67.93 | 0.84× | 0.64× | 1/12 | 0/12 |
| large-12-exact | 225.28 | 127.84 | 198.60 | 1.11× | 0.64× | 11/12 | 1/12 |
| short-be3-group | 4.37 | 5.88 | 3.63 | 1.01× | 1.52× | 7/12 | 12/12 |
| mix-high | 15.74 | 11.10 | 16.08 | 0.98× | 0.71× | 5/12 | 0/12 |
| mix-long | 28.83 | 24.09 | 20.57 | 1.15× | 1.03× | 7/12 | 6/12 |
| composite-wide | 27.16 | 19.95 | 26.42 | 1.04× | 0.73× | 8/12 | 1/12 |

[seven47-a](seven47-a.csv)

