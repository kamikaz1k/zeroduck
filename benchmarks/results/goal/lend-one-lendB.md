### lend-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 49.77 | 60.22 | 51.27 | 1.00× | 1.23× | 10/20 | 16/20 |
| report-Q14-8 | 54.95 | 108.24 | 55.44 | 0.99× | 1.63× | 10/20 | 18/20 |
| Q38 Title ranking | 16.84 | 50.58 | 18.01 | 0.99× | 2.78× | 9/20 | 20/20 |
| Q37 URL ranking | 29.43 | 61.39 | 28.89 | 1.03× | 2.13× | 12/20 | 20/20 |
| Q13 phrase ranking | 275.11 | 557.32 | 291.21 | 0.99× | 1.81× | 9/20 | 20/20 |
| Q5 distinct users | 107.18 | 345.54 | 110.75 | 0.98× | 2.94× | 8/20 | 20/20 |
| large-4-exact | 59.25 | 42.73 | 55.50 | 1.04× | 0.81× | 14/20 | 1/20 |
| equal-snappy-longer-exact | 7.21 | 10.68 | 7.24 | 1.01× | 1.43× | 12/20 | 20/20 |
| equal-snappy-medium-exact | 5.05 | 6.20 | 5.12 | 0.95× | 1.25× | 6/20 | 15/20 |
| equal-none-border-exact | 4.01 | 4.44 | 3.80 | 1.02× | 1.14× | 11/20 | 19/20 |
| short-collisions-exact | 4.48 | 4.71 | 4.50 | 1.04× | 1.08× | 13/20 | 12/20 |
| short-variable-exact | 4.21 | 5.09 | 4.13 | 1.04× | 1.13× | 11/20 | 18/20 |
| self-hot-exact | 9.72 | 21.10 | 10.56 | 0.98× | 2.13× | 8/20 | 20/20 |
| self-many-exact | 33.62 | 42.43 | 33.74 | 0.95× | 1.17× | 9/20 | 13/20 |
| exact-MobilePhoneModel-8 | 1.61 | 6.80 | 1.76 | 0.96× | 3.99× | 8/20 | 20/20 |
| exact-Referer-8 | 113.16 | 153.32 | 108.60 | 1.10× | 1.55× | 15/20 | 20/20 |
| exact-Title-8 | 127.08 | 177.04 | 111.64 | 1.11× | 1.56× | 13/20 | 19/20 |
| exact-URL-8 | 114.62 | 156.75 | 103.13 | 1.08× | 1.51× | 14/20 | 19/20 |
| exact-SearchPhrase-8 | 29.00 | 38.48 | 25.07 | 1.16× | 1.46× | 18/20 | 20/20 |
| phrases8 | 29.15 | 38.25 | 25.46 | 1.18× | 1.50× | 20/20 | 20/20 |
| Q6 distinct phrases | 295.01 | 483.97 | 284.38 | 1.09× | 1.78× | 12/20 | 19/20 |

[lend48-b](lend48-b.csv)

