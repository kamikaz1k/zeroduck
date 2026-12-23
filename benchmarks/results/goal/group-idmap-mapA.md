### group-idmap versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 8.39 | 18.41 | 8.87 | 1.05× | 2.16× | 6/12 | 11/12 |
| pairs-shuffled | 21.66 | 28.96 | 21.54 | 1.01× | 1.40× | 7/12 | 12/12 |
| pairs-taxi | 177.80 | 102.94 | 177.02 | 1.02× | 0.60× | 6/12 | 0/12 |
| pairs-quantity | 667.38 | 647.69 | 762.27 | 1.03× | 0.88× | 8/12 | 3/12 |
| pairs-regions | 51.55 | 38.75 | 50.81 | 0.80× | 0.61× | 5/12 | 1/12 |
| pairs-engine | 39.99 | 65.84 | 50.55 | 0.97× | 1.45× | 6/12 | 9/12 |
| pairs-counter | 27.01 | 45.59 | 26.11 | 1.04× | 1.75× | 7/12 | 12/12 |
| pairs-refresh | 38.75 | 55.35 | 38.13 | 0.97× | 1.27× | 5/12 | 10/12 |
| report-Q9-8 | 34.77 | 41.58 | 34.48 | 1.05× | 1.18× | 10/12 | 10/12 |
| report-Q9-100 | 486.32 | 609.13 | 410.90 | 1.31× | 1.64× | 10/12 | 10/12 |

[idmap46](idmap46.csv)

