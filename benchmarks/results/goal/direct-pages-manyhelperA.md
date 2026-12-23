### direct-pages versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 302.27 | 472.61 | 293.69 | 1.09× | 1.76× | 13/20 | 20/20 |
| report-Q15-100 | 397.30 | 663.80 | 433.82 | 0.97× | 1.45× | 8/20 | 19/20 |
| Q5 distinct users | 109.38 | 362.33 | 115.96 | 0.97× | 3.18× | 7/20 | 19/20 |
| phrases8 | 29.46 | 39.71 | 27.22 | 1.12× | 1.44× | 16/20 | 18/20 |
| exact-URL-8 | 127.93 | 158.52 | 104.54 | 1.07× | 1.46× | 14/20 | 17/20 |
| exact-Title-8 | 132.34 | 177.44 | 121.41 | 1.05× | 1.47× | 14/20 | 19/20 |
| exact-Referer-8 | 125.31 | 171.71 | 115.40 | 1.09× | 1.54× | 15/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.42 | 5.80 | 1.40 | 0.98× | 4.06× | 8/20 | 20/20 |
| exact-SearchPhrase-8 | 28.90 | 36.64 | 26.15 | 1.11× | 1.39× | 16/20 | 20/20 |
| self-many-exact | 30.37 | 40.84 | 30.16 | 0.95× | 1.28× | 7/20 | 19/20 |
| self-hot-exact | 8.74 | 17.95 | 9.44 | 0.93× | 1.83× | 1/20 | 20/20 |
| self-spread-exact | 8.90 | 18.51 | 10.07 | 0.93× | 1.85× | 3/20 | 20/20 |
| short-variable-exact | 3.75 | 4.53 | 3.81 | 0.98× | 1.21× | 9/20 | 17/20 |
| short-collisions-exact | 2.71 | 3.10 | 2.68 | 1.04× | 1.16× | 11/20 | 15/20 |
| equal-none-border-exact | 3.71 | 4.36 | 3.81 | 0.99× | 1.15× | 8/20 | 18/20 |
| equal-snappy-longer-exact | 7.45 | 10.44 | 7.36 | 1.00× | 1.38× | 10/20 | 20/20 |
| large-4-exact | 57.86 | 48.07 | 59.62 | 1.01× | 0.78× | 11/20 | 2/20 |
| large-17-exact | 380.28 | 201.19 | 329.07 | 1.19× | 0.58× | 17/20 | 2/20 |

[manyhelper48-a](manyhelper48-a.csv)

