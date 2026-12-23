### ahead-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-27-exact | 876.12 | 352.08 | 700.62 | 1.23× | 0.50× | 11/12 | 0/12 |
| large-17-group | 396.26 | 269.20 | 296.51 | 1.19× | 0.81× | 11/12 | 3/12 |
| large-8-exact | 132.66 | 79.32 | 105.51 | 1.22× | 0.74× | 12/12 | 0/12 |
| large-4-exact | 60.88 | 43.88 | 62.25 | 0.97× | 0.77× | 4/12 | 2/12 |
| short-collisions-exact | 3.54 | 3.80 | 3.33 | 1.00× | 1.21× | 7/12 | 10/12 |
| self-spread-group | 12.21 | 19.00 | 12.65 | 0.96× | 1.48× | 2/12 | 12/12 |
| self-many-group | 50.01 | 47.31 | 47.94 | 1.04× | 1.00× | 7/12 | 6/12 |
| self-hot-group | 13.43 | 19.56 | 13.79 | 0.96× | 1.38× | 3/12 | 12/12 |
| self-many-exact | 33.38 | 41.11 | 31.66 | 1.07× | 1.29× | 8/12 | 9/12 |
| short-be3-exact | 1.67 | 3.54 | 1.63 | 1.01× | 2.20× | 8/12 | 12/12 |
| exact-Referer-8 | 112.52 | 155.64 | 111.10 | 1.01× | 1.38× | 7/12 | 11/12 |
| exact-URL-8 | 108.76 | 158.11 | 119.24 | 0.96× | 1.25× | 3/12 | 11/12 |
| exact-Title-8 | 118.51 | 169.86 | 134.65 | 0.94× | 1.35× | 2/12 | 9/12 |
| Q38 Title ranking | 13.61 | 38.11 | 13.01 | 1.03× | 2.83× | 7/12 | 12/12 |
| Q37 URL ranking | 26.49 | 58.22 | 26.84 | 0.97× | 2.06× | 3/12 | 11/12 |
| top8 | 32.79 | 45.42 | 35.41 | 0.92× | 1.21× | 1/12 | 11/12 |
| phrases8 | 29.72 | 40.93 | 32.81 | 0.90× | 1.17× | 3/12 | 12/12 |
| report-Q15-100 | 358.09 | 677.06 | 386.72 | 1.06× | 1.68× | 7/12 | 12/12 |
| report-Q14-100 | 445.32 | 1046.80 | 457.66 | 1.17× | 2.35× | 7/12 | 12/12 |
| Q13 phrase ranking | 300.17 | 484.46 | 300.85 | 1.17× | 1.59× | 9/12 | 11/12 |
| Q6 distinct phrases | 260.88 | 442.25 | 225.52 | 1.04× | 1.82× | 7/12 | 12/12 |

[ahead48-b](ahead48-b.csv)

