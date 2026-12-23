### direct-lend versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-17-exact | 422.56 | 250.75 | 364.18 | 1.18× | 0.71× | 16/20 | 3/20 |
| large-4-exact | 62.41 | 45.87 | 61.35 | 1.06× | 0.79× | 15/20 | 2/20 |
| equal-snappy-longer-exact | 7.33 | 9.90 | 7.47 | 0.99× | 1.37× | 8/20 | 20/20 |
| equal-none-border-exact | 4.03 | 4.96 | 4.27 | 0.97× | 1.17× | 9/20 | 18/20 |
| short-collisions-exact | 2.53 | 2.88 | 2.50 | 1.00× | 1.16× | 10/20 | 20/20 |
| short-variable-exact | 3.98 | 4.78 | 3.98 | 1.05× | 1.19× | 14/20 | 16/20 |
| self-spread-exact | 8.89 | 19.09 | 9.76 | 0.92× | 1.93× | 2/20 | 20/20 |
| self-hot-exact | 8.75 | 17.70 | 9.34 | 0.94× | 1.89× | 1/20 | 20/20 |
| self-many-exact | 31.13 | 41.50 | 31.95 | 0.96× | 1.30× | 8/20 | 18/20 |
| exact-SearchPhrase-8 | 30.29 | 44.93 | 30.19 | 1.12× | 1.43× | 14/20 | 18/20 |
| exact-MobilePhoneModel-8 | 1.54 | 6.15 | 1.48 | 1.06× | 4.00× | 11/20 | 20/20 |
| exact-Referer-8 | 121.85 | 183.30 | 111.03 | 1.06× | 1.52× | 13/20 | 19/20 |
| exact-Title-8 | 143.51 | 231.76 | 137.79 | 0.98× | 1.51× | 10/20 | 17/20 |
| exact-URL-8 | 119.65 | 172.25 | 115.94 | 1.07× | 1.48× | 13/20 | 17/20 |
| phrases8 | 29.55 | 41.30 | 27.40 | 1.14× | 1.53× | 15/20 | 19/20 |
| Q5 distinct users | 110.18 | 336.56 | 107.63 | 1.02× | 2.98× | 14/20 | 20/20 |
| report-Q15-100 | 366.91 | 615.76 | 377.50 | 1.01× | 1.66× | 11/20 | 19/20 |
| Q6 distinct phrases | 287.46 | 415.97 | 249.78 | 1.11× | 1.69× | 15/20 | 19/20 |

[manyhelper48-b](manyhelper48-b.csv)

