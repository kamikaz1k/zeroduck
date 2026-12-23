### lend-pages versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 299.31 | 448.43 | 270.83 | 1.06× | 1.68× | 25/40 | 38/40 |
| phrases8 | 28.87 | 38.00 | 25.89 | 1.14× | 1.48× | 34/40 | 38/40 |
| exact-SearchPhrase-8 | 29.03 | 38.48 | 25.46 | 1.15× | 1.45× | 33/40 | 37/40 |
| exact-URL-8 | 112.23 | 155.54 | 99.99 | 1.15× | 1.49× | 28/40 | 38/40 |
| exact-Title-8 | 127.08 | 182.21 | 116.22 | 1.13× | 1.59× | 30/40 | 37/40 |
| exact-Referer-8 | 115.32 | 157.99 | 106.64 | 1.08× | 1.47× | 32/40 | 36/40 |
| exact-MobilePhoneModel-8 | 1.54 | 6.18 | 1.62 | 1.00× | 4.17× | 19/40 | 40/40 |
| self-many-exact | 32.90 | 41.90 | 31.54 | 1.01× | 1.31× | 21/40 | 38/40 |
| self-hot-exact | 9.03 | 18.75 | 8.81 | 1.00× | 2.07× | 18/40 | 39/40 |
| short-variable-exact | 3.85 | 4.65 | 3.91 | 1.02× | 1.18× | 23/40 | 39/40 |
| short-collisions-exact | 4.11 | 3.85 | 3.99 | 1.02× | 1.10× | 25/40 | 26/40 |
| equal-none-border-exact | 3.87 | 4.43 | 3.73 | 1.03× | 1.16× | 28/40 | 38/40 |
| equal-snappy-medium-exact | 4.89 | 5.88 | 4.79 | 0.97× | 1.20× | 18/40 | 32/40 |
| equal-snappy-longer-exact | 7.24 | 10.25 | 7.31 | 1.00× | 1.40× | 20/40 | 40/40 |
| large-4-exact | 54.25 | 41.11 | 54.86 | 0.99× | 0.77× | 16/40 | 3/40 |
| Q5 distinct users | 107.76 | 340.91 | 113.29 | 0.99× | 2.93× | 16/40 | 40/40 |
| Q13 phrase ranking | 299.76 | 510.75 | 282.84 | 1.03× | 1.84× | 25/40 | 38/40 |
| Q37 URL ranking | 28.12 | 61.39 | 27.99 | 1.00× | 2.14× | 20/40 | 40/40 |
| Q38 Title ranking | 15.56 | 40.58 | 15.54 | 1.01× | 2.71× | 21/40 | 40/40 |
| report-Q14-8 | 48.72 | 79.93 | 48.39 | 1.00× | 1.62× | 20/40 | 38/40 |
| report-Q15-8 | 49.68 | 60.62 | 50.61 | 0.99× | 1.20× | 16/40 | 33/40 |

[lend48-a](lend48-a.csv) · [lend48-b](lend48-b.csv)

