### span-int versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 45.25 | 42.44 | 35.19 | 1.09× | 1.13× | 6/10 | 7/10 |
| distinct-wide | 17.52 | 23.91 | 17.77 | 1.05× | 1.47× | 6/10 | 8/10 |
| report-Q14-8 | 62.59 | 85.49 | 51.13 | 1.20× | 1.60× | 9/10 | 10/10 |
| report-Q11-8 | 11.91 | 20.68 | 12.98 | 0.89× | 1.26× | 3/10 | 9/10 |
| report-Q9-8 | 35.20 | 41.16 | 34.60 | 1.16× | 1.25× | 6/10 | 6/10 |
| pairs-regions | 26.19 | 19.41 | 23.78 | 1.05× | 0.83× | 7/10 | 2/10 |
| pairs-engine | 22.54 | 38.75 | 19.92 | 1.10× | 1.95× | 8/10 | 10/10 |
| pairs-counter | 20.34 | 31.94 | 15.02 | 1.25× | 2.13× | 9/10 | 10/10 |
| pairs-taxi | 177.10 | 115.52 | 165.83 | 1.10× | 0.64× | 7/10 | 1/10 |
| pairs-runs | 9.65 | 24.61 | 10.83 | 0.95× | 2.11× | 3/10 | 10/10 |
| pairs-shuffled | 31.04 | 50.21 | 24.91 | 1.14× | 1.88× | 9/10 | 10/10 |
| pairs-refresh | 28.64 | 40.01 | 27.56 | 1.06× | 1.39× | 7/10 | 9/10 |
| report-Q9-100 | 357.63 | 526.85 | 272.76 | 1.13× | 2.00× | 7/10 | 9/10 |

[integr46-b](integr46-b.csv)

