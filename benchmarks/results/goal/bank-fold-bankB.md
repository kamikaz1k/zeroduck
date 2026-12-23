### bank-fold versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-27-exact | 1053.92 | 487.40 | 884.95 | 1.25× | 0.50× | 14/20 | 0/20 |
| large-17-group | 457.01 | 285.15 | 388.04 | 1.17× | 0.77× | 16/20 | 1/20 |
| large-8-exact | 155.47 | 89.36 | 134.15 | 1.15× | 0.66× | 14/20 | 2/20 |
| large-4-exact | 62.09 | 48.64 | 60.19 | 1.01× | 0.78× | 11/20 | 3/20 |
| short-be7-group | 3.00 | 4.47 | 3.12 | 1.00× | 1.45× | 10/20 | 19/20 |
| short-collisions-exact | 3.83 | 3.87 | 3.80 | 1.01× | 1.01× | 11/20 | 11/20 |
| self-spread-group | 14.08 | 20.75 | 14.09 | 0.99× | 1.45× | 9/20 | 20/20 |
| self-many-group | 50.48 | 44.08 | 51.96 | 0.97× | 0.85× | 9/20 | 5/20 |
| self-hot-group | 14.70 | 23.19 | 14.74 | 1.00× | 1.55× | 12/20 | 20/20 |
| self-many-exact | 35.45 | 45.52 | 32.08 | 1.03× | 1.33× | 13/20 | 16/20 |
| exact-Referer-8 | 124.21 | 171.39 | 137.06 | 0.95× | 1.35× | 7/20 | 15/20 |
| exact-URL-8 | 133.40 | 196.33 | 133.88 | 0.99× | 1.49× | 9/20 | 18/20 |
| exact-Title-8 | 148.26 | 214.69 | 138.45 | 1.08× | 1.51× | 15/20 | 20/20 |
| Q38 Title ranking | 13.27 | 35.27 | 13.38 | 1.00× | 2.58× | 10/20 | 20/20 |
| Q37 URL ranking | 27.42 | 58.44 | 27.91 | 0.99× | 2.06× | 9/20 | 20/20 |
| report-Q15-8 | 60.83 | 73.20 | 57.74 | 1.03× | 1.21× | 11/20 | 18/20 |
| report-Q14-8 | 49.71 | 85.83 | 49.56 | 1.04× | 1.71× | 11/20 | 19/20 |
| top8 | 37.43 | 49.43 | 34.76 | 1.14× | 1.48× | 14/20 | 19/20 |
| phrases8 | 33.69 | 47.29 | 33.95 | 1.01× | 1.49× | 10/20 | 19/20 |
| report-Q15-100 | 539.61 | 814.28 | 471.88 | 0.99× | 1.58× | 10/20 | 19/20 |
| report-Q14-100 | 485.40 | 1265.90 | 574.64 | 0.90× | 2.16× | 5/20 | 19/20 |
| Q13 phrase ranking | 322.33 | 625.27 | 320.08 | 0.98× | 1.87× | 8/20 | 20/20 |
| Q6 distinct phrases | 296.35 | 476.92 | 298.80 | 1.03× | 1.63× | 12/20 | 20/20 |

[bank48-b](bank48-b.csv)

