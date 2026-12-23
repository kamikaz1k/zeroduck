### gap-fast versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-17-group | 537.04 | 351.16 | 548.43 | 1.02× | 0.61× | 6/12 | 3/12 |
| large-8-exact | 175.45 | 101.25 | 212.80 | 0.81× | 0.55× | 5/12 | 2/12 |
| short-collisions-exact | 3.58 | 3.31 | 3.60 | 0.99× | 0.91× | 6/12 | 4/12 |
| self-many-exact | 32.73 | 42.04 | 32.13 | 1.00× | 1.21× | 6/12 | 10/12 |
| self-spread-group | 13.86 | 19.89 | 13.38 | 1.05× | 1.52× | 8/12 | 12/12 |
| self-many-group | 51.03 | 44.86 | 50.76 | 1.02× | 0.86× | 9/12 | 1/12 |
| self-hot-group | 14.23 | 22.87 | 14.98 | 0.98× | 1.46× | 3/12 | 12/12 |
| short-be7-group | 2.98 | 4.46 | 3.04 | 1.04× | 1.55× | 8/12 | 12/12 |
| short-be3-group | 3.13 | 4.47 | 3.18 | 1.00× | 1.42× | 6/12 | 12/12 |
| exact-Referer-8 | 120.98 | 165.67 | 123.73 | 1.02× | 1.34× | 8/12 | 10/12 |
| exact-Title-8 | 147.97 | 225.43 | 171.14 | 0.90× | 1.33× | 2/12 | 8/12 |
| exact-URL-8 | 120.88 | 165.40 | 128.04 | 1.03× | 1.26× | 7/12 | 10/12 |
| top8 | 34.46 | 44.75 | 33.73 | 0.99× | 1.35× | 4/12 | 11/12 |
| phrases8 | 29.59 | 43.29 | 30.49 | 0.97× | 1.36× | 3/12 | 11/12 |
| Q38 Title ranking | 13.13 | 33.47 | 13.00 | 1.00× | 2.56× | 6/12 | 12/12 |
| Q37 URL ranking | 32.14 | 60.73 | 31.21 | 1.01× | 1.92× | 6/12 | 12/12 |
| report-Q15-100 | 478.78 | 790.96 | 588.83 | 1.00× | 1.58× | 5/12 | 9/12 |
| report-Q14-100 | 541.39 | 1068.69 | 572.42 | 0.88× | 1.99× | 4/12 | 11/12 |
| Q13 phrase ranking | 283.57 | 507.14 | 283.46 | 1.05× | 1.74× | 8/12 | 12/12 |
| Q6 distinct phrases | 264.63 | 447.87 | 289.35 | 0.89× | 1.43× | 2/12 | 9/12 |

[gap47-b](gap47-b.csv)

