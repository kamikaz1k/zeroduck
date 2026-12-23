### log-adapt versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 257.39 | 445.89 | 260.33 | 0.98× | 1.60× | 5/10 | 10/10 |
| report-Q9-8 | 31.47 | 38.10 | 30.93 | 1.03× | 1.14× | 6/10 | 7/10 |
| report-Q11-8 | 11.88 | 16.92 | 11.28 | 0.98× | 1.33× | 4/10 | 8/10 |
| report-Q14-8 | 55.06 | 83.19 | 54.45 | 1.01× | 1.51× | 7/10 | 10/10 |
| pairs-runs | 7.88 | 16.81 | 7.86 | 1.01× | 2.18× | 6/10 | 10/10 |
| pairs-shuffled | 22.54 | 30.52 | 25.17 | 0.93× | 1.30× | 3/10 | 9/10 |
| pairs-taxi | 204.06 | 103.55 | 127.17 | 1.52× | 0.79× | 9/10 | 1/10 |
| pairs-regions | 24.02 | 19.20 | 22.31 | 1.14× | 0.87× | 9/10 | 0/10 |
| pairs-refresh | 34.88 | 40.03 | 26.53 | 1.21× | 1.48× | 8/10 | 8/10 |
| pairs-counter | 18.89 | 31.79 | 19.36 | 0.98× | 1.68× | 3/10 | 10/10 |
| pairs-engine | 23.87 | 38.15 | 22.95 | 1.04× | 1.63× | 8/10 | 10/10 |
| distinct-hot | 10.07 | 18.52 | 10.15 | 0.98× | 1.80× | 3/10 | 10/10 |
| distinct-one | 25.06 | 29.87 | 25.23 | 1.02× | 1.20× | 7/10 | 9/10 |
| distinct-wide | 15.93 | 18.37 | 14.48 | 1.04× | 1.26× | 6/10 | 9/10 |
| distinct-sparse | 7.36 | 7.45 | 7.50 | 0.99× | 1.02× | 5/10 | 5/10 |

[dense46a](dense46a.csv)

