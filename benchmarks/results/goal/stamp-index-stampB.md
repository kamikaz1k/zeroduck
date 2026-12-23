### stamp-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 49.18 | 59.34 | 48.90 | 1.00× | 1.20× | 10/20 | 20/20 |
| distinct-one | 24.78 | 34.66 | 26.76 | 0.96× | 1.24× | 9/20 | 16/20 |
| users8 | 9.28 | 23.94 | 9.31 | 1.01× | 2.52× | 11/20 | 20/20 |
| distinct-hot | 9.98 | 20.22 | 9.30 | 1.07× | 2.07× | 15/20 | 20/20 |
| distinct-sparse | 5.96 | 6.82 | 5.74 | 1.04× | 1.19× | 14/20 | 18/20 |
| distinct-wide | 10.02 | 17.11 | 8.97 | 1.07× | 1.90× | 12/20 | 20/20 |
| pairs-refresh | 25.14 | 35.19 | 24.32 | 1.06× | 1.43× | 15/20 | 19/20 |
| pairs-counter | 15.80 | 31.36 | 15.85 | 1.01× | 1.98× | 11/20 | 20/20 |
| pairs-engine | 21.70 | 38.39 | 21.38 | 1.04× | 1.73× | 15/20 | 20/20 |
| pairs-regions | 22.29 | 18.74 | 21.35 | 1.06× | 0.85× | 17/20 | 0/20 |
| pairs-quantity | 619.50 | 616.57 | 594.73 | 1.01× | 1.00× | 11/20 | 10/20 |
| pairs-taxi | 171.91 | 105.40 | 172.99 | 0.95× | 0.60× | 7/20 | 0/20 |
| pairs-shuffled | 22.44 | 37.16 | 20.32 | 1.07× | 1.47× | 17/20 | 19/20 |
| pairs-runs | 7.59 | 16.61 | 7.90 | 1.01× | 2.25× | 11/20 | 20/20 |
| report-Q14-8 | 46.17 | 79.05 | 47.95 | 0.99× | 1.60× | 9/20 | 20/20 |
| report-Q11-8 | 10.76 | 16.40 | 9.78 | 1.06× | 1.59× | 12/20 | 20/20 |
| report-Q9-8 | 25.95 | 32.73 | 25.89 | 1.00× | 1.26× | 10/20 | 20/20 |
| report-Q14-100 | 437.17 | 1234.26 | 446.46 | 1.02× | 2.47× | 12/20 | 19/20 |
| report-Q11-100 | 51.40 | 117.67 | 51.80 | 0.99× | 2.21× | 9/20 | 19/20 |
| report-Q9-100 | 246.77 | 432.13 | 215.38 | 1.08× | 1.98× | 12/20 | 18/20 |

[stamp48-b](stamp48-b.csv)

