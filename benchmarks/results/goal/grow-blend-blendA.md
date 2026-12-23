### grow-blend versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 131.93 | 83.84 | 135.90 | 0.98× | 0.64× | 5/12 | 1/12 |
| large-17-group | 414.60 | 228.53 | 321.63 | 1.33× | 0.71× | 10/12 | 1/12 |
| large-24-exact | 780.05 | 280.47 | 561.31 | 1.23× | 0.50× | 11/12 | 0/12 |
| large-27-exact | 796.40 | 347.79 | 765.84 | 1.02× | 0.38× | 6/12 | 0/12 |
| Q6 distinct phrases | 277.38 | 417.65 | 269.36 | 1.04× | 1.60× | 8/12 | 12/12 |
| Q13 phrase ranking | 262.35 | 433.92 | 267.07 | 1.02× | 1.57× | 7/12 | 11/12 |
| report-Q14-100 | 420.05 | 999.00 | 435.34 | 0.98× | 2.22× | 5/12 | 12/12 |
| report-Q15-100 | 485.62 | 749.88 | 451.75 | 1.02× | 1.81× | 7/12 | 11/12 |
| Q37 URL ranking | 27.38 | 61.21 | 26.86 | 1.04× | 2.23× | 9/12 | 12/12 |
| Q38 Title ranking | 13.30 | 36.48 | 14.00 | 0.97× | 2.64× | 4/12 | 12/12 |
| phrases8 | 29.02 | 37.92 | 29.00 | 0.99× | 1.30× | 5/12 | 11/12 |
| top8 | 34.44 | 41.33 | 33.09 | 1.01× | 1.25× | 9/12 | 11/12 |
| report-Q14-8 | 49.41 | 74.44 | 51.21 | 1.00× | 1.51× | 6/12 | 12/12 |
| report-Q15-8 | 55.70 | 60.42 | 56.35 | 1.01× | 1.07× | 6/12 | 9/12 |
| self-spread-group | 12.38 | 19.07 | 12.69 | 0.97× | 1.49× | 5/12 | 12/12 |
| self-many-group | 49.19 | 43.52 | 51.41 | 0.96× | 0.87× | 5/12 | 2/12 |
| self-hot-group | 13.87 | 20.79 | 14.03 | 1.01× | 1.41× | 7/12 | 12/12 |
| self-many-exact | 30.16 | 40.38 | 31.00 | 0.98× | 1.36× | 5/12 | 12/12 |
| many-dense-SNAPPY-group | 86.74 | 45.06 | 84.70 | 0.94× | 0.50× | 4/12 | 0/12 |
| exact-Title-8 | 124.49 | 168.50 | 129.99 | 0.92× | 1.26× | 1/12 | 12/12 |
| exact-URL-8 | 104.32 | 141.98 | 121.56 | 0.84× | 1.12× | 1/12 | 12/12 |
| exact-Referer-8 | 109.98 | 153.51 | 135.93 | 0.91× | 1.17× | 4/12 | 11/12 |
| short-be7-group | 3.20 | 4.16 | 2.89 | 1.01× | 1.49× | 6/12 | 11/12 |
| short-collisions-exact | 5.22 | 4.41 | 4.73 | 1.07× | 1.01× | 9/12 | 6/12 |
| large-1-exact | 15.46 | 13.49 | 16.27 | 0.98× | 0.74× | 4/12 | 2/12 |
| large-2-exact | 33.10 | 27.94 | 32.49 | 0.97× | 0.82× | 5/12 | 3/12 |
| large-4-exact | 51.17 | 42.84 | 65.88 | 0.79× | 0.65× | 0/12 | 1/12 |
| large-12-exact | 227.24 | 117.56 | 201.98 | 1.20× | 0.59× | 10/12 | 0/12 |
| short-be3-group | 3.00 | 4.68 | 3.17 | 1.07× | 1.55× | 7/12 | 12/12 |
| mix-high | 16.30 | 11.42 | 16.03 | 1.00× | 0.71× | 6/12 | 0/12 |
| mix-long | 15.61 | 15.05 | 15.51 | 1.01× | 0.97× | 8/12 | 4/12 |
| composite-wide | 24.79 | 17.20 | 23.99 | 1.02× | 0.69× | 9/12 | 0/12 |

[blend48-a](blend48-a.csv)

