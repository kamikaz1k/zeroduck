### append-fall versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.01 | 489.68 | 210.15 | 1.03× | 1.99× | 13/20 | 20/20 |
| report-Q11-100 | 51.08 | 117.09 | 51.84 | 1.00× | 2.29× | 9/20 | 20/20 |
| report-Q14-100 | 414.87 | 1038.82 | 402.71 | 1.07× | 2.38× | 14/20 | 20/20 |
| report-Q9-8 | 29.40 | 37.46 | 31.87 | 0.98× | 1.19× | 9/20 | 17/20 |
| report-Q11-8 | 9.16 | 13.84 | 10.10 | 0.98× | 1.43× | 8/20 | 17/20 |
| report-Q14-8 | 47.64 | 79.70 | 47.15 | 1.03× | 1.65× | 12/20 | 20/20 |
| pairs-runs | 8.12 | 17.44 | 8.56 | 0.99× | 2.21× | 8/20 | 20/20 |
| pairs-shuffled | 23.25 | 31.88 | 21.89 | 1.06× | 1.42× | 14/20 | 19/20 |
| pairs-taxi | 183.80 | 101.62 | 175.40 | 1.02× | 0.57× | 12/20 | 0/20 |
| pairs-quantity | 596.89 | 612.40 | 694.33 | 0.88× | 0.83× | 8/20 | 8/20 |
| pairs-regions | 22.87 | 18.13 | 23.32 | 0.97× | 0.83× | 8/20 | 4/20 |
| pairs-engine | 20.62 | 37.81 | 22.32 | 1.00× | 1.70× | 10/20 | 19/20 |
| pairs-counter | 17.43 | 34.32 | 18.44 | 0.96× | 1.85× | 5/20 | 20/20 |
| pairs-refresh | 25.40 | 36.18 | 25.70 | 1.01× | 1.39× | 11/20 | 19/20 |
| distinct-wide | 11.26 | 20.15 | 11.31 | 0.97× | 2.12× | 9/20 | 20/20 |
| distinct-sparse | 5.96 | 6.47 | 5.77 | 1.00× | 1.09× | 12/20 | 17/20 |
| distinct-hot | 9.64 | 18.90 | 9.10 | 1.04× | 2.02× | 13/20 | 20/20 |
| users8 | 9.69 | 24.28 | 9.40 | 1.05× | 2.55× | 12/20 | 20/20 |
| distinct-one | 24.20 | 30.05 | 23.95 | 1.03× | 1.29× | 12/20 | 19/20 |
| report-Q15-8 | 48.95 | 60.29 | 49.31 | 1.01× | 1.23× | 11/20 | 18/20 |

[append48-a](append48-a.csv)

