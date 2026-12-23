### grow-seven versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 145.20 | 87.47 | 133.79 | 1.06× | 0.66× | 14/24 | 1/24 |
| large-17-group | 426.52 | 241.99 | 349.78 | 1.22× | 0.68× | 16/24 | 4/24 |
| large-24-exact | 695.81 | 295.90 | 610.43 | 1.11× | 0.48× | 18/24 | 1/24 |
| large-27-exact | 862.72 | 387.59 | 874.00 | 0.99× | 0.43× | 11/24 | 0/24 |
| Q6 distinct phrases | 277.38 | 448.84 | 286.32 | 1.07× | 1.63× | 14/24 | 22/24 |
| Q13 phrase ranking | 274.46 | 443.35 | 266.36 | 1.03× | 1.74× | 17/24 | 23/24 |
| report-Q14-100 | 448.34 | 966.37 | 444.50 | 1.01× | 2.22× | 13/24 | 24/24 |
| report-Q15-100 | 423.14 | 707.05 | 485.87 | 0.98× | 1.50× | 10/24 | 22/24 |
| Q37 URL ranking | 28.16 | 58.85 | 27.07 | 1.00× | 2.09× | 12/24 | 22/24 |
| Q38 Title ranking | 12.95 | 33.99 | 13.60 | 0.97× | 2.51× | 6/24 | 24/24 |
| phrases8 | 28.88 | 38.10 | 29.04 | 1.00× | 1.30× | 12/24 | 24/24 |
| top8 | 33.99 | 42.41 | 33.22 | 1.01× | 1.25× | 13/24 | 24/24 |
| report-Q14-8 | 49.02 | 74.98 | 48.31 | 1.01× | 1.55× | 13/24 | 23/24 |
| report-Q15-8 | 54.00 | 60.42 | 56.33 | 0.99× | 1.10× | 8/24 | 20/24 |
| self-spread-group | 12.40 | 19.46 | 12.45 | 0.99× | 1.51× | 11/24 | 24/24 |
| self-many-group | 45.16 | 42.09 | 45.67 | 1.00× | 0.90× | 12/24 | 4/24 |
| self-hot-group | 13.87 | 20.05 | 13.86 | 1.00× | 1.47× | 12/24 | 24/24 |
| self-many-exact | 29.45 | 38.65 | 30.48 | 0.99× | 1.30× | 11/24 | 23/24 |
| many-dense-SNAPPY-group | 83.92 | 46.22 | 84.16 | 0.99× | 0.56× | 11/24 | 1/24 |
| exact-Title-8 | 120.17 | 175.29 | 137.15 | 0.91× | 1.26× | 5/24 | 22/24 |
| exact-URL-8 | 106.87 | 151.26 | 125.17 | 0.87× | 1.17× | 4/24 | 23/24 |
| exact-Referer-8 | 116.17 | 157.95 | 135.14 | 0.90× | 1.18× | 6/24 | 20/24 |
| short-be7-group | 2.80 | 4.06 | 2.84 | 1.01× | 1.48× | 13/24 | 24/24 |
| short-collisions-exact | 3.77 | 3.54 | 3.88 | 1.00× | 1.04× | 12/24 | 15/24 |
| large-1-exact | 15.21 | 13.22 | 15.28 | 1.00× | 0.82× | 11/24 | 3/24 |
| large-2-exact | 28.92 | 24.73 | 28.86 | 0.97× | 0.80× | 9/24 | 4/24 |
| large-4-exact | 53.87 | 44.13 | 67.04 | 0.81× | 0.67× | 1/24 | 2/24 |
| large-12-exact | 230.32 | 119.03 | 210.36 | 1.17× | 0.61× | 18/24 | 2/24 |
| short-be3-group | 2.93 | 4.68 | 2.94 | 1.01× | 1.55× | 14/24 | 24/24 |
| mix-high | 16.11 | 11.17 | 15.98 | 1.00× | 0.70× | 12/24 | 0/24 |
| mix-long | 15.81 | 15.09 | 15.87 | 0.99× | 0.94× | 11/24 | 7/24 |
| composite-wide | 24.90 | 17.53 | 24.59 | 1.01× | 0.70× | 15/24 | 1/24 |

[blend48-a](blend48-a.csv) · [blend48-b](blend48-b.csv)

