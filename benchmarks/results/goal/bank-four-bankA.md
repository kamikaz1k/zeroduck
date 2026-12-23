### bank-four versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 365.68 | 556.98 | 351.77 | 1.04× | 1.46× | 11/20 | 17/20 |
| Q13 phrase ranking | 316.26 | 562.99 | 312.64 | 1.06× | 1.74× | 11/20 | 20/20 |
| report-Q14-100 | 522.15 | 1282.72 | 503.04 | 1.03× | 2.45× | 12/20 | 20/20 |
| report-Q15-100 | 458.67 | 812.91 | 438.65 | 1.07× | 1.75× | 14/20 | 18/20 |
| phrases8 | 31.91 | 42.88 | 32.00 | 1.04× | 1.38× | 15/20 | 20/20 |
| top8 | 36.29 | 50.38 | 37.71 | 0.98× | 1.40× | 8/20 | 18/20 |
| report-Q14-8 | 52.03 | 90.08 | 48.51 | 1.04× | 1.81× | 13/20 | 20/20 |
| report-Q15-8 | 54.62 | 71.91 | 53.28 | 1.00× | 1.31× | 10/20 | 17/20 |
| Q37 URL ranking | 29.24 | 61.38 | 28.76 | 1.07× | 2.14× | 14/20 | 20/20 |
| Q38 Title ranking | 13.48 | 35.48 | 13.53 | 0.98× | 2.68× | 8/20 | 20/20 |
| exact-Title-8 | 134.42 | 197.26 | 151.20 | 0.94× | 1.36× | 7/20 | 17/20 |
| exact-URL-8 | 159.09 | 252.90 | 152.06 | 1.02× | 1.61× | 14/20 | 17/20 |
| exact-Referer-8 | 143.37 | 203.06 | 137.21 | 0.97× | 1.52× | 9/20 | 18/20 |
| self-many-exact | 33.25 | 44.30 | 31.68 | 1.05× | 1.36× | 13/20 | 19/20 |
| self-hot-group | 15.23 | 24.54 | 15.30 | 1.02× | 1.46× | 12/20 | 19/20 |
| self-many-group | 67.76 | 69.35 | 71.67 | 1.06× | 0.99× | 12/20 | 9/20 |
| self-spread-group | 14.97 | 21.95 | 14.34 | 1.02× | 1.49× | 13/20 | 19/20 |
| short-collisions-exact | 4.62 | 4.86 | 4.98 | 0.97× | 0.94× | 9/20 | 7/20 |
| short-be7-group | 3.67 | 5.59 | 3.81 | 0.97× | 1.47× | 8/20 | 19/20 |
| large-4-exact | 63.92 | 50.17 | 65.77 | 1.01× | 0.82× | 10/20 | 3/20 |
| large-8-exact | 166.76 | 104.54 | 148.30 | 1.10× | 0.70× | 13/20 | 3/20 |
| large-17-group | 453.86 | 299.69 | 419.65 | 1.08× | 0.68× | 13/20 | 4/20 |
| large-27-exact | 1071.58 | 376.95 | 1048.87 | 1.02× | 0.41× | 12/20 | 0/20 |

[bank48-a](bank48-a.csv)

