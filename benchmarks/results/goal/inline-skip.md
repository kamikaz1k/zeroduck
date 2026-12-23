### distinct-skip versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-8 | 12.25 | 12.75 | 10.58 | 1.21× | 1.21× | 10/12 | 10/12 |
| report-Q14-8 | 65.08 | 84.61 | 70.86 | 1.04× | 1.15× | 7/12 | 9/12 |
| distinct-one | 27.97 | 28.06 | 27.36 | 1.04× | 1.02× | 8/12 | 7/12 |
| distinct-sparse | 7.11 | 6.98 | 6.91 | 0.99× | 0.96× | 5/12 | 5/12 |
| distinct-hot | 10.29 | 18.78 | 9.96 | 1.02× | 1.88× | 8/12 | 12/12 |
| distinct-wide | 14.56 | 19.26 | 14.62 | 0.97× | 1.25× | 6/12 | 12/12 |
| report-Q11-100 | 89.36 | 125.27 | 67.76 | 1.29× | 1.82× | 10/12 | 12/12 |
| report-Q14-100 | 612.33 | 957.12 | 582.55 | 0.99× | 1.51× | 6/12 | 10/12 |

[distinct-ordinal](distinct-ordinal.csv)

