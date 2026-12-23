### pair-fast versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 8.95 | 17.41 | 9.22 | 1.00× | 1.89× | 6/12 | 12/12 |
| pairs-shuffled | 22.00 | 29.32 | 22.27 | 0.99× | 1.30× | 5/12 | 12/12 |
| report-Q9-8 | 31.21 | 33.47 | 29.29 | 1.05× | 1.15× | 10/12 | 11/12 |
| report-Q9-100 | 287.04 | 426.64 | 262.53 | 1.08× | 1.62× | 10/12 | 12/12 |
| report-Q11-100 | 87.35 | 122.23 | 84.81 | 1.09× | 1.49× | 10/12 | 12/12 |
| report-Q14-8 | 64.16 | 78.65 | 60.19 | 1.03× | 1.29× | 8/12 | 11/12 |
| distinct-one | 31.38 | 28.82 | 33.00 | 0.96× | 0.97× | 4/12 | 4/12 |
| distinct-wide | 14.21 | 20.86 | 15.71 | 0.85× | 1.18× | 2/12 | 11/12 |
| distinct-hot | 9.67 | 18.55 | 9.52 | 0.99× | 1.97× | 5/12 | 12/12 |
| distinct-sparse | 7.42 | 7.04 | 7.29 | 0.98× | 0.97× | 5/12 | 6/12 |

[group44](group44.csv)

