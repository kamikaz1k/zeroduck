### publish-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 27.01 | 59.97 | 27.57 | 0.98× | 2.10× | 7/20 | 20/20 |
| large-17-exact | 376.08 | 191.08 | 327.17 | 1.13× | 0.56× | 14/20 | 1/20 |
| large-12-exact | 225.31 | 115.87 | 198.28 | 1.17× | 0.58× | 17/20 | 0/20 |
| large-4-exact | 51.45 | 38.80 | 45.06 | 1.16× | 0.90× | 19/20 | 1/20 |
| equal-snappy-longer-exact | 7.42 | 11.12 | 7.63 | 1.00× | 1.44× | 11/20 | 20/20 |
| equal-snappy-medium-exact | 4.47 | 5.51 | 4.67 | 0.97× | 1.12× | 6/20 | 17/20 |
| equal-snappy-small-exact | 3.97 | 4.18 | 4.07 | 1.01× | 1.02× | 11/20 | 11/20 |
| equal-none-longer-exact | 7.16 | 10.38 | 7.13 | 1.01× | 1.44× | 10/20 | 20/20 |
| equal-none-medium-exact | 4.61 | 5.64 | 4.47 | 0.99× | 1.18× | 8/20 | 20/20 |
| equal-none-border-exact | 4.09 | 4.58 | 4.26 | 0.98× | 1.12× | 8/20 | 16/20 |
| equal-none-small-exact | 3.67 | 4.33 | 3.84 | 1.00× | 1.08× | 10/20 | 16/20 |
| short-collisions-exact | 2.92 | 3.20 | 2.73 | 0.99× | 1.06× | 8/20 | 14/20 |
| short-digits-exact | 3.00 | 4.30 | 3.25 | 0.97× | 1.39× | 7/20 | 16/20 |
| short-be16-exact | 4.92 | 4.05 | 4.87 | 1.03× | 0.90× | 13/20 | 1/20 |
| short-le3-exact | 1.60 | 3.63 | 1.60 | 1.02× | 2.25× | 11/20 | 20/20 |
| short-be2-exact | 1.57 | 3.47 | 1.50 | 1.01× | 2.30× | 12/20 | 20/20 |
| short-variable-exact | 3.88 | 4.46 | 3.80 | 1.00× | 1.14× | 10/20 | 18/20 |
| self-spread-exact | 8.67 | 18.85 | 8.70 | 1.00× | 2.13× | 9/20 | 20/20 |
| self-dict-exact | 2.16 | 4.73 | 2.16 | 1.00× | 2.18× | 10/20 | 20/20 |
| self-many-exact | 31.34 | 40.26 | 26.82 | 1.13× | 1.54× | 19/20 | 20/20 |
| self-hot-exact | 8.73 | 18.31 | 8.65 | 1.00× | 2.01× | 11/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.26 | 5.47 | 1.25 | 0.99× | 4.21× | 9/20 | 20/20 |
| exact-Referer-8 | 113.70 | 148.37 | 108.68 | 1.04× | 1.33× | 16/20 | 17/20 |
| exact-URL-8 | 111.80 | 152.52 | 112.33 | 1.03× | 1.40× | 13/20 | 18/20 |
| exact-Title-8 | 123.60 | 177.71 | 118.76 | 1.02× | 1.47× | 14/20 | 19/20 |
| top8 | 33.34 | 41.66 | 33.64 | 1.01× | 1.23× | 11/20 | 20/20 |
| phrases8 | 28.66 | 37.13 | 27.59 | 1.04× | 1.32× | 16/20 | 20/20 |
| Q5 distinct users | 109.44 | 322.78 | 106.84 | 1.01× | 2.93× | 11/20 | 20/20 |
| report-Q15-100 | 423.79 | 634.13 | 430.94 | 0.94× | 1.52× | 6/20 | 17/20 |
| Q13 phrase ranking | 326.55 | 509.60 | 298.89 | 1.02× | 1.64× | 11/20 | 19/20 |
| Q6 distinct phrases | 285.52 | 442.52 | 283.72 | 0.97× | 1.53× | 8/20 | 18/20 |

[presence48-b](presence48-b.csv)

