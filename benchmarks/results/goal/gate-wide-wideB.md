### gate-wide versus gate-keys and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-keys | DuckDB | Candidate | vs gate-keys | vs DuckDB | Wins vs gate-keys | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 373.36 | 633.36 | 397.98 | 0.86× | 1.64× | 4/12 | 11/12 |
| report-Q15-100 | 622.55 | 1002.64 | 570.69 | 1.01× | 1.72× | 6/12 | 11/12 |
| report-Q14-100 | 808.95 | 1891.06 | 1079.18 | 0.83× | 2.08× | 5/12 | 8/12 |
| report-Q11-100 | 116.47 | 196.35 | 101.59 | 1.27× | 2.25× | 8/12 | 10/12 |
| report-Q9-8 | 47.52 | 49.83 | 41.31 | 1.03× | 1.07× | 6/12 | 8/12 |
| report-Q15-8 | 87.59 | 110.32 | 95.12 | 1.06× | 1.01× | 8/12 | 6/12 |
| report-Q14-8 | 273.89 | 431.32 | 304.62 | 0.74× | 1.05× | 5/12 | 6/12 |
| report-Q11-8 | 16.79 | 25.88 | 17.06 | 1.10× | 1.63× | 9/12 | 10/12 |
| composite-one | 211.15 | 62.42 | 85.26 | 2.43× | 0.96× | 7/12 | 6/12 |
| composite-hot | 10.30 | 11.21 | 10.15 | 0.95× | 1.09× | 5/12 | 10/12 |
| composite-sparse | 18.55 | 10.40 | 22.47 | 1.20× | 0.72× | 6/12 | 2/12 |
| composite-wide | 39.42 | 22.73 | 33.51 | 1.07× | 0.63× | 8/12 | 1/12 |
| distinct-one | 29.45 | 35.09 | 29.53 | 0.95× | 1.21× | 4/12 | 10/12 |
| distinct-sparse | 7.12 | 7.96 | 6.98 | 1.06× | 1.18× | 7/12 | 10/12 |
| distinct-hot | 14.85 | 31.52 | 15.52 | 0.93× | 1.90× | 3/12 | 11/12 |
| distinct-wide | 18.27 | 24.91 | 20.33 | 0.81× | 1.41× | 4/12 | 10/12 |
| pairs-shuffled | 28.81 | 40.70 | 32.74 | 0.83× | 1.29× | 3/12 | 10/12 |
| Q8 grouped count | 3.82 | 43.28 | 4.17 | 0.95× | 9.03× | 2/12 | 12/12 |
| Hits regions | 5.53 | 12.08 | 5.80 | 0.98× | 2.08× | 5/12 | 12/12 |

[gw46b](gw46b.csv)

