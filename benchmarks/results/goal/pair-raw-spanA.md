### pair-raw versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 241.24 | 477.19 | 240.53 | 0.96× | 1.95× | 6/12 | 11/12 |
| report-Q14-100 | 409.33 | 906.41 | 475.45 | 0.86× | 2.17× | 4/12 | 12/12 |
| report-Q11-100 | 55.20 | 135.09 | 56.07 | 1.02× | 2.53× | 6/12 | 11/12 |
| report-Q9-8 | 25.61 | 33.67 | 25.60 | 1.00× | 1.35× | 7/12 | 12/12 |
| report-Q14-8 | 44.83 | 76.91 | 45.12 | 1.00× | 1.69× | 7/12 | 12/12 |
| report-Q11-8 | 9.46 | 13.27 | 8.86 | 1.00× | 1.51× | 6/12 | 12/12 |
| pairs-runs | 7.92 | 16.90 | 8.09 | 0.97× | 2.11× | 5/12 | 12/12 |
| pairs-shuffled | 23.10 | 29.38 | 22.46 | 1.04× | 1.37× | 10/12 | 12/12 |
| pairs-counter | 24.04 | 45.86 | 21.63 | 0.96× | 2.26× | 5/12 | 12/12 |
| pairs-refresh | 29.40 | 41.00 | 31.13 | 0.99× | 1.32× | 6/12 | 10/12 |
| pairs-taxi | 227.78 | 124.05 | 189.46 | 0.99× | 0.57× | 6/12 | 1/12 |
| pairs-quantity | 566.05 | 549.26 | 611.22 | 0.94× | 0.93× | 2/12 | 4/12 |
| distinct-wide | 14.91 | 30.41 | 19.11 | 0.94× | 1.87× | 4/12 | 10/12 |
| distinct-hot | 11.36 | 22.64 | 12.10 | 1.12× | 2.09× | 7/12 | 12/12 |

[span48-a](span48-a.csv)

