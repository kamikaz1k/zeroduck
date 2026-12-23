### span-mix versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 45.25 | 42.44 | 32.77 | 1.35× | 1.45× | 10/10 | 7/10 |
| distinct-wide | 17.52 | 23.91 | 15.07 | 1.25× | 1.69× | 7/10 | 8/10 |
| report-Q14-8 | 62.59 | 85.49 | 55.87 | 1.00× | 1.53× | 5/10 | 8/10 |
| report-Q11-8 | 11.91 | 20.68 | 14.01 | 0.92× | 1.31× | 4/10 | 8/10 |
| report-Q9-8 | 35.20 | 41.16 | 33.22 | 1.06× | 1.27× | 8/10 | 9/10 |
| pairs-regions | 26.19 | 19.41 | 24.75 | 1.04× | 0.81× | 5/10 | 3/10 |
| pairs-engine | 22.54 | 38.75 | 23.58 | 1.02× | 1.72× | 6/10 | 9/10 |
| pairs-counter | 20.34 | 31.94 | 17.71 | 1.07× | 1.79× | 8/10 | 9/10 |
| pairs-taxi | 177.10 | 115.52 | 173.33 | 1.02× | 0.64× | 5/10 | 2/10 |
| pairs-runs | 9.65 | 24.61 | 10.23 | 1.07× | 2.33× | 7/10 | 10/10 |
| pairs-shuffled | 31.04 | 50.21 | 28.98 | 1.05× | 1.45× | 5/10 | 7/10 |
| pairs-refresh | 28.64 | 40.01 | 28.02 | 0.96× | 1.33× | 4/10 | 9/10 |
| report-Q9-100 | 357.63 | 526.85 | 311.28 | 1.14× | 1.88× | 8/10 | 9/10 |

[integr46-b](integr46-b.csv)

