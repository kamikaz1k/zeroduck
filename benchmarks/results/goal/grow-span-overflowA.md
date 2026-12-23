### grow-span versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 137.23 | 89.08 | 260.61 | 0.57× | 0.39× | 0/12 | 1/12 |
| large-17-group | 403.84 | 264.83 | 1956.65 | 0.21× | 0.14× | 0/12 | 0/12 |
| large-24-exact | 693.53 | 393.91 | 12744.66 | 0.05× | 0.03× | 0/12 | 0/12 |
| Q6 distinct phrases | 242.47 | 387.12 | 231.97 | 1.03× | 1.65× | 8/12 | 12/12 |
| Q13 phrase ranking | 274.52 | 432.68 | 273.66 | 1.00× | 1.49× | 6/12 | 10/12 |
| report-Q14-100 | 474.07 | 1237.02 | 573.05 | 0.83× | 1.97× | 4/12 | 12/12 |
| report-Q15-100 | 398.41 | 567.27 | 390.13 | 1.01× | 1.46× | 7/12 | 12/12 |
| Q37 URL ranking | 27.55 | 56.27 | 26.69 | 1.01× | 2.10× | 7/12 | 12/12 |
| Q38 Title ranking | 13.62 | 38.43 | 14.50 | 0.98× | 2.73× | 6/12 | 12/12 |
| phrases8 | 35.01 | 48.28 | 38.85 | 0.97× | 1.27× | 5/12 | 11/12 |
| top8 | 39.40 | 61.45 | 38.40 | 1.02× | 1.66× | 7/12 | 12/12 |
| report-Q14-8 | 50.64 | 85.23 | 54.78 | 0.99× | 1.55× | 6/12 | 11/12 |
| report-Q15-8 | 62.37 | 67.07 | 54.53 | 1.02× | 1.15× | 7/12 | 11/12 |
| self-spread-group | 12.46 | 19.78 | 13.07 | 0.99× | 1.56× | 5/12 | 12/12 |
| self-many-group | 47.88 | 49.28 | 48.73 | 0.99× | 0.93× | 4/12 | 3/12 |
| self-hot-group | 15.44 | 22.20 | 15.20 | 0.99× | 1.46× | 6/12 | 12/12 |
| self-many-exact | 32.24 | 41.12 | 34.22 | 1.00× | 1.23× | 6/12 | 11/12 |
| many-dense-SNAPPY-group | 86.95 | 48.22 | 85.67 | 1.02× | 0.58× | 7/12 | 0/12 |
| exact-Title-8 | 150.96 | 177.28 | 156.56 | 0.85× | 1.20× | 2/12 | 8/12 |
| exact-URL-8 | 115.54 | 173.47 | 142.68 | 0.85× | 1.21× | 3/12 | 10/12 |
| exact-Referer-8 | 115.94 | 166.56 | 129.28 | 0.90× | 1.32× | 4/12 | 11/12 |
| short-be7-group | 2.70 | 3.94 | 2.67 | 0.99× | 1.48× | 4/12 | 12/12 |
| short-collisions-exact | 3.55 | 3.60 | 3.84 | 1.02× | 1.21× | 7/12 | 9/12 |
| large-1-exact | 14.62 | 11.88 | 16.11 | 0.99× | 0.71× | 6/12 | 1/12 |
| large-2-exact | 29.00 | 23.30 | 27.02 | 1.00× | 0.76× | 6/12 | 2/12 |
| large-4-exact | 58.71 | 42.93 | 76.74 | 0.79× | 0.62× | 1/12 | 1/12 |
| large-12-exact | 225.28 | 127.84 | 650.93 | 0.35× | 0.20× | 0/12 | 0/12 |
| short-be3-group | 4.37 | 5.88 | 4.05 | 1.00× | 1.61× | 6/12 | 12/12 |
| mix-high | 15.74 | 11.10 | 16.53 | 0.96× | 0.68× | 5/12 | 0/12 |
| mix-long | 28.83 | 24.09 | 24.48 | 1.12× | 1.05× | 10/12 | 8/12 |
| composite-wide | 27.16 | 19.95 | 31.71 | 1.00× | 0.59× | 6/12 | 0/12 |

[seven47-a](seven47-a.csv)

