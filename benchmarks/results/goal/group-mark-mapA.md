### group-mark versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 8.39 | 18.41 | 9.10 | 0.99× | 2.06× | 5/12 | 12/12 |
| pairs-shuffled | 21.66 | 28.96 | 21.17 | 0.99× | 1.38× | 6/12 | 12/12 |
| pairs-taxi | 177.80 | 102.94 | 177.29 | 1.01× | 0.56× | 6/12 | 1/12 |
| pairs-quantity | 667.38 | 647.69 | 857.64 | 0.95× | 0.86× | 4/12 | 4/12 |
| pairs-regions | 51.55 | 38.75 | 54.73 | 1.02× | 0.71× | 6/12 | 3/12 |
| pairs-engine | 39.99 | 65.84 | 36.05 | 1.22× | 1.88× | 11/12 | 12/12 |
| pairs-counter | 27.01 | 45.59 | 24.74 | 1.09× | 1.90× | 7/12 | 12/12 |
| pairs-refresh | 38.75 | 55.35 | 32.18 | 1.14× | 1.51× | 9/12 | 11/12 |
| report-Q9-8 | 34.77 | 41.58 | 33.78 | 1.07× | 1.19× | 7/12 | 10/12 |
| report-Q9-100 | 486.32 | 609.13 | 359.12 | 1.34× | 1.79× | 9/12 | 10/12 |

[idmap46](idmap46.csv)

