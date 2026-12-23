### pair-raw versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 237.71 | 474.56 | 241.94 | 0.97× | 1.91× | 11/24 | 23/24 |
| report-Q14-100 | 416.75 | 976.69 | 419.77 | 0.96× | 2.27× | 11/24 | 24/24 |
| report-Q11-100 | 55.20 | 135.41 | 55.10 | 1.01× | 2.66× | 13/24 | 23/24 |
| report-Q9-8 | 26.27 | 34.18 | 26.69 | 1.00× | 1.26× | 11/24 | 24/24 |
| report-Q14-8 | 44.79 | 76.91 | 45.12 | 1.00× | 1.69× | 13/24 | 24/24 |
| report-Q11-8 | 9.33 | 13.57 | 8.95 | 1.05× | 1.48× | 17/24 | 24/24 |
| pairs-runs | 7.81 | 16.90 | 7.88 | 1.01× | 2.13× | 14/24 | 24/24 |
| pairs-shuffled | 22.21 | 29.38 | 21.37 | 1.02× | 1.38× | 18/24 | 24/24 |
| pairs-counter | 16.52 | 38.08 | 18.17 | 0.98× | 2.09× | 11/24 | 24/24 |
| pairs-refresh | 26.75 | 37.55 | 28.05 | 0.99× | 1.33× | 11/24 | 22/24 |
| pairs-taxi | 187.08 | 103.23 | 165.71 | 1.01× | 0.58× | 13/24 | 1/24 |
| pairs-quantity | 575.49 | 549.26 | 600.76 | 0.94× | 0.89× | 7/24 | 6/24 |
| distinct-wide | 12.68 | 23.88 | 13.34 | 0.94× | 1.67× | 9/24 | 22/24 |
| distinct-hot | 10.57 | 22.13 | 10.72 | 1.06× | 2.05× | 14/24 | 24/24 |

[span48-a](span48-a.csv) · [span48-b](span48-b.csv)

