### log-bulk versus log-tight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | log-tight | DuckDB | Candidate | vs log-tight | vs DuckDB | Wins vs log-tight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-8 | 65.53 | 89.80 | 62.77 | 1.00× | 1.42× | 3/6 | 6/6 |
| report-Q11-8 | 9.96 | 13.02 | 10.36 | 0.97× | 1.25× | 2/6 | 6/6 |
| report-Q9-8 | 25.58 | 36.05 | 26.87 | 0.95× | 1.34× | 0/6 | 6/6 |
| distinct-hot | 8.92 | 17.41 | 9.58 | 0.93× | 1.82× | 0/6 | 6/6 |
| distinct-wide | 9.44 | 17.45 | 9.38 | 1.02× | 1.97× | 3/6 | 6/6 |
| pairs-refresh | 26.44 | 37.04 | 26.68 | 0.97× | 1.34× | 3/6 | 6/6 |
| pairs-regions | 27.32 | 26.42 | 33.00 | 0.91× | 0.80× | 1/6 | 1/6 |
| pairs-shuffled | 20.74 | 28.09 | 24.03 | 0.94× | 1.21× | 2/6 | 4/6 |
| report-Q14-100 | 426.97 | 1081.66 | 507.62 | 0.99× | 2.10× | 2/6 | 6/6 |
| report-Q11-100 | 54.98 | 124.73 | 59.46 | 1.00× | 2.11× | 3/6 | 6/6 |
| report-Q9-100 | 251.49 | 562.51 | 310.79 | 0.82× | 1.99× | 0/6 | 6/6 |

[bulk47-b](bulk47-b.csv)

