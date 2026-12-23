### pair-span versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-hot | 10.17 | 21.31 | 10.14 | 1.00× | 2.02× | 6/12 | 11/12 |
| distinct-wide | 11.47 | 19.57 | 9.70 | 1.07× | 1.90× | 6/12 | 12/12 |
| pairs-quantity | 581.09 | 548.58 | 532.61 | 1.08× | 0.99× | 9/12 | 6/12 |
| pairs-taxi | 170.81 | 93.69 | 164.19 | 1.06× | 0.58× | 7/12 | 0/12 |
| pairs-refresh | 25.50 | 34.95 | 24.66 | 1.04× | 1.41× | 7/12 | 12/12 |
| pairs-counter | 15.88 | 31.43 | 15.84 | 1.00× | 1.95× | 6/12 | 12/12 |
| pairs-shuffled | 20.69 | 29.23 | 20.74 | 1.00× | 1.41× | 6/12 | 12/12 |
| pairs-runs | 7.53 | 16.84 | 7.91 | 0.99× | 2.07× | 3/12 | 12/12 |
| report-Q11-8 | 9.33 | 14.02 | 8.92 | 1.07× | 1.46× | 10/12 | 12/12 |
| report-Q14-8 | 44.79 | 77.83 | 44.17 | 1.01× | 1.68× | 7/12 | 12/12 |
| report-Q9-8 | 26.97 | 34.18 | 27.00 | 1.00× | 1.28× | 8/12 | 12/12 |
| report-Q11-100 | 54.11 | 146.44 | 52.31 | 1.04× | 2.38× | 7/12 | 12/12 |
| report-Q14-100 | 416.75 | 1118.48 | 408.31 | 1.08× | 2.66× | 8/12 | 12/12 |
| report-Q9-100 | 234.34 | 466.75 | 248.87 | 0.93× | 1.87× | 3/12 | 11/12 |

[span48-b](span48-b.csv)

