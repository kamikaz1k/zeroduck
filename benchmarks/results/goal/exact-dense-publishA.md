### exact-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 257.12 | 454.28 | 251.62 | 1.02× | 1.70× | 11/20 | 20/20 |
| Q13 phrase ranking | 251.26 | 398.43 | 261.26 | 0.96× | 1.54× | 8/20 | 18/20 |
| report-Q15-100 | 357.03 | 574.07 | 366.87 | 0.99× | 1.57× | 6/20 | 19/20 |
| Q5 distinct users | 103.76 | 310.92 | 102.30 | 1.00× | 2.96× | 9/20 | 20/20 |
| phrases8 | 29.34 | 40.72 | 28.43 | 1.03× | 1.34× | 15/20 | 20/20 |
| top8 | 33.45 | 43.79 | 33.96 | 0.98× | 1.24× | 7/20 | 19/20 |
| exact-Title-8 | 131.04 | 174.09 | 126.28 | 1.03× | 1.44× | 12/20 | 18/20 |
| exact-URL-8 | 109.01 | 152.83 | 109.84 | 1.02× | 1.37× | 14/20 | 20/20 |
| exact-Referer-8 | 114.49 | 158.96 | 107.37 | 1.04× | 1.40× | 14/20 | 18/20 |
| exact-MobilePhoneModel-8 | 1.41 | 5.74 | 1.44 | 0.92× | 4.05× | 7/20 | 20/20 |
| self-hot-exact | 12.24 | 31.49 | 13.01 | 0.97× | 2.74× | 9/20 | 20/20 |
| self-many-exact | 33.96 | 42.77 | 30.78 | 1.13× | 1.39× | 16/20 | 18/20 |
| self-dict-exact | 2.48 | 5.10 | 2.39 | 1.00× | 2.15× | 9/20 | 20/20 |
| self-spread-exact | 8.84 | 18.99 | 8.87 | 1.01× | 2.06× | 13/20 | 20/20 |
| short-variable-exact | 4.24 | 4.81 | 4.18 | 0.98× | 1.14× | 9/20 | 15/20 |
| short-be2-exact | 2.18 | 4.54 | 2.00 | 1.03× | 2.33× | 11/20 | 20/20 |
| short-le3-exact | 1.56 | 3.66 | 1.58 | 1.03× | 2.35× | 10/20 | 20/20 |
| short-be16-exact | 4.84 | 4.11 | 4.84 | 1.00× | 0.85× | 10/20 | 3/20 |
| short-digits-exact | 2.68 | 3.95 | 2.86 | 0.96× | 1.40× | 9/20 | 20/20 |
| short-collisions-exact | 2.57 | 2.99 | 2.52 | 1.03× | 1.20× | 13/20 | 18/20 |
| equal-none-small-exact | 3.61 | 4.16 | 3.69 | 0.97× | 1.08× | 8/20 | 15/20 |
| equal-none-border-exact | 3.80 | 4.62 | 3.94 | 0.97× | 1.18× | 7/20 | 18/20 |
| equal-none-medium-exact | 4.74 | 6.45 | 4.78 | 1.02× | 1.31× | 11/20 | 18/20 |
| equal-none-longer-exact | 7.21 | 10.19 | 7.02 | 1.00× | 1.44× | 9/20 | 20/20 |
| equal-snappy-small-exact | 3.89 | 4.16 | 3.77 | 1.02× | 1.07× | 12/20 | 17/20 |
| equal-snappy-medium-exact | 4.59 | 5.54 | 4.60 | 0.99× | 1.14× | 8/20 | 20/20 |
| equal-snappy-longer-exact | 7.39 | 10.89 | 7.51 | 0.99× | 1.44× | 8/20 | 20/20 |
| large-4-exact | 51.53 | 41.35 | 46.84 | 1.13× | 0.86× | 18/20 | 4/20 |
| large-12-exact | 217.07 | 113.86 | 199.52 | 1.07× | 0.57× | 13/20 | 0/20 |
| large-17-exact | 373.51 | 207.43 | 330.65 | 1.07× | 0.59× | 14/20 | 1/20 |
| Q37 URL ranking | 26.97 | 57.74 | 27.12 | 1.00× | 2.09× | 10/20 | 20/20 |
| self-hot-group | 13.62 | 19.28 | 13.55 | 0.98× | 1.41× | 6/20 | 20/20 |
| self-spread-group | 14.33 | 21.11 | 14.34 | 0.97× | 1.47× | 6/20 | 20/20 |
| self-many-group | 44.80 | 41.85 | 44.98 | 1.01× | 0.93× | 12/20 | 4/20 |
| self-dict-group | 3.99 | 6.12 | 3.92 | 1.00× | 1.50× | 10/20 | 20/20 |

[publish48-a](publish48-a.csv)

