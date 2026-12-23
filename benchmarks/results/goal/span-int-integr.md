### span-int versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 362.01 | 544.10 | 288.87 | 1.43× | 2.04× | 14/20 | 17/20 |
| pairs-refresh | 29.18 | 38.21 | 26.89 | 1.07× | 1.39× | 16/20 | 18/20 |
| pairs-shuffled | 29.60 | 44.81 | 25.14 | 1.10× | 1.76× | 14/20 | 19/20 |
| pairs-runs | 9.54 | 22.19 | 9.54 | 0.99× | 2.32× | 8/20 | 20/20 |
| pairs-taxi | 198.39 | 130.61 | 202.68 | 1.05× | 0.63× | 13/20 | 3/20 |
| pairs-counter | 19.34 | 32.65 | 15.89 | 1.17× | 2.13× | 17/20 | 20/20 |
| pairs-engine | 24.33 | 41.76 | 22.46 | 1.11× | 1.85× | 15/20 | 20/20 |
| pairs-regions | 27.53 | 25.99 | 26.92 | 1.04× | 0.85× | 11/20 | 6/20 |
| report-Q9-8 | 29.58 | 38.35 | 27.71 | 1.05× | 1.34× | 12/20 | 16/20 |
| report-Q11-8 | 9.79 | 14.15 | 9.87 | 1.02× | 1.53× | 11/20 | 19/20 |
| report-Q14-8 | 65.46 | 92.36 | 52.63 | 1.21× | 1.60× | 16/20 | 18/20 |
| distinct-wide | 16.81 | 23.91 | 16.46 | 1.05× | 1.60× | 11/20 | 18/20 |
| distinct-one | 33.14 | 37.90 | 30.68 | 1.14× | 1.23× | 14/20 | 16/20 |

[integr46-a](integr46-a.csv) · [integr46-b](integr46-b.csv)

