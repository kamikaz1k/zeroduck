### lend-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 299.31 | 448.43 | 272.75 | 1.06× | 1.67× | 23/40 | 36/40 |
| phrases8 | 28.87 | 38.00 | 25.38 | 1.15× | 1.48× | 39/40 | 40/40 |
| exact-SearchPhrase-8 | 29.03 | 38.48 | 25.36 | 1.16× | 1.45× | 32/40 | 39/40 |
| exact-URL-8 | 112.23 | 155.54 | 106.05 | 1.10× | 1.47× | 26/40 | 38/40 |
| exact-Title-8 | 127.08 | 182.21 | 115.99 | 1.13× | 1.59× | 29/40 | 38/40 |
| exact-Referer-8 | 115.32 | 157.99 | 108.36 | 1.10× | 1.53× | 30/40 | 40/40 |
| exact-MobilePhoneModel-8 | 1.54 | 6.18 | 1.56 | 0.97× | 3.95× | 17/40 | 40/40 |
| self-many-exact | 32.90 | 41.90 | 31.65 | 1.01× | 1.25× | 21/40 | 32/40 |
| self-hot-exact | 9.03 | 18.75 | 8.83 | 1.00× | 2.05× | 21/40 | 40/40 |
| short-variable-exact | 3.85 | 4.65 | 3.95 | 1.01× | 1.13× | 22/40 | 35/40 |
| short-collisions-exact | 4.11 | 3.85 | 3.74 | 1.02× | 1.11× | 26/40 | 26/40 |
| equal-none-border-exact | 3.87 | 4.43 | 3.78 | 1.02× | 1.15× | 21/40 | 39/40 |
| equal-snappy-medium-exact | 4.89 | 5.88 | 4.77 | 1.01× | 1.27× | 22/40 | 35/40 |
| equal-snappy-longer-exact | 7.24 | 10.25 | 7.30 | 1.00× | 1.40× | 20/40 | 40/40 |
| large-4-exact | 54.25 | 41.11 | 53.53 | 1.03× | 0.80× | 25/40 | 4/40 |
| Q5 distinct users | 107.76 | 340.91 | 108.68 | 0.98× | 2.97× | 18/40 | 40/40 |
| Q13 phrase ranking | 299.76 | 510.75 | 294.87 | 1.00× | 1.71× | 20/40 | 39/40 |
| Q37 URL ranking | 28.12 | 61.39 | 28.49 | 1.01× | 2.12× | 20/40 | 40/40 |
| Q38 Title ranking | 15.56 | 40.58 | 15.54 | 1.03× | 2.73× | 22/40 | 40/40 |
| report-Q14-8 | 48.72 | 79.93 | 49.02 | 1.01× | 1.62× | 22/40 | 37/40 |
| report-Q15-8 | 49.68 | 60.62 | 50.56 | 1.00× | 1.18× | 18/40 | 33/40 |

[lend48-a](lend48-a.csv) · [lend48-b](lend48-b.csv)

