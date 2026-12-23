### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 249.31 | 427.47 | 241.66 | 1.07× | 1.73× | 26/40 | 38/40 |
| Q13 phrase ranking | 283.36 | 487.66 | 274.08 | 0.94× | 1.63× | 18/40 | 36/40 |
| report-Q15-100 | 373.46 | 615.88 | 352.35 | 1.04× | 1.72× | 23/40 | 35/40 |
| Q5 distinct users | 117.46 | 346.89 | 119.42 | 0.99× | 2.83× | 18/40 | 40/40 |
| phrases8 | 28.56 | 37.25 | 29.42 | 0.98× | 1.26× | 14/40 | 37/40 |
| top8 | 32.88 | 41.60 | 32.88 | 0.99× | 1.22× | 18/40 | 37/40 |
| exact-Title-8 | 126.65 | 196.43 | 134.58 | 0.98× | 1.50× | 14/40 | 38/40 |
| exact-URL-8 | 116.92 | 155.76 | 116.80 | 1.00× | 1.33× | 18/40 | 37/40 |
| exact-Referer-8 | 118.07 | 166.74 | 118.54 | 0.98× | 1.41× | 17/40 | 36/40 |
| exact-MobilePhoneModel-8 | 1.43 | 6.03 | 1.47 | 1.00× | 4.10× | 20/40 | 40/40 |
| self-hot-exact | 9.25 | 20.31 | 10.21 | 0.93× | 1.92× | 6/40 | 40/40 |
| self-many-exact | 32.40 | 41.34 | 32.47 | 0.96× | 1.23× | 13/40 | 36/40 |
| self-dict-exact | 2.48 | 5.44 | 2.30 | 1.02× | 2.26× | 23/40 | 40/40 |
| self-spread-exact | 8.75 | 18.83 | 9.92 | 0.93× | 1.90× | 6/40 | 40/40 |
| short-variable-exact | 3.98 | 4.67 | 4.01 | 1.01× | 1.20× | 21/40 | 36/40 |
| short-be2-exact | 1.56 | 3.76 | 1.58 | 0.98× | 2.29× | 17/40 | 40/40 |
| short-le3-exact | 1.83 | 4.26 | 1.94 | 0.96× | 2.23× | 15/40 | 39/40 |
| short-be16-exact | 5.59 | 4.83 | 5.43 | 0.96× | 0.85× | 16/40 | 7/40 |
| short-digits-exact | 2.68 | 3.74 | 2.59 | 1.01× | 1.44× | 22/40 | 39/40 |
| short-collisions-exact | 2.59 | 3.20 | 2.57 | 0.99× | 1.19× | 19/40 | 34/40 |
| equal-none-small-exact | 3.97 | 4.34 | 3.98 | 0.98× | 1.06× | 19/40 | 26/40 |
| equal-none-border-exact | 3.81 | 4.46 | 3.86 | 0.98× | 1.14× | 15/40 | 35/40 |
| equal-none-medium-exact | 4.64 | 5.74 | 4.66 | 1.02× | 1.22× | 23/40 | 38/40 |
| equal-none-longer-exact | 6.92 | 10.47 | 7.01 | 0.98× | 1.51× | 15/40 | 39/40 |
| equal-snappy-small-exact | 3.81 | 4.16 | 3.92 | 1.00× | 1.08× | 20/40 | 33/40 |
| equal-snappy-medium-exact | 4.87 | 5.95 | 4.88 | 0.98× | 1.20× | 16/40 | 35/40 |
| equal-snappy-longer-exact | 7.47 | 10.80 | 7.54 | 1.00× | 1.39× | 19/40 | 40/40 |
| large-4-exact | 56.62 | 44.61 | 58.81 | 0.97× | 0.77× | 13/40 | 7/40 |
| large-12-exact | 234.79 | 124.61 | 186.34 | 1.21× | 0.64× | 35/40 | 5/40 |
| large-17-exact | 379.29 | 192.93 | 320.29 | 1.18× | 0.60× | 33/40 | 3/40 |
| Q37 URL ranking | 26.27 | 55.18 | 26.22 | 1.01× | 2.09× | 23/40 | 40/40 |
| report-Q9-100 | 222.90 | 477.86 | 206.16 | 1.08× | 2.19× | 27/40 | 38/40 |
| report-Q11-100 | 54.52 | 123.34 | 52.72 | 1.02× | 2.33× | 27/40 | 39/40 |
| report-Q14-100 | 435.93 | 963.42 | 367.40 | 1.12× | 2.57× | 32/40 | 39/40 |
| Q38 Title ranking | 13.45 | 34.59 | 13.38 | 0.99× | 2.56× | 19/40 | 40/40 |
| pairs-runs | 8.58 | 18.88 | 7.72 | 1.07× | 2.29× | 26/40 | 40/40 |
| pairs-shuffled | 24.14 | 33.20 | 22.28 | 1.11× | 1.49× | 31/40 | 37/40 |
| self-many-group | 46.61 | 44.35 | 49.94 | 0.98× | 0.90× | 17/40 | 8/40 |

[fused48-a](fused48-a.csv) · [fused48-b](fused48-b.csv)

