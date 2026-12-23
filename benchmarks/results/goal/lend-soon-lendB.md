### lend-soon versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 49.77 | 60.22 | 52.78 | 1.00× | 1.17× | 10/20 | 15/20 |
| report-Q14-8 | 54.95 | 108.24 | 50.67 | 1.03× | 1.74× | 13/20 | 18/20 |
| Q38 Title ranking | 16.84 | 50.58 | 17.40 | 0.99× | 2.77× | 10/20 | 20/20 |
| Q37 URL ranking | 29.43 | 61.39 | 29.84 | 0.99× | 2.07× | 10/20 | 20/20 |
| Q13 phrase ranking | 275.11 | 557.32 | 285.33 | 1.02× | 1.95× | 12/20 | 20/20 |
| Q5 distinct users | 107.18 | 345.54 | 112.83 | 0.97× | 2.98× | 8/20 | 20/20 |
| large-4-exact | 59.25 | 42.73 | 55.98 | 1.03× | 0.80× | 12/20 | 2/20 |
| equal-snappy-longer-exact | 7.21 | 10.68 | 7.44 | 1.00× | 1.43× | 10/20 | 20/20 |
| equal-snappy-medium-exact | 5.05 | 6.20 | 5.06 | 0.99× | 1.18× | 8/20 | 18/20 |
| equal-none-border-exact | 4.01 | 4.44 | 3.97 | 0.98× | 1.11× | 9/20 | 18/20 |
| short-collisions-exact | 4.48 | 4.71 | 4.44 | 1.02× | 1.06× | 10/20 | 12/20 |
| short-variable-exact | 4.21 | 5.09 | 4.14 | 1.02× | 1.16× | 11/20 | 16/20 |
| self-hot-exact | 9.72 | 21.10 | 9.94 | 1.00× | 2.27× | 10/20 | 20/20 |
| self-many-exact | 33.62 | 42.43 | 35.32 | 1.00× | 1.28× | 10/20 | 18/20 |
| exact-MobilePhoneModel-8 | 1.61 | 6.80 | 1.56 | 1.06× | 4.31× | 12/20 | 20/20 |
| exact-Referer-8 | 113.16 | 153.32 | 110.70 | 1.08× | 1.44× | 13/20 | 18/20 |
| exact-Title-8 | 127.08 | 177.04 | 113.73 | 1.10× | 1.53× | 15/20 | 19/20 |
| exact-URL-8 | 114.62 | 156.75 | 103.35 | 1.13× | 1.56× | 16/20 | 19/20 |
| exact-SearchPhrase-8 | 29.00 | 38.48 | 25.42 | 1.15× | 1.49× | 19/20 | 20/20 |
| phrases8 | 29.15 | 38.25 | 25.46 | 1.15× | 1.49× | 20/20 | 20/20 |
| Q6 distinct phrases | 295.01 | 483.97 | 285.48 | 1.09× | 1.74× | 14/20 | 20/20 |

[lend48-b](lend48-b.csv)

