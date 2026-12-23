### reduce-offset versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 251.34 | 482.20 | 219.45 | 0.99× | 2.17× | 5/12 | 12/12 |
| report-Q11-100 | 64.57 | 145.51 | 63.49 | 0.94× | 2.35× | 3/12 | 12/12 |
| report-Q14-100 | 428.14 | 993.68 | 441.78 | 0.96× | 2.16× | 5/12 | 12/12 |
| report-Q9-8 | 38.01 | 58.83 | 36.92 | 1.17× | 1.64× | 8/12 | 11/12 |
| report-Q11-8 | 10.48 | 14.04 | 10.61 | 1.07× | 1.35× | 7/12 | 12/12 |
| report-Q14-8 | 47.94 | 86.76 | 47.93 | 1.02× | 1.75× | 7/12 | 12/12 |
| pairs-runs | 7.52 | 16.59 | 7.14 | 1.06× | 2.28× | 10/12 | 12/12 |
| pairs-shuffled | 21.69 | 29.41 | 19.95 | 1.08× | 1.48× | 12/12 | 11/12 |
| pairs-taxi | 206.22 | 111.24 | 184.20 | 1.05× | 0.61× | 7/12 | 0/12 |
| pairs-quantity | 560.57 | 535.96 | 575.76 | 1.00× | 1.00× | 6/12 | 5/12 |
| pairs-regions | 22.37 | 17.62 | 22.06 | 1.00× | 0.82× | 6/12 | 0/12 |
| pairs-engine | 20.57 | 37.61 | 19.78 | 1.02× | 1.83× | 8/12 | 12/12 |
| pairs-counter | 15.57 | 30.51 | 15.50 | 1.01× | 1.97× | 7/12 | 12/12 |
| pairs-refresh | 25.40 | 36.22 | 24.17 | 1.03× | 1.49× | 8/12 | 12/12 |
| distinct-wide | 12.77 | 24.49 | 11.42 | 1.04× | 2.06× | 7/12 | 12/12 |
| distinct-sparse | 7.80 | 9.29 | 7.21 | 1.05× | 1.10× | 7/12 | 8/12 |
| distinct-hot | 9.61 | 19.20 | 9.61 | 0.99× | 1.92× | 5/12 | 12/12 |
| users8 | 9.63 | 25.01 | 9.61 | 0.98× | 2.48× | 5/12 | 12/12 |
| distinct-one | 22.95 | 26.90 | 23.03 | 1.03× | 1.18× | 8/12 | 12/12 |
| report-Q15-8 | 47.93 | 57.90 | 48.44 | 0.98× | 1.20× | 3/12 | 12/12 |

[repeatindex48-a](repeatindex48-a.csv)

