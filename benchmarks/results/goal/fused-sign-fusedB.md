### fused-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-many-group | 48.55 | 45.82 | 51.18 | 0.97× | 0.91× | 8/20 | 7/20 |
| pairs-shuffled | 22.41 | 34.58 | 21.91 | 1.09× | 1.50× | 16/20 | 20/20 |
| pairs-runs | 7.99 | 17.40 | 7.54 | 1.07× | 2.28× | 15/20 | 20/20 |
| Q38 Title ranking | 13.14 | 33.66 | 12.93 | 1.02× | 2.59× | 12/20 | 20/20 |
| report-Q14-100 | 396.64 | 895.76 | 388.32 | 1.09× | 2.28× | 14/20 | 20/20 |
| report-Q11-100 | 55.14 | 123.30 | 52.06 | 1.01× | 2.32× | 12/20 | 20/20 |
| report-Q9-100 | 222.06 | 490.44 | 214.60 | 1.13× | 2.27× | 16/20 | 19/20 |
| Q37 URL ranking | 26.29 | 55.14 | 26.52 | 0.99× | 2.01× | 7/20 | 20/20 |
| large-17-exact | 384.75 | 196.06 | 323.57 | 1.13× | 0.61× | 15/20 | 3/20 |
| large-12-exact | 253.66 | 143.80 | 224.74 | 1.14× | 0.60× | 13/20 | 4/20 |
| large-4-exact | 52.92 | 41.84 | 51.77 | 1.00× | 0.78× | 9/20 | 3/20 |
| equal-snappy-longer-exact | 7.49 | 10.82 | 7.33 | 0.99× | 1.43× | 9/20 | 19/20 |
| equal-snappy-medium-exact | 4.53 | 5.77 | 4.57 | 0.99× | 1.24× | 9/20 | 17/20 |
| equal-snappy-small-exact | 3.81 | 4.25 | 3.89 | 0.99× | 1.06× | 9/20 | 16/20 |
| equal-none-longer-exact | 6.91 | 10.17 | 7.08 | 0.98× | 1.48× | 6/20 | 20/20 |
| equal-none-medium-exact | 4.78 | 5.74 | 4.75 | 1.00× | 1.23× | 10/20 | 18/20 |
| equal-none-border-exact | 3.67 | 4.46 | 3.69 | 0.99× | 1.18× | 10/20 | 17/20 |
| equal-none-small-exact | 3.94 | 4.33 | 3.84 | 0.99× | 1.06× | 7/20 | 14/20 |
| short-collisions-exact | 2.50 | 2.99 | 2.51 | 0.98× | 1.16× | 8/20 | 18/20 |
| short-digits-exact | 3.01 | 3.90 | 2.70 | 0.99× | 1.41× | 10/20 | 18/20 |
| short-be16-exact | 5.04 | 4.50 | 4.97 | 0.99× | 0.91× | 10/20 | 1/20 |
| short-le3-exact | 1.58 | 3.67 | 1.61 | 0.95× | 2.27× | 7/20 | 20/20 |
| short-be2-exact | 1.53 | 3.69 | 1.54 | 1.00× | 2.42× | 11/20 | 20/20 |
| short-variable-exact | 4.13 | 4.97 | 4.17 | 0.97× | 1.10× | 8/20 | 17/20 |
| self-spread-exact | 8.73 | 19.05 | 9.52 | 0.92× | 1.93× | 1/20 | 20/20 |
| self-dict-exact | 2.24 | 4.96 | 2.20 | 1.01× | 2.21× | 11/20 | 20/20 |
| self-many-exact | 33.07 | 40.52 | 32.67 | 0.99× | 1.22× | 9/20 | 17/20 |
| self-hot-exact | 9.35 | 20.56 | 10.33 | 0.89× | 1.92× | 2/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.37 | 5.73 | 1.37 | 0.99× | 4.12× | 9/20 | 20/20 |
| exact-Referer-8 | 117.63 | 162.79 | 113.76 | 1.04× | 1.44× | 13/20 | 20/20 |
| exact-URL-8 | 116.75 | 158.50 | 111.61 | 1.08× | 1.42× | 13/20 | 19/20 |
| exact-Title-8 | 124.08 | 190.63 | 123.64 | 0.98× | 1.58× | 9/20 | 18/20 |
| top8 | 32.33 | 41.29 | 34.69 | 0.97× | 1.20× | 6/20 | 14/20 |
| phrases8 | 29.75 | 41.58 | 29.62 | 1.02× | 1.35× | 12/20 | 20/20 |
| Q5 distinct users | 115.69 | 356.80 | 129.12 | 0.93× | 2.72× | 5/20 | 19/20 |
| report-Q15-100 | 381.50 | 705.62 | 351.21 | 1.07× | 1.81× | 12/20 | 20/20 |
| Q13 phrase ranking | 277.78 | 504.66 | 293.13 | 1.01× | 1.76× | 10/20 | 19/20 |
| Q6 distinct phrases | 247.57 | 427.47 | 252.55 | 1.06× | 1.74× | 12/20 | 20/20 |

[fused48-b](fused48-b.csv)

