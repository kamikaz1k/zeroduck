### neighbor-all versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 337.43 | 540.80 | 315.78 | 1.01× | 1.51× | 10/20 | 18/20 |
| Q13 phrase ranking | 302.90 | 522.65 | 345.28 | 0.95× | 1.65× | 8/20 | 18/20 |
| phrases8 | 30.98 | 42.64 | 31.44 | 1.00× | 1.37× | 10/20 | 18/20 |
| top8 | 38.71 | 57.73 | 38.27 | 1.06× | 1.34× | 15/20 | 20/20 |
| exact-Title-8 | 142.96 | 219.51 | 154.34 | 1.05× | 1.36× | 12/20 | 19/20 |
| exact-URL-8 | 136.89 | 175.83 | 151.40 | 0.94× | 1.35× | 8/20 | 16/20 |
| exact-Referer-8 | 139.79 | 178.21 | 127.11 | 1.05× | 1.38× | 13/20 | 18/20 |
| exact-MobilePhoneModel-8 | 1.65 | 6.98 | 1.68 | 1.05× | 4.18× | 13/20 | 20/20 |
| self-hot-exact | 10.08 | 22.51 | 8.12 | 1.32× | 2.72× | 20/20 | 20/20 |
| self-hot-group | 14.77 | 22.16 | 10.12 | 1.48× | 2.20× | 19/20 | 20/20 |
| self-many-exact | 36.16 | 48.58 | 38.08 | 0.91× | 1.23× | 6/20 | 15/20 |
| self-many-group | 59.34 | 61.17 | 67.49 | 0.91× | 0.92× | 5/20 | 8/20 |
| self-spread-exact | 9.58 | 20.39 | 13.42 | 0.71× | 1.42× | 0/20 | 20/20 |
| self-spread-group | 14.52 | 22.74 | 18.87 | 0.77× | 1.23× | 1/20 | 19/20 |
| self-dict-exact | 2.67 | 5.51 | 2.68 | 0.99× | 2.00× | 9/20 | 20/20 |
| self-dict-group | 4.38 | 6.47 | 4.14 | 1.06× | 1.52× | 12/20 | 20/20 |
| short-collisions-exact | 3.73 | 3.73 | 3.79 | 1.02× | 1.02× | 12/20 | 11/20 |
| short-variable-exact | 4.42 | 5.33 | 4.55 | 0.98× | 1.16× | 7/20 | 16/20 |
| short-be3-exact | 2.01 | 4.20 | 1.95 | 1.03× | 2.08× | 10/20 | 20/20 |
| short-digits-exact | 3.04 | 4.31 | 3.06 | 1.00× | 1.41× | 9/20 | 20/20 |
| large-4-exact | 68.81 | 54.86 | 67.61 | 0.98× | 0.78× | 8/20 | 3/20 |
| large-17-group | 481.07 | 257.63 | 510.87 | 0.94× | 0.49× | 8/20 | 3/20 |
| large-27-exact | 1056.97 | 449.62 | 1147.06 | 0.89× | 0.34× | 7/20 | 0/20 |
| report-Q14-8 | 52.18 | 84.94 | 49.76 | 1.01× | 1.70× | 11/20 | 19/20 |
| report-Q15-8 | 49.01 | 60.87 | 50.69 | 0.98× | 1.18× | 5/20 | 19/20 |
| Q37 URL ranking | 30.16 | 63.06 | 29.46 | 1.03× | 2.12× | 13/20 | 20/20 |
| Q38 Title ranking | 13.28 | 35.52 | 13.64 | 0.98× | 2.64× | 10/20 | 20/20 |
| equal-none-small-exact | 3.96 | 4.08 | 4.06 | 1.01× | 1.02× | 10/20 | 10/20 |
| equal-none-small-group | 5.46 | 4.78 | 5.41 | 0.97× | 0.85× | 9/20 | 3/20 |
| equal-none-border-exact | 4.30 | 5.33 | 4.54 | 0.95× | 1.18× | 6/20 | 15/20 |
| equal-none-border-group | 6.85 | 6.02 | 6.84 | 1.01× | 0.84× | 12/20 | 5/20 |
| equal-none-medium-exact | 5.06 | 6.28 | 4.95 | 1.01× | 1.25× | 11/20 | 17/20 |
| equal-none-medium-group | 7.34 | 6.86 | 7.38 | 0.99× | 0.95× | 9/20 | 2/20 |
| equal-none-longer-exact | 8.09 | 11.72 | 8.15 | 0.91× | 1.43× | 7/20 | 17/20 |
| equal-none-longer-group | 9.29 | 11.67 | 9.44 | 1.01× | 1.25× | 10/20 | 20/20 |
| equal-snappy-small-exact | 4.19 | 4.25 | 4.26 | 0.99× | 0.98× | 8/20 | 9/20 |
| equal-snappy-small-group | 5.60 | 4.87 | 5.59 | 1.00× | 0.85× | 10/20 | 3/20 |
| equal-snappy-border-exact | 5.80 | 6.15 | 5.45 | 1.02× | 1.17× | 11/20 | 16/20 |
| equal-snappy-border-group | 6.60 | 5.34 | 6.68 | 0.99× | 0.78× | 9/20 | 1/20 |
| equal-snappy-medium-exact | 5.73 | 6.05 | 5.37 | 1.04× | 1.14× | 13/20 | 17/20 |
| equal-snappy-medium-group | 7.39 | 6.72 | 7.29 | 1.00× | 0.89× | 10/20 | 5/20 |
| equal-snappy-longer-exact | 9.09 | 13.30 | 9.07 | 0.98× | 1.39× | 9/20 | 18/20 |
| equal-snappy-longer-group | 10.31 | 12.65 | 10.19 | 1.02× | 1.18× | 11/20 | 18/20 |

[neighbor48-a](neighbor48-a.csv)

