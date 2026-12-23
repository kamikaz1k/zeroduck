### grow-blend versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 145.20 | 87.47 | 142.46 | 0.98× | 0.61× | 11/24 | 2/24 |
| large-17-group | 426.52 | 241.99 | 329.28 | 1.25× | 0.74× | 20/24 | 4/24 |
| large-24-exact | 695.81 | 295.90 | 585.26 | 1.18× | 0.50× | 18/24 | 0/24 |
| large-27-exact | 862.72 | 387.59 | 813.21 | 1.07× | 0.47× | 15/24 | 0/24 |
| Q6 distinct phrases | 277.38 | 448.84 | 269.36 | 1.05× | 1.70× | 15/24 | 23/24 |
| Q13 phrase ranking | 274.46 | 443.35 | 281.44 | 0.97× | 1.55× | 12/24 | 23/24 |
| report-Q14-100 | 448.34 | 966.37 | 432.31 | 1.02× | 2.19× | 13/24 | 24/24 |
| report-Q15-100 | 423.14 | 707.05 | 471.28 | 0.98× | 1.51× | 9/24 | 23/24 |
| Q37 URL ranking | 28.16 | 58.85 | 27.43 | 1.03× | 2.13× | 17/24 | 23/24 |
| Q38 Title ranking | 12.95 | 33.99 | 13.12 | 0.99× | 2.58× | 9/24 | 23/24 |
| phrases8 | 28.88 | 38.10 | 28.86 | 1.00× | 1.32× | 12/24 | 23/24 |
| top8 | 33.99 | 42.41 | 33.46 | 1.01× | 1.27× | 14/24 | 23/24 |
| report-Q14-8 | 49.02 | 74.98 | 50.00 | 1.01× | 1.57× | 13/24 | 23/24 |
| report-Q15-8 | 54.00 | 60.42 | 53.15 | 1.00× | 1.12× | 12/24 | 21/24 |
| self-spread-group | 12.40 | 19.46 | 12.84 | 0.99× | 1.52× | 10/24 | 24/24 |
| self-many-group | 45.16 | 42.09 | 47.01 | 1.00× | 0.89× | 11/24 | 3/24 |
| self-hot-group | 13.87 | 20.05 | 13.78 | 1.01× | 1.44× | 15/24 | 24/24 |
| self-many-exact | 29.45 | 38.65 | 30.73 | 1.00× | 1.33× | 12/24 | 23/24 |
| many-dense-SNAPPY-group | 83.92 | 46.22 | 80.40 | 0.97× | 0.58× | 10/24 | 0/24 |
| exact-Title-8 | 120.17 | 175.29 | 133.03 | 0.89× | 1.26× | 2/24 | 21/24 |
| exact-URL-8 | 106.87 | 151.26 | 122.69 | 0.87× | 1.18× | 4/24 | 24/24 |
| exact-Referer-8 | 116.17 | 157.95 | 145.67 | 0.84× | 1.16× | 6/24 | 18/24 |
| short-be7-group | 2.80 | 4.06 | 2.71 | 1.02× | 1.51× | 15/24 | 23/24 |
| short-collisions-exact | 3.77 | 3.54 | 3.92 | 1.02× | 1.03× | 15/24 | 14/24 |
| large-1-exact | 15.21 | 13.22 | 14.95 | 1.00× | 0.80× | 12/24 | 5/24 |
| large-2-exact | 28.92 | 24.73 | 28.31 | 1.03× | 0.83× | 14/24 | 5/24 |
| large-4-exact | 53.87 | 44.13 | 67.76 | 0.78× | 0.63× | 2/24 | 2/24 |
| large-12-exact | 230.32 | 119.03 | 197.67 | 1.19× | 0.63× | 19/24 | 1/24 |
| short-be3-group | 2.93 | 4.68 | 2.86 | 1.02× | 1.58× | 14/24 | 24/24 |
| mix-high | 16.11 | 11.17 | 16.00 | 1.00× | 0.66× | 12/24 | 0/24 |
| mix-long | 15.81 | 15.09 | 16.08 | 1.00× | 0.94× | 12/24 | 8/24 |
| composite-wide | 24.90 | 17.53 | 24.77 | 1.01× | 0.69× | 13/24 | 0/24 |

[blend48-a](blend48-a.csv) · [blend48-b](blend48-b.csv)

