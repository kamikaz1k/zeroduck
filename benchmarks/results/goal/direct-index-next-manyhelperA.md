### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 302.27 | 472.61 | 296.13 | 1.01× | 1.71× | 10/20 | 17/20 |
| report-Q15-100 | 397.30 | 663.80 | 381.45 | 1.07× | 1.59× | 12/20 | 20/20 |
| Q5 distinct users | 109.38 | 362.33 | 117.17 | 0.98× | 3.15× | 7/20 | 20/20 |
| phrases8 | 29.46 | 39.71 | 29.67 | 0.99× | 1.31× | 8/20 | 19/20 |
| exact-URL-8 | 127.93 | 158.52 | 128.53 | 0.95× | 1.23× | 7/20 | 16/20 |
| exact-Title-8 | 132.34 | 177.44 | 126.36 | 0.99× | 1.42× | 9/20 | 19/20 |
| exact-Referer-8 | 125.31 | 171.71 | 114.30 | 1.06× | 1.41× | 13/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.42 | 5.80 | 1.44 | 0.99× | 4.16× | 9/20 | 20/20 |
| exact-SearchPhrase-8 | 28.90 | 36.64 | 29.46 | 0.99× | 1.21× | 6/20 | 20/20 |
| self-many-exact | 30.37 | 40.84 | 33.85 | 0.93× | 1.24× | 5/20 | 17/20 |
| self-hot-exact | 8.74 | 17.95 | 9.60 | 0.92× | 1.79× | 2/20 | 20/20 |
| self-spread-exact | 8.90 | 18.51 | 10.09 | 0.93× | 1.85× | 2/20 | 20/20 |
| short-variable-exact | 3.75 | 4.53 | 3.87 | 0.97× | 1.14× | 7/20 | 19/20 |
| short-collisions-exact | 2.71 | 3.10 | 2.72 | 1.04× | 1.12× | 15/20 | 15/20 |
| equal-none-border-exact | 3.71 | 4.36 | 3.86 | 0.96× | 1.12× | 7/20 | 19/20 |
| equal-snappy-longer-exact | 7.45 | 10.44 | 7.25 | 1.01× | 1.40× | 12/20 | 20/20 |
| large-4-exact | 57.86 | 48.07 | 58.32 | 1.02× | 0.86× | 10/20 | 4/20 |
| large-17-exact | 380.28 | 201.19 | 351.09 | 1.15× | 0.60× | 15/20 | 1/20 |

[manyhelper48-a](manyhelper48-a.csv)

