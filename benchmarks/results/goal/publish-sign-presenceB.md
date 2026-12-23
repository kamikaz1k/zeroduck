### publish-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 27.01 | 59.97 | 27.71 | 0.97× | 2.11× | 7/20 | 20/20 |
| large-17-exact | 376.08 | 191.08 | 372.01 | 1.02× | 0.51× | 11/20 | 0/20 |
| large-12-exact | 225.31 | 115.87 | 219.75 | 1.03× | 0.53× | 14/20 | 0/20 |
| large-4-exact | 51.45 | 38.80 | 52.65 | 0.95× | 0.73× | 8/20 | 0/20 |
| equal-snappy-longer-exact | 7.42 | 11.12 | 7.35 | 1.04× | 1.48× | 13/20 | 20/20 |
| equal-snappy-medium-exact | 4.47 | 5.51 | 4.68 | 0.97× | 1.14× | 7/20 | 18/20 |
| equal-snappy-small-exact | 3.97 | 4.18 | 3.91 | 0.98× | 1.00× | 8/20 | 10/20 |
| equal-none-longer-exact | 7.16 | 10.38 | 7.02 | 1.01× | 1.45× | 12/20 | 20/20 |
| equal-none-medium-exact | 4.61 | 5.64 | 4.70 | 0.96× | 1.19× | 6/20 | 20/20 |
| equal-none-border-exact | 4.09 | 4.58 | 4.08 | 0.97× | 1.15× | 7/20 | 17/20 |
| equal-none-small-exact | 3.67 | 4.33 | 3.71 | 1.00× | 1.08× | 9/20 | 14/20 |
| short-collisions-exact | 2.92 | 3.20 | 2.98 | 1.02× | 1.05× | 11/20 | 12/20 |
| short-digits-exact | 3.00 | 4.30 | 3.12 | 0.99× | 1.40× | 8/20 | 19/20 |
| short-be16-exact | 4.92 | 4.05 | 4.70 | 1.04× | 0.85× | 14/20 | 4/20 |
| short-le3-exact | 1.60 | 3.63 | 1.54 | 1.02× | 2.36× | 13/20 | 20/20 |
| short-be2-exact | 1.57 | 3.47 | 1.51 | 1.06× | 2.32× | 13/20 | 20/20 |
| short-variable-exact | 3.88 | 4.46 | 3.86 | 1.00× | 1.11× | 10/20 | 15/20 |
| self-spread-exact | 8.67 | 18.85 | 8.77 | 0.99× | 2.04× | 8/20 | 20/20 |
| self-dict-exact | 2.16 | 4.73 | 2.15 | 1.01× | 2.20× | 12/20 | 20/20 |
| self-many-exact | 31.34 | 40.26 | 29.87 | 1.04× | 1.41× | 14/20 | 20/20 |
| self-hot-exact | 8.73 | 18.31 | 8.84 | 0.99× | 1.97× | 8/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.26 | 5.47 | 1.30 | 0.96× | 4.14× | 8/20 | 20/20 |
| exact-Referer-8 | 113.70 | 148.37 | 109.34 | 1.05× | 1.34× | 14/20 | 18/20 |
| exact-URL-8 | 111.80 | 152.52 | 107.54 | 1.05× | 1.40× | 14/20 | 19/20 |
| exact-Title-8 | 123.60 | 177.71 | 130.94 | 1.04× | 1.38× | 13/20 | 17/20 |
| top8 | 33.34 | 41.66 | 33.41 | 0.99× | 1.24× | 8/20 | 17/20 |
| phrases8 | 28.66 | 37.13 | 27.77 | 1.04× | 1.32× | 18/20 | 18/20 |
| Q5 distinct users | 109.44 | 322.78 | 105.35 | 1.00× | 3.01× | 10/20 | 20/20 |
| report-Q15-100 | 423.79 | 634.13 | 400.58 | 0.98× | 1.62× | 9/20 | 18/20 |
| Q13 phrase ranking | 326.55 | 509.60 | 295.07 | 1.07× | 1.55× | 11/20 | 20/20 |
| Q6 distinct phrases | 285.52 | 442.52 | 261.16 | 1.11× | 1.70× | 17/20 | 20/20 |

[presence48-b](presence48-b.csv)

