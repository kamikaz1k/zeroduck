### reduce-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 251.34 | 482.20 | 221.16 | 1.10× | 2.10× | 8/12 | 11/12 |
| report-Q11-100 | 64.57 | 145.51 | 56.83 | 1.04× | 2.55× | 7/12 | 12/12 |
| report-Q14-100 | 428.14 | 993.68 | 435.53 | 1.11× | 2.24× | 7/12 | 12/12 |
| report-Q9-8 | 38.01 | 58.83 | 39.92 | 1.01× | 1.49× | 6/12 | 8/12 |
| report-Q11-8 | 10.48 | 14.04 | 10.44 | 1.09× | 1.45× | 7/12 | 12/12 |
| report-Q14-8 | 47.94 | 86.76 | 47.45 | 1.00× | 1.80× | 6/12 | 11/12 |
| pairs-runs | 7.52 | 16.59 | 7.07 | 1.04× | 2.32× | 10/12 | 12/12 |
| pairs-shuffled | 21.69 | 29.41 | 19.67 | 1.13× | 1.47× | 10/12 | 12/12 |
| pairs-taxi | 206.22 | 111.24 | 233.11 | 0.95× | 0.51× | 5/12 | 0/12 |
| pairs-quantity | 560.57 | 535.96 | 646.05 | 1.00× | 0.86× | 6/12 | 3/12 |
| pairs-regions | 22.37 | 17.62 | 20.94 | 1.05× | 0.82× | 10/12 | 1/12 |
| pairs-engine | 20.57 | 37.61 | 18.98 | 1.05× | 1.93× | 10/12 | 12/12 |
| pairs-counter | 15.57 | 30.51 | 15.39 | 0.99× | 1.96× | 4/12 | 12/12 |
| pairs-refresh | 25.40 | 36.22 | 23.62 | 1.04× | 1.47× | 11/12 | 11/12 |
| distinct-wide | 12.77 | 24.49 | 11.57 | 0.94× | 1.72× | 6/12 | 12/12 |
| distinct-sparse | 7.80 | 9.29 | 7.41 | 1.04× | 0.97× | 6/12 | 5/12 |
| distinct-hot | 9.61 | 19.20 | 8.84 | 1.08× | 2.16× | 10/12 | 12/12 |
| users8 | 9.63 | 25.01 | 9.91 | 1.03× | 2.68× | 7/12 | 12/12 |
| distinct-one | 22.95 | 26.90 | 22.27 | 1.02× | 1.21× | 7/12 | 12/12 |
| report-Q15-8 | 47.93 | 57.90 | 48.47 | 0.98× | 1.22× | 5/12 | 12/12 |

[repeatindex48-a](repeatindex48-a.csv)

