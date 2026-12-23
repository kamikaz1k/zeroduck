### lend-soon versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 299.31 | 448.43 | 285.48 | 1.02× | 1.63× | 22/40 | 38/40 |
| phrases8 | 28.87 | 38.00 | 25.74 | 1.15× | 1.49× | 39/40 | 40/40 |
| exact-SearchPhrase-8 | 29.03 | 38.48 | 25.17 | 1.16× | 1.48× | 37/40 | 39/40 |
| exact-URL-8 | 112.23 | 155.54 | 98.67 | 1.14× | 1.51× | 32/40 | 38/40 |
| exact-Title-8 | 127.08 | 182.21 | 112.80 | 1.13× | 1.55× | 30/40 | 36/40 |
| exact-Referer-8 | 115.32 | 157.99 | 110.37 | 1.10× | 1.43× | 27/40 | 36/40 |
| exact-MobilePhoneModel-8 | 1.54 | 6.18 | 1.49 | 0.99× | 4.17× | 19/40 | 40/40 |
| self-many-exact | 32.90 | 41.90 | 31.62 | 1.01× | 1.28× | 21/40 | 37/40 |
| self-hot-exact | 9.03 | 18.75 | 8.95 | 1.00× | 2.09× | 19/40 | 40/40 |
| short-variable-exact | 3.85 | 4.65 | 3.89 | 1.00× | 1.15× | 20/40 | 33/40 |
| short-collisions-exact | 4.11 | 3.85 | 4.01 | 1.00× | 1.12× | 20/40 | 26/40 |
| equal-none-border-exact | 3.87 | 4.43 | 3.94 | 0.98× | 1.11× | 19/40 | 31/40 |
| equal-snappy-medium-exact | 4.89 | 5.88 | 5.05 | 1.00× | 1.21× | 18/40 | 35/40 |
| equal-snappy-longer-exact | 7.24 | 10.25 | 7.35 | 1.00× | 1.41× | 20/40 | 40/40 |
| large-4-exact | 54.25 | 41.11 | 55.13 | 1.01× | 0.77× | 23/40 | 3/40 |
| Q5 distinct users | 107.76 | 340.91 | 112.83 | 0.97× | 2.95× | 17/40 | 40/40 |
| Q13 phrase ranking | 299.76 | 510.75 | 289.35 | 1.02× | 1.78× | 22/40 | 40/40 |
| Q37 URL ranking | 28.12 | 61.39 | 29.40 | 0.99× | 2.12× | 16/40 | 39/40 |
| Q38 Title ranking | 15.56 | 40.58 | 15.73 | 0.99× | 2.60× | 19/40 | 40/40 |
| report-Q14-8 | 48.72 | 79.93 | 47.84 | 1.00× | 1.63× | 20/40 | 37/40 |
| report-Q15-8 | 49.68 | 60.62 | 50.85 | 1.01× | 1.18× | 21/40 | 34/40 |

[lend48-a](lend48-a.csv) · [lend48-b](lend48-b.csv)

