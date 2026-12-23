### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-many-group | 48.55 | 45.82 | 50.90 | 1.00× | 0.90× | 10/20 | 6/20 |
| pairs-shuffled | 22.41 | 34.58 | 21.07 | 1.12× | 1.60× | 18/20 | 19/20 |
| pairs-runs | 7.99 | 17.40 | 7.60 | 1.07× | 2.25× | 13/20 | 20/20 |
| Q38 Title ranking | 13.14 | 33.66 | 13.16 | 1.01× | 2.56× | 11/20 | 20/20 |
| report-Q14-100 | 396.64 | 895.76 | 372.70 | 1.10× | 2.32× | 16/20 | 19/20 |
| report-Q11-100 | 55.14 | 123.30 | 52.61 | 1.04× | 2.44× | 16/20 | 19/20 |
| report-Q9-100 | 222.06 | 490.44 | 206.89 | 1.07× | 2.22× | 13/20 | 18/20 |
| Q37 URL ranking | 26.29 | 55.14 | 26.35 | 1.00× | 2.09× | 10/20 | 20/20 |
| large-17-exact | 384.75 | 196.06 | 321.20 | 1.18× | 0.61× | 18/20 | 2/20 |
| large-12-exact | 253.66 | 143.80 | 208.87 | 1.21× | 0.71× | 15/20 | 5/20 |
| large-4-exact | 52.92 | 41.84 | 55.48 | 0.97× | 0.77× | 5/20 | 3/20 |
| equal-snappy-longer-exact | 7.49 | 10.82 | 7.37 | 0.99× | 1.40× | 8/20 | 20/20 |
| equal-snappy-medium-exact | 4.53 | 5.77 | 4.77 | 0.94× | 1.19× | 6/20 | 17/20 |
| equal-snappy-small-exact | 3.81 | 4.25 | 3.97 | 0.99× | 1.05× | 7/20 | 15/20 |
| equal-none-longer-exact | 6.91 | 10.17 | 6.94 | 0.99× | 1.50× | 9/20 | 19/20 |
| equal-none-medium-exact | 4.78 | 5.74 | 4.75 | 1.00× | 1.22× | 10/20 | 19/20 |
| equal-none-border-exact | 3.67 | 4.46 | 3.89 | 0.97× | 1.14× | 4/20 | 17/20 |
| equal-none-small-exact | 3.94 | 4.33 | 3.90 | 0.99× | 1.07× | 10/20 | 12/20 |
| short-collisions-exact | 2.50 | 2.99 | 2.53 | 0.98× | 1.15× | 9/20 | 18/20 |
| short-digits-exact | 3.01 | 3.90 | 2.69 | 1.10× | 1.48× | 12/20 | 19/20 |
| short-be16-exact | 5.04 | 4.50 | 5.20 | 0.93× | 0.85× | 8/20 | 3/20 |
| short-le3-exact | 1.58 | 3.67 | 1.61 | 0.97× | 2.28× | 8/20 | 20/20 |
| short-be2-exact | 1.53 | 3.69 | 1.55 | 0.98× | 2.35× | 8/20 | 20/20 |
| short-variable-exact | 4.13 | 4.97 | 4.11 | 1.04× | 1.22× | 11/20 | 17/20 |
| self-spread-exact | 8.73 | 19.05 | 9.57 | 0.93× | 1.94× | 1/20 | 20/20 |
| self-dict-exact | 2.24 | 4.96 | 2.19 | 1.02× | 2.29× | 13/20 | 20/20 |
| self-many-exact | 33.07 | 40.52 | 33.24 | 0.96× | 1.22× | 7/20 | 19/20 |
| self-hot-exact | 9.35 | 20.56 | 10.66 | 0.91× | 1.89× | 3/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.37 | 5.73 | 1.34 | 1.00× | 4.12× | 10/20 | 20/20 |
| exact-Referer-8 | 117.63 | 162.79 | 121.08 | 0.97× | 1.31× | 8/20 | 17/20 |
| exact-URL-8 | 116.75 | 158.50 | 121.55 | 0.99× | 1.31× | 8/20 | 18/20 |
| exact-Title-8 | 124.08 | 190.63 | 129.98 | 0.99× | 1.50× | 8/20 | 19/20 |
| top8 | 32.33 | 41.29 | 33.36 | 0.98× | 1.21× | 8/20 | 18/20 |
| phrases8 | 29.75 | 41.58 | 30.91 | 1.00× | 1.31× | 10/20 | 18/20 |
| Q5 distinct users | 115.69 | 356.80 | 123.11 | 0.94× | 2.71× | 8/20 | 20/20 |
| report-Q15-100 | 381.50 | 705.62 | 372.28 | 0.96× | 1.72× | 9/20 | 15/20 |
| Q13 phrase ranking | 277.78 | 504.66 | 332.48 | 0.87× | 1.52× | 6/20 | 17/20 |
| Q6 distinct phrases | 247.57 | 427.47 | 235.62 | 1.07× | 1.78× | 15/20 | 20/20 |

[fused48-b](fused48-b.csv)

