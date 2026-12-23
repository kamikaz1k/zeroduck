### log-dense versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 257.39 | 445.89 | 258.96 | 1.01× | 1.64× | 5/10 | 10/10 |
| report-Q9-8 | 31.47 | 38.10 | 29.12 | 1.04× | 1.27× | 7/10 | 10/10 |
| report-Q11-8 | 11.88 | 16.92 | 14.03 | 0.93× | 1.28× | 4/10 | 7/10 |
| report-Q14-8 | 55.06 | 83.19 | 55.01 | 0.99× | 1.53× | 5/10 | 10/10 |
| pairs-runs | 7.88 | 16.81 | 8.34 | 0.97× | 2.08× | 1/10 | 10/10 |
| pairs-shuffled | 22.54 | 30.52 | 22.88 | 0.99× | 1.39× | 4/10 | 10/10 |
| pairs-taxi | 204.06 | 103.55 | 221.74 | 0.99× | 0.51× | 5/10 | 0/10 |
| pairs-regions | 24.02 | 19.20 | 24.07 | 1.03× | 0.78× | 6/10 | 0/10 |
| pairs-refresh | 34.88 | 40.03 | 32.07 | 0.98× | 1.26× | 4/10 | 9/10 |
| pairs-counter | 18.89 | 31.79 | 19.10 | 0.99× | 1.67× | 5/10 | 10/10 |
| pairs-engine | 23.87 | 38.15 | 24.45 | 0.99× | 1.60× | 3/10 | 10/10 |
| distinct-hot | 10.07 | 18.52 | 10.38 | 0.97× | 1.79× | 4/10 | 10/10 |
| distinct-one | 25.06 | 29.87 | 25.62 | 0.98× | 1.15× | 3/10 | 10/10 |
| distinct-wide | 15.93 | 18.37 | 14.11 | 1.08× | 1.30× | 6/10 | 10/10 |
| distinct-sparse | 7.36 | 7.45 | 7.25 | 1.04× | 1.04× | 7/10 | 6/10 |

[dense46a](dense46a.csv)

