### bank-peek versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 365.68 | 556.98 | 315.05 | 1.02× | 1.63× | 10/20 | 18/20 |
| Q13 phrase ranking | 316.26 | 562.99 | 303.32 | 1.04× | 1.59× | 11/20 | 16/20 |
| report-Q14-100 | 522.15 | 1282.72 | 509.85 | 0.93× | 2.58× | 7/20 | 20/20 |
| report-Q15-100 | 458.67 | 812.91 | 393.01 | 1.10× | 1.80× | 15/20 | 19/20 |
| phrases8 | 31.91 | 42.88 | 30.99 | 1.04× | 1.35× | 13/20 | 19/20 |
| top8 | 36.29 | 50.38 | 36.42 | 1.01× | 1.36× | 11/20 | 19/20 |
| report-Q14-8 | 52.03 | 90.08 | 49.39 | 0.99× | 1.71× | 7/20 | 20/20 |
| report-Q15-8 | 54.62 | 71.91 | 58.22 | 0.93× | 1.26× | 8/20 | 16/20 |
| Q37 URL ranking | 29.24 | 61.38 | 29.08 | 1.02× | 2.18× | 14/20 | 20/20 |
| Q38 Title ranking | 13.48 | 35.48 | 13.35 | 1.00× | 2.61× | 9/20 | 20/20 |
| exact-Title-8 | 134.42 | 197.26 | 143.66 | 0.96× | 1.41× | 7/20 | 20/20 |
| exact-URL-8 | 159.09 | 252.90 | 178.54 | 1.02× | 1.43× | 10/20 | 18/20 |
| exact-Referer-8 | 143.37 | 203.06 | 153.14 | 0.96× | 1.41× | 9/20 | 18/20 |
| self-many-exact | 33.25 | 44.30 | 32.44 | 1.03× | 1.35× | 13/20 | 19/20 |
| self-hot-group | 15.23 | 24.54 | 15.38 | 1.04× | 1.61× | 13/20 | 20/20 |
| self-many-group | 67.76 | 69.35 | 61.68 | 1.11× | 1.14× | 12/20 | 13/20 |
| self-spread-group | 14.97 | 21.95 | 14.88 | 1.01× | 1.50× | 11/20 | 19/20 |
| short-collisions-exact | 4.62 | 4.86 | 4.96 | 1.01× | 0.94× | 11/20 | 7/20 |
| short-be7-group | 3.67 | 5.59 | 3.79 | 0.98× | 1.38× | 9/20 | 18/20 |
| large-4-exact | 63.92 | 50.17 | 63.73 | 0.97× | 0.81× | 9/20 | 5/20 |
| large-8-exact | 166.76 | 104.54 | 140.59 | 1.13× | 0.71× | 16/20 | 2/20 |
| large-17-group | 453.86 | 299.69 | 400.67 | 1.21× | 0.79× | 15/20 | 3/20 |
| large-27-exact | 1071.58 | 376.95 | 895.35 | 1.18× | 0.42× | 14/20 | 0/20 |

[bank48-a](bank48-a.csv)

