### grow-near versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 156.01 | 85.53 | 247.40 | 0.78× | 0.36× | 2/6 | 0/6 |
| large-17-group | 383.68 | 213.92 | 381.79 | 1.01× | 0.54× | 4/6 | 0/6 |
| large-24-exact | 724.33 | 279.96 | 659.66 | 1.04× | 0.41× | 3/6 | 0/6 |
| Q6 distinct phrases | 343.49 | 457.04 | 286.36 | 1.08× | 1.56× | 3/6 | 6/6 |
| Q13 phrase ranking | 264.43 | 388.47 | 251.06 | 1.02× | 1.57× | 3/6 | 6/6 |
| report-Q14-100 | 412.24 | 874.49 | 406.62 | 1.03× | 2.09× | 4/6 | 6/6 |
| report-Q15-100 | 446.65 | 665.86 | 422.59 | 1.00× | 1.53× | 3/6 | 6/6 |
| Q37 URL ranking | 25.82 | 53.00 | 27.21 | 0.95× | 1.95× | 1/6 | 6/6 |
| Q38 Title ranking | 13.67 | 36.92 | 14.22 | 0.96× | 2.53× | 2/6 | 6/6 |
| phrases8 | 29.20 | 35.21 | 28.74 | 1.03× | 1.22× | 4/6 | 6/6 |
| top8 | 33.34 | 38.94 | 33.28 | 1.01× | 1.18× | 4/6 | 5/6 |
| report-Q14-8 | 50.17 | 75.36 | 48.14 | 1.05× | 1.57× | 5/6 | 6/6 |
| report-Q15-8 | 54.22 | 61.90 | 52.93 | 1.00× | 1.12× | 3/6 | 6/6 |
| self-spread-group | 13.24 | 18.33 | 12.50 | 1.02× | 1.53× | 4/6 | 6/6 |
| self-many-group | 46.36 | 40.92 | 44.72 | 1.01× | 0.90× | 4/6 | 1/6 |
| self-hot-group | 13.34 | 20.02 | 13.35 | 0.97× | 1.49× | 2/6 | 6/6 |
| self-many-exact | 29.76 | 37.81 | 29.33 | 0.99× | 1.30× | 2/6 | 6/6 |
| many-dense-SNAPPY-group | 75.30 | 43.03 | 81.92 | 1.05× | 0.56× | 4/6 | 0/6 |
| exact-Title-8 | 126.49 | 168.63 | 125.28 | 0.99× | 1.34× | 3/6 | 6/6 |
| exact-URL-8 | 161.38 | 144.75 | 129.35 | 1.34× | 1.07× | 4/6 | 4/6 |
| exact-Referer-8 | 108.23 | 148.98 | 120.03 | 0.97× | 1.25× | 1/6 | 5/6 |
| short-be7-group | 3.40 | 4.71 | 3.43 | 1.01× | 1.52× | 3/6 | 6/6 |
| short-collisions-exact | 2.61 | 3.19 | 2.61 | 1.03× | 1.20× | 3/6 | 6/6 |
| large-1-exact | 14.15 | 9.99 | 14.48 | 0.97× | 0.69× | 2/6 | 0/6 |
| large-2-exact | 34.44 | 28.64 | 44.17 | 1.03× | 0.87× | 4/6 | 1/6 |
| large-4-exact | 48.11 | 37.51 | 48.94 | 0.98× | 0.76× | 2/6 | 0/6 |
| large-12-exact | 323.07 | 157.86 | 232.64 | 1.17× | 0.53× | 6/6 | 0/6 |
| short-be3-group | 2.74 | 3.79 | 2.67 | 1.02× | 1.42× | 4/6 | 6/6 |
| mix-high | 15.09 | 9.43 | 15.50 | 0.97× | 0.61× | 1/6 | 0/6 |
| mix-long | 15.70 | 15.57 | 16.00 | 0.99× | 0.97× | 2/6 | 2/6 |
| composite-wide | 30.25 | 17.28 | 24.97 | 1.02× | 0.68× | 4/6 | 0/6 |

[grow47-a](grow47-a.csv)

