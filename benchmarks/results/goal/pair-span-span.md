### pair-span versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 237.71 | 474.56 | 240.19 | 0.96× | 1.91× | 10/24 | 22/24 |
| report-Q14-100 | 416.75 | 976.69 | 408.06 | 1.06× | 2.36× | 14/24 | 24/24 |
| report-Q11-100 | 55.20 | 135.41 | 53.22 | 1.04× | 2.49× | 14/24 | 24/24 |
| report-Q9-8 | 26.27 | 34.18 | 25.82 | 1.00× | 1.32× | 14/24 | 24/24 |
| report-Q14-8 | 44.79 | 76.91 | 47.41 | 1.00× | 1.63× | 10/24 | 24/24 |
| report-Q11-8 | 9.33 | 13.57 | 9.20 | 1.05× | 1.47× | 16/24 | 24/24 |
| pairs-runs | 7.81 | 16.90 | 7.92 | 0.99× | 2.13× | 8/24 | 24/24 |
| pairs-shuffled | 22.21 | 29.38 | 21.21 | 1.01× | 1.38× | 15/24 | 24/24 |
| pairs-counter | 16.52 | 38.08 | 18.50 | 0.99× | 1.91× | 11/24 | 24/24 |
| pairs-refresh | 26.75 | 37.55 | 27.86 | 1.01× | 1.40× | 12/24 | 24/24 |
| pairs-taxi | 187.08 | 103.23 | 179.58 | 1.08× | 0.59× | 15/24 | 1/24 |
| pairs-quantity | 575.49 | 549.26 | 549.23 | 1.07× | 1.01× | 19/24 | 14/24 |
| distinct-wide | 12.68 | 23.88 | 12.18 | 0.99× | 1.87× | 10/24 | 23/24 |
| distinct-hot | 10.57 | 22.13 | 10.30 | 1.02× | 2.04× | 13/24 | 23/24 |

[span48-a](span48-a.csv) · [span48-b](span48-b.csv)

