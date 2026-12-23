### exact-slim versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 252.19 | 409.15 | 242.19 | 1.01× | 1.64× | 11/20 | 19/20 |
| Q13 phrase ranking | 266.64 | 401.86 | 255.00 | 1.01× | 1.56× | 12/20 | 18/20 |
| report-Q15-100 | 359.40 | 605.58 | 360.23 | 0.98× | 1.61× | 8/20 | 18/20 |
| Q5 distinct users | 108.18 | 309.02 | 108.23 | 1.04× | 2.92× | 13/20 | 20/20 |
| phrases8 | 28.40 | 36.78 | 27.88 | 1.02× | 1.31× | 17/20 | 20/20 |
| top8 | 32.56 | 39.87 | 32.70 | 0.99× | 1.21× | 8/20 | 19/20 |
| exact-Title-8 | 123.23 | 174.85 | 131.86 | 0.97× | 1.34× | 9/20 | 19/20 |
| exact-URL-8 | 123.01 | 180.85 | 129.44 | 0.99× | 1.35× | 10/20 | 16/20 |
| exact-Referer-8 | 128.75 | 154.73 | 124.55 | 1.00× | 1.25× | 10/20 | 17/20 |
| exact-MobilePhoneModel-8 | 1.45 | 6.38 | 1.45 | 0.97× | 4.16× | 7/20 | 20/20 |
| self-hot-exact | 8.80 | 19.24 | 9.36 | 1.00× | 2.05× | 11/20 | 20/20 |
| self-many-exact | 30.17 | 37.08 | 30.84 | 0.97× | 1.24× | 8/20 | 17/20 |
| self-dict-exact | 2.50 | 5.32 | 2.59 | 1.00× | 2.11× | 10/20 | 20/20 |
| self-spread-exact | 8.70 | 17.99 | 8.73 | 0.99× | 2.04× | 8/20 | 20/20 |
| short-variable-exact | 4.23 | 4.91 | 4.31 | 0.98× | 1.11× | 8/20 | 16/20 |
| short-be2-exact | 1.57 | 4.00 | 1.78 | 0.98× | 2.35× | 9/20 | 20/20 |
| short-le3-exact | 1.70 | 4.07 | 1.63 | 1.04× | 2.52× | 12/20 | 20/20 |
| short-be16-exact | 4.97 | 4.18 | 4.92 | 1.05× | 0.87× | 13/20 | 3/20 |
| short-digits-exact | 2.54 | 3.85 | 2.64 | 0.96× | 1.43× | 7/20 | 19/20 |
| short-collisions-exact | 2.58 | 2.97 | 2.51 | 1.01× | 1.18× | 12/20 | 20/20 |
| equal-none-small-exact | 3.61 | 3.96 | 3.61 | 0.99× | 1.08× | 9/20 | 18/20 |
| equal-none-border-exact | 3.81 | 4.30 | 3.80 | 1.05× | 1.15× | 13/20 | 17/20 |
| equal-none-medium-exact | 4.75 | 5.75 | 4.83 | 1.00× | 1.22× | 10/20 | 20/20 |
| equal-none-longer-exact | 7.05 | 10.00 | 7.04 | 0.99× | 1.44× | 8/20 | 20/20 |
| equal-snappy-small-exact | 3.85 | 4.38 | 4.21 | 1.00× | 1.08× | 9/20 | 14/20 |
| equal-snappy-medium-exact | 5.27 | 6.43 | 5.44 | 1.01× | 1.20× | 10/20 | 18/20 |
| equal-snappy-longer-exact | 7.34 | 10.77 | 7.50 | 0.97× | 1.39× | 8/20 | 20/20 |
| large-4-exact | 52.55 | 40.54 | 50.86 | 1.02× | 0.80× | 12/20 | 1/20 |
| large-12-exact | 259.49 | 131.89 | 228.20 | 1.03× | 0.55× | 12/20 | 3/20 |
| large-17-exact | 381.53 | 203.84 | 358.68 | 1.08× | 0.59× | 15/20 | 0/20 |
| Q37 URL ranking | 27.66 | 60.98 | 27.71 | 0.99× | 2.16× | 9/20 | 20/20 |

[marker48-a](marker48-a.csv)

