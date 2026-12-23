### ahead-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 270.44 | 468.60 | 261.54 | 1.01× | 1.76× | 6/12 | 12/12 |
| Q13 phrase ranking | 346.89 | 611.26 | 324.37 | 1.02× | 1.61× | 6/12 | 11/12 |
| report-Q14-100 | 461.82 | 1027.35 | 391.16 | 1.06× | 2.42× | 8/12 | 12/12 |
| report-Q15-100 | 455.29 | 784.94 | 389.17 | 1.05× | 1.90× | 7/12 | 11/12 |
| phrases8 | 29.13 | 38.47 | 32.87 | 0.89× | 1.15× | 1/12 | 12/12 |
| top8 | 32.99 | 42.13 | 39.79 | 0.84× | 1.07× | 1/12 | 10/12 |
| Q37 URL ranking | 27.19 | 56.13 | 27.19 | 1.00× | 2.02× | 6/12 | 12/12 |
| Q38 Title ranking | 13.50 | 37.12 | 13.21 | 1.02× | 2.67× | 7/12 | 12/12 |
| exact-Title-8 | 141.93 | 190.13 | 127.25 | 1.04× | 1.45× | 8/12 | 12/12 |
| exact-URL-8 | 145.02 | 189.97 | 126.00 | 1.16× | 1.43× | 8/12 | 12/12 |
| exact-Referer-8 | 111.18 | 185.65 | 113.81 | 1.01× | 1.50× | 8/12 | 12/12 |
| short-be3-exact | 4.21 | 6.20 | 3.00 | 1.04× | 1.81× | 8/12 | 11/12 |
| self-many-exact | 34.77 | 41.86 | 31.45 | 1.10× | 1.27× | 10/12 | 11/12 |
| self-hot-group | 15.87 | 24.63 | 15.48 | 1.00× | 1.56× | 6/12 | 11/12 |
| self-many-group | 57.67 | 53.80 | 56.07 | 1.03× | 0.95× | 7/12 | 5/12 |
| self-spread-group | 12.88 | 20.96 | 13.45 | 0.97× | 1.59× | 4/12 | 12/12 |
| short-collisions-exact | 3.68 | 3.56 | 3.58 | 1.01× | 1.05× | 7/12 | 8/12 |
| large-4-exact | 65.03 | 59.96 | 75.85 | 0.97× | 0.81× | 3/12 | 1/12 |
| large-8-exact | 133.74 | 83.53 | 107.21 | 1.24× | 0.72× | 10/12 | 2/12 |
| large-17-group | 405.52 | 233.78 | 320.76 | 1.19× | 0.72× | 10/12 | 3/12 |
| large-27-exact | 785.90 | 306.10 | 730.23 | 1.16× | 0.43× | 8/12 | 0/12 |

[ahead48-a](ahead48-a.csv)

