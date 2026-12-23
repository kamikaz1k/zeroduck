### fused-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 249.31 | 427.47 | 243.58 | 1.07× | 1.79× | 25/40 | 38/40 |
| Q13 phrase ranking | 283.36 | 487.66 | 293.13 | 1.01× | 1.70× | 20/40 | 37/40 |
| report-Q15-100 | 373.46 | 615.88 | 366.46 | 1.04× | 1.73× | 25/40 | 40/40 |
| Q5 distinct users | 117.46 | 346.89 | 117.43 | 0.97× | 2.75× | 16/40 | 39/40 |
| phrases8 | 28.56 | 37.25 | 27.76 | 1.02× | 1.32× | 28/40 | 39/40 |
| top8 | 32.88 | 41.60 | 33.57 | 0.98× | 1.23× | 13/40 | 34/40 |
| exact-Title-8 | 126.65 | 196.43 | 129.42 | 0.99× | 1.55× | 18/40 | 37/40 |
| exact-URL-8 | 116.92 | 155.76 | 107.99 | 1.08× | 1.41× | 26/40 | 39/40 |
| exact-Referer-8 | 118.07 | 166.74 | 119.77 | 1.03× | 1.44× | 23/40 | 39/40 |
| exact-MobilePhoneModel-8 | 1.43 | 6.03 | 1.45 | 0.97× | 4.02× | 16/40 | 40/40 |
| self-hot-exact | 9.25 | 20.31 | 10.26 | 0.89× | 1.90× | 5/40 | 40/40 |
| self-many-exact | 32.40 | 41.34 | 32.89 | 0.97× | 1.26× | 16/40 | 35/40 |
| self-dict-exact | 2.48 | 5.44 | 2.62 | 0.99× | 2.19× | 19/40 | 40/40 |
| self-spread-exact | 8.75 | 18.83 | 9.55 | 0.93× | 1.89× | 3/40 | 40/40 |
| short-variable-exact | 3.98 | 4.67 | 4.05 | 0.99× | 1.16× | 18/40 | 35/40 |
| short-be2-exact | 1.56 | 3.76 | 1.56 | 1.00× | 2.39× | 21/40 | 40/40 |
| short-le3-exact | 1.83 | 4.26 | 1.90 | 0.95× | 2.22× | 15/40 | 38/40 |
| short-be16-exact | 5.59 | 4.83 | 5.20 | 0.99× | 0.90× | 20/40 | 7/40 |
| short-digits-exact | 2.68 | 3.74 | 2.70 | 0.98× | 1.39× | 18/40 | 38/40 |
| short-collisions-exact | 2.59 | 3.20 | 2.51 | 1.01× | 1.22× | 21/40 | 35/40 |
| equal-none-small-exact | 3.97 | 4.34 | 3.85 | 1.01× | 1.09× | 21/40 | 32/40 |
| equal-none-border-exact | 3.81 | 4.46 | 3.82 | 0.99× | 1.19× | 18/40 | 33/40 |
| equal-none-medium-exact | 4.64 | 5.74 | 4.65 | 1.00× | 1.23× | 21/40 | 37/40 |
| equal-none-longer-exact | 6.92 | 10.47 | 7.13 | 0.97× | 1.47× | 8/40 | 40/40 |
| equal-snappy-small-exact | 3.81 | 4.16 | 3.90 | 1.01× | 1.05× | 21/40 | 30/40 |
| equal-snappy-medium-exact | 4.87 | 5.95 | 4.90 | 1.02× | 1.21× | 23/40 | 33/40 |
| equal-snappy-longer-exact | 7.47 | 10.80 | 7.41 | 1.00× | 1.43× | 18/40 | 38/40 |
| large-4-exact | 56.62 | 44.61 | 54.40 | 1.01× | 0.80× | 21/40 | 6/40 |
| large-12-exact | 234.79 | 124.61 | 208.79 | 1.14× | 0.60× | 28/40 | 4/40 |
| large-17-exact | 379.29 | 192.93 | 323.57 | 1.16× | 0.60× | 29/40 | 4/40 |
| Q37 URL ranking | 26.27 | 55.18 | 26.41 | 0.99× | 2.03× | 17/40 | 40/40 |
| report-Q9-100 | 222.90 | 477.86 | 221.03 | 1.05× | 2.19× | 27/40 | 39/40 |
| report-Q11-100 | 54.52 | 123.34 | 52.28 | 1.01× | 2.31× | 22/40 | 40/40 |
| report-Q14-100 | 435.93 | 963.42 | 425.54 | 1.07× | 2.27× | 26/40 | 39/40 |
| Q38 Title ranking | 13.45 | 34.59 | 13.13 | 1.02× | 2.62× | 23/40 | 40/40 |
| pairs-runs | 8.58 | 18.88 | 7.65 | 1.07× | 2.33× | 30/40 | 39/40 |
| pairs-shuffled | 24.14 | 33.20 | 22.20 | 1.09× | 1.52× | 30/40 | 39/40 |
| self-many-group | 46.61 | 44.35 | 50.50 | 0.96× | 0.90× | 14/40 | 9/40 |

[fused48-a](fused48-a.csv) · [fused48-b](fused48-b.csv)

