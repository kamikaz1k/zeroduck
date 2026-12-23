### exact-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 27.01 | 59.97 | 27.86 | 1.00× | 2.14× | 11/20 | 20/20 |
| large-17-exact | 376.08 | 191.08 | 373.75 | 1.03× | 0.50× | 12/20 | 1/20 |
| large-12-exact | 225.31 | 115.87 | 239.00 | 0.99× | 0.52× | 10/20 | 0/20 |
| large-4-exact | 51.45 | 38.80 | 51.28 | 1.00× | 0.77× | 10/20 | 1/20 |
| equal-snappy-longer-exact | 7.42 | 11.12 | 7.48 | 1.00× | 1.39× | 10/20 | 20/20 |
| equal-snappy-medium-exact | 4.47 | 5.51 | 4.80 | 0.93× | 1.14× | 6/20 | 16/20 |
| equal-snappy-small-exact | 3.97 | 4.18 | 3.96 | 1.03× | 1.02× | 12/20 | 12/20 |
| equal-none-longer-exact | 7.16 | 10.38 | 7.10 | 1.00× | 1.42× | 10/20 | 20/20 |
| equal-none-medium-exact | 4.61 | 5.64 | 4.53 | 0.98× | 1.23× | 9/20 | 20/20 |
| equal-none-border-exact | 4.09 | 4.58 | 4.03 | 1.00× | 1.20× | 10/20 | 19/20 |
| equal-none-small-exact | 3.67 | 4.33 | 3.78 | 1.04× | 1.10× | 12/20 | 16/20 |
| short-collisions-exact | 2.92 | 3.20 | 3.09 | 0.97× | 1.03× | 8/20 | 11/20 |
| short-digits-exact | 3.00 | 4.30 | 2.92 | 0.99× | 1.44× | 10/20 | 19/20 |
| short-be16-exact | 4.92 | 4.05 | 4.78 | 1.01× | 0.86× | 10/20 | 3/20 |
| short-le3-exact | 1.60 | 3.63 | 1.59 | 0.96× | 2.18× | 9/20 | 20/20 |
| short-be2-exact | 1.57 | 3.47 | 1.46 | 1.06× | 2.36× | 14/20 | 20/20 |
| short-variable-exact | 3.88 | 4.46 | 3.92 | 0.96× | 1.06× | 6/20 | 15/20 |
| self-spread-exact | 8.67 | 18.85 | 8.78 | 1.00× | 2.13× | 7/20 | 20/20 |
| self-dict-exact | 2.16 | 4.73 | 2.19 | 0.98× | 2.15× | 6/20 | 20/20 |
| self-many-exact | 31.34 | 40.26 | 30.83 | 1.03× | 1.34× | 13/20 | 18/20 |
| self-hot-exact | 8.73 | 18.31 | 8.99 | 1.01× | 2.07× | 14/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.26 | 5.47 | 1.32 | 0.96× | 4.06× | 7/20 | 20/20 |
| exact-Referer-8 | 113.70 | 148.37 | 113.75 | 1.01× | 1.33× | 11/20 | 17/20 |
| exact-URL-8 | 111.80 | 152.52 | 114.17 | 1.03× | 1.39× | 12/20 | 19/20 |
| exact-Title-8 | 123.60 | 177.71 | 124.81 | 1.04× | 1.44× | 12/20 | 19/20 |
| top8 | 33.34 | 41.66 | 33.19 | 0.99× | 1.25× | 8/20 | 19/20 |
| phrases8 | 28.66 | 37.13 | 27.52 | 1.05× | 1.32× | 15/20 | 19/20 |
| Q5 distinct users | 109.44 | 322.78 | 105.89 | 1.01× | 2.88× | 10/20 | 20/20 |
| report-Q15-100 | 423.79 | 634.13 | 408.75 | 0.97× | 1.53× | 9/20 | 18/20 |
| Q13 phrase ranking | 326.55 | 509.60 | 314.00 | 1.00× | 1.62× | 9/20 | 18/20 |
| Q6 distinct phrases | 285.52 | 442.52 | 271.59 | 1.07× | 1.67× | 14/20 | 19/20 |

[presence48-b](presence48-b.csv)

