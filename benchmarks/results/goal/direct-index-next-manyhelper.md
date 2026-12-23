### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 293.18 | 449.21 | 259.08 | 1.06× | 1.72× | 23/40 | 35/40 |
| report-Q15-100 | 378.52 | 633.04 | 374.59 | 1.04× | 1.62× | 25/40 | 40/40 |
| Q5 distinct users | 109.92 | 355.11 | 113.73 | 0.99× | 2.94× | 17/40 | 40/40 |
| phrases8 | 29.50 | 40.79 | 29.81 | 0.99× | 1.34× | 15/40 | 39/40 |
| exact-URL-8 | 120.76 | 169.01 | 118.03 | 1.00× | 1.31× | 20/40 | 36/40 |
| exact-Title-8 | 134.54 | 205.06 | 133.18 | 0.97× | 1.41× | 17/40 | 35/40 |
| exact-Referer-8 | 125.17 | 181.18 | 116.28 | 0.99× | 1.39× | 19/40 | 40/40 |
| exact-MobilePhoneModel-8 | 1.45 | 5.92 | 1.45 | 1.04× | 4.15× | 22/40 | 40/40 |
| exact-SearchPhrase-8 | 29.08 | 39.42 | 29.82 | 0.99× | 1.26× | 15/40 | 39/40 |
| self-many-exact | 30.94 | 40.84 | 31.89 | 0.95× | 1.27× | 13/40 | 36/40 |
| self-hot-exact | 8.74 | 17.71 | 9.41 | 0.93× | 1.82× | 3/40 | 40/40 |
| self-spread-exact | 8.89 | 18.75 | 9.96 | 0.93× | 1.86× | 4/40 | 39/40 |
| short-variable-exact | 3.85 | 4.63 | 3.98 | 0.99× | 1.15× | 19/40 | 35/40 |
| short-collisions-exact | 2.57 | 3.04 | 2.53 | 1.03× | 1.12× | 27/40 | 34/40 |
| equal-none-border-exact | 3.82 | 4.64 | 4.01 | 0.94× | 1.13× | 14/40 | 34/40 |
| equal-snappy-longer-exact | 7.38 | 10.25 | 7.27 | 1.01× | 1.37× | 24/40 | 40/40 |
| large-4-exact | 61.46 | 46.51 | 61.36 | 1.00× | 0.80× | 20/40 | 7/40 |
| large-17-exact | 409.25 | 241.39 | 367.62 | 1.10× | 0.60× | 26/40 | 1/40 |

[manyhelper48-a](manyhelper48-a.csv) · [manyhelper48-b](manyhelper48-b.csv)

