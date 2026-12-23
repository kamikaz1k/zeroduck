### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-17-exact | 422.56 | 250.75 | 453.65 | 1.05× | 0.59× | 11/20 | 0/20 |
| large-4-exact | 62.41 | 45.87 | 62.19 | 1.00× | 0.76× | 10/20 | 3/20 |
| equal-snappy-longer-exact | 7.33 | 9.90 | 7.31 | 1.01× | 1.36× | 12/20 | 20/20 |
| equal-none-border-exact | 4.03 | 4.96 | 4.18 | 0.92× | 1.20× | 7/20 | 15/20 |
| short-collisions-exact | 2.53 | 2.88 | 2.50 | 1.01× | 1.15× | 12/20 | 19/20 |
| short-variable-exact | 3.98 | 4.78 | 4.11 | 1.03× | 1.21× | 12/20 | 16/20 |
| self-spread-exact | 8.89 | 19.09 | 9.89 | 0.94× | 1.91× | 2/20 | 19/20 |
| self-hot-exact | 8.75 | 17.70 | 9.34 | 0.93× | 1.87× | 1/20 | 20/20 |
| self-many-exact | 31.13 | 41.50 | 30.22 | 0.97× | 1.28× | 8/20 | 19/20 |
| exact-SearchPhrase-8 | 30.29 | 44.93 | 32.04 | 0.99× | 1.35× | 9/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.54 | 6.15 | 1.45 | 1.06× | 4.14× | 13/20 | 20/20 |
| exact-Referer-8 | 121.85 | 183.30 | 132.61 | 0.97× | 1.37× | 6/20 | 20/20 |
| exact-Title-8 | 143.51 | 231.76 | 154.63 | 0.87× | 1.40× | 8/20 | 16/20 |
| exact-URL-8 | 119.65 | 172.25 | 114.64 | 1.03× | 1.46× | 13/20 | 20/20 |
| phrases8 | 29.55 | 41.30 | 30.30 | 0.99× | 1.42× | 7/20 | 20/20 |
| Q5 distinct users | 110.18 | 336.56 | 111.42 | 1.00× | 2.76× | 10/20 | 20/20 |
| report-Q15-100 | 366.91 | 615.76 | 369.22 | 1.03× | 1.66× | 13/20 | 20/20 |
| Q6 distinct phrases | 287.46 | 415.97 | 251.57 | 1.07× | 1.72× | 13/20 | 18/20 |

[manyhelper48-b](manyhelper48-b.csv)

