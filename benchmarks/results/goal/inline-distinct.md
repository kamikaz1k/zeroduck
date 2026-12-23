### distinct-first versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-8 | 12.25 | 12.75 | 12.01 | 1.01× | 1.02× | 7/12 | 8/12 |
| report-Q14-8 | 65.08 | 84.61 | 62.47 | 1.01× | 1.29× | 8/12 | 11/12 |
| distinct-one | 27.97 | 28.06 | 27.89 | 1.02× | 1.01× | 6/12 | 6/12 |
| distinct-sparse | 7.11 | 6.98 | 7.44 | 0.98× | 0.95× | 5/12 | 4/12 |
| distinct-hot | 10.29 | 18.78 | 10.11 | 1.02× | 1.84× | 7/12 | 12/12 |
| distinct-wide | 14.56 | 19.26 | 14.35 | 0.93× | 1.32× | 4/12 | 12/12 |
| report-Q11-100 | 89.36 | 125.27 | 88.13 | 0.99× | 1.37× | 5/12 | 11/12 |
| report-Q14-100 | 612.33 | 957.12 | 589.41 | 1.02× | 1.67× | 8/12 | 12/12 |

[distinct-ordinal](distinct-ordinal.csv)

