### lend-pages versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 49.77 | 60.22 | 52.49 | 0.97× | 1.18× | 6/20 | 15/20 |
| report-Q14-8 | 54.95 | 108.24 | 56.46 | 1.00× | 1.73× | 10/20 | 18/20 |
| Q38 Title ranking | 16.84 | 50.58 | 19.17 | 0.99× | 2.80× | 10/20 | 20/20 |
| Q37 URL ranking | 29.43 | 61.39 | 28.61 | 0.99× | 2.11× | 9/20 | 20/20 |
| Q13 phrase ranking | 275.11 | 557.32 | 284.27 | 1.02× | 1.86× | 11/20 | 20/20 |
| Q5 distinct users | 107.18 | 345.54 | 118.29 | 0.96× | 2.85× | 7/20 | 20/20 |
| large-4-exact | 59.25 | 42.73 | 55.80 | 0.99× | 0.76× | 9/20 | 3/20 |
| equal-snappy-longer-exact | 7.21 | 10.68 | 7.33 | 1.00× | 1.42× | 10/20 | 20/20 |
| equal-snappy-medium-exact | 5.05 | 6.20 | 5.51 | 0.92× | 1.16× | 7/20 | 12/20 |
| equal-none-border-exact | 4.01 | 4.44 | 3.71 | 1.03× | 1.15× | 14/20 | 18/20 |
| short-collisions-exact | 4.48 | 4.71 | 4.32 | 1.01× | 1.06× | 10/20 | 12/20 |
| short-variable-exact | 4.21 | 5.09 | 4.09 | 1.05× | 1.22× | 14/20 | 20/20 |
| self-hot-exact | 9.72 | 21.10 | 10.52 | 0.98× | 2.18× | 8/20 | 19/20 |
| self-many-exact | 33.62 | 42.43 | 33.84 | 0.96× | 1.30× | 8/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.61 | 6.80 | 1.71 | 1.00× | 4.18× | 9/20 | 20/20 |
| exact-Referer-8 | 113.16 | 153.32 | 103.56 | 1.10× | 1.50× | 17/20 | 19/20 |
| exact-Title-8 | 127.08 | 177.04 | 118.26 | 1.11× | 1.55× | 14/20 | 19/20 |
| exact-URL-8 | 114.62 | 156.75 | 99.17 | 1.16× | 1.58× | 13/20 | 19/20 |
| exact-SearchPhrase-8 | 29.00 | 38.48 | 25.78 | 1.15× | 1.46× | 17/20 | 18/20 |
| phrases8 | 29.15 | 38.25 | 25.89 | 1.17× | 1.55× | 17/20 | 20/20 |
| Q6 distinct phrases | 295.01 | 483.97 | 258.12 | 1.09× | 1.79× | 15/20 | 20/20 |

[lend48-b](lend48-b.csv)

