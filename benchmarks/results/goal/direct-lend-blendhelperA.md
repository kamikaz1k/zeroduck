### direct-lend versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 252.36 | 429.35 | 249.80 | 1.08× | 1.61× | 15/20 | 20/20 |
| report-Q9-100 | 250.06 | 469.92 | 201.52 | 1.22× | 2.28× | 17/20 | 19/20 |
| report-Q11-100 | 53.22 | 133.21 | 51.65 | 1.03× | 2.40× | 12/20 | 20/20 |
| report-Q14-100 | 488.18 | 1012.46 | 391.23 | 1.15× | 2.65× | 16/20 | 20/20 |
| report-Q15-100 | 367.87 | 642.00 | 352.36 | 1.05× | 1.85× | 11/20 | 20/20 |
| Q5 distinct users | 104.83 | 323.15 | 110.64 | 0.99× | 2.95× | 9/20 | 20/20 |
| Q13 phrase ranking | 292.71 | 476.17 | 291.23 | 1.04× | 1.61× | 11/20 | 20/20 |
| Q37 URL ranking | 28.09 | 63.07 | 28.10 | 1.01× | 2.10× | 11/20 | 20/20 |
| Q38 Title ranking | 12.93 | 34.55 | 12.69 | 1.03× | 2.64× | 12/20 | 20/20 |
| phrases8 | 29.06 | 38.56 | 25.73 | 1.15× | 1.48× | 16/20 | 19/20 |
| exact-URL-8 | 112.07 | 165.23 | 110.03 | 1.05× | 1.48× | 11/20 | 19/20 |
| exact-Title-8 | 128.42 | 194.63 | 113.48 | 1.11× | 1.71× | 17/20 | 20/20 |
| exact-Referer-8 | 113.03 | 165.90 | 108.54 | 1.08× | 1.57× | 13/20 | 17/20 |
| exact-MobilePhoneModel-8 | 1.29 | 5.50 | 1.33 | 0.98× | 4.07× | 9/20 | 20/20 |
| exact-SearchPhrase-8 | 28.89 | 38.58 | 27.20 | 1.12× | 1.49× | 16/20 | 19/20 |
| self-many-exact | 29.76 | 40.03 | 31.60 | 0.96× | 1.33× | 7/20 | 18/20 |
| self-hot-exact | 8.71 | 17.20 | 9.39 | 0.93× | 1.84× | 0/20 | 20/20 |
| self-spread-exact | 9.23 | 19.96 | 10.42 | 0.95× | 1.99× | 6/20 | 20/20 |
| self-dict-exact | 2.28 | 5.21 | 2.39 | 1.00× | 2.28× | 8/20 | 20/20 |
| short-variable-exact | 4.94 | 5.80 | 4.99 | 1.02× | 1.13× | 11/20 | 16/20 |
| short-collisions-exact | 3.09 | 3.34 | 3.28 | 1.00× | 1.06× | 10/20 | 12/20 |
| equal-none-border-exact | 4.05 | 5.08 | 4.28 | 1.00× | 1.25× | 10/20 | 18/20 |
| equal-snappy-longer-exact | 10.01 | 14.46 | 10.02 | 1.00× | 1.44× | 10/20 | 18/20 |
| large-4-exact | 56.52 | 42.43 | 54.03 | 1.01× | 0.82× | 11/20 | 4/20 |
| large-17-exact | 366.87 | 205.79 | 329.37 | 1.14× | 0.61× | 14/20 | 1/20 |
| pairs-shuffled | 22.55 | 31.24 | 19.74 | 1.09× | 1.48× | 16/20 | 18/20 |
| pairs-taxi | 170.75 | 95.37 | 160.02 | 1.07× | 0.61× | 15/20 | 1/20 |

[blendhelper48-a](blendhelper48-a.csv)

