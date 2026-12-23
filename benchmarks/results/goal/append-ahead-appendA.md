### append-ahead versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.01 | 489.68 | 232.81 | 0.98× | 1.99× | 10/20 | 17/20 |
| report-Q11-100 | 51.08 | 117.09 | 49.68 | 1.01× | 2.31× | 11/20 | 20/20 |
| report-Q14-100 | 414.87 | 1038.82 | 379.69 | 1.07× | 2.28× | 16/20 | 20/20 |
| report-Q9-8 | 29.40 | 37.46 | 28.83 | 1.00× | 1.25× | 10/20 | 18/20 |
| report-Q11-8 | 9.16 | 13.84 | 9.57 | 0.97× | 1.46× | 8/20 | 20/20 |
| report-Q14-8 | 47.64 | 79.70 | 48.11 | 1.03× | 1.68× | 14/20 | 20/20 |
| pairs-runs | 8.12 | 17.44 | 8.51 | 1.03× | 2.24× | 11/20 | 20/20 |
| pairs-shuffled | 23.25 | 31.88 | 22.86 | 1.05× | 1.34× | 14/20 | 18/20 |
| pairs-taxi | 183.80 | 101.62 | 170.05 | 1.02× | 0.59× | 12/20 | 0/20 |
| pairs-quantity | 596.89 | 612.40 | 599.96 | 0.94× | 0.95× | 9/20 | 9/20 |
| pairs-regions | 22.87 | 18.13 | 22.97 | 0.96× | 0.84× | 7/20 | 2/20 |
| pairs-engine | 20.62 | 37.81 | 21.87 | 1.00× | 1.67× | 11/20 | 19/20 |
| pairs-counter | 17.43 | 34.32 | 18.21 | 0.98× | 1.95× | 8/20 | 20/20 |
| pairs-refresh | 25.40 | 36.18 | 27.47 | 1.01× | 1.35× | 11/20 | 20/20 |
| distinct-wide | 11.26 | 20.15 | 11.56 | 1.05× | 1.76× | 13/20 | 20/20 |
| distinct-sparse | 5.96 | 6.47 | 5.61 | 1.06× | 1.13× | 13/20 | 18/20 |
| distinct-hot | 9.64 | 18.90 | 9.41 | 1.06× | 2.07× | 15/20 | 20/20 |
| users8 | 9.69 | 24.28 | 9.22 | 1.04× | 2.64× | 14/20 | 20/20 |
| distinct-one | 24.20 | 30.05 | 23.19 | 1.01× | 1.25× | 12/20 | 19/20 |
| report-Q15-8 | 48.95 | 60.29 | 49.37 | 0.99× | 1.24× | 5/20 | 19/20 |

[append48-a](append48-a.csv)

