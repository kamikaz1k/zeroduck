### bank-fold versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 365.68 | 556.98 | 421.29 | 0.95× | 1.42× | 10/20 | 17/20 |
| Q13 phrase ranking | 316.26 | 562.99 | 326.36 | 0.90× | 1.72× | 8/20 | 20/20 |
| report-Q14-100 | 522.15 | 1282.72 | 545.71 | 0.96× | 2.36× | 10/20 | 20/20 |
| report-Q15-100 | 458.67 | 812.91 | 473.32 | 1.01× | 1.61× | 11/20 | 17/20 |
| phrases8 | 31.91 | 42.88 | 32.24 | 1.01× | 1.33× | 11/20 | 20/20 |
| top8 | 36.29 | 50.38 | 35.42 | 1.02× | 1.41× | 11/20 | 20/20 |
| report-Q14-8 | 52.03 | 90.08 | 51.53 | 0.96× | 1.69× | 9/20 | 20/20 |
| report-Q15-8 | 54.62 | 71.91 | 54.21 | 0.99× | 1.28× | 9/20 | 15/20 |
| Q37 URL ranking | 29.24 | 61.38 | 28.52 | 1.03× | 2.05× | 12/20 | 20/20 |
| Q38 Title ranking | 13.48 | 35.48 | 13.08 | 1.02× | 2.67× | 12/20 | 20/20 |
| exact-Title-8 | 134.42 | 197.26 | 132.56 | 0.99× | 1.47× | 9/20 | 18/20 |
| exact-URL-8 | 159.09 | 252.90 | 149.90 | 1.02× | 1.55× | 11/20 | 17/20 |
| exact-Referer-8 | 143.37 | 203.06 | 140.45 | 0.98× | 1.45× | 9/20 | 17/20 |
| self-many-exact | 33.25 | 44.30 | 33.78 | 1.02× | 1.27× | 12/20 | 19/20 |
| self-hot-group | 15.23 | 24.54 | 15.56 | 1.02× | 1.47× | 12/20 | 19/20 |
| self-many-group | 67.76 | 69.35 | 60.89 | 1.05× | 0.99× | 13/20 | 9/20 |
| self-spread-group | 14.97 | 21.95 | 14.51 | 1.02× | 1.46× | 12/20 | 19/20 |
| short-collisions-exact | 4.62 | 4.86 | 4.64 | 1.05× | 1.00× | 15/20 | 11/20 |
| short-be7-group | 3.67 | 5.59 | 3.90 | 0.94× | 1.40× | 5/20 | 19/20 |
| large-4-exact | 63.92 | 50.17 | 71.18 | 1.01× | 0.78× | 11/20 | 6/20 |
| large-8-exact | 166.76 | 104.54 | 154.62 | 1.06× | 0.66× | 14/20 | 2/20 |
| large-17-group | 453.86 | 299.69 | 384.09 | 1.24× | 0.78× | 15/20 | 5/20 |
| large-27-exact | 1071.58 | 376.95 | 818.43 | 1.21× | 0.44× | 16/20 | 1/20 |

[bank48-a](bank48-a.csv)

