### log-bulk versus log-tight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | log-tight | DuckDB | Candidate | vs log-tight | vs DuckDB | Wins vs log-tight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 240.75 | 524.49 | 215.67 | 1.10× | 2.26× | 4/6 | 6/6 |
| report-Q11-100 | 58.28 | 131.62 | 58.49 | 0.94× | 2.10× | 2/6 | 6/6 |
| report-Q14-100 | 544.74 | 818.81 | 494.92 | 1.22× | 1.72× | 4/6 | 6/6 |
| pairs-shuffled | 25.79 | 31.26 | 22.01 | 1.11× | 1.42× | 3/6 | 5/6 |
| pairs-regions | 20.73 | 16.31 | 21.69 | 0.95× | 0.75× | 1/6 | 0/6 |
| pairs-refresh | 24.89 | 37.20 | 26.65 | 0.98× | 1.39× | 3/6 | 6/6 |
| distinct-wide | 16.28 | 27.37 | 15.17 | 0.98× | 1.61× | 3/6 | 6/6 |
| distinct-hot | 9.04 | 17.32 | 9.38 | 0.97× | 1.82× | 2/6 | 6/6 |
| report-Q9-8 | 26.77 | 35.77 | 29.30 | 0.96× | 1.17× | 2/6 | 6/6 |
| report-Q11-8 | 13.62 | 17.99 | 13.37 | 0.90× | 1.24× | 2/6 | 6/6 |
| report-Q14-8 | 48.01 | 75.78 | 50.42 | 0.96× | 1.42× | 0/6 | 6/6 |

[bulk47-a](bulk47-a.csv)

