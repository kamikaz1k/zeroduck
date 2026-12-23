### span-mix versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 362.01 | 544.10 | 366.76 | 1.21× | 1.88× | 15/20 | 17/20 |
| pairs-refresh | 29.18 | 38.21 | 29.80 | 0.96× | 1.20× | 8/20 | 16/20 |
| pairs-shuffled | 29.60 | 44.81 | 28.70 | 1.09× | 1.49× | 12/20 | 17/20 |
| pairs-runs | 9.54 | 22.19 | 9.48 | 1.00× | 2.35× | 10/20 | 20/20 |
| pairs-taxi | 198.39 | 130.61 | 239.99 | 0.97× | 0.56× | 8/20 | 5/20 |
| pairs-counter | 19.34 | 32.65 | 17.91 | 1.05× | 1.86× | 13/20 | 18/20 |
| pairs-engine | 24.33 | 41.76 | 24.50 | 1.02× | 1.73× | 11/20 | 19/20 |
| pairs-regions | 27.53 | 25.99 | 27.06 | 0.98× | 0.84× | 9/20 | 7/20 |
| report-Q9-8 | 29.58 | 38.35 | 30.34 | 1.02× | 1.30× | 11/20 | 18/20 |
| report-Q11-8 | 9.79 | 14.15 | 9.64 | 1.08× | 1.62× | 12/20 | 18/20 |
| report-Q14-8 | 65.46 | 92.36 | 57.77 | 1.05× | 1.60× | 12/20 | 17/20 |
| distinct-wide | 16.81 | 23.91 | 13.91 | 1.25× | 1.88× | 15/20 | 18/20 |
| distinct-one | 33.14 | 37.90 | 29.62 | 1.20× | 1.35× | 17/20 | 15/20 |

[integr46-a](integr46-a.csv) · [integr46-b](integr46-b.csv)

