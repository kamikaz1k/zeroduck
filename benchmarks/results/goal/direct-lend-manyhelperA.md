### direct-lend versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 302.27 | 472.61 | 294.90 | 1.05× | 1.66× | 11/20 | 19/20 |
| report-Q15-100 | 397.30 | 663.80 | 358.70 | 1.11× | 1.65× | 15/20 | 18/20 |
| Q5 distinct users | 109.38 | 362.33 | 115.96 | 0.97× | 3.09× | 6/20 | 20/20 |
| phrases8 | 29.46 | 39.71 | 26.80 | 1.13× | 1.50× | 16/20 | 19/20 |
| exact-URL-8 | 127.93 | 158.52 | 109.61 | 1.12× | 1.47× | 15/20 | 18/20 |
| exact-Title-8 | 132.34 | 177.44 | 118.52 | 1.09× | 1.49× | 14/20 | 19/20 |
| exact-Referer-8 | 125.31 | 171.71 | 128.76 | 0.99× | 1.44× | 9/20 | 16/20 |
| exact-MobilePhoneModel-8 | 1.42 | 5.80 | 1.49 | 0.96× | 3.96× | 9/20 | 19/20 |
| exact-SearchPhrase-8 | 28.90 | 36.64 | 25.86 | 1.12× | 1.39× | 19/20 | 20/20 |
| self-many-exact | 30.37 | 40.84 | 29.69 | 0.97× | 1.31× | 8/20 | 19/20 |
| self-hot-exact | 8.74 | 17.95 | 9.37 | 0.93× | 1.83× | 0/20 | 20/20 |
| self-spread-exact | 8.90 | 18.51 | 10.06 | 0.92× | 1.86× | 3/20 | 20/20 |
| short-variable-exact | 3.75 | 4.53 | 3.87 | 0.97× | 1.20× | 7/20 | 19/20 |
| short-collisions-exact | 2.71 | 3.10 | 2.59 | 1.00× | 1.15× | 10/20 | 15/20 |
| equal-none-border-exact | 3.71 | 4.36 | 3.86 | 0.98× | 1.15× | 9/20 | 17/20 |
| equal-snappy-longer-exact | 7.45 | 10.44 | 7.34 | 1.02× | 1.39× | 11/20 | 20/20 |
| large-4-exact | 57.86 | 48.07 | 57.24 | 0.98× | 0.78× | 8/20 | 5/20 |
| large-17-exact | 380.28 | 201.19 | 324.31 | 1.20× | 0.63× | 17/20 | 3/20 |

[manyhelper48-a](manyhelper48-a.csv)

