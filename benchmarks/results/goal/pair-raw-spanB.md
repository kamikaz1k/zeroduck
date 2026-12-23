### pair-raw versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-hot | 10.17 | 21.31 | 10.33 | 1.02× | 2.00× | 7/12 | 12/12 |
| distinct-wide | 11.47 | 19.57 | 12.53 | 0.96× | 1.62× | 5/12 | 12/12 |
| pairs-quantity | 581.09 | 548.58 | 595.12 | 0.96× | 0.87× | 5/12 | 2/12 |
| pairs-taxi | 170.81 | 93.69 | 158.82 | 1.02× | 0.59× | 7/12 | 0/12 |
| pairs-refresh | 25.50 | 34.95 | 24.76 | 0.99× | 1.37× | 5/12 | 12/12 |
| pairs-counter | 15.88 | 31.43 | 15.70 | 1.01× | 2.00× | 6/12 | 12/12 |
| pairs-shuffled | 20.69 | 29.23 | 21.20 | 1.01× | 1.38× | 8/12 | 12/12 |
| pairs-runs | 7.53 | 16.84 | 7.87 | 1.02× | 2.15× | 9/12 | 12/12 |
| report-Q11-8 | 9.33 | 14.02 | 9.09 | 1.07× | 1.47× | 11/12 | 12/12 |
| report-Q14-8 | 44.79 | 77.83 | 45.41 | 1.00× | 1.68× | 6/12 | 12/12 |
| report-Q9-8 | 26.97 | 34.18 | 27.15 | 0.98× | 1.24× | 4/12 | 12/12 |
| report-Q11-100 | 54.11 | 146.44 | 54.12 | 1.01× | 2.76× | 7/12 | 12/12 |
| report-Q14-100 | 416.75 | 1118.48 | 402.83 | 1.03× | 2.54× | 7/12 | 12/12 |
| report-Q9-100 | 234.34 | 466.75 | 241.94 | 0.97× | 1.91× | 5/12 | 12/12 |

[span48-b](span48-b.csv)

