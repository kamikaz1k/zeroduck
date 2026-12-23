### lend-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 302.32 | 438.75 | 270.62 | 1.04× | 1.56× | 11/20 | 17/20 |
| phrases8 | 28.77 | 37.81 | 25.36 | 1.14× | 1.47× | 19/20 | 20/20 |
| exact-SearchPhrase-8 | 29.13 | 38.48 | 27.59 | 1.15× | 1.43× | 14/20 | 19/20 |
| exact-URL-8 | 110.24 | 153.77 | 112.81 | 1.13× | 1.45× | 12/20 | 19/20 |
| exact-Title-8 | 129.85 | 190.30 | 118.62 | 1.17× | 1.63× | 16/20 | 19/20 |
| exact-Referer-8 | 117.85 | 158.71 | 108.07 | 1.09× | 1.49× | 15/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.39 | 5.75 | 1.43 | 0.97× | 3.95× | 9/20 | 20/20 |
| self-many-exact | 32.10 | 40.49 | 30.19 | 1.03× | 1.28× | 12/20 | 19/20 |
| self-hot-exact | 8.70 | 17.39 | 8.66 | 1.01× | 2.00× | 13/20 | 20/20 |
| short-variable-exact | 3.67 | 4.21 | 3.58 | 1.00× | 1.15× | 11/20 | 17/20 |
| short-collisions-exact | 2.55 | 3.15 | 2.59 | 1.00× | 1.17× | 13/20 | 14/20 |
| equal-none-border-exact | 3.82 | 4.42 | 3.74 | 1.01× | 1.15× | 10/20 | 20/20 |
| equal-snappy-medium-exact | 4.61 | 5.81 | 4.51 | 1.06× | 1.27× | 16/20 | 20/20 |
| equal-snappy-longer-exact | 7.26 | 10.02 | 7.46 | 0.98× | 1.34× | 8/20 | 20/20 |
| large-4-exact | 51.25 | 40.82 | 50.37 | 1.00× | 0.77× | 11/20 | 3/20 |
| Q5 distinct users | 110.41 | 340.91 | 108.00 | 1.00× | 3.02× | 10/20 | 20/20 |
| Q13 phrase ranking | 318.95 | 489.10 | 314.12 | 1.01× | 1.62× | 11/20 | 19/20 |
| Q37 URL ranking | 27.16 | 61.64 | 28.49 | 0.96× | 2.11× | 8/20 | 20/20 |
| Q38 Title ranking | 14.41 | 36.94 | 13.79 | 1.05× | 2.61× | 13/20 | 20/20 |
| report-Q14-8 | 45.99 | 74.74 | 46.24 | 1.01× | 1.61× | 12/20 | 19/20 |
| report-Q15-8 | 49.68 | 61.55 | 50.27 | 0.99× | 1.17× | 8/20 | 17/20 |

[lend48-a](lend48-a.csv)

