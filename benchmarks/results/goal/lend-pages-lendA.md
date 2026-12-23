### lend-pages versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 302.32 | 438.75 | 308.46 | 1.00× | 1.46× | 10/20 | 18/20 |
| phrases8 | 28.77 | 37.81 | 26.13 | 1.13× | 1.43× | 17/20 | 18/20 |
| exact-SearchPhrase-8 | 29.13 | 38.48 | 25.15 | 1.15× | 1.44× | 16/20 | 19/20 |
| exact-URL-8 | 110.24 | 153.77 | 101.81 | 1.14× | 1.46× | 15/20 | 19/20 |
| exact-Title-8 | 129.85 | 190.30 | 112.25 | 1.14× | 1.66× | 16/20 | 18/20 |
| exact-Referer-8 | 117.85 | 158.71 | 108.74 | 1.07× | 1.42× | 15/20 | 17/20 |
| exact-MobilePhoneModel-8 | 1.39 | 5.75 | 1.49 | 1.02× | 3.98× | 10/20 | 20/20 |
| self-many-exact | 32.10 | 40.49 | 30.23 | 1.03× | 1.32× | 13/20 | 19/20 |
| self-hot-exact | 8.70 | 17.39 | 8.69 | 1.00× | 1.98× | 10/20 | 20/20 |
| short-variable-exact | 3.67 | 4.21 | 3.77 | 0.99× | 1.15× | 9/20 | 19/20 |
| short-collisions-exact | 2.55 | 3.15 | 2.57 | 1.02× | 1.19× | 15/20 | 14/20 |
| equal-none-border-exact | 3.82 | 4.42 | 3.74 | 1.02× | 1.17× | 14/20 | 20/20 |
| equal-snappy-medium-exact | 4.61 | 5.81 | 4.68 | 1.04× | 1.25× | 11/20 | 20/20 |
| equal-snappy-longer-exact | 7.26 | 10.02 | 7.25 | 1.00× | 1.36× | 10/20 | 20/20 |
| large-4-exact | 51.25 | 40.82 | 51.25 | 0.99× | 0.77× | 7/20 | 0/20 |
| Q5 distinct users | 110.41 | 340.91 | 109.96 | 1.00× | 3.00× | 9/20 | 20/20 |
| Q13 phrase ranking | 318.95 | 489.10 | 276.10 | 1.07× | 1.83× | 14/20 | 18/20 |
| Q37 URL ranking | 27.16 | 61.64 | 27.50 | 1.00× | 2.18× | 11/20 | 20/20 |
| Q38 Title ranking | 14.41 | 36.94 | 13.85 | 1.03× | 2.65× | 11/20 | 20/20 |
| report-Q14-8 | 45.99 | 74.74 | 45.77 | 1.00× | 1.58× | 10/20 | 20/20 |
| report-Q15-8 | 49.68 | 61.55 | 49.58 | 1.00× | 1.24× | 10/20 | 18/20 |

[lend48-a](lend48-a.csv)

