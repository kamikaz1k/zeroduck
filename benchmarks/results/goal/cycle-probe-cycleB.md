### cycle-probe versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| degree-unique | 23.31 | 28.45 | 24.38 | 0.98× | 1.25× | 9/20 | 19/20 |
| degree-common | 13.95 | 20.74 | 14.48 | 0.94× | 1.49× | 8/20 | 18/20 |
| degree-single | 17.62 | 19.98 | 18.28 | 0.97× | 1.10× | 9/20 | 14/20 |
| report-Q15-8 | 54.73 | 72.59 | 59.82 | 0.97× | 1.29× | 9/20 | 17/20 |
| distinct-one | 24.53 | 32.05 | 25.52 | 0.99× | 1.26× | 10/20 | 19/20 |
| users8 | 10.74 | 29.14 | 10.58 | 1.06× | 2.81× | 14/20 | 20/20 |
| distinct-hot | 10.36 | 21.27 | 11.07 | 0.96× | 1.86× | 7/20 | 19/20 |
| distinct-sparse | 6.61 | 7.30 | 6.76 | 1.05× | 1.08× | 11/20 | 11/20 |
| distinct-wide | 12.88 | 20.07 | 13.20 | 1.10× | 1.80× | 12/20 | 20/20 |
| pairs-refresh | 29.94 | 42.60 | 23.75 | 1.23× | 1.73× | 18/20 | 20/20 |
| pairs-counter | 18.55 | 40.21 | 19.13 | 0.95× | 2.08× | 7/20 | 20/20 |
| pairs-engine | 23.79 | 42.29 | 23.08 | 1.05× | 1.86× | 13/20 | 20/20 |
| pairs-regions | 22.20 | 18.19 | 18.98 | 1.19× | 0.94× | 20/20 | 8/20 |
| pairs-quantity | 643.58 | 648.95 | 789.96 | 0.88× | 0.89× | 7/20 | 8/20 |
| pairs-taxi | 202.17 | 107.32 | 95.45 | 2.07× | 1.17× | 20/20 | 16/20 |
| pairs-shuffled | 22.55 | 32.73 | 21.65 | 1.07× | 1.47× | 13/20 | 18/20 |
| pairs-runs | 8.09 | 18.82 | 8.22 | 1.00× | 2.25× | 10/20 | 19/20 |
| report-Q14-8 | 50.43 | 91.49 | 49.27 | 1.00× | 1.74× | 10/20 | 19/20 |
| report-Q11-8 | 10.47 | 14.46 | 10.11 | 0.93× | 1.40× | 7/20 | 18/20 |
| report-Q9-8 | 27.28 | 34.23 | 25.96 | 1.02× | 1.29× | 14/20 | 19/20 |
| report-Q14-100 | 436.74 | 969.70 | 428.73 | 1.00× | 2.29× | 10/20 | 20/20 |
| report-Q11-100 | 53.56 | 128.13 | 51.30 | 1.01× | 2.42× | 11/20 | 20/20 |
| report-Q9-100 | 227.16 | 423.85 | 232.00 | 1.02× | 1.94× | 11/20 | 20/20 |

[cycle48-b](cycle48-b.csv)

