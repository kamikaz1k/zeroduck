### pair-span versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 241.24 | 477.19 | 233.10 | 1.07× | 1.91× | 7/12 | 11/12 |
| report-Q14-100 | 409.33 | 906.41 | 408.06 | 0.99× | 2.22× | 6/12 | 12/12 |
| report-Q11-100 | 55.20 | 135.09 | 54.35 | 1.05× | 2.57× | 7/12 | 12/12 |
| report-Q9-8 | 25.61 | 33.67 | 25.54 | 1.00× | 1.33× | 6/12 | 12/12 |
| report-Q14-8 | 44.83 | 76.91 | 47.96 | 0.96× | 1.60× | 3/12 | 12/12 |
| report-Q11-8 | 9.46 | 13.27 | 9.38 | 1.02× | 1.47× | 6/12 | 12/12 |
| pairs-runs | 7.92 | 16.90 | 8.02 | 0.99× | 2.16× | 5/12 | 12/12 |
| pairs-shuffled | 23.10 | 29.38 | 22.20 | 1.03× | 1.33× | 9/12 | 12/12 |
| pairs-counter | 24.04 | 45.86 | 22.84 | 0.97× | 1.90× | 5/12 | 12/12 |
| pairs-refresh | 29.40 | 41.00 | 32.14 | 0.99× | 1.34× | 5/12 | 12/12 |
| pairs-taxi | 227.78 | 124.05 | 193.64 | 1.09× | 0.60× | 8/12 | 1/12 |
| pairs-quantity | 566.05 | 549.26 | 552.34 | 1.03× | 1.02× | 10/12 | 8/12 |
| distinct-wide | 14.91 | 30.41 | 16.73 | 0.91× | 1.81× | 4/12 | 11/12 |
| distinct-hot | 11.36 | 22.64 | 10.56 | 1.07× | 2.12× | 7/12 | 12/12 |

[span48-a](span48-a.csv)

