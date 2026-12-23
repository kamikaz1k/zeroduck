### span-recent versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 362.01 | 544.10 | 313.68 | 1.28× | 1.97× | 14/20 | 17/20 |
| pairs-refresh | 29.18 | 38.21 | 23.68 | 1.25× | 1.68× | 17/20 | 20/20 |
| pairs-shuffled | 29.60 | 44.81 | 28.22 | 0.98× | 1.46× | 8/20 | 18/20 |
| pairs-runs | 9.54 | 22.19 | 9.27 | 0.99× | 2.38× | 9/20 | 20/20 |
| pairs-taxi | 198.39 | 130.61 | 96.60 | 2.13× | 1.27× | 19/20 | 15/20 |
| pairs-counter | 19.34 | 32.65 | 16.91 | 1.13× | 1.90× | 18/20 | 20/20 |
| pairs-engine | 24.33 | 41.76 | 20.58 | 1.16× | 2.04× | 18/20 | 20/20 |
| pairs-regions | 27.53 | 25.99 | 24.93 | 1.17× | 1.00× | 13/20 | 9/20 |
| report-Q9-8 | 29.58 | 38.35 | 29.44 | 1.09× | 1.29× | 12/20 | 17/20 |
| report-Q11-8 | 9.79 | 14.15 | 9.03 | 1.09× | 1.56× | 16/20 | 19/20 |
| report-Q14-8 | 65.46 | 92.36 | 56.65 | 1.17× | 1.52× | 14/20 | 18/20 |
| distinct-wide | 16.81 | 23.91 | 12.93 | 1.23× | 1.97× | 14/20 | 19/20 |
| distinct-one | 33.14 | 37.90 | 27.02 | 1.16× | 1.27× | 16/20 | 18/20 |

[integr46-a](integr46-a.csv) · [integr46-b](integr46-b.csv)

