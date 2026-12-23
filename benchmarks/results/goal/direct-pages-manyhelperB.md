### direct-pages versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-17-exact | 422.56 | 250.75 | 338.54 | 1.18× | 0.74× | 17/20 | 3/20 |
| large-4-exact | 62.41 | 45.87 | 59.79 | 1.04× | 0.83× | 13/20 | 3/20 |
| equal-snappy-longer-exact | 7.33 | 9.90 | 7.27 | 1.02× | 1.38× | 13/20 | 20/20 |
| equal-none-border-exact | 4.03 | 4.96 | 4.35 | 0.96× | 1.23× | 8/20 | 16/20 |
| short-collisions-exact | 2.53 | 2.88 | 2.59 | 1.00× | 1.11× | 10/20 | 17/20 |
| short-variable-exact | 3.98 | 4.78 | 3.98 | 1.03× | 1.21× | 13/20 | 18/20 |
| self-spread-exact | 8.89 | 19.09 | 9.67 | 0.92× | 1.95× | 2/20 | 20/20 |
| self-hot-exact | 8.75 | 17.70 | 9.41 | 0.94× | 1.86× | 2/20 | 20/20 |
| self-many-exact | 31.13 | 41.50 | 32.12 | 0.96× | 1.25× | 5/20 | 17/20 |
| exact-SearchPhrase-8 | 30.29 | 44.93 | 27.68 | 1.14× | 1.55× | 15/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.54 | 6.15 | 1.45 | 1.03× | 4.15× | 13/20 | 20/20 |
| exact-Referer-8 | 121.85 | 183.30 | 113.96 | 1.10× | 1.42× | 15/20 | 17/20 |
| exact-Title-8 | 143.51 | 231.76 | 137.87 | 1.02× | 1.62× | 12/20 | 19/20 |
| exact-URL-8 | 119.65 | 172.25 | 101.25 | 1.13× | 1.52× | 15/20 | 18/20 |
| phrases8 | 29.55 | 41.30 | 28.03 | 1.08× | 1.52× | 12/20 | 17/20 |
| Q5 distinct users | 110.18 | 336.56 | 114.30 | 0.94× | 2.99× | 9/20 | 20/20 |
| report-Q15-100 | 366.91 | 615.76 | 358.33 | 1.04× | 1.67× | 12/20 | 19/20 |
| Q6 distinct phrases | 287.46 | 415.97 | 255.08 | 1.04× | 1.66× | 12/20 | 18/20 |

[manyhelper48-b](manyhelper48-b.csv)

