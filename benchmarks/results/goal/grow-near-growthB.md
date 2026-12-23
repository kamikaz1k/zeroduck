### grow-near versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 29.02 | 20.73 | 28.26 | 0.97× | 0.72× | 2/6 | 0/6 |
| mix-long | 15.92 | 16.11 | 15.96 | 0.99× | 1.01× | 2/6 | 3/6 |
| mix-high | 17.69 | 11.99 | 15.81 | 1.12× | 0.79× | 3/6 | 1/6 |
| short-be3-group | 2.83 | 4.06 | 2.59 | 1.10× | 1.63× | 5/6 | 6/6 |
| large-12-exact | 224.16 | 113.47 | 226.61 | 1.00× | 0.54× | 3/6 | 0/6 |
| large-4-exact | 50.71 | 39.24 | 48.59 | 1.03× | 0.78× | 4/6 | 0/6 |
| large-2-exact | 32.55 | 25.16 | 30.70 | 0.98× | 0.81× | 3/6 | 0/6 |
| large-1-exact | 13.92 | 11.19 | 14.03 | 1.00× | 0.80× | 3/6 | 1/6 |
| short-collisions-exact | 2.63 | 3.16 | 2.65 | 1.00× | 1.11× | 3/6 | 4/6 |
| short-be7-group | 2.61 | 4.63 | 2.62 | 0.96× | 1.65× | 1/6 | 6/6 |
| exact-Referer-8 | 109.95 | 147.50 | 111.96 | 0.98× | 1.32× | 2/6 | 6/6 |
| exact-URL-8 | 102.85 | 147.82 | 119.00 | 0.91× | 1.34× | 0/6 | 5/6 |
| exact-Title-8 | 134.47 | 213.44 | 130.55 | 0.97× | 1.35× | 2/6 | 4/6 |
| many-dense-SNAPPY-group | 70.90 | 42.22 | 76.08 | 0.97× | 0.55× | 2/6 | 0/6 |
| self-many-exact | 28.40 | 35.77 | 27.84 | 1.00× | 1.28× | 3/6 | 6/6 |
| self-hot-group | 13.38 | 25.09 | 15.55 | 0.94× | 1.62× | 1/6 | 6/6 |
| self-many-group | 54.35 | 55.62 | 55.24 | 0.98× | 0.99× | 2/6 | 3/6 |
| self-spread-group | 12.04 | 18.64 | 11.78 | 1.01× | 1.52× | 4/6 | 6/6 |
| report-Q15-8 | 51.83 | 60.47 | 52.30 | 0.98× | 1.12× | 2/6 | 6/6 |
| report-Q14-8 | 47.23 | 71.57 | 47.25 | 0.99× | 1.50× | 2/6 | 5/6 |
| top8 | 32.14 | 38.67 | 31.64 | 1.02× | 1.23× | 5/6 | 6/6 |
| phrases8 | 28.28 | 36.19 | 28.00 | 1.00× | 1.28× | 3/6 | 6/6 |
| Q38 Title ranking | 14.01 | 35.85 | 13.75 | 1.05× | 2.64× | 4/6 | 6/6 |
| Q37 URL ranking | 28.03 | 54.42 | 26.41 | 1.02× | 2.09× | 5/6 | 6/6 |
| report-Q15-100 | 450.52 | 583.08 | 407.27 | 1.05× | 1.51× | 5/6 | 6/6 |
| report-Q14-100 | 424.06 | 1100.23 | 490.23 | 0.99× | 2.34× | 2/6 | 6/6 |
| Q13 phrase ranking | 384.75 | 587.11 | 411.00 | 0.97× | 1.48× | 2/6 | 5/6 |
| Q6 distinct phrases | 258.10 | 379.66 | 251.71 | 0.95× | 1.48× | 2/6 | 5/6 |
| large-24-exact | 630.88 | 263.51 | 744.05 | 0.92× | 0.34× | 2/6 | 0/6 |
| large-17-group | 361.47 | 194.00 | 364.79 | 0.98× | 0.56× | 3/6 | 0/6 |
| large-8-exact | 133.46 | 77.03 | 132.59 | 1.08× | 0.59× | 4/6 | 0/6 |

[grow47-b](grow47-b.csv)

