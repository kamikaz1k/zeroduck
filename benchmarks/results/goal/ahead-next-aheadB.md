### ahead-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-27-exact | 876.12 | 352.08 | 713.00 | 1.16× | 0.49× | 11/12 | 0/12 |
| large-17-group | 396.26 | 269.20 | 377.03 | 1.08× | 0.61× | 7/12 | 3/12 |
| large-8-exact | 132.66 | 79.32 | 109.70 | 1.21× | 0.70× | 11/12 | 0/12 |
| large-4-exact | 60.88 | 43.88 | 63.45 | 0.93× | 0.72× | 4/12 | 1/12 |
| short-collisions-exact | 3.54 | 3.80 | 3.05 | 1.03× | 1.19× | 6/12 | 10/12 |
| self-spread-group | 12.21 | 19.00 | 12.48 | 0.96× | 1.51× | 2/12 | 12/12 |
| self-many-group | 50.01 | 47.31 | 50.24 | 1.00× | 0.98× | 6/12 | 5/12 |
| self-hot-group | 13.43 | 19.56 | 13.97 | 0.96× | 1.35× | 3/12 | 12/12 |
| self-many-exact | 33.38 | 41.11 | 33.56 | 1.06× | 1.24× | 7/12 | 10/12 |
| short-be3-exact | 1.67 | 3.54 | 1.64 | 0.97× | 2.06× | 5/12 | 12/12 |
| exact-Referer-8 | 112.52 | 155.64 | 109.64 | 1.01× | 1.43× | 7/12 | 12/12 |
| exact-URL-8 | 108.76 | 158.11 | 119.32 | 0.94× | 1.18× | 4/12 | 9/12 |
| exact-Title-8 | 118.51 | 169.86 | 121.83 | 0.96× | 1.39× | 2/12 | 11/12 |
| Q38 Title ranking | 13.61 | 38.11 | 12.77 | 1.05× | 2.82× | 8/12 | 12/12 |
| Q37 URL ranking | 26.49 | 58.22 | 26.42 | 1.00× | 2.13× | 6/12 | 12/12 |
| top8 | 32.79 | 45.42 | 33.52 | 1.00× | 1.32× | 6/12 | 11/12 |
| phrases8 | 29.72 | 40.93 | 29.54 | 1.02× | 1.31× | 7/12 | 12/12 |
| report-Q15-100 | 358.09 | 677.06 | 346.78 | 1.06× | 1.80× | 9/12 | 12/12 |
| report-Q14-100 | 445.32 | 1046.80 | 446.05 | 1.08× | 2.34× | 7/12 | 12/12 |
| Q13 phrase ranking | 300.17 | 484.46 | 272.77 | 1.07× | 1.62× | 9/12 | 11/12 |
| Q6 distinct phrases | 260.88 | 442.25 | 241.89 | 1.10× | 1.67× | 9/12 | 12/12 |

[ahead48-b](ahead48-b.csv)

