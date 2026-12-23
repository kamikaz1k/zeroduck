### reduce-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 52.61 | 63.57 | 51.00 | 1.02× | 1.19× | 7/12 | 12/12 |
| distinct-one | 25.15 | 32.00 | 24.12 | 1.05× | 1.29× | 9/12 | 12/12 |
| users8 | 9.81 | 24.17 | 10.01 | 0.99× | 2.54× | 6/12 | 12/12 |
| distinct-hot | 11.80 | 22.30 | 12.23 | 0.99× | 1.93× | 6/12 | 12/12 |
| distinct-sparse | 6.36 | 6.50 | 5.74 | 1.09× | 1.15× | 10/12 | 11/12 |
| distinct-wide | 10.64 | 18.71 | 10.11 | 1.03× | 1.90× | 8/12 | 12/12 |
| pairs-refresh | 27.10 | 39.37 | 31.72 | 0.99× | 1.30× | 6/12 | 11/12 |
| pairs-counter | 16.85 | 31.99 | 15.56 | 1.05× | 1.97× | 9/12 | 12/12 |
| pairs-engine | 22.74 | 40.53 | 22.49 | 1.03× | 1.86× | 7/12 | 12/12 |
| pairs-regions | 20.90 | 16.94 | 20.00 | 1.04× | 0.85× | 12/12 | 1/12 |
| pairs-quantity | 596.34 | 567.58 | 595.94 | 1.07× | 0.95× | 7/12 | 6/12 |
| pairs-taxi | 175.38 | 106.47 | 177.61 | 1.00× | 0.57× | 7/12 | 0/12 |
| pairs-shuffled | 22.61 | 30.56 | 20.82 | 1.07× | 1.50× | 10/12 | 11/12 |
| pairs-runs | 7.32 | 16.34 | 7.03 | 1.07× | 2.34× | 9/12 | 12/12 |
| report-Q14-8 | 46.97 | 85.01 | 53.36 | 0.99× | 1.65× | 5/12 | 12/12 |
| report-Q11-8 | 10.36 | 13.75 | 9.57 | 1.07× | 1.40× | 9/12 | 12/12 |
| report-Q9-8 | 26.22 | 34.18 | 25.91 | 1.03× | 1.36× | 9/12 | 12/12 |
| report-Q14-100 | 458.54 | 947.42 | 416.80 | 1.12× | 2.23× | 8/12 | 12/12 |
| report-Q11-100 | 62.17 | 178.08 | 55.14 | 1.08× | 2.36× | 7/12 | 12/12 |
| report-Q9-100 | 288.67 | 552.59 | 276.04 | 1.04× | 2.00× | 7/12 | 10/12 |

[repeatindex48-b](repeatindex48-b.csv)

