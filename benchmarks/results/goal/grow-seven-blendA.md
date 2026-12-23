### grow-seven versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 131.93 | 83.84 | 137.57 | 1.02× | 0.65× | 6/12 | 1/12 |
| large-17-group | 414.60 | 228.53 | 366.10 | 1.15× | 0.65× | 8/12 | 1/12 |
| large-24-exact | 780.05 | 280.47 | 630.27 | 1.14× | 0.45× | 9/12 | 0/12 |
| large-27-exact | 796.40 | 347.79 | 846.65 | 0.96× | 0.36× | 4/12 | 0/12 |
| Q6 distinct phrases | 277.38 | 417.65 | 261.36 | 1.08× | 1.61× | 7/12 | 11/12 |
| Q13 phrase ranking | 262.35 | 433.92 | 250.84 | 1.01× | 1.70× | 8/12 | 12/12 |
| report-Q14-100 | 420.05 | 999.00 | 408.21 | 0.98× | 2.26× | 5/12 | 12/12 |
| report-Q15-100 | 485.62 | 749.88 | 577.79 | 1.04× | 1.52× | 7/12 | 10/12 |
| Q37 URL ranking | 27.38 | 61.21 | 26.55 | 1.01× | 2.18× | 7/12 | 12/12 |
| Q38 Title ranking | 13.30 | 36.48 | 13.79 | 0.96× | 2.49× | 2/12 | 12/12 |
| phrases8 | 29.02 | 37.92 | 29.53 | 0.98× | 1.28× | 4/12 | 12/12 |
| top8 | 34.44 | 41.33 | 33.53 | 1.01× | 1.23× | 7/12 | 12/12 |
| report-Q14-8 | 49.41 | 74.44 | 48.91 | 1.01× | 1.48× | 7/12 | 11/12 |
| report-Q15-8 | 55.70 | 60.42 | 59.05 | 0.98× | 1.06× | 5/12 | 9/12 |
| self-spread-group | 12.38 | 19.07 | 12.63 | 0.97× | 1.50× | 5/12 | 12/12 |
| self-many-group | 49.19 | 43.52 | 50.47 | 1.00× | 0.87× | 5/12 | 2/12 |
| self-hot-group | 13.87 | 20.79 | 14.07 | 1.00× | 1.50× | 6/12 | 12/12 |
| self-many-exact | 30.16 | 40.38 | 31.75 | 0.98× | 1.20× | 5/12 | 12/12 |
| many-dense-SNAPPY-group | 86.74 | 45.06 | 90.03 | 0.99× | 0.53× | 5/12 | 1/12 |
| exact-Title-8 | 124.49 | 168.50 | 134.42 | 0.92× | 1.22× | 3/12 | 11/12 |
| exact-URL-8 | 104.32 | 141.98 | 124.53 | 0.85× | 1.10× | 0/12 | 11/12 |
| exact-Referer-8 | 109.98 | 153.51 | 138.16 | 0.90× | 1.16× | 3/12 | 9/12 |
| short-be7-group | 3.20 | 4.16 | 2.84 | 1.03× | 1.47× | 8/12 | 12/12 |
| short-collisions-exact | 5.22 | 4.41 | 4.40 | 1.23× | 0.99× | 7/12 | 6/12 |
| large-1-exact | 15.46 | 13.49 | 16.35 | 0.99× | 0.78× | 5/12 | 2/12 |
| large-2-exact | 33.10 | 27.94 | 31.06 | 0.96× | 0.88× | 3/12 | 3/12 |
| large-4-exact | 51.17 | 42.84 | 63.27 | 0.81× | 0.67× | 0/12 | 1/12 |
| large-12-exact | 227.24 | 117.56 | 194.78 | 1.18× | 0.60× | 9/12 | 0/12 |
| short-be3-group | 3.00 | 4.68 | 3.33 | 1.00× | 1.44× | 6/12 | 12/12 |
| mix-high | 16.30 | 11.42 | 16.13 | 1.01× | 0.73× | 7/12 | 0/12 |
| mix-long | 15.61 | 15.05 | 15.73 | 0.99× | 0.94× | 5/12 | 4/12 |
| composite-wide | 24.79 | 17.20 | 24.22 | 1.01× | 0.69× | 9/12 | 0/12 |

[blend48-a](blend48-a.csv)

