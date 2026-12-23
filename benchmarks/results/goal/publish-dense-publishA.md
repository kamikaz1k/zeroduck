### publish-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 257.12 | 454.28 | 253.44 | 1.00× | 1.67× | 11/20 | 19/20 |
| Q13 phrase ranking | 251.26 | 398.43 | 254.49 | 0.97× | 1.54× | 9/20 | 20/20 |
| report-Q15-100 | 357.03 | 574.07 | 362.10 | 0.98× | 1.50× | 10/20 | 18/20 |
| Q5 distinct users | 103.76 | 310.92 | 102.61 | 1.00× | 2.89× | 10/20 | 20/20 |
| phrases8 | 29.34 | 40.72 | 27.86 | 1.05× | 1.39× | 18/20 | 20/20 |
| top8 | 33.45 | 43.79 | 34.74 | 0.96× | 1.22× | 5/20 | 18/20 |
| exact-Title-8 | 131.04 | 174.09 | 128.40 | 1.00× | 1.38× | 10/20 | 16/20 |
| exact-URL-8 | 109.01 | 152.83 | 108.83 | 1.03× | 1.39× | 14/20 | 20/20 |
| exact-Referer-8 | 114.49 | 158.96 | 107.97 | 1.06× | 1.40× | 15/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.41 | 5.74 | 1.35 | 1.00× | 4.10× | 10/20 | 20/20 |
| self-hot-exact | 12.24 | 31.49 | 14.83 | 0.84× | 2.09× | 6/20 | 20/20 |
| self-many-exact | 33.96 | 42.77 | 29.16 | 1.15× | 1.47× | 17/20 | 20/20 |
| self-dict-exact | 2.48 | 5.10 | 2.46 | 1.02× | 2.08× | 13/20 | 20/20 |
| self-spread-exact | 8.84 | 18.99 | 9.19 | 0.99× | 2.01× | 7/20 | 20/20 |
| short-variable-exact | 4.24 | 4.81 | 4.40 | 0.93× | 1.09× | 7/20 | 14/20 |
| short-be2-exact | 2.18 | 4.54 | 1.95 | 1.06× | 2.43× | 14/20 | 20/20 |
| short-le3-exact | 1.56 | 3.66 | 1.52 | 1.04× | 2.41× | 14/20 | 20/20 |
| short-be16-exact | 4.84 | 4.11 | 4.73 | 1.01× | 0.89× | 12/20 | 1/20 |
| short-digits-exact | 2.68 | 3.95 | 2.68 | 0.98× | 1.45× | 6/20 | 20/20 |
| short-collisions-exact | 2.57 | 2.99 | 2.55 | 1.02× | 1.18× | 12/20 | 20/20 |
| equal-none-small-exact | 3.61 | 4.16 | 3.69 | 0.98× | 1.10× | 5/20 | 15/20 |
| equal-none-border-exact | 3.80 | 4.62 | 3.83 | 0.98× | 1.21× | 7/20 | 20/20 |
| equal-none-medium-exact | 4.74 | 6.45 | 4.87 | 0.99× | 1.31× | 10/20 | 16/20 |
| equal-none-longer-exact | 7.21 | 10.19 | 7.00 | 1.02× | 1.44× | 14/20 | 20/20 |
| equal-snappy-small-exact | 3.89 | 4.16 | 3.77 | 0.99× | 1.08× | 9/20 | 15/20 |
| equal-snappy-medium-exact | 4.59 | 5.54 | 4.68 | 0.97× | 1.16× | 8/20 | 19/20 |
| equal-snappy-longer-exact | 7.39 | 10.89 | 7.45 | 0.98× | 1.44× | 7/20 | 19/20 |
| large-4-exact | 51.53 | 41.35 | 43.22 | 1.22× | 0.90× | 20/20 | 4/20 |
| large-12-exact | 217.07 | 113.86 | 193.37 | 1.16× | 0.60× | 16/20 | 0/20 |
| large-17-exact | 373.51 | 207.43 | 325.25 | 1.11× | 0.59× | 16/20 | 1/20 |
| Q37 URL ranking | 26.97 | 57.74 | 27.17 | 1.01× | 2.10× | 11/20 | 20/20 |
| self-hot-group | 13.62 | 19.28 | 13.48 | 1.00× | 1.45× | 11/20 | 20/20 |
| self-spread-group | 14.33 | 21.11 | 13.32 | 0.99× | 1.45× | 9/20 | 20/20 |
| self-many-group | 44.80 | 41.85 | 45.85 | 0.99× | 0.91× | 9/20 | 5/20 |
| self-dict-group | 3.99 | 6.12 | 4.07 | 1.00× | 1.48× | 10/20 | 20/20 |

[publish48-a](publish48-a.csv)

