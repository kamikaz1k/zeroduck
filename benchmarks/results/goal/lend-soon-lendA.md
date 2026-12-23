### lend-soon versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 302.32 | 438.75 | 288.89 | 0.94× | 1.42× | 8/20 | 18/20 |
| phrases8 | 28.77 | 37.81 | 25.81 | 1.13× | 1.49× | 19/20 | 20/20 |
| exact-SearchPhrase-8 | 29.13 | 38.48 | 24.96 | 1.16× | 1.46× | 18/20 | 19/20 |
| exact-URL-8 | 110.24 | 153.77 | 97.50 | 1.14× | 1.48× | 16/20 | 19/20 |
| exact-Title-8 | 129.85 | 190.30 | 108.20 | 1.15× | 1.60× | 15/20 | 17/20 |
| exact-Referer-8 | 117.85 | 158.71 | 109.82 | 1.10× | 1.43× | 14/20 | 18/20 |
| exact-MobilePhoneModel-8 | 1.39 | 5.75 | 1.43 | 0.96× | 3.98× | 7/20 | 20/20 |
| self-many-exact | 32.10 | 40.49 | 30.95 | 1.01× | 1.28× | 11/20 | 19/20 |
| self-hot-exact | 8.70 | 17.39 | 8.77 | 1.00× | 1.99× | 9/20 | 20/20 |
| short-variable-exact | 3.67 | 4.21 | 3.73 | 0.99× | 1.12× | 9/20 | 17/20 |
| short-collisions-exact | 2.55 | 3.15 | 2.52 | 1.00× | 1.22× | 10/20 | 14/20 |
| equal-none-border-exact | 3.82 | 4.42 | 3.88 | 1.00× | 1.12× | 10/20 | 13/20 |
| equal-snappy-medium-exact | 4.61 | 5.81 | 4.94 | 1.00× | 1.24× | 10/20 | 17/20 |
| equal-snappy-longer-exact | 7.26 | 10.02 | 7.31 | 1.00× | 1.40× | 10/20 | 20/20 |
| large-4-exact | 51.25 | 40.82 | 53.27 | 1.00× | 0.77× | 11/20 | 1/20 |
| Q5 distinct users | 110.41 | 340.91 | 115.50 | 0.98× | 2.93× | 9/20 | 20/20 |
| Q13 phrase ranking | 318.95 | 489.10 | 311.14 | 1.00× | 1.54× | 10/20 | 20/20 |
| Q37 URL ranking | 27.16 | 61.64 | 28.82 | 0.98× | 2.18× | 6/20 | 19/20 |
| Q38 Title ranking | 14.41 | 36.94 | 14.60 | 0.99× | 2.55× | 9/20 | 20/20 |
| report-Q14-8 | 45.99 | 74.74 | 47.10 | 0.99× | 1.59× | 7/20 | 19/20 |
| report-Q15-8 | 49.68 | 61.55 | 49.65 | 1.01× | 1.18× | 11/20 | 19/20 |

[lend48-a](lend48-a.csv)

