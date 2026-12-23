### log-bulk versus log-tight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | log-tight | DuckDB | Candidate | vs log-tight | vs DuckDB | Wins vs log-tight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 240.75 | 552.75 | 256.87 | 0.86× | 2.22× | 4/12 | 12/12 |
| report-Q11-100 | 55.97 | 124.73 | 58.49 | 0.99× | 2.10× | 5/12 | 12/12 |
| report-Q14-100 | 497.24 | 959.02 | 507.62 | 1.00× | 1.84× | 6/12 | 12/12 |
| pairs-shuffled | 23.53 | 30.56 | 22.01 | 0.98× | 1.36× | 5/12 | 9/12 |
| pairs-regions | 22.08 | 19.19 | 23.50 | 0.95× | 0.77× | 2/12 | 1/12 |
| pairs-refresh | 25.65 | 37.20 | 26.68 | 0.98× | 1.34× | 6/12 | 12/12 |
| distinct-wide | 10.88 | 18.74 | 12.70 | 0.98× | 1.85× | 6/12 | 12/12 |
| distinct-hot | 8.96 | 17.32 | 9.53 | 0.94× | 1.82× | 2/12 | 12/12 |
| report-Q9-8 | 26.11 | 36.05 | 27.77 | 0.95× | 1.28× | 2/12 | 12/12 |
| report-Q11-8 | 10.20 | 13.53 | 10.59 | 0.96× | 1.25× | 4/12 | 12/12 |
| report-Q14-8 | 49.43 | 77.90 | 54.73 | 0.98× | 1.42× | 3/12 | 12/12 |

[bulk47-a](bulk47-a.csv) · [bulk47-b](bulk47-b.csv)

