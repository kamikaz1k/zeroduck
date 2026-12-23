### exact-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 252.19 | 409.15 | 253.58 | 1.03× | 1.64× | 11/20 | 20/20 |
| Q13 phrase ranking | 266.64 | 401.86 | 261.30 | 1.00× | 1.53× | 9/20 | 20/20 |
| report-Q15-100 | 359.40 | 605.58 | 386.72 | 0.94× | 1.54× | 6/20 | 18/20 |
| Q5 distinct users | 108.18 | 309.02 | 107.90 | 1.00× | 2.85× | 10/20 | 20/20 |
| phrases8 | 28.40 | 36.78 | 27.47 | 1.04× | 1.34× | 15/20 | 20/20 |
| top8 | 32.56 | 39.87 | 32.69 | 0.99× | 1.21× | 9/20 | 20/20 |
| exact-Title-8 | 123.23 | 174.85 | 123.02 | 1.00× | 1.43× | 10/20 | 19/20 |
| exact-URL-8 | 123.01 | 180.85 | 120.29 | 1.06× | 1.48× | 11/20 | 19/20 |
| exact-Referer-8 | 128.75 | 154.73 | 116.38 | 1.03× | 1.33× | 13/20 | 18/20 |
| exact-MobilePhoneModel-8 | 1.45 | 6.38 | 1.46 | 1.00× | 4.25× | 11/20 | 20/20 |
| self-hot-exact | 8.80 | 19.24 | 9.10 | 1.00× | 2.09× | 10/20 | 20/20 |
| self-many-exact | 30.17 | 37.08 | 29.26 | 0.99× | 1.25× | 9/20 | 17/20 |
| self-dict-exact | 2.50 | 5.32 | 2.58 | 0.98× | 2.14× | 9/20 | 20/20 |
| self-spread-exact | 8.70 | 17.99 | 8.70 | 1.00× | 2.06× | 9/20 | 20/20 |
| short-variable-exact | 4.23 | 4.91 | 4.03 | 1.04× | 1.23× | 12/20 | 18/20 |
| short-be2-exact | 1.57 | 4.00 | 1.71 | 1.00× | 2.35× | 10/20 | 20/20 |
| short-le3-exact | 1.70 | 4.07 | 1.65 | 1.02× | 2.43× | 11/20 | 20/20 |
| short-be16-exact | 4.97 | 4.18 | 4.81 | 1.04× | 0.88× | 13/20 | 2/20 |
| short-digits-exact | 2.54 | 3.85 | 2.68 | 0.94× | 1.42× | 6/20 | 19/20 |
| short-collisions-exact | 2.58 | 2.97 | 2.59 | 1.01× | 1.14× | 11/20 | 18/20 |
| equal-none-small-exact | 3.61 | 3.96 | 3.69 | 1.02× | 1.07× | 11/20 | 17/20 |
| equal-none-border-exact | 3.81 | 4.30 | 3.84 | 0.97× | 1.12× | 9/20 | 15/20 |
| equal-none-medium-exact | 4.75 | 5.75 | 4.58 | 1.06× | 1.26× | 11/20 | 19/20 |
| equal-none-longer-exact | 7.05 | 10.00 | 7.03 | 0.99× | 1.41× | 6/20 | 20/20 |
| equal-snappy-small-exact | 3.85 | 4.38 | 4.14 | 1.02× | 1.09× | 11/20 | 14/20 |
| equal-snappy-medium-exact | 5.27 | 6.43 | 5.23 | 1.02× | 1.23× | 12/20 | 15/20 |
| equal-snappy-longer-exact | 7.34 | 10.77 | 7.55 | 0.98× | 1.41× | 9/20 | 20/20 |
| large-4-exact | 52.55 | 40.54 | 50.61 | 1.04× | 0.78× | 15/20 | 2/20 |
| large-12-exact | 259.49 | 131.89 | 228.51 | 1.07× | 0.57× | 12/20 | 1/20 |
| large-17-exact | 381.53 | 203.84 | 388.43 | 0.98× | 0.51× | 10/20 | 0/20 |
| Q37 URL ranking | 27.66 | 60.98 | 27.86 | 0.99× | 2.21× | 9/20 | 20/20 |

[marker48-a](marker48-a.csv)

