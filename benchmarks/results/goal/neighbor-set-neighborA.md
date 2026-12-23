### neighbor-set versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 337.43 | 540.80 | 364.66 | 0.95× | 1.61× | 9/20 | 18/20 |
| Q13 phrase ranking | 302.90 | 522.65 | 331.42 | 0.93× | 1.54× | 6/20 | 18/20 |
| phrases8 | 30.98 | 42.64 | 31.67 | 1.03× | 1.34× | 12/20 | 18/20 |
| top8 | 38.71 | 57.73 | 41.39 | 0.99× | 1.34× | 10/20 | 19/20 |
| exact-Title-8 | 142.96 | 219.51 | 150.06 | 1.00× | 1.50× | 10/20 | 16/20 |
| exact-URL-8 | 136.89 | 175.83 | 133.37 | 0.99× | 1.38× | 10/20 | 17/20 |
| exact-Referer-8 | 139.79 | 178.21 | 131.32 | 0.98× | 1.39× | 9/20 | 17/20 |
| exact-MobilePhoneModel-8 | 1.65 | 6.98 | 1.63 | 1.00× | 4.12× | 10/20 | 20/20 |
| self-hot-exact | 10.08 | 22.51 | 8.42 | 1.30× | 2.74× | 20/20 | 19/20 |
| self-hot-group | 14.77 | 22.16 | 15.19 | 0.98× | 1.43× | 5/20 | 20/20 |
| self-many-exact | 36.16 | 48.58 | 42.49 | 0.99× | 1.16× | 10/20 | 16/20 |
| self-many-group | 59.34 | 61.17 | 63.01 | 0.97× | 1.00× | 9/20 | 10/20 |
| self-spread-exact | 9.58 | 20.39 | 13.05 | 0.73× | 1.50× | 2/20 | 20/20 |
| self-spread-group | 14.52 | 22.74 | 15.49 | 0.96× | 1.54× | 6/20 | 19/20 |
| self-dict-exact | 2.67 | 5.51 | 2.69 | 1.00× | 2.02× | 10/20 | 19/20 |
| self-dict-group | 4.38 | 6.47 | 4.31 | 0.99× | 1.53× | 8/20 | 19/20 |
| short-collisions-exact | 3.73 | 3.73 | 3.88 | 1.01× | 0.99× | 11/20 | 8/20 |
| short-variable-exact | 4.42 | 5.33 | 4.27 | 1.03× | 1.21× | 12/20 | 16/20 |
| short-be3-exact | 2.01 | 4.20 | 1.97 | 1.03× | 2.13× | 11/20 | 20/20 |
| short-digits-exact | 3.04 | 4.31 | 2.93 | 1.02× | 1.45× | 11/20 | 19/20 |
| large-4-exact | 68.81 | 54.86 | 67.92 | 0.97× | 0.76× | 8/20 | 5/20 |
| large-17-group | 481.07 | 257.63 | 509.53 | 0.99× | 0.53× | 10/20 | 2/20 |
| large-27-exact | 1056.97 | 449.62 | 1010.69 | 0.99× | 0.47× | 9/20 | 1/20 |
| report-Q14-8 | 52.18 | 84.94 | 51.61 | 1.01× | 1.71× | 11/20 | 20/20 |
| report-Q15-8 | 49.01 | 60.87 | 50.54 | 0.97× | 1.18× | 7/20 | 18/20 |
| Q37 URL ranking | 30.16 | 63.06 | 28.47 | 1.02× | 2.14× | 12/20 | 20/20 |
| Q38 Title ranking | 13.28 | 35.52 | 13.27 | 1.00× | 2.65× | 10/20 | 20/20 |
| equal-none-small-exact | 3.96 | 4.08 | 4.01 | 0.99× | 1.04× | 8/20 | 13/20 |
| equal-none-small-group | 5.46 | 4.78 | 5.60 | 0.96× | 0.83× | 8/20 | 3/20 |
| equal-none-border-exact | 4.30 | 5.33 | 4.56 | 0.93× | 1.17× | 5/20 | 14/20 |
| equal-none-border-group | 6.85 | 6.02 | 6.76 | 1.01× | 0.86× | 11/20 | 2/20 |
| equal-none-medium-exact | 5.06 | 6.28 | 5.14 | 1.00× | 1.20× | 10/20 | 19/20 |
| equal-none-medium-group | 7.34 | 6.86 | 7.34 | 0.98× | 0.91× | 7/20 | 3/20 |
| equal-none-longer-exact | 8.09 | 11.72 | 8.37 | 0.97× | 1.40× | 7/20 | 19/20 |
| equal-none-longer-group | 9.29 | 11.67 | 9.46 | 1.00× | 1.21× | 10/20 | 20/20 |
| equal-snappy-small-exact | 4.19 | 4.25 | 4.17 | 1.00× | 1.03× | 10/20 | 11/20 |
| equal-snappy-small-group | 5.60 | 4.87 | 5.61 | 0.99× | 0.86× | 10/20 | 2/20 |
| equal-snappy-border-exact | 5.80 | 6.15 | 5.00 | 1.06× | 1.11× | 12/20 | 14/20 |
| equal-snappy-border-group | 6.60 | 5.34 | 6.48 | 1.00× | 0.79× | 10/20 | 0/20 |
| equal-snappy-medium-exact | 5.73 | 6.05 | 5.55 | 0.97× | 1.10× | 9/20 | 14/20 |
| equal-snappy-medium-group | 7.39 | 6.72 | 7.29 | 1.02× | 0.94× | 12/20 | 8/20 |
| equal-snappy-longer-exact | 9.09 | 13.30 | 8.89 | 0.98× | 1.39× | 8/20 | 20/20 |
| equal-snappy-longer-group | 10.31 | 12.65 | 10.13 | 1.00× | 1.18× | 9/20 | 17/20 |

[neighbor48-a](neighbor48-a.csv)

