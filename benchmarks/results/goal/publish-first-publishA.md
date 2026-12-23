### publish-first versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 257.12 | 454.28 | 257.61 | 0.97× | 1.69× | 9/20 | 18/20 |
| Q13 phrase ranking | 251.26 | 398.43 | 255.49 | 0.99× | 1.60× | 8/20 | 19/20 |
| report-Q15-100 | 357.03 | 574.07 | 368.10 | 0.99× | 1.60× | 10/20 | 16/20 |
| Q5 distinct users | 103.76 | 310.92 | 101.23 | 1.01× | 3.00× | 12/20 | 20/20 |
| phrases8 | 29.34 | 40.72 | 29.69 | 0.97× | 1.30× | 7/20 | 20/20 |
| top8 | 33.45 | 43.79 | 35.39 | 0.98× | 1.25× | 6/20 | 19/20 |
| exact-Title-8 | 131.04 | 174.09 | 128.69 | 1.01× | 1.33× | 12/20 | 17/20 |
| exact-URL-8 | 109.01 | 152.83 | 112.99 | 1.03× | 1.34× | 13/20 | 20/20 |
| exact-Referer-8 | 114.49 | 158.96 | 119.49 | 0.99× | 1.36× | 9/20 | 18/20 |
| exact-MobilePhoneModel-8 | 1.41 | 5.74 | 1.42 | 0.98× | 4.12× | 9/20 | 20/20 |
| self-hot-exact | 12.24 | 31.49 | 14.08 | 0.96× | 2.10× | 9/20 | 20/20 |
| self-many-exact | 33.96 | 42.77 | 33.30 | 1.02× | 1.27× | 13/20 | 18/20 |
| self-dict-exact | 2.48 | 5.10 | 2.50 | 1.02× | 2.12× | 12/20 | 20/20 |
| self-spread-exact | 8.84 | 18.99 | 8.72 | 1.01× | 2.08× | 14/20 | 20/20 |
| short-variable-exact | 4.24 | 4.81 | 4.25 | 1.00× | 1.09× | 10/20 | 16/20 |
| short-be2-exact | 2.18 | 4.54 | 2.02 | 1.04× | 2.30× | 14/20 | 20/20 |
| short-le3-exact | 1.56 | 3.66 | 1.58 | 0.99× | 2.32× | 9/20 | 20/20 |
| short-be16-exact | 4.84 | 4.11 | 4.86 | 0.99× | 0.85× | 9/20 | 1/20 |
| short-digits-exact | 2.68 | 3.95 | 2.79 | 0.99× | 1.43× | 9/20 | 18/20 |
| short-collisions-exact | 2.57 | 2.99 | 2.56 | 1.00× | 1.12× | 10/20 | 19/20 |
| equal-none-small-exact | 3.61 | 4.16 | 3.65 | 1.00× | 1.11× | 10/20 | 15/20 |
| equal-none-border-exact | 3.80 | 4.62 | 4.18 | 0.95× | 1.16× | 6/20 | 18/20 |
| equal-none-medium-exact | 4.74 | 6.45 | 4.74 | 1.01× | 1.37× | 11/20 | 20/20 |
| equal-none-longer-exact | 7.21 | 10.19 | 7.15 | 1.00× | 1.42× | 11/20 | 20/20 |
| equal-snappy-small-exact | 3.89 | 4.16 | 3.86 | 1.00× | 1.08× | 10/20 | 15/20 |
| equal-snappy-medium-exact | 4.59 | 5.54 | 4.74 | 0.96× | 1.14× | 7/20 | 18/20 |
| equal-snappy-longer-exact | 7.39 | 10.89 | 7.38 | 0.98× | 1.48× | 7/20 | 20/20 |
| large-4-exact | 51.53 | 41.35 | 53.69 | 1.04× | 0.78× | 12/20 | 1/20 |
| large-12-exact | 217.07 | 113.86 | 233.62 | 0.99× | 0.53× | 9/20 | 0/20 |
| large-17-exact | 373.51 | 207.43 | 391.17 | 1.00× | 0.54× | 10/20 | 1/20 |
| Q37 URL ranking | 26.97 | 57.74 | 27.73 | 0.99× | 2.11× | 9/20 | 20/20 |
| self-hot-group | 13.62 | 19.28 | 13.26 | 1.04× | 1.48× | 13/20 | 20/20 |
| self-spread-group | 14.33 | 21.11 | 14.29 | 1.01× | 1.55× | 12/20 | 20/20 |
| self-many-group | 44.80 | 41.85 | 45.19 | 0.99× | 0.92× | 9/20 | 4/20 |
| self-dict-group | 3.99 | 6.12 | 3.95 | 1.01× | 1.50× | 11/20 | 20/20 |

[publish48-a](publish48-a.csv)

