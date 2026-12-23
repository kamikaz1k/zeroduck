### bank-four versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-27-exact | 1053.92 | 487.40 | 974.86 | 1.14× | 0.47× | 13/20 | 0/20 |
| large-17-group | 457.01 | 285.15 | 480.21 | 0.93× | 0.63× | 8/20 | 1/20 |
| large-8-exact | 155.47 | 89.36 | 146.51 | 1.10× | 0.62× | 12/20 | 2/20 |
| large-4-exact | 62.09 | 48.64 | 60.11 | 1.09× | 0.81× | 14/20 | 3/20 |
| short-be7-group | 3.00 | 4.47 | 3.12 | 0.97× | 1.41× | 8/20 | 20/20 |
| short-collisions-exact | 3.83 | 3.87 | 3.77 | 1.03× | 0.99× | 11/20 | 10/20 |
| self-spread-group | 14.08 | 20.75 | 13.56 | 1.02× | 1.47× | 11/20 | 20/20 |
| self-many-group | 50.48 | 44.08 | 50.05 | 1.01× | 0.88× | 12/20 | 5/20 |
| self-hot-group | 14.70 | 23.19 | 14.62 | 1.01× | 1.54× | 12/20 | 20/20 |
| self-many-exact | 35.45 | 45.52 | 33.19 | 1.04× | 1.32× | 14/20 | 18/20 |
| exact-Referer-8 | 124.21 | 171.39 | 127.89 | 1.03× | 1.38× | 12/20 | 18/20 |
| exact-URL-8 | 133.40 | 196.33 | 153.38 | 0.93× | 1.39× | 6/20 | 16/20 |
| exact-Title-8 | 148.26 | 214.69 | 158.97 | 1.04× | 1.36× | 11/20 | 17/20 |
| Q38 Title ranking | 13.27 | 35.27 | 13.41 | 1.02× | 2.64× | 12/20 | 20/20 |
| Q37 URL ranking | 27.42 | 58.44 | 28.15 | 0.97× | 1.98× | 8/20 | 19/20 |
| report-Q15-8 | 60.83 | 73.20 | 55.90 | 1.11× | 1.33× | 12/20 | 17/20 |
| report-Q14-8 | 49.71 | 85.83 | 48.90 | 1.05× | 1.85× | 15/20 | 20/20 |
| top8 | 37.43 | 49.43 | 33.40 | 1.12× | 1.46× | 16/20 | 18/20 |
| phrases8 | 33.69 | 47.29 | 33.34 | 1.01× | 1.49× | 11/20 | 18/20 |
| report-Q15-100 | 539.61 | 814.28 | 461.01 | 1.11× | 1.62× | 13/20 | 20/20 |
| report-Q14-100 | 485.40 | 1265.90 | 519.31 | 0.97× | 2.52× | 8/20 | 19/20 |
| Q13 phrase ranking | 322.33 | 625.27 | 331.18 | 0.91× | 1.82× | 7/20 | 17/20 |
| Q6 distinct phrases | 296.35 | 476.92 | 316.51 | 0.95× | 1.58× | 8/20 | 15/20 |

[bank48-b](bank48-b.csv)

