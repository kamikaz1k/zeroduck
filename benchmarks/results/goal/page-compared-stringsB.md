### page-compared versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| equal-snappy-small-group | 5.00 | 4.46 | 5.11 | 0.96× | 0.83× | 4/12 | 0/12 |
| equal-snappy-border-group | 6.13 | 4.73 | 6.00 | 0.99× | 0.74× | 6/12 | 0/12 |
| equal-snappy-medium-group | 6.72 | 5.64 | 6.64 | 1.02× | 0.85× | 7/12 | 1/12 |
| equal-snappy-longer-group | 9.37 | 11.88 | 9.66 | 1.01× | 1.26× | 8/12 | 12/12 |
| equal-none-longer-exact | 7.82 | 11.32 | 7.26 | 1.03× | 1.55× | 7/12 | 11/12 |
| equal-none-medium-exact | 6.00 | 8.00 | 6.47 | 1.02× | 1.27× | 7/12 | 7/12 |
| equal-none-border-exact | 4.62 | 6.79 | 5.00 | 0.93× | 1.48× | 5/12 | 10/12 |
| equal-none-small-exact | 4.03 | 4.33 | 4.07 | 0.95× | 1.14× | 5/12 | 8/12 |
| Q38 Title ranking | 13.34 | 34.18 | 12.88 | 1.02× | 2.62× | 8/12 | 12/12 |
| Q37 URL ranking | 28.69 | 58.73 | 29.15 | 1.00× | 2.05× | 6/12 | 12/12 |
| short-collisions-exact | 4.14 | 3.79 | 4.60 | 0.90× | 0.86× | 1/12 | 1/12 |
| short-be16-group | 6.17 | 4.81 | 6.07 | 1.04× | 0.78× | 8/12 | 2/12 |
| short-be2-group | 3.31 | 6.05 | 3.29 | 0.97× | 1.83× | 5/12 | 12/12 |
| short-variable-exact | 4.27 | 4.64 | 4.35 | 1.04× | 1.12× | 9/12 | 9/12 |
| self-spread-group | 12.00 | 18.78 | 12.14 | 0.99× | 1.56× | 4/12 | 12/12 |
| self-dict-group | 4.17 | 6.28 | 3.98 | 1.00× | 1.56× | 6/12 | 12/12 |
| self-hot-group | 13.19 | 19.15 | 13.29 | 0.99× | 1.39× | 4/12 | 12/12 |
| many-dense-SNAPPY-group | 77.70 | 45.44 | 81.21 | 1.01× | 0.61× | 7/12 | 0/12 |
| exact-MobilePhoneModel-8 | 1.38 | 5.58 | 1.45 | 0.96× | 3.87× | 4/12 | 12/12 |
| mix-long | 16.90 | 16.88 | 16.46 | 1.00× | 0.91× | 6/12 | 5/12 |
| exact-Referer-8 | 109.10 | 149.62 | 113.31 | 0.98× | 1.30× | 4/12 | 11/12 |
| exact-URL-8 | 111.77 | 149.64 | 111.05 | 1.05× | 1.36× | 8/12 | 11/12 |
| exact-Title-8 | 129.90 | 192.02 | 144.56 | 1.02× | 1.38× | 8/12 | 10/12 |
| report-Q15-100 | 382.77 | 616.45 | 360.06 | 1.00× | 1.66× | 6/12 | 12/12 |
| report-Q14-100 | 376.31 | 933.47 | 407.67 | 0.90× | 2.22× | 3/12 | 12/12 |
| Q13 phrase ranking | 286.24 | 427.53 | 261.23 | 1.06× | 1.63× | 7/12 | 11/12 |
| Q6 distinct phrases | 257.05 | 396.72 | 247.31 | 1.04× | 1.64× | 8/12 | 12/12 |

[strings47-b](strings47-b.csv)

