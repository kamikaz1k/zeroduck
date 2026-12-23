### gate-gather versus gate-keys and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-keys | DuckDB | Candidate | vs gate-keys | vs DuckDB | Wins vs gate-keys | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 373.36 | 633.36 | 407.80 | 0.92× | 1.82× | 5/12 | 10/12 |
| report-Q15-100 | 622.55 | 1002.64 | 668.92 | 1.05× | 1.66× | 7/12 | 11/12 |
| report-Q14-100 | 808.95 | 1891.06 | 879.28 | 0.92× | 2.39× | 5/12 | 11/12 |
| report-Q11-100 | 116.47 | 196.35 | 106.57 | 1.20× | 2.16× | 9/12 | 11/12 |
| report-Q9-8 | 47.52 | 49.83 | 45.59 | 1.09× | 1.14× | 8/12 | 9/12 |
| report-Q15-8 | 87.59 | 110.32 | 102.22 | 1.06× | 1.21× | 7/12 | 8/12 |
| report-Q14-8 | 273.89 | 431.32 | 281.13 | 0.94× | 1.36× | 5/12 | 7/12 |
| report-Q11-8 | 16.79 | 25.88 | 16.37 | 1.08× | 1.34× | 7/12 | 10/12 |
| composite-one | 211.15 | 62.42 | 195.88 | 1.09× | 0.50× | 6/12 | 3/12 |
| composite-hot | 10.30 | 11.21 | 10.31 | 1.01× | 1.07× | 7/12 | 9/12 |
| composite-sparse | 18.55 | 10.40 | 10.28 | 1.17× | 0.87× | 8/12 | 5/12 |
| composite-wide | 39.42 | 22.73 | 38.18 | 1.06× | 0.61× | 7/12 | 1/12 |
| distinct-one | 29.45 | 35.09 | 28.80 | 1.03× | 1.24× | 8/12 | 11/12 |
| distinct-sparse | 7.12 | 7.96 | 7.08 | 0.98× | 1.09× | 5/12 | 10/12 |
| distinct-hot | 14.85 | 31.52 | 16.02 | 0.86× | 2.03× | 4/12 | 10/12 |
| distinct-wide | 18.27 | 24.91 | 19.81 | 0.85× | 1.33× | 1/12 | 10/12 |
| pairs-shuffled | 28.81 | 40.70 | 35.66 | 0.75× | 1.20× | 2/12 | 8/12 |
| Q8 grouped count | 3.82 | 43.28 | 3.98 | 1.03× | 9.82× | 7/12 | 12/12 |
| Hits regions | 5.53 | 12.08 | 5.98 | 0.98× | 2.09× | 6/12 | 11/12 |

[gw46b](gw46b.csv)

