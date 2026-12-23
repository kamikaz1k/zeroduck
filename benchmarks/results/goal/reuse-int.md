### group-repeat versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 8.95 | 17.41 | 7.55 | 1.18× | 2.40× | 11/12 | 12/12 |
| pairs-shuffled | 22.00 | 29.32 | 23.78 | 0.92× | 1.28× | 4/12 | 10/12 |
| report-Q9-8 | 31.21 | 33.47 | 30.93 | 1.01× | 1.06× | 7/12 | 9/12 |
| report-Q9-100 | 287.04 | 426.64 | 267.85 | 1.05× | 1.60× | 10/12 | 12/12 |
| report-Q11-100 | 87.35 | 122.23 | 87.93 | 1.00× | 1.35× | 6/12 | 12/12 |
| report-Q14-8 | 64.16 | 78.65 | 64.55 | 0.99× | 1.23× | 4/12 | 11/12 |
| distinct-one | 31.38 | 28.82 | 32.45 | 0.94× | 0.95× | 3/12 | 4/12 |
| distinct-wide | 14.21 | 20.86 | 17.41 | 0.82× | 1.33× | 2/12 | 12/12 |
| distinct-hot | 9.67 | 18.55 | 9.75 | 0.99× | 1.99× | 5/12 | 12/12 |
| distinct-sparse | 7.42 | 7.04 | 7.60 | 0.99× | 0.92× | 6/12 | 3/12 |

[group44](group44.csv)

